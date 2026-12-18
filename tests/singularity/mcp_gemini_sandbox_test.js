"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { execFileSync, spawnSync, spawn } = require("child_process");

const fixtureRoots = [];

function fixturePolicy(root, commandMode = "auto_except_review", fileMode = "auto_sandbox") {
  fs.mkdirSync(path.join(root, "config"), { recursive: true });
  fs.writeFileSync(path.join(root, "config", "earthcall-gemini-sandbox-policy.json"), JSON.stringify({
    commands: { mode: commandMode, reviewPrograms: ["rm"], reviewTokens: ["--hard"] },
    fileEdits: { mode: fileMode, reviewPathPatterns: ["scripts/**"] },
    limits: { timeoutSeconds: 10, maxTimeoutSeconds: 20, cpus: 1, memory: "256m", pids: 64, maxOutputChars: 10000 },
    image: "earthcall-sandbox:latest"
  }, null, 2));
}

function fixtureRepo(commandMode, fileMode) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "earthcall-sandbox-fixture-"));
  fixtureRoots.push(root);
  fs.mkdirSync(path.join(root, "src"));
  fs.mkdirSync(path.join(root, "scripts"));
  fs.writeFileSync(path.join(root, "src", "hello.txt"), "hello\n");
  fs.writeFileSync(path.join(root, "scripts", "build.sh"), "echo hi\n");
  fs.writeFileSync(path.join(root, ".env"), "SECRET=never-copy\n");
  fs.writeFileSync(path.join(root, ".env.example"), "SAFE=example\n");
  fs.writeFileSync(path.join(root, "private.key"), "never-copy\n");
  fixturePolicy(root, commandMode, fileMode);
  return root;
}

const state = fs.mkdtempSync(path.join(os.tmpdir(), "earthcall-mcp-state-"));
process.env.EARTHCALL_MCP_STATE_DIR = state;
const sandbox = require("../../src/Singularity/Foreign/mcp/earthcall-sandbox.js");
test.after(() => {
  fs.rmSync(state, { recursive: true, force: true });
  for (const root of fixtureRoots) fs.rmSync(root, { recursive: true, force: true });
});

test("all Gemini chats reopen one persistent workspace without resetting edits or baseline", () => {
  const repo = fixtureRepo();
  const first = sandbox.createSession(repo, "Gemini A");
  const meta = sandbox.loadSession(first.id);
  const manifestBefore = fs.readFileSync(path.join(path.dirname(meta.workspace), "manifest.json"));
  sandbox.writeSandboxFile(repo, first.id, "src/hello.txt", "Gemini A's work\n");
  fs.writeFileSync(path.join(repo, "src/hello.txt"), "later checkout edit\n");
  const second = sandbox.createSession(repo, "Gemini B");
  const third = sandbox.createSession(fs.realpathSync(repo), "Gemini C");
  assert.equal(first.reused, false);
  assert.equal(second.reused, true);
  assert.equal(second.workspace_mode, "shared");
  assert.equal(second.id, first.id);
  assert.equal(third.id, first.id);
  assert.equal(second.label, "Gemini A");
  assert.equal(fs.readFileSync(path.join(meta.workspace, "src/hello.txt"), "utf8"), "Gemini A's work\n");
  assert.deepEqual(fs.readFileSync(path.join(path.dirname(meta.workspace), "manifest.json")), manifestBefore);
  assert.equal(fs.readFileSync(path.join(repo, "src/hello.txt"), "utf8"), "later checkout edit\n");
});

test("shared workspace survives a new broker process and canonical path aliases", (t) => {
  const repo = fixtureRepo();
  const first = sandbox.createSession(repo);
  const alias = path.join(os.tmpdir(), `earthcall-repo-alias-${first.id}`);
  fs.symlinkSync(repo, alias);
  t.after(() => fs.unlinkSync(alias));
  const modulePath = require.resolve("../../src/Singularity/Foreign/mcp/earthcall-sandbox.js");
  const result = execFileSync(process.execPath, ["-e", "console.log(JSON.stringify(require(process.argv[1]).createSession(process.argv[2], 'new process')))", modulePath, alias], { encoding: "utf8" });
  assert.equal(JSON.parse(result).id, first.id);
  assert.equal(JSON.parse(result).reused, true);
});

test("different checkouts retain distinct shared workspaces", () => {
  assert.notEqual(sandbox.createSession(fixtureRepo()).id, sandbox.createSession(fixtureRepo()).id);
});

test("ordinary session cleanup cannot delete shared edits", () => {
  const repo = fixtureRepo();
  const created = sandbox.createSession(repo);
  sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "keep everyone's work\n");
  assert.throws(() => sandbox.deleteSession(created.id), /shared Gemini workspace/);
  assert.match(sandbox.readSandboxFile(created.id, "src/hello.txt").content, /keep everyone's work/);
});

test("local adoption reuses a legacy workspace without copying or changing its baseline", () => {
  const repo = fixtureRepo();
  // Model the old on-disk session format, including its independent ID.
  const id = require("node:crypto").randomBytes(12).toString("hex");
  const root = path.join(state, "sandboxes", id);
  fs.mkdirSync(path.join(root, "workspace"), { recursive: true });
  fs.writeFileSync(path.join(root, "workspace", "unique.txt"), "unimported Gemini work\n");
  fs.writeFileSync(path.join(root, "manifest.json"), "{}");
  const meta = JSON.stringify({ id, source_root: fs.realpathSync(repo), label: "legacy", created_at: new Date().toISOString() });
  fs.writeFileSync(path.join(root, "session.json"), meta);
  assert.equal(sandbox.selectSharedSession(repo, id).id, id);
  assert.equal(sandbox.createSession(repo, "next chat").id, id);
  assert.equal(fs.readFileSync(path.join(root, "session.json"), "utf8"), meta);
  assert.equal(fs.readFileSync(path.join(root, "manifest.json"), "utf8"), "{}");
  assert.equal(fs.readFileSync(path.join(root, "workspace", "unique.txt"), "utf8"), "unimported Gemini work\n");
  assert.throws(() => sandbox.deleteSession(id), /shared Gemini workspace/);
  assert.throws(() => sandbox.selectSharedSession(fixtureRepo(), id), /different checkout/);
});

test("shared selection refuses silent replacement", () => {
  const repo = fixtureRepo();
  sandbox.createSession(repo);
  assert.throws(() => sandbox.selectSharedSession(repo, "a".repeat(24)), /already selected/);
});

test("copy errors clean only the new partial workspace and allow a safe retry", () => {
  const repo = fixtureRepo();
  const before = fs.readdirSync(path.join(state, "sandboxes")).sort();
  const original = fs.copyFileSync;
  try {
    fs.copyFileSync = () => { throw new Error("simulated copy failure"); };
    assert.throws(() => sandbox.createSession(repo), /simulated copy failure/);
  } finally { fs.copyFileSync = original; }
  assert.deepEqual(fs.readdirSync(path.join(state, "sandboxes")).sort(), before);
  assert.equal(sandbox.getSharedSession(repo), null);
  assert.equal(sandbox.createSession(repo).reused, false);
});

test("missing shared metadata refuses instead of creating another copy or deleting recovery", () => {
  const repo = fixtureRepo();
  const created = sandbox.createSession(repo);
  const root = path.dirname(sandbox.loadSession(created.id).workspace);
  fs.unlinkSync(path.join(root, "session.json"));
  const before = fs.readdirSync(path.join(state, "sandboxes")).sort();
  assert.throws(() => sandbox.createSession(repo), /Unknown sandbox/);
  assert.throws(() => sandbox.deleteSession(created.id), /Incomplete sandbox/);
  assert.deepEqual(fs.readdirSync(path.join(state, "sandboxes")).sort(), before);
  assert.equal(fs.readFileSync(path.join(root, "workspace", "src/hello.txt"), "utf8"), "hello\n");
});

test("generated builds and nested agent worktrees are excluded without hiding authored files", () => {
  const repo = fixtureRepo();
  for (const rel of [".claude/worktrees/old", ".codex/worktrees/old", "build_release", "build-custom", "scratch/recovery/retained", ".claude/commands", "src/worktrees"]) {
    fs.mkdirSync(path.join(repo, rel), { recursive: true });
    fs.writeFileSync(path.join(repo, rel, "file.txt"), rel);
  }
  fs.writeFileSync(path.join(repo, "build-custom", "CMakeCache.txt"), "generated");
  const created = sandbox.createSession(repo);
  const { workspace } = sandbox.loadSession(created.id);
  for (const rel of [".claude/worktrees", ".codex/worktrees", "build_release", "build-custom", "scratch/recovery"]) {
    assert.equal(fs.existsSync(path.join(workspace, rel)), false, rel);
  }
  assert.equal(fs.existsSync(path.join(workspace, ".claude/commands/file.txt")), true);
  assert.equal(fs.existsSync(path.join(workspace, "src/worktrees/file.txt")), true);
});

test("two broker processes do not create two workspaces for the same checkout", async () => {
  const repo = fixtureRepo();
  const modulePath = require.resolve("../../src/Singularity/Foreign/mcp/earthcall-sandbox.js");
  const worker = `const fs=require('fs'),copy=fs.copyFileSync;fs.copyFileSync=(...a)=>{Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,50);return copy(...a)};try{console.log(JSON.stringify(require(process.argv[1]).createSession(process.argv[2])))}catch(e){console.log(JSON.stringify({error:e.message}))}`;
  function run() {
    return new Promise((resolve, reject) => {
      const child = spawn(process.execPath, ["-e", worker, modulePath, repo]);
      let output = "";
      child.stdout.on("data", (data) => { output += data; });
      child.on("error", reject);
      child.on("close", (code) => code ? reject(new Error(`worker exit ${code}`)) : resolve(JSON.parse(output)));
    });
  }
  const results = await Promise.all([run(), run()]);
  const created = results.find((result) => result.id);
  assert.ok(created);
  for (const result of results) {
    if (result.error) assert.match(result.error, /being initialized/);
    else assert.equal(result.id, created.id);
  }
  assert.equal(sandbox.createSession(repo).id, created.id);
  const matching = fs.readdirSync(path.join(state, "sandboxes")).filter((id) => {
    const file = path.join(state, "sandboxes", id, "session.json");
    return fs.existsSync(file) && JSON.parse(fs.readFileSync(file)).source_root === fs.realpathSync(repo);
  });
  assert.deepEqual(matching, [created.id]);
});

test("independent MCP clients share edits and cannot discard the shared workspace", { timeout: 15000 }, async (t) => {
  const { Client } = require("@modelcontextprotocol/sdk/client/index.js");
  const { StreamableHTTPClientTransport } = require("@modelcontextprotocol/sdk/client/streamableHttp.js");
  const repo = fixtureRepo();
  const token = require("node:crypto").randomBytes(24).toString("hex");
  const child = spawn(process.execPath, [path.resolve(__dirname, "../../scripts/mcp-gemini-server.js")], {
    env: { ...process.env, EARTHCALL_MCP_ROOT: repo, EARTHCALL_MCP_HOST: "127.0.0.1", EARTHCALL_MCP_PORT: "0", EARTHCALL_MCP_TOKEN: token },
    stdio: ["ignore", "ignore", "pipe"],
  });
  t.after(async () => {
    if (child.exitCode === null && child.signalCode === null) {
      child.kill("SIGTERM");
      await new Promise((resolve) => child.once("close", resolve));
    }
  });
  const port = await new Promise((resolve, reject) => {
    let logs = "";
    const timer = setTimeout(() => reject(new Error("MCP fixture did not listen")), 5000);
    child.stderr.on("data", (data) => {
      logs += data;
      const match = logs.match(/listening at http:\/\/127\.0\.0\.1:(\d+)\/mcp/);
      if (match) { clearTimeout(timer); resolve(match[1]); }
    });
    child.on("error", (error) => { clearTimeout(timer); reject(error); });
    child.on("exit", (code) => { clearTimeout(timer); reject(new Error(`MCP fixture exited ${code}: ${logs.slice(-1500)}`)); });
  });
  async function connect(name) {
    const client = new Client({ name, version: "1.0" });
    await client.connect(new StreamableHTTPClientTransport(new URL(`http://127.0.0.1:${port}/mcp?token=${token}`)));
    return client;
  }
  async function call(client, name, args) {
    const result = await client.callTool({ name, arguments: args });
    return { ...result, value: JSON.parse(result.content[0].text) };
  }
  const first = await connect("Gemini A");
  t.after(() => first.close());
  const opened = await call(first, "earthcall_sandbox_create", { label: "Gemini A" });
  assert.equal(opened.isError, undefined);
  await call(first, "earthcall_sandbox_write_file", { session_id: opened.value.id, path: "src/hello.txt", content: "A's work survives the chat\n" });
  await first.close();
  const second = await connect("Gemini B");
  t.after(() => second.close());
  const reopened = await call(second, "earthcall_sandbox_create", { label: "Gemini B" });
  assert.equal(reopened.value.id, opened.value.id);
  assert.equal(reopened.value.reused, true);
  const read = await call(second, "earthcall_sandbox_read_file", { session_id: reopened.value.id, path: "src/hello.txt" });
  assert.match(read.value.content, /A's work survives the chat/);
  const discard = await call(second, "earthcall_sandbox_discard", { session_id: reopened.value.id });
  assert.equal(discard.isError, true);
  assert.match(discard.value.error, /shared Gemini workspace/);
  assert.equal(fs.readFileSync(path.join(repo, "src/hello.txt"), "utf8"), "hello\n");
  const health = await fetch(`http://127.0.0.1:${port}/healthz`).then((response) => response.json());
  assert.equal(health.sandbox.workspace_mode, "shared");
});

test("sandbox session copies working tree but excludes build/git style directories", () => {
  const repo = fixtureRepo();
  fs.mkdirSync(path.join(repo, "build"));
  fs.writeFileSync(path.join(repo, "build", "huge.bin"), "nope");
  const created = sandbox.createSession(repo, "test");
  const loaded = sandbox.loadSession(created.id);
  assert.equal(fs.readFileSync(path.join(loaded.workspace, "src", "hello.txt"), "utf8"), "hello\n");
  assert.equal(fs.existsSync(path.join(loaded.workspace, "build")), false);
  assert.equal(fs.existsSync(path.join(loaded.workspace, ".env")), false);
  assert.equal(fs.existsSync(path.join(loaded.workspace, "private.key")), false);
  assert.equal(fs.existsSync(path.join(loaded.workspace, ".env.example")), true);
});

test("default sandbox file edit is automatic and never changes source repo", () => {
  const repo = fixtureRepo("auto_except_review", "auto_sandbox");
  const created = sandbox.createSession(repo, "edit");
  const result = sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "changed\n");
  assert.equal(result.status, "written");
  assert.equal(result.host_repo_modified, false);
  assert.equal(fs.readFileSync(path.join(repo, "src", "hello.txt"), "utf8"), "hello\n");
  assert.equal(sandbox.readSandboxFile(created.id, "src/hello.txt").content, "1: changed\n2: ");
});

test("manual file mode emits local approval and exact approval can be consumed", () => {
  const repo = fixtureRepo("auto_except_review", "manual");
  const created = sandbox.createSession(repo, "manual");
  const pending = sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "approved later\n");
  assert.equal(pending.status, "approval_required");
  const file = sandbox._internal.approvalPath(pending.approval_id);
  const record = JSON.parse(fs.readFileSync(file, "utf8"));
  record.status = "approved";
  fs.writeFileSync(file, JSON.stringify(record, null, 2));
  const done = sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "approved later\n", pending.approval_id);
  assert.equal(done.status, "written");
  assert.throws(() => sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "different content\n", pending.approval_id), /does not match|consumed/);
});

test("sandbox diff reports workspace-only edits", () => {
  const repo = fixtureRepo();
  const created = sandbox.createSession(repo, "diff");
  sandbox.writeSandboxFile(repo, created.id, "src/hello.txt", "hello\nworld\n");
  sandbox.writeSandboxFile(repo, created.id, "src/new.txt", "new\n");
  const diff = sandbox.sandboxDiff(created.id, "src");
  assert.ok(diff.changed_files.some((x) => x.path === "src/hello.txt" && x.status === "modified"));
  assert.ok(diff.changed_files.some((x) => x.path === "src/new.txt" && x.status === "added"));
  assert.match(diff.diff, /\+world/);
});

test("command review creates approval before Docker is touched", async () => {
  const repo = fixtureRepo("auto_except_review", "auto_sandbox");
  const created = sandbox.createSession(repo, "command-review");
  const result = await sandbox.runDocker(repo, created.id, ["rm", "-rf", "tmp"], ".");
  assert.equal(result.status, "approval_required");
  assert.ok(result.reasons.some((r) => r === "program:rm"));
});

test("workspace path traversal is rejected", () => {
  const repo = fixtureRepo();
  const created = sandbox.createSession(repo, "jail");
  assert.throws(() => sandbox.readSandboxFile(created.id, "../outside"), /escapes/);
});


test("auto-approved command is wrapped in the hard Docker capability cage", async () => {
  const repo = fixtureRepo("auto", "auto_sandbox");
  const created = sandbox.createSession(repo, "fake-docker");
  const fakeBin = fs.mkdtempSync(path.join(os.tmpdir(), "earthcall-fake-docker-"));
  const fakeDocker = path.join(fakeBin, "docker");
  fs.writeFileSync(fakeDocker, `#!/usr/bin/env bash\nif [ "$1" = "image" ] && [ "$2" = "inspect" ]; then exit 0; fi\nprintf '%s\\n' "$@"\n`, { mode: 0o755 });
  const oldPath = process.env.PATH;
  process.env.PATH = `${fakeBin}:${oldPath}`;
  try {
    const result = await sandbox.runDocker(repo, created.id, ["node", "--version"], ".", 5);
    assert.equal(result.status, "completed");
    assert.equal(result.exit_code, 0);
    assert.match(result.stdout, /--network\nnone/);
    assert.match(result.stdout, /--read-only/);
    assert.match(result.stdout, /--cap-drop\nALL/);
    assert.match(result.stdout, /no-new-privileges=true/);
    assert.match(result.stdout, /--pull=never/);
    assert.match(result.stdout, /node\n--version/);
    assert.doesNotMatch(result.stdout, /docker\.sock/);
    assert.equal(result.network, "none");
    assert.equal(result.host_repo_writable, false);
  } finally {
    process.env.PATH = oldPath;
  }
});

const importScript = path.resolve(__dirname, "../../scripts/earthcall-sandbox-import.js");

function importFixture(t) {
  const repo = fixtureRepo();
  t.after(() => fs.rmSync(repo, { recursive: true, force: true }));
  function git(...args) {
    return execFileSync("git", ["-c", "core.fsmonitor=false", ...args], { cwd: repo, encoding: "utf8" });
  }
  git("init", "-q");
  fs.writeFileSync(path.join(repo, ".gitignore"), "generated/\n");
  fs.chmodSync(path.join(repo, "scripts/build.sh"), 0o755);
  fs.writeFileSync(path.join(repo, "src/remove me.txt"), "remove me\n");
  git("add", ".");
  fs.appendFileSync(path.join(repo, "src/hello.txt"), "Zach's pre-existing edit\n");
  const { id } = sandbox.createSession(repo, "test handoff");
  const { workspace } = sandbox.loadSession(id);
  t.after(() => sandbox.deleteSession(id, { allowShared: true }));
  function cli(...args) {
    return spawnSync(process.execPath, [importScript, ...args], {
      cwd: repo, encoding: "utf8", env: process.env,
    });
  }
  return { repo, workspace, id, git, cli };
}

test("local shared commands and companion listing refer to the same persistent workspace", (t) => {
  const { id, cli, workspace } = importFixture(t);
  fs.writeFileSync(path.join(workspace, "src/hello.txt"), "both chats see this\n");
  const opened = cli("--json", "shared");
  assert.equal(opened.status, 0, opened.stderr);
  assert.equal(JSON.parse(opened.stdout).id, id);
  assert.equal(JSON.parse(opened.stdout).reused, true);
  const selected = cli("--json", "use-shared", id);
  assert.equal(selected.status, 0, selected.stderr);
  const listed = cli("--json", "list");
  assert.equal(listed.status, 0, listed.stderr);
  assert.equal(JSON.parse(listed.stdout).find((session) => session.id === id).shared, true);
  assert.equal(fs.readFileSync(path.join(workspace, "src/hello.txt"), "utf8"), "both chats see this\n");
});

test("local import previews and transfers only sandbox changes without staging", (t) => {
  const { repo, workspace, id, git, cli } = importFixture(t);
  const indexBefore = git("ls-files", "--stage");
  const hello = path.join(repo, "src/hello.txt");
  const hostBackup = fs.readFileSync(hello, "utf8");
  const incoming = hostBackup + "Gemini's edit\n";
  sandbox.writeSandboxFile(repo, id, "src/hello.txt", incoming);
  sandbox.writeSandboxFile(repo, id, "scripts/build.sh", "echo updated\n");
  fs.unlinkSync(path.join(workspace, "src/remove me.txt"));
  const asset = Buffer.from([0, 255, 17, 31, 202, 42]);
  fs.writeFileSync(path.join(workspace, "asset copy.bin"), asset);
  fs.mkdirSync(path.join(workspace, "generated"));
  fs.writeFileSync(path.join(workspace, "generated/log.txt"), "generated\n");
  // A checkout-only edit to an untouched sandbox file must never be reverted.
  const policy = path.join(repo, "config/earthcall-gemini-sandbox-policy.json");
  fs.appendFileSync(policy, "\n");
  const localPolicy = fs.readFileSync(policy, "utf8");

  assert.match(cli("list").stdout, new RegExp(id));
  const preview = cli("preview", "test handoff");
  assert.equal(preview.status, 0, preview.stderr);
  assert.match(preview.stdout, /\+Gemini's edit/);
  assert.match(preview.stdout, /deleted file mode/);
  assert.match(preview.stdout, /GIT binary patch/);
  assert.doesNotMatch(preview.stdout, /generated\/log|earthcall-gemini-sandbox-policy/);
  assert.equal(fs.readFileSync(hello, "utf8"), hostBackup);

  const applied = cli("apply", id);
  assert.equal(applied.status, 0, applied.stderr);
  assert.equal(fs.readFileSync(hello, "utf8"), incoming);
  assert.equal(fs.readFileSync(path.join(repo, "scripts/build.sh"), "utf8"), "echo updated\n");
  assert.ok(fs.statSync(path.join(repo, "scripts/build.sh")).mode & 0o100);
  assert.deepEqual(fs.readFileSync(path.join(repo, "asset copy.bin")), asset);
  assert.equal(fs.existsSync(path.join(repo, "src/remove me.txt")), false);
  assert.equal(fs.existsSync(path.join(repo, "generated")), false);
  assert.equal(fs.readFileSync(policy, "utf8"), localPolicy);
  assert.equal(git("ls-files", "--stage"), indexBefore);
  assert.match(cli("apply", id).stdout, /No sandbox changes/);
  assert.equal(fs.readFileSync(path.join(workspace, "src/hello.txt"), "utf8"), incoming);
});

test("local import refuses a batch with overlaps and supports selecting unaffected paths", (t) => {
  const { repo, workspace, id, cli } = importFixture(t);
  fs.writeFileSync(path.join(workspace, "src/hello.txt"), "sandbox edit\n");
  fs.writeFileSync(path.join(repo, "src/hello.txt"), "intervening checkout edit\n");
  fs.writeFileSync(path.join(workspace, "src/ready.txt"), "ready\n");
  const blocked = cli("apply", id);
  assert.equal(blocked.status, 1);
  assert.match(blocked.stderr, /src\/hello.txt.*checkout differs/);
  assert.equal(fs.existsSync(path.join(repo, "src/ready.txt")), false);
  const applied = cli("apply", id, "--", "src/ready.txt");
  assert.equal(applied.status, 0, applied.stderr);
  assert.equal(fs.readFileSync(path.join(repo, "src/ready.txt"), "utf8"), "ready\n");
  assert.equal(fs.readFileSync(path.join(repo, "src/hello.txt"), "utf8"), "intervening checkout edit\n");
  assert.equal(cli("apply", id, "--", "../elsewhere").status, 1);
});

test("local import refuses checkout symlinks and a different checkout", (t) => {
  const { repo, workspace, id, cli } = importFixture(t);
  const outside = fs.mkdtempSync(path.join(os.tmpdir(), "earthcall-import-outside-"));
  t.after(() => fs.rmSync(outside, { recursive: true, force: true }));
  execFileSync("git", ["init", "-q", outside]);
  fs.mkdirSync(path.join(workspace, "linked"));
  fs.writeFileSync(path.join(workspace, "linked", "new.txt"), "escape\n");
  fs.symlinkSync(outside, path.join(repo, "linked"), "dir");
  assert.equal(cli("apply", id).status, 1);
  assert.equal(fs.existsSync(path.join(outside, "new.txt")), false);
  const wrong = spawnSync(process.execPath, [importScript, "apply", id], { cwd: outside, encoding: "utf8" });
  assert.equal(wrong.status, 1);
  assert.match(wrong.stderr, /belongs to/);
});

test("Mac companion applies only the patch returned by its preview", (t) => {
  const { repo, workspace, id, cli } = importFixture(t);
  const incoming = path.join(workspace, "reviewed.txt");
  const destination = path.join(repo, "reviewed.txt");
  fs.writeFileSync(incoming, "original preview\n");
  const listing = JSON.parse(cli("--json", "list").stdout);
  assert.ok(listing.some((session) => session.id === id && session.source_root === fs.realpathSync(repo)));
  const first = JSON.parse(cli("--json", "preview", id).stdout);
  assert.match(first.diff, /\+original preview/);

  fs.writeFileSync(incoming, "updated after preview\n");
  const refused = cli("apply", id, "--expected-diff", first.digest);
  assert.equal(refused.status, 1);
  assert.match(refused.stderr, /differ from the reviewed preview/);
  assert.equal(fs.existsSync(destination), false);

  const second = JSON.parse(cli("--json", "preview", id).stdout);
  assert.notEqual(second.digest, first.digest);
  const applied = cli("apply", id, "--expected-diff", second.digest);
  assert.equal(applied.status, 0, applied.stderr);
  assert.equal(fs.readFileSync(destination, "utf8"), "updated after preview\n");
  assert.deepEqual(JSON.parse(cli("--json", "preview", id).stdout), { diff: "", digest: null });
});

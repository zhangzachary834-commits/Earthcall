#include "Singularity/Storage/FileWatcher.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Storage/VirtualFileSystem.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ECA.hpp"

#include <filesystem>
#include <fstream>
#include <cstdio>
#include <cassert>
#include <string>
#include <thread>
#include <chrono>

namespace fs = std::filesystem;
using namespace Singularity::Storage;

namespace {

int g_failures = 0;

void check(bool condition, const std::string& desc) {
    if (!condition) {
        std::printf("  FAILED: %s\n", desc.c_str());
        ++g_failures;
    } else {
        std::printf("  ok: %s\n", desc.c_str());
    }
    std::fflush(stdout);
}

} // namespace

int main() {
    std::printf("Running file_watcher_test...\n");
    std::fflush(stdout);

    // WITNESS DOCUMENTATION:
    // What the old test could prove:
    //   That setting watcher.watchPath via property write called rescanBaseline(),
    //   allowing FileWatcher to track subsequent file modifications, creations, and deletions.
    // What the old test could NOT prove:
    //   That the production boot path (syncRegister without an explicit watchPath property write)
    //   established a baseline scan upon registration, preventing the first runtime tick()
    //   from firing false "file-created" events for every pre-existing file on disk.

    LawManager laws;
    VirtualFileSystem::syncRegister(laws);
    FileWatcher::syncRegister(laws);

    FileWatcher* watcher = FileWatcher::find(laws);
    check(watcher != nullptr, "FileWatcher first mover registered successfully");

    if (!watcher) return 1;

    // Prepare clean sandbox directory for watching
    fs::path watchDir = fs::path("saves") / "test_watcher_sandbox";
    std::error_code ec;
    fs::remove_all(watchDir, ec);
    fs::create_directories(watchDir, ec);

    // Seed with two baseline files
    fs::path fileA = watchDir / "shader.wgsl";
    fs::path fileB = watchDir / "rules.json";
    {
        std::ofstream a(fileA);
        a << "@vertex fn vs() -> vec4f { return vec4f(0); }\n";
        std::ofstream b(fileB);
        b << "{\"version\": 1}\n";
    }

    // Configure FileWatcher to watch the sandbox
    lawSetValue(*watcher, PropertyPath::parse("watcher.watchPath"), PropertyValue(watchDir.string()));
    lawSetValue(*watcher, PropertyPath::parse("watcher.pollIntervalMs"), PropertyValue(50.0));

    PropertyValue val;
    lawGetValue(*watcher, PropertyPath::parse("watcher.filesTracked"), val);
    check(std::get<double>(val) == 2.0, "FileWatcher initialized baseline tracking 2 files");

    // -----------------------------------------------------------------------
    // Case 1: Detect File Modification ("file-modified" edge event)
    // -----------------------------------------------------------------------
    std::string receivedPath;
    std::string receivedType;
    watcher->addCallback([&](const std::string& path, const std::string& type) {
        receivedPath = path;
        receivedType = type;
    });

    // Listen to EventBus for ECA::Event
    int ecaModifiedCount = 0;
    Core::EventBus::instance().subscribe<ECA::Event>([&](const ECA::Event& ev) {
        if (ev.type == "file-modified") {
            ++ecaModifiedCount;
        }
    });

    // Sleep 15ms so filesystem timestamp shifts reliably
    std::this_thread::sleep_for(std::chrono::milliseconds(20));

    // Modify fileA
    {
        std::ofstream a(fileA, std::ios::app);
        a << "// live hot-reloaded comment\n";
    }

    watcher->checkNow();

    check(receivedType == "file-modified", "Hot-reload callback caught 'file-modified' event");
    check(receivedPath == fileA.lexically_normal().string(), "Callback reported accurate modified filepath");
    check(ecaModifiedCount == 1, "EventBus delivered ECA::Event('file-modified') on transition edge");

    lawGetValue(*watcher, PropertyPath::parse("watcher.lastEventType"), val);
    check(std::get<std::string>(val) == "file-modified", "watcher.lastEventType is 'file-modified'");

    // -----------------------------------------------------------------------
    // Case 2: Detect New File Creation ("file-created" event)
    // -----------------------------------------------------------------------
    receivedType.clear();
    receivedPath.clear();
    fs::path fileC = watchDir / "new_model.obj";
    {
        std::ofstream c(fileC);
        c << "v 0 0 0\nv 1 1 1\n";
    }

    watcher->checkNow();

    check(receivedType == "file-created", "FileWatcher detected 'file-created' edge event");
    check(receivedPath == fileC.lexically_normal().string(), "Reported new created file path accurately");

    lawGetValue(*watcher, PropertyPath::parse("watcher.filesTracked"), val);
    check(std::get<double>(val) == 3.0, "watcher.filesTracked increased to 3 files");

    // -----------------------------------------------------------------------
    // Case 3: Detect File Deletion ("file-deleted" event)
    // -----------------------------------------------------------------------
    receivedType.clear();
    receivedPath.clear();
    fs::remove(fileC, ec);

    watcher->checkNow();

    check(receivedType == "file-deleted", "FileWatcher detected 'file-deleted' event");
    check(receivedPath == fileC.lexically_normal().string(), "Reported deleted file path accurately");

    lawGetValue(*watcher, PropertyPath::parse("watcher.filesTracked"), val);
    check(std::get<double>(val) == 2.0, "watcher.filesTracked decremented back to 2 files");

    // -----------------------------------------------------------------------
    // Case 4: Extension Filter (.wgsl only)
    // -----------------------------------------------------------------------
    lawSetValue(*watcher, PropertyPath::parse("watcher.filterExtension"), PropertyValue(std::string(".wgsl")));
    watcher->rescanBaseline();

    lawGetValue(*watcher, PropertyPath::parse("watcher.filesTracked"), val);
    check(std::get<double>(val) == 1.0, "With .wgsl filter, only 1 file is tracked");

    // Case 5: exercise the runtime tick path and the authored checkNow trigger.
    receivedType.clear();
    receivedPath.clear();
    lawSetValue(*watcher, PropertyPath::parse("watcher.filterExtension"), PropertyValue(std::string("")));
    watcher->rescanBaseline();
    lawSetValue(*watcher, PropertyPath::parse("watcher.pollIntervalMs"), PropertyValue(100.0));

    // Establish a fresh poll timestamp before creating the file so this gate
    // assertion does not depend on time spent in earlier test cases.
    watcher->tick();
    receivedType.clear();
    receivedPath.clear();

    fs::path fileD = watchDir / "tick_test.txt";
    {
        std::ofstream d(fileD);
        d << "runtime tick test\\n";
    }

    watcher->tick();
    check(receivedType.empty(), "tick() is gated before pollIntervalMs elapses");
    std::this_thread::sleep_for(std::chrono::milliseconds(110));
    watcher->tick();
    check(receivedType == "file-created", "tick() detected file creation after poll interval");
    check(receivedPath == fileD.lexically_normal().string(), "tick() reported accurate file path");

    receivedType.clear();
    receivedPath.clear();
    fs::remove(fileD, ec);
    lawSetValue(*watcher, PropertyPath::parse("watcher.checkNow"), PropertyValue(true));
    check(receivedType == "file-deleted", "watcher.checkNow property triggers immediate scan");

    // Case 6: a whole-Data-Home watch prunes integration workspace copies,
    // while save metadata and explicit sandbox watches remain observable.
    const auto previousRoot = SaveSystem::saveRoot();
    const fs::path isolatedRoot = fs::absolute(watchDir / "data-home");
    const fs::path authoredFile = isolatedRoot / "zones" / "witness.ecform";
    const fs::path sandboxFile =
        isolatedRoot / "gemini-mcp" / "sandboxes" / "trial" / "file.txt";
    const fs::path approvalFile =
        isolatedRoot / "gemini-mcp" / "approvals" / "approval.json";
    for (const auto& path : {authoredFile, sandboxFile, approvalFile}) {
        fs::create_directories(path.parent_path());
        std::ofstream(path) << "baseline";
    }
    SaveSystem::setSaveRoot(isolatedRoot.string());
    {
        FileWatcher dataWatcher;
        dataWatcher.rescanBaseline();
        lawGetValue(dataWatcher, PropertyPath::parse("watcher.filesTracked"), val);
        check(std::get<double>(val) == 2.0,
              "whole Data Home tracks authored files and approval metadata");

        int callbacks = 0;
        dataWatcher.addCallback([&](const std::string& path, const std::string& type) {
            ++callbacks;
            receivedPath = path;
            receivedType = type;
        });
        receivedPath.clear();
        receivedType.clear();
        std::ofstream(authoredFile, std::ios::app) << " authored edit";
        std::ofstream(sandboxFile, std::ios::app) << " sandbox edit";
        dataWatcher.checkNow();
        check(callbacks == 1 && receivedPath == authoredFile.string() &&
                  receivedType == "file-modified",
              "ordinary save edits publish while sandbox work stays outside the default scan");

        lawSetValue(dataWatcher, PropertyPath::parse("watcher.watchPath"),
                    PropertyValue(std::string("save://gemini-mcp/sandboxes")));
        callbacks = 0;
        receivedPath.clear();
        std::ofstream(sandboxFile, std::ios::app) << " explicit watch edit";
        dataWatcher.checkNow();
        check(callbacks == 1 && receivedPath == sandboxFile.string() &&
                  receivedType == "file-modified",
              "explicit sandbox watches retain change detection");
    }
    SaveSystem::setSaveRoot(previousRoot);

    // Clean up
    fs::remove_all(watchDir, ec);

    // -----------------------------------------------------------------------
    // Case 6: Production Registration Path & Baseline Pre-existing Files Witness
    // -----------------------------------------------------------------------
    fs::path prodDir = fs::path("saves") / "test_watcher_prod_sandbox";
    fs::remove_all(prodDir, ec);
    fs::create_directories(prodDir, ec);

    // Seed directory with pre-existing files BEFORE FileWatcher registration
    fs::path existingFile1 = prodDir / "existing_a.json";
    fs::path existingFile2 = prodDir / "existing_b.wgsl";
    {
        std::ofstream f1(existingFile1); f1 << "{\"baseline\": true}\n";
        std::ofstream f2(existingFile2); f2 << "// baseline shader\n";
    }

    LawManager prodLaws;
    VirtualFileSystem::syncRegister(prodLaws);

    // Create watcher via syncRegister (which defaults to watchPath "saves", containing prodDir).
    // Do NOT call lawSetValue for watcher.watchPath — this tests the real boot path.
    FileWatcher::syncRegister(prodLaws);
    FileWatcher* prodWatcher = FileWatcher::find(prodLaws);
    check(prodWatcher != nullptr, "Production path FileWatcher registered");

    if (prodWatcher) {
        lawSetValue(*prodWatcher, PropertyPath::parse("watcher.pollIntervalMs"), PropertyValue(20.0));

        // Track events published during the initial tick
        int initialCreatedEvents = 0;
        Core::EventBus::instance().subscribe<ECA::Event>([&](const ECA::Event& ev) {
            if (ev.subject == prodWatcher && ev.type == "file-created") {
                ++initialCreatedEvents;
            }
        });

        std::this_thread::sleep_for(std::chrono::milliseconds(30));
        prodWatcher->tick();

        check(initialCreatedEvents == 0,
              "Initial tick() on pre-existing files publishes 0 false 'file-created' events");

        // Verify that subsequent file creation IS detected
        fs::path runtimeFile = prodDir / "runtime_new.txt";
        {
            std::ofstream rf(runtimeFile);
            rf << "runtime file\n";
        }

        std::this_thread::sleep_for(std::chrono::milliseconds(30));
        prodWatcher->tick();

        check(initialCreatedEvents == 1,
              "Subsequent runtime file creation correctly publishes 1 'file-created' event");
    }

    fs::remove_all(prodDir, ec);

    if (g_failures > 0) {
        std::printf("file_watcher_test: FAILED (%d failures)\n", g_failures);
        return 1;
    }

    std::printf("file_watcher_test: ALL OK (all 6 cases passed)\n");
    return 0;
}

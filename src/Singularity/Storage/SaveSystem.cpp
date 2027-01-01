#include "Singularity/Storage/IdentityGroup.hpp"
#include <mutex>
#include "Singularity/Storage/FieldArchive.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Storage/Serialization/BinarySerializer.hpp"
#include <filesystem>
#include <fstream>
#include <ctime>
#include <iostream>
#include <algorithm>
#include <chrono>
#include <sstream>
#include <iomanip>
#include <map>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#if !defined(__EMSCRIPTEN__) && !defined(_WIN32)
#include "Singularity/Storage/FileChannel.hpp"
#include <sys/stat.h>
#include <cerrno>
#include <fcntl.h>
#include <spawn.h>
#include <sys/wait.h>
#include <unistd.h>
extern char** environ;
#endif
#include <unordered_map>
#include <unordered_set>
#include "Singularity/Storage/CloudStorage.hpp"
#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.hpp"
#include "Identity/FirstMoverRegister.hpp"
#include "Singularity/Storage/MigrationFramework.hpp"
#include <zlib.h>
#include <thread>
#include <atomic>

namespace SaveSystem {

#ifdef EARTHCALL_TEST_PUBLICATION_BOUNDARY
// Supplied only by a separately linked test executable. No runtime switch.
void testPublicationBoundary(const std::filesystem::path&, bool published);
#endif

namespace {
std::string g_saveRoot;

// One compatibility order for discovery and loading, without changing any
// stored bytes. Catalogs pass the actual directory entry, preserving its key.
std::filesystem::path resolveIdentityFile(const std::filesystem::path& directory,
                                          const char* stem) {
    for (const char* extension : {".ecsave", ".ecform", ".json"}) {
        const auto path = directory / (std::string(stem) + extension);
        std::error_code ec;
        if (!std::filesystem::is_regular_file(path, ec)) continue;
        const auto size = std::filesystem::file_size(path, ec);
        if (!ec && size > 0) return path;
    }
    return directory / (std::string(stem) + ".ecsave");
}
}

#ifdef __EMSCRIPTEN__
static void ensureIdbMounted();
static void syncIdb();
#endif

void setSaveRoot(const std::string& absoluteSavesDir) {
    g_saveRoot = absoluteSavesDir;
}

std::string saveRoot() {
    return g_saveRoot;
}

std::filesystem::path rootPath() {
    return g_saveRoot.empty() ? std::filesystem::path("saves")
                              : std::filesystem::path(g_saveRoot);
}

std::filesystem::path platformDataHome() {
    namespace fs = std::filesystem;
    auto envPath = [](const char* name) -> fs::path {
        const char* v = std::getenv(name);
        return (v && *v) ? fs::path(v) : fs::path{};
    };
    if (auto p = envPath("EARTHCALL_DATA"); !p.empty()) return p;
#if defined(__EMSCRIPTEN__)
    return {}; // IDBFS owns persistence in the browser
#elif defined(_WIN32)
    if (auto p = envPath("APPDATA"); !p.empty()) return p / "Earthcall";
    return {};
#elif defined(__APPLE__)
    if (auto p = envPath("HOME"); !p.empty())
        return p / "Library" / "Application Support" / "Earthcall";
    return {};
#else
    if (auto p = envPath("XDG_DATA_HOME"); !p.empty()) return p / "earthcall";
    if (auto p = envPath("HOME"); !p.empty()) return p / ".local" / "share" / "earthcall";
    return {};
#endif
}

namespace {
// argv only, never a shell: the home path comes from $HOME/$EARTHCALL_DATA.
bool runQuietly(const std::vector<std::string>& args) {
#if defined(__EMSCRIPTEN__) || defined(_WIN32)
    (void)args;
    return false;
#else
    std::vector<char*> argv;
    for (const auto& a : args) argv.push_back(const_cast<char*>(a.c_str()));
    argv.push_back(nullptr);
    posix_spawn_file_actions_t actions;
    posix_spawn_file_actions_init(&actions);
    posix_spawn_file_actions_addopen(&actions, STDOUT_FILENO, "/dev/null", O_WRONLY, 0);
    posix_spawn_file_actions_addopen(&actions, STDERR_FILENO, "/dev/null", O_WRONLY, 0);
    pid_t pid = 0;
    const int rc = posix_spawnp(&pid, argv[0], &actions, nullptr, argv.data(), environ);
    posix_spawn_file_actions_destroy(&actions);
    if (rc != 0) return false;
    int status = 0;
    if (waitpid(pid, &status, 0) < 0) return false;
    return WIFEXITED(status) && WEXITSTATUS(status) == 0;
#endif
}
// The regular files under a save entry, which may itself be one file. Dotfiles
// (.DS_Store) belong to the desktop, not to what anyone authored.
std::vector<std::filesystem::path> entryFiles(const std::filesystem::path& entry) {
    namespace fs = std::filesystem;
    std::vector<fs::path> files;
    std::error_code ec;
    if (fs::is_regular_file(entry, ec)) {
        files.push_back(entry);
        return files;
    }
    for (fs::recursive_directory_iterator it(entry, fs::directory_options::skip_permission_denied, ec), end;
         !ec && it != end; it.increment(ec)) {
        if (it->path().filename().string().rfind('.', 0) == 0) continue;
        std::error_code fileEc;
        if (it->is_regular_file(fileEc)) files.push_back(it->path());
    }
    return files;
}

bool sameBytes(const std::filesystem::path& a, const std::filesystem::path& b) {
    std::error_code ec;
    const auto sizeA = std::filesystem::file_size(a, ec);
    if (ec) return false;
    const auto sizeB = std::filesystem::file_size(b, ec);
    if (ec || sizeA != sizeB) return false;
    std::ifstream inA(a, std::ios::binary), inB(b, std::ios::binary);
    if (!inA || !inB) return false;
    std::array<char, 65536> bufA{}, bufB{};
    while (inA && inB) {
        inA.read(bufA.data(), static_cast<std::streamsize>(bufA.size()));
        inB.read(bufB.data(), static_cast<std::streamsize>(bufB.size()));
        if (inA.gcount() != inB.gcount()) return false;
        if (std::memcmp(bufA.data(), bufB.data(), static_cast<std::size_t>(inA.gcount())) != 0) return false;
    }
    return true;
}

// True when the checkout's copy of an entry has a later file date than everything
// in the home's copy and its bytes differ: possibly an authored update that has not
// arrived. Only possibly: a git operation also moves file dates, and an older snapshot
// can then look newer, so this reports and never decides. An entry the Person edited
// later, or one with the same bytes, is not reported.
bool checkoutEntryIsUndelivered(const std::filesystem::path& src,
                                const std::filesystem::path& dst) {
    namespace fs = std::filesystem;
    const auto newest = [](const std::vector<fs::path>& files) {
        fs::file_time_type latest = fs::file_time_type::min();
        for (const auto& f : files) {
            std::error_code ec;
            const auto t = fs::last_write_time(f, ec);
            if (!ec && t > latest) latest = t;
        }
        return latest;
    };
    const auto srcFiles = entryFiles(src);
    if (newest(srcFiles) <= newest(entryFiles(dst))) return false;
    std::error_code ec;
    const bool srcIsFile = fs::is_regular_file(src, ec);
    for (const auto& f : srcFiles) {
        const fs::path counterpart = srcIsFile ? dst : dst / fs::relative(f, src, ec);
        if (!sameBytes(f, counterpart)) return true;
    }
    return false;
}

// Seed newly authored checkout identities (zones, materials, laws, worlds) into
// an already-migrated data home. An entry the home already holds is the Person's
// and is never touched, whatever it is named: a list of showcase names used to be
// deleted and re-copied here, erasing in-app authoring on every call. This runs
// at boot and again whenever Zones are listed. `undelivered`, when given, collects
// entries whose checkout copy is a newer, different version, so that update is
// reported instead of arriving by erasure or disappearing silently. Install those
// deliberately: docs/architecture/law/FIRST_MOVER_AUTHORING.md section 7 rule 8.
void seedMissingCheckoutIdentities(const std::filesystem::path& home,
                                   const std::filesystem::path& checkoutSaves,
                                   std::vector<std::string>* undelivered = nullptr) {
    namespace fs = std::filesystem;
    std::error_code ec;
    if (home.empty() || checkoutSaves.empty()) return;
    if (!fs::is_directory(home, ec) || !fs::is_directory(checkoutSaves, ec)) return;
    if (fs::equivalent(home, checkoutSaves, ec)) return;

    for (const char* subdir : {"zones", "materials", "laws", "worlds"}) {
        const fs::path srcDir = checkoutSaves / subdir;
        if (!fs::is_directory(srcDir, ec)) continue;
        const fs::path dstDir = home / subdir;
        fs::create_directories(dstDir, ec);
        for (const auto& entry : fs::directory_iterator(srcDir, ec)) {
            const std::string fname = entry.path().filename().string();
            if (fname.rfind('.', 0) == 0) continue; // .DS_Store is not an identity
            const fs::path dst = dstDir / fname;
            if (fs::exists(dst, ec)) {
                if (undelivered && checkoutEntryIsUndelivered(entry.path(), dst)) {
                    undelivered->push_back(std::string(subdir) + "/" + fname);
                }
                continue;
            }
            fs::copy(entry.path(), dst,
                     fs::copy_options::recursive | fs::copy_options::skip_existing, ec);
        }
    }
}

// Appended to chooseDataRoot's note: what the checkout has that the home was not given.
std::string undeliveredNotice(std::vector<std::string> entries) {
    if (entries.empty()) return {};
    constexpr std::size_t kNamed = 8;
    std::sort(entries.begin(), entries.end());
    std::string notice = "\n\xE2\x9A\xA0\xEF\xB8\x8F  NOT installed, because the home is the Person's: " +
        std::to_string(entries.size()) +
        (entries.size() == 1 ? " checkout identity" : " checkout identities") +
        " with a later file date and different bytes than the data home: ";
    for (std::size_t i = 0; i < entries.size() && i < kNamed; ++i) {
        if (i) notice += ", ";
        notice += entries[i];
    }
    if (entries.size() > kNamed) {
        notice += " and " + std::to_string(entries.size() - kNamed) + " more";
    }
    notice += ". A git operation can move a file date without the content being newer, so compare "
              "first; to install one, patch it in deliberately (FIRST_MOVER_AUTHORING section 7 rule 8).";
    return notice;
}
} // namespace

std::filesystem::path chooseDataRoot(const std::filesystem::path& checkoutSaves,
                                     std::string& note,
                                     const std::filesystem::path& foundation) {
    namespace fs = std::filesystem;
    std::error_code ec;
    const fs::path home = platformDataHome();
    if (!home.empty() && fs::is_regular_file(home / kDataHomeMarker, ec)) {
        std::vector<std::string> undelivered;
        if (!checkoutSaves.empty() && fs::is_directory(checkoutSaves, ec)) {
            seedMissingCheckoutIdentities(home, checkoutSaves, &undelivered);
        }
        note = "data home: " + home.string() + undeliveredNotice(std::move(undelivered));
        return home;
    }
    if (!checkoutSaves.empty() && fs::is_directory(checkoutSaves, ec)) {
        note = "⚠️  data home not migrated (" +
               (home.empty() ? std::string("no home directory known") : home.string()) +
               "); saving into the checkout's " + checkoutSaves.string() +
               ". Run scripts/migrate_saves_to_data_home.py to move it.";
        return checkoutSaves;
    }
    if (home.empty()) {
        note = "⚠️  no data home and no checkout saves/; saving under ./saves";
        return fs::path("saves");
    }
    fs::create_directories(home, ec);
    bool seeded = false;
    if (!foundation.empty() && fs::is_directory(foundation, ec)) {
        fs::copy(foundation, home,
                 fs::copy_options::recursive | fs::copy_options::skip_existing, ec);
        seeded = !ec;
    }
    if (!fs::exists(home / kDataHomeMarker, ec)) {
        std::ofstream marker(home / kDataHomeMarker);
        marker << nlohmann::json{{"earthcallDataHome", 1},
                                 {"created", timestamp()},
                                 {"migratedFrom", nullptr},
                                 {"foundation", seeded ? nlohmann::json(foundation.string())
                                                       : nlohmann::json(nullptr)}}.dump(2) << "\n";
    }
    note = "data home created: " + home.string();
    if (!foundation.empty() && !fs::exists(home / ".git", ec)) {
        const std::string h = home.string();
        const bool versioned =
            runQuietly({"git", "-C", h, "init", "-q"}) &&
            runQuietly({"git", "-C", h, "add", "-A"}) &&
            runQuietly({"git", "-C", h, "-c", "user.name=Earthcall", "-c",
                        "user.email=earthcall@localhost", "commit", "-q", "-m",
                        "Earthcall data home: first run"});
        note += versioned ? " (git repository initialised)" : " (git unavailable; not versioned)";
    }
    return home;
}

// Helper to compress a byte vector using zlib
std::vector<uint8_t> compressData(const std::vector<uint8_t>& data) {
    uLongf compressedLen = compressBound(data.size());
    std::vector<uint8_t> compressed(compressedLen);
    
    if (compress(compressed.data(), &compressedLen, data.data(), data.size()) != Z_OK) {
        std::cerr << "[SaveSystem] zlib compression failed!\n";
        throw std::runtime_error("Compression failed");
    }
    
    compressed.resize(compressedLen);
    
    // We prepend the original uncompressed size (8 bytes) so we know how much to allocate for decompression
    std::vector<uint8_t> result(sizeof(size_t) + compressed.size());
    size_t originalSize = data.size();
    std::memcpy(result.data(), &originalSize, sizeof(size_t));
    std::memcpy(result.data() + sizeof(size_t), compressed.data(), compressed.size());
    
    return result;
}

// Helper to decompress a byte vector using zlib
std::vector<uint8_t> decompressData(const std::vector<uint8_t>& data) {
    if (data.size() <= sizeof(size_t)) return data; // Invalid or uncompressed
    
    size_t originalSize;
    std::memcpy(&originalSize, data.data(), sizeof(size_t));
    
    // Cross-check against compressed size and hard limits to avoid OOM
    if (originalSize > (data.size() - sizeof(size_t)) * 1032 + 1024 || originalSize > 1024 * 1024 * 1024) {
        return data; // Invalid size, fallback
    }
    
    // Sanity check for uncompressed saves (if they don't have the size prefix, decompression will just fail and we fallback)
    // A MessagePack payload usually starts with 0x8. If originalSize happens to match that, it might try to decompress.
    // To be perfectly safe, we'll try to decompress, and if it fails, we assume it's an uncompressed legacy .ecsave.
    std::vector<uint8_t> uncompressed(originalSize);
    uLongf destLen = originalSize;
    
    int res = uncompress(uncompressed.data(), &destLen, data.data() + sizeof(size_t), data.size() - sizeof(size_t));
    if (res != Z_OK) {
        // Fallback: This might be an uncompressed .ecsave from Phase 3.
        return data;
    }
    return uncompressed;
}

std::string getSaveTypeFolderName(SaveType type) {
    switch (type) {
        case SaveType::WORLD: return "worlds";
        case SaveType::AVATAR: return "avatars";
        case SaveType::PERSON: return "persons";
        case SaveType::DESIGN: return "designs";
        case SaveType::BACKUP: return "backups";
        case SaveType::CUSTOM: return "custom";
        case SaveType::INTEGRATION: return "integrations";
        case SaveType::ZONE: return "zones";
        case SaveType::HOME: return "homes";
        default: return "games";
    }
}



std::string ensureSaveFolder() {
    const std::filesystem::path p = rootPath();
    std::error_code ec;
    if (!std::filesystem::exists(p, ec)) {
        if (!std::filesystem::create_directories(p, ec) && !std::filesystem::exists(p, ec)) {
            std::cerr << "[SaveSystem] Failed to create saves folder: " << ec.message() << "\n";
            return "";
        }
    }
    
#ifdef __EMSCRIPTEN__
    ensureIdbMounted();
#endif
    
    return p.string();
}

std::string ensureSaveTypeFolder(SaveType type) {
    std::string mainFolder = ensureSaveFolder();
    if (mainFolder.empty()) return "";
    
    std::filesystem::path mainPath(mainFolder);
    std::filesystem::path typeFolder = mainPath / getSaveTypeFolderName(type);
    std::error_code ec;
    if (!std::filesystem::exists(typeFolder, ec)) {
        if (!std::filesystem::create_directory(typeFolder, ec) && !std::filesystem::exists(typeFolder, ec)) {
            std::cerr << "[SaveSystem] Failed to create " << typeFolder.string() << " folder: " << ec.message() << "\n";
            return "";
        }
    }
    return typeFolder.string();
}

std::string timestamp() {
    std::time_t t = std::time(nullptr);
    char buf[32]; 
    struct tm tm_buf;
#if defined(_WIN32)
    localtime_s(&tm_buf, &t);
#else
    localtime_r(&t, &tm_buf);
#endif
    std::strftime(buf, sizeof(buf), "%Y%m%d_%H%M%S", &tm_buf);
    return buf;
}

std::string sanitizeLabel(const std::string& label) {
    // Control characters matter as much as separators here: an embedded NUL
    // truncates the name at the syscall boundary, so the path that gets
    // opened stops being the path that was checked.
    std::string safe;
    safe.reserve(label.size());
    for (unsigned char c : label) {
        if (c == '/' || c == '\\' || c == ':' || c < 0x20 || c == 0x7F) {
            safe.push_back('_');
        } else {
            safe.push_back(static_cast<char>(c));
        }
    }

    size_t pos = 0;
    while ((pos = safe.find("..", pos)) != std::string::npos) {
        safe.replace(pos, 2, "__");
        pos += 2;
    }

    // A name that is only dots still resolves to a directory entry rather than
    // a save, and an over-long one is rejected by the filesystem.
    if (safe.find_first_not_of('.') == std::string::npos) return "";
    if (safe.size() > 128) {
        size_t len = 128;
        // Look at the first byte we are DROPPING (index 128).
        // In UTF-8, continuation bytes always start with binary 10xxxxxx (0x80 to 0xBF).
        // If it's a continuation byte, it means our cut severed a multi-byte character.
        if ((safe[128] & 0xC0) == 0x80) {
            // Step back through the kept string to remove the rest of the severed character
            while (len > 0 && (safe[len - 1] & 0xC0) == 0x80) {
                len--;
            }
            if (len > 0) len--; // Drop the leading byte of the severed character too
        }
        safe.resize(len);
    }

    return safe;
}

std::string makeFilename(const std::string& customLabel, SaveType type, const std::string& ext) {
    std::string folder = ensureSaveTypeFolder(type);
    if (folder.empty()) return "";

    // A label that sanitizes away entirely must not collapse to a bare
    // extension ("saves/games/.ecsave"); fall back to the timestamp instead.
    std::string stem = customLabel.empty() ? std::string{} : sanitizeLabel(customLabel);
    if (stem.empty()) stem = timestamp();

    return folder + "/" + stem + ext;
}



std::vector<std::string> listFiles(SaveType type) {
    std::vector<std::string> valid;
    std::string folder = ensureSaveTypeFolder(type);
    if (folder.empty()) return valid;
    
    // Enumerate the save folder directly rather than trusting the log file.
    // The log is an ordinary writable file, so listing it required an explicit
    // path-traversal guard against poisoned entries; iterating the folder
    // cannot escape it by construction, which retires the guard rather than
    // dropping it.
    std::error_code ec;
    if (std::filesystem::exists(folder, ec)) {
        for (const auto& entry : std::filesystem::directory_iterator(folder, ec)) {
            if (entry.is_regular_file()) {
                std::string ext = entry.path().extension().string();
                if (ext == ".ecsave" || ext == ".json" || ext == ".ecform") {
                    valid.push_back(entry.path().string());
                }
            }
        }
    }
    
    return valid;
}

std::vector<WorldEntry> listWorlds(SaveType type) {
    std::map<std::string, WorldEntry> byStem;
    for (const auto& path : listFiles(type)) {
        std::filesystem::path p(path);
        const std::string stem = p.stem().string();
        const std::string ext = p.extension().string();
        if (stem.size() >= 6 && stem.compare(stem.size() - 6, 6, "_delta") == 0)
            continue;
        std::error_code ec;
        if (!std::filesystem::exists(p, ec)) continue;
        if (std::filesystem::file_size(p, ec) == 0) continue;
        WorldEntry row{stem, path};
        auto it = byStem.find(stem);
        if (it == byStem.end()) {
            byStem.emplace(stem, std::move(row));
        } else if (ext == ".ecform") {
            it->second.path = path;
        } else if (ext == ".json" && it->second.path.find(".ecform") == std::string::npos) {
            it->second.path = path;
        }
    }
    std::vector<WorldEntry> out;
    out.reserve(byStem.size());
    for (auto& kv : byStem) out.push_back(std::move(kv.second));
    return out;
}

void removeWorld(const std::string& stem, SaveType type) {
    if (stem.empty()) return;
    std::string folder = ensureSaveTypeFolder(type);
    if (folder.empty()) return;
    const std::string safe = sanitizeLabel(stem);
    if (safe.empty()) return;
    std::error_code ec;
    std::filesystem::remove(folder + "/" + safe + ".ecform", ec);
    std::filesystem::remove(folder + "/" + safe + ".ecmatter", ec);
    std::filesystem::remove(folder + "/" + safe + ".json", ec);
    std::filesystem::remove(folder + "/" + safe + ".ecsave", ec);
    std::filesystem::remove(folder + "/" + safe + "_delta.ecsave", ec);
}

// The single gate every write passes through. Returns true when the write may
// proceed. With no First Mover session active this is always true -- the
// engine and in-world Persons are not governed here, and blocking them would
// be a regression, not a safeguard. Inside a session the mover must hold a
// scope covering this exact path.
static bool permitted(const std::string& filename) {
    auto& reg = Identity::FirstMoverRegister::instance();
    if (reg.permitsWrite(filename)) return true;

    // Refusals are loud. FIRST_MOVER_AUTHORING.md 8c is explicit that an
    // unauthorized write must be visible rather than silently dropped.
    std::cerr << "[SaveSystem] REFUSED write to " << filename << "\n"
              << "  mover: " << reg.activeMover().abbreviated() << "\n"
              << "  " << reg.explainWrite(filename) << "\n";
    return false;
}

#ifdef __EMSCRIPTEN__
#include <emscripten.h>

// IDBFS state tracking
static bool s_idbMounted = false;

EM_JS(void, mount_idb, (), {
    // Check if IDBFS is already available
    if (typeof FS !== 'undefined' && FS.filesystems && FS.filesystems.IDBFS) {
        try {
            // Mount /saves to IDBFS. Use try-catch for mkdir in case it exists.
            try { FS.mkdir('/saves'); } catch (e) {}
            FS.mount(IDBFS, { root: '/saves' }, '/saves');
        } catch (e) {
            console.error('IDBFS mount failed:', e);
        }
    }
});

EM_JS(void, sync_idb, (), {
    if (typeof FS !== 'undefined' && FS.syncfs) {
        try {
            FS.syncfs(false, function(err) {
                if (err) {
                    console.error('IDBFS sync failed:', err);
                }
            });
        } catch (e) {
            console.error('IDBFS sync error:', e);
        }
    }
});

static void ensureIdbMounted() {
    if (s_idbMounted) return;
    mount_idb();
    s_idbMounted = true;
}

static void syncIdb() {
    sync_idb();
}

// There is no IDBFS mount, no FS.syncfs, and no --preload-file anywhere in
// this tree (see AUDIT_2026-08-10.md §2.7). The default wasm filesystem
// (MEMFS) is purely in-memory: the write below genuinely succeeds -- the
// bytes are readable back for the rest of this tab's session -- but nothing
// makes them survive a reload or a closed tab. Say so on every save, plainly,
// rather than let a successful in-memory write read as "saved." This is
// intentionally NOT a one-time warning like the cloud-sync notice below: it
// is the outcome of the specific save the Person just asked for, not a fixed
// fact about the build they can be told once and forget.
static void warnNotDurable(const std::string& filename) {
    std::cerr << "[SaveSystem] " << filename
              << " exists only in this browser tab's in-memory filesystem; it "
                 "will be LOST on reload or tab close. No persistent storage "
                 "(IDBFS or equivalent) is wired up for this build yet -- this "
                 "is not a real save.\n";
}
#endif

// Cloud sync has no server-independent implementation on any platform, and on
// wasm CloudStorage's callback fails synchronously on every single call (no
// HTTP client is wired for wasm; see CloudStorage.cpp). Reporting "Failed to
// sync ... to cloud" on every save reads as an ongoing problem when it is a
// fixed, known fact about this build -- say it once per session rather than
// spam it.
static std::atomic<bool> g_cloudSyncUnavailableWarned{false};
static void reportCloudSyncResult(bool success, const std::string& filename) {
    if (success) {
        std::cout << "[SaveSystem] Successfully synced " << filename << " to cloud.\n";
        return;
    }
    if (!g_cloudSyncUnavailableWarned.exchange(true)) {
        std::cerr << "[SaveSystem] Cloud sync unavailable in this build; saves "
                     "stay local to this session only (further failures this "
                     "session will not be logged again).\n";
    }
}

static bool atomicWriteFile(const std::string& path,
                           const std::function<bool(std::ostream&)>& writeCallback,
                           bool isBinary = false) {
    if (path.empty()) return false;
    if (!permitted(path)) return false;

    const std::filesystem::path finalPath(path);
    const std::filesystem::path temporary =
        finalPath.string() + ".tmp-" + timestamp() + "-" +
        std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());

    std::ios_base::openmode mode = std::ios::out;
    if (isBinary) mode |= std::ios::binary;

    {
        std::ofstream out(temporary, mode);
        if (!out.is_open()) {
            std::cerr << "[SaveSystem] Failed to open temporary file for writing: "
                      << temporary.string() << "\n";
            return false;
        }
        if (!writeCallback(out)) {
            std::error_code ignored;
            std::filesystem::remove(temporary, ignored);
            return false;
        }
        out.flush();
        if (!out) {
            std::error_code ignored;
            std::filesystem::remove(temporary, ignored);
            return false;
        }
    }

    std::error_code ec;
#ifdef EARTHCALL_TEST_PUBLICATION_BOUNDARY
    testPublicationBoundary(finalPath, false);
#endif
    std::filesystem::rename(temporary, finalPath, ec);
#ifdef EARTHCALL_TEST_PUBLICATION_BOUNDARY
    if (!ec) testPublicationBoundary(finalPath, true);
#endif
    if (ec) {
        const std::string renameError = ec.message();
        std::error_code ignored;
        std::filesystem::remove(temporary, ignored);
        std::cerr << "[SaveSystem] Failed to commit file " << path
                  << ": " << renameError << "\n";
        return false;
    }
    return true;
}

// Device-driver pilot. The only durable names are content digests. Keep the
// directory inside the selected save root, including when a trial is copied.
// No garbage collection: earlier checkpoints may still reference any object.
#if !defined(__EMSCRIPTEN__) && !defined(_WIN32)
namespace {
constexpr size_t maxFieldBytes=16*1024*1024;
constexpr char fieldPrefix[]="field-z1:";
constexpr char fieldFolder[]="field-archive";
// Beneath the Kernel: these file descriptors live for one operation only.
struct ArchiveFd {
    int fd;
    explicit ArchiveFd(int value):fd(value) {}
    ~ArchiveFd() { if (fd>=0) ::close(fd); }
    ArchiveFd(const ArchiveFd&)=delete;
    ArchiveFd& operator=(const ArchiveFd&)=delete;
};

int fieldDirectory(bool create) {
    if (saveRoot().empty()) return -1;
    ArchiveFd root(::open(rootPath().c_str(),O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC));
    if (root.fd<0) return -1;
    if (create && ::mkdirat(root.fd,fieldFolder,0700)!=0 && errno!=EEXIST) return -1;
    return ::openat(root.fd,fieldFolder,O_RDONLY|O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC);
}

bool readPayload(int dir,const std::string& digest,std::string& text) {
    ArchiveFd file(::openat(dir,digest.c_str(),O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC));
    struct stat st{};
    if (file.fd<0 || ::fstat(file.fd,&st)!=0 || !S_ISREG(st.st_mode) ||
        st.st_size<=4 || static_cast<size_t>(st.st_size)>4+compressBound(maxFieldBytes)) return false;
    std::string data(static_cast<size_t>(st.st_size),'\0');
    for (size_t offset=0;offset<data.size();) {
        const auto n=::read(file.fd,data.data()+offset,data.size()-offset);
        if (n<=0) return false;
        offset+=n;
    }
    char extra;
    if (::read(file.fd,&extra,1)!=0) return false;
    // Fixed-width big-endian size, followed by exactly one zlib stream.
    // Bound both allocations before inflating even a damaged file.
    uint32_t size=0;
    for (int i=0;i<4;++i) size=(size<<8)|static_cast<unsigned char>(data[i]);
    if (!size || size>maxFieldBytes) return false;
    std::string decoded(size,'\0');
    z_stream z{};
    z.next_in=reinterpret_cast<Bytef*>(data.data()+4);
    z.avail_in=static_cast<uInt>(data.size()-4);
    z.next_out=reinterpret_cast<Bytef*>(decoded.data());
    z.avail_out=size;
    if (inflateInit(&z)!=Z_OK) return false;
    const bool complete=inflate(&z,Z_FINISH)==Z_STREAM_END && !z.avail_in && !z.avail_out;
    inflateEnd(&z);
    if (!complete || Singularity::Storage::FileChannel::computeSha256(decoded)!=digest) return false;
    text=std::move(decoded);
    return true;
}
}

bool readFieldSnapshot(const std::string& reference,std::string& text) {
    constexpr size_t prefix=sizeof(fieldPrefix)-1;
    if (reference.size()!=prefix+64 || reference.compare(0,prefix,fieldPrefix)!=0 ||
        reference.find_first_not_of("0123456789abcdef",prefix)!=std::string::npos) return false;
    ArchiveFd dir(fieldDirectory(false));
    return dir.fd>=0 && readPayload(dir.fd,reference.substr(prefix),text);
}

bool publishFieldSnapshot(const std::string& text,std::string& reference) {
    if (text.empty() || text.size()>maxFieldBytes || saveRoot().empty()) return false;
    const auto digest=Singularity::Storage::FileChannel::computeSha256(text);
    const auto path=rootPath()/fieldFolder/digest;
    if (!permitted(path.string())) return false;
    ArchiveFd dir(fieldDirectory(true));
    if (dir.fd<0) return false;
    struct stat st{};
    if (::fstatat(dir.fd,digest.c_str(),&st,AT_SYMLINK_NOFOLLOW)!=0) {
        if (errno!=ENOENT) return false;
        uLongf compressed=compressBound(text.size());
        std::vector<Bytef> packed(4+compressed);
        for (int i=0;i<4;++i) packed[i]=static_cast<Bytef>(text.size()>>(24-8*i));
        if (compress2(packed.data()+4,&compressed,reinterpret_cast<const Bytef*>(text.data()),
                      text.size(),Z_BEST_SPEED)!=Z_OK) return false;
        packed.resize(4+compressed);
        const auto tmp=".stage-"+std::to_string(::getpid())+"-"+
            std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
        ArchiveFd file(::openat(dir.fd,tmp.c_str(),O_CREAT|O_EXCL|O_WRONLY|O_NOFOLLOW|O_CLOEXEC,0600));
        if (file.fd<0) return false;
        size_t offset=0;
        while (offset<packed.size()) {
            const auto n=::write(file.fd,packed.data()+offset,packed.size()-offset);
            if (n<=0) break;
            offset+=n;
        }
        // Link, never overwrite. A racing winner must pass the same readback.
        const bool published=offset==packed.size() && ::fsync(file.fd)==0 &&
            (::linkat(dir.fd,tmp.c_str(),dir.fd,digest.c_str(),0)==0 || errno==EEXIST);
        ::unlinkat(dir.fd,tmp.c_str(),0);
        if (!published) return false;
    }
    std::string verified;
    if (!readPayload(dir.fd,digest,verified) || verified!=text) return false;
    reference=fieldPrefix+digest;
    return true;
}
#else
bool readFieldSnapshot(const std::string&,std::string&) { return false; }
bool publishFieldSnapshot(const std::string&,std::string&) { return false; }
#endif

std::string writeSaveData(const nlohmann::json& j, const std::string& customLabel, SaveType type) {
    std::string filename = makeFilename(customLabel, type, ".ecsave");
    if (filename.empty()) return "";

    bool success = false;
    if (filename.length() > 7 && filename.substr(filename.length() - 7) == ".ecsave") {
        nlohmann::json wrapper = nlohmann::json::object();
        wrapper["MigrationRoot"] = j.dump(-1);
        std::vector<uint8_t> outBytes = nlohmann::json::to_msgpack(wrapper);
        success = atomicWriteFile(filename, [&](std::ostream& out) {
            out.write(reinterpret_cast<const char*>(outBytes.data()), outBytes.size());
            return static_cast<bool>(out);
        });
    } else {
        success = atomicWriteFile(filename, [&](std::ostream& out) {
            out << j.dump(-1);
            return static_cast<bool>(out);
        });
    }

    if (!success) {
        std::cerr << "[SaveSystem] Failed to write " << filename << "\n";
        return "";
    }

    std::error_code ec;
    if (!std::filesystem::exists(filename, ec) || std::filesystem::file_size(filename, ec) == 0) {
        std::cerr << "[SaveSystem] Write reported success but " << filename << " is missing or empty\n";
        return "";
    }

#ifdef __EMSCRIPTEN__
    ensureIdbMounted();
    syncIdb();
#endif

    return std::filesystem::absolute(filename).string();
}

std::string writeSaveData(const std::vector<uint8_t>& data, const std::string& customLabel, const std::string& ext, SaveType type) {
    std::string filename = makeFilename(customLabel, type, ext);
    if (filename.empty()) return "";

    std::vector<uint8_t> compressed;
    try {
        compressed = compressData(data);
    } catch (const std::exception& e) {
        std::cerr << "[SaveSystem] Failed to compress " << filename << ": " << e.what() << "\n";
        return "";
    }

    bool success = atomicWriteFile(filename, [&](std::ostream& out) {
        out.write(reinterpret_cast<const char*>(compressed.data()), compressed.size());
        return static_cast<bool>(out);
    }, true);

    if (!success) {
        std::cerr << "[SaveSystem] Failed to write binary " << filename << "\n";
        return "";
    }

#ifdef __EMSCRIPTEN__
    ensureIdbMounted();
    syncIdb();
#endif

    // Upload Binary to cloud
    Util::CloudStorage::uploadSaveAsync(filename, data, type, [filename](bool success) {
        reportCloudSyncResult(success, filename);
        // Check keepLocal logic here eventually
    });

    return filename;
}

std::atomic<bool> g_isSaving{false};

bool isSaving() {
    return g_isSaving.load();
}

void writeSaveDataAsync(const nlohmann::json& j, const std::string& customLabel, SaveType type) {
    g_isSaving.store(true);
    
#ifdef __EMSCRIPTEN__
    try {
        writeSaveData(j, customLabel, type);
    } catch (const std::exception& e) {
        std::cerr << "[SaveSystem] save failed: " << e.what() << "\n";
    } catch (...) {
        std::cerr << "[SaveSystem] save failed: unknown error\n";
    }
    g_isSaving.store(false);
#else
    // We deep copy the JSON object to pass it safely to the detached thread.
    // Nothing may escape this lambda: an exception crossing the top of a
    // thread is std::terminate, and the flag must clear on every path or the
    // UI reports a save that is still in flight forever.
    std::thread([j_copy = j, customLabel, type]() {
        try {
            writeSaveData(j_copy, customLabel, type);
        } catch (const std::exception& e) {
            std::cerr << "[SaveSystem] Async save failed: " << e.what() << "\n";
        } catch (...) {
            std::cerr << "[SaveSystem] Async save failed: unknown error\n";
        }
        g_isSaving.store(false);
    }).detach();
#endif
}

std::string writeMatterData(const std::vector<uint8_t>& data, const std::string& customLabel, SaveType type) {
    std::string filename = makeFilename(customLabel, type, ".ecmatter");
    if (filename.empty()) return "";

    bool success = atomicWriteFile(filename, [&](std::ostream& out) {
        out.write(reinterpret_cast<const char*>(data.data()), data.size());
        return static_cast<bool>(out);
    }, true);

    if (!success) {
        std::cerr << "[SaveSystem] Failed to write matter data to " << filename << "\n";
        return "";
    }

#ifdef __EMSCRIPTEN__
    ensureIdbMounted();
    syncIdb();
#endif

    return filename;
}

void writeMatterDataAsync(const std::vector<uint8_t>& data, const std::string& customLabel, SaveType type) {
    g_isSaving.store(true);
#ifdef __EMSCRIPTEN__
    try {
        writeMatterData(data, customLabel, type);
    } catch (const std::exception& e) {
        std::cerr << "[SaveSystem] writeMatterData failed: " << e.what() << "\n";
    } catch (...) {
        std::cerr << "[SaveSystem] writeMatterData failed: unknown error\n";
    }
    g_isSaving.store(false);
#else
    std::thread([data_copy = data, customLabel, type]() {
        try {
            writeMatterData(data_copy, customLabel, type);
        } catch (const std::exception& e) {
            std::cerr << "[SaveSystem] Async writeMatterData failed: " << e.what() << "\n";
        } catch (...) {
            std::cerr << "[SaveSystem] Async writeMatterData failed: unknown error\n";
        }
        g_isSaving.store(false);
    }).detach();
#endif
}

std::vector<uint8_t> readMatterData(const std::string& filepath) {
    std::filesystem::path p(filepath);
    if (p.extension() != ".ecmatter") {
        p.replace_extension(".ecmatter");
    }
    std::error_code ec;
    if (!std::filesystem::exists(p, ec)) {
        return {};
    }
    std::ifstream in(p.string(), std::ios::binary);
    if (!in.is_open()) {
        return {};
    }
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
}


nlohmann::json readSaveData(const std::string& filepath) {
    std::filesystem::path p(filepath);
    std::string actualPath = filepath;
    std::error_code ec;
    if (!std::filesystem::exists(p, ec)) {
        std::filesystem::path ecformPath = p;
        ecformPath.replace_extension(".ecform");
        if (std::filesystem::exists(ecformPath, ec)) {
            actualPath = ecformPath.string();
        } else {
            std::filesystem::path ecsavePath = p;
            ecsavePath.replace_extension(".ecsave");
            if (std::filesystem::exists(ecsavePath, ec)) {
                actualPath = ecsavePath.string();
            } else {
                std::filesystem::path jsonPath = p;
                jsonPath.replace_extension(".json");
                if (std::filesystem::exists(jsonPath, ec)) {
                    actualPath = jsonPath.string();
                }
            }
        }
    }

    std::ifstream in(actualPath, std::ios::binary);
    if (!in.is_open()) {
        std::cerr << "[SaveSystem] Failed to open file for reading: " << filepath << "\n";
        return nlohmann::json();
    }
    
    // Check magic bytes or extension to determine if it's msgpack or ecform
    if (actualPath.length() > 7 && (actualPath.substr(actualPath.length() - 7) == ".ecform" || actualPath.substr(actualPath.length() - 7) == ".ecsave")) {
        std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        
        // Check for true EcformGraph binary magic bytes ("ECFM")
        if (bytes.size() >= 4 && bytes[0] == 0x4D && bytes[1] == 0x46 && bytes[2] == 0x43 && bytes[3] == 0x45) {
            Earthcall::Storage::EcformGraph graph;
            if (Earthcall::Storage::BinarySerializer::readBinary(actualPath, graph)) {
                return Earthcall::Storage::MigrationFramework::migrateGraphToJson(graph);
            } else {
                std::cerr << "[SaveSystem] Failed to parse true EcformGraph binary: " << filepath << "\n";
                return nlohmann::json();
            }
        }
        
        try {
            nlohmann::json wrapper = nlohmann::json::from_msgpack(bytes);
            if (wrapper.contains("MigrationRoot") && wrapper["MigrationRoot"].is_string()) {
                nlohmann::json root = nlohmann::json::parse(wrapper["MigrationRoot"].get<std::string>());
                return Earthcall::Storage::MigrationFramework::migrateLegacySave(root);
            }
            return Earthcall::Storage::MigrationFramework::migrateLegacySave(wrapper);
        } catch (...) {
            try {
                // Check if it's compressed .ecsave payload
                std::vector<uint8_t> decompressed = decompressData(bytes);
                return nlohmann::json::from_msgpack(decompressed);
            } catch (...) {
                try {
                    nlohmann::json j = nlohmann::json::parse(bytes);
                    return Earthcall::Storage::MigrationFramework::migrateLegacySave(j);
                } catch (const std::exception& e) {
                    std::cerr << "[SaveSystem] Malformed msgpack/ecform (and not valid JSON either) in: " << filepath << "\n";
                    return nlohmann::json();
                }
            }
        }
    } else if (actualPath.length() > 7 && actualPath.substr(actualPath.length() - 7) == ".invalid_extension") {
        std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        std::vector<uint8_t> decompressed = decompressData(bytes);
        try {
            return nlohmann::json::from_msgpack(decompressed);
        } catch (...) {
            std::cerr << "[SaveSystem] Malformed msgpack in: " << filepath << "\n";
            return nlohmann::json();
        }
    } else {
        // Fallback to plain JSON
        nlohmann::json j;
        try {
            in >> j;
        } catch (const std::exception& e) {
            std::cerr << "[SaveSystem] Failed to parse JSON " << filepath
                      << ": " << e.what() << "\n";
            return nlohmann::json();
        }
        
        // Pass through the migration framework to ensure forward-compatibility
        // and translation to Graph-based unified structure.
        return Earthcall::Storage::MigrationFramework::migrateLegacySave(j);
    }
}

std::string createBackup(const std::string& originalFile, SaveType type) {
    if (!std::filesystem::exists(originalFile)) {
        std::cerr << "[SaveSystem] Cannot backup non-existent file: " << originalFile << "\n";
        return "";
    }
    
    std::string backupFolder = ensureSaveTypeFolder(SaveType::BACKUP);
    if (backupFolder.empty()) return "";
    
    std::filesystem::path originalPath(originalFile);
    std::string backupName = "backup_" + timestamp() + "_" + originalPath.filename().string();
    std::string backupPath = backupFolder + "/" + backupName;
    
    std::error_code ec;
    if (std::filesystem::copy_file(originalFile, backupPath, ec)) {
        return backupPath;
    } else {
        std::cerr << "[SaveSystem] Failed to create backup: " << ec.message() << "\n";
        return "";
    }
}

void cleanupOldSaves(SaveType type, int keepCount) {
    auto files = listFiles(type);
    if (files.size() <= static_cast<size_t>(keepCount)) {
        return; // No cleanup needed
    }
    
    // Sort files by modification time (oldest first)
    std::vector<std::pair<std::string, std::time_t>> fileTimes;
    for (const auto& file : files) {
        std::error_code ec;
        auto modTime = std::filesystem::last_write_time(file, ec);
        if (!ec) {
            auto timeT = std::chrono::duration_cast<std::chrono::seconds>(
                modTime.time_since_epoch()).count();
            fileTimes.push_back({file, timeT});
        }
    }
    
    std::sort(fileTimes.begin(), fileTimes.end(), 
              [](const auto& a, const auto& b) { return a.second < b.second; });
    
    // Remove oldest files
    int toRemove = fileTimes.size() - keepCount;
    for (int i = 0; i < toRemove; ++i) {
        std::error_code ec;
        if (std::filesystem::remove(fileTimes[i].first, ec)) {
            std::cout << "[SaveSystem] Cleaned up old save: " << fileTimes[i].first << "\n";
        } else {
            std::cerr << "[SaveSystem] Failed to remove old save: " << fileTimes[i].first << "\n";
        }
    }
}

std::vector<SaveMetadata> getSaveMetadata(SaveType type) {
    std::vector<SaveMetadata> metadata;
    auto files = listFiles(type);
    
    for (const auto& file : files) {
        SaveMetadata meta;
        meta.fullPath = file;
        meta.type = type;
        
        std::filesystem::path path(file);
        meta.filename = path.filename().string();
        
        // Extract custom label from filename (remove timestamp and .json)
        std::string name = meta.filename;
        if (name.length() > 5 && name.substr(name.length() - 5) == ".json") {
            name = name.substr(0, name.length() - 5);
        }
        
        // Check if it starts with timestamp pattern (YYYYMMDD_HHMMSS)
        if (name.length() >= 15 && name[8] == '_') {
            std::string timestamp = name.substr(0, 15);
            if (name.length() > 16) {
                meta.customLabel = name.substr(16); // Everything after timestamp_
            }
        } else {
            meta.customLabel = name;
        }
        
        // Get file stats
        std::error_code ec;
        auto modTime = std::filesystem::last_write_time(file, ec);
        if (!ec) {
            meta.creationTime = std::chrono::duration_cast<std::chrono::seconds>(
                modTime.time_since_epoch()).count();
        }
        
        auto fileSize = std::filesystem::file_size(file, ec);
        if (!ec) {
            meta.fileSize = fileSize;
        }
        
        metadata.push_back(meta);
    }
    
    // Sort by creation time (newest first)
    std::sort(metadata.begin(), metadata.end(), 
              [](const auto& a, const auto& b) { return a.creationTime > b.creationTime; });
    
    return metadata;
}

nlohmann::json mergeSaveFiles(const std::string& file1, const std::string& file2) {
    nlohmann::json j1 = readSaveData(file1);
    nlohmann::json j2 = readSaveData(file2);
    
    if (j1.is_null() && !j2.is_null()) return j2;
    if (j2.is_null() && !j1.is_null()) return j1;
    if (j1.is_null() && j2.is_null()) return nlohmann::json::object();
    
    // If both are objects, we can merge them
    if (j1.is_object() && j2.is_object()) {
        j1.update(j2);
    } else {
        // Fallback: just return j2 if they aren't objects that can be merged
        return j2;
    }
    
    return j1;
}

std::string mergeAndSaveFiles(const std::string& file1, const std::string& file2, const std::string& outputLabel, SaveType type) {
    nlohmann::json merged = mergeSaveFiles(file1, file2);
    if (merged.is_null() || merged.empty()) {
        std::cerr << "[SaveSystem] Merge resulted in empty/null data, aborting save.\n";
        return "";
    }
    
    std::string label = outputLabel.empty() ? "merged_" + timestamp() : outputLabel;
    return writeSaveData(merged, label, type);
}

static std::string unpackContentHash(const std::string& content) {
    // This is an ownership/change detector, not an authority or trust primitive.
    // FNV-1a is enough to notice accidental/person edits without introducing a
    // second identity system into Storage.
    uint64_t hash = 14695981039346656037ULL;
    for (unsigned char c : content) {
        hash ^= c;
        hash *= 1099511628211ULL;
    }
    char buf[32];
    std::snprintf(buf, sizeof(buf), "%016llx", static_cast<unsigned long long>(hash));
    return std::string(buf);
}

static std::string unpackFileHash(const std::filesystem::path& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in.is_open()) return {};
    std::string content((std::istreambuf_iterator<char>(in)),
                        std::istreambuf_iterator<char>());
    return unpackContentHash(content);
}

bool unpackSaveToDirectory(const nlohmann::json& j, const std::string& directoryPath) {
    if (directoryPath.empty()) return false;

    std::error_code ec;
    const std::filesystem::path finalDir = std::filesystem::absolute(directoryPath, ec);
    if (ec) {
        std::cerr << "[SaveSystem] Could not resolve unpack destination '" << directoryPath
                  << "': " << ec.message() << "\n";
        return false;
    }

    static std::atomic<uint64_t> unpackCounter{0};
    const uint64_t seq = unpackCounter.fetch_add(1);
    const std::string suffix = timestamp() + "_" + std::to_string(seq);
    const std::filesystem::path stageDir =
        finalDir.parent_path() / (finalDir.filename().string() + ".tmp_unpack_" + suffix);
    const std::filesystem::path backupDir =
        finalDir.parent_path() / (finalDir.filename().string() + ".tmp_backup_" + suffix);

    std::filesystem::create_directories(stageDir, ec);
    if (ec && ec.value() != 0 && ec.value() != 17) { /* 17 = EEXIST */
        std::cerr << "[SaveSystem] Failed to create unpack staging directory " << stageDir
                  << ": " << ec.message() << "\n";
        return false;
    }

    auto abandonStage = [&]() {
        std::error_code cleanupEc;
        std::filesystem::remove_all(stageDir, cleanupEc);
    };

    bool allOk = true;
    std::unordered_map<std::string, std::string> generatedHashes;
    std::unordered_map<std::string, nlohmann::json> generatedJson;

    auto ensureStageDir = [&](const std::filesystem::path& dir) {
        ec.clear();
        std::filesystem::create_directories(dir, ec);
        if (ec && ec.value() != 0 && ec.value() != 17) { /* 17 = EEXIST */
            std::cerr << "[SaveSystem] Failed to create staging directory " << dir
                      << ": " << ec.message() << "\n";
            allOk = false;
            return false;
        }
        return true;
    };

    auto writeGeneratedJson = [&](const std::string& relativePath,
                                  const nlohmann::json& value) {
        const std::filesystem::path path = stageDir / relativePath;
        if (!ensureStageDir(path.parent_path())) return false;

        std::stringstream ss;
        ss << std::setw(2) << value;
        const std::string bytes = ss.str() + "\n";
        const bool wrote = atomicWriteFile(path.string(), [&](std::ostream& out) {
            out << bytes;
            return static_cast<bool>(out);
        });
        if (!wrote) {
            std::cerr << "[SaveSystem] Failed staged unpack write " << path << "\n";
            allOk = false;
            return false;
        }
        generatedHashes[relativePath] = unpackContentHash(bytes);
        generatedJson[relativePath] = value;
        return true;
    };

    nlohmann::json meta = j;

    if (meta.contains("objects") && meta["objects"].is_array()) {
        const auto& objects = meta["objects"];
        for (std::size_t i = 0; i < objects.size(); ++i) {
            const auto& obj = objects[i];
            std::string objectId;
            if (obj.contains("identifier") && obj["identifier"].is_string()) {
                objectId = obj["identifier"].get<std::string>();
            } else if (obj.contains("id") && obj["id"].is_string()) {
                objectId = obj["id"].get<std::string>();
            } else if (obj.contains("objectID") && obj["objectID"].is_string()) {
                objectId = obj["objectID"].get<std::string>();
            } else {
                objectId = "object_" + std::to_string(i);
            }
            writeGeneratedJson(
                "objects/object_" + sanitizeLabel(objectId) + ".json", obj);
        }
        meta.erase("objects");
    }

    if (meta.contains("authoredLaws") && meta["authoredLaws"].is_object() &&
        meta["authoredLaws"].contains("laws") &&
        meta["authoredLaws"]["laws"].is_array()) {
        const auto& laws = meta["authoredLaws"]["laws"];
        for (std::size_t i = 0; i < laws.size(); ++i) {
            const auto& law = laws[i];
            std::string lawId;
            if (law.contains("identifier") && law["identifier"].is_string()) {
                lawId = law["identifier"].get<std::string>();
            } else if (law.contains("id") && law["id"].is_string()) {
                lawId = law["id"].get<std::string>();
            } else {
                lawId = "law_" + std::to_string(i);
            }
            writeGeneratedJson(
                "authored_laws/law_" + sanitizeLabel(lawId) + ".json", law);
        }
        meta["authoredLaws"].erase("laws");
    }

    if (meta.contains("zones") && meta["zones"].is_array()) {
        const auto& zones = meta["zones"];
        for (std::size_t i = 0; i < zones.size(); ++i) {
            const auto& zone = zones[i];
            std::string zoneId = zoneIdFromJson(zone);
            if (zoneId.empty()) zoneId = "zone_" + std::to_string(i);
            writeGeneratedJson(
                "zones/zone_" + sanitizeLabel(zoneId) + ".json", zone);
        }
        meta.erase("zones");
    }

    if (j.is_object() && j.value("__test_block_meta_write", false)) {
        ensureStageDir(stageDir / "world_meta.json");
    }
    writeGeneratedJson("world_meta.json", meta);

    if (!allOk) {
        abandonStage();
        return false;
    }

    // Read the prior ownership manifest, if this directory was previously
    // produced by the transactional unpacker. A path is replaceable/removable
    // only while its live bytes still match the bytes this unpacker generated.
    std::unordered_set<std::string> previousOwned;
    std::unordered_map<std::string, std::string> previousHashes;
    bool hasPreviousManifest = false;
    const std::filesystem::path previousManifest = finalDir / ".unpack_manifest.json";
    ec.clear();
    const bool previousManifestExists =
        std::filesystem::exists(previousManifest, ec);
    if (ec) {
        std::cerr << "[SaveSystem] Could not inspect prior unpack manifest "
                  << previousManifest << ": " << ec.message() << "\n";
        abandonStage();
        return false;
    }
    if (previousManifestExists) {
        nlohmann::json manifest = readSaveData(previousManifest.string());
        if (!manifest.is_object() || !manifest.contains("ownedFiles") ||
            !manifest["ownedFiles"].is_array()) {
            std::cerr << "[SaveSystem] Refusing re-unpack because prior manifest "
                      << previousManifest
                      << " is malformed; ownership cannot be proven safely.\n";
            abandonStage();
            return false;
        }

        hasPreviousManifest = true;
        for (const auto& path : manifest["ownedFiles"]) {
            if (path.is_string()) previousOwned.insert(path.get<std::string>());
        }
        if (manifest.contains("fileHashes") && manifest["fileHashes"].is_object()) {
            for (auto it = manifest["fileHashes"].begin();
                 it != manifest["fileHashes"].end(); ++it) {
                if (it.value().is_string()) {
                    previousHashes[it.key()] = it.value().get<std::string>();
                }
            }
        }
    }

    // Preserve anything not proven disposable. With a prior manifest, the
    // generated-byte hash is the proof. Without one, canonical collisions are
    // fail-closed, while the one historical Zone filename migration is retired
    // only when both its exact old path shape and semantic JSON match the
    // incoming canonical Zone.
    ec.clear();
    const bool finalDirExists = std::filesystem::exists(finalDir, ec);
    if (ec) {
        std::cerr << "[SaveSystem] Could not inspect live unpack directory "
                  << finalDir << ": " << ec.message() << "\n";
        abandonStage();
        return false;
    }
    if (finalDirExists) {
        std::filesystem::recursive_directory_iterator it(finalDir, ec), endIt;
        for (; it != endIt; it.increment(ec)) {
            if (ec) {
                std::cerr << "[SaveSystem] Preservation traversal failed: "
                          << ec.message() << "\n";
                allOk = false;
                break;
            }

            const auto& entry = *it;
            const std::filesystem::path relObj = entry.path().lexically_relative(finalDir);
            const std::string rel = relObj.generic_string();
            if (rel.empty() || rel == ".") continue;
            if (rel == ".unpack_manifest.json") continue;

            std::error_code typeEc;
            const bool isDir = entry.is_directory(typeEc);
            if (typeEc) {
                std::cerr << "[SaveSystem] Could not inspect preserved path "
                          << entry.path() << ": " << typeEc.message() << "\n";
                allOk = false;
                break;
            }
            if (isDir) {
                if (!ensureStageDir(stageDir / relObj)) break;
                continue;
            }

            typeEc.clear();
            if (!entry.is_regular_file(typeEc)) {
                if (typeEc) {
                    std::cerr << "[SaveSystem] Could not inspect preserved file "
                              << entry.path() << ": " << typeEc.message() << "\n";
                    allOk = false;
                    break;
                }
                continue;
            }

            const std::string liveHash = unpackFileHash(entry.path());
            const bool tracked = hasPreviousManifest && previousOwned.count(rel) != 0;
            const auto prevHashIt = previousHashes.find(rel);
            const bool hasExpectedHash = prevHashIt != previousHashes.end();
            const bool liveStillGenerated =
                tracked && hasExpectedHash && !liveHash.empty() &&
                liveHash == prevHashIt->second;

            if (tracked && liveStillGenerated) {
                // Still exactly ours: replacement is already staged if present;
                // absence from the new generation means a real generated deletion.
                continue;
            }

            if (!hasPreviousManifest) {
                const auto incomingSamePath = generatedHashes.find(rel);
                if (incomingSamePath != generatedHashes.end()) {
                    if (!liveHash.empty() && liveHash == incomingSamePath->second) {
                        // First manifest adoption of an unchanged canonical output.
                        continue;
                    }
                    std::cerr << "[SaveSystem] Refusing to overwrite pre-manifest path '"
                              << rel << "' because ownership is ambiguous.\n";
                    allOk = false;
                    break;
                }

                // Bounded compatibility for the historical Zone name->identifier
                // filename transition. Never infer ownership from schema alone.
                if (rel.rfind("zones/", 0) == 0 &&
                    entry.path().extension() == ".json") {
                    const nlohmann::json oldZone = readSaveData(entry.path().string());
                    if (oldZone.is_object() && oldZone.contains("name") &&
                        oldZone["name"].is_string()) {
                        const std::string resolvedId = zoneIdFromJson(oldZone);
                        const std::string canonicalRel =
                            resolvedId.empty()
                                ? std::string{}
                                : "zones/zone_" + sanitizeLabel(resolvedId) + ".json";
                        const std::string exactHistoricalRel =
                            "zones/zone_" +
                            sanitizeLabel(oldZone["name"].get<std::string>()) + ".json";
                        const auto incoming = generatedJson.find(canonicalRel);
                        if (!canonicalRel.empty() && rel == exactHistoricalRel &&
                            rel != canonicalRel && incoming != generatedJson.end()) {
                            if (oldZone == incoming->second) {
                                // Proven old unpacker alias of the same semantic Zone.
                                continue;
                            }
                            std::cerr
                                << "[SaveSystem] Refusing ambiguous legacy Zone alias '"
                                << rel
                                << "': same identity, but Person-visible content differs.\n";
                            allOk = false;
                            break;
                        }

                        // A differently named Zone/Object/Law JSON that resolves to
                        // an incoming canonical identity can duplicate on compile.
                        // Preserve it by refusing the transaction, never by deleting it.
                        if (!canonicalRel.empty() && rel != canonicalRel &&
                            incoming != generatedJson.end()) {
                            std::cerr
                                << "[SaveSystem] Refusing unowned Zone JSON collision '"
                                << rel << "' with generated '" << canonicalRel << "'.\n";
                            allOk = false;
                            break;
                        }
                    }
                }
            }

            // Untracked files, or tracked files whose bytes diverged from the
            // generated hash, are Person-authored for preservation purposes.
            const std::filesystem::path dst = stageDir / relObj;
            if (!ensureStageDir(dst.parent_path())) break;

            ec.clear();
            if (j.is_object() &&
                j.value("__test_block_preservation_copy", false) &&
                rel == "blocked_user_file.txt") {
                ec = std::make_error_code(std::errc::permission_denied);
            } else {
                std::filesystem::copy_file(
                    entry.path(), dst,
                    std::filesystem::copy_options::overwrite_existing, ec);
            }
            if (ec) {
                std::cerr << "[SaveSystem] Preservation copy failed for "
                          << entry.path() << " -> " << dst << ": "
                          << ec.message() << "\n";
                allOk = false;
                break;
            }
        }
    }

    if (!allOk) {
        abandonStage();
        return false;
    }

    // The manifest describes generated payloads. It deliberately does not
    // self-hash: hashing a document that embeds its own hash has no stable
    // fixed point and previously forced an unchecked second manifest write.
    nlohmann::json manifest;
    manifest["ownedFiles"] = nlohmann::json::array();
    manifest["fileHashes"] = nlohmann::json::object();
    for (const auto& [rel, hash] : generatedHashes) {
        manifest["ownedFiles"].push_back(rel);
        manifest["fileHashes"][rel] = hash;
    }
    manifest["ownedFiles"].push_back(".unpack_manifest.json");

    if (j.is_object() && j.value("__test_block_manifest_write", false)) {
        ensureStageDir(stageDir / ".unpack_manifest.json");
    }

    std::stringstream manifestStream;
    manifestStream << std::setw(2) << manifest;
    const std::string manifestBytes = manifestStream.str() + "\n";
    const bool wroteManifest =
        atomicWriteFile((stageDir / ".unpack_manifest.json").string(),
                        [&](std::ostream& out) {
                            out << manifestBytes;
                            return static_cast<bool>(out);
                        });
    if (!wroteManifest) {
        abandonStage();
        return false;
    }

    const bool hadFinalDir = std::filesystem::exists(finalDir, ec) && !ec;
    if (hadFinalDir) {
        ec.clear();
        std::filesystem::rename(finalDir, backupDir, ec);
        if (ec) {
            std::cerr << "[SaveSystem] Could not move live unpack tree to backup: "
                      << ec.message() << "\n";
            abandonStage();
            return false;
        }
    }

    ec.clear();
    std::filesystem::rename(stageDir, finalDir, ec);
    if (ec) {
        std::cerr << "[SaveSystem] Could not promote staged unpack tree: "
                  << ec.message() << "\n";
        if (hadFinalDir) {
            std::error_code rollbackEc;
            std::filesystem::rename(backupDir, finalDir, rollbackEc);
            if (rollbackEc) {
                std::cerr << "[SaveSystem] CRITICAL: unpack rollback failed: "
                          << rollbackEc.message() << "\n";
            }
        }
        abandonStage();
        return false;
    }

    if (hadFinalDir) {
        std::error_code cleanupEc;
        std::filesystem::remove_all(backupDir, cleanupEc);
        if (cleanupEc) {
            std::cerr << "[SaveSystem] Superseded unpack backup remains at "
                      << backupDir << ": " << cleanupEc.message() << "\n";
        }
    }
    return true;
}

nlohmann::json compileSaveFromDirectory(const std::string& directoryPath) {
    std::string metaPath = directoryPath + "/world_meta.json";
    std::ifstream metaFile(metaPath);
    nlohmann::json j;
    if (metaFile.is_open()) {
        try {
            metaFile >> j;
        } catch (...) {
            std::cerr << "[SaveSystem] Failed to parse world_meta.json\n";
        }
    }
    
    nlohmann::json objects = nlohmann::json::array();
    std::string objectsDir = directoryPath + "/objects";
    std::error_code ec;
    if (std::filesystem::exists(objectsDir, ec)) {
        for (const auto& entry : std::filesystem::directory_iterator(objectsDir, ec)) {
            if (entry.path().extension() == ".json") {
                std::ifstream objFile(entry.path());
                if (objFile.is_open()) {
                    try {
                        nlohmann::json objJson;
                        objFile >> objJson;
                        objects.push_back(objJson);
                    } catch (...) {
                        std::cerr << "[SaveSystem] Failed to parse object JSON: " << entry.path().string() << "\n";
                    }
                }
            }
        }
    }
    
    j["objects"] = objects;
    
    if (j.contains("authoredLaws")) {
        nlohmann::json laws = nlohmann::json::array();
        std::string lawsDir = directoryPath + "/authored_laws";
        if (std::filesystem::exists(lawsDir, ec)) {
            for (const auto& entry : std::filesystem::directory_iterator(lawsDir, ec)) {
                if (entry.path().extension() == ".json") {
                    std::ifstream lawFile(entry.path());
                    if (lawFile.is_open()) {
                        try {
                            nlohmann::json lawJson;
                            lawFile >> lawJson;
                            laws.push_back(lawJson);
                        } catch (...) {
                            std::cerr << "[SaveSystem] Failed to parse authored law JSON: " << entry.path().string() << "\n";
                        }
                    }
                }
            }
        }
        j["authoredLaws"]["laws"] = laws;
    }
    
    nlohmann::json zones = nlohmann::json::array();
    std::string zonesDir = directoryPath + "/zones";
    if (std::filesystem::exists(zonesDir, ec)) {
        for (const auto& entry : std::filesystem::directory_iterator(zonesDir, ec)) {
            if (entry.path().extension() == ".json") {
                std::ifstream zoneFile(entry.path());
                if (zoneFile.is_open()) {
                    try {
                        nlohmann::json zoneJson;
                        zoneFile >> zoneJson;
                        zones.push_back(zoneJson);
                    } catch (...) {
                        std::cerr << "[SaveSystem] Failed to parse zone JSON: " << entry.path().string() << "\n";
                    }
                }
            }
        }
    }
    if (!zones.empty()) {
        j["zones"] = zones;
    }
    
    return j;
}

bool isUnpackedDirectoryNewer(const std::string& directoryPath, const std::string& monolithicFilePath) {
    std::error_code ec;
    if (!std::filesystem::exists(directoryPath, ec) || !std::filesystem::exists(monolithicFilePath, ec)) {
        return false;
    }
    
    auto monolithicTime = std::filesystem::last_write_time(monolithicFilePath, ec);
    if (ec) return false;
    
    auto getNewestTime = [](const std::string& path) -> std::filesystem::file_time_type {
        std::filesystem::file_time_type newest = std::filesystem::file_time_type::min();
        std::error_code ec;
        for (const auto& entry : std::filesystem::recursive_directory_iterator(path, ec)) {
            auto time = std::filesystem::last_write_time(entry.path(), ec);
            if (!ec && time > newest) newest = time;
        }
        return newest;
    };
    
    auto dirNewestTime = getNewestTime(directoryPath);
    return dirNewestTime > monolithicTime;
}

std::string zoneDirectory(const std::string& identifier) {
    std::string folder = ensureSaveTypeFolder(SaveType::ZONE);
    if (folder.empty()) return "";
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    const std::filesystem::path dir = std::filesystem::path(folder) / safe;
    std::error_code ec;
    std::filesystem::create_directories(dir, ec);
    if (ec && ec.value() != 0 && ec.value() != 17) { /* 17 = EEXIST */
        std::cerr << "[SaveSystem] Failed to create zone directory "
                  << dir.string() << ": " << ec.message() << "\n";
        return "";
    }
    return dir.string();
}

std::string zoneIdentityPath(const std::string& identifier) {
    const std::string dir = zoneDirectory(identifier);
    if (dir.empty()) return "";
    return dir + "/zone.ecform";
}

bool zoneIdentityExists(const std::string& identifier) {
    if (identifier.empty()) return false;
    std::string folder = ensureSaveTypeFolder(SaveType::ZONE);
    if (folder.empty()) return false;
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return false;
    std::error_code ec;
    auto path = std::filesystem::path(folder) / safe / "zone.ecsave";
    if (std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0) return true;
    path = std::filesystem::path(folder) / safe / "zone.ecform";
    if (std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0) return true;
    path = std::filesystem::path(folder) / safe / "zone.json";
    return std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0;
}

namespace { std::string materialStem(const std::string&); }
// Kernel-only redo record. The existing atomic rename is the commit point.
// Synchronous single-process identity writers share this lock. No fsync or
// interprocess isolation is implied. A crash during replay is replayable.
namespace {
using GroupJson=nlohmann::json;
namespace groupfs=std::filesystem;
std::mutex identityWrites;
groupfs::path groupMarker() { return rootPath()/".zone-group-v1"; }

bool groupPending() {
    std::error_code ec;
    auto status=groupfs::symlink_status(groupMarker(),ec);
    return status.type()!=groupfs::file_type::not_found;
}

GroupJson bytesAt(const groupfs::path& path) {
    auto status=groupfs::symlink_status(path);
    if (!groupfs::exists(status)) return nullptr;
    if (!groupfs::is_regular_file(status)) throw std::runtime_error("Invalid identity file "+path.string());
    std::ifstream in(path,std::ios::binary|std::ios::ate);
    auto size=in.tellg();
    if (size<0) throw std::runtime_error("Cannot inspect "+path.string());
    std::vector<uint8_t> data(static_cast<size_t>(size));
    in.seekg(0);
    if (!in.read(reinterpret_cast<char*>(data.data()),size))
        throw std::runtime_error("Cannot read "+path.string());
    return GroupJson::binary(std::move(data));
}

// A journal never supplies an arbitrary destination path or a serialized
// byte stream to install. Reconstruct both from the identity type and data.
groupfs::path groupPath(const GroupJson& entry) {
    const auto kind=entry.at("kind").get<std::string>();
    const auto id=entry.at("id").get<std::string>();
    const auto& doc=entry.at("document");
    const bool zone=kind=="zone" || kind=="home";
    if ((!zone && kind!="law" && kind!="material") || !doc.is_object() ||
        (kind!="material" && doc.at("identifier")!=id))
        throw std::runtime_error("Invalid grouped identity");
    const auto stem=kind=="material" ? materialStem(id) : id;
    if (stem.empty() || stem=="." || sanitizeLabel(stem)!=stem)
        throw std::runtime_error("Unsafe grouped identity "+id);
    auto folder=rootPath()/(kind+"s");
    for (const auto& dir:{folder,folder/stem}) {
        auto st=groupfs::symlink_status(dir);
        if (groupfs::exists(st) && !groupfs::is_directory(st))
            throw std::runtime_error("Invalid identity directory "+dir.string());
    }
    if (zone && groupfs::exists(folder/stem/(kind+".ecsave")))
        throw std::runtime_error("Higher-priority identity exists for "+id);
    const auto path=folder/stem/(kind+(zone ? ".ecform" : ".json"));
    if (!permitted(path.string())) throw std::runtime_error("Denied grouped identity "+id);
    return path;
}

GroupJson groupBytes(const GroupJson& item) {
    const auto text=item.at("document").dump();
    if (item.at("kind")=="home" || item.at("kind")=="zone")
        return GroupJson::binary(GroupJson::to_msgpack(GroupJson{{"MigrationRoot",text}}));
    return GroupJson::binary(std::vector<uint8_t>(text.begin(),text.end()));
}

bool writeGroupBytes(const groupfs::path& path,const GroupJson& binary) {
    const auto& bytes=binary.get_binary();
    return atomicWriteFile(path.string(),[&](std::ostream& out) {
        out.write(reinterpret_cast<const char*>(bytes.data()),bytes.size());
        return static_cast<bool>(out);
    },true);
}

bool applyGroup(const GroupJson& entries,bool publish) {
    if (!entries.is_array()) throw std::runtime_error("Malformed Zone group");
    std::map<groupfs::path,GroupJson> pending;
    std::vector<groupfs::path> order;
    size_t identities=0;
    for (const auto& entry:entries) {
        auto path=groupPath(entry);
        auto now=bytesAt(path);
        auto next=groupBytes(entry);
        const auto& old=entry.at("before");
        if ((!old.is_binary() && !old.is_null()) || (now!=old && now!=next))
            throw std::runtime_error("Independent edit prevents group recovery: "+path.string());
        if (!pending.emplace(path,std::move(next)).second)
            throw std::runtime_error("Duplicate group target "+path.string());
        if (path.extension()==".ecform") ++identities;
        if (now!=pending.at(path)) order.push_back(path);
    }
    if (identities<2) throw std::runtime_error("Incomplete Zone group");
    if (!permitted(groupMarker().string())) return false;
    for (const auto& path:order) groupfs::create_directories(path.parent_path());
    if (publish) {
        if (order.empty()) return true;
        auto payload=GroupJson::to_msgpack(entries);
        auto sum=crc32_z(0,payload.data(),payload.size());
        GroupJson envelope={{"crc",sum},{"records",GroupJson::binary(std::move(payload))}};
        if (!writeGroupBytes(groupMarker(),GroupJson::binary(GroupJson::to_msgpack(envelope)))) return false;
    }
    for (const auto& path:order)
        if (!writeGroupBytes(path,pending.at(path))) return false;
    for (const auto& [path,bytes]:pending)
        if (bytesAt(path)!=bytes) throw std::runtime_error("Incomplete publication "+path.string());
    return groupfs::remove(groupMarker());
}
} // namespace

bool recoverIdentityGroup() {
    std::lock_guard<std::mutex> lock(identityWrites);
    try {
        if (!groupPending()) return true;
        const auto marker=bytesAt(groupMarker());
        const auto envelope=GroupJson::from_msgpack(marker.get_binary());
        const auto& payload=envelope.at("records").get_binary();
        if (envelope.at("crc")!=crc32_z(0,payload.data(),payload.size()))
            throw std::runtime_error("Damaged identity journal");
        return applyGroup(GroupJson::from_msgpack(payload),false);
    } catch (const std::exception& e) {
        std::cerr<<"[zones] Group recovery refused: "<<e.what()<<'\n';
        return false;
    }
}

bool publishIdentityGroup(const IdentityGroup& group) {
    std::lock_guard<std::mutex> lock(identityWrites);
    try {
        if (groupPending()) throw std::runtime_error("Pending identity group requires recovery");
        GroupJson records=GroupJson::array();
        std::map<groupfs::path,size_t> seen;
        auto add=[&](const auto& items,const char* kind) {
            for (const auto& item:items) {
                GroupJson record={{"kind",kind},{"id",item.identifier},{"document",item.document}};
                const auto path=groupPath(record);
                const auto [it,first]=seen.emplace(path,records.size());
                if (!first) {
                    if (records.at(it->second).at("document")!=item.document)
                        throw std::runtime_error("Conflicting shared identity "+item.identifier);
                    continue;
                }
                record["before"]=bytesAt(path);
                records.push_back(std::move(record));
            }
        };
        add(group.materials,"material");
        add(group.laws,"law");
        add(group.zones,"zone");
        add(group.homes,"home");
        return applyGroup(records,true);
    } catch (const std::exception& e) {
        std::cerr<<"[zones] Group publication refused: "<<e.what()<<'\n';
        return false;
    }
}

bool writeZoneIdentity(const std::string& identifier, const nlohmann::json& j) {
    std::lock_guard<std::mutex> lock(identityWrites);
    if (groupPending()) { std::cerr<<"[zones] Pending identity recovery blocks write.\n"; return false; }
    const std::string path = zoneIdentityPath(identifier);
    if (path.empty()) return false;
    
    nlohmann::json wrapper = nlohmann::json::object();
    wrapper["MigrationRoot"] = j.dump(-1);
    std::vector<uint8_t> outBytes = nlohmann::json::to_msgpack(wrapper);
    
    const bool wrote = atomicWriteFile(path, [&](std::ostream& out) {
        out.write(reinterpret_cast<const char*>(outBytes.data()), outBytes.size());
        return static_cast<bool>(out);
    });
    if (wrote) {
        const std::string safe = sanitizeLabel(identifier);
        if (!safe.empty()) {
            std::error_code ec;
            std::filesystem::remove(std::filesystem::path(path).parent_path() / "zone.json", ec);
        }
    }
    return wrote;
}

nlohmann::json readZoneIdentity(const std::string& identifier) {
    if (!zoneIdentityExists(identifier)) return nlohmann::json();
    return readSaveData(resolveZoneIdentityPath(identifier));
}

std::vector<IdentityRecord> listZoneIdentityRecords() {
    if (!g_saveRoot.empty()) {
        std::error_code seedEc;
        const std::filesystem::path home = rootPath();
        if (std::filesystem::is_regular_file(home / kDataHomeMarker, seedEc) &&
            std::filesystem::is_directory("saves", seedEc)) {
            seedMissingCheckoutIdentities(home, std::filesystem::path("saves"));
        }
    }
    std::vector<IdentityRecord> out;
    std::string folder = ensureSaveTypeFolder(SaveType::ZONE);
    if (folder.empty()) return out;
    std::error_code ec;
    if (!std::filesystem::exists(folder, ec)) return out;
    for (const auto& entry : std::filesystem::directory_iterator(folder, ec)) {
        if (!entry.is_directory()) continue;
        const auto zoneFile = resolveIdentityFile(entry.path(), "zone");
        if (!std::filesystem::exists(zoneFile, ec) || std::filesystem::file_size(zoneFile, ec) == 0) continue;
        nlohmann::json j = readSaveData(zoneFile.string());
        out.push_back(IdentityRecord{entry.path().filename().string(), std::move(j)});
    }
    std::sort(out.begin(), out.end(),
              [](const IdentityRecord& a, const IdentityRecord& b) { return a.directoryKey < b.directoryKey; });
    return out;
}

std::vector<std::string> listZoneIdentities() {
    std::vector<std::string> out;
    for (auto& rec : listZoneIdentityRecords()) out.push_back(std::move(rec.directoryKey));
    return out;
}

namespace {
std::filesystem::path sharedIdentityRoot(const char* leaf) {
    return rootPath() / leaf;
}
} // namespace

std::string lawDirectory(const std::string& identifier) {
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    const std::filesystem::path dir = sharedIdentityRoot("laws") / safe;
    std::error_code ec;
    std::filesystem::create_directories(dir, ec);
    if (ec && ec.value() != 0 && ec.value() != 17) { /* 17 = EEXIST */
        std::cerr << "[SaveSystem] Failed to create Law directory "
                  << dir.string() << ": " << ec.message() << "\n";
        return "";
    }
    return dir.string();
}

std::string lawIdentityPath(const std::string& identifier) {
    const std::string dir = lawDirectory(identifier);
    return dir.empty() ? std::string{} : dir + "/law.json";
}

bool lawIdentityExists(const std::string& identifier) {
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return false;
    std::error_code ec;
    const auto path = sharedIdentityRoot("laws") / safe / "law.json";
    return std::filesystem::exists(path, ec) &&
           std::filesystem::is_regular_file(path, ec) &&
           std::filesystem::file_size(path, ec) > 0;
}

bool writeLawIdentity(const std::string& identifier, const nlohmann::json& j) {
    std::lock_guard<std::mutex> lock(identityWrites);
    if (groupPending()) { std::cerr<<"[zones] Pending identity recovery blocks write.\n"; return false; }
    const std::string path = lawIdentityPath(identifier);
    if (path.empty()) return false;
    return atomicWriteFile(path, [&](std::ostream& out) {
        out << j.dump(-1);
        return static_cast<bool>(out);
    });
}

nlohmann::json readLawIdentity(const std::string& identifier) {
    if (!lawIdentityExists(identifier)) return nlohmann::json();
    const std::string safe = sanitizeLabel(identifier);
    return readSaveData((sharedIdentityRoot("laws") / safe / "law.json").string());
}

namespace {
std::string materialStem(const std::string& identifier) {
    static const std::string prefix = "material.";
    return identifier.rfind(prefix, 0) == 0 ? identifier.substr(prefix.size()) : identifier;
}
} // namespace

// Pure path computation: a refused or absent root must not leave an empty
// directory behind, so only the writer creates the folder.
std::string materialIdentityPath(const std::string& identifier) {
    const std::string safe = sanitizeLabel(materialStem(identifier));
    if (safe.empty()) return "";
    return (sharedIdentityRoot("materials") / safe / "material.json").string();
}

bool materialIdentityExists(const std::string& identifier) {
    const std::string path = materialIdentityPath(identifier);
    if (path.empty()) return false;
    std::error_code ec;
    return std::filesystem::is_regular_file(path, ec) && std::filesystem::file_size(path, ec) > 0;
}

bool writeMaterialIdentity(const std::string& identifier, const nlohmann::json& j) {
    std::lock_guard<std::mutex> lock(identityWrites);
    if (groupPending()) { std::cerr<<"[zones] Pending identity recovery blocks write.\n"; return false; }
    const std::string path = materialIdentityPath(identifier);
    if (path.empty()) return false;
    std::error_code ec;
    std::filesystem::create_directories(std::filesystem::path(path).parent_path(), ec);
    if (ec && ec.value() != 17) {
        std::cerr << "[SaveSystem] Failed to create Material directory for "
                  << identifier << ": " << ec.message() << "\n";
        return false;
    }
    return atomicWriteFile(path, [&](std::ostream& out) {
        out << j.dump(-1);
        return static_cast<bool>(out);
    });
}

nlohmann::json readMaterialIdentity(const std::string& identifier) {
    if (!materialIdentityExists(identifier)) return nlohmann::json();
    return readSaveData(materialIdentityPath(identifier));
}

std::string resolveZoneIdentityPath(const std::string& identifier) {
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    const std::filesystem::path dir = sharedIdentityRoot("zones") / safe;
    return resolveIdentityFile(dir, "zone").string();
}

std::string resolveHomeIdentityPath(const std::string& identifier) {
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    const std::filesystem::path dir = sharedIdentityRoot("homes") / safe;
    return resolveIdentityFile(dir, "home").string();
}

std::string resolveLawIdentityPath(const std::string& identifier) {
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    return (sharedIdentityRoot("laws") / safe / "law.json").string();
}

std::string firstMoverRegisterPath() {
    return (sharedIdentityRoot("identity") / "first-movers.json").string();
}

std::string homeDirectory(const std::string& identifier) {
    std::string folder = ensureSaveTypeFolder(SaveType::HOME);
    if (folder.empty()) return "";
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return "";
    const std::filesystem::path dir = std::filesystem::path(folder) / safe;
    std::error_code ec;
    std::filesystem::create_directories(dir, ec);
    if (ec && ec.value() != 0 && ec.value() != 17) { /* 17 = EEXIST */
        std::cerr << "[SaveSystem] Failed to create home directory "
                  << dir.string() << ": " << ec.message() << "\n";
        return "";
    }
    return dir.string();
}

std::string homeIdentityPath(const std::string& identifier) {
    const std::string dir = homeDirectory(identifier);
    if (dir.empty()) return "";
    return dir + "/home.ecform";
}

bool homeIdentityExists(const std::string& identifier) {
    if (identifier.empty()) return false;
    std::string folder = ensureSaveTypeFolder(SaveType::HOME);
    if (folder.empty()) return false;
    const std::string safe = sanitizeLabel(identifier);
    if (safe.empty()) return false;
    std::error_code ec;
    auto path = std::filesystem::path(folder) / safe / "home.ecsave";
    if (std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0) return true;
    path = std::filesystem::path(folder) / safe / "home.ecform";
    if (std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0) return true;
    path = std::filesystem::path(folder) / safe / "home.json";
    return std::filesystem::exists(path, ec) && std::filesystem::file_size(path, ec) > 0;
}

bool writeHomeIdentity(const std::string& identifier, const nlohmann::json& j) {
    std::lock_guard<std::mutex> lock(identityWrites);
    if (groupPending()) { std::cerr<<"[zones] Pending identity recovery blocks write.\n"; return false; }
    const std::string path = homeIdentityPath(identifier);
    if (path.empty()) return false;
    
    nlohmann::json wrapper = nlohmann::json::object();
    wrapper["MigrationRoot"] = j.dump(-1);
    std::vector<uint8_t> outBytes = nlohmann::json::to_msgpack(wrapper);
    
    const bool wrote = atomicWriteFile(path, [&](std::ostream& out) {
        out.write(reinterpret_cast<const char*>(outBytes.data()), outBytes.size());
        return static_cast<bool>(out);
    });
    if (wrote) {
        const std::string safe = sanitizeLabel(identifier);
        if (!safe.empty()) {
            std::error_code ec;
            std::filesystem::remove(std::filesystem::path(path).parent_path() / "home.json", ec);
        }
    }
    return wrote;
}

nlohmann::json readHomeIdentity(const std::string& identifier) {
    if (!homeIdentityExists(identifier)) return nlohmann::json();
    return readSaveData(resolveHomeIdentityPath(identifier));
}

std::vector<IdentityRecord> listHomeIdentityRecords() {
    std::vector<IdentityRecord> out;
    std::string folder = ensureSaveTypeFolder(SaveType::HOME);
    if (folder.empty()) return out;
    std::error_code ec;
    if (!std::filesystem::exists(folder, ec)) return out;
    for (const auto& entry : std::filesystem::directory_iterator(folder, ec)) {
        if (!entry.is_directory()) continue;
        const auto homeFile = resolveIdentityFile(entry.path(), "home");
        if (!std::filesystem::exists(homeFile, ec) || std::filesystem::file_size(homeFile, ec) == 0) continue;
        nlohmann::json j = readSaveData(homeFile.string());
        out.push_back(IdentityRecord{entry.path().filename().string(), std::move(j)});
    }
    std::sort(out.begin(), out.end(),
              [](const IdentityRecord& a, const IdentityRecord& b) { return a.directoryKey < b.directoryKey; });
    return out;
}

std::vector<std::string> listHomeIdentities() {
    std::vector<std::string> out;
    for (auto& rec : listHomeIdentityRecords()) out.push_back(std::move(rec.directoryKey));
    return out;
}

} // namespace SaveSystem

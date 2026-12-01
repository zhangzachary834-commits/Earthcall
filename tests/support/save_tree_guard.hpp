#pragma once

#include "Singularity/Storage/SaveSystem.hpp"
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

namespace TestSupport {

// RAII: construct AFTER resolving the world path but BEFORE constructing
// BootedEngineHarness (whose constructor hydrates from whatever
// SaveSystem's root already is), so the backup captures the pre-test state.
// Keeps the legacy test's exact source paths. A parent runner owns recovery
// after abort/kill, when C++ destructors cannot run. Run through CTest or
// tests/support/run_guarded_test.py; direct unsupervised mutation refuses.
struct GuardCurrentRootTag {};
inline constexpr GuardCurrentRootTag GuardCurrentRoot{};

struct RealSaveTreeGuard {
    std::filesystem::path realSaves;
    std::filesystem::path backup;
    std::filesystem::path recoveryRecord;
    std::unordered_set<std::string> initialEntries;
    std::unordered_set<std::string> backedUpEntries;
    std::string previousSaveRoot;

    explicit RealSaveTreeGuard(const std::string& resolvedWorldPath) {
        if (!std::filesystem::exists(resolvedWorldPath)) return;
        const auto p = std::filesystem::absolute(resolvedWorldPath);
        if (p.parent_path().filename() != "worlds" ||
            p.parent_path().parent_path().filename() != "saves") {
            return;
        }
        beginGuarding(p.parent_path().parent_path());
    }

    explicit RealSaveTreeGuard(GuardCurrentRootTag) {
        const std::string root = SaveSystem::saveRoot();
        beginGuarding(std::filesystem::absolute(
            root.empty() ? std::filesystem::path("saves") : std::filesystem::path(root)));
    }

    ~RealSaveTreeGuard() {
        if (realSaves.empty() || backup.empty()) return;
        if (!std::filesystem::is_directory(backup)) std::terminate();
        for (const auto& entry : backedUpEntries) {
            std::error_code snapshotEc;
            const auto snapshotStatus = std::filesystem::symlink_status(backup / entry, snapshotEc);
            if (snapshotEc || snapshotStatus.type() == std::filesystem::file_type::not_found) {
                std::terminate(); // Never delete original data without its snapshot, including symlinks.
            }
        }
        std::error_code ec;

        if (!backedUpEntries.empty()) {
            std::filesystem::create_directories(realSaves, ec);
            if (ec) std::terminate();
        }

        // Restore every entry that existed when guarding began.
        for (const auto& entry : backedUpEntries) {
            std::filesystem::remove_all(realSaves / entry, ec);
            if (ec) std::terminate(); // Preserve the backup for manual recovery.
            std::filesystem::copy(
                backup / entry, realSaves / entry,
                std::filesystem::copy_options::recursive |
                    std::filesystem::copy_options::copy_symlinks,
                ec);
            if (ec) std::terminate(); // Never discard a failed restoration snapshot.
        }

        // Remove top-level entries created only while the guard was active.
        std::vector<std::filesystem::path> newEntries;
        if (std::filesystem::exists(realSaves, ec)) {
            for (auto it = std::filesystem::directory_iterator(realSaves, ec);
                 it != std::filesystem::directory_iterator(); it.increment(ec)) {
                if (ec) break;
                const std::string name = it->path().filename().string();
                if (initialEntries.find(name) == initialEntries.end()) {
                    newEntries.push_back(it->path());
                }
            }
            if (ec) std::terminate();
        }
        if (ec) std::terminate();
        for (const auto& entry : newEntries) {
            std::filesystem::remove_all(entry, ec);
            if (ec) std::terminate();
        }

        SaveSystem::setSaveRoot(previousSaveRoot);
        // Publish restoration before deleting its snapshot. If interrupted
        // during deletion, the parent must not restore from a partial copy.
        writeRecoveryRecord(false);
        std::filesystem::remove_all(backup, ec);
        if (ec) std::terminate();
        std::filesystem::remove(recoveryRecord, ec);
        if (ec) std::terminate();
    }

    RealSaveTreeGuard(const RealSaveTreeGuard&) = delete;
    RealSaveTreeGuard& operator=(const RealSaveTreeGuard&) = delete;

private:
    void writeRecoveryRecord(bool ready) {
        const auto pending = recoveryRecord.string() + ".pending";
        {
            std::ofstream out(pending);
            out << nlohmann::json{{"source", realSaves.string()},
                                  {"backup", backup.filename().string()},
                                  {"entries", initialEntries},
                                  {"ready", ready}};
            out.close();
            if (!out) throw std::runtime_error("save-tree recovery record write failed");
        }
        std::filesystem::rename(pending, recoveryRecord);
    }

    void beginGuarding(const std::filesystem::path& saves) {
        const char* session = std::getenv("EARTHCALL_SAVE_GUARD_SESSION");
#if !defined(_WIN32)
        if (!session || !*session || !std::filesystem::is_directory(session)) {
            throw std::runtime_error(
                "RealSaveTreeGuard requires CTest or: python3 "
                "tests/support/run_guarded_test.py <test executable> [arguments]");
        }
#endif
        realSaves = saves;
        if (std::filesystem::is_symlink(realSaves))
            throw std::runtime_error("save-tree guard requires a directory, not a symlink root");
        backup = (session && *session ? std::filesystem::path(session)
                                     : std::filesystem::temp_directory_path()) /
            ("earthcall-save-backup-" + std::to_string(
                std::chrono::steady_clock::now().time_since_epoch().count()));
        if (!std::filesystem::create_directory(backup))
            throw std::runtime_error("save-tree backup path already exists");
        recoveryRecord = backup.string() + ".json";
        // The parent can discard an incomplete construction: the source is
        // still untouched until the complete snapshot is published as ready.
        writeRecoveryRecord(false);
        std::error_code ec;

        // Enumerate the real save root once, then back up exactly that complete
        // top-level set. New save categories therefore cannot silently escape
        // restoration merely because this test helper predates their names.
        if (std::filesystem::exists(realSaves, ec)) {
            for (auto it = std::filesystem::directory_iterator(realSaves, ec);
                 it != std::filesystem::directory_iterator(); it.increment(ec)) {
                if (ec) break;
                initialEntries.insert(it->path().filename().string());
            }
            if (ec) throw std::filesystem::filesystem_error("save-tree root enumeration failed", ec);
        }
        if (ec) throw std::filesystem::filesystem_error("save-tree root inspection failed", ec);

        for (const auto& entry : initialEntries) {
            std::filesystem::copy(
                realSaves / entry, backup / entry,
                std::filesystem::copy_options::recursive |
                    std::filesystem::copy_options::copy_symlinks,
                ec);
            if (ec) throw std::filesystem::filesystem_error("save-tree backup failed", ec);
            backedUpEntries.insert(entry);
        }
        previousSaveRoot = SaveSystem::saveRoot();
        writeRecoveryRecord(true);
        SaveSystem::setSaveRoot(realSaves.string());
    }
};


} // namespace TestSupport

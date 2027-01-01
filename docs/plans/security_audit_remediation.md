# Security Audit Remediation Report

**Date:** 2026-08-02
**Scope:** First-party codebase (C++ engine and Python backend)

This document outlines the critical, high, and medium-severity vulnerabilities identified during the codebase security audit and the remediations applied to resolve them.

## 1. Memory, Bounds, and Allocation Hardening

### SaveSystem Decompression Vulnerability
*   **Vulnerability:** `SaveSystem::decompressData` trusted the first 8 bytes of any `.ecsave` as a completely unvalidated `originalSize` integer, blindly allocating `std::vector<uint8_t> uncompressed(originalSize)`. A 9-byte payload of `0xFF` requested a 16-exabyte allocation.
*   **Remediation:** Added rigorous bounds checking. `originalSize` is now checked against a hard 1 GB cap and mathematically cross-checked against the compressed file size to ensure the uncompressed allocation ratio is physically possible (e.g., `< compressed * 1032 + 1024`).

### BinaryPack Allocation
*   **Vulnerability:** `BinaryPack::Reader::readArray` read the element count and immediately resized the output vector without verifying if the requested elements actually exist in the remaining buffer, leading to arbitrary huge allocations.
*   **Remediation:** Moved the buffer bounds-checking logic *before* the `std::vector::resize()` call and upgraded calculations to `uint64_t` to prevent overflow wrap-around.

### BinaryPack Dangling Reference
*   **Vulnerability:** The constructor `Reader(const std::vector<uint8_t>&)` could be silently invoked with an rvalue (e.g. an anonymous vector literal), immediately leading to a dangling pointer on the destroyed temporary.
*   **Remediation:** Explicitly deleted the rvalue reference constructors (`Reader(const std::vector<uint8_t>&&) = delete;`).

### LanguageSystem Unbounded Growth
*   **Vulnerability:** `LanguageSystem` was susceptible to unbounded memory growth on two fronts: the `_utteranceQueue` lacked limits, and `resolve()` interned an endless number of `Lexeme` items.
*   **Remediation:** Capped the queue at 1,000 items and restricted incoming payload lengths. Implemented LRU eviction in `resolve()` capped at 1,000 active lexemes. Fixed a memory leak where evicted Lexemes were leaving dangling pointers inside `Zone` Formations by explicitly calling `mgr.active().removeFromFormation(oldest.get())`.

## 2. Path Traversal and I/O Manipulation

### Save Label Path Traversal
*   **Vulnerability:** `SaveSystem::makeFilename` appended user-provided `customLabel` strings directly to the path without escaping directory separators or traversal sequences like `..`.
*   **Remediation:** Introduced `sanitizeLabel()` to clean directory separators and neuter `..` patterns into `__`.

### Arbitrary File Interaction via Log Files
*   **Vulnerability:** `SaveSystem::listFiles` iterated over the log file paths directly. If the log file was corrupted or manipulated, it could read or delete arbitrary files across the file system.
*   **Remediation:** Verified absolute path resolution for each entry. The entry must now stringently resolve to a subdirectory of the application's `saves` folder.

### Malformed Msgpack Crash
*   **Vulnerability:** `readSaveData` executed `nlohmann::json::from_msgpack(decompressed)` without exception handling. A malformed msgpack payload crashed the entire process.
*   **Remediation:** Wrapped the parsing process in a `try...catch` block, gracefully returning a fallback null object on failure.

### Corrupted zlib Fallback
*   **Vulnerability:** When `compressData` failed, it returned the raw msgpack data without appending the 8-byte length prefix. As a result, `decompressData` inadvertently interpreted the first 8 bytes of the msgpack layout as an uncompressed length, causing a garbage allocation.
*   **Remediation:** Modified `compressData` to explicitly throw a `std::runtime_error` rather than returning a malformed fallback.

## 3. Network and Concurrency Flaws

### Thread Safety in Timestamps
*   **Vulnerability:** `SaveSystem::timestamp` invoked `std::localtime`, which relies on an internal static buffer and is not thread-safe.
*   **Remediation:** Swapped to `localtime_r` (POSIX) and `localtime_s` (Windows) via preprocessor directives.

### WebSocket Denial of Service
*   **Vulnerability:** `WebSocketServer` inherited `websocketpp`'s 32 MB max message size default, allowing a few malicious clients to rapidly exhaust server heap.
*   **Remediation:** Bound `websocketpp`'s message limit down to 1 MB (`set_max_message_size(1024 * 1024)`).

### WebSocket Use-After-Free
*   **Vulnerability:** The `connections` set in `WebSocketServer` was accessed unsafely across `asio` worker threads.
*   **Remediation:** Thread-safety secured via standard `std::mutex` locking during insertions, removals, and broadcasts. Also bound the server to `127.0.0.1` and implemented basic Origin validation.

### CloudStorage Thread Safety & Defaults
*   **Vulnerability:** `g_endpoint` and `g_authToken` suffered data races in asynchronous thread access, and the fallback configuration operated over plaintext `http://`.
*   **Remediation:** Implemented `std::mutex` around global Cloud config. Removed the plaintext URL to `https://localhost:8080`. Removed the fake "success callback" upon network failure, and pulled the token via `EARTHCALL_CLOUD_TOKEN` environment variable. Filenames appended to the URL path are now properly URL encoded.

## 4. Substrate Security and Injection

### RealWebView Security Bridge
*   **Vulnerability:** `RealWebView::navigate` and `RealWebView::_handleWebMessage` bypassed `SecurityManager` entirely, providing unvetted ingress for navigation and Javascript messages.
*   **Remediation:** Integrated `SecurityManager::validateURL` and `SecurityManager::validateMessage` comprehensively into the bridging flow. 
*   **Vulnerability:** `RealWebView::sendMessageToWeb` appended unescaped message strings into its JavaScript bridge execution via literal string concatenation, exposing an injection vulnerability.
*   **Remediation:** Messages are now serialized through `nlohmann::json` to guarantee safe string escaping when injecting into the webpage context.
*   **Vulnerability:** `executeJavaScript` was aggressively running `sanitizeJavaScript` against *all* engine-defined Javascript, risking corruption of the internal bridge code.
*   **Remediation:** Removed the sanitizer wrapper around `executeJavaScript` as the bridge does not parse untrusted evaluation targets internally.

### SecurityManager Refinements
*   **Vulnerability:** `isURLWhitelisted()` failed "open" when the whitelist config was empty, allowing all domains through.
*   **Remediation:** Forced `isURLWhitelisted()` to fail closed on an empty list.
*   **Vulnerability:** `isURLBlacklisted()` used a basic substring `find()`, allowing a domain like `malicious-domain.com/trusted.com` to bypass filters.
*   **Remediation:** Implemented proper hostname extraction and validation (exact match or subdomain termination).
*   **Vulnerability:** `sanitizeJavaScript()` utilized basic string replacing that could be trivially bypassed.
*   **Remediation:** Overhauled the denylist to leverage robust `std::regex` replacements to strip variations like `eval  (` or `window['eval']`.
*   **Vulnerability:** `_sourceActivityCount` map inside `logEvent` grew unconditionally.
*   **Remediation:** Capped map size with strict eviction to prevent resource exhaustion.

### Python Backend Over-Privileging
*   **Vulnerability:** Flask initialized wildcard `cors_allowed_origins="*"`, and WebSocket event (`sockets/events.py`) broadcasted `law_action` events unauthenticated.
*   **Remediation:** Capped CORS exclusively to `trusted.earthcall.com` and `localhost:3000`. Wired a basic token authorization check around the sensitive broadcast routes.


## 5. Code Diffs

[Historical code diffs](security-audit-remediation/historical-code-diffs.md) contain the original diff block. The [complete original report](security_audit_remediation_original.md) preserves the original bytes and its relative-link base.

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*

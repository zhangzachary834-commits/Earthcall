#pragma once
#include <string>

// Temporary POSIX storage driver for typed field codecs. Keys are relative
// to this SaveSystem root and never interpreted as user-supplied paths.
namespace SaveSystem {
bool publishFieldSnapshot(const std::string& text, std::string& reference);
bool readFieldSnapshot(const std::string& reference, std::string& text);
}

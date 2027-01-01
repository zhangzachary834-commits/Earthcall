#pragma once
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include <string>

// Read-only First Mover check, Codex / GPT-6.3 Astra
// 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-18 17:34 PST.
// Authored Laws write each marker. Equality proves neither permission nor
// successful publication. Each caller must check the accompanying state.
namespace CheckpointOccurrence {
inline bool matches(Singular& owner, const PropertyPath& path, const std::string& id) {
    PropertyValue actual;
    return !id.empty() && lawGetValue(owner, path, actual) && actual == PropertyValue(id);
}
}

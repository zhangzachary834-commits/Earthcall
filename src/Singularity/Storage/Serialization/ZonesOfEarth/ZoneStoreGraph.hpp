#pragma once
#include "json.hpp"
#include <memory>
#include <vector>

class Zone;

// Identity-store references are scoped to the exact roster being saved or
// hydrated. Never search whichever Zones happen to be active on screen.
namespace ZoneStoreGraph {
using Roster=std::vector<std::shared_ptr<Zone>>;
nlohmann::json document(const Zone&, const Roster&);
void restore(Zone&, const nlohmann::json& records, const Roster&);
}

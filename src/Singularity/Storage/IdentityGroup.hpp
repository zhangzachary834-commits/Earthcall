#pragma once
#include "json.hpp"
#include <vector>

namespace SaveSystem {
// Transient native save plan. Never interpreted as in-world state.
struct IdentityGroup {
    struct Item { std::string identifier; nlohmann::json document; };
    std::vector<Item> materials, laws, zones, homes;
};
bool publishIdentityGroup(const IdentityGroup&);
bool recoverIdentityGroup();
}

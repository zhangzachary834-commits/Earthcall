#pragma once
#include <functional>
#include <memory>
#include <string>

class MembershipWatch;
class Zone;

// Resolve a Zone's directed role and independently a retained Formation.
// The caller keeps the watch live and verifies both Zone registrations.
// The returned predicate checks endpoint identity and direct membership
// at publication. The watch supplies uninterrupted membership in between.
std::function<bool()> watchRoleMembership(MembershipWatch& watch,
    std::shared_ptr<Zone> origin, const std::string& role,
    std::shared_ptr<Zone> holder, const std::string& formationName);

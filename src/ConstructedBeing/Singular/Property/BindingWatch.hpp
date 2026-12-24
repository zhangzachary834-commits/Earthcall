#pragma once
#include "Singularity/Core/StringId.hpp"
#include <memory>
#include <unordered_map>

class Singular;

// Transient machine evidence for synchronous transactions. No persisted
// state and no ownership of a bearer or cell (especially a weak cell).
// A new capture after a detach gets a fresh flag. Copies of an earlier
// capture must continue to fail, even across nested dispatch.
class BindingWatch {
    using Flag=std::shared_ptr<bool>;
    inline static thread_local BindingWatch* active=nullptr;
    BindingWatch* previous=active;
    std::unordered_map<const Singular*,std::unordered_map<uint32_t,Flag>> watched;
public:
    BindingWatch() { active=this; }
    ~BindingWatch() { active=previous; }
    BindingWatch(const BindingWatch&)=delete;
    BindingWatch& operator=(const BindingWatch&)=delete;

    static std::shared_ptr<const bool> capture(const Singular& owner,Earthcall::StringId key) {
        if (!active) return {};
        auto& flag=active->watched[&owner][key.value];
        if (!flag || !*flag) flag=std::make_shared<bool>(true);
        return flag;
    }
    // Moving out or assigning the bearer replaces even its inline slots.
    static void replaced(const Singular& owner) noexcept {
        for (auto* scope=active;scope;scope=scope->previous) {
            auto bearer=scope->watched.find(&owner);
            if (bearer==scope->watched.end()) continue;
            for (auto& pair:bearer->second) if (pair.second) *pair.second=false;
        }
    }
    static void changed(const Singular& owner,Earthcall::StringId key) noexcept {
        for (auto* scope=active;scope;scope=scope->previous) {
            auto bearer=scope->watched.find(&owner);
            if (bearer==scope->watched.end()) continue;
            auto entry=bearer->second.find(key.value);
            if (entry!=bearer->second.end() && entry->second) *entry->second=false;
        }
    }
};

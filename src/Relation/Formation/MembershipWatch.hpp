#pragma once

#include <vector>

class Singular;

// Kernel evidence for positive direct membership during a synchronous
// dispatch. The caller resolves and pins both ends and verifies initial
// presence. No subscriptions, ownership or persisted state outlive the scope.
class MembershipWatch {
    struct Entry { const Singular* container; const Singular* member; };
    std::vector<Entry> entries;
    bool valid=true;
    inline static thread_local MembershipWatch* active=nullptr;
    MembershipWatch* previous=active;
public:
    MembershipWatch() { active=this; }
    ~MembershipWatch() { active=previous; }
    MembershipWatch(const MembershipWatch&)=delete;
    MembershipWatch& operator=(const MembershipWatch&)=delete;

    void requirePresent(const Singular& container,const Singular* member,bool present) {
        if (!member || !present) valid=false;
        else entries.push_back({&container,member});
    }
    bool uninterrupted() const noexcept { return valid; }

    // Test the post-change container only for explicitly watched members.
    // Nested publications must also invalidate their enclosing scopes.
    template<class Contains>
    static void changed(const Singular& container,Contains contains) noexcept {
        for (auto* w=active;w;w=w->previous) {
            if (!w->valid) continue;
            for (const auto& e:w->entries)
                if (e.container==&container && !contains(e.member)) {
                    w->valid=false;
                    break;
                }
        }
    }
    static void departed(const Singular& container,const Singular* member) noexcept {
        changed(container,[member](const Singular* item){ return item!=member; });
    }
    static void cleared(const Singular& container) noexcept {
        changed(container,[](const Singular*){ return false; });
    }
};

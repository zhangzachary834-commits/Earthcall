#pragma once
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "ConstructedBeing/Singular/Singular.hpp"
#include "Singularity/TransferPolicy.hpp"
#include <optional>
#include <set>
#include <unordered_map>

// Transient optimistic validation for one synchronous Law dispatch. No world
// state lives here. The host pins every owner and declares direct scalar paths.
// Only successful Compare reads supply values, under their original authority.
// No re-running policies, notification handlers or projected getters at commit.
// Capture identity without retaining a strong observer. In particular an
// expired weak observation must not be rescued by the transaction itself.
struct GroupedBinding {
    CellId cell{};
    CellOwnershipMode mode=CellOwnershipMode::InlineValue;
    uint64_t revision=0;
    bool live=true;

    static GroupedBinding capture(const Singular& owner,Earthcall::StringId key) {
        GroupedBinding b{owner.getPropertyCell(key),owner.getPropertyCellMode(key)};
        if (!b.cell.valid()) {
            b.live=b.mode==CellOwnershipMode::InlineValue;
            return b;
        }
        const auto* c=PropertyCellTable::instance().getCell(b.cell);
        b.live=c && c->strongCount && !c->isUniqueLocked &&
               (b.mode==CellOwnershipMode::Shared || b.mode==CellOwnershipMode::Weak);
        if (b.live) b.revision=c->revision;
        return b;
    }
    bool matches(const Singular& owner,Earthcall::StringId key) const {
        const auto now=capture(owner,key);
        return live && now.live && cell==now.cell && mode==now.mode && revision==now.revision;
    }
};

class Relation;
class GroupedReadSet {
    struct Entry {
        const Singular* owner;
        Earthcall::StringId key;
        bool required;
        GroupedBinding binding;
        std::optional<PropertyValue> seen;
    };
    inline static thread_local GroupedReadSet* active = nullptr;
    GroupedReadSet* previous = active;
    std::string name;
    std::function<bool()> sameMembership;
    std::unordered_map<std::string,Entry> reads;
    const decltype(TransferPolicy::instance().accessPolicyRevision()) revision =
        TransferPolicy::instance().accessPolicyRevision();
    // Key by the actual edge, never by type or endpoint spelling alone.
    // Do not make a publication depend on unrelated subjects evaluated
    // during the same tick. Only the publishing subject's witnesses apply.
    using Witnesses=std::unordered_map<const Relation*,std::function<bool()>>;
    struct Absences {
        std::set<std::pair<std::string,std::string>> queries;
        std::vector<const Singular*> zones;
        bool unresolved=false;
    };
    struct Proof {
        Witnesses edges;
        Absences missing;
        // Each observed Any requires one complete surviving branch.
        std::vector<std::vector<Proof>> alternatives;
        bool absenceValid=true;
        void checkAbsences(const Singular& subject) {
            if (missing.unresolved || !missing.queries.empty())
                absenceValid=stillAbsent(subject,missing);
            for (auto& group:alternatives)
                for (auto& branch:group) branch.checkAbsences(subject);
        }
        bool holds() const {
            if (!absenceValid) return false;
            for (const auto& edge:edges) if (!edge.second()) return false;
            for (const auto& group:alternatives) {
                bool found=false;
                for (const auto& branch:group)
                    if (branch.holds()) { found=true; break; }
                if (!found) return false;
            }
            return true;
        }
    };
    std::unordered_map<const Singular*,Proof> proofs;
    static bool stillAbsent(const Singular&,const Absences&);
    bool invalid=false;
public:
    GroupedReadSet(std::string scope, std::function<bool()> stable)
        : name(std::move(scope)),sameMembership(std::move(stable)) { active=this; }
    GroupedReadSet(const GroupedReadSet&)=delete;
    GroupedReadSet& operator=(const GroupedReadSet&)=delete;
    ~GroupedReadSet() { active=previous; }

    void watch(const std::string& prefix,const Singular& owner,const std::string& key,bool required) {
        const auto id=Earthcall::StringInterner::intern(key);
        if (key.empty() || !reads.emplace(prefix+key,Entry{&owner,
                id,required,GroupedBinding::capture(owner,id),{}}).second) invalid=true;
    }
    static void observe(const PropertyPath& path,const PropertyValue& value) {
        if (!active || active->invalid) return;
        auto it=active->reads.find(path.toString());
        if (it==active->reads.end()) return;
        auto& e=it->second;
        if (!(std::holds_alternative<bool>(value) || std::holds_alternative<double>(value) ||
              std::holds_alternative<int>(value) || std::holds_alternative<std::string>(value)) ||
            (e.seen && !(*e.seen==value))) active->invalid=true;
        else if (!e.seen) e.seen=value;
    }
    static bool recording() { return active && !active->invalid; }
    static void observeRelated(const Singular& subject,const Relation& edge);
    static void observeAbsence(const Singular&,const std::string& type,std::string other);
    // Only pure graph predicates may enter this path. Never read an extra
    // Property or attempt a different transfer to rescue a denied operation.
    template<class Predicates,class Event>
    static bool alternatives(const Singular& subject,const Predicates& predicates,const Event& event) {
        auto& frame=active->proofs[&subject];
        Proof parent=std::move(frame);
        std::vector<Proof> satisfied;
        try {
            for (const auto& predicate:predicates) {
                frame=Proof{};
                if (predicate && predicate(event,subject)) satisfied.push_back(std::move(frame));
            }
        } catch (...) {
            frame=std::move(parent);
            throw;
        }
        frame=std::move(parent);
        if (satisfied.empty()) return false;
        frame.alternatives.push_back(std::move(satisfied));
        return true;
    }
    static bool consume(const std::string& scope,const Singular& subject) {
        auto* set=active;
        if (!set || set->invalid || set->name!=scope || !set->sameMembership) return false;
        set->invalid=true; // one publication attempt per scope, including failures
        // Enumerate providers before the remaining membership, policy and
        // scalar checks. No callbacks between the final checks and writes.
        auto proof=set->proofs.find(&subject);
        if (proof!=set->proofs.end()) proof->second.checkAbsences(subject);
        if (!set->sameMembership() ||
            set->revision!=TransferPolicy::instance().accessPolicyRevision()) return false;
        if (proof!=set->proofs.end() && !proof->second.holds()) return false;
        bool witnessed=false;
        for (const auto& pair:set->reads) {
            const auto& e=pair.second;
            if (!e.seen) {
                if (e.required) return false;
                continue;
            }
            if (!e.owner->isPlainDynamicSlot(e.key) || !e.binding.matches(*e.owner,e.key)) return false;
            const auto* current=e.owner->getDynamicPropertyPtr(e.key);
            if (!current || !(*current==*e.seen)) return false;
            witnessed=true;
        }
        return witnessed;
    }
};

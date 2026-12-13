#include "../../ConstructedBeing/Singular/Lexeme/Lexeme.hpp"
#include "Formation.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/ComputedProperty.hpp"
#include "ConstructedBeing/Singular/Property/PropertyRef.hpp"
#include <GLFW/glfw3.h>
#include <glm/gtc/matrix_transform.hpp>
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <mutex>
#include <unordered_map>
#include <unordered_set>
#include <map>
#include <queue>
#include <set>
#include <utility>
#include "Singularity/Screen/Renderer.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"

namespace {
struct FormationMemberIndex {
    std::mutex mutex;
    std::unordered_map<const Singular*, std::unordered_set<Formation*>> byMember;
};

FormationMemberIndex& formationMemberIndex() {
    static auto* index = new FormationMemberIndex();
    return *index;
}

void registerFormationMember(Formation* f, const Singular* s) {
    if (!f || !s) return;
    auto& idx = formationMemberIndex();
    std::lock_guard<std::mutex> lock(idx.mutex);
    idx.byMember[s].insert(f);
}

void unregisterFormationMember(Formation* f, const Singular* s) {
    if (!f || !s) return;
    auto& idx = formationMemberIndex();
    std::lock_guard<std::mutex> lock(idx.mutex);
    auto it = idx.byMember.find(s);
    if (it == idx.byMember.end()) return;
    it->second.erase(f);
    if (it->second.empty()) idx.byMember.erase(it);
}

void unregisterAllFormationMembers(Formation* f, const std::vector<Singular*>& members, const Singular* root) {
    if (!f || (members.empty() && !root)) return;
    auto& idx = formationMemberIndex();
    std::lock_guard<std::mutex> lock(idx.mutex);
    auto detach = [&](const Singular* s) {
        if (!s) return;
        auto it = idx.byMember.find(s);
        if (it == idx.byMember.end()) return;
        it->second.erase(f);
        if (it->second.empty()) idx.byMember.erase(it);
    };
    for (const Singular* s : members) detach(s);
    detach(root);
}

void registerAllFormationMembers(Formation* f, const std::vector<Singular*>& members, const Singular* root) {
    if (!f || (members.empty() && !root)) return;
    auto& idx = formationMemberIndex();
    std::lock_guard<std::mutex> lock(idx.mutex);
    for (const Singular* s : members) {
        if (s) idx.byMember[s].insert(f);
    }
    if (root) idx.byMember[root].insert(f);
}
} // namespace


// Formation definition: bidirectional Singular Relation-graph with at least two Relations that look visually like a
// cycle—such that if you were to only traverse it in one direction, you could end up back at the starting Singular.
// The philosophical reason is that a Formation represents true more-ness than individual. If they depend top-down
// that is not really a self-crystallizing structure but rather a hierarchical Relation.

void Formation::buildProperties() {
    registerProperty(std::make_unique<PropertyRef<Formation, std::string>>(
        "relationTypeTag", this, &Formation::relationTypeTag));
    registerProperty(std::make_unique<ComputedProperty<Formation, std::string>>(
        "root", this, &Formation::propRoot, nullptr));
    registerProperty(std::make_unique<ComputedProperty<Formation, int>>(
        "memberCount", this, &Formation::propMemberCount, nullptr));
    registerProperty(std::make_unique<ComputedProperty<Formation, std::shared_ptr<PropertyList>>>(
        "members", this, &Formation::propMembers, nullptr));
}

std::string Formation::propRoot() const {
    return _root ? _root->getIdentifier() : std::string{};
}

int Formation::propMemberCount() const {
    return static_cast<int>(members.size());
}

std::shared_ptr<PropertyList> Formation::propMembers() const {
    auto list = std::make_shared<PropertyList>();
    for (const Singular* member : members) {
        if (member) list->elements.emplace_back(member->getIdentifier());
    }
    return list;
}

std::string Formation::nextFormationId() {
    static std::atomic<unsigned long long> next{1};
    return "formation-" + std::to_string(next.fetch_add(1));
}

namespace {
glm::vec3 extractScale(const glm::mat4& transform) {
    glm::vec3 scale(glm::length(glm::vec3(transform[0])),
                    glm::length(glm::vec3(transform[1])),
                    glm::length(glm::vec3(transform[2])));
    if (scale.x <= 1e-6f) scale.x = 1.0f;
    if (scale.y <= 1e-6f) scale.y = 1.0f;
    if (scale.z <= 1e-6f) scale.z = 1.0f;
    return scale;
}
}

Formation::Formation(const std::vector<Singular*>& members) {
    for(const auto& member : members) {
        addMember(member);
    }
}

Formation::Formation(const Formation& o)
    : Singular(o), members(o.members), relationMgr(o.relationMgr),
      subformations(cloneSubformations(o.subformations, 0)),
      pendingRelations(o.pendingRelations),
      relationTypeTag(o.relationTypeTag), _root(o._root) {
    registerAllFormationMembers(this, members, _root);
}

Formation& Formation::operator=(const Formation& o) {
    if (this != &o) {
        unregisterAllFormationMembers(this, members, _root);
        Singular::operator=(o);
        members = o.members;
        relationMgr = o.relationMgr;
        subformations = cloneSubformations(o.subformations, 0);
        relationTypeTag = o.relationTypeTag;
        _root = o._root;
        pendingRelations = o.pendingRelations;
        // _formationId intentionally kept: assignment replaces content,
        // not identity.
        registerAllFormationMembers(this, members, _root);
    }
    return *this;
}

Formation::~Formation() {
    unregisterAllFormationMembers(this, members, _root);
}

void Formation::forgetBeingEverywhere(const Singular* being) {
    if (!being) return;
    bool removedAny = false;
    {
        auto& idx = formationMemberIndex();
        std::lock_guard<std::mutex> lock(idx.mutex);
        auto it = idx.byMember.find(being);
        if (it == idx.byMember.end()) return;
        for (Formation* f : it->second) {
            if (!f) continue;
            const auto oldSize = f->members.size();
            f->members.erase(std::remove(f->members.begin(), f->members.end(), being),
                             f->members.end());
            if (f->members.size() != oldSize) removedAny = true;
            if (f->_root == being) {
                f->_root = nullptr;
                removedAny = true;
            }
        }
        idx.byMember.erase(it);
    }
    if (removedAny && Universe::isAlive()) {
        Universe::instance().bumpStructuralRevision();
    }
}



void Formation::addElement(const Singular& s) {
    addMember(const_cast<Singular*>(&s));
}

void Formation::removeElement(const Singular& s) {
    releaseMember(const_cast<Singular*>(&s));
}

// A Formation cannot be its own member. `Formation : public Singular` makes
// `f.addMember(&f)` well-typed, and it used to be accepted in silence — the
// self-ground AUTHORED_CATEGORIES.md §7 says must be refused loudly. Identity
// is checked by pointer AND by identifier, because a being that inherits
// Formation twice over (BodyPart is an Object and a Formation) arrives through
// a different base subobject with the same name.
bool Formation::isSelf(const Singular* s) const {
    if (!s) return false;
    if (s == static_cast<const Singular*>(this)) return true;
    const std::string mine = getIdentifier();
    return !mine.empty() && s->getIdentifier() == mine;
}

bool Formation::admitMember(Singular* s) {
    if (!s) return false;
    if (isSelf(s)) {
        std::fprintf(stderr,
            "Formation '%s': REFUSED to hold itself as a member. A formation "
            "grounded in itself has no ground — that is the infinite regress "
            "the First Mover principle exists to forbid.\n",
            getIdentifier().c_str());
        return false;
    }
    if (hasMember(s)) return false;
    members.push_back(s);
    registerFormationMember(this, s);
    return true;
}

void Formation::addMember(Singular* s) {
    if (!admitMember(s)) return;
    // Relations may already name this being — that is what loading a save
    // does. Integrate them now rather than never.
    reintegrateRelationsFor(s);
    retryPendingRelations();
}

bool Formation::setRoot(Singular* s) {
    if (!s) {
        std::fprintf(stderr,
            "Formation '%s': REFUSED a null root. Use clearRoot() to say a "
            "formation is a set rather than a category.\n",
            getIdentifier().c_str());
        return false;
    }
    if (isSelf(s)) {
        std::fprintf(stderr,
            "Formation '%s': REFUSED to be its own root. A category that is "
            "its own ground defines itself by itself (AUTHORED_CATEGORIES.md §7).\n",
            getIdentifier().c_str());
        return false;
    }
    addMember(s);              // the root is always a member
    _root = s;
    return true;
}

bool Formation::hasMember(const Singular* s) const {
    return s && std::find(members.begin(), members.end(), s) != members.end();
}

Singular* Formation::findMemberByIdentifier(const std::string& identifier) const {
    return findMemberByIdentifierAt(identifier, 0);
}

Singular* Formation::findMemberByIdentifierAt(const std::string& identifier, int depth) const {
    if (identifier.empty()) return nullptr;
    for (auto* member : members) {
        if (member && member->getIdentifier() == identifier) {
            return member;
        }
    }
    if (subformations.empty()) return nullptr;
    if (depth + 1 >= kMaxFormationDepth) {
        std::fprintf(stderr,
            "Formation '%s': subformation nesting reached kMaxFormationDepth (%d); "
            "lookup of '%s' stops here. Bounds are doctrine — a formation that "
            "needs a deeper one is in the wrong shape.\n",
            getIdentifier().c_str(), kMaxFormationDepth, identifier.c_str());
        return nullptr;
    }
    for (const auto& sub : subformations) {
        if (!sub) continue;
        if (Singular* found = sub->findMemberByIdentifierAt(identifier, depth + 1)) {
            return found;
        }
    }
    return nullptr;
}

bool Formation::releaseMember(Singular* s) {
    return releaseMemberAt(s, 0);
}

bool Formation::releaseMemberAt(Singular* s, int depth) {
    if (!s) return false;
    bool found = false;
    const auto it = std::remove(members.begin(), members.end(), s);
    if (it != members.end()) {
        members.erase(it, members.end());
        found = true;
    }
    if (_root == s) _root = nullptr;
    unregisterFormationMember(this, s);
    relationMgr.removeInvolving(s);
    if (subformations.empty()) return found;
    if (depth + 1 >= kMaxFormationDepth) {
        std::fprintf(stderr,
            "Formation '%s': subformation nesting reached kMaxFormationDepth (%d); "
            "release stops here and a member may still dangle below.\n",
            getIdentifier().c_str(), kMaxFormationDepth);
        return found;
    }
    for (const auto& sub : subformations) {
        if (!sub) continue;
        found = sub->releaseMemberAt(s, depth + 1) || found;
    }
    return found;
}

void Formation::removeMember(Singular* s) {
    releaseMember(s);
}

void Formation::clearMembers() {
    unregisterAllFormationMembers(this, members, _root);
    members.clear();
    subformations.clear();
    _root = nullptr;
}

void Formation::clearRelations() {
    relationMgr = RelationManager{};
    subformations.clear();
}

void Formation::clear() {
    unregisterAllFormationMembers(this, members, _root);
    members.clear();
    relationMgr = RelationManager{};
    subformations.clear();
    relationTypeTag.clear();
    _root = nullptr;
}

bool Formation::reachesDirected(const std::string& from, const std::string& to,
                                const std::string& type) const {
    if (from.empty() || to.empty()) return false;
    if (from == to) return true;

    std::map<std::string, std::vector<std::string>> out;
    for (const auto& rel : relationMgr.getAll()) {
        if (!rel || !rel->directed) continue;
        if (rel->type != type) continue;
        out[rel->aId()].push_back(rel->bId());
    }

    std::unordered_set<std::string> seen{from};
    std::vector<std::string> stack{from};
    while (!stack.empty()) {
        const std::string curr = stack.back();
        stack.pop_back();
        auto it = out.find(curr);
        if (it == out.end()) continue;
        for (const auto& next : it->second) {
            if (next == to) return true;
            if (seen.insert(next).second) stack.push_back(next);
        }
    }
    return false;
}

bool Formation::directedMaximalMembers(const std::string& relationType,
                                      const std::vector<Singular*>& eligible,
                                      std::vector<Singular*>& maximal,
                                      std::string& unresolved) const {
    // Zach asks for authored ordering; World Forger's Nov. 30 addendum gives
    // the reverse-topological recurrence. This is only its graph arithmetic.
    // Never turn the incidental traversal/output order into a tie breaker.
    // Permit callers to replace their eligibility vector with the result.
    std::vector<Singular*> aliasedInput;
    const auto* input = &eligible;
    if (&eligible == &maximal) {
        aliasedInput = eligible;
        input = &aliasedInput;
    }
    maximal.clear();
    unresolved.clear();
    const auto refuse = [&](const char* cause) {
        maximal.clear();
        unresolved = cause;
        return false;
    };
    if (relationType.empty()) return refuse("missing-relation-kind");
    for (const auto& pending : pendingRelations) {
        if (!pending || pending->type == relationType)
            return refuse("pending-relation-endpoints");
    }

    std::vector<Singular*> vertices;
    std::unordered_map<const Singular*, size_t> slots;
    std::unordered_map<std::string, const Singular*> identifiers;
    for (Singular* member : members) {
        if (!member) return refuse("missing-member");
        if (slots.count(member)) continue;
        const auto id = member->getIdentifier();
        if (id.empty()) return refuse("missing-member-identifier");
        const auto [identity, inserted] = identifiers.emplace(id, member);
        if (!inserted && identity->second != member)
            return refuse("ambiguous-member-identifier");
        slots.emplace(member, vertices.size());
        vertices.push_back(member);
    }

    std::vector<unsigned char> selected(vertices.size(), 0);
    for (Singular* member : *input) {
        const auto found = slots.find(member);
        if (found == slots.end()) return refuse("eligible-not-member");
        selected[found->second] = 1;
    }
    // Compact adjacency: one offset range per vertex and one contiguous
    // target array, rather than an allocation for every nonempty vertex.
    std::vector<size_t> offsets(vertices.size() + 1, 0);
    std::vector<size_t> indegree(vertices.size(), 0);
    for (const auto& edge : relationMgr.getAll()) {
        if (!edge) return refuse("missing-relation");
        if (edge->type != relationType) continue;
        if (!edge->directed) return refuse("undirected-order-edge");
        if (!edge->hasEndpoints()) return refuse("unresolved-relation-endpoints");
        const auto from = slots.find(edge->a());
        const auto to = slots.find(edge->b());
        if (from == slots.end() || to == slots.end())
            return refuse("relation-endpoint-not-member");
        ++offsets[from->second + 1];
        ++indegree[to->second];
    }
    for (size_t i = 1; i < offsets.size(); ++i) offsets[i] += offsets[i - 1];
    std::vector<size_t> outgoing(offsets.back());
    auto nextOffset = offsets;
    for (const auto& edge : relationMgr.getAll()) {
        if (edge->type != relationType) continue;
        outgoing[nextOffset[slots.at(edge->a())]++] = slots.at(edge->b());
    }

    // Kahn traversal is bounded by the supplied graph, without recursion or
    // a new policy budget. Validate the WHOLE graph before eligibility masks
    // can exclude an inactive intermediary or conceal a cycle.
    std::vector<size_t> topology;
    topology.reserve(vertices.size());
    for (size_t i = 0; i < vertices.size(); ++i)
        if (indegree[i] == 0) topology.push_back(i);
    for (size_t cursor = 0; cursor < topology.size(); ++cursor) {
        const auto vertex = topology[cursor];
        for (size_t e = offsets[vertex]; e < offsets[vertex + 1]; ++e) {
            const auto next = outgoing[e];
            if (--indegree[next] == 0) topology.push_back(next);
        }
    }
    if (topology.size() != vertices.size()) return refuse("directed-cycle");

    std::vector<unsigned char> higher(vertices.size(), 0);
    for (auto it = topology.rbegin(); it != topology.rend(); ++it) {
        for (size_t e = offsets[*it]; e < offsets[*it + 1]; ++e) {
            const auto next = outgoing[e];
            if (selected[next] || higher[next]) {
                higher[*it] = 1;
                break;
            }
        }
    }
    for (size_t i = 0; i < vertices.size(); ++i)
        if (selected[i] && !higher[i]) maximal.push_back(vertices[i]);
    return true;
}

bool Formation::mayAdmitRelation(const std::shared_ptr<Relation>& r) const {
    if (!r || !r->hasEndpoints()) return false;
    if (r->a() == r->b()) return false;
    if (!r->directed) return true;   // mutual bonds are a set, not a regress
    return !reachesDirected(r->bId(), r->aId(), r->type);
}

bool Formation::retainRelation(const std::shared_ptr<Relation>& r) {
    if (!mayAdmitRelation(r) || !relationMgr.retain(r)) return false;
    integrateRelationTopology(r);
    return true;
}

bool Formation::addRelation(const std::shared_ptr<Relation>& r) {
    if (!r) return false;
    if (!r->hasEndpoints()) {
        Singular* aBeing = r->a() ? r->a() : findMemberByIdentifier(r->aId());
        Singular* bBeing = r->b() ? r->b() : findMemberByIdentifier(r->bId());
        if (aBeing && bBeing) {
            r->bind(aBeing, bBeing);
        }
    }
    if (!r->hasEndpoints()) {
        const bool alreadyPending = std::any_of(
            pendingRelations.begin(), pendingRelations.end(),
            [&r](const std::shared_ptr<Relation>& p) {
                return p && p->type == r->type && p->aId() == r->aId() && p->bId() == r->bId();
            });
        if (!alreadyPending) {
            pendingRelations.push_back(r);
            std::fprintf(stderr,
                "Formation '%s': PENDING relation '%s' (%s -> %s) waiting for Singular endpoints.\n",
                getIdentifier().c_str(), r->type.c_str(), r->aId().c_str(), r->bId().c_str());
        }
        return false;
    }
    if (!mayAdmitRelation(r)) {
        if (r->a() == r->b()) {
            std::fprintf(stderr,
                "Formation '%s': REFUSED relation '%s' from '%s' to itself. "
                "A being is not its own ground.\n",
                getIdentifier().c_str(), r->type.c_str(), r->aId().c_str());
        } else {
            std::fprintf(stderr,
                "Formation '%s': REFUSED directed relation '%s' %s -> %s: it "
                "closes a cycle among '%s' edges, and a kind that is its own "
                "ancestor has no ground (AUTHORED_CATEGORIES.md §7). The edge is "
                "refused whole; no other edge is dropped to 'break' the cycle, "
                "because that would discard an authorship no one revoked.\n",
                getIdentifier().c_str(), r->type.c_str(), r->aId().c_str(),
                r->bId().c_str(), r->type.c_str());
        }
        return false;
    }
    auto pit = std::find(pendingRelations.begin(), pendingRelations.end(), r);
    if (pit != pendingRelations.end()) {
        pendingRelations.erase(pit);
    }
    relationMgr.add(r);
    integrateRelationTopology(r);
    return true;
}

void Formation::retryPendingRelations() {
    if (pendingRelations.empty() || _integrating) return;
    _integrating = true;
    auto pending = std::move(pendingRelations);
    pendingRelations.clear();
    for (const auto& r : pending) {
        if (!r) continue;
        if (!r->hasEndpoints()) {
            Singular* aBeing = r->a() ? r->a() : findMemberByIdentifier(r->aId());
            Singular* bBeing = r->b() ? r->b() : findMemberByIdentifier(r->bId());
            if (aBeing && bBeing) {
                r->bind(aBeing, bBeing);
            }
        }
        if (!r->hasEndpoints()) {
            pendingRelations.push_back(r);
        } else {
            addRelation(r);
        }
    }
    _integrating = false;
}

bool Formation::removeRelation(const std::shared_ptr<Relation>& r) {
    bool removed = relationMgr.remove(r);
    for (auto it = subformations.begin(); it != subformations.end();) {
        if (!*it) {
            it = subformations.erase(it);
            continue;
        }
        removed = (*it)->relationMgr.remove(r) || removed;
        if ((*it)->relationMgr.getAll().empty()) {
            it = subformations.erase(it);
        } else {
            ++it;
        }
    }
    return removed;
}

// Applies to physical Formation objects
void Formation::draw() const {

    // Draw the physical members of the formation.
    // Iterate through elements, processing each relation.
    // Call event "draw" to event bus, with priorities on which member of the Formation and which Relations between them are processed first. Need specific algorithm.
    // Run algorithm to determine what algorithm makes this process the lowest O(n). Avoid worst case scenarios if possible.
    // Then draw each contained object
    for (const auto* member : members) {
        if (!member) continue;
        // Only draw if it's an Object
        if (const auto* obj = dynamic_cast<const Object*>(member)) {
            currentRenderer().pushModel(obj->getTransform());
            obj->drawObject();
            obj->drawHighlightOutline();
            currentRenderer().popModel();
        }
    }
}

// -----------------------------------------------------------------------------
// Build complete graph of membership relations between objects
// -----------------------------------------------------------------------------
void Formation::rebuildCompleteGraph() {
    relationMgr = RelationManager{}; // reset
    subformations.clear();
    for (size_t i = 0; i < members.size(); ++i) {
        for (size_t j = i + 1; j < members.size(); ++j) {
            if (!members[i] || !members[j]) continue;
            // Relation rel{"member", *members[i], *members[j]};
            auto rel = std::make_shared<Relation>("member", *members[i], *members[j]);
            relationMgr.add(rel);
        }
    }
}

bool Formation::isCoreMember(const Singular* s) const {
    if (!s) return false;
    if (isRoot(s)) return true;   // the root grounds the category; it is core by definition
    const std::string id = s->getIdentifier();
    for (const auto& rel : relationMgr.getAll()) {
        if (rel && !rel->directed) {
            if (rel->a() == s && hasMember(rel->b())) return true;
            if (rel->b() == s && hasMember(rel->a())) return true;
        }
    }
    return false;
}

Formation::Topology Formation::resolveTopology() {
    Topology out;

    // Step 1: adjacency over EVERY relation, direction-blind.
    //
    // The old version built adjacency from `!rel->directed` alone. Both category
    // edges are directed (AUTHORED_CATEGORIES.md §2/§8), so a correctly-authored
    // category had zero edges here, zero components, zero valid cores — and was
    // erased. Direction is what a relation MEANS; it is not a statement about
    // whether two beings are held together.
    std::map<std::string, std::vector<std::string>> adj;
    for (const auto& rel : relationMgr.getAll()) {
        if (!rel) continue;
        if (!rel->hasEndpoints()) continue;
        adj[rel->aId()].push_back(rel->bId());
        adj[rel->bId()].push_back(rel->aId());
    }

    // Step 2: weakly connected components across the members. A member named by
    // no relation at all is its own component of one.
    std::vector<std::set<std::string>> components;
    std::set<std::string> visited;
    const std::string rootId = _root ? _root->getIdentifier() : std::string{};
    long long rootComponent = -1;

    for (const auto* m : members) {
        if (!m) continue;
        const std::string startId = m->getIdentifier();
        if (startId.empty()) continue;
        if (!visited.insert(startId).second) continue;

        std::set<std::string> comp{startId};
        std::vector<std::string> stack{startId};
        while (!stack.empty()) {
            const std::string curr = stack.back();
            stack.pop_back();
            auto it = adj.find(curr);
            if (it == adj.end()) continue;
            for (const auto& neighbor : it->second) {
                if (comp.insert(neighbor).second) {
                    visited.insert(neighbor);
                    stack.push_back(neighbor);
                }
            }
        }
        if (!rootId.empty() && comp.count(rootId)) rootComponent = static_cast<long long>(components.size());
        components.push_back(std::move(comp));
    }

    // Step 3: a component is a valid core when it holds the root — a rooted
    // Formation is a category and its root grounds it at any size — or when it
    // binds at least three participants.
    std::vector<size_t> validCores;
    validCores.reserve(components.size());
    for (size_t i = 0; i < components.size(); ++i) {
        const bool rooted = (static_cast<long long>(i) == rootComponent);
        if (rooted || components[i].size() >= 3) validCores.push_back(i);
    }

    if (validCores.empty()) {
        // Report; do NOT enact. This used to run `clearMembers(); relationMgr =
        // RelationManager{};` — asking a formation a question destroyed it, and
        // the caller was told nothing. An empty result is an answer, not a licence.
        out.applied = false;
        for (auto* m : members) if (m) out.orphaned.push_back(m);
        return out;
    }

    // The root's component is always primary: a category does not get
    // re-parented into whichever unrelated group happens to be larger.
    size_t primary = validCores.front();
    if (rootComponent >= 0) {
        primary = static_cast<size_t>(rootComponent);
        out.rooted = true;
    } else {
        for (size_t idx : validCores) {
            if (components[idx].size() > components[primary].size()) primary = idx;
        }
    }

    const std::vector<Singular*> oldMembers = members;
    const std::vector<std::shared_ptr<Relation>> oldRelations = relationMgr.getAll();
    Singular* oldRoot = _root;

    unregisterAllFormationMembers(this, members, _root);
    members.clear();
    relationMgr = RelationManager{};
    subformations.clear();
    _root = nullptr;

    const std::set<std::string>& primaryGroup = components[primary];
    for (auto* m : oldMembers) {
        if (m && primaryGroup.count(m->getIdentifier())) admitMember(m);
    }
    for (const auto& rel : oldRelations) {
        if (!rel) continue;
        if (primaryGroup.count(rel->aId()) && primaryGroup.count(rel->bId())) {
            // Re-admitted, not re-authored: these relations were already
            // admitted once, so they are not put back through the §7 guard.
            relationMgr.add(rel);
            integrateRelationTopology(rel);
        }
    }
    if (oldRoot && hasMember(oldRoot)) _root = oldRoot;

    for (size_t idx : validCores) {
        if (idx == primary) continue;

        auto spawned = std::make_shared<Formation>();
        const std::set<std::string>& group = components[idx];

        for (auto* m : oldMembers) {
            if (m && group.count(m->getIdentifier())) spawned->admitMember(m);
        }
        for (const auto& rel : oldRelations) {
            if (!rel) continue;
            if (group.count(rel->aId()) && group.count(rel->bId())) {
                spawned->relationMgr.add(rel);
                spawned->integrateRelationTopology(rel);
            }
        }
        out.spawned.push_back(spawned);
    }

    for (auto* m : oldMembers) {
        if (!m) continue;
        bool kept = false;
        for (size_t idx : validCores) {
            if (components[idx].count(m->getIdentifier())) { kept = true; break; }
        }
        if (!kept) out.orphaned.push_back(m);
    }
    out.applied = true;

    if (!out.orphaned.empty()) {
        std::fprintf(stderr,
            "Formation '%s': resolveTopology released %zu member(s) held by no "
            "valid core. They are returned in Topology::orphaned — nothing was "
            "destroyed silently.\n",
            getIdentifier().c_str(), out.orphaned.size());
    }
    return out;
}


std::shared_ptr<Formation> Formation::findOrCreateRelationFormation(const std::shared_ptr<Relation>& r) {
    if (!r) return nullptr;

    std::vector<size_t> matchingIndices;
    for (size_t i = 0; i < subformations.size(); ++i) {
        const auto& sub = subformations[i];
        if (!sub) continue;
        if (sub->relationTypeTag != r->type) continue;
        // A subformation that ALREADY HOLDS this relation is its home, even if
        // it has no members yet. Matching on members alone meant a subformation
        // born before its members (which is what loading a save does) could
        // never match anything again, and stayed empty for the session.
        bool holdsRelation = false;
        for (const auto& held : sub->relationMgr.getAll()) {
            if (held == r) { holdsRelation = true; break; }
        }
        if (holdsRelation ||
            sub->hasMember(r->a()) ||
            sub->hasMember(r->b())) {
            matchingIndices.push_back(i);
        }
    }

    if (matchingIndices.empty()) {
        auto created = std::make_shared<Formation>();
        created->relationTypeTag = r->type;
        subformations.push_back(created);
        return created;
    }

    auto primary = subformations[matchingIndices.front()];

    // Take owning handles to every match before touching the vector. Merging
    // by index meant each erase shifted the ones after it, and an unrelated
    // subformation could slide into a slot the loop still had to visit —
    // absorbing a set that never matched the relation at all.
    std::vector<std::shared_ptr<Formation>> absorbed;
    for (size_t i = 1; i < matchingIndices.size(); ++i) {
        const auto& secondary = subformations[matchingIndices[i]];
        if (!secondary || secondary == primary) continue;
        absorbed.push_back(secondary);
    }

    for (const auto& secondary : absorbed) {
        for (auto* member : secondary->getMembers()) {
            primary->admitMember(member);
        }
        for (const auto& rel : secondary->relations().getAll()) {
            primary->relations().retain(rel);
        }
    }

    if (!absorbed.empty()) {
        subformations.erase(
            std::remove_if(subformations.begin(), subformations.end(),
                           [&absorbed](const std::shared_ptr<Formation>& sub) {
                               return std::find(absorbed.begin(), absorbed.end(), sub) != absorbed.end();
                           }),
            subformations.end());
    }
    return primary;
}

void Formation::integrateRelationTopology(const std::shared_ptr<Relation>& r) {
    if (!r || !r->hasEndpoints()) return;

    Singular* memberA = r->a();
    Singular* memberB = r->b();
    if (memberA) admitMember(memberA);
    if (memberB) admitMember(memberB);

    auto groupedFormation = findOrCreateRelationFormation(r);
    if (!groupedFormation) return;

    // admitMember, not addMember: a subformation is a derived view, and letting
    // it re-integrate would grow subformations of its own.
    if (memberA) groupedFormation->admitMember(memberA);
    if (memberB) groupedFormation->admitMember(memberB);
    // Share the relation rather than copying it: a subformation is a view onto
    // the same bond, not a second bond. Copies drifted whenever the original's
    // attachment was re-measured, and merges then carried stale duplicates.
    // Deriving another view of this same bond is not another interaction.
    groupedFormation->relationMgr.retain(r);
}

void Formation::reintegrateRelationsFor(Singular* s) {
    if (!s || _integrating) return;
    const std::string id = s->getIdentifier();
    if (id.empty()) return;

    std::vector<std::shared_ptr<Relation>> naming;
    for (const auto& rel : relationMgr.getAll()) {
        if (rel && rel->involves(s)) naming.push_back(rel);
    }
    if (naming.empty()) return;

    _integrating = true;
    for (const auto& rel : naming) integrateRelationTopology(rel);
    _integrating = false;
}

void Formation::applyAttachmentRelations() {
    std::vector<std::shared_ptr<Relation>> attachments;
    std::unordered_set<std::string> seenRelations;
    for (const auto& rel : relationMgr.getAll()) {
        if (rel && rel->isAttachment() && seenRelations.insert(rel->getIdentifier()).second) attachments.push_back(rel);
    }
    for (const auto& sub : subformations) {
        if (!sub) continue;
        for (const auto& rel : sub->relations().getAll()) {
            if (rel && rel->isAttachment() && seenRelations.insert(rel->getIdentifier()).second) attachments.push_back(rel);
        }
    }

    const size_t maxIterations = attachments.size() + 1;
    for (size_t iteration = 0; iteration < maxIterations; ++iteration) {
        bool progress = false;
        for (const auto& rel : attachments) {
            if (!rel || !rel->attachment.enabled) continue;

            auto* parent = dynamic_cast<Object*>(rel->a());
            auto* child  = dynamic_cast<Object*>(rel->b());
            if (!parent || !child) continue;

            glm::mat4 parentTransform = parent->getTransform();
            glm::mat4 childTransform = child->getTransform();
            glm::mat4 nextTransform = rel->attachment.localOffset;

            if (rel->attachment.inheritTranslation || rel->attachment.inheritRotation || rel->attachment.inheritScale) {
                if (rel->attachment.inheritRotation && rel->attachment.inheritScale && rel->attachment.inheritTranslation) {
                    const auto parentAuthored = OntoMath::MatrixValue::fromGlmMat4(parentTransform);
                    const auto localAuthored = OntoMath::MatrixValue::fromGlmMat4(rel->attachment.localOffset);
                    const auto composed = OntoMath::affineCompose(parentAuthored, localAuthored);
                    const auto lowered = composed ? composed->toGlmMat4() : std::nullopt;
                    if (!lowered) {
                        std::fprintf(stderr,
                            "Formation::applyAttachmentRelations: REFUSED invalid full-inheritance affine composition.\n");
                        continue;
                    }
                    nextTransform = *lowered;
                } else {
                    const auto parentAuthored = OntoMath::MatrixValue::fromGlmMat4(parentTransform);
                    const auto childAuthored = OntoMath::MatrixValue::fromGlmMat4(childTransform);
                    const auto localAuthored = OntoMath::MatrixValue::fromGlmMat4(rel->attachment.localOffset);
                    const auto selected = OntoMath::affineSelectTRS(
                        parentAuthored, childAuthored, localAuthored,
                        rel->attachment.inheritTranslation,
                        rel->attachment.inheritRotation,
                        rel->attachment.inheritScale);
                    const auto lowered = selected ? selected->toGlmMat4() : std::nullopt;
                    if (!lowered) {
                        std::fprintf(stderr,
                            "Formation::applyAttachmentRelations: REFUSED invalid partial-inheritance affine composition.\n");
                        continue;
                    }
                    nextTransform = *lowered;
                }
            }

            child->setTransform(nextTransform);
            progress = true;
        }
        if (!progress) break;
    }
}

std::vector<std::shared_ptr<Formation>> Formation::cloneSubformations(
    const std::vector<std::shared_ptr<Formation>>& src, int depth) {
    std::vector<std::shared_ptr<Formation>> copies;
    if (src.empty()) return copies;
    if (depth >= kMaxFormationDepth) {
        std::fprintf(stderr,
            "Formation: subformation nesting reached kMaxFormationDepth (%d) while "
            "copying; the copy is truncated here rather than recursing forever.\n",
            kMaxFormationDepth);
        return copies;
    }
    copies.reserve(src.size());
    for (const auto& sub : src) {
        if (!sub) { copies.push_back(nullptr); continue; }
        // Built field-by-field rather than through the copy constructor so the
        // depth bound survives the recursion. A fresh Formation mints a fresh
        // identity, which is the whole point: a copy is a new being.
        auto copy = std::make_shared<Formation>();
        copy->members = sub->members;
        copy->relationMgr = sub->relationMgr;
        copy->relationTypeTag = sub->relationTypeTag;
        copy->_root = sub->_root;
        registerAllFormationMembers(copy.get(), copy->members, copy->_root);
        copy->subformations = cloneSubformations(sub->subformations, depth + 1);
        copies.push_back(std::move(copy));
    }
    return copies;
}

nlohmann::json Formation::toJson() const {
    std::vector<const Formation*> seen;
    return toJsonAt(0, seen);
}

nlohmann::json Formation::toJsonAt(int depth, std::vector<const Formation*>& seen) const {
    nlohmann::json j = nlohmann::json::object();
    // Serialize members (Lexemes, etc.)
    nlohmann::json jMembers = nlohmann::json::array();
    for (auto* m : members) {
        if (!m) continue;
        if (auto* lexeme = dynamic_cast<Singularity::Language::Lexeme*>(m)) {
            jMembers.push_back({
                {"type", "Lexeme"},
                {"symbol", lexeme->getSymbol()},
                {"id", lexeme->getIdentifier()}
            });
        } else {
            // Stub for other singulars
            jMembers.push_back({
                {"type", "Singular"},
                {"id", m->getIdentifier()}
            });
        }
    }
    j["members"] = jMembers;

    // The root, when there is one: a Formation with a root is a category, and
    // which being it is about is not derivable from the members.
    if (_root) j["root"] = _root->getIdentifier();

    // Subformations — bounded by depth AND by a visited set, because a handle
    // graph that ever became cyclic would otherwise recurse until the stack ran out.
    seen.push_back(this);
    nlohmann::json jSub = nlohmann::json::array();
    if (depth + 1 >= kMaxFormationDepth) {
        if (!subformations.empty()) {
            std::fprintf(stderr,
                "Formation '%s': subformation nesting reached kMaxFormationDepth (%d); "
                "serialization is truncated here.\n",
                getIdentifier().c_str(), kMaxFormationDepth);
        }
    } else {
        for (const auto& sub : subformations) {
            if (!sub) continue;
            if (std::find(seen.begin(), seen.end(), sub.get()) != seen.end()) {
                std::fprintf(stderr,
                    "Formation '%s': subformation cycle detected during "
                    "serialization; the repeated formation is emitted once.\n",
                    getIdentifier().c_str());
                continue;
            }
            jSub.push_back(sub->toJsonAt(depth + 1, seen));
        }
    }
    seen.pop_back();
    j["subformations"] = jSub;

    // Relations
    j["relations"] = relationMgr.toJson();
    return j;
}

std::shared_ptr<Formation> Formation::fromJson(const nlohmann::json& json,
                                               const MemberResolver& resolve) {
    if (!resolve) {
        // The old body constructed an empty Formation and threw the JSON away.
        // A Formation holds NON-OWNING pointers to beings it did not create, so
        // without a resolver there is no honest reconstruction — say so instead
        // of handing back something that looks loaded and is not.
        std::fprintf(stderr,
            "Formation::fromJson REFUSED: no MemberResolver supplied. A Formation "
            "cannot invent its members; pass a resolver that maps an identifier to "
            "a being in the world being loaded.\n");
        return nullptr;
    }

    auto f = std::make_shared<Formation>();

    if (json.contains("members") && json["members"].is_array()) {
        for (const auto& m : json["members"]) {
            if (!m.is_object()) continue;
            const std::string id = m.value("id", std::string{});
            if (id.empty()) continue;
            Singular* being = resolve(id);
            if (!being) {
                std::fprintf(stderr,
                    "Formation::fromJson: no being named '%s' in this world; the "
                    "member is dropped rather than faked.\n", id.c_str());
                continue;
            }
            f->admitMember(being);
        }
    }

    if (json.contains("relations")) {
        RelationManager loaded;
        loaded.loadFromJson(json["relations"], resolve);
        for (const auto& rel : loaded.getAll()) f->addRelation(rel);
    }

    // "subformations" is deliberately NOT parsed. Subformations are DERIVED —
    // findOrCreateRelationFormation builds them from the relations above, and
    // they share the parent's Relation objects rather than owning copies.
    // Parsing them would mint a second set of Relations for the same bonds and
    // break that sharing; integrating is the faithful reconstruction. This is
    // also why fromJson has no recursion to bound.

    const std::string rootId = json.value("root", std::string{});
    if (!rootId.empty()) {
        if (Singular* rootBeing = f->findMemberByIdentifier(rootId)) {
            f->setRoot(rootBeing);
        } else {
            std::fprintf(stderr,
                "Formation::fromJson: root '%s' is not among the resolved members; "
                "the formation loads as a set, not a category.\n", rootId.c_str());
        }
    }

    return f;
}

bool Formation::satisfiesJoyBounds() const {
    if (!isJoyHierarchy()) return false;
    if (!hasRoot()) return false;
    if (!dynamic_cast<const Singularity::Language::Lexeme*>(_root)) return false;
    for (const Singular* member : members) {
        if (!member) continue;
        if (!dynamic_cast<const Singularity::Language::Lexeme*>(member)) return false;
    }
    return true;
}

int Formation::rankOf(const std::string& identifier) const {
    if (identifier.empty() || !hasRoot()) return -1;

    std::unordered_map<std::string, std::vector<std::string>> children;
    for (const auto& rel : relationMgr.getAll()) {
        if (!rel || !rel->directed) continue;
        if (rel->type != kGroundsType) continue;
        if (!rel->hasEndpoints()) continue;
        children[rel->aId()].push_back(rel->bId());
    }

    const std::string rootId = _root->getIdentifier();
    std::unordered_map<std::string, int> rank;
    std::queue<std::string> walk;
    rank[rootId] = 0;
    walk.push(rootId);
    int depth = 0;
    while (!walk.empty() && depth < kMaxFormationDepth) {
        const size_t layer = walk.size();
        for (size_t i = 0; i < layer; ++i) {
            const std::string curr = walk.front();
            walk.pop();
            auto it = children.find(curr);
            if (it == children.end()) continue;
            for (const auto& child : it->second) {
                if (rank.count(child)) continue;
                rank[child] = rank[curr] + 1;
                walk.push(child);
            }
        }
        ++depth;
    }

    auto found = rank.find(identifier);
    return found == rank.end() ? -1 : found->second;
}

int Formation::rankOf(const Singular& being) const {
    const std::string& telos = being.telosId();
    if (!telos.empty()) return rankOf(telos);
    return rankOf(being.getIdentifier());
}

std::vector<Singular*> Formation::membersOrderedByTelos() const {
    std::vector<Singular*> ordered = members;
    std::stable_sort(ordered.begin(), ordered.end(),
        [this](const Singular* a, const Singular* b) {
            const int ra = a ? rankOf(*a) : -1;
            const int rb = b ? rankOf(*b) : -1;
            const int ka = ra < 0 ? 100000 : ra;
            const int kb = rb < 0 ? 100000 : rb;
            return ka < kb;
        });
    return ordered;
}

std::vector<std::shared_ptr<Relation>> Formation::relationsOrderedByTelos() const {
    auto ordered = relationMgr.getAll();
    std::stable_sort(ordered.begin(), ordered.end(),
        [this](const std::shared_ptr<Relation>& a, const std::shared_ptr<Relation>& b) {
            if (!a || !b) return bool(a) && !b;
            const int aMin = [&] {
                const int ra = rankOf(a->aId());
                const int rb = rankOf(a->bId());
                const int ka = ra < 0 ? 100000 : ra;
                const int kb = rb < 0 ? 100000 : rb;
                return std::min(ka, kb);
            }();
            const int bMin = [&] {
                const int ra = rankOf(b->aId());
                const int rb = rankOf(b->bId());
                const int ka = ra < 0 ? 100000 : ra;
                const int kb = rb < 0 ? 100000 : rb;
                return std::min(ka, kb);
            }();
            if (aMin != bMin) return aMin < bMin;
            const int aSpan = std::abs((rankOf(a->aId()) < 0 ? 100000 : rankOf(a->aId()))
                                     - (rankOf(a->bId()) < 0 ? 100000 : rankOf(a->bId())));
            const int bSpan = std::abs((rankOf(b->aId()) < 0 ? 100000 : rankOf(b->aId()))
                                     - (rankOf(b->bId()) < 0 ? 100000 : rankOf(b->bId())));
            return aSpan < bSpan;
        });
    return ordered;
}

std::vector<Singular*> Formation::orderMembersBy(const Formation& joys) const {
    std::vector<Singular*> ordered = members;
    std::stable_sort(ordered.begin(), ordered.end(),
        [&joys](const Singular* a, const Singular* b) {
            const int ra = a ? joys.rankOf(*a) : -1;
            const int rb = b ? joys.rankOf(*b) : -1;
            const int ka = ra < 0 ? 100000 : ra;
            const int kb = rb < 0 ? 100000 : rb;
            return ka < kb;
        });
    return ordered;
}

std::vector<std::shared_ptr<Relation>> Formation::orderRelationsBy(const Formation& joys) const {
    auto ordered = relationMgr.getAll();
    auto endpointRank = [this, &joys](const std::string& id) {
        if (const Singular* s = findMemberByIdentifier(id)) return joys.rankOf(*s);
        return joys.rankOf(id);
    };
    auto key = [&](const std::shared_ptr<Relation>& r) {
        if (!r) return std::pair<int, int>{100000, 100000};
        const int ra = endpointRank(r->aId());
        const int rb = endpointRank(r->bId());
        const int ka = ra < 0 ? 100000 : ra;
        const int kb = rb < 0 ? 100000 : rb;
        return std::pair<int, int>{std::min(ka, kb), std::abs(ka - kb)};
    };
    std::stable_sort(ordered.begin(), ordered.end(),
        [&](const std::shared_ptr<Relation>& a, const std::shared_ptr<Relation>& b) {
            return key(a) < key(b);
        });
    return ordered;
}

// Zach's active-Zone ordering commission; World Forger's transitive-graph
// recurrence. Mechanical graph witnesses only, not a Zone permission policy.
#include "ConstructedBeing/Singular/Creation/SingularSetToSetCreation.hpp"
#include "ConstructedBeing/Singular/Lexeme/Lexeme.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "Relation/Formation/Formation.hpp"
#include "Relation/Relation.hpp"

#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <memory>
#include <set>

namespace {
using Members = std::vector<Singular*>;
using Singularity::Language::Lexeme;

std::set<Singular*> answer(const Formation& graph, const std::string& kind,
                           const Members& eligible) {
    Members result;
    std::string unresolved;
    assert(graph.directedMaximalMembers(kind, eligible, result, unresolved));
    assert(unresolved.empty());
    return {result.begin(), result.end()};
}

void refused(const Formation& graph, const std::string& kind,
             const Members& eligible, const std::string& cause) {
    Members result = eligible; // a refusal must erase a prior plausible answer
    std::string unresolved;
    assert(!graph.directedMaximalMembers(kind, eligible, result, unresolved));
    if (unresolved != cause)
        std::cerr << "Expected " << cause << ", received " << unresolved << '\n';
    assert(result.empty() && unresolved == cause);
}
}

int main() {
    // An independent oracle: Floyd-Warshall transitive closure, rather than
    // the production reverse-topological recurrence. Every forward DAG on
    // four named vertices and every eligibility mask: 64 * 16 cases.
    std::array<Object, 4> nodes{Object("order-a"), Object("order-b"),
                                 Object("order-c"), Object("order-d")};
    const std::array<std::pair<int, int>, 6> pairs{{{0,1},{0,2},{0,3},{1,2},{1,3},{2,3}}};
    size_t comparisons = 0;
    for (unsigned edges = 0; edges < 64; ++edges) {
        Formation graph;
        // Reverse physical membership order deliberately.
        for (int i = 3; i >= 0; --i) graph.addMember(&nodes[i]);
        bool reachable[4][4]{};
        for (unsigned e = 0; e < pairs.size(); ++e) {
            if (!(edges & (1u << e))) continue;
            const auto [a, b] = pairs[e];
            reachable[a][b] = true;
            assert(graph.retainRelation(std::make_shared<Relation>(
                "fixture-precedes", nodes[a], nodes[b], true, 1.0f)));
        }
        for (int k = 0; k < 4; ++k)
            for (int a = 0; a < 4; ++a)
                for (int b = 0; b < 4; ++b)
                    reachable[a][b] = reachable[a][b] || (reachable[a][k] && reachable[k][b]);
        for (unsigned mask = 0; mask < 16; ++mask) {
            Members eligible;
            std::set<Singular*> expected;
            for (int a = 0; a < 4; ++a) {
                if (!(mask & (1u << a))) continue;
                eligible.push_back(&nodes[a]);
                bool higher = false;
                for (int b = 0; b < 4; ++b)
                    higher |= (mask & (1u << b)) && reachable[a][b];
                if (!higher) expected.insert(&nodes[a]);
            }
            assert(answer(graph, "fixture-precedes", eligible) == expected);
            std::reverse(eligible.begin(), eligible.end());
            if (!eligible.empty()) eligible.push_back(eligible.front());
            assert(answer(graph, "fixture-precedes", eligible) == expected);
            ++comparisons;
        }
    }

    // Second path: real Singular storage codec, stable kind identity, and
    // an inactive intermediary surviving save/hydration. No inhabited save.
    Lexeme kind("fixture precedes", "fixture-order-kind");
    Formation graph;
    assert(graph.setIdentifier("fixture-court-order"));
    graph.setDynamicProperty("ordering.scope", std::string("fixture.creation"));
    auto ab = std::make_shared<Relation>(kind, nodes[0], nodes[1], true, 1.0f);
    auto bc = std::make_shared<Relation>(kind, nodes[1], nodes[2], true, 1.0f);
    assert(graph.retainRelation(ab) && graph.retainRelation(bc));
    const auto record = SingularSetToSetCreation::storedToJson(graph);
    assert(!record.is_null());
    const auto resolve = [&](const std::string& id) -> Singular* {
        if (id == kind.getIdentifier()) return &kind;
        for (auto& node : nodes) if (node.getIdentifier() == id) return &node;
        return nullptr;
    };
    const auto decoded = SingularSetToSetCreation::storedFromJson(record, resolve);
    auto restored = std::dynamic_pointer_cast<Formation>(decoded);
    assert(restored && restored->getIdentifier() == graph.getIdentifier());
    assert(answer(*restored, kind.getIdentifier(), {&nodes[0], &nodes[2]}) ==
           std::set<Singular*>{&nodes[2]});
    Members inPlace{&nodes[0], &nodes[2]};
    std::string unresolved;
    assert(restored->directedMaximalMembers(kind.getIdentifier(), inPlace, inPlace, unresolved));
    assert(inPlace == Members{&nodes[2]} && unresolved.empty());
    PropertyValue scope;
    assert(PropertyPath::parse("ordering.scope").getValue(*restored, scope) ==
           PropertyPath::PathResult::Ok);
    assert(std::get<std::string>(scope) == "fixture.creation");
    // The graph kernel confers no scope meaning: another kind has no edges.
    assert(answer(*restored, "another-kind", {&nodes[0], &nodes[2]}).size() == 2);

    // Mutations are evaluated afresh; no tick/revision permission cache.
    auto ca = std::make_shared<Relation>(kind, nodes[2], nodes[0], true, 1.0f);
    auto cyclicRecord = record;
    cyclicRecord["state"]["relations"].push_back(ca->toJson());
    bool cyclicLoadRefused = false;
    try {
        (void)SingularSetToSetCreation::storedFromJson(cyclicRecord, resolve);
    } catch (const std::runtime_error&) {
        cyclicLoadRefused = true;
    }
    assert(cyclicLoadRefused);
    auto missingRecord = record;
    missingRecord["state"]["members"].push_back({{"type", "Singular"}, {"id", "not-loaded"}});
    assert(!SingularSetToSetCreation::storedFromJson(missingRecord, resolve));
    assert(restored->relations().retain(ca)); // adversarial lower-level admission
    refused(*restored, kind.getIdentifier(), {}, "directed-cycle");
    assert(restored->relations().remove(ca));
    assert(answer(*restored, kind.getIdentifier(), {&nodes[0], &nodes[2]}).size() == 1);
    refused(graph, "", {}, "missing-relation-kind");
    refused(graph, kind.getIdentifier(), {&nodes[3]}, "eligible-not-member");

    Object alias("order-a");
    graph.addMember(&alias);
    refused(graph, kind.getIdentifier(), {}, "ambiguous-member-identifier");
    graph.removeMember(&alias);
    auto undirected = std::make_shared<Relation>(kind, nodes[0], nodes[2], false, 1.0f);
    assert(graph.relations().retain(undirected));
    refused(graph, kind.getIdentifier(), {}, "undirected-order-edge");
    assert(graph.relations().remove(undirected));

    Formation pending;
    auto missing = std::make_shared<Relation>("fixture-precedes", "not-loaded", "order-a", true, 1.0f);
    assert(!pending.addRelation(missing));
    refused(pending, "fixture-precedes", {}, "pending-relation-endpoints");

    Formation lifetime;
    auto temporary = std::make_unique<Object>("temporary-order-endpoint");
    assert(lifetime.retainRelation(std::make_shared<Relation>(
        "fixture-precedes", nodes[0], *temporary, true, 1.0f)));
    temporary.reset();
    // Formation membership detaches synchronously. A retained endpoint that
    // has left that membership cannot become a comparable live contender.
    refused(lifetime, "fixture-precedes", {&nodes[0]}, "relation-endpoint-not-member");
    std::cout << comparisons << " exhaustive DAG/mask cases plus codec, mutation and lifetime witnesses passed.\n";
}

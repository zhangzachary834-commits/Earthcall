#include "GroupedReadSet.hpp"
#include "ConditionModel.hpp"

#include "ConstructedBeing/Singular/Object/Geometry/SdfJson.hpp"
#include "Relation/Formation/Formation.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Law.hpp"
#include "LawAuditLogger.hpp"
#include "Person/Person.hpp"
#include "Relation/Relation.hpp"
#include "Universe.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/SpatialWitness.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "../../ConstructedBeing/Singular/Lexeme/Lexeme.hpp"

#include <algorithm>
#include <cmath>
#include <utility>

// Both the ordinary condition and its Rete leaf consult the live subject.
// A fact's saved subjectId can outlive a rename.
static bool matchesIdentity(const Singular& target, const std::string& id) {
    return !id.empty() && target.getIdentifier() == id;
}

// Only the existing Related predicate chooses a witness. Remember the
// successful edge within this dispatch, without owning it or changing its
// lifetime. A provider with no Formation ownership cannot prove continuity.
void GroupedReadSet::observeRelated(const Singular& subject,const Relation& edge) {
    if (!recording()) return;
    auto& witnesses=active->proofs[&subject].edges;
    auto prior=witnesses.find(&edge);
    if (prior!=witnesses.end()) {
        if (!prior->second()) prior->second=[]{return false;};
        return;
    }
    for (auto* zone:Universe::instance().zones()) {
        if (!zone) continue;
        const auto& edges=zone->formation().relations().getAll();
        auto it=std::find_if(edges.begin(),edges.end(),[&](const auto& r){return r.get()==&edge;});
        if (it==edges.end()) continue;
        witnesses.emplace(&edge,[zone,original=std::weak_ptr<Relation>(*it),
            a=edge.a(),b=edge.b(),aid=edge.aId(),bid=edge.bId(),
            type=edge.type,directed=edge.directed] {
            const auto& zones=Universe::instance().zones();
            if (std::find(zones.begin(),zones.end(),zone)==zones.end()) return false;
            auto live=original.lock();
            if (!live) return false;
            const auto& members=zone->formation().relations().getAll();
            return std::find(members.begin(),members.end(),live)!=members.end() &&
                live->type==type && live->directed==directed &&
                live->a()==a && live->b()==b && live->aId()==aid && live->bId()==bid;
        });
        return;
    }
    witnesses.emplace(&edge,[]{return false;});
}

// Use exactly the same direction, wildcard and saved-endpoint rules on
// the indexed fast path and on the full graph at publication.
static bool matchesRelation(const Singular& subject,const std::string& type,
                            const std::string& other,const std::vector<Relation*>& edges,bool record) {
    const Singular* self = &subject;
    // The subject's stable identifier, computed only if some edge
    // actually needs it — most edges are bound, and for those the
    // pointer answers without building a string.
    std::string selfId;
    bool haveSelfId = false;
    const auto isSelf = [&](const Singular* endpoint, const std::string& keptId) {
        // BOUND: the pointer is exact and free.
        if (endpoint) return endpoint == self;
        // UNBOUND OR FORGOTTEN: the endpoint has no pointer but
        // KEEPS its identifier (Relation::Endpoint::id() returns
        // savedId; forget() keeps it; loadFromJson keeps unbound
        // edges "for a later bind"). Stable Identifiers is a
        // non-negotiable: that name IS the being.
        //
        // Comparing pointers alone was a regression (Formation Rete
        // rung 4, 2026-09-10): a null pointer never equals a live
        // subject, so every edge whose endpoint was unbound — or
        // forgotten when a being was freed and then recreated under
        // the same name by a Zone reload — silently stopped
        // matching. Guarded by related_identity_endpoint_test.
        if (keptId.empty()) return false;
        if (!haveSelfId) { selfId = subject.getIdentifier(); haveSelfId = true; }
        return !selfId.empty() && keptId == selfId;
    };

    for (const Relation* rel : edges) {
        if (!rel) continue;
        if (!type.empty() && rel->type != type) continue;

        // aId()/bId() are only built when the pointer is absent,
        // which is when they are needed; a bound endpoint never pays
        // for a string here.
        const bool isSource = isSelf(rel->a(), rel->a() ? std::string() : rel->aId());
        const bool isTarget = isSelf(rel->b(), rel->b() ? std::string() : rel->bId());
        // Direction is honored exactly as before: a directed
        // relation holds only OF its source.
        if (rel->directed ? !isSource : (!isSource && !isTarget)) continue;

        if (other.empty()) {
            if (record && GroupedReadSet::recording()) GroupedReadSet::observeRelated(subject,*rel);
            return true;
        }

        // The far end, by the same rule: bound -> its identifier;
        // unbound -> the identifier it kept.
        const std::string farId = isSource ? rel->bId() : rel->aId();
        if (!farId.empty() && farId == other) {
            if (record && GroupedReadSet::recording()) GroupedReadSet::observeRelated(subject,*rel);
            return true;
        }
    }
    return false;
}

void GroupedReadSet::observeAbsence(const Singular& subject,const std::string& type,std::string other) {
    auto& evidence=active->proofs[&subject].missing;
    auto& world=Universe::instance();
    if (other=="@event.subject" || other=="@event.object") {
        auto* participant=other=="@event.subject" ? world.applicationEventSubject() : world.applicationEventObject();
        if (!world.hasApplicationEvent() || !participant || (other=participant->getIdentifier()).empty()) {
            evidence.unresolved=true;
            return;
        }
    }
    // An unavailable graph is not evidence of absence. Retain only zone
    // identities, never the event or a pointer to a missing edge.
    if (world.zones().empty()) evidence.unresolved=true;
    for (auto* zone:world.zones())
        if (std::find(evidence.zones.begin(),evidence.zones.end(),zone)==evidence.zones.end())
            evidence.zones.push_back(zone);
    evidence.queries.emplace(type,std::move(other));
}

bool GroupedReadSet::stillAbsent(const Singular& subject,const Absences& evidence) {
    if (evidence.unresolved || evidence.queries.empty()) return false;
    auto& world=Universe::instance();
    // Include provider-only indexed candidates and scan the live graph too:
    // an in-place retarget may not have invalidated the endpoint index.
    std::vector<Relation*> edges;
    world.relationsInvolving(subject,edges);
    const auto all=world.relations();
    for (const auto* prior:evidence.zones)
        if (std::find(world.zones().begin(),world.zones().end(),prior)==world.zones().end()) return false;
    for (const auto& [type,other]:evidence.queries)
        if (matchesRelation(subject,type,other,all,false) ||
            matchesRelation(subject,type,other,edges,false)) return false;
    return true;
}

static bool branchFormula(const ConditionNode& n,std::vector<std::string>& paths) {
    using K=ConditionNode::Kind;
    if (n.kind==K::Related) return true;
    if (n.kind==K::Compare) {
        paths.push_back(n.path.toString());
        if (!n.operandPath.empty()) paths.push_back(n.operandPath.toString());
        return true;
    }
    if (n.kind==K::Not) return n.children.size()==1 && n.children.front().kind==K::Related;
    return (n.kind==K::All || n.kind==K::Any) && !n.children.empty() &&
           std::all_of(n.children.begin(),n.children.end(),[&](const auto& child){return branchFormula(child,paths);});
}

namespace {

const char* opName(ConditionNode::Op op) {
    switch (op) {
        case ConditionNode::Op::Eq: return "==";
        case ConditionNode::Op::Ne: return "!=";
        case ConditionNode::Op::Lt: return "<";
        case ConditionNode::Op::Le: return "<=";
        case ConditionNode::Op::Gt: return ">";
        case ConditionNode::Op::Ge: return ">=";
        case ConditionNode::Op::Near: return "near";
        case ConditionNode::Op::InRange: return "in-range";
    }
    return "?";
}

// Honest C++ instanceof — the ontology's kinds checked at runtime.
bool matchesKindImpl(const Singular& being, ConditionNode::BeingKind kind) {
    switch (kind) {
        case ConditionNode::BeingKind::AnyBeing:  return true;
        case ConditionNode::BeingKind::Object:    return dynamic_cast<const Object*>(&being) != nullptr;
        case ConditionNode::BeingKind::Person:    return dynamic_cast<const Person*>(&being) != nullptr;
        case ConditionNode::BeingKind::Relation:  return dynamic_cast<const Relation*>(&being) != nullptr;
        case ConditionNode::BeingKind::Formation: return dynamic_cast<const Formation*>(&being) != nullptr;
        case ConditionNode::BeingKind::Law:       return dynamic_cast<const Law*>(&being) != nullptr;
        case ConditionNode::BeingKind::World:     return false; // burned — World folded into Zone
        case ConditionNode::BeingKind::Zone:      return dynamic_cast<const Zone*>(&being) != nullptr;
        case ConditionNode::BeingKind::Lexeme:    return dynamic_cast<const Singularity::Language::Lexeme*>(&being) != nullptr;
    }
    return false;
}

const char* beingKindName(ConditionNode::BeingKind kind) {
    switch (kind) {
        case ConditionNode::BeingKind::AnyBeing:  return "being";
        case ConditionNode::BeingKind::Object:    return "Object";
        case ConditionNode::BeingKind::Person:    return "Person";
        case ConditionNode::BeingKind::Relation:  return "Relation";
        case ConditionNode::BeingKind::Formation: return "Formation";
        case ConditionNode::BeingKind::Law:       return "Law";
        case ConditionNode::BeingKind::World:     return "World";
        case ConditionNode::BeingKind::Zone:      return "Zone";
        case ConditionNode::BeingKind::Lexeme:    return "Lexeme";
    }
    return "?";
}

// A participant token names a being: "@event.subject" / "@event.object"
// resolve through the application-event context; anything else is a being id
// looked up in the Universe. Unproven = nullptr — a condition never passes
// and an action never acts on a referent the world cannot produce.
Singular* resolveParticipantToken(const std::string& token) {
    if (token.empty()) return nullptr;
    if (token == "@event.subject" || token == "@event.object") {
        if (!Universe::instance().hasApplicationEvent()) return nullptr;
        return token == "@event.subject"
                   ? Universe::instance().applicationEventSubject()
                   : Universe::instance().applicationEventObject();
    }
    for (Singular* being : Universe::instance().beings()) {
        if (being && being->getIdentifier() == token) return being;
    }
    return nullptr;
}

// Kinds this build can actually evaluate. Deliberately a whitelist of the
// live values rather than a `< count` range check: 12 and 13 are retired and
// must keep failing this test even though they sit inside the range.
bool isKnownConditionKind(int raw) {
    switch (static_cast<ConditionNode::Kind>(raw)) {
        case ConditionNode::Kind::Compare:
        case ConditionNode::Kind::InRegion:
        case ConditionNode::Kind::Related:
        case ConditionNode::Kind::All:
        case ConditionNode::Kind::Any:
        case ConditionNode::Kind::Not:
        case ConditionNode::Kind::Zone:
        case ConditionNode::Kind::IsKind:
        case ConditionNode::Kind::Identity:
        case ConditionNode::Kind::ForAny:
        case ConditionNode::Kind::ForAll:
        case ConditionNode::Kind::Overlaps:
            return true;
        // Unsupported is where unknown kinds LAND; it is never a stored value
        // an author picked, so it does not read back as known.
        case ConditionNode::Kind::Unsupported:
            return false;
    }
    return false;
}

} // namespace

nlohmann::json ConditionNode::toJson() const {
    // A kind this build cannot read is handed back exactly as it arrived.
    // Re-serializing it from our own fields would drop every payload key we
    // have no slot for, so merely OPENING a world in this build would destroy
    // law text written by another one.
    if (kind == Kind::Unsupported) {
        if (unsupported) return *unsupported;
        return nlohmann::json{{"kind", static_cast<int>(Kind::Unsupported)}};
    }

    nlohmann::json j{{"kind", static_cast<int>(kind)}};
    switch (kind) {
        case Kind::Compare:
            j["path"] = path.toString();
            j["op"] = static_cast<int>(op);
            j["operand"] = propertyValueToJson(operand);
            if (!operandPath.empty()) j["operandPath"] = operandPath.toString();
            if (op == Op::Near) j["tolerance"] = tolerance;
            if (op == Op::InRange) {
                j["lo"] = propertyValueToJson(lo);
                j["hi"] = propertyValueToJson(hi);
            }
            break;
        case Kind::InRegion:
            j["region"] = geom::sdfToJson(region);
            j["probe"] = probe.empty() ? "position" : probe.toString();
            break;
        case Kind::Related:
            j["relationType"] = relationType;
            j["otherId"] = otherId;
            break;
        case Kind::Overlaps:
            j["otherId"] = otherId;
            break;
        case Kind::All:
        case Kind::Any:
        case Kind::Not: {
            nlohmann::json kids = nlohmann::json::array();
            for (const auto& c : children) kids.push_back(c.toJson());
            j["children"] = kids;
            break;
        }
        case Kind::Zone:
            j["function"] = zoneFunction.toJson();
            j["bindings"] = mathBindingsToJson(bindings);
            if (!std::holds_alternative<std::monostate>(lo)) j["lo"] = propertyValueToJson(lo);
            if (!std::holds_alternative<std::monostate>(hi)) j["hi"] = propertyValueToJson(hi);
            break;
        case Kind::IsKind:
            j["beingKind"] = static_cast<int>(beingKind);
            break;
        case Kind::Identity:
            j["otherId"] = otherId;
            break;
        case Kind::ForAny:
        case Kind::ForAll: {
            j["beingKind"] = static_cast<int>(beingKind);
            if (!exceptIds.empty()) j["except"] = exceptIds;
            nlohmann::json kids = nlohmann::json::array();
            for (const auto& c : children) kids.push_back(c.toJson());
            j["children"] = kids;
            break;
        }

    }
    return j;
}

ConditionNode ConditionNode::fromJson(const nlohmann::json& j) {
    ConditionNode n;

    // The stored kind is an ARBITRARY int from a file, not a Kind. Casting it
    // unchecked let a retired or future kind through as an out-of-range enum
    // that no switch matched — so it compiled to a silent constant false and
    // re-serialized as a stripped husk. Park it as Unsupported instead, keep
    // the JSON, and say so out loud.
    const int rawKind = j.value("kind", 0);
    if (!isKnownConditionKind(rawKind)) {
        n.kind = Kind::Unsupported;
        n.unsupported = std::make_shared<nlohmann::json>(j);
        ECA::LawAuditLogger::instance().log(
            "CONDITION",
            "Condition kind " + std::to_string(rawKind) +
                " is not supported by this build - the condition will never hold. "
                "Kinds 12 and 13 were the retired pair quantifiers; model pairs "
                "as Relations in the graph instead.",
            {{"kind", rawKind}});
        return n;
    }
    n.kind = static_cast<Kind>(rawKind);

    if (j.contains("path")) n.path = PropertyPath::parse(j["path"].get<std::string>());
    n.op = static_cast<Op>(j.value("op", 0));
    if (j.contains("operand")) n.operand = propertyValueFromJson(j["operand"]);
    if (j.contains("operandPath")) n.operandPath = PropertyPath::parse(j["operandPath"].get<std::string>());
    n.tolerance = j.value("tolerance", 0.0);
    if (j.contains("lo")) n.lo = propertyValueFromJson(j["lo"]);
    if (j.contains("hi")) n.hi = propertyValueFromJson(j["hi"]);
    if (j.contains("region")) n.region = geom::sdfFromJson(j["region"]);
    if (j.contains("probe")) n.probe = PropertyPath::parse(j["probe"].get<std::string>());
    n.relationType = j.value("relationType", std::string());
    n.otherId = j.value("otherId", std::string());
    if (j.contains("function")) n.zoneFunction = OntoMath::Piecewise::fromJson(j["function"]);
    if (j.contains("bindings")) n.bindings = mathBindingsFromJson(j["bindings"]);
    n.beingKind = static_cast<BeingKind>(j.value("beingKind", 0));
    if (j.contains("except")) n.exceptIds = j["except"].get<std::vector<std::string>>();
    if (j.contains("children")) {
        for (const auto& c : j["children"]) n.children.push_back(fromJson(c));
    }
    return n;
}

bool ConditionNode::matchesKind(const Singular& being, BeingKind kind) {
    return matchesKindImpl(being, kind);
}

ECA::ConditionPredicate ConditionNode::compile() const {
    switch (kind) {
        case Kind::Compare: {
            const PropertyPath::CompiledPath lhsPath = path.compile();
            const Op o = op;
            const PropertyValue rhsLiteral = operand;
            const PropertyPath::CompiledPath rhsPath = operandPath.compile();
            const double tol = tolerance;
            const PropertyValue vlo = lo, vhi = hi;
            const std::string desc = this->describe();
            return [lhsPath, o, rhsLiteral, rhsPath, tol, vlo, vhi, desc](
                       const ECA::Event&, const Singular& target) {
                Singular& t = const_cast<Singular&>(target);
                PropertyValue lhs;
                if (!lawGetValue(t, lhsPath, lhs)) {
                    if (ECA::LawAuditLogger::instance().wouldLog("CONDITION")) {
                        ECA::LawAuditLogger::instance().log("CONDITION", "Condition Evaluated [FAIL - Property Not Found]: " + desc, {
                            {"targetId", t.getIdentifier()}, {"result", false}
                        });
                    }
                    return false;
                }
                GroupedReadSet::observe(lhsPath.path,lhs,&target);
                PropertyValue rhs = rhsLiteral;
                if (!rhsPath.path.empty() && !lawGetValue(t, rhsPath, rhs)) {
                    if (ECA::LawAuditLogger::instance().wouldLog("CONDITION")) {
                        ECA::LawAuditLogger::instance().log("CONDITION", "Condition Evaluated [FAIL - RHS Property Not Found]: " + desc, {
                            {"targetId", t.getIdentifier()}, {"result", false}
                        });
                    }
                    return false;
                }
                if (!rhsPath.path.empty()) GroupedReadSet::observe(rhsPath.path,rhs,&target);

                double a = 0.0, b = 0.0;
                const bool numeric =
                    propertyValueToNumber(lhs, a) && propertyValueToNumber(rhs, b);
                
                bool res = false;
                switch (o) {
                    case Op::Eq: res = (numeric ? a == b : propertyValueUnchanged(lhs, rhs)); break;
                    case Op::Ne: res = (numeric ? a != b : !(propertyValueUnchanged(lhs, rhs))); break;
                    case Op::Lt: res = (numeric && a < b); break;
                    case Op::Le: res = (numeric && a <= b); break;
                    case Op::Gt: res = (numeric && a > b); break;
                    case Op::Ge: res = (numeric && a >= b); break;
                    case Op::Near: res = (numeric && std::fabs(a - b) <= tol); break;
                    case Op::InRange: {
                        double l = 0.0, h = 0.0;
                        res = (numeric && propertyValueToNumber(vlo, l) &&
                               propertyValueToNumber(vhi, h) && a >= l && a <= h);
                        break;
                    }
                }
                if (ECA::LawAuditLogger::instance().wouldLog("CONDITION")) {
                    std::string lhsStr = "(unknown)";
                    if (const std::string* s = std::get_if<std::string>(&lhs)) lhsStr = *s;
                    else if (const double* d = std::get_if<double>(&lhs)) lhsStr = std::to_string(*d);

                    std::string logMsg = "Condition Evaluated [" + std::string(res ? "PASS" : "FAIL") + "]: " + desc;
                    if (!res) {
                        logMsg += " (LHS was: " + lhsStr + ")";
                    }
                    ECA::LawAuditLogger::instance().log("CONDITION", logMsg, {
                        {"targetId", t.getIdentifier()}, {"result", res}
                    });
                }
                return res;
            };
        }
        case Kind::InRegion: {
            const geom::SdfNode r = region;   // deep copy — the law owns its criterion
            const PropertyPath::CompiledPath pr =
                (probe.empty() ? PropertyPath::parse("position") : probe).compile();
            return [r, pr](const ECA::Event&, const Singular& target) {
                PropertyValue v;
                if (!lawGetValue(const_cast<Singular&>(target), pr, v)) return false;
                const glm::vec3* point = std::get_if<glm::vec3>(&v);
                return point && geom::evalSdf(r, *point) < 0.0f;
            };
        }
        case Kind::Related: {
            // The graph-shaped condition: true when the subject participates
            // in a relation from the Universe's relation graph. Empty
            // relationType = any type; empty otherId = related to ANYONE;
            // otherId may also be "@event.subject" / "@event.object" — the
            // triggering event's participants, resolved at evaluation time
            // ("on collision, IF the subject is related to the one it hit").
            // Direction is honored: a directed relation satisfies only its
            // source ("a owns b" makes related(owns, b) true OF a, not of b).
            // No provider = no proven relations: never passes.
            const std::string type = relationType;
            const std::string otherSpec = otherId;
            return [type, otherSpec](const ECA::Event&, const Singular& subject) {
                std::string other = otherSpec;
                if (otherSpec == "@event.subject" || otherSpec == "@event.object") {
                    if (!Universe::instance().hasApplicationEvent()) return false;
                    Singular* participant =
                        otherSpec == "@event.subject"
                            ? Universe::instance().applicationEventSubject()
                            : Universe::instance().applicationEventObject();
                    if (!participant) return false;   // unproven referent
                    other = participant->getIdentifier();
                }
                // REJECT BY POINTER, STRINGIFY ONLY WHAT SURVIVES.
                //
                // This loop used to ask `rel->isBetween(id, other)` of every
                // relation in the world, and aId()/bId() each build a
                // std::string BY VALUE through a virtual call — so scoping a
                // law to a category cost two string constructions per relation
                // per evaluation, and the evaluation runs once per candidate
                // per tick. Measured against an identical law asking a plain
                // property instead: 2.7x slower at 50 beings, 4.0x at 400, the
                // gap widening with population. `Related(instance-of,
                // category.X)` is the dominant scoping idiom in the tree — 132
                // laws across the saved worlds name a category this way — so
                // this is the hot loop of Layer 0 (FORMATION_RETE.md §3.0).
                //
                // The near end is a pointer we already hold. Comparing it
                // costs nothing, and it rejects almost every relation, leaving
                // only the handful this subject actually participates in to be
                // named. That also DEREFERENCES FEWER FAR ENDS than before: a
                // relation may outlive its endpoints (rung 0), and the old
                // path touched every far end in the world on every evaluation.
                // CANDIDATES: from the endpoint index when the world has one
                // (EngineInit installs it), otherwise every relation. The loop
                // below re-checks which end the subject is, the type, direction
                // and far end for each — so the index only narrows how many
                // edges are examined, never which ones can match.
                // Formation Rete rung 4. Oracle: relation_endpoint_index_test.
                std::vector<Relation*> edges;
                if (!Universe::instance().relationsInvolving(subject, edges)) {
                    edges = Universe::instance().relations();
                }
                return matchesRelation(subject,type,other,edges,true);
            };
        }
        case Kind::Overlaps: {
            // Geometric contact, answered by the engine's collision test —
            // a first mover shrunk to a pure predicate. Both participants
            // must be spatial Objects and PROVEN (an absent other never
            // touches anything).
            const std::string other = otherId;
            return [other](const ECA::Event&, const Singular& subject) {
                Singular* resolved = resolveParticipantToken(other);
                if (!resolved || resolved == &subject) return false;
                const auto* a = dynamic_cast<const Object*>(&subject);
                const auto* b = dynamic_cast<const Object*>(resolved);
                if (!a || !b) return false;
                return geom::evaluateOverlapWitness(*a, *b).overlaps;
            };
        }
        case Kind::Zone: {
            // The satisfaction zone of an authored function: read every bound
            // variable off the subject, evaluate the (piecewise, multivariate)
            // expression exactly, and test the authored bounds. Undefined math
            // — an unbound variable or a point outside every piece — is never
            // satisfied.
            const OntoMath::Piecewise f = zoneFunction;
            const MathBindings binds = bindings;
            const PropertyValue zlo = lo, zhi = hi;
            return [f, binds, zlo, zhi](const ECA::Event&, const Singular& target) {
                auto vars = readMathBindings(const_cast<Singular&>(target), binds);
                if (!vars) return false;
                const auto valProp = f.evaluate(*vars, &target);
                std::optional<double> value;
                if (valProp) {
                    double d = 0.0;
                    if (propertyValueToNumber(*valProp, d)) value = d;
                }
                if (!value) return false;
                double bound = 0.0;
                if (propertyValueToNumber(zlo, bound) && *value < bound) return false;
                if (propertyValueToNumber(zhi, bound) && *value > bound) return false;
                return true;
            };
        }
        case Kind::All:
        case Kind::Any:
        case Kind::Not: {
            std::vector<ECA::ConditionPredicate> compiled;
            compiled.reserve(children.size());
            for (const auto& c : children) compiled.push_back(c.compile());
            const Kind k = kind;
            const std::string desc = this->describe();
            const bool negativeEdge=k==Kind::Not && children.size()==1 && children[0].kind==Kind::Related;
            const auto absence=negativeEdge ? std::make_optional(std::make_pair(children[0].relationType,children[0].otherId))
                                            : std::nullopt;
            std::vector<bool> graphOnly;
            std::vector<std::string> paths;
            if (k==Kind::Any) for (const auto& child:children) {
                const auto before=paths.size();
                if (!branchFormula(child,paths)) { graphOnly.clear(); break; }
                graphOnly.push_back(paths.size()==before);
            }
            return [compiled, k, desc, absence, graphOnly=std::move(graphOnly), paths=std::move(paths)](const ECA::Event& e, const Singular& target) {
                bool res = false;
                if (k == Kind::Not) {
                    res = !compiled.empty() && !compiled[0](e, target);
                    if (res && absence && GroupedReadSet::recording())
                        GroupedReadSet::observeAbsence(target,absence->first,absence->second);
                } else if (k == Kind::All) {
                    res = true;
                    for (const auto& p : compiled) {
                        if (!p || !p(e, target)) { res = false; break; }
                    }
                } else if (!graphOnly.empty() && GroupedReadSet::admits(target,paths)) {
                    res=GroupedReadSet::alternatives(target,compiled,e,graphOnly);
                } else {
                    for (const auto& p : compiled) {           // Any
                        if (p && p(e, target)) { res = true; break; }
                    }
                }
                if (ECA::LawAuditLogger::instance().wouldLog("CONDITION")) {
                    ECA::LawAuditLogger::instance().log("CONDITION", "Logic Node Evaluated [" + std::string(res ? "PASS" : "FAIL") + "]: " + desc, {
                        {"targetId", target.getIdentifier()}, {"result", res}
                    });
                }
                return res;
            };
        }
        case Kind::IsKind: {
            // Runtime instanceof: is the subject this kind of being?
            const BeingKind k = beingKind;
            return [k](const ECA::Event&, const Singular& target) {
                return ConditionNode::matchesKind(target, k);
            };
        }
        case Kind::Identity: {
            // This one specific being, and no other.
            const std::string id = otherId;
            return [id](const ECA::Event&, const Singular& target) {
                return matchesIdentity(target, id);
            };
        }
        case Kind::ForAny:
        case Kind::ForAll: {
            // First-order quantification over the Universe: the inner
            // condition runs with each INSTANCE as its subject, not the
            // law's subject. Exceptions carve out named beings. ForAll over
            // an empty domain is vacuously true (mathematics, honored);
            // ForAny over it is false.
            const BeingKind k = beingKind;
            const std::vector<std::string> except = exceptIds;
            const bool isAll = kind == Kind::ForAll;
            ECA::ConditionPredicate inner =
                children.empty() ? ECA::ConditionPredicate{} : children[0].compile();
            return [k, except, isAll, inner](const ECA::Event& e, const Singular&) {
                for (Singular* being : Universe::instance().beings()) {
                    if (!being || !ConditionNode::matchesKind(*being, k)) continue;
                    if (std::find(except.begin(), except.end(), being->getIdentifier()) !=
                        except.end()) {
                        continue;
                    }
                    const bool holds = !inner || inner(e, *being);
                    if (isAll && !holds) return false;
                    if (!isAll && holds) return true;
                }
                return isAll;
            };
        }
        case Kind::Unsupported: {
            // Never satisfied — but it says so every time it is asked, so a
            // law that stopped firing after a version change is traceable
            // instead of just mysteriously inert.
            const int raw = unsupported ? unsupported->value("kind", -1) : -1;
            return [raw](const ECA::Event&, const Singular& target) {
                ECA::LawAuditLogger::instance().log(
                    "CONDITION",
                    "Condition Evaluated [FAIL - Unsupported Kind]: kind " +
                        std::to_string(raw) + " cannot be evaluated by this build",
                    {{"targetId", target.getIdentifier()}, {"result", false}});
                return false;
            };
        }
    }
    return [](const ECA::Event&, const Singular&) { return false; };
}

ECA::ConditionPredicate ConditionNode::compileAssumingCategoryRoute(
    const std::string& provenRelationType,
    const std::string& provenOtherId) const {
    if (kind == Kind::Related &&
        relationType == provenRelationType &&
        otherId == provenOtherId) {
        // A cached predicate proof alone does not identify the edge.
        return [check=compile()](const ECA::Event& e,const Singular& subject) {
            return !GroupedReadSet::recording() || check(e,subject);
        };
    }

    // Only conjunction can safely inherit a necessary positive proof. Any,
    // Not, and quantifiers retain their authored semantics by compiling whole.
    if (kind == Kind::All) {
        std::vector<ECA::ConditionPredicate> residual;
        residual.reserve(children.size());
        for (const auto& child : children) {
            residual.push_back(
                child.compileAssumingCategoryRoute(provenRelationType, provenOtherId));
        }
        return [residual = std::move(residual)](
                   const ECA::Event& event, const Singular& target) {
            for (const auto& predicate : residual) {
                if (predicate && !predicate(event, target)) return false;
            }
            return true;
        };
    }

    return compile();
}

// A quantifier says nothing about the subject.
//
// Its compiled closure takes `const Singular&` UNNAMED (see Kind::ForAny in
// compile()): "does some/every Object satisfy C" is a proposition about the
// WORLD, with the same answer whichever subject you ask it about. Two
// consequences for the index, and they point the same way:
//
//   * As a filter it is worthless. `targetAttr` is set only for Compare and
//     Related, so a quantifier compiles to an alpha with NO attribute filter —
//     it admits or rejects every fact together, which is not a candidate set,
//     it is a constant.
//   * As a cost it is severe. That alpha's predicate is a full scan of
//     Universe::beings(), and it runs once per state fact per assertion — so
//     a world where laws write, and facts go dirty and re-assert, pays the
//     scan N times a tick for nothing.
//
// Measured, with the transient-Moment quadratic already removed: a bare ForAll
// fitted k = 1.82 against population where the identical Compare law fitted
// 1.46, 6.3x slower at 320 beings. FORMATION_RETE.md §1.2(b), §8 rung 1.
//
// So it is dropped from the index the same way a qualified-root conjunct is,
// with the same soundness argument: the terminals are a CANDIDATE filter and
// Law::applyTo re-evaluates the whole condition tree before firing, so leaving
// a conjunct out WIDENS the candidate set and changes no outcome.
// Widen where uncertain, never narrow — PROPHETIC_RETE.md §2.
static bool isQuantifier(const ConditionNode& node) {
    return node.kind == ConditionNode::Kind::ForAny ||
           node.kind == ConditionNode::Kind::ForAll;
}

// A leaf whose truth can change while every fact about the SUBJECT stays put:
// a quantifier, or a Not over one. Its alpha would admit whichever being's fact
// happened to change (the lamp that lit), never the subject the law is about,
// so it is no candidate filter at all (disjunction_candidate_test, 2026-10-20).
static bool containsQuantifier(const ConditionNode& node) {
    if (isQuantifier(node)) return true;
    for (const auto& child : node.children)
        if (containsQuantifier(child)) return true;
    return false;
}
static bool isSubjectIndependentLeaf(const ConditionNode& node) {
    return node.kind != ConditionNode::Kind::All && node.kind != ConditionNode::Kind::Any &&
           containsQuantifier(node);
}

std::vector<std::size_t> ConditionNode::compileToRete(ReteNetwork& rete,
                                                      const std::string& lawId,
                                                      std::size_t leftId,
                                                      bool leftIsBeta) const {
    if (kind == Kind::All) {
        // An empty All is vacuously true, which is not something the network
        // can express as a node. Returning {leftId} propagated the sentinel 0
        // upward as though it were a real node id; return nothing instead and
        // let compileConditionsToRete fall back to the full sweep, which CAN
        // evaluate "true".
        if (children.empty()) return leftId == 0 ? std::vector<std::size_t>{}
                                                 : std::vector<std::size_t>{leftId};

        // Each child is joined onto the conjunction built so far. A child may
        // yield MORE than one terminal — Any does, one per branch — and each
        // of those is a separate way the conjunction can be satisfied, so the
        // rest of the clauses must be joined onto every one of them. Threading
        // only terminals[0] turned `All(Any(b,c), d)` into `b AND d`: a subject
        // holding c AND d matched nothing at all.
        std::vector<std::size_t> currents{leftId};
        for (const auto& child : children) {
            // A conjunct that reads someone ELSE'S state is dropped from the
            // index, not compiled into it. The terminals are a CANDIDATE
            // filter — Law::applyTo re-evaluates the whole condition tree
            // against the subject before it fires — so leaving a conjunct out
            // widens the candidate set and changes no outcome. Compiling it in
            // would narrow the set to nothing, because no fact carries an
            // "@"-rooted attribute; and refusing the whole law an index would
            // put it on the full sweep every tick, which is what a channel-
            // reading law like art-stroke-draw-law does sixty times a second.
            //
            // Widen where uncertain, never narrow. PROPHETIC_RETE.md §2.
            if (child.readsQualifiedRoot() || isSubjectIndependentLeaf(child)) continue;

            std::vector<std::size_t> next;
            for (std::size_t left : currents) {
                // leftId 0 is the "no left yet" sentinel, so it is never a node
                // and must not be asked about. Every other id is a real node,
                // and the id namespace is shared, so the network can say which
                // table it lives in — this is the one authority on alpha-vs-beta.
                const bool isBeta = (left != 0) && !rete.isAlphaNode(left);
                auto t = child.compileToRete(rete, lawId, left, isBeta);
                if (t.empty()) return {};
                next.insert(next.end(), t.begin(), t.end());
            }
            currents = std::move(next);
        }
        // If EVERY conjunct was skipped, `currents` is still {leftId} — and
        // when leftId is 0 that is the "no left yet" sentinel, not a node id.
        // Returning it would propagate 0 upward as though it were real, which
        // is the bug the empty-All branch above exists to stop; skipping
        // quantifier conjuncts made `All(ForAll(...), ForAny(...))` a second
        // way to reach it. No index is the honest answer.
        if (currents.size() == 1 && currents[0] == 0) return {};
        return currents;
    }
    if (kind == Kind::Any) {
        // A DISJUNCT may not be dropped the way a conjunct can: "local OR
        // remote" is satisfiable with the local half false, so leaving the
        // remote half out would narrow the candidate set and make the law
        // deaf exactly when the remote half is the reason it should fire.
        // No index at all is the honest answer; the sweep still reaches it.
        for (const auto& child : children) {
            if (child.readsQualifiedRoot()) return {};
        }
        // EVERY alternative must carry a sound filter, or the Any has none. An
        // alternative that yields no terminals — an All of quantifiers only, an
        // empty (vacuously true) All, a quantifier — is "I cannot index this",
        // never "this cannot hold": an empty terminal vector is not proof of
        // impossibility (Codex, 2026-10-20). Concatenating the others' terminals
        // left the subject unproposed exactly when that alternative was the true
        // one. This used to keep a quantifier disjunct's alpha as "the cheaper
        // honest option" (413 -> 718 ms at 320 beings on the sweep), but that
        // alpha proposes the being whose fact changed, not the subject:
        // disjunction_candidate_test cases A, B and C were deaf. Correctness
        // first; the sweep's cost is the price PROPHETIC_RETE §2 names.
        std::vector<std::size_t> allTerminals;
        for (const auto& child : children) {
            auto t = child.compileToRete(rete, lawId, leftId, leftIsBeta);
            if (t.empty()) return {};
            allTerminals.insert(allTerminals.end(), t.begin(), t.end());
        }
        return allTerminals;
    }
    
    // For leaf nodes:
    //
    // A QUALIFIED ROOT ADDRESSES SOMEONE ELSE, and must not narrow which fact
    // wakes this node. "@state.studio.themeNight" parses to segments
    // ["@state", "studio", "themeNight"]; taking the first as the attribute
    // filter asked for a property-state fact whose attribute root is "@state",
    // and no fact anywhere has one — so the alpha rejected EVERY fact and any
    // continuous law comparing a rooted path never matched a single being.
    //
    // Deaf, and silent about it. That is the exact failure PROPHETIC_RETE.md
    // §2 exists to forbid: an analysis narrower than the truth. It cost the
    // Synthesis Studio every WhileTrue law it had — the ambient theme, the
    // draw-mode indicator, the slider clamp, the crystal's pulse, and the
    // stroke-drawing law, all of which read a channel or a state being through
    // an "@" root.
    //
    // Law::rebuildRequiredProperties already excludes @-rooted paths from the
    // vocabulary filter for the same reason, in the same words. This is that
    // rule, applied on the reactive path where it was missing: no filter is
    // correct here, and the compiled predicate below still decides the truth.
    if (readsQualifiedRoot()) return {};

    // A BARE quantifier (or a Not over one) gets no alpha. It used to keep one
    // as a measured performance choice — the sweep evaluates the condition
    // twice per subject, and dropping the node made a bare ForAll law go from
    // 411 ms to 718 ms at 320 beings — but that alpha was not merely useless,
    // it was unsound: its predicate ignores the subject, so it admitted the
    // being whose fact had just changed (the lamp that lit) and never the
    // subject the law is about. A targeted ForAny law never fired
    // (disjunction_candidate_test E). Deafness is not a cost trade-off. The
    // sweep is right; memoizing the quantifier's answer per tick is the fix for
    // its cost (FORMATION_RETE.md §8 rung 1b).
    if (isSubjectIndependentLeaf(*this)) return {};

    std::string targetAttr = "";
    if (kind == Kind::Compare) targetAttr = path.segments.empty() ? "" : path.segments.front();
    else if (kind == Kind::Related) targetAttr = relationType;
    
    std::string desc = this->describe();
    ECA::ConditionPredicate orig = this->compile();
    
    // A property's NAME may itself be dotted — "shape.r", "shape.fillet" — so
    // an attribute filter comparing the whole name against the path's first
    // segment rejected every fact about them, and any condition over a shape
    // parameter matched nothing at all. Both sides are reduced to their root,
    // which is the granularity the filter was reaching for in the first place.
    const auto rootOf = [](const std::string& dotted) {
        const std::size_t dot = dotted.find('.');
        return dot == std::string::npos ? dotted : dotted.substr(0, dot);
    };

    // Shared on the whole serialized leaf — see ReteNetwork::internAuthoredAlpha
    // for why the key is the entire node and not a chosen subset of its fields.
    // Everything the predicate below captures (orig, which is compile()'d from
    // this node; targetAttr, derived from kind/path/relationType; desc) is a
    // pure function of that text, so two leaves with the same key really do
    // want the same node.
    std::size_t alphaId = rete.internAuthoredAlpha(this->toJson().dump(), desc,
        [orig, targetAttr, rootOf, identity = kind == Kind::Identity, id = otherId,
         typedEdge = kind == Kind::Related && !relationType.empty()](const FactPtr& fact) {
            if (!fact->isState) return false;
            if (!fact->subject) return false;
            // Identity ignores the event. Constructing a dummy Event here would
            // mint an occurrence UUID per state fact on every refill (Garden Room).
            if (identity) return matchesIdentity(*fact->subject, id);
            // A Formation may publish its edge before its Zone enters the
            // active graph. A false graph lookup then would be retained even
            // after mounting, since seeding deduplicates (endpoint, type).
            // Keep both endpoints as candidates. The live condition checks
            // direction and the other endpoint at application / departure.
            // Relation types are whole names, including any dots.
            if (typedEdge && fact->type == "relation-state")
                return fact->attribute == targetAttr;
            if (!targetAttr.empty()) {
                if ((fact->type == "property-state" || fact->type == "relation-state") &&
                    rootOf(fact->attribute) != targetAttr) {
                    return false;
                }
            }
            ECA::Event dummy;
            return orig(dummy, *fact->subject);
        });
        // (The node is tagged Authored inside internAuthoredAlpha. The closure
        // is opaque, but the TEXT behind it is this very tree — which is what
        // lets the Prophetic index account for what the node reads, and is the
        // same text the sharing key is built from.)

    if (leftId == 0) {
        return {alphaId};
    }
    
    std::size_t betaId = rete.addBetaNode(desc + " (join)", leftIsBeta, leftId, alphaId,
        [](const ReteToken& left, const FactPtr& right) {
            std::string leftSubject;
            auto it = left.bindings.find("subject");
            if (it != left.bindings.end()) {
                leftSubject = it->second;
            } else if (!left.facts.empty()) {
                leftSubject = left.facts[0]->subjectId;
            }
            return leftSubject.empty() || leftSubject == right->subjectId;
        });
        
    return {betaId};
}

void ConditionNode::collectRelationTypes(std::unordered_set<std::string>& out) const {
    if (kind == Kind::Related && !relationType.empty()) out.insert(relationType);
    for (const auto& child : children) child.collectRelationTypes(out);
}

void ConditionNode::collectCategoryRoutes(
    std::vector<std::pair<std::string, std::string>>& out) const {
    if (kind == Kind::Related && !relationType.empty() && !otherId.empty() &&
        otherId.front() != '@') {
        const std::pair<std::string, std::string> route{relationType, otherId};
        if (std::find(out.begin(), out.end(), route) == out.end()) out.push_back(route);
        return;
    }
    // ONLY DOWN `All` CHAINS, and this is the whole soundness of the thing.
    //
    // A route is usable as a candidate set only when EVERY being that satisfies
    // the condition must travel it. That is true of a `Related` conjunct: the
    // law cannot hold of a being the relation does not hold of. It is false
    // everywhere else — under `Any` the other arm can satisfy the law on its
    // own, under `Not` the relation holding is what DISqualifies a being, and a
    // quantifier's inner condition is about the instances it ranges over, not
    // about the law's subject (the same reason Prophetic files quantifier reads
    // separately). Collecting from those would hand the sweep a candidate set
    // missing the beings that qualify another way: a silently deaf law, which is
    // the failure FORMATION_RETE's whole rung ladder keeps finding.
    if (kind != Kind::All) return;
    for (const auto& child : children) child.collectCategoryRoutes(out);
}

namespace {
// An "@name"-rooted path that is neither @event nor @world — see the header.
bool isPlainReferentRoot(const PropertyPath& p) {
    if (p.segments.empty()) return false;
    const std::string& root = p.segments.front();
    if (root.size() < 2 || root[0] != '@') return false;
    return root != "@event" && root != "@world";
}
}  // namespace

bool ConditionNode::isHoistableGate() const {
    if (kind != Kind::Compare) return false;
    // BOTH sides must be subject-independent. A comparison of the gate against
    // the subject's own property is about the subject after all.
    if (!isPlainReferentRoot(path)) return false;
    if (!operandPath.empty() && !isPlainReferentRoot(operandPath)) return false;
    return true;
}

void ConditionNode::collectHoistableGates(std::vector<const ConditionNode*>& out) const {
    if (isHoistableGate()) { out.push_back(this); return; }
    if (kind != Kind::All) return;   // see the header: only conjunction
    for (const auto& child : children) child.collectHoistableGates(out);
}

bool ConditionNode::readsQualifiedRoot() const {
    const auto qualified = [](const PropertyPath& p) {
        return !p.segments.empty() && !p.segments.front().empty() &&
               p.segments.front()[0] == '@';
    };
    if (qualified(path) || qualified(operandPath) || qualified(probe)) return true;
    for (const auto& binding : bindings) {
        if (qualified(binding.second)) return true;
    }
    for (const auto& child : children) {
        if (child.readsQualifiedRoot()) return true;
    }
    return false;
}

bool ConditionNode::readsUntrackedDerivedReading() const {
    // Every path the node carries, quantifier interiors included: an instance
    // read through a reading is just as unannounced as the subject's own.
    if (pathReadsUntrackedDerivedReading(path) || pathReadsUntrackedDerivedReading(operandPath) ||
        pathReadsUntrackedDerivedReading(probe)) return true;
    for (const auto& binding : bindings) {
        if (pathReadsUntrackedDerivedReading(binding.second)) return true;
    }
    for (const auto& child : children) {
        if (child.readsUntrackedDerivedReading()) return true;
    }
    return false;
}

void ConditionNode::collectPaths(std::vector<PropertyPath>& out) const {
    const auto add = [&out](const PropertyPath& p) {
        if (!p.empty()) out.push_back(p);
    };
    switch (kind) {
        case Kind::Compare:
            add(path);
            add(operandPath);
            break;
        case Kind::InRegion:
            // An empty probe defaults to "position" at compile time; name it
            // explicitly here so the filter sees what the closure will read.
            out.push_back(probe.empty() ? PropertyPath::parse("position") : probe);
            break;
        case Kind::Zone:
            for (const auto& b : bindings) add(b.second);
            break;
        case Kind::ForAny:
        case Kind::ForAll:
            // The inner condition is about the INSTANCES, not the subject.
            return;
        default:
            // IsKind / Identity / Related / Overlaps ask about the being
            // itself, not about any property it carries.
            break;
    }
    for (const auto& c : children) c.collectPaths(out);
}

std::string ConditionNode::describe() const {
    switch (kind) {
        case Kind::Compare: {
            std::string rhs = operandPath.empty() ? std::string("value") : operandPath.toString();
            if (operandPath.empty()) {
                if (std::holds_alternative<std::string>(operand)) {
                    rhs = "\"" + std::get<std::string>(operand) + "\"";
                } else if (std::holds_alternative<bool>(operand)) {
                    rhs = std::get<bool>(operand) ? "true" : "false";
                } else {
                    double n = 0.0;
                    if (propertyValueToNumber(operand, n)) {
                        rhs = std::to_string(n);
                        rhs.erase(rhs.find_last_not_of('0') + 1, std::string::npos);
                        if (rhs.back() == '.') rhs.pop_back();
                    }
                }
            }
            return path.toString() + " " + opName(op) + " " + rhs;
        }
        case Kind::InRegion:
            return "in-region(" + (probe.empty() ? std::string("position") : probe.toString()) + ")";
        case Kind::Related:
            return "related" + (relationType.empty() ? "" : "[" + relationType + "]") +
                   " to " + (otherId.empty() ? "anyone" : otherId);
        case Kind::Overlaps:
            return "overlaps " + (otherId.empty() ? std::string("?") : otherId);
        case Kind::All: return "all(" + std::to_string(children.size()) + ")";
        case Kind::Any: return "any(" + std::to_string(children.size()) + ")";
        case Kind::Not: return "not(...)";
        case Kind::Zone: {
            std::string range;
            double bound = 0.0;
            if (propertyValueToNumber(lo, bound)) range += std::to_string(bound);
            range += "..";
            if (propertyValueToNumber(hi, bound)) range += std::to_string(bound);
            return "zone(" + zoneFunction.print() + " in [" + range + "])";
        }
        case Kind::IsKind:
            return std::string("is-a(") + beingKindName(beingKind) + ")";
        case Kind::Identity:
            return "is(" + (otherId.empty() ? std::string("?") : otherId) + ")";
        case Kind::ForAny:
        case Kind::ForAll: {
            std::string out = kind == Kind::ForAny ? "for-any " : "for-all ";
            out += beingKindName(beingKind);
            if (!exceptIds.empty()) {
                out += " except " + std::to_string(exceptIds.size());
            }
            out += ": ";
            out += children.empty() ? "true" : children[0].describe();
            return out;
        }
        case Kind::Unsupported:
            return "unsupported condition (kind " +
                   std::to_string(unsupported ? unsupported->value("kind", -1) : -1) +
                   ") - never holds";
    }
    return "condition";
}

ConditionNode ConditionNode::compare(const std::string& dottedPath, Op op, PropertyValue rhs) {
    ConditionNode n;
    n.kind = Kind::Compare;
    n.path = PropertyPath::parse(dottedPath);
    n.op = op;
    n.operand = std::move(rhs);
    return n;
}

ConditionNode ConditionNode::comparePaths(const std::string& dottedPath, Op op,
                                          const std::string& rhsPath) {
    ConditionNode n;
    n.kind = Kind::Compare;
    n.path = PropertyPath::parse(dottedPath);
    n.op = op;
    n.operandPath = PropertyPath::parse(rhsPath);
    return n;
}

ConditionNode ConditionNode::inRegion(geom::SdfNode region, const std::string& probePath) {
    ConditionNode n;
    n.kind = Kind::InRegion;
    n.region = std::move(region);
    n.probe = PropertyPath::parse(probePath);
    return n;
}

ConditionNode ConditionNode::zone(OntoMath::Piecewise function, MathBindings bindings,
                                  PropertyValue zoneLo, PropertyValue zoneHi) {
    ConditionNode n;
    n.kind = Kind::Zone;
    n.zoneFunction = std::move(function);
    n.bindings = std::move(bindings);
    n.lo = std::move(zoneLo);
    n.hi = std::move(zoneHi);
    return n;
}

ConditionNode ConditionNode::isKind(BeingKind kind) {
    ConditionNode n;
    n.kind = Kind::IsKind;
    n.beingKind = kind;
    return n;
}

ConditionNode ConditionNode::identity(const std::string& beingId) {
    ConditionNode n;
    n.kind = Kind::Identity;
    n.otherId = beingId;
    return n;
}

ConditionNode ConditionNode::related(const std::string& type, const std::string& otherId) {
    ConditionNode n;
    n.kind = Kind::Related;
    n.relationType = type;
    n.otherId = otherId;
    return n;
}

ConditionNode ConditionNode::overlaps(const std::string& otherToken) {
    ConditionNode n;
    n.kind = Kind::Overlaps;
    n.otherId = otherToken;
    return n;
}

ConditionNode ConditionNode::forAny(BeingKind kind, ConditionNode inner,
                                    std::vector<std::string> exceptions) {
    ConditionNode n;
    n.kind = Kind::ForAny;
    n.beingKind = kind;
    n.exceptIds = std::move(exceptions);
    n.children.push_back(std::move(inner));
    return n;
}

ConditionNode ConditionNode::forAll(BeingKind kind, ConditionNode inner,
                                    std::vector<std::string> exceptions) {
    ConditionNode n;
    n.kind = Kind::ForAll;
    n.beingKind = kind;
    n.exceptIds = std::move(exceptions);
    n.children.push_back(std::move(inner));
    return n;
}


ConditionNode ConditionNode::all(std::vector<ConditionNode> children) {
    ConditionNode n;
    n.kind = Kind::All;
    n.children = std::move(children);
    return n;
}

ConditionNode ConditionNode::any(std::vector<ConditionNode> children) {
    ConditionNode n;
    n.kind = Kind::Any;
    n.children = std::move(children);
    return n;
}

ConditionNode ConditionNode::negate(ConditionNode child) {
    ConditionNode n;
    n.kind = Kind::Not;
    n.children.push_back(std::move(child));
    return n;
}

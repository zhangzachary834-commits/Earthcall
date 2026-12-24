#include "GroupedReadSet.hpp"
#include "RoleMembership.hpp"
#include "Relation/Formation/MembershipWatch.hpp"
#include "Singularity/Storage/FieldArchive.hpp"
#include "ActionModel.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include <cmath>
#include "ConstructedBeing/Singular/Creation/SingularSetToSetCreation.hpp"

#include "ConstructedBeing/Singular/Object/Creation/ObjectConcept.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "Person/Person.hpp"
#include "Person/Relationship/Community/Community.hpp"
#include "Person/Body/BodyPart/BodyPart.hpp"
#include "Relation/Relation.hpp"

#include <ctime>
#include <fstream>
#include <iomanip>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string_view>

#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/matrix_transform.hpp>
#include <utility>
#include <iostream>
#include <tuple>
#include <map>

// ---------------------------------------------------------------------------
// The ambient trace. A Law arms one around its action loop; every compiled
// node reports into it. Nothing here is thread-safe because law application
// is single-threaded (the tick runs on the main thread, and the EventBus
// dispatches on the publishing thread by design — see LawManager's note).
// ---------------------------------------------------------------------------
namespace {
ActionNode::Trace* g_activeTrace = nullptr;
}

ActionNode::TraceScope::TraceScope() {
    _saved = g_activeTrace;
    g_activeTrace = &_trace;
}

ActionNode::TraceScope::~TraceScope() { g_activeTrace = _saved; }

ActionNode::Trace* ActionNode::activeTrace() { return g_activeTrace; }

void ActionNode::record(NodeOutcome outcome) {
    if (g_activeTrace) g_activeTrace->nodes.push_back(std::move(outcome));
}

const char* ActionNode::reasonName(PropertyPath::PathResult reason) {
    switch (reason) {
        case PropertyPath::PathResult::Ok: return "Ok";
        case PropertyPath::PathResult::NoSuchProperty: return "No Such Property";
        case PropertyPath::PathResult::TypeMismatch: return "Type Mismatch";
        case PropertyPath::PathResult::ReadOnly: return "Read Only";
        case PropertyPath::PathResult::BadComponent: return "Bad Component";
        case PropertyPath::PathResult::Unchanged: return "Unchanged";
        case PropertyPath::PathResult::Unsupported: return "Unsupported storage access";
        case PropertyPath::PathResult::ExpiredCell: return "Expired Cell";
        case PropertyPath::PathResult::UniqueOwnershipRefused: return "Unique Ownership Refused";
        case PropertyPath::PathResult::AccessDenied: return "Access Denied";
    }
    return "Unknown";
}

namespace {
    // A node that addresses a property reports what its write did.
    void emitResult(Singular& target, const std::string& actionName, PropertyPath::PathResult res, const PropertyPath& path) {
        if (res == PropertyPath::PathResult::Unchanged) {
            ActionNode::record(ActionNode::NodeOutcome{actionName, path.toString(), false, res, {}});
            return;
        }
        const bool wrote = res == PropertyPath::PathResult::Ok;
        ActionNode::record(ActionNode::NodeOutcome{actionName, path.toString(), wrote, res, {}});

        if (wrote) {
            Core::EventBus::instance().publish(ActionNode::ExecutedEvent{actionName, &target, std::time(nullptr)});
            return;
        }

        // Console de-duplication. Keyed by IDENTIFIER, never by address: a
        // freed being's slot gets recycled, and a pointer-keyed memo would
        // hand a newborn the corpse's timestamp and swallow its first real
        // error. Bounded, because a law failing on ten thousand subjects
        // must not grow a ten-thousand-entry memo that outlives them.
        static std::map<std::tuple<std::string, std::string, PropertyPath::PathResult, std::string>, std::time_t> lastFailureTime;
        constexpr std::size_t kMaxMemoEntries = 512;
        auto key = std::make_tuple(target.getIdentifier(), actionName, res, path.toString());
        std::time_t now = std::time(nullptr);
        if (now - lastFailureTime[key] > 2) {
            if (lastFailureTime.size() > kMaxMemoEntries) {
                const std::time_t saved = lastFailureTime[key];
                lastFailureTime.clear();
                lastFailureTime[key] = saved;
            }
            lastFailureTime[key] = now;
            std::cerr << "[Law Error] " << actionName << " failed on " << target.getIdentifier()
                      << " for path " << path.toString() << " ("
                      << ActionNode::reasonName(res) << ")" << std::endl;
            Core::EventBus::instance().publish(ActionNode::FailedEvent{actionName, &target, res, now});
        }
    }

    // A node whose effect is not a property write (Publish, Create, Spawn,
    // Destroy, the composition family) reports the same way: what it was,
    // whether it landed, and — when it didn't — why, in words, because no
    // PathResult describes "there was no Zone to be born into".
    void emitEffect(const std::string& actionName, bool landed, const std::string& note = {}) {
        ActionNode::record(ActionNode::NodeOutcome{
            actionName, {}, landed, PropertyPath::PathResult::Ok, landed ? std::string() : note});
    }
}

const char* ActionNode::kindName(Kind k) {
    switch (k) {
        case Kind::Set: return "Set";
        case Kind::Add: return "Add";
        case Kind::Scale: return "Scale";
        case Kind::Lerp: return "Lerp";
        case Kind::Drive: return "Drive";
        case Kind::Sequence: return "Sequence";
        case Kind::Parallel: return "Parallel";
        case Kind::Spawn: return "Spawn";
        case Kind::Map: return "Map";
        case Kind::Flow: return "Flow";
        case Kind::Publish: return "Publish";
        case Kind::Create: return "Create";
        case Kind::AddProperty: return "AddProperty";
        case Kind::RemoveProperty: return "RemoveProperty";
        case Kind::AddElement: return "AddElement";
        case Kind::RemoveElement: return "RemoveElement";
        case Kind::Destroy: return "Destroy";
        case Kind::Synthesize: return "Synthesize";
        case Kind::PlayAudio: return "PlayAudio";
        case Kind::AuthorZone: return "AuthorZone";
        case Kind::AddRelation: return "AddRelation";
        case Kind::WritePixel: return "WritePixel";
        case Kind::ElevatePixels: return "ElevatePixels";
        case Kind::FileRead: return "FileRead";
        case Kind::FileWrite: return "FileWrite";
        case Kind::CodecTransform: return "CodecTransform";
    }
    return "Unknown";
}

// ---------------------------------------------------------------------------
// Participant tokens — the same vocabulary Publish speaks, resolved to a live
// being: "" = the law's subject, "@event.subject" / "@event.object" = the
// triggering event's participants, anything else = a being id looked up in the
// Universe. An unresolvable token yields nothing, and every node that takes one
// does nothing rather than guessing whom the author meant.
// ---------------------------------------------------------------------------
namespace {

// Per-spawn overrides. A concept remembers the shape and colour its members
// had when it was captured; the hard-coded creation tools instead read the
// author's live selection on every click. Reading that selection off the
// subject here is what lets a law reproduce them without a concept per shape.
void applySpawnOverrides(Object& newborn, Singular* source,
                         const PropertyPath& shapeKindPath,
                         const PropertyPath& colorPath) {
    if (!source) return;

    if (!shapeKindPath.empty()) {
        PropertyValue pv;
        double raw = 0.0;
        if (lawGetValue(*source, shapeKindPath, pv) &&
            propertyValueToNumber(pv, raw)) {
            const int k = static_cast<int>(raw);
            // Out-of-range would be undefined behaviour on the enum, and a
            // saved law from a build with more kinds is an ordinary event.
            if (k == static_cast<int>(Object::ShapeKind::Patch)) {
                if (!newborn.hasPatch()) {
                    newborn.setBezierPatch(geom::makeBezierGrid(3, 3, 0.5f));
                }
            } else if (k == static_cast<int>(Object::ShapeKind::Field)) {
                PropertyValue exprVal;
                std::string expr;
                PropertyPath exprPath = PropertyPath::parse("activeImplicitExpr");
                if (!shapeKindPath.segments.empty() && shapeKindPath.segments[0].find("@") == 0) {
                    exprPath = PropertyPath::parse(shapeKindPath.segments[0] + ".activeImplicitExpr");
                }
                if (lawGetValue(*source, exprPath, exprVal) &&
                    std::holds_alternative<std::string>(exprVal) && !std::get<std::string>(exprVal).empty()) {
                    expr = std::get<std::string>(exprVal);
                }
                if (!expr.empty()) {
                    // The expression is the authored form. Construct a real
                    // Expr leaf so the law path cannot create the malformed
                    // historical "Sphere carrying expr" node. Match the
                    // field.expr property bridge: an unparseable expression
                    // is refused rather than spawning a silently empty field.
                    geom::SdfNode node = geom::makeImplicit(expr);
                    if (!node.rpn.empty()) {
                        newborn.setFieldShape(node, glm::vec3(1.0f));
                    } else {
                        std::cerr << "[Law] Spawn implicit override refused for an invalid "
                                     "expression; the newborn keeps its existing shape.\n";
                    }
                } else if (!newborn.hasField()) {
                    newborn.setFieldShape(geom::SdfNode::leaf(geom::SdfPrim::Sphere, glm::vec3(0.5f)), glm::vec3(1.0f));
                }
            } else if (k >= 0 && k <= static_cast<int>(Object::ShapeKind::Text2D)) {
                // Keep the template's params: they describe radii and fillets
                // the kind still needs, and the selection carries no params.
                newborn.setShape(static_cast<Object::ShapeKind>(k), newborn.getShapeParams());
            }
        }
    }

    if (!colorPath.empty()) {
        PropertyValue pv;
        if (lawGetValue(*source, colorPath, pv) &&
            std::holds_alternative<glm::vec3>(pv)) {
            const glm::vec3 c = std::get<glm::vec3>(pv);
            // Through setFaceColor, so the author's live colour both PAINTS
            // the newborn (its own material, copy-on-write) and lands in the
            // faceColors slots the "color" property reads back. Writing the
            // slots directly left every spawned object unpainted on screen.
            const int faces = newborn.getFaces() > 0 ? newborn.getFaces() : 6;
            for (int f = 0; f < faces; ++f) newborn.setFaceColor(f, c.x, c.y, c.z);
        }
    }

    // Copy acoustic properties from source (e.g., material) to newborn (e.g., sound-emitter)
    for (const auto& prop : {"acoustic.frequency", "acoustic.waveType", "acoustic.amplitude"}) {
        PropertyValue pv;
        if (lawGetValue(*source, PropertyPath::parse(prop), pv)) {
            newborn.setDynamicProperty(prop, pv);
            if (std::string(prop) == "acoustic.frequency") {
                newborn.setDynamicProperty("acoustic.baseFrequency", pv);
            }
        }
    }
}

Singular* resolveBeingToken(const std::string& token, Singular& subject) {
    if (token.empty()) return &subject;
    if (token == "@event.subject") {
        return Universe::instance().hasApplicationEvent()
                   ? Universe::instance().applicationEventSubject() : nullptr;
    }
    if (token == "@event.object") {
        return Universe::instance().hasApplicationEvent()
                   ? Universe::instance().applicationEventObject() : nullptr;
    }

    std::string resolvedId = token;
    if (token.length() > 2 && token[0] == '@' && token[1] == '@') {
        PropertyValue val;
        if (lawGetValue(subject, PropertyPath::parse(token.substr(1)), val)) {
            if (auto s = std::get_if<std::string>(&val)) {
                resolvedId = *s;
            } else {
                return nullptr;
            }
        } else {
            return nullptr;
        }
    }

    const std::string id = (resolvedId[0] == '@') ? resolvedId.substr(1) : resolvedId;
    for (Singular* being : Universe::instance().beings()) {
        if (being && being->getIdentifier() == id) return being;
    }
    return nullptr;
}

// The Zone a creation law writes into: the law's target when it IS a Zone
// (the container is the womb), otherwise the first Zone in the Universe.
// Identifier "World" (the old bag's slug) resolves the same way — to the
// first Zone the provider listed, which is the active one at boot.
Zone* resolveZone(Singular& target) {
    if (auto* asZone = dynamic_cast<Zone*>(&target)) return asZone;
    // EngineInit's Universe provider puts the active/rendered Zone first and
    // then exposes inactive Zones for named reach and governance. A legacy
    // spelling such as "World" cannot override that destination: doing so
    // creates real, asset-visible Objects in a Zone the viewport never draws.
    // Explicit Zone subjects still select their own destination above. Shared
    // by Spawn, Create (including prototype birth), and AddRelation; guarded by
    // law_creation_test, action_spawn_test, and the booted LawLine regression.
    for (Singular* being : Universe::instance().beings()) {
        if (auto* z = dynamic_cast<Zone*>(being)) return z;
    }
    return nullptr;
}

// The empty value of whatever a first-mover slot currently holds. Used by
// RemoveProperty, which cannot erase a C++ member and so clears it instead.
PropertyValue emptyLike(const PropertyValue& current) {
    if (std::holds_alternative<bool>(current)) return PropertyValue(false);
    if (std::holds_alternative<int>(current)) return PropertyValue(0);
    if (std::holds_alternative<float>(current)) return PropertyValue(0.0f);
    if (std::holds_alternative<double>(current)) return PropertyValue(0.0);
    if (std::holds_alternative<std::string>(current)) return PropertyValue(std::string());
    if (std::holds_alternative<glm::vec3>(current)) return PropertyValue(glm::vec3(0.0f));
    return PropertyValue{};   // monostate: the nearest thing to nullptr we have
}

} // namespace

nlohmann::json ActionNode::toJson() const {
    nlohmann::json j{{"kind", static_cast<int>(kind)}};
    switch (kind) {
        case Kind::Set:
        case Kind::Add:
        case Kind::Scale:
            j["path"] = path.toString();
            j["operand"] = propertyValueToJson(operand);
            break;
        case Kind::Lerp:
            j["path"] = path.toString();
            j["operand"] = propertyValueToJson(operand);
            j["factor"] = factor;
            break;
        case Kind::Drive:
            j["path"] = path.toString();
            j["curve"] = curve.toJson();
            if (!input.empty()) j["input"] = input.toString();
            break;
        case Kind::Sequence:
        case Kind::Parallel: {
            nlohmann::json kids = nlohmann::json::array();
            for (const auto& c : children) kids.push_back(c.toJson());
            if (bindTogether && !propertyName.empty()) {
                j["validatedTogether"]={{"scope",propertyName},{"writes",std::move(kids)}};
                break;
            }
            j[bindTogether ? "bindTogether" : afterWrite ? "afterWrite" : "children"] = kids;
            break;
        }
        case Kind::Spawn: {
            j["conceptId"] = conceptId;
            if (!spawnParentPath.empty()) j["spawnParentPath"] = spawnParentPath.toString();
            if (!spawnPlacementPath.empty()) j["spawnPlacementPath"] = spawnPlacementPath.toString();
            if (!spawnShapeKindPath.empty()) j["spawnShapeKindPath"] = spawnShapeKindPath.toString();
            if (!spawnColorPath.empty()) j["spawnColorPath"] = spawnColorPath.toString();
            if (!children.empty()) {
                nlohmann::json kids = nlohmann::json::array();
                for (const auto& c : children) kids.push_back(c.toJson());
                j["children"] = kids;
            }
            break;
        }
        case Kind::Synthesize: {
            // Kind 17 used to carry an ObjectConcept id. Synthesis is now
            // expressed in its visible action tree, so no hidden registry
            // dependency is serialized for new law text. Preserve old text
            // verbatim, though: silently dropping an un-migrated law on its
            // next save would make its refusal into data loss.
            if (children.empty() && !conceptId.empty()) {
                j["conceptId"] = conceptId;
                if (!spawnParentPath.empty()) j["spawnParentPath"] = spawnParentPath.toString();
                if (!spawnPlacementPath.empty()) j["spawnPlacementPath"] = spawnPlacementPath.toString();
                if (!spawnShapeKindPath.empty()) j["spawnShapeKindPath"] = spawnShapeKindPath.toString();
                if (!spawnColorPath.empty()) j["spawnColorPath"] = spawnColorPath.toString();
            }
            nlohmann::json kids = nlohmann::json::array();
            for (const auto& c : children) kids.push_back(c.toJson());
            j["children"] = kids;
            break;
        }
        case Kind::PlayAudio:
            if (!path.empty()) j["path"] = path.toString();
            if (!input.empty()) j["input"] = input.toString();
            if (!propertyName.empty()) j["propertyName"] = propertyName;
            break;
        case Kind::WritePixel:
            j["pixelFacePath"] = pixelFacePath.toString();
            j["pixelUPath"] = pixelUPath.toString();
            j["pixelVPath"] = pixelVPath.toString();
            j["pixelColorPath"] = pixelColorPath.toString();
            break;
        case Kind::ElevatePixels:
            j["propertyName"] = propertyName;
            j["pixelFacePath"] = pixelFacePath.toString();
            j["selector"] = mapFunction.toJson();
            break;
        case Kind::FileRead:
        case Kind::FileWrite:
        case Kind::CodecTransform:
            if (!path.empty()) j["path"] = path.toString();
            if (!input.empty()) j["input"] = input.toString();
            if (!propertyName.empty()) j["propertyName"] = propertyName;
            break;
        case Kind::AuthorZone:
            if (!createType.empty()) j["createType"] = createType;
            if (!propertyName.empty()) j["propertyName"] = propertyName;
            if (!elementToken.empty()) j["elementToken"] = elementToken;
            if (!containerToken.empty()) j["containerToken"] = containerToken;
            break;
        case Kind::AddRelation:
            if (!containerToken.empty()) j["sourceToken"] = containerToken;
            if (!elementToken.empty()) j["targetToken"] = elementToken;
            if (!propertyName.empty()) j["relationType"] = propertyName;
            break;
        case Kind::Map:
        case Kind::Flow:
            j["path"] = path.toString();
            j["function"] = mapFunction.toJson();
            j["bindings"] = mathBindingsToJson(bindings);
            break;
        case Kind::Publish:
            j["eventType"] = eventType;
            if (!publishSubject.empty()) j["publishSubject"] = publishSubject;
            if (!publishObject.empty()) j["publishObject"] = publishObject;
            break;
        case Kind::Create: {
            j["shapeKind"] = createShapeKind;
            if (!path.empty()) j["path"] = path.toString();
            if (!newbornId.empty()) j["newbornId"] = newbornId;
            if (!newbornName.empty()) j["newbornName"] = newbornName;
            if (!containerToken.empty()) j["containerToken"] = containerToken;
            if (!elementToken.empty()) j["elementToken"] = elementToken;
            if (!createType.empty()) j["createType"] = createType;
            if (!spawnParentPath.empty()) j["spawnParentPath"] = spawnParentPath.toString();
            if (!spawnPlacementPath.empty()) j["spawnPlacementPath"] = spawnPlacementPath.toString();
            if (!spawnShapeKindPath.empty()) j["spawnShapeKindPath"] = spawnShapeKindPath.toString();
            if (!spawnColorPath.empty()) j["spawnColorPath"] = spawnColorPath.toString();
            if (!children.empty()) {
                nlohmann::json kids = nlohmann::json::array();
                for (const auto& c : children) kids.push_back(c.toJson());
                j["children"] = kids;
            }
            break;
        }
        case Kind::AddProperty:
            if (!path.empty()) j["path"] = path.toString();
            j["propertyName"] = propertyName;
            j["operand"] = propertyValueToJson(operand);
            break;
        case Kind::RemoveProperty:
            if (!path.empty()) j["path"] = path.toString();
            j["propertyName"] = propertyName;
            break;
        case Kind::AddElement:
        case Kind::RemoveElement:
            j["containerToken"] = containerToken;
            j["elementToken"] = elementToken;
            break;
        case Kind::Destroy:
            j["elementToken"] = elementToken;
            break;
    }
    return j;
}

ActionNode ActionNode::fromJson(const nlohmann::json& j) {
    ActionNode n;
    n.kind = static_cast<Kind>(j.value("kind", 0));
    if (j.contains("path")) n.path = PropertyPath::parse(j["path"].get<std::string>());
    if (j.contains("operand")) n.operand = propertyValueFromJson(j["operand"]);
    n.factor = j.value("factor", 1.0);
    if (j.contains("curve")) n.curve = CurveModel::fromJson(j["curve"]);
    if (j.contains("input")) n.input = PropertyPath::parse(j["input"].get<std::string>());
    if (j.contains("conceptId")) n.conceptId = j["conceptId"].get<std::string>();
    if (j.contains("spawnParentPath")) n.spawnParentPath = PropertyPath::parse(j["spawnParentPath"].get<std::string>());
    if (j.contains("spawnPlacementPath")) n.spawnPlacementPath = PropertyPath::parse(j["spawnPlacementPath"].get<std::string>());
    if (j.contains("spawnShapeKindPath")) n.spawnShapeKindPath = PropertyPath::parse(j["spawnShapeKindPath"].get<std::string>());
    if (j.contains("spawnColorPath")) n.spawnColorPath = PropertyPath::parse(j["spawnColorPath"].get<std::string>());
    if (j.contains("pixelFacePath")) n.pixelFacePath = PropertyPath::parse(j["pixelFacePath"].get<std::string>());
    if (j.contains("pixelUPath")) n.pixelUPath = PropertyPath::parse(j["pixelUPath"].get<std::string>());
    if (j.contains("pixelVPath")) n.pixelVPath = PropertyPath::parse(j["pixelVPath"].get<std::string>());
    if (j.contains("pixelColorPath")) n.pixelColorPath = PropertyPath::parse(j["pixelColorPath"].get<std::string>());
    if (j.contains("selector")) n.mapFunction = OntoMath::Piecewise::fromJson(j["selector"]);
    n.eventType = j.value("eventType", std::string());
    n.publishSubject = j.value("publishSubject", std::string());
    n.publishObject = j.value("publishObject", std::string());
    n.createShapeKind = j.value("shapeKind", 0);
    n.createType = j.value("createType", std::string());
    n.newbornId = j.value("newbornId", std::string());
    n.newbornName = j.value("newbornName", std::string());
    n.propertyName = j.value("propertyName", std::string());
    if (j.contains("sourceToken")) n.containerToken = j["sourceToken"].get<std::string>();
    else n.containerToken = j.value("containerToken", std::string());
    if (j.contains("targetToken")) n.elementToken = j["targetToken"].get<std::string>();
    else n.elementToken = j.value("elementToken", std::string());
    if (j.contains("relationType")) n.propertyName = j["relationType"].get<std::string>();
    if (j.contains("function")) n.mapFunction = OntoMath::Piecewise::fromJson(j["function"]);
    if (j.contains("bindings")) n.bindings = mathBindingsFromJson(j["bindings"]);
    // Separate envelope: old readers cannot execute these writes unguarded.
    // For grouped Sequences the existing name payload names the read scope.
    if (j.contains("validatedTogether")) {
        const auto& group=j.at("validatedTogether");
        if (n.kind!=Kind::Sequence || j.contains("bindTogether") || j.contains("afterWrite") ||
            j.contains("children") || j.contains("propertyName") || !group.is_object() ||
            !group.contains("scope") || !group["scope"].is_string() || group["scope"].get<std::string>().empty() ||
            !group.contains("writes") || !group["writes"].is_array() || group["writes"].empty())
            throw std::invalid_argument("validatedTogether requires a named scope and exclusive writes");
        n.bindTogether=true;
        n.propertyName=group["scope"].get<std::string>();
        for (const auto& c:group["writes"]) n.children.push_back(fromJson(c));
    } else if (j.contains("bindTogether")) {
        if (n.kind != Kind::Sequence || j.contains("children") || j.contains("afterWrite") ||
            !j["bindTogether"].is_array() || j["bindTogether"].empty())
            throw std::invalid_argument("bindTogether requires an exclusive nonempty Sequence");
        n.bindTogether = true;
        for (const auto& c : j["bindTogether"]) n.children.push_back(fromJson(c));
    } else if (j.contains("afterWrite")) {
        if (n.kind != Kind::Sequence || j.contains("children") || !j["afterWrite"].is_array())
            throw std::invalid_argument("afterWrite requires a Sequence with only the guarded pair");
        n.afterWrite = true;
        for (const auto& c : j["afterWrite"]) {
            if (!c.is_object() || !c.contains("kind"))
                throw std::invalid_argument("afterWrite requires explicit action kinds");
            n.children.push_back(fromJson(c));
        }
    } else if (j.contains("children")) {
        for (const auto& c : j["children"]) n.children.push_back(fromJson(c));
    }
    return n;
}

namespace {
// Related is existential. A single-source Map needs a unique bound endpoint.
// Keep the candidate scope and currency check together. In particular a loaded
// Zone's own Formation may be absent from the active Relation set.
template<class Edges, class Current>
typename Edges::value_type soleOutgoingEdge(Singular& subject, const std::string& role,
                               const Edges& edges, Current current) {
    typename Edges::value_type selected = nullptr;
    for (const auto& edge : edges) {
        if (!edge || !edge->directed || edge->type != role) continue;
        if (edge->a() ? edge->a() != &subject : edge->aId() != subject.getIdentifier()) continue;
        if (!current(*edge)) continue;
        if (selected || !edge->a() || !edge->b()) return nullptr;
        selected = edge;
    }
    return selected;
}

Zone* observationZone(Singular& subject, const std::string& role) {
    auto& world = Universe::instance();
    const auto* edge = soleOutgoingEdge(subject, role, world.relations(),
        [&](const Relation& r) { return world.isRelationCurrent(r); });
    if (!edge) return nullptr;
    const auto* selected=edge->b();

    // A loaded original may be outside the current presentation. Check
    // identity against both sets without choosing by focus or load order.
    const auto name = selected->getIdentifier();
    if (name.empty()) return nullptr;
    Zone* found = nullptr;
    const auto admit = [&](Zone* z) {
        if (!z || z->getIdentifier() != name) return true;
        if (z != selected) return false;
        found = z;
        return true;
    };
    for (auto* z : world.zones()) if (!admit(z)) return nullptr;
    if (auto* manager = ZoneManager::live()) {
        for (const auto& z : manager->zones()) if (!admit(z.get())) return nullptr;
    }
    return found;
}

// @viaZone(workshop-role).via.original-role.property. Only the selected
// Formation supplies the second role. Pending edges can prevent a proof of
// uniqueness but cannot supply a live endpoint. Never enter or activate it.
std::shared_ptr<Relation> observationMemberEdge(Zone& zone, const std::string& role) {
    const auto& formation = zone.formation();
    const auto& graph = formation.relations();
    for (const auto& pending : formation.getPendingRelations()) {
        if (pending && pending->directed && pending->type == role &&
            (pending->a() ? pending->a() == &zone : pending->aId() == zone.getIdentifier()))
            return nullptr;
    }
    // Direct bind() can move an endpoint without changing the manager's index.
    auto edge = soleOutgoingEdge(zone, role, graph.getAll(),
        [&](const Relation& r) { return graph.isCurrent(r); });
    auto* member = edge ? edge->b() : nullptr;
    if (!member || member == &zone || !formation.hasMember(member) ||
        Universe::instance().isUnmade(member)) return nullptr;
    // A saved endpoint name must still identify this one Formation member.
    const auto name = member->getIdentifier();
    if (name.empty()) return nullptr;
    for (auto* other : formation.getMembers())
        if (other && other != member && other->getIdentifier() == name) return nullptr;
    return edge;
}

Singular* observationMember(Zone& zone,const std::string& role) {
    auto edge=observationMemberEdge(zone,role);
    return edge ? edge->b() : nullptr;
}

std::shared_ptr<Formation> retainedFormation(const Zone& zone,const std::string& name) {
    std::shared_ptr<Formation> found;
    for (const auto& item:zone.storedSingulars()) {
        if (!item || item->getIdentifier()!=name) continue;
        if (found || !(found=std::dynamic_pointer_cast<Formation>(item))) return {};
    }
    return found;
}

bool parseObservationRole(const std::string& token, std::string_view prefix, std::string& role) {
    if (token.rfind(prefix, 0) != 0 || token.size() <= prefix.size() + 1 ||
        token.back() != ')' || token.find_first_of("()", prefix.size()) != token.size() - 1)
        return false;
    role = token.substr(prefix.size(), token.size() - prefix.size() - 1);
    return true;
}
} // namespace

std::function<bool()> watchRoleMembership(MembershipWatch& watch,
        std::shared_ptr<Zone> origin,const std::string& role,
        std::shared_ptr<Zone> holder,const std::string& formationName) {
    auto refuse=[] { return false; };
    if (!origin || !holder || role.empty() || formationName.empty()) return refuse;
    auto edge=observationMemberEdge(*origin,role);
    auto group=retainedFormation(*holder,formationName);
    if (!edge || !group || !group->hasMember(edge->b())) return refuse;

    // Formation entries are borrowed. Pin the resolved participant through
    // its actual owner, never through an identifier lookup in the other Zone.
    std::shared_ptr<Singular> member;
    for (const auto& obj:origin->getOwnedObjects()) if (obj.get()==edge->b()) member=obj;
    for (const auto& obj:origin->storedSingulars()) if (obj.get()==edge->b()) member=obj;
    if (!member) return refuse;
    watch.requirePresent(*group,member.get(),true);
    return [origin,holder,role,formationName,group,member,name=member->getIdentifier(),
            original=std::weak_ptr<Relation>(edge)] {
        auto live=original.lock();
        return live && live->b()==member.get() && member->getIdentifier()==name &&
               observationMemberEdge(*origin,role)==live &&
               retainedFormation(*holder,formationName)==group && group->hasMember(member.get());
    };
}

// Temporary typed codec driver. A field can travel as authored JSON text
// until a Law requests its mathematical value. No shared scratch channel,
// hidden decoded cache, or name-based choice of which fields to archive.
static bool fieldCodec(const std::string& op) {
    return op=="fieldToJson" || op=="fieldFromJson" || op=="fieldToArchive" || op=="fieldFromArchive";
}

static bool convertField(const std::string& op,const PropertyValue& source,PropertyValue& out) {
    auto field=[](const PropertyValue& v) {
        using Scalar=std::shared_ptr<OntoMath::ScalarField>;
        using Vector=std::shared_ptr<OntoMath::VectorField>;
        return (std::holds_alternative<Scalar>(v) && std::get<Scalar>(v)) ||
               (std::holds_alternative<Vector>(v) && std::get<Vector>(v));
    };
    try {
        if ((op=="fieldToJson" || op=="fieldToArchive") && field(source)) {
            out=propertyValueToJson(source).dump();
            return true;
        }
        if (!std::holds_alternative<std::string>(source)) return false;
        const auto& input=std::get<std::string>(source);
        std::string fetched;
        if (op=="fieldFromArchive") {
            if (!SaveSystem::readFieldSnapshot(input,fetched)) return false;
        } else if (op!="fieldFromJson") return false;
        const auto& text=op=="fieldFromArchive"?fetched:input;
        const auto record=nlohmann::json::parse(text);
        const auto tag=record.value("t","");
        if (tag!="scalar_field" && tag!="vector_field") return false;
        out=propertyValueFromJson(record);
        // The legacy loader accepts incomplete records by supplying defaults.
        // Refuse lossy restorations and ambiguous duplicate keys here.
        return field(out) && propertyValueToJson(out).dump()==text;
    } catch (const nlohmann::json::exception&) {
        return false;
    } catch (const std::invalid_argument&) {
        return false;
    }
}

// Device-driver pilot. The author supplies each Map. Plain dynamic slots
// and the explicitly checked Object copies below publish only after admission.
// Replace the native allowlist with per-registration prepare/commit guarantees
// before admitting other setters. No rollback for exceptions or process loss.
// Local staging below is ephemeral execution state, never a second policy.
static ECA::ActionExecutor compileTogether(const std::vector<ActionNode>& children,const std::string& scope) {
    using Result = PropertyPath::PathResult;
    using Mode = CellOwnershipMode;
    struct Transfer { PropertyPath from, to; BindingMode mode; std::string codec; };
    bool converts=false, rebinds=false, observes=false;
    std::vector<Transfer> transfers;
    for (const auto& child : children) {
        if (child.kind==ActionNode::Kind::CodecTransform && child.propertyName=="copyOrientation" &&
            !child.input.empty() && !child.path.empty() && child.children.empty()) {
            transfers.push_back({child.input,child.path,BindingMode::CopyValue,child.propertyName});
            continue;
        }
        if (child.kind==ActionNode::Kind::CodecTransform && fieldCodec(child.propertyName) &&
            !child.input.empty() && !child.path.empty() && child.children.empty()) {
            transfers.push_back({child.input,child.path,BindingMode::CopyValue,child.propertyName});
            converts=true;
            continue;
        }
        if (child.kind!=ActionNode::Kind::Map || child.bindings.size()!=1 ||
            !child.bindings.count("_cell_src") || !child.children.empty() || child.path.empty())
            break;
        const auto& source=child.bindings.at("_cell_src");
        if (source.path.empty() || source.path.segments.front().rfind("@viaZone(",0)==0 ||
            (source.mode!=BindingMode::ShareCell && source.mode!=BindingMode::CopyValue &&
             source.mode!=BindingMode::ObserveWeak)) break;
        rebinds |= source.mode!=BindingMode::CopyValue;
        observes |= source.mode==BindingMode::ObserveWeak;
        transfers.push_back({source.path,child.path,source.mode,{}});
    }
    if (transfers.empty() || transfers.size()!=children.size() || (converts && rebinds) ||
        (!scope.empty() && converts))
        return [](const ECA::Event&, Singular&) {
            emitEffect("Sequence",false,"bindTogether requires whole-slot Maps or field codecs with scalar copies");
        };
    return [transfers=std::move(transfers),converts,rebinds,observes,scope](const ECA::Event& event, Singular& subject) {
        using Id = Earthcall::StringId;
        struct Endpoint { Singular* owner; Id id; CellId cell; Property* bridge; GroupedBinding binding; };
        struct Move { Endpoint src, dst; BindingMode mode; PropertyValue copy; Property* transform=nullptr; };
        // Filters can rebind earlier slots even outside a validated read set.
        // Watch detach/reattach without keeping a weak referent alive.
        std::optional<BindingWatch> watch;
        if (observes) watch.emplace();
        std::vector<Move> plan;
        plan.reserve(transfers.size());
        auto& table=PropertyCellTable::instance();
        auto& policy=TransferPolicy::instance();
        const auto revision=policy.accessPolicyRevision();
        auto inspect=[&](const PropertyPath& path, AccessOp op, Endpoint& out, bool matrix=false, bool weakDestination=false) {
            std::size_t start=0;
            if (path.segments.empty() || path.segments.front()=="@event" ||
                isTimePath(path) || isWorldReadingPath(path)) return Result::Unsupported;
            auto* root=resolveLawRoot(subject,path,start);
            if (!root) return Result::NoSuchProperty;
            const auto slot=path.resolve(*root,start);
            auto* owner=slot.owner;
            const auto id=slot.rootPropertyId;
            if (!owner || !id.isValid() || !slot.trailingComponent.empty() ||
                slot.structuredSource || slot.structuredProperty || slot.containerProperty ||
                !slot.containerPins.empty()) return Result::Unsupported;
            const auto name=Earthcall::StringInterner::resolve(id);
            Property* bridge=nullptr;
            if (!owner->isPlainDynamicSlot(id)) {
                // Temporary native copy driver. Only exact Object registrations
                // with checked, synchronous setters qualify. Never admit an
                // arbitrary callback, subclass, cell alias or nested component.
                if (rebinds || converts || slot.cellId.valid() || !slot.prop || slot.dynamicSlot ||
                    typeid(*owner)!=typeid(Object) || owner->findProperty(id)!=slot.prop ||
                    (matrix ? name!="transform" : (name!="field.expr" && name!="field.extent" && name!="rotation" && name!="color")))
                    return Result::Unsupported;
                bridge=slot.prop;
            } else if (name!=path.segments.back()) {
                // A registered dynamic name can itself contain dots. Admit
                // only the complete remaining path on this resolved root,
                // never a suffix reached through a projected component.
                const auto& joined=path.joinedIds();
                if (owner!=root || start>=joined.size() || joined[start].empty() ||
                    joined[start].back()!=id) return Result::Unsupported;
            }
            // An observer can be redirected, never written through or used
            // as an owning source. Do not silently demote an existing owner.
            if (slot.cellId.valid() && slot.cellMode!=(weakDestination?Mode::Weak:Mode::Shared))
                return Result::Unsupported;
            const auto* cell=slot.cellId.valid()?table.getCell(slot.cellId):nullptr;
            if (slot.cellId.valid() && (!cell || !cell->strongCount || cell->isUniqueLocked))
                return Result::ExpiredCell;
            if (op==AccessOp::Write && slot.prop && !slot.prop->isStructurallyWritable())
                return Result::ReadOnly;
            auto ctx=TransferPolicy::currentContext(op);
            ctx.actor=&subject;
            if (auto* law=dynamic_cast<const Law*>(event.object)) ctx.authorizingLaw=law;
            const auto binding=GroupedBinding::capture(*owner,id);
            if (!policy.checkAccess(*root,slot,cell,ctx)) return Result::AccessDenied;
            if ((observes || !scope.empty()) && !binding.matches(*owner,id)) return Result::ExpiredCell;
            out={owner,id,slot.cellId,bridge,binding};
            return Result::Ok;
        };
        auto same=[](const Endpoint& a,const Endpoint& b) {
            return a.owner==b.owner && a.id==b.id;
        };
        for (const auto& t:transfers) {
            Move m{};
            m.mode=t.mode;
            const bool weak=t.mode==BindingMode::ObserveWeak;
            const auto access=weak?AccessOp::BorrowWeak:
                (t.mode==BindingMode::ShareCell?AccessOp::Share:AccessOp::Read);
            auto result=inspect(t.from,access,m.src);
            if (result==Result::Ok) result=inspect(t.to,AccessOp::Write,m.dst,false,weak);
            if (result!=Result::Ok) {
                emitResult(subject,"bindTogether",result,t.to);
                return;
            }
            // Rebinding requires stable sources. A codec group only writes
            // values, so shifts can use the same slots as inputs and outputs.
            // Each destination (including shared aliases) still has one writer.
            bool overlap=same(m.src,m.dst);
            for (const auto& old:plan) {
                overlap |= same(old.dst,m.dst);
                if (converts) overlap |= m.dst.cell.valid() && old.dst.cell==m.dst.cell;
                else overlap |= same(old.src,m.dst) || same(old.dst,m.src);
            }
            if (!scope.empty()) {
                // In-place writes through two names for the same cell are
                // still two writers. Disallow input/output aliasing as well.
                auto aliases=[](const Endpoint& a,const Endpoint& b) {
                    return a.cell.valid() && a.cell==b.cell;
                };
                overlap |= aliases(m.src,m.dst) && m.mode==BindingMode::CopyValue;
                for (const auto& old:plan) {
                    overlap |= aliases(old.dst,m.dst) || aliases(old.src,m.dst) || aliases(old.dst,m.src);
                }
            }
            if (t.codec=="copyOrientation") {
                // Euler readback and composition use different conventions.
                // Keep rotation as the authored access and overlap key. Also
                // admit every underlying transform access before reading it.
                if (overlap || !m.src.bridge || !m.dst.bridge ||
                    m.src.bridge->name()!="rotation" || m.dst.bridge->name()!="rotation") {
                    emitResult(subject,"bindTogether",Result::Unsupported,t.to);
                    return;
                }
                auto matrixSlot=[&](const PropertyPath& path,const Endpoint& end,AccessOp op,Endpoint& out) {
                    auto text=path.toString();
                    constexpr std::string_view leaf="rotation";
                    if (text.size()<leaf.size() || text.compare(text.size()-leaf.size(),leaf.size(),leaf)!=0)
                        return Result::Unsupported;
                    text.replace(text.size()-leaf.size(),leaf.size(),"transform");
                    auto status=inspect(PropertyPath::parse(text),op,out,true);
                    if (status!=Result::Ok) return status;
                    return out.owner==end.owner && out.bridge ? Result::Ok : Result::Unsupported;
                };
                Endpoint source{}, target{}, writable{};
                result=matrixSlot(t.from,m.src,AccessOp::Read,source);
                if (result==Result::Ok) result=matrixSlot(t.to,m.dst,AccessOp::Read,target);
                if (result==Result::Ok) result=matrixSlot(t.to,m.dst,AccessOp::Write,writable);
                if (result!=Result::Ok || target.bridge!=writable.bridge) {
                    emitResult(subject,"bindTogether",result==Result::Ok?Result::Unsupported:result,t.to);
                    return;
                }
                using OntoMath::MatrixValue;
                const auto from=MatrixValue::fromGlmMat4(std::get<glm::mat4>(source.bridge->value()));
                const auto to=MatrixValue::fromGlmMat4(std::get<glm::mat4>(target.bridge->value()));
                // Only ordinary, non-degenerate right-handed TRS. Do not
                // silently treat a shear or reflection as an orientation.
                auto proper=[](const MatrixValue& v) {
                    const auto b=OntoMath::affineExtractRotationBasis(v);
                    if (!b || v.at(3,3)!=1.0) return false;
                    for (int i=0;i<3;++i) {
                        if (v.at(3,i)!=0.0) return false;
                        for (int j=0;j<i;++j) {
                            double dot=0;
                            for (int k=0;k<3;++k) dot+=b->at(k,i)*b->at(k,j);
                            if (std::abs(dot)>1e-5) return false;
                        }
                    }
                    const auto matrix=b->toGlmMat4();
                    return matrix && glm::determinant(glm::mat3(*matrix))>0.0f;
                };
                if (!proper(from) || !proper(to)) {
                    emitResult(subject,"bindTogether",Result::TypeMismatch,t.to);
                    return;
                }
                const auto identity=OntoMath::matrixIdentity(4);
                const auto projected=identity ? OntoMath::affineSelectTRS(from,to,*identity,false,true,false)
                                              : std::nullopt;
                const auto matrix=projected ? projected->toGlmMat4() : std::nullopt;
                if (!matrix) {
                    emitResult(subject,"bindTogether",Result::TypeMismatch,t.to);
                    return;
                }
                m.transform=writable.bridge;
                m.copy=*matrix;
                plan.push_back(std::move(m));
                continue;
            }
            if (m.src.bridge || m.dst.bridge) {
                // Copy between homologous native slots only. Keep expressions
                // ahead of extents so a fresh destination has a field to edit.
                if (overlap || !m.src.bridge || !m.dst.bridge || m.src.id!=m.dst.id) {
                    emitResult(subject,"bindTogether",Result::Unsupported,t.to);
                    return;
                }
                m.copy=m.src.bridge->value();
                const auto& name=m.src.bridge->name();
                bool valid=false;
                if (name=="field.expr") {
                    const auto* expr=std::get_if<std::string>(&m.copy);
                    valid=expr && !geom::makeImplicit(*expr).rpn.empty();
                } else if (const auto* v=std::get_if<glm::vec3>(&m.copy)) {
                    valid=std::isfinite(v->x) && std::isfinite(v->y) && std::isfinite(v->z);
                    if (name=="field.extent") {
                        bool initialized=dynamic_cast<Object*>(m.dst.owner)->hasField();
                        for (const auto& prev:plan)
                            initialized |= prev.dst.owner==m.dst.owner && prev.dst.bridge &&
                                           prev.dst.bridge->name()=="field.expr";
                        valid &= initialized;
                    }
                }
                if (!valid) {
                    emitResult(subject,"bindTogether",Result::TypeMismatch,t.to);
                    return;
                }
                plan.push_back(std::move(m));
                continue;
            }
            const auto* src=m.src.owner->getDynamicPropertyPtr(m.src.id);
            const auto* dst=static_cast<const Singular&>(*m.dst.owner).getDynamicPropertyPtr(m.dst.id);
            if (overlap || !src || !dst) {
                emitResult(subject,"bindTogether",Result::Unsupported,t.to);
                return;
            }
            if (!t.codec.empty()) {
                if (!convertField(t.codec,*src,m.copy) || m.copy.index()!=dst->index()) {
                    emitResult(subject,"bindTogether",Result::TypeMismatch,t.to);
                    return;
                }
            } else {
                if (src->index()!=dst->index() ||
                    (t.mode==BindingMode::CopyValue && ((!converts && scope.empty() && m.dst.cell.valid()) ||
                        !(std::holds_alternative<std::string>(*src) || std::holds_alternative<double>(*src) ||
                          std::holds_alternative<int>(*src) || std::holds_alternative<bool>(*src))))) {
                    emitResult(subject,"bindTogether",Result::Unsupported,t.to);
                    return;
                }
                if (t.mode==BindingMode::CopyValue) m.copy=*src;
            }
            plan.push_back(std::move(m));
        }
        if (revision!=policy.accessPolicyRevision()) {
            emitEffect("bindTogether",false,"access rules changed while resolving");
            return;
        }
        // No archive writes during admission. No slot changes before
        // publication and readback. An interrupted group may leave an
        // unreferenced immutable payload, never a partially written key.
        for (size_t i=0;i<plan.size();++i) {
            if (transfers[i].codec!="fieldToArchive") continue;
            std::string key;
            if (!SaveSystem::publishFieldSnapshot(std::get<std::string>(plan[i].copy),key)) {
                emitEffect("bindTogether",false,"field snapshot publication refused");
                return;
            }
            plan[i].copy=std::move(key);
        }
        if (!scope.empty() && !GroupedReadSet::consume(scope,subject)) {
            emitEffect("bindTogether",false,"missing or stale grouped read set");
            return;
        }
        if (observes || !scope.empty()) {
            // Later policy filters can rebind either end of an earlier move.
            // No slot may be changed until every admitted endpoint survives.
            auto stable=[](const Endpoint& e) {
                return e.binding.matches(*e.owner,e.id) &&
                       (e.bridge || e.owner->isPlainDynamicSlot(e.id));
            };
            for (const auto& m:plan) {
                if (!stable(m.src) || !stable(m.dst)) {
                    emitEffect("bindTogether",false,"stale grouped binding");
                    return;
                }
                if (observes) {
                    const auto* src=static_cast<const Singular&>(*m.src.owner).getDynamicPropertyPtr(m.src.id);
                    const auto* dst=static_cast<const Singular&>(*m.dst.owner).getDynamicPropertyPtr(m.dst.id);
                    if (!src || !dst || src->index()!=dst->index() ||
                        (m.mode==BindingMode::CopyValue && !(*src==m.copy))) {
                        emitEffect("bindTogether",false,"changed observation group input");
                        return;
                    }
                }
            }
        }
        // Single-threaded Law tick. No further path evaluation or Property notifications
        // until every slot has landed. Re-read IDs for repeated sources.
        for (auto& m:plan) {
            if (m.dst.bridge) {
                if (!(m.transform ? m.transform : m.dst.bridge)->setValue(m.copy))
                    throw std::logic_error("bindTogether native setter violated preparation");
                continue;
            }
            if (m.mode==BindingMode::CopyValue) {
                *m.dst.owner->getDynamicPropertyPtr(m.dst.id)=std::move(m.copy);
                continue;
            }
            auto& s=m.src;
            s.cell=s.owner->getPropertyCell(s.id);
            if (!s.cell.valid()) {
                s.cell=table.allocateCell(*s.owner->getDynamicPropertyPtr(s.id),Mode::Shared,s.owner,s.id);
                if (!s.owner->bindPropertyCell(s.id,s.cell,Mode::Shared))
                    throw std::logic_error("bindTogether lost a newly allocated source");
            }
            const auto mode=m.mode==BindingMode::ObserveWeak?Mode::Weak:Mode::Shared;
            if (!m.dst.owner->bindPropertyCell(m.dst.id,s.cell,mode))
                throw std::logic_error("bindTogether lost a checked cell");
        }
        for (const auto& m:plan) {
            if (m.transform) Singular::notifyPropertyChanged(m.dst.owner,"transform");
            if (m.mode==BindingMode::ObserveWeak)
                Singular::notifyPropertyChanged(m.dst.owner,Earthcall::StringInterner::resolve(m.dst.id));
            else if (m.mode==BindingMode::ShareCell) table.notifyMutation(m.src.cell);
            else if (m.dst.cell.valid()) table.notifyMutation(m.dst.cell);
            else Singular::notifyPropertyChanged(m.dst.owner,Earthcall::StringInterner::resolve(m.dst.id));
        }
        emitEffect("bindTogether",true);
    };
}

ECA::ActionExecutor ActionNode::compile() const {
    if (bindTogether) {
        if (kind==Kind::Sequence && !afterWrite) return compileTogether(children,propertyName);
        return [](const ECA::Event&, Singular&) { emitEffect("Sequence",false,"invalid bindTogether"); };
    }
    if (afterWrite) {
        // Enable only operations with a single, observable write outcome.
        // The author chooses the event and its participants. No inference
        // from final values, other children, or a Law reaching its actions.
        // A grouped write also reports exactly one outcome. Its author can
        // make a subsequent ordinary sequence conditional on that outcome.
        const bool continuation=kind==Kind::Sequence && children.size()==2 &&
            children[0].kind==Kind::Sequence && children[0].bindTogether &&
            children[1].kind==Kind::Sequence && !children[1].bindTogether && !children[1].afterWrite;
        if (!continuation && (kind != Kind::Sequence || children.size() != 2 ||
            children[1].kind != Kind::Publish || children[1].eventType.empty() ||
            children[0].path.empty() || !children[0].children.empty() || !children[1].children.empty() ||
            !(children[0].kind == Kind::Set ||
              (children[0].kind == Kind::Map && children[0].bindings.size() == 1 &&
               children[0].bindings.begin()->second.mode == BindingMode::ObserveWeak)))) {
            return [](const ECA::Event&, Singular&) {
                emitEffect("Sequence", false, "afterWrite expects Set/weak Map then Publish, or bindTogether then Sequence");
            };
        }
        return [write=children[0].compile(), publish=children[1].compile()]
               (const ECA::Event& e, Singular& target) {
            // A nested Law has its own TraceScope. Even direct execution
            // without a Law must observe just this invocation's outcome.
            std::optional<TraceScope> standalone;
            if (!activeTrace()) standalone.emplace();
            auto& nodes = activeTrace()->nodes;
            const auto before = nodes.size();
            write(e, target);
            if (nodes.size() != before + 1 || !nodes[before].wrote) return;
            publish(e, target);
            Core::EventBus::instance().publish(ExecutedEvent{"Sequence", &target, std::time(nullptr)});
        };
    }
    switch (kind) {
        case Kind::Set: {
            const PropertyPath::CompiledPath p = path.compile();
            const PropertyValue v = operand;
            return [p, v](const ECA::Event&, Singular& target) { 
                auto res = lawSetValue(target, p, v);
                emitResult(target, "Set", res, p.path);
            };
        }
        case Kind::Add:
        case Kind::Scale:
        case Kind::Lerp: {
            const PropertyPath::CompiledPath p = path.compile();
            const PropertyValue rhs = operand;
            const double f = factor;
            const Kind k = kind;
            return [p, rhs, f, k](const ECA::Event&, Singular& target) {
                PropertyValue current;
                if (!lawGetValue(target, p, current)) return;
                
                PropertyValue result = current;
                double a_num = 0.0, b_num = 0.0;
                bool isNum = propertyValueToNumber(current, a_num) && propertyValueToNumber(rhs, b_num);
                
                if (isNum) {
                    double r = a_num;
                    if (k == Kind::Add) r = a_num + b_num;
                    else if (k == Kind::Scale) r = a_num * b_num;
                    else r = a_num + (b_num - a_num) * f;
                    result = PropertyValue(r);
                } else if (std::holds_alternative<glm::vec3>(current)) {
                    glm::vec3 a = std::get<glm::vec3>(current);
                    if (std::holds_alternative<glm::vec3>(rhs)) {
                        glm::vec3 b = std::get<glm::vec3>(rhs);
                        if (k == Kind::Add) result = PropertyValue(a + b);
                        else if (k == Kind::Scale) result = PropertyValue(a * b);
                        else result = PropertyValue(a + (b - a) * static_cast<float>(f));
                    } else if (propertyValueToNumber(rhs, b_num)) {
                        float b = static_cast<float>(b_num);
                        if (k == Kind::Add) result = PropertyValue(a + glm::vec3(b));
                        else if (k == Kind::Scale) result = PropertyValue(a * b);
                        else result = PropertyValue(a + (glm::vec3(b) - a) * static_cast<float>(f));
                    } else return;
                } else {
                    return;
                }
                
                auto res = lawSetValue(target, p, result);
                emitResult(target, kindName(k), res, p.path);
            };
        }
        case Kind::Drive: {
            const PropertyPath::CompiledPath p = path.compile();
            const PropertyPath::CompiledPath in = input.compile();
            const CurveModel c = curve;
            return [p, in, c](const ECA::Event& event, Singular& target) {
                double x = 0.0;
                if (in.path.empty()) {
                    // No authored input: the world clock is the domain
                    // (falling back to the event's coarse moment when no
                    // engine has set the clock).
                    x = Universe::instance().hasClock()
                            ? Universe::instance().now()
                            : event.asSeconds();
                } else {
                    PropertyValue v;
                    if (!lawGetValue(target, in, v) || !propertyValueToNumber(v, x)) return;
                }
                auto res = lawSetValue(target, p, PropertyValue(c.evaluate(x)));
                emitResult(target, "Drive", res, p.path);
            };
        }
        case Kind::Sequence:
        case Kind::Parallel: {
            std::vector<ECA::ActionExecutor> compiled;
            compiled.reserve(children.size());
            for (const auto& c : children) compiled.push_back(c.compile());
            return [compiled, k=kind](const ECA::Event& e, Singular& target) {
                // A composite does not report for itself: its children each
                // record their own outcome, and the trace already says
                // whether anything landed. Claiming success here on top of
                // three failed children is exactly the lie we removed.
                const std::size_t before =
                    ActionNode::activeTrace() ? ActionNode::activeTrace()->nodes.size() : 0;
                for (const auto& run : compiled) {
                    if (run) run(e, target);
                }
                bool anyChildWrote = false;
                if (auto* trace = ActionNode::activeTrace()) {
                    for (std::size_t i = before; i < trace->nodes.size(); ++i) {
                        if (trace->nodes[i].wrote) { anyChildWrote = true; break; }
                    }
                } else {
                    anyChildWrote = !compiled.empty();
                }
                if (anyChildWrote) {
                    Core::EventBus::instance().publish(ActionNode::ExecutedEvent{kindName(k), &target, std::time(nullptr)});
                }
            };
        }
        case Kind::Spawn: {
            const std::string id = conceptId;
            const PropertyPath pPath = spawnParentPath;
            const PropertyPath placementPath = spawnPlacementPath;
            const PropertyPath shapeKindPath = spawnShapeKindPath;
            const PropertyPath colorPath = spawnColorPath;
            std::vector<ECA::ActionExecutor> compiledChildren;
            compiledChildren.reserve(children.size());
            for (const auto& c : children) compiledChildren.push_back(c.compile());

            return [id, pPath, placementPath, shapeKindPath, colorPath,
                    compiledChildren](const ECA::Event& event, Singular& target) {
                Zone* world = resolveZone(target);
                auto concept = ConceptRegistry::instance().find(id);
                if (!world) {
                    emitEffect("Spawn", false, "no Zone to be born into");
                    return;
                }
                if (!concept) {
                    emitEffect("Spawn", false, "no such concept: " + id);
                    return;
                }

                std::vector<Object*> sources;
                glm::mat4 placement(1.0f);
                if (event.subject) {
                    if (auto* subjectObj = dynamic_cast<Object*>(event.subject)) {
                        sources.push_back(subjectObj);
                    }
                    bool placementSet = false;
                    if (!placementPath.empty()) {
                        PropertyValue pv;
                        if (lawGetValue(*event.subject, placementPath, pv)) {
                            if (std::holds_alternative<glm::mat4>(pv)) {
                                placement = std::get<glm::mat4>(pv);
                                placementSet = true;
                            } else if (std::holds_alternative<glm::vec3>(pv)) {
                                const auto authored = OntoMath::affineTranslation(std::get<glm::vec3>(pv));
                                const auto lowered = authored ? authored->toGlmMat4() : std::nullopt;
                                if (lowered) {
                                    placement = *lowered;
                                    placementSet = true;
                                }
                            }
                        }
                        // An authored placement that fails to read must ABORT
                        // the spawn, never guess a fallback: a silent fallback
                        // to the subject's own position is what stacked cubes
                        // into the sky. Refusing is loud; guessing is not.
                        if (!placementSet) {
                            emitEffect("Spawn", false,
                                       "placement path unreadable: " + placementPath.toString());
                            return;
                        }
                    } else if (auto* subjectObj = dynamic_cast<Object*>(event.subject)) {
                        const auto authored = OntoMath::affineTranslation(subjectObj->getPosition());
                        const auto lowered = authored ? authored->toGlmMat4() : std::nullopt;
                        if (!lowered) {
                            emitEffect("Spawn", false, "OntoMath refused subject placement");
                            return;
                        }
                        placement = *lowered;
                    } else {
                        PropertyValue posVal;
                        if (lawGetValue(*event.subject, PropertyPath::parse("position"), posVal) &&
                            std::holds_alternative<glm::vec3>(posVal)) {
                            const auto authored = OntoMath::affineTranslation(std::get<glm::vec3>(posVal));
                            const auto lowered = authored ? authored->toGlmMat4() : std::nullopt;
                            if (!lowered) {
                                emitEffect("Spawn", false, "OntoMath refused position placement");
                                return;
                            }
                            placement = *lowered;
                        }
                    }
                }
                auto newborns = concept->instantiate(
                    placement, sources.empty() ? nullptr : &sources);
                
                Object* parent = nullptr;
                if (!pPath.empty() && event.subject) {
                    PropertyValue pv;
                    if (lawGetValue(*event.subject, pPath, pv)) {
                        if (std::holds_alternative<std::string>(pv)) {
                            std::string parentId = std::get<std::string>(pv);
                            for (const auto& obj : world->getOwnedObjects()) {
                                if (obj && obj->getIdentifier() == parentId) {
                                    parent = obj.get();
                                    break;
                                }
                            }
                        }
                    }
                }

                for (auto& newborn : newborns) {
                    // Before the children run, so an authored child action can
                    // still override the live selection deliberately.
                    applySpawnOverrides(*newborn, event.subject, shapeKindPath, colorPath);
                    for (const auto& run : compiledChildren) {
                        if (run) run(event, *newborn);
                    }
                    Object* born = newborn.get();
                    if (parent) {
                        // Cast to BodyPart since only BodyParts can have sub-objects currently
                        if (auto* bp = dynamic_cast<BodyPart*>(parent)) {
                            bp->addSubObject(std::move(newborn));
                        } else {
                            world->addObject(std::move(newborn));
                        }
                    } else {
                        world->addObject(std::move(newborn));
                    }
                    // A birth is a birth. Create announces "object-created"
                    // and Spawn did not, which meant a spawned being got no
                    // property-state facts asserted for it and was invisible
                    // to every WhileTrue law taking the Rete fast path — the
                    // emitter existed and nothing continuous could ever see
                    // it. Published AFTER ownership transfers, so no listener
                    // sees a being the world does not yet hold.
                    Core::EventBus::instance().publish(
                        ECA::Event{"object-created", born, event.subject, std::time(nullptr)});
                }
                if (newborns.empty()) {
                    emitEffect("Spawn", false, "concept instantiated nothing");
                    return;
                }
                emitEffect("Spawn", true);
                Core::EventBus::instance().publish(ActionNode::ExecutedEvent{"Spawn", &target, std::time(nullptr)});
            };
        }
        case Kind::PlayAudio: {
            // The three authored paths are READ, not merely captured. `path` is
            // where the frequency lives, `input` where the amplitude lives, and
            // both are ordinary PropertyPaths — so a pad sounds its own
            // `acoustic.frequency` and a button sounds `@state.studio.soundFreq`
            // with the same node, exactly as the law text reads.
            const PropertyPath::CompiledPath freqPath = path.compile();
            const PropertyPath::CompiledPath ampPath = input.compile();
            const std::string timbre = propertyName;

            return [freqPath, ampPath, timbre](const ECA::Event&, Singular& subject) {
                const AudioSink& sink = audioSink();
                if (!sink) {
                    emitEffect("PlayAudio", false, "no audio channel bound");
                    return;
                }

                // Undefined mathematics is not a sound. A law never fires on a
                // value it could not read, and it must not report that it did.
                PropertyValue fv, av;
                double frequency = 0.0, amplitude = 0.0;
                if (!lawGetValue(subject, freqPath, fv) ||
                    !propertyValueToNumber(fv, frequency)) {
                    emitEffect("PlayAudio", false,
                               "frequency '" + freqPath.path.toString() + "' does not read");
                    return;
                }
                if (!lawGetValue(subject, ampPath, av) ||
                    !propertyValueToNumber(av, amplitude)) {
                    emitEffect("PlayAudio", false,
                               "amplitude '" + ampPath.path.toString() + "' does not read");
                    return;
                }

                std::string sinkReason;
                if (!sink(subject, frequency, amplitude, timbre, sinkReason)) {
                    emitEffect("PlayAudio", false,
                               sinkReason.empty() ? "audio channel refused sound"
                                                  : sinkReason);
                    return;
                }

                // The event stays, now as a genuine past-tense record that a
                // being sounded — an edge other laws may condition on. It is no
                // longer the delivery mechanism.
                Core::EventBus::instance().publish(
                    ECA::Event{"audio-synthesized", &subject, nullptr, std::time(nullptr)}
                );
                emitEffect("PlayAudio", true);
            };
        }
        case Kind::FileRead: {
            const PropertyPath::CompiledPath sourcePath = input.compile();
            const PropertyPath::CompiledPath destPath = path.compile();
            const PropertyPath::CompiledPath chPath = PropertyPath::compile("@file-channel.file.path");
            const PropertyPath::CompiledPath chRead = PropertyPath::compile("@file-channel.file.read");
            const PropertyPath::CompiledPath chContent = PropertyPath::compile("@file-channel.file.content");
            return [sourcePath, destPath, chPath, chRead, chContent](const ECA::Event&, Singular& subject) {
                PropertyValue pvFile;
                if (lawGetValue(subject, sourcePath, pvFile)) {
                    lawSetValue(subject, chPath, pvFile);
                    lawSetValue(subject, chRead, PropertyValue(true));
                    PropertyValue content;
                    if (lawGetValue(subject, chContent, content)) {
                        lawSetValue(subject, destPath, content);
                    }
                }
            };
        }
        case Kind::FileWrite: {
            const PropertyPath::CompiledPath targetPathPath = path.compile();
            const PropertyPath::CompiledPath contentPath = input.compile();
            const PropertyPath::CompiledPath channelPath = PropertyPath::compile("@file-channel.file.path");
            const PropertyPath::CompiledPath channelContent = PropertyPath::compile("@file-channel.file.content");
            const PropertyPath::CompiledPath channelWrite = PropertyPath::compile("@file-channel.file.write");
            const PropertyPath::CompiledPath channelSuccess = PropertyPath::compile("@file-channel.file.lastOperationSuccess");
            const PropertyPath::CompiledPath channelError = PropertyPath::compile("@file-channel.file.lastError");
            return [targetPathPath, contentPath, channelPath, channelContent, channelWrite, channelSuccess, channelError](const ECA::Event&, Singular& subject) {
                PropertyValue pvFile, pvContent;
                if (!lawGetValue(subject, targetPathPath, pvFile)) {
                    emitEffect("FileWrite", false, "file path source does not read: " + targetPathPath.path.toString());
                    return;
                }
                if (!lawGetValue(subject, contentPath, pvContent)) {
                    emitEffect("FileWrite", false, "file content source does not read: " + contentPath.path.toString());
                    return;
                }

                const auto accepted = [](PropertyPath::PathResult result) {
                    return result == PropertyPath::PathResult::Ok ||
                           result == PropertyPath::PathResult::Unchanged;
                };

                const auto pathResult = lawSetValue(subject, channelPath, pvFile);
                if (!accepted(pathResult)) {
                    emitEffect("FileWrite", false,
                               "file path transfer refused: " +
                               std::string(ActionNode::reasonName(pathResult)));
                    return;
                }

                const auto contentResult = lawSetValue(subject, channelContent, pvContent);
                if (!accepted(contentResult)) {
                    emitEffect("FileWrite", false,
                               "file content serialization refused: " +
                               std::string(ActionNode::reasonName(contentResult)));
                    return;
                }

                const auto triggerResult = lawSetValue(
                    subject, channelWrite, PropertyValue(true));
                if (!accepted(triggerResult)) {
                    emitEffect("FileWrite", false,
                               "file write trigger refused: " +
                               std::string(ActionNode::reasonName(triggerResult)));
                    return;
                }

                PropertyValue succeeded;
                if (!lawGetValue(subject, channelSuccess, succeeded) ||
                    !std::holds_alternative<bool>(succeeded) ||
                    !std::get<bool>(succeeded)) {
                    PropertyValue lastError;
                    std::string note = "file channel reported write failure";
                    if (lawGetValue(subject, channelError, lastError)) {
                        if (const auto* message = std::get_if<std::string>(&lastError);
                            message && !message->empty()) {
                            note += ": " + *message;
                        }
                    }
                    emitEffect("FileWrite", false, note);
                    return;
                }

                emitEffect("FileWrite", true);
            };
        }
        case Kind::CodecTransform: {
            const std::string op = propertyName;
            const PropertyPath::CompiledPath sourcePath = input.compile();
            const PropertyPath::CompiledPath destPath = path.compile();
            if (fieldCodec(op) || op=="copyOrientation") return compileTogether({*this},{});
            const PropertyPath::CompiledPath codecInput = PropertyPath::compile("@codec.codec.input");
            const PropertyPath::CompiledPath codecOp = PropertyPath::compile("@codec.codec." + op);
            return [sourcePath, destPath, codecInput, codecOp](const ECA::Event&, Singular& subject) {
                PropertyValue cv;
                if (lawGetValue(subject, sourcePath, cv)) {
                    lawSetValue(subject, codecInput, cv);
                    PropertyValue result;
                    if (lawGetValue(subject, codecOp, result)) {
                        lawSetValue(subject, destPath, result);
                    }
                }
            };
        }
        case Kind::WritePixel: {
            const PropertyPath::CompiledPath facePath = pixelFacePath.compile();
            const PropertyPath::CompiledPath uPath = pixelUPath.compile();
            const PropertyPath::CompiledPath vPath = pixelVPath.compile();
            const PropertyPath::CompiledPath colorPath = pixelColorPath.compile();
            return [facePath, uPath, vPath, colorPath](const ECA::Event&,
                                                       Singular& subject) {
                const PixelWriteSink& sink = pixelWriteSink();
                if (!sink) {
                    emitEffect("WritePixel", false, "no screen pixel channel bound");
                    return;
                }

                PropertyValue faceValue, uValue, vValue, colorValue;
                double face = 0.0, u = 0.0, v = 0.0;
                if (!lawGetValue(subject, facePath, faceValue) ||
                    !propertyValueToNumber(faceValue, face)) {
                    emitEffect("WritePixel", false,
                               "face '" + facePath.path.toString() + "' does not read");
                    return;
                }
                if (!lawGetValue(subject, uPath, uValue) ||
                    !propertyValueToNumber(uValue, u)) {
                    emitEffect("WritePixel", false,
                               "u '" + uPath.path.toString() + "' does not read");
                    return;
                }
                if (!lawGetValue(subject, vPath, vValue) ||
                    !propertyValueToNumber(vValue, v)) {
                    emitEffect("WritePixel", false,
                               "v '" + vPath.path.toString() + "' does not read");
                    return;
                }
                if (!lawGetValue(subject, colorPath, colorValue) ||
                    !std::holds_alternative<glm::vec3>(colorValue)) {
                    emitEffect("WritePixel", false,
                               "color '" + colorPath.path.toString() + "' does not read a vec3");
                    return;
                }

                std::string reason;
                if (!sink(subject, static_cast<int>(face), u, v,
                          std::get<glm::vec3>(colorValue), reason)) {
                    emitEffect("WritePixel", false,
                               reason.empty() ? "screen pixel write refused" : reason);
                    return;
                }
                Core::EventBus::instance().publish(
                    ECA::Event{"surface-pixel-written", &subject, nullptr,
                               std::time(nullptr)});
                emitEffect("WritePixel", true);
            };
        }
        case Kind::ElevatePixels: {
            const std::string name = propertyName;
            const PropertyPath::CompiledPath facePath = pixelFacePath.compile();
            const OntoMath::Piecewise selector = mapFunction;
            return [name, facePath, selector](const ECA::Event&, Singular& subject) {
                const PixelPropertySink& sink = pixelPropertySink();
                if (!sink) {
                    emitEffect("ElevatePixels", false, "no screen property channel bound");
                    return;
                }
                if (name.empty()) {
                    emitEffect("ElevatePixels", false, "no property name authored");
                    return;
                }
                PropertyValue faceValue;
                double face = 0.0;
                if (!lawGetValue(subject, facePath, faceValue) ||
                    !propertyValueToNumber(faceValue, face)) {
                    emitEffect("ElevatePixels", false,
                               "face '" + facePath.path.toString() + "' does not read");
                    return;
                }
                std::string reason;
                if (!sink(subject, name, static_cast<int>(face), selector, reason)) {
                    emitEffect("ElevatePixels", false,
                               reason.empty() ? "pixel-property elevation refused" : reason);
                    return;
                }
                emitEffect("ElevatePixels", true);
            };
        }
        case Kind::AuthorZone: {
            const std::string zoneId = createType;
            const std::string kind = propertyName;
            const std::string ownerToken = elementToken;
            const std::string ownerKindHint = containerToken;
            return [zoneId, kind, ownerToken, ownerKindHint](
                       const ECA::Event&, Singular& subject) {
                ZoneManager* zones = ZoneManager::live();
                if (!zones) {
                    emitEffect("AuthorZone", false, "no live ZoneManager bound");
                    return;
                }
                if (zoneId.empty()) {
                    emitEffect("AuthorZone", false, "no Zone identifier authored");
                    return;
                }
                Singular* ownerBeing = resolveBeingToken(ownerToken, subject);
                std::string ownerId;
                std::string ownerKind = ownerKindHint;
                if (ownerBeing) {
                    ownerId = ownerBeing->getIdentifier();
                    if (ownerKind.empty()) {
                        if (dynamic_cast<Person*>(ownerBeing))
                            ownerKind = Zone::kOwnerKindPerson;
                        else if (dynamic_cast<Community*>(ownerBeing))
                            ownerKind = Zone::kOwnerKindCommunity;
                    }
                }
                auto minted = zones->authorZone(zoneId, ownerId, kind, ownerKind);
                if (!minted) {
                    emitEffect("AuthorZone", false, "mint refused: " + zoneId);
                    return;
                }
                emitEffect("AuthorZone", true);
                Core::EventBus::instance().publish(
                    ActionNode::ExecutedEvent{"AuthorZone", minted.get(), std::time(nullptr)});
            };
        }
        case Kind::AddRelation: {
            const std::string srcToken = containerToken;
            const std::string dstToken = elementToken;
            const std::string relType = propertyName;

            return [srcToken, dstToken, relType](const ECA::Event& event, Singular& subject) {
                auto resolveDynamicString = [&](const std::string& input) -> std::string {
                    if (input.length() > 2 && input[0] == '@' && input[1] == '@') {
                        PropertyValue val;
                        if (lawGetValue(subject, PropertyPath::parse(input.substr(1)), val)) {
                            if (auto s = std::get_if<std::string>(&val)) return *s;
                        }
                    }
                    return input;
                };
                const std::string resolvedRelType = resolveDynamicString(relType);

                if (resolvedRelType.empty()) {
                    emitEffect("AddRelation", false, "no relation type specified");
                    return;
                }
                Singular* a = resolveBeingToken(srcToken, subject);
                Singular* b = resolveBeingToken(dstToken, subject);
                if (!a || !b) {
                    emitEffect("AddRelation", false, "unresolved endpoints for relation");
                    return;
                }

                Zone* zone = resolveZone(subject);
                if (!zone) {
                    emitEffect("AddRelation", false, "no active Zone for relation");
                    return;
                }

                std::vector<Relation*> edges;
                if (!Universe::instance().relationsInvolving(*a, edges)) {
                    edges = Universe::instance().relations();
                }
                for (const auto* rel : edges) {
                    if (rel && rel->a() == a && rel->b() == b && rel->type == resolvedRelType) {
                        emitEffect("AddRelation", true, "relation already present");
                        return;
                    }
                }

                if (resolvedRelType == "authority-over") {
                    if (a == b) {
                        emitEffect("AddRelation", false, "AuthorityDenied: self-authority cycle refused");
                        return;
                    }
                    const Law* lawA = dynamic_cast<const Law*>(a);
                    const Law* lawB = dynamic_cast<const Law*>(b);
                    const Law* authorizingLaw = dynamic_cast<const Law*>(event.object);
                    if (lawA && lawB && lawB->hasAuthorityOver(*lawA)) {
                        emitEffect("AddRelation", false, "AuthorityDenied: cycle in authority-over DAG refused");
                        return;
                    }
                    if (lawB) {
                        if (!authorizingLaw || !authorizingLaw->hasAuthorityOver(*lawB)) {
                            emitEffect("AddRelation", false, "AuthorityDenied: self-elevation refused");
                            return;
                        }
                    }
                }

                auto relation = std::make_shared<Relation>(resolvedRelType, *a, *b);
                Universe::instance().addRelation(relation);

                if (resolvedRelType == "authority-over") {
                    Singular::notifyPropertyChanged(a, "authorityOver");
                }

                emitEffect("AddRelation", true);
                Core::EventBus::instance().publish(
                    ECA::Event{"relation-created", a, b, std::time(nullptr)}
                );
            };
        }
        case Kind::Publish: {
            // MINT an event: the law contributes to the world's event
            // vocabulary instead of only consuming it. Participants resolve
            // at fire time; an unproven SUBJECT publishes nothing (a law
            // never testifies about a being the world cannot produce).
            // Cascades resolve within the tick, bounded by maxChainRounds.
            const std::string type = eventType;
            const std::string subjectToken = publishSubject;
            const std::string objectToken = publishObject;
            const auto resolveToken = [](const std::string& token) -> Singular* {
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
            };
            return [type, subjectToken, objectToken, resolveToken](
                       const ECA::Event&, Singular& lawSubject) {
                if (type.empty()) {
                    emitEffect("Publish", false, "no event type authored");
                    return;
                }
                Singular* eventSubject =
                    subjectToken.empty() ? &lawSubject : resolveToken(subjectToken);
                if (!eventSubject) {   // unproven: no testimony
                    emitEffect("Publish", false, "unproven subject: " + subjectToken);
                    return;
                }
                Singular* eventObject =
                    objectToken.empty() ? nullptr : resolveToken(objectToken);
                Core::EventBus::instance().publish(
                    ECA::Event{type, eventSubject, eventObject, std::time(nullptr)});
                emitEffect("Publish", true);
                Core::EventBus::instance().publish(ActionNode::ExecutedEvent{"Publish", &lawSubject, std::time(nullptr)});
            };
        }
        case Kind::Map: {
            // path := f(bindings) — behavior governed by an authored,
            // exact, piecewise mathematical function. Undefined math writes
            // nothing: a law never manifests undefined values.
            const PropertyPath::CompiledPath target = path.compile();
            const OntoMath::Piecewise f = mapFunction;
            const MathBindings binds = bindings;
            std::string viaRole, memberRole;
            constexpr std::string_view viaPrefix = "@viaZone(";
            for (const auto& entry : binds) {
                const auto& parts = entry.second.path.segments;
                if (parts.empty() || parts.front().rfind(viaPrefix, 0) != 0) continue;
                // Preserve every three-segment literal member spelling.
                const bool byRole = parts.size() == 4 && parts[1] == "via" &&
                    !parts[2].empty() && parts[2].find_first_of("()@") == std::string::npos;
                if (binds.size() != 1 || entry.second.mode != BindingMode::ObserveWeak ||
                    (parts.size() != 3 && !byRole) || !parseObservationRole(parts.front(), viaPrefix, viaRole) ||
                    target.path.segments.size() != 1 || target.path.segments.front().empty() ||
                    target.path.segments.front().front() == '@') {
                    return [](const ECA::Event&, Singular&) {
                        emitEffect("Map", false, "expected one weak @viaZone(role).member.property or @viaZone(role).via.role.property and local target");
                    };
                }
                if (byRole) memberRole = parts[2];
            }
            return [target, f, binds, viaRole, memberRole](const ECA::Event& event, Singular& subject) {
                const Law* authorizingLaw = dynamic_cast<const Law*>(event.object);
                // Check if any bound variable uses cell operations
                for (const auto& [varName, bEntry] : binds) {
                    if (bEntry.mode == BindingMode::ShareCell ||
                        bEntry.mode == BindingMode::UniqueCell ||
                        bEntry.mode == BindingMode::ObserveWeak) {
                        std::size_t srcStart = 0;
                        Singular* srcRoot = nullptr;
                        if (viaRole.empty()) {
                            srcRoot = resolveLawRoot(subject, bEntry.path, srcStart);
                        } else if (auto* zone = observationZone(subject, viaRole)) {
                            srcStart = memberRole.empty() ? 1 : 3;
                            srcRoot = memberRole.empty() ? static_cast<Singular*>(zone)
                                                         : observationMember(*zone, memberRole);
                        }
                        if (!srcRoot) {
                            emitEffect("Map", false, "cannot resolve source for cell binding");
                            return;
                        }
                        auto srcSlot = bEntry.path.resolve(*srcRoot, srcStart);
                        if (!viaRole.empty()) {
                            // Reuse Zone-local PropertyPath traversal. Refuse shadowing
                            // by a Zone Property, nested components and missing slots
                            // before the ordinary cell path can promote either side.
                            if (!srcSlot.owner || (memberRole.empty()
                                    ? srcSlot.owner == srcRoot || srcSlot.owner->getIdentifier() != bEntry.path.segments[1]
                                    : srcSlot.owner != srcRoot) ||
                                srcSlot.rootPropertyId != bEntry.path.joinedIds().back()[0] ||
                                !srcSlot.dynamicSlot || !srcSlot.owner->hasDynamicProperty(srcSlot.rootPropertyId) ||
                                srcSlot.cellMode == CellOwnershipMode::Weak ||
                                srcSlot.cellMode == CellOwnershipMode::Unique) {
                                emitEffect("Map", false, "cannot observe a unique local member's whole dynamic property");
                                return;
                            }
                            srcRoot = srcSlot.owner;
                        }
                        Singular* srcBearer = srcSlot.owner ? srcSlot.owner : srcRoot;
                        Earthcall::StringId srcPropId = srcSlot.prop ? srcSlot.prop->nameId() :
                            (!srcSlot.dynamicKey.empty() ? Earthcall::StringInterner::intern(srcSlot.dynamicKey) :
                             Earthcall::StringInterner::intern(bEntry.path.segments.back()));

                        std::size_t destStart = 0;
                        Singular* destRoot = resolveLawRoot(subject, target, destStart);
                        if (!destRoot) {
                            emitEffect("Map", false, "cannot resolve target for cell binding");
                            return;
                        }
                        auto destSlot = target.resolve(*destRoot, destStart);
                        if (!viaRole.empty() && (destSlot.owner != &subject ||
                            (destSlot.cellId.valid() ? destSlot.cellMode != CellOwnershipMode::Weak
                                                     : !destSlot.dynamicSlot || !subject.hasDynamicProperty(destSlot.rootPropertyId)) ||
                            (srcRoot == &subject && srcSlot.rootPropertyId == destSlot.rootPropertyId))) {
                            emitEffect("Map", false, "weak observation requires a separate local dynamic or weak slot");
                            return;
                        }
                        Singular* destBearer = destSlot.owner ? destSlot.owner : destRoot;
                        Earthcall::StringId destPropId = destSlot.prop ? destSlot.prop->nameId() :
                            (!destSlot.dynamicKey.empty() ? Earthcall::StringInterner::intern(destSlot.dynamicKey) :
                             Earthcall::StringInterner::intern(target.path.segments.back()));

                        if (TransferPolicy::instance().accessPolicyRevision() > 0) {
                            AccessOp srcOp = AccessOp::Share;
                            if (bEntry.mode == BindingMode::UniqueCell) srcOp = AccessOp::TransferUnique;
                            else if (bEntry.mode == BindingMode::ObserveWeak) srcOp = AccessOp::BorrowWeak;
                            AccessContext srcCtx = TransferPolicy::currentContext(srcOp);
                            if (authorizingLaw) srcCtx.authorizingLaw = authorizingLaw;
                            srcCtx.actor = &subject;
                            const ValueCell* existingSrcCell = srcSlot.cellId.valid()
                                ? PropertyCellTable::instance().getCell(srcSlot.cellId) : nullptr;
                            if (!TransferPolicy::instance().checkAccess(*srcRoot, srcSlot, existingSrcCell, srcCtx)) {
                                emitResult(subject, "Map", PropertyPath::PathResult::AccessDenied, target);
                                return;
                            }
                            AccessContext dstCtx = TransferPolicy::currentContext(AccessOp::Write);
                            if (authorizingLaw) dstCtx.authorizingLaw = authorizingLaw;
                            dstCtx.actor = &subject;
                            const ValueCell* existingDstCell = destSlot.cellId.valid()
                                ? PropertyCellTable::instance().getCell(destSlot.cellId) : nullptr;
                            if (!TransferPolicy::instance().checkAccess(*destRoot, destSlot, existingDstCell, dstCtx)) {
                                emitResult(subject, "Map", PropertyPath::PathResult::AccessDenied, target);
                                return;
                            }
                        }

                        CellId cellId = srcSlot.cellId;
                        if (bEntry.mode == BindingMode::UniqueCell) {
                            if (cellId.valid()) {
                                auto* existingCell = PropertyCellTable::instance().getCell(cellId);
                                if (!existingCell) {
                                    emitResult(subject, "Map", PropertyPath::PathResult::ExpiredCell, target);
                                    return;
                                }
                                if (existingCell->strongCount > 1) {
                                    emitResult(subject, "Map", PropertyPath::PathResult::UniqueOwnershipRefused, target);
                                    return;
                                }
                                if (srcBearer == destBearer && srcPropId == destPropId) {
                                    destBearer->bindPropertyCell(destPropId, cellId, CellOwnershipMode::Unique);
                                } else {
                                    PropertyValue transferredVal = existingCell->value;
                                    srcBearer->unbindPropertyCell(srcPropId);
                                    CellId newUniqueId = PropertyCellTable::instance().allocateCell(
                                        transferredVal, CellOwnershipMode::Unique, destBearer, destPropId);
                                    destBearer->bindPropertyCell(destPropId, newUniqueId, CellOwnershipMode::Unique);
                                    cellId = newUniqueId;
                                }
                            } else {
                                PropertyValue initialVal;
                                if (srcSlot.prop) initialVal = srcSlot.prop->value();
                                else if (srcSlot.dynamicSlot) initialVal = *srcSlot.dynamicSlot;
                                else srcBearer->getDynamicProperty(srcPropId, initialVal);
                                cellId = PropertyCellTable::instance().allocateCell(
                                    initialVal, CellOwnershipMode::Unique, destBearer, destPropId);
                                destBearer->bindPropertyCell(destPropId, cellId, CellOwnershipMode::Unique);
                            }
                            if (destSlot.prop) {
                                const auto* c = PropertyCellTable::instance().getCell(cellId);
                                if (c) destSlot.prop->setValue(c->value);
                            }
                            PropertyCellTable::instance().notifyMutation(cellId);
                            emitEffect("Map", true);
                            return;
                        }

                        if (!cellId.valid()) {
                            PropertyValue initialVal;
                            if (srcSlot.prop) initialVal = srcSlot.prop->value();
                            else if (srcSlot.dynamicSlot) initialVal = *srcSlot.dynamicSlot;
                            else srcBearer->getDynamicProperty(srcPropId, initialVal);

                            cellId = PropertyCellTable::instance().allocateCell(
                                initialVal, CellOwnershipMode::Shared, srcBearer, srcPropId);
                            srcBearer->bindPropertyCell(srcPropId, cellId, CellOwnershipMode::Shared);
                        }

                        CellOwnershipMode targetMode = (bEntry.mode == BindingMode::ObserveWeak)
                            ? CellOwnershipMode::Weak : CellOwnershipMode::Shared;

                        if (!destBearer->bindPropertyCell(destPropId, cellId, targetMode)) {
                            auto* c = PropertyCellTable::instance().getCell(cellId);
                            if (c && c->isUniqueLocked) {
                                emitResult(subject, "Map", PropertyPath::PathResult::UniqueOwnershipRefused, target);
                                return;
                            }
                            emitEffect("Map", false, "failed to bind property cell");
                            return;
                        }
                        if (destSlot.prop) {
                            const auto* c = PropertyCellTable::instance().getCell(cellId);
                            if (c) destSlot.prop->setValue(c->value);
                        }
                        PropertyCellTable::instance().notifyMutation(cellId);
                        emitEffect("Map", true);
                        return;
                    } else if (bEntry.mode == BindingMode::CopyValue) {
                        PropertyValue srcVal;
                        const auto& cp = bEntry.getCompiled();
                        AccessContext readCtx = TransferPolicy::currentContext(AccessOp::Read);
                        readCtx.actor = &subject;
                        if (authorizingLaw) readCtx.authorizingLaw = authorizingLaw;
                        PropertyPath::PathResult readRes = !cp.empty()
                            ? lawGetValueResult(subject, cp, srcVal, readCtx)
                            : lawGetValueResult(subject, bEntry.path, srcVal, readCtx);
                        if (readRes != PropertyPath::PathResult::Ok) {
                            if (readRes == PropertyPath::PathResult::AccessDenied ||
                                readRes == PropertyPath::PathResult::ExpiredCell) {
                                emitResult(subject, "Map", readRes, target);
                            } else {
                                emitEffect("Map", false, "cannot read source for copy binding");
                            }
                            return;
                        }
                        PropertyValue copied = PropertyCellTable::deepCopy(srcVal);
                        AccessContext writeCtx = TransferPolicy::currentContext(AccessOp::Write);
                        writeCtx.actor = &subject;
                        if (authorizingLaw) writeCtx.authorizingLaw = authorizingLaw;
                        auto res = lawSetValue(subject, target, copied, writeCtx);
                        emitResult(subject, "Map", res, target);
                        return;
                    }
                }

                if (TransferPolicy::instance().accessPolicyRevision() > 0) {
                    for (const auto& [varName, bEntry] : binds) {
                        if (bEntry.mode == BindingMode::Derive) {
                            std::size_t srcStart = 0;
                            Singular* srcRoot = resolveLawRoot(subject, bEntry.path, srcStart);
                            if (!srcRoot) continue;
                            auto srcSlot = bEntry.path.resolve(*srcRoot, srcStart);
                            const ValueCell* existingSrcCell = srcSlot.cellId.valid()
                                ? PropertyCellTable::instance().getCell(srcSlot.cellId) : nullptr;
                            AccessContext deriveCtx = TransferPolicy::currentContext(AccessOp::Derive);
                            deriveCtx.actor = &subject;
                            if (authorizingLaw) deriveCtx.authorizingLaw = authorizingLaw;
                            if (!TransferPolicy::instance().checkAccess(*srcRoot, srcSlot, existingSrcCell, deriveCtx)) {
                                emitResult(subject, "Map", PropertyPath::PathResult::AccessDenied, target);
                                return;
                            }
                        }
                    }
                }

                AccessContext readCtx = TransferPolicy::currentContext(AccessOp::Read);
                readCtx.actor = &subject;
                if (authorizingLaw) readCtx.authorizingLaw = authorizingLaw;
                PropertyPath::PathResult readFailReason = PropertyPath::PathResult::Ok;
                auto vars = readMathBindings(subject, binds, readCtx, &readFailReason);
                if (!vars) {
                    if (readFailReason == PropertyPath::PathResult::AccessDenied ||
                        readFailReason == PropertyPath::PathResult::ExpiredCell) {
                        emitResult(subject, "Map", readFailReason, target);
                    } else {
                        emitEffect("Map", false, "a bound variable does not read on this subject");
                    }
                    return;
                }
                const auto valProp = f.evaluate(*vars, &subject);
                if (!valProp) {
                    emitEffect("Map", false, "outside the authored bounds");
                    return;
                }
                AccessContext ctx = TransferPolicy::currentContext(AccessOp::Write);
                ctx.actor = &subject;
                if (authorizingLaw) ctx.authorizingLaw = authorizingLaw;
                auto res = lawSetValue(subject, target, *valProp, ctx);
                emitResult(subject, "Map", res, target);

                if (res == PropertyPath::PathResult::Ok || res == PropertyPath::PathResult::Unchanged) {
                    for (const auto& [varName, bEntry] : binds) {
                        if (bEntry.mode == BindingMode::Derive) {
                            std::size_t srcStart = 0;
                            Singular* srcRoot = resolveLawRoot(subject, bEntry.path, srcStart);
                            if (!srcRoot) continue;
                            auto srcSlot = bEntry.path.resolve(*srcRoot, srcStart);
                            CellId srcCellId = srcSlot.cellId;
                            Singular* srcBearer = srcSlot.owner ? srcSlot.owner : srcRoot;
                            Earthcall::StringId srcPropId = srcSlot.prop ? srcSlot.prop->nameId() :
                                (!srcSlot.dynamicKey.empty() ? Earthcall::StringInterner::intern(srcSlot.dynamicKey) :
                                 Earthcall::StringInterner::intern(bEntry.path.segments.back()));
                            if (!srcCellId.valid()) {
                                PropertyValue initialVal;
                                if (srcSlot.prop) initialVal = srcSlot.prop->value();
                                else if (srcSlot.dynamicSlot) initialVal = *srcSlot.dynamicSlot;
                                else srcBearer->getDynamicProperty(srcPropId, initialVal);
                                srcCellId = PropertyCellTable::instance().allocateCell(initialVal, CellOwnershipMode::Shared, srcBearer, srcPropId);
                                srcBearer->bindPropertyCell(srcPropId, srcCellId, CellOwnershipMode::Shared);
                            }

                            std::size_t destStart = 0;
                            Singular* destRoot = resolveLawRoot(subject, target, destStart);
                            if (!destRoot) continue;
                            auto destSlot = target.resolve(*destRoot, destStart);
                            Singular* destBearer = destSlot.owner ? destSlot.owner : destRoot;
                            Earthcall::StringId destPropId = destSlot.prop ? destSlot.prop->nameId() :
                                (!destSlot.dynamicKey.empty() ? Earthcall::StringInterner::intern(destSlot.dynamicKey) :
                                 Earthcall::StringInterner::intern(target.path.segments.back()));

                            PropertyCellTable::instance().registerDerivedEdge(
                                srcCellId,
                                destBearer,
                                destPropId,
                                [target, f, binds, subjectPtr = &subject, authorizingLaw]() {
                                    if (TransferPolicy::instance().accessPolicyRevision() > 0) {
                                        for (const auto& [vName, bE] : binds) {
                                            if (bE.mode == BindingMode::Derive) {
                                                std::size_t sStart = 0;
                                                Singular* sRoot = resolveLawRoot(*subjectPtr, bE.path, sStart);
                                                if (!sRoot) return;
                                                auto sSlot = bE.path.resolve(*sRoot, sStart);
                                                const ValueCell* sCell = sSlot.cellId.valid()
                                                    ? PropertyCellTable::instance().getCell(sSlot.cellId) : nullptr;
                                                AccessContext deriveCtx;
                                                deriveCtx.actor = subjectPtr;
                                                deriveCtx.authorizingLaw = authorizingLaw;
                                                deriveCtx.op = AccessOp::Derive;
                                                if (!TransferPolicy::instance().checkAccess(*sRoot, sSlot, sCell, deriveCtx)) {
                                                    return;
                                                }
                                            }
                                        }
                                    }
                                    AccessContext recomputeReadCtx;
                                    recomputeReadCtx.actor = subjectPtr;
                                    recomputeReadCtx.authorizingLaw = authorizingLaw;
                                    recomputeReadCtx.op = AccessOp::Read;
                                    auto v = readMathBindings(*subjectPtr, binds, recomputeReadCtx);
                                    if (!v) return;
                                    auto val = f.evaluate(*v, subjectPtr);
                                    if (!val) return;
                                    AccessContext recomputeCtx;
                                    recomputeCtx.actor = subjectPtr;
                                    recomputeCtx.authorizingLaw = authorizingLaw;
                                    recomputeCtx.op = AccessOp::Write;
                                    lawSetValue(*subjectPtr, target, *val, recomputeCtx);
                                },
                                &subject,
                                authorizingLaw
                            );
                        }
                    }
                }
            };
        }
        case Kind::Flow: {
            // path := path + f(bindings) * dt — the authored model is the
            // RATE of change, integrated one frame at a time. Needs the
            // world clock (dt); undefined math flows nothing.
            const PropertyPath::CompiledPath target = path.compile();
            const OntoMath::Piecewise f = mapFunction;
            const MathBindings binds = bindings;
            return [target, f, binds](const ECA::Event& event, Singular& subject) {
                if (!Universe::instance().hasClock()) {
                    emitEffect("Flow", false, "no world clock: nothing to integrate over");
                    return;
                }
                const Law* authorizingLaw = dynamic_cast<const Law*>(event.object);
                AccessContext readCtx = TransferPolicy::currentContext(AccessOp::Read);
                readCtx.actor = &subject;
                if (authorizingLaw) readCtx.authorizingLaw = authorizingLaw;

                PropertyValue current;
                auto targetReadRes = lawGetValueResult(subject, target, current, readCtx);
                if (targetReadRes != PropertyPath::PathResult::Ok) {
                    if (targetReadRes == PropertyPath::PathResult::AccessDenied ||
                        targetReadRes == PropertyPath::PathResult::ExpiredCell) {
                        emitResult(subject, "Flow", targetReadRes, target);
                    } else {
                        emitEffect("Flow", false, "cannot read " + target.toString());
                    }
                    return;
                }

                PropertyPath::PathResult bindFailReason = PropertyPath::PathResult::Ok;
                auto vars = readMathBindings(subject, binds, readCtx, &bindFailReason);
                if (!vars) {
                    if (bindFailReason == PropertyPath::PathResult::AccessDenied ||
                        bindFailReason == PropertyPath::PathResult::ExpiredCell) {
                        emitResult(subject, "Flow", bindFailReason, target);
                    } else {
                        emitEffect("Flow", false, "a bound variable does not read on this subject");
                    }
                    return;
                }
                const auto valProp = f.evaluate(*vars, &subject);
                // Undefined math flows NOTHING — outside the authored bounds
                // is the law ending, not the law failing. Recorded as a
                // non-write so a drive session sees it and lets go.
                if (!valProp) {
                    emitEffect("Flow", false, "outside the authored bounds");
                    return;
                }

                const double dt = Universe::instance().dt();
                PropertyValue next = current;

                // Numbers are matched by VALUE, not by variant alternative.
                // The old test asked for `double` on both sides, but a
                // component read ("position.y") yields a FLOAT — so every
                // Flow authored against a vector lane silently integrated
                // nothing, forever, with no trace that it had not run.
                double currentNum = 0.0, rateNum = 0.0;
                if (propertyValueToNumber(current, currentNum) &&
                    propertyValueToNumber(*valProp, rateNum)) {
                    next = PropertyValue(currentNum + rateNum * dt);
                } else if (std::holds_alternative<glm::vec3>(current) &&
                           std::holds_alternative<glm::vec3>(*valProp)) {
                    next = PropertyValue(std::get<glm::vec3>(current) +
                                         std::get<glm::vec3>(*valProp) * static_cast<float>(dt));
                } else {
                    emitEffect("Flow", false,
                               "cannot integrate " + target.toString() + ": rate and value disagree");
                    return;
                }

                auto res = lawSetValue(subject, target, next);
                emitResult(subject, "Flow", res, target);
            };
        }

        // ------------------------------------------------------------------
        // Creation from nothing. Spawn needs a concept — a thing the world was
        // already shown. Create needs only a shape kind: a law may author a
        // being nobody captured for it.
        // ------------------------------------------------------------------
        case Kind::Create: {
            if (!path.empty()) {
                const auto source = path;
                const auto id = newbornId;
                const auto name = newbornName;
                const auto endpointA = containerToken;
                const auto endpointB = elementToken;
                const auto parent = spawnParentPath;
                const auto placement = spawnPlacementPath;
                const bool hasLegacyOverrides = !spawnShapeKindPath.empty() || !spawnColorPath.empty() ||
                                                !createType.empty() || createShapeKind != 0;
                std::vector<ECA::ActionExecutor> runs;
                for (const auto& child : children) runs.push_back(child.compile());
                return [source, id, name, endpointA, endpointB, parent, placement, hasLegacyOverrides, runs](const ECA::Event& event, Singular& subject) {
                    auto resolveDynamicString = [&](const std::string& input) -> std::string {
                        if (input.length() > 2 && input[0] == '@' && input[1] == '@') {
                            PropertyValue val;
                            if (lawGetValue(subject, PropertyPath::parse(input.substr(1)), val)) {
                                if (auto s = std::get_if<std::string>(&val)) return *s;
                            }
                        }
                        return input;
                    };
                    std::string resolvedId = resolveDynamicString(id);
                    std::string resolvedName = resolveDynamicString(name);
                    std::string resolvedEndpointA = resolveDynamicString(endpointA);
                    std::string resolvedEndpointB = resolveDynamicString(endpointB);

                    std::size_t start = 0;
                    Singular* prototype = resolveLawRoot(subject, source, start);
                    if (prototype && start != source.segments.size()) {
                        auto slot = source.resolve(*prototype, start);
                        prototype = (slot.prop ? slot.prop->asSingular() : nullptr);
                    }
                    if (!prototype) { emitEffect("Create", false, "prototype path has no unambiguous Singular referent: " + source.toString()); return; }
                    if (!parent.empty() || !placement.empty() || hasLegacyOverrides) {
                        emitEffect("Create", false, "prototype birth uses authored child actions for placement and composition"); return;
                    }
                    Zone* destination = resolveZone(subject);
                    SingularSetToSetCreation::Request request{*prototype, {prototype, &subject}, nullptr, nullptr, destination, resolvedId, resolvedName, {}};
                    const auto endpoint = [&](const std::string& token) -> Singular* {
                        if (token.empty()) return nullptr;
                        auto qualified = PropertyPath::parse(token.front() == '@' ? token : "@" + token);
                        std::size_t consumed = 0;
                        auto* being = resolveLawRoot(subject, qualified, consumed);
                        return consumed == qualified.segments.size() ? being : nullptr;
                    };
                    request.endpointA = endpoint(resolvedEndpointA);
                    request.endpointB = endpoint(resolvedEndpointB);
                    auto result = SingularSetToSetCreation::derive(request);
                    if (!result) { emitEffect("Create", false, result.refusal); return; }
                    for (const auto& run : runs) if (run) run(event, *result.newborn);
                    emitEffect("Create", true, result.newborn->getIdentifier());
                    Core::EventBus::instance().publish(ECA::Event{"singular-created", result.newborn, &subject, std::time(nullptr)});
                };
            }
            const int shapeKind = createShapeKind;
            const std::string type = createType;
            const PropertyPath parentPath = spawnParentPath;
            const PropertyPath placementPath = spawnPlacementPath;
            const PropertyPath shapeKindPath = spawnShapeKindPath;
            const PropertyPath colorPath = spawnColorPath;
            std::vector<ECA::ActionExecutor> compiledChildren;
            compiledChildren.reserve(children.size());
            for (const auto& c : children) compiledChildren.push_back(c.compile());

            return [shapeKind, type, parentPath, placementPath, shapeKindPath, colorPath,
                    compiledChildren](const ECA::Event& event, Singular& target) {
                Zone* world = resolveZone(target);
                if (!world) {   // nowhere to be born: nothing happens
                    emitEffect("Create", false, "no Zone to be born into");
                    return;
                }

                auto newborn = std::make_unique<Object>();
                newborn->setShape(static_cast<Object::ShapeKind>(shapeKind), Object::ShapeParams{});
                if (!type.empty()) newborn->setObjectType(type);

                // Where. An authored placement path wins; otherwise the
                // newborn appears where its law's subject stands.
                glm::vec3 position(0.0f);
                if (!placementPath.empty()) {
                    PropertyValue pv;
                    bool placementSet = false;
                    if (lawGetValue(target, placementPath, pv)) {
                        if (std::holds_alternative<glm::vec3>(pv)) {
                            position = std::get<glm::vec3>(pv);
                            placementSet = true;
                        } else if (std::holds_alternative<glm::mat4>(pv)) {
                            position = glm::vec3(std::get<glm::mat4>(pv)[3]);
                            placementSet = true;
                        }
                    }
                    if (!placementSet) {
                        emitEffect("Create", false,
                                   "placement path unreadable: " + placementPath.toString());
                        return;
                    }
                } else if (auto* asObject = dynamic_cast<Object*>(&target)) {
                    position = asObject->getPosition();
                }
                const auto authoredPlacement = OntoMath::affineTranslation(position);
                const auto loweredPlacement =
                    authoredPlacement ? authoredPlacement->toGlmMat4() : std::nullopt;
                if (!loweredPlacement) {
                    emitEffect("Create", false, "OntoMath refused placement");
                    return;
                }
                newborn->setTransform(*loweredPlacement);
                newborn->updateCollisionZone(newborn->getTransform());

                // The newborn is the SUBJECT of this node's children, so the
                // whole action vocabulary shapes it: Set its color, Map its
                // radius from the subject's, AddProperty, AddElement.
                Object* born = newborn.get();
                applySpawnOverrides(*born, &target, shapeKindPath, colorPath);
                for (const auto& run : compiledChildren) {
                    if (run) run(event, *born);
                }

                // An authored parent takes it as an element; otherwise the
                // Zone does. Either way something owns it.
                Object* parent = nullptr;
                if (!parentPath.empty()) {
                    PropertyValue pv;
                    if (lawGetValue(target, parentPath, pv) &&
                        std::holds_alternative<std::string>(pv)) {
                        const std::string parentId = std::get<std::string>(pv);
                        for (const auto& obj : world->getOwnedObjects()) {
                            if (obj && obj->getIdentifier() == parentId) {
                                parent = obj.get();
                                break;
                            }
                        }
                    }
                }
                world->addObject(std::move(newborn));
                if (parent) parent->addElement(born);

                emitEffect("Create", true);
                Core::EventBus::instance().publish(
                    ECA::Event{"object-created", born, &target, std::time(nullptr)});
            };
        }

        // ------------------------------------------------------------------
        // Vocabulary a Person adds to a being. The first-mover registry is
        // what the engine granted; this is what a law grants — and it is
        // refused where it would SHADOW a registered name, because a silent
        // shadow means a path that reads one value and writes another.
        // ------------------------------------------------------------------
        case Kind::AddProperty: {
            const PropertyPath owner = path;
            const std::string name = propertyName;
            const PropertyValue initial = operand;
            return [owner, name, initial](const ECA::Event&, Singular& subject) {
                if (name.empty()) {
                    emitEffect("AddProperty", false, "no property name authored");
                    return;
                }
                std::size_t startIndex = 0;
                Singular* being = resolveLawRoot(subject, owner, startIndex);
                if (!being) {
                    emitEffect("AddProperty", false, "unproven owner: " + owner.toString());
                    return;
                }
                // Never shadow a registered engine path. A lazy authored
                // accessor is still authored, including after its value was
                // removed; re-granting it retains the projection/write gates.
                if (being->findProperty(name) && !being->hasAuthoredPropertyAccessor(name)) {
                    emitEffect("AddProperty", false, "would shadow first-mover '" + name + "'");
                    return;
                }
                if (!being->setDynamicProperty(name, initial)) {
                    emitEffect("AddProperty", false,
                               "initial value was refused by projected property '" + name + "'");
                    return;
                }
                emitEffect("AddProperty", true);
            };
        }

        case Kind::RemoveProperty: {
            const PropertyPath owner = path;
            const std::string name = propertyName;
            return [owner, name](const ECA::Event&, Singular& subject) {
                if (name.empty()) {
                    emitEffect("RemoveProperty", false, "no property name authored");
                    return;
                }
                std::size_t startIndex = 0;
                Singular* being = resolveLawRoot(subject, owner, startIndex);
                if (!being) {
                    emitEffect("RemoveProperty", false, "unproven owner: " + owner.toString());
                    return;
                }
                // An authored property is erased outright — it was granted by
                // law and law may take it back.
                if (being->removeDynamicProperty(name)) {
                    emitEffect("RemoveProperty", true);
                    return;
                }
                // A materialized authored accessor may outlive its storage.
                // Clearing that bridge would grant the deleted slot again as
                // monostate; repeated removal must leave it absent.
                if (being->hasAuthoredPropertyAccessor(name)) {
                    emitEffect("RemoveProperty", false, "no such authored property: " + name);
                    return;
                }
                // A first-mover property is a C++ member: the slot cannot be
                // erased, so it is CLEARED. Honest, and never silent about it.
                if (Property* property = being->findProperty(name)) {
                    const PropertyValue empty = emptyLike(property->value());
                    const bool cleared = property->setValue(empty);
                    emitEffect("RemoveProperty", cleared,
                               cleared ? std::string() : "first-mover slot refused clearing");
                    return;
                }
                emitEffect("RemoveProperty", false, "no such property: " + name);
            };
        }

        // ------------------------------------------------------------------
        // Composition: what a being is MADE OF, authorable.
        // ------------------------------------------------------------------
        case Kind::AddElement:
        case Kind::RemoveElement: {
            const bool adding = (kind == Kind::AddElement);
            const std::string container = containerToken;
            const std::string element = elementToken;
            return [adding, container, element](const ECA::Event&, Singular& subject) {
                const char* name = adding ? "AddElement" : "RemoveElement";
                Singular* containerBeing = resolveBeingToken(container, subject);
                Singular* elementBeing = resolveBeingToken(element, subject);
                if (!containerBeing) {
                    emitEffect(name, false, "unproven container: " + container);
                    return;
                }
                if (!elementBeing) {
                    emitEffect(name, false, "unproven element: " + element);
                    return;
                }
                auto* asObject = dynamic_cast<Object*>(containerBeing);
                if (!asObject) {   // only Objects hold elements today
                    emitEffect(name, false, "container is not an Object");
                    return;
                }
                if (adding) asObject->addElement(elementBeing);
                else asObject->removeElement(elementBeing);
                emitEffect(name, true);
            };
        }

        // ------------------------------------------------------------------
        // Unmaking. The delete tool as law-text: "when this is touched by
        // fire, it is gone."
        //
        // The being is ASKED for, not taken. Freeing it here would pull the
        // ground out from under the caller: this action returns into
        // Law::applyTo, which still has to write the record, log the
        // outcome, and publish the applied event — all through a reference
        // to the subject. Destroying your own subject is the most obvious
        // law anyone writes, and it read freed memory three times before
        // returning. The LawManager reaps at the end of the tick, once no
        // pointer to the victim is still live; until then Universe::beings()
        // hides it, so no law acts on a corpse.
        // ------------------------------------------------------------------
        case Kind::Destroy: {
            const std::string victimToken = elementToken;
            return [victimToken](const ECA::Event&, Singular& subject) {
                Singular* victim = resolveBeingToken(victimToken, subject);
                if (!victim) {
                    emitEffect("Destroy", false, "unproven victim: " + victimToken);
                    return;
                }
                // A Law may be unmade too — retired from the register and from
                // the active Zone's authored membership (LawManager::reapUnmade).
                // The Law Line's confirmed deletion is exactly this, authored.
                if (auto* law = dynamic_cast<Law*>(victim)) {
                    if (law->isFirstMover()) {
                        emitEffect("Destroy", false, "a First Mover is engine substrate; it cannot be unmade");
                        return;
                    }
                } else if (!dynamic_cast<Object*>(victim)) {
                    emitEffect("Destroy", false, "only Objects and Laws can be unmade today");
                    return;
                }
                Universe::instance().requestUnmaking(victim);
                emitEffect("Destroy", true);
            };
        }
        // ------------------------------------------------------------------
        // Synthesis is the visible composition of ordinary actions. A Create
        // child establishes a newborn subject; its Map bindings can read the
        // event participants through @event.subject / @event.object, and its
        // Set/AddProperty/AddElement children shape that newborn. Nothing is
        // hidden in an ObjectConcept or a registry here.
        // ------------------------------------------------------------------
        case Kind::Synthesize: {
            std::vector<ECA::ActionExecutor> compiled;
            compiled.reserve(children.size());
            for (const auto& child : children) compiled.push_back(child.compile());
            return [compiled](const ECA::Event& event, Singular& target) {
                if (compiled.empty()) {
                    emitEffect("Synthesize", false,
                               "no composed creation actions authored; migrate this legacy "
                               "Synthesize into Create plus property actions");
                    return;
                }
                const std::size_t before =
                    ActionNode::activeTrace() ? ActionNode::activeTrace()->nodes.size() : 0;
                for (const auto& run : compiled) {
                    if (run) run(event, target);
                }
                bool anyChildWrote = false;
                if (auto* trace = ActionNode::activeTrace()) {
                    for (std::size_t i = before; i < trace->nodes.size(); ++i) {
                        if (trace->nodes[i].wrote) { anyChildWrote = true; break; }
                    }
                } else {
                    // Direct callers still executed a non-empty authored tree.
                    anyChildWrote = !compiled.empty();
                }
                if (anyChildWrote) {
                    Core::EventBus::instance().publish(
                        ActionNode::ExecutedEvent{"Synthesize", &target, std::time(nullptr)});
                }
            };
        }
    }
    return [](const ECA::Event&, Singular&) {};
}

namespace {
std::string formatOperand(const PropertyValue& operand) {
    if (std::holds_alternative<std::monostate>(operand)) return "";
    if (const auto* value = std::get_if<std::string>(&operand)) {
        bool quote = value->empty();
        for (unsigned char ch : *value) {
            if (ch <= 0x20 || ch == 0x7f || ch == '"' || ch == '\\') {
                quote = true;
                break;
            }
        }
        if (!quote) return *value;
        std::string result = "\"";
        constexpr char hex[] = "0123456789abcdef";
        for (unsigned char ch : *value) {
            switch (ch) {
                case '"': result += "\\\""; break;
                case '\\': result += "\\\\"; break;
                case '\n': result += "\\n"; break;
                case '\r': result += "\\r"; break;
                case '\t': result += "\\t"; break;
                default:
                    if (ch < 0x20 || ch == 0x7f) {
                        result += "\\u00";
                        result += hex[ch >> 4];
                        result += hex[ch & 0x0f];
                    } else {
                        result += static_cast<char>(ch);
                    }
            }
        }
        result += '"';
        return result;
    }
    if (const auto* value = std::get_if<bool>(&operand)) {
        return *value ? "true" : "false";
    }
    auto fmtNum = [](auto value) {
        std::ostringstream out;
        out << std::setprecision(std::numeric_limits<decltype(value)>::digits10) << value;
        return out.str();
    };
    if (const auto* value = std::get_if<glm::vec3>(&operand)) {
        return "(" + fmtNum(value->x) + ", " + fmtNum(value->y) + ", " +
               fmtNum(value->z) + ")";
    }
    if (const auto* value = std::get_if<int>(&operand)) return std::to_string(*value);
    if (const auto* value = std::get_if<long>(&operand)) return std::to_string(*value);
    if (const auto* value = std::get_if<float>(&operand)) return fmtNum(*value);
    if (const auto* value = std::get_if<double>(&operand)) return fmtNum(*value);
    double number = 0.0;
    if (propertyValueToNumber(operand, number)) return fmtNum(number);
    return "...";
}
} // namespace

std::string ActionNode::describe() const {
    switch (kind) {
        case Kind::Set: {
            std::string valStr = formatOperand(operand);
            return "set " + path.toString() + (valStr.empty() ? "" : " " + valStr);
        }
        case Kind::Add: {
            std::string valStr = formatOperand(operand);
            return "add " + (valStr.empty() ? "" : valStr + " ") + "to " + path.toString();
        }
        case Kind::Scale: {
            std::string valStr = formatOperand(operand);
            return "scale " + path.toString() + (valStr.empty() ? "" : " by " + valStr);
        }
        case Kind::Lerp: {
            std::string valStr = formatOperand(operand);
            return "lerp " + path.toString() + (valStr.empty() ? "" : " toward " + valStr);
        }
        case Kind::Drive:
            return "drive " + path.toString() +
                   (input.empty() ? " from event-time" : " from " + input.toString());
        case Kind::Sequence:
            if (bindTogether) return "bind together (" + std::to_string(children.size()) + ")";
            if (afterWrite && children.size()==2)
                return "after write (" + children[0].describe() + ") " + children[1].describe();
            return "sequence(" + std::to_string(children.size()) + ")";
        case Kind::Parallel: return "parallel(" + std::to_string(children.size()) + ")";
        case Kind::Spawn: return "spawn(" + conceptId + ")";
        case Kind::Map: {
            for (const auto& [varName, bEntry] : bindings) {
                if (bEntry.mode == BindingMode::ShareCell) {
                    return "share " + path.toString() + " from " + bEntry.path.toString();
                } else if (bEntry.mode == BindingMode::UniqueCell) {
                    return "claim " + path.toString() + " from " + bEntry.path.toString();
                } else if (bEntry.mode == BindingMode::ObserveWeak) {
                    return "borrow " + path.toString() + " from " + bEntry.path.toString();
                } else if (bEntry.mode == BindingMode::Derive) {
                    return "derive " + path.toString() + " = " + mapFunction.print();
                }
            }
            return path.toString() + " := " + mapFunction.print();
        }
        case Kind::Flow: return "d(" + path.toString() + ")/dt = " + mapFunction.print();
        case Kind::Publish: return "publish '" + eventType + "'";
        case Kind::Create:
            if (!path.empty()) return "create from " + path.toString();
            return "create object" + (createType.empty() ? std::string()
                                                         : " '" + createType + "'");
        case Kind::AddProperty: {
            std::string valStr = formatOperand(operand);
            return "grant property '" + propertyName + "'" + (valStr.empty() ? "" : " = " + valStr);
        }
        case Kind::RemoveProperty: return "remove property '" + propertyName + "'";
        case Kind::AddElement:
            return "add " + (elementToken.empty() ? std::string("subject") : elementToken) +
                   " as element of " +
                   (containerToken.empty() ? std::string("subject") : containerToken);
        case Kind::RemoveElement:
            return "remove " + (elementToken.empty() ? std::string("subject") : elementToken) +
                   " from " +
                   (containerToken.empty() ? std::string("subject") : containerToken);
        case Kind::Destroy:
            return "destroy " + (elementToken.empty() ? std::string("subject") : elementToken);
        case Kind::Synthesize:
            return "synthesize(" + std::to_string(children.size()) + " composed actions)";
        case Kind::PlayAudio:
            return kindName(kind);
        case Kind::FileRead:
            return "read file at " + input.toString() + " into " + path.toString();
        case Kind::FileWrite:
            return "write " + input.toString() + " to file at " + path.toString();
        case Kind::CodecTransform:
            return "transform " + input.toString() + " via " + propertyName + " into " + path.toString();
        case Kind::WritePixel:
            return "write pixel from " + pixelColorPath.toString();
        case Kind::ElevatePixels:
            return "elevate OntoMath region as property '" + propertyName + "'";
        case Kind::AuthorZone:
            return "author zone '" + createType + "'";
        case Kind::AddRelation:
            return "relate " + (containerToken.empty() ? std::string("subject") : containerToken) +
                   " --[" + propertyName + "]--> " +
                   (elementToken.empty() ? std::string("subject") : elementToken);
    }
    return "action";
}

// ---------------------------------------------------------------------------
// Drive-session scans.
// ---------------------------------------------------------------------------
namespace {
bool isSinceAppliedPath(const PropertyPath& p) {
    return p.segments.size() == 2 && p.segments[0] == "time" &&
           p.segments[1] == "sinceApplied";
}
} // namespace

bool ActionNode::referencesSinceApplied() const {
    if (kind == Kind::Drive && isSinceAppliedPath(input)) return true;
    if (kind == Kind::Map || kind == Kind::Flow) {
        for (const auto& entry : bindings) {
            if (isSinceAppliedPath(entry.second)) return true;
        }
    }
    for (const auto& c : children) {
        if (c.referencesSinceApplied()) return true;
    }
    return false;
}

bool ActionNode::definedFor(Singular& subject) const {
    switch (kind) {
        case Kind::Map:
        case Kind::Flow: {
            // Defined exactly when the function evaluates: every variable
            // readable AND the values inside some authored piece — whichever
            // variable the bounds cut.
            auto vars = readMathBindings(subject, bindings);
            if (!vars) return false;
            return mapFunction.evaluate(*vars, &subject).has_value();
        }
        case Kind::Drive: {
            // A curve is total: defined whenever its input is readable.
            if (input.empty()) return Universe::instance().hasClock();
            PropertyValue v;
            return lawGetValue(subject, input, v);
        }
        case Kind::Sequence:
        case Kind::Parallel: {
            if (children.empty()) return true;
            // ONLY BOUNDED CHILDREN VOTE. A plain `any` fold over every child
            // makes authored bounds unwritable: Sequence[bounded arc, Set]
            // stays defined forever because the Set always answers yes, and
            // the arc's bounds — the whole point of authoring them — can
            // never end the drive. So if this composite contains any node
            // whose domain the author wrote, the composite lives exactly as
            // long as one of THOSE is still defined. A composite with no
            // bounded child anywhere is unbounded, as before.
            bool anyBounded = false;
            for (const auto& c : children) {
                if (c.hasAuthoredBounds()) { anyBounded = true; break; }
            }
            if (!anyBounded) return true;
            for (const auto& c : children) {
                if (c.hasAuthoredBounds() && c.definedFor(subject)) return true;
            }
            return false;
        }
        default:
            // Set/Add/Scale/Lerp/Spawn and the creation family carry no
            // authored bounds — they can always act (an eternal drive unless a
            // bounded function ends it). Create's children are deliberately
            // NOT consulted: they are defined against the newborn, who does
            // not exist yet, never against this subject.
            return true;
    }
}

bool ActionNode::hasAuthoredBounds() const {
    // Map and Flow are the authored functions: their Piecewise carries a
    // domain, and outside it the law writes nothing. Drive's curve is total
    // — it has an input but no bounds — so it never ends a drive on its own.
    if (kind == Kind::Map || kind == Kind::Flow) return true;
    if (kind == Kind::Sequence || kind == Kind::Parallel) {
        for (const auto& c : children) {
            if (c.hasAuthoredBounds()) return true;
        }
    }
    return false;
}

void ActionNode::collectPaths(std::vector<PropertyPath>& out) const {
    const auto add = [&out](const PropertyPath& p) {
        if (!p.empty()) out.push_back(p);
    };
    switch (kind) {
        case Kind::Set:
        case Kind::Add:
        case Kind::Scale:
        case Kind::Lerp:
        case Kind::Map:
        case Kind::Flow:
            add(path);
            break;
        case Kind::Drive:
            add(path);
            add(input);
            break;
        case Kind::Spawn:
        case Kind::Synthesize:
            add(spawnParentPath);
            add(spawnPlacementPath);
            add(spawnShapeKindPath);
            add(spawnColorPath);
            break;
        case Kind::Create:
            // The newborn's own paths are addressed against the NEWBORN, not
            // against this subject, so its children are deliberately skipped:
            // filtering a sweep by them would exclude every being that could
            // legitimately create.
            add(spawnParentPath);
            add(spawnPlacementPath);
            add(spawnShapeKindPath);
            add(spawnColorPath);
            return;
        case Kind::FileRead:
        case Kind::FileWrite:
        case Kind::CodecTransform:
            add(input);
            add(path);
            break;
        case Kind::WritePixel:
            add(pixelFacePath);
            add(pixelUPath);
            add(pixelVPath);
            add(pixelColorPath);
            break;
        case Kind::ElevatePixels:
            add(pixelFacePath);
            break;
        default:
            break;
    }
    for (const auto& b : bindings) add(b.second);
    for (const auto& c : children) c.collectPaths(out);
}

// ---------------------------------------------------------------------------
// Reversal. See the note on ActionNode::Reversibility for what this judges and
// — just as important — what it deliberately does not.
// ---------------------------------------------------------------------------
namespace {

// The parameter a Map or Flow is a function OF: the one bound variable naming
// the world clock. Exactly one is required. With none there is no time axis to
// travel along; with several the model is a function of two clocks at once and
// which one the reversal should walk is not written anywhere.
const std::string* soleTimeVariable(const MathBindings& bindings, std::string& why) {
    const std::string* found = nullptr;
    for (const auto& entry : bindings) {
        if (!isTimePath(entry.second)) continue;
        if (found) {
            why = "several bound variables name the clock: no single time axis to reverse along";
            return nullptr;
        }
        found = &entry.first;
    }
    if (!found) why = "no bound variable names the clock: the model is not a function of time";
    return found;
}

// Every property this tree WRITES (as opposed to merely reads). A rate that
// reads what it writes is an ordinary differential equation, not a quadrature,
// and its closed form is not the antiderivative of its own text.
void collectWrittenPaths(const ActionNode& node, std::vector<std::string>& out) {
    switch (node.kind) {
        case ActionNode::Kind::Set:
        case ActionNode::Kind::Add:
        case ActionNode::Kind::Scale:
        case ActionNode::Kind::Lerp:
        case ActionNode::Kind::Drive:
        case ActionNode::Kind::Map:
        case ActionNode::Kind::Flow:
            if (!node.path.empty()) out.push_back(node.path.toString());
            break;
        default:
            break;
    }
    for (const auto& child : node.children) collectWrittenPaths(child, out);
}

// Does any bound variable other than the time parameter read a property this
// tree writes?
bool readsWhatItWrites(const MathBindings& bindings, const std::string& timeVar,
                       const std::vector<std::string>& written, std::string& why) {
    for (const auto& entry : bindings) {
        if (entry.first == timeVar) continue;
        const std::string path = entry.second.toString();
        if (std::find(written.begin(), written.end(), path) == written.end()) continue;
        why = "'" + entry.first + "' reads " + path + ", which this action also writes: "
              "that is a differential equation, not a quadrature";
        return true;
    }
    return false;
}

void judge(const ActionNode& node, const std::vector<std::string>& written,
           std::vector<std::string>& obstacles) {
    const std::string name = ActionNode::kindName(node.kind);
    switch (node.kind) {
        case ActionNode::Kind::Map:
        case ActionNode::Kind::Flow: {
            std::string why;
            const std::string* timeVar = soleTimeVariable(node.bindings, why);
            if (!timeVar) { obstacles.push_back(name + ": " + why); return; }
            if (readsWhatItWrites(node.bindings, *timeVar, written, why)) {
                obstacles.push_back(name + ": " + why);
                return;
            }
            // Flow integrates its model; Map only re-evaluates it at the past
            // time, so it needs the weaker property — that the model reads no
            // world state whose past is unknown.
            if (node.kind == ActionNode::Kind::Flow) {
                if (!OntoMath::integrable(node.mapFunction, *timeVar, &why)) {
                    obstacles.push_back("Flow on " + node.path.toString() + ": " + why);
                }
                return;
            }
            for (const auto& piece : node.mapFunction.pieces) {
                if (piece.guard || piece.whereLEZero) {
                    obstacles.push_back("Map on " + node.path.toString() +
                                        ": a piece is gated on a guard, whose past "
                                        "applicability is unknown");
                    return;
                }
                if (piece.fold) {
                    obstacles.push_back("Map on " + node.path.toString() +
                                        ": a piece folds over the world, whose past is "
                                        "not in the law text");
                    return;
                }
            }
            return;
        }

        case ActionNode::Kind::Drive:
            // A CurveModel is symbolic (constant, polynomial, sinusoid), so
            // the past value is simply the curve at the past input — provided
            // the input IS time. Driven by anything else, the past of the
            // input is the unknown, one level out.
            if (!isTimePath(node.input)) {
                obstacles.push_back("Drive on " + node.path.toString() +
                                    ": its input is not the clock, so the past of the "
                                    "input is itself unknown");
            }
            return;

        case ActionNode::Kind::Sequence:
        case ActionNode::Kind::Parallel:
            for (const auto& child : node.children) judge(child, written, obstacles);
            return;

        // These write no property. They are not obstacles to carrying a value
        // backwards — though the events they mint cascaded into laws this
        // judgement cannot see, which is why the Zone-level fold is the honest
        // scope for "can the world be rewound".
        case ActionNode::Kind::Publish:
        case ActionNode::Kind::PlayAudio:
            return;

        case ActionNode::Kind::WritePixel:
            obstacles.push_back("WritePixel: the surface sample it overwrote is not in the law text");
            return;
        case ActionNode::Kind::ElevatePixels:
            obstacles.push_back("ElevatePixels: granting a surface Property changes the being's vocabulary");
            return;

        case ActionNode::Kind::Set:
            obstacles.push_back("Set on " + node.path.toString() +
                                ": the value it overwrote is not in the law text");
            return;

        case ActionNode::Kind::Add:
        case ActionNode::Kind::Scale:
        case ActionNode::Kind::Lerp:
            obstacles.push_back(name + " on " + node.path.toString() +
                                ": invertible per firing, but the law text does not "
                                "record how many times it fired");
            return;

        case ActionNode::Kind::Destroy:
            obstacles.push_back("Destroy: annihilation has no inverse in the law text");
            return;

        case ActionNode::Kind::Create:
        case ActionNode::Kind::Spawn:
        case ActionNode::Kind::Synthesize:
        case ActionNode::Kind::AuthorZone:
            obstacles.push_back(name + ": bringing a being into the world is not a "
                                       "quantity to integrate backwards");
            return;

        default:
            obstacles.push_back(name + ": changes what a being IS, not what it holds");
            return;
    }
}

}   // namespace

std::string ActionNode::Reversibility::summary() const {
    if (exact) return "exactly reversible";
    if (obstacles.empty()) return "not reversible";
    std::string out = "not reversible: " + obstacles.front();
    if (obstacles.size() > 1) {
        out += " (and " + std::to_string(obstacles.size() - 1) + " more)";
    }
    return out;
}

ActionNode::Reversibility ActionNode::reversibility() const {
    std::vector<std::string> written;
    collectWrittenPaths(*this, written);
    Reversibility result;
    judge(*this, written, result.obstacles);
    result.exact = result.obstacles.empty();
    return result;
}

std::optional<PropertyValue> ActionNode::valueSecondsAgo(Singular& subject,
                                                         double secondsAgo) const {
    if (!reversibility().exact) return std::nullopt;
    if (secondsAgo == 0.0) {
        PropertyValue now;
        if (!lawGetValue(subject, path, now)) return std::nullopt;
        return now;
    }

    if (kind == Kind::Drive) {
        // path := curve(input), and the input is the clock: evaluate the same
        // curve one interval earlier.
        PropertyValue inputNow;
        double t = 0.0;
        if (!lawGetValue(subject, input, inputNow) || !propertyValueToNumber(inputNow, t)) {
            return std::nullopt;
        }
        return PropertyValue(curve.evaluate(t - secondsAgo));
    }

    if (kind != Kind::Map && kind != Kind::Flow) return std::nullopt;

    std::string why;
    const std::string* timeVar = soleTimeVariable(bindings, why);
    if (!timeVar) return std::nullopt;

    auto vars = readMathBindings(subject, bindings);
    if (!vars) return std::nullopt;
    const auto clock = vars->find(*timeVar);
    if (clock == vars->end()) return std::nullopt;
    
    double now = 0.0;
    if (!propertyValueToNumber(clock->second, now)) return std::nullopt;
    const double then = now - secondsAgo;

    if (kind == Kind::Map) {
        // p = F(t): the past is the same function, one interval earlier.
        std::map<std::string, PropertyValue> pVars = *vars;
        pVars[*timeVar] = PropertyValue(then);
        return mapFunction.evaluate(pVars, &subject);
    }

    // dp/dt = f: subtract exactly what flowed over [then, now].
    PropertyValue current;
    double currentNum = 0.0;
    if (!lawGetValue(subject, path, current) ||
        !propertyValueToNumber(current, currentNum)) {
        return std::nullopt;
    }
    std::map<std::string, double> others;
    for (const auto& [key, value] : *vars) {
        if (key != *timeVar) {
            double v = 0.0;
            if (propertyValueToNumber(value, v)) {
                others[key] = v;
            }
        }
    }
    const auto travelled =
        OntoMath::definiteIntegral(mapFunction, *timeVar, then, now, others, &why);
    if (!travelled) return std::nullopt;
    return PropertyValue(currentNum - *travelled);
}

ActionNode ActionNode::set(const std::string& dottedPath, PropertyValue v) {
    ActionNode n;
    n.kind = Kind::Set;
    n.path = PropertyPath::parse(dottedPath);
    n.operand = std::move(v);
    return n;
}

ActionNode ActionNode::add(const std::string& dottedPath, double delta) {
    ActionNode n;
    n.kind = Kind::Add;
    n.path = PropertyPath::parse(dottedPath);
    n.operand = PropertyValue(delta);
    return n;
}

ActionNode ActionNode::scale(const std::string& dottedPath, double factor) {
    ActionNode n;
    n.kind = Kind::Scale;
    n.path = PropertyPath::parse(dottedPath);
    n.operand = PropertyValue(factor);
    return n;
}

ActionNode ActionNode::drive(const std::string& dottedPath, CurveModel curve,
                             const std::string& inputPath) {
    ActionNode n;
    n.kind = Kind::Drive;
    n.path = PropertyPath::parse(dottedPath);
    n.curve = std::move(curve);
    if (!inputPath.empty()) n.input = PropertyPath::parse(inputPath);
    return n;
}

ActionNode ActionNode::map(const std::string& dottedPath, OntoMath::Piecewise function,
                           MathBindings bindings) {
    ActionNode n;
    n.kind = Kind::Map;
    n.path = PropertyPath::parse(dottedPath);
    n.mapFunction = std::move(function);
    n.bindings = std::move(bindings);
    return n;
}

namespace {
OntoMath::Piecewise cellSourceIdentityFunction() {
    auto leaf = std::make_shared<OntoMath::MathNode>();
    leaf->op = OntoMath::MathNode::Op::ValueLeaf;
    leaf->variableName = "_cell_src";
    return OntoMath::Piecewise::continuous(std::move(leaf));
}
} // namespace

ActionNode ActionNode::shareCell(const std::string& targetPath, const std::string& sourcePath) {
    MathBindings b;
    b["_cell_src"] = MathBindingEntry{PropertyPath::parse(sourcePath), BindingMode::ShareCell};
    return ActionNode::map(targetPath, cellSourceIdentityFunction(), std::move(b));
}

ActionNode ActionNode::uniqueCell(const std::string& targetPath, const std::string& sourcePath) {
    MathBindings b;
    b["_cell_src"] = MathBindingEntry{PropertyPath::parse(sourcePath), BindingMode::UniqueCell};
    return ActionNode::map(targetPath, cellSourceIdentityFunction(), std::move(b));
}

ActionNode ActionNode::weakCell(const std::string& targetPath, const std::string& sourcePath) {
    MathBindings b;
    b["_cell_src"] = MathBindingEntry{PropertyPath::parse(sourcePath), BindingMode::ObserveWeak};
    return ActionNode::map(targetPath, cellSourceIdentityFunction(), std::move(b));
}

ActionNode ActionNode::observeWeak(const std::string& targetPath, const std::string& sourcePath) {
    return weakCell(targetPath, sourcePath);
}

ActionNode ActionNode::copyCell(const std::string& targetPath, const std::string& sourcePath) {
    MathBindings b;
    b["_cell_src"] = MathBindingEntry{PropertyPath::parse(sourcePath), BindingMode::CopyValue};
    return ActionNode::map(targetPath, cellSourceIdentityFunction(), std::move(b));
}

ActionNode ActionNode::deriveCell(const std::string& targetPath, OntoMath::Piecewise function,
                                  MathBindings bindings) {
    for (auto& [name, entry] : bindings) {
        entry.mode = BindingMode::Derive;
    }
    return ActionNode::map(targetPath, std::move(function), std::move(bindings));
}

ActionNode ActionNode::flow(const std::string& dottedPath, OntoMath::Piecewise function,
                            MathBindings bindings) {
    ActionNode n;
    n.kind = Kind::Flow;
    n.path = PropertyPath::parse(dottedPath);
    n.mapFunction = std::move(function);
    n.bindings = std::move(bindings);
    return n;
}

ActionNode ActionNode::publish(const std::string& type, const std::string& subjectToken,
                               const std::string& objectToken) {
    ActionNode n;
    n.kind = Kind::Publish;
    n.eventType = type;
    n.publishSubject = subjectToken;
    n.publishObject = objectToken;
    return n;
}

ActionNode ActionNode::sequence(std::vector<ActionNode> children) {
    ActionNode n;
    n.kind = Kind::Sequence;
    n.children = std::move(children);
    return n;
}

ActionNode ActionNode::parallel(std::vector<ActionNode> children) {
    ActionNode n;
    n.kind = Kind::Parallel;
    n.children = std::move(children);
    return n;
}

ActionNode ActionNode::spawn(const std::string& conceptId, const std::string& spawnParentPath) {
    ActionNode n;
    n.kind = Kind::Spawn;
    n.conceptId = conceptId;
    if (!spawnParentPath.empty()) {
        n.spawnParentPath = PropertyPath::parse(spawnParentPath);
    }
    return n;
}

ActionNode ActionNode::create(int shapeKind, const std::string& createType,
                              std::vector<ActionNode> children) {
    ActionNode n;
    n.kind = Kind::Create;
    n.createShapeKind = shapeKind;
    n.createType = createType;
    n.children = std::move(children);
    return n;
}

ActionNode ActionNode::createFrom(const std::string& prototypePath, const std::string& id,
                                  std::vector<ActionNode> children) {
    ActionNode node = create();
    node.path = PropertyPath::parse(prototypePath);
    node.newbornId = id;
    node.children = std::move(children);
    return node;
}

ActionNode ActionNode::addProperty(const std::string& ownerPath,
                                   const std::string& propertyName,
                                   PropertyValue initial) {
    ActionNode n;
    n.kind = Kind::AddProperty;
    if (!ownerPath.empty()) n.path = PropertyPath::parse(ownerPath);
    n.propertyName = propertyName;
    n.operand = std::move(initial);
    return n;
}

ActionNode ActionNode::removeProperty(const std::string& ownerPath,
                                      const std::string& propertyName) {
    ActionNode n;
    n.kind = Kind::RemoveProperty;
    if (!ownerPath.empty()) n.path = PropertyPath::parse(ownerPath);
    n.propertyName = propertyName;
    return n;
}

ActionNode ActionNode::addElement(const std::string& containerToken,
                                  const std::string& elementToken) {
    ActionNode n;
    n.kind = Kind::AddElement;
    n.containerToken = containerToken;
    n.elementToken = elementToken;
    return n;
}

ActionNode ActionNode::removeElement(const std::string& containerToken,
                                     const std::string& elementToken) {
    ActionNode n;
    n.kind = Kind::RemoveElement;
    n.containerToken = containerToken;
    n.elementToken = elementToken;
    return n;
}

ActionNode ActionNode::destroy(const std::string& targetToken) {
    ActionNode n;
    n.kind = Kind::Destroy;
    n.elementToken = targetToken;
    return n;
}

ActionNode ActionNode::playAudio(const std::string& freqPath, const std::string& ampPath, const std::string& waveType) {
    ActionNode n;
    n.kind = Kind::PlayAudio;
    n.path = PropertyPath::parse(freqPath);
    n.input = PropertyPath::parse(ampPath);
    n.propertyName = waveType;
    return n;
}

ActionNode ActionNode::fileRead(const std::string& inputProp, const std::string& destProp) {
    ActionNode n;
    n.kind = Kind::FileRead;
    n.input = PropertyPath::parse(inputProp);
    n.path = PropertyPath::parse(destProp);
    return n;
}
ActionNode ActionNode::fileWrite(const std::string& pathProp, const std::string& contentProp) {
    ActionNode n;
    n.kind = Kind::FileWrite;
    n.path = PropertyPath::parse(pathProp);
    n.input = PropertyPath::parse(contentProp);
    return n;
}
ActionNode ActionNode::codecTransform(const std::string& codecOperation, const std::string& inputProp, const std::string& destProp) {
    ActionNode n;
    n.kind = Kind::CodecTransform;
    n.propertyName = codecOperation;
    n.input = PropertyPath::parse(inputProp);
    n.path = PropertyPath::parse(destProp);
    return n;
}

ActionNode ActionNode::writePixel(const std::string& facePath,
                                  const std::string& uPath,
                                  const std::string& vPath,
                                  const std::string& colorPath) {
    ActionNode n;
    n.kind = Kind::WritePixel;
    n.pixelFacePath = PropertyPath::parse(facePath);
    n.pixelUPath = PropertyPath::parse(uPath);
    n.pixelVPath = PropertyPath::parse(vPath);
    n.pixelColorPath = PropertyPath::parse(colorPath);
    return n;
}

ActionNode ActionNode::authorZone(const std::string& identifier,
                                  const std::string& kind,
                                  const std::string& ownerToken,
                                  const std::string& ownerKind) {
    ActionNode n;
    n.kind = Kind::AuthorZone;
    n.createType = identifier;
    n.propertyName = kind;
    n.elementToken = ownerToken;
    n.containerToken = ownerKind;
    return n;
}

ActionNode ActionNode::addRelation(const std::string& sourceToken,
                                  const std::string& targetToken,
                                  const std::string& relationType) {
    ActionNode n;
    n.kind = Kind::AddRelation;
    n.containerToken = sourceToken;
    n.elementToken = targetToken;
    n.propertyName = relationType;
    return n;
}

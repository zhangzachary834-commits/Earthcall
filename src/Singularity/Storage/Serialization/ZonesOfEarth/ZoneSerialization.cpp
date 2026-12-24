#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneStoreGraph.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "ConstructedBeing/Singular/Creation/SingularSetToSetCreation.hpp"
#include "ConstructedBeing/Singular/SingularPersistence.hpp"

#include "Singularity/OntoMath/Field.hpp"
#include "Singularity/Core/StringId.hpp"
#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.hpp"
#include "Singularity/Storage/Serialization/ConstructedBeing/ObjectSerialization.hpp"
#include "Singularity/Storage/Serialization/Relation/FormationSerialization.hpp"
#include "Singularity/Storage/Serialization/ZonesOfEarth/HomeSerialization.hpp"
#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Lexeme/Lexeme.hpp"
#include "Singularity/Language/LanguageSystem.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/FieldNode.hpp"
#include "Relation/Relation.hpp"
#include "ZonesOfEarth/HomesOfEarth/Home.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "Singularity/TransferPolicy.hpp"
#include <iostream>
#include <memory>
#include <string>
#include <unordered_set>
#include <utility>

extern MaterialManager materials;

std::string zoneIdFromJson(const nlohmann::json& zj) {
    if (zj.is_string()) return zj.get<std::string>();
    if (!zj.is_object()) return std::string{};
    return zj.value("identifier", zj.value("name", std::string{}));
}

// ------------------------------------------------------------------
// Zone object bag — on disk still `{"objects":[...]}` (the old World shape).
// ------------------------------------------------------------------
namespace {

std::unordered_set<const Object*> ancestorObjects(const Zone& zone) {
    std::unordered_set<const Object*> objects;
    const auto* manager = ZoneManager::live();
    if (!manager || zone.getParentZone().empty()) return objects;

    // A switched child borrows its ancestors' live pointers for presentation.
    // Serialize a definition only where it is held, never from that view.
    const Zone* parent = manager->withinOf(zone);
    std::unordered_set<const Zone*> visited{&zone};
    while (parent && visited.insert(parent).second) {
        for (const auto& object : parent->objects()) {
            if (object) objects.insert(object.get());
        }
        parent = manager->withinOf(*parent);
    }
    return objects;
}

} // namespace

nlohmann::json zoneObjectsToJson(const Zone& zone) {
    nlohmann::json j = nlohmann::json{};
    nlohmann::json arr = nlohmann::json::array();
    const auto inherited = ancestorObjects(zone);
    for (const auto& object : zone.objects()) {
        if (!object) continue;
        if (inherited.count(object.get()) &&
            !object->belongsToZone(zone.getIdentifier()) && !object->belongsToZone(zone.name())) {
            continue;
        }
        arr.push_back(*object);
    }
    j["objects"] = arr;
    return j;
}

void zoneObjectsFromJson(const nlohmann::json& j, Zone& zone) {
    SingularPersistence::CohortScope cohortScope;
    const nlohmann::json* arr = nullptr;
    if (j.contains("objects") && j["objects"].is_array()) arr = &j["objects"];
    else if (j.is_array()) arr = &j;
    if (!arr) return;
    for (const auto& oj : *arr) {
        std::string id;
        if (oj.contains("objectID") && oj["objectID"].is_string()) {
            id = oj["objectID"].get<std::string>();
        } else if (oj.contains("id") && oj["id"].is_string()) {
            id = oj["id"].get<std::string>();
        }
        std::shared_ptr<Object> obj = std::make_shared<Object>(id);
        from_json(oj, *obj);
        zone.addObject(std::move(obj));
    }

    // Re-link composition once every object exists. Elements are remembered by
    // identifier, so this pass is order-independent; an element that is not in
    // the Zone is simply not re-linked (composition is a covenant between
    // beings that are present, never a pointer to something absent).
    auto& owned = zone.getOwnedObjects();
    for (auto& holder : owned) {
        if (!holder || holder->getPendingElementIds().empty()) continue;
        for (const auto& id : holder->getPendingElementIds()) {
            for (auto& candidate : owned) {
                if (candidate && candidate.get() != holder.get() &&
                    candidate->getIdentifier() == id) {
                    holder->addElement(candidate.get());
                    break;
                }
            }
        }
        holder->getPendingElementIds().clear();
    }
}

namespace {
Zone::Scope scopeFromName(const std::string& name) {
    if (name == "Global") return Zone::Scope::Global;
    if (name == "World") return Zone::Scope::World;
    if (name == "Regional") return Zone::Scope::Regional;
    if (name == "UI") return Zone::Scope::UI;
    return Zone::Scope::Local;
}


std::string ownerIdForPersistence(const Zone& zone) {
    std::string relationalOwner;
    bool found = false;
    for (const auto& relation : zone.formation().relations().getAll()) {
        if (!relation || !relation->directed || relation->typeLabel() != "owned-by") continue;
        if (relation->a() != &zone && relation->aId() != zone.getIdentifier()) continue;
        const std::string target = relation->bId();
        if (target.empty()) continue;
        if (!found) {
            relationalOwner = target;
            found = true;
            continue;
        }
        if (relationalOwner != target) {
            std::cerr << "[ZoneSave] REFUSED to treat owned-by as a single owner for Zone '"
                      << zone.getIdentifier() << "': conflicting targets '"
                      << relationalOwner << "' and '" << target
                      << "'. Keeping the compatibility owner cache visible instead.\n";
            return zone.owner();
        }
    }
    return found ? relationalOwner : zone.owner();
}

} // namespace

// A Zone with a per-identity store (saves/zones/<id>/) is built from the
// store first, so a Person's own in-place edits — a moved position, a
// painted texture — survive re-loading an older World snapshot. That is
// the point of the store; see the comment at its call site in
// ZoneManager.cpp. But the store is a snapshot taken at some past moment,
// not a diff — a field the World authors LATER, which the store never
// captured, used to be silently dropped in favour of the raw C++ default
// rather than the World's authored value, because objects only ever came
// from ONE side or the other, never both.
//
// This merges per object, per field, by RFC 7386 JSON merge-patch
// (nlohmann::json::merge_patch): the World's authored JSON is the base,
// the store's object overlays it, and only fields the overlay actually
// specifies win. A field absent from the overlay — because it postdates
// the snapshot — falls through to the World's authored value instead of
// vanishing to a hardcoded default. An object the World added after the
// snapshot (no id in the store at all) is admitted fresh rather than
// dropped, since there is no "unsaved work" to protect here — this is the
// Zone's first appearance this run, its objects fresh out of
// makeZoneFromJson a moment ago, not yet ticked by any Law.
//
// ONLY safe here for exactly that reason. Deliberately NOT called from
// ZoneManager's findLive branch, and not safe to call there: a Zone kept
// LIVE from the running session may already carry Rete facts, selection
// state, and other runtime history that from_json (called again here on
// an "existing" match) knows nothing about and will silently drop —
// chess_click_geometry_test caught exactly this when it was tried
// (2026-09-07): every piece stopped registering isSelected after a click.
// unsaved_preserve_test also requires another file's snapshot of the same
// live Zone to introduce nothing of its own, which this function's
// new-object admission would violate there too. See faceColors' own fix
// in ObjectSerialization.cpp's to_json for the findLive-reachable case
// instead: making the field round-trip through every save means the store
// itself is correct from its first write, so no runtime merge is needed
// once a Zone is already live.
void mergeZoneObjectsFromJson(const nlohmann::json& j, Zone& zone) {
    const nlohmann::json* arr = nullptr;
    if (j.contains("objects") && j["objects"].is_array()) arr = &j["objects"];
    else if (j.is_array()) arr = &j;
    if (!arr) return;
    const nlohmann::json& worldObjects = *arr;
    auto& owned = zone.getOwnedObjects();
    for (const auto& oj : worldObjects) {
        std::string id;
        if (oj.contains("objectID") && oj["objectID"].is_string()) {
            id = oj["objectID"].get<std::string>();
        } else if (oj.contains("id") && oj["id"].is_string()) {
            id = oj["id"].get<std::string>();
        }
        if (id.empty()) continue;

        std::shared_ptr<Object> existing;
        for (auto& holder : owned) {
            if (holder && holder->getIdentifier() == id) { existing = holder; break; }
        }

        if (existing) {
            nlohmann::json merged = oj;
            merged.merge_patch(nlohmann::json(*existing));
            from_json(merged, *existing);
        } else {
            std::shared_ptr<Object> obj = std::make_shared<Object>(id);
            from_json(oj, *obj);
            zone.addObject(std::move(obj));
        }
    }

    // Re-link composition for anything newly admitted above — mirrors the
    // pass at the end of zoneObjectsFromJson.
    for (auto& holder : owned) {
        if (!holder || holder->getPendingElementIds().empty()) continue;
        for (const auto& elementId : holder->getPendingElementIds()) {
            for (auto& candidate : owned) {
                if (candidate && candidate.get() != holder.get() &&
                    candidate->getIdentifier() == elementId) {
                    holder->addElement(candidate.get());
                    break;
                }
            }
        }
        holder->getPendingElementIds().clear();
    }
}

// Zones as mathematical bounds (docs/plans/ZONES_AS_MATHEMATICAL_BOUNDS_PLAN_2026-09-23.md).
// Written ONLY when authored, so a Zone that authored none of it saves
// exactly as before; read only when present, so every older save loads
// unchanged. `parentZone` is `within`.
//   "dimensions": { "<axis>": "<property path>" }
//   "placement":  { "<axis>": number }
//   "extent":     { "field": <ScalarField>, "lo": number?, "hi": number? }
namespace {
void writeZoneBounds(const Zone& zone, nlohmann::json& zj) {
    nlohmann::json dims = nlohmann::json::object();
    for (const auto& [axis, path] : zone.dimensionAxes()) dims[axis] = path;
    if (!dims.empty()) zj["dimensions"] = dims;

    nlohmann::json placement = nlohmann::json::object();
    const std::string prefix = Zone::kPlacementPrefix;
    for (const auto& [id, value] : zone.dynamicProperties()) {
        const std::string& name = Earthcall::StringInterner::resolve(id);
        if (name.rfind(prefix, 0) != 0 || name.size() == prefix.size()) continue;
        double n = 0.0;
        if (propertyValueToNumber(value, n)) placement[name.substr(prefix.size())] = n;
    }
    if (!placement.empty()) zj["placement"] = placement;

    if (zone.extent()) {
        nlohmann::json extent;
        extent["field"] = zone.extent()->toJson();
        PropertyValue bound;
        double n = 0.0;
        if (zone.getDynamicProperty(Zone::kExtentLo, bound) && propertyValueToNumber(bound, n)) {
            extent["lo"] = n;
        }
        if (zone.getDynamicProperty(Zone::kExtentHi, bound) && propertyValueToNumber(bound, n)) {
            extent["hi"] = n;
        }
        zj["extent"] = extent;
    }
}

// Every OTHER authored property a Zone carries (e.g. an event's meaning,
// `meaning.object-clicked`, Zach 2026-10-05), under "authoredProperties" as
// Lexemes already store theirs. Before this, AddProperty on a Zone worked
// until Save Zone and then silently vanished. The bounds families above keep
// their own keys and are not repeated here.
bool isBoundsProperty(const std::string& name) {
    return name.rfind(Zone::kDimensionPrefix, 0) == 0 || name.rfind(Zone::kPlacementPrefix, 0) == 0 ||
           name == Zone::kExtentLo || name == Zone::kExtentHi;
}

void writeZoneAuthoredProperties(const Zone& zone, nlohmann::json& zj) {
    nlohmann::json authored = nlohmann::json::object();
    for (const auto& [id, value] : zone.dynamicProperties()) {
        const std::string& name = Earthcall::StringInterner::resolve(id);
        if (name.empty() || isBoundsProperty(name)) continue;
        authored[name] = propertyValueToJson(value);
    }
    if (!authored.empty()) zj["authoredProperties"] = std::move(authored);
}

void readZoneAuthoredProperties(Zone& zone, const nlohmann::json& zj) {
    if (!zj.contains("authoredProperties") || !zj["authoredProperties"].is_object()) return;
    for (auto it = zj["authoredProperties"].begin(); it != zj["authoredProperties"].end(); ++it) {
        if (isBoundsProperty(it.key())) continue;
        zone.setDynamicProperty(it.key(), propertyValueFromJson(it.value()));
    }
}

void readZoneBounds(Zone& zone, const nlohmann::json& zj) {
    if (zj.contains("dimensions") && zj["dimensions"].is_object()) {
        for (auto it = zj["dimensions"].begin(); it != zj["dimensions"].end(); ++it) {
            if (it.value().is_string()) {
                zone.setDynamicProperty(std::string(Zone::kDimensionPrefix) + it.key(),
                                        PropertyValue(it.value().get<std::string>()));
            }
        }
    }
    if (zj.contains("placement") && zj["placement"].is_object()) {
        for (auto it = zj["placement"].begin(); it != zj["placement"].end(); ++it) {
            if (it.value().is_number()) {
                zone.setDynamicProperty(std::string(Zone::kPlacementPrefix) + it.key(),
                                        PropertyValue(it.value().get<double>()));
            }
        }
    }
    if (zj.contains("extent") && zj["extent"].is_object()) {
        const auto& extent = zj["extent"];
        if (extent.contains("field") && extent["field"].is_object()) {
            zone.setExtent(OntoMath::ScalarField::fromJson(extent["field"]));
        }
        if (extent.contains("lo") && extent["lo"].is_number()) {
            zone.setDynamicProperty(Zone::kExtentLo, PropertyValue(extent["lo"].get<double>()));
        }
        if (extent.contains("hi") && extent["hi"].is_number()) {
            zone.setDynamicProperty(Zone::kExtentHi, PropertyValue(extent["hi"].get<double>()));
        }
    }
}
} // namespace

nlohmann::json zoneToJson(const Zone& zone) {
    nlohmann::json zj;
    zj["name"] = zone.name();
    zj["identifier"] = zone.getIdentifier();
    // Person ownership is relational truth. _ownerId remains a compatibility
    // cache for old saves and non-Person owners, but once a single directed
    // owned-by edge exists its target identity is what crosses persistence.
    // A Relation already bound to a Person therefore follows that same Person
    // when their address upgrades from display spelling to a stable DID.
    zj["owner"] = ownerIdForPersistence(zone);
    zj["parentZone"] = zone.getParentZone();
    zj["scope"] = zone.scopeName();
    nlohmann::json qualities = nlohmann::json::object();
    for (const auto& kv : zone.getQualities()) {
        qualities[kv.first] = kv.second;
    }
    zj["qualities"] = qualities;
    nlohmann::json del = nlohmann::json::object();
    for (const auto& kv : zone.getDeletability()) {
        del[kv.first] = kv.second;
    }
    zj["deletable"] = del;
    zj["world"] = zoneObjectsToJson(zone);
    if (!zone.storedSingulars().empty()) {
        zj["storedSingulars"] = nlohmann::json::array();
        for (const auto& being : zone.storedSingulars()) {
            auto record = SingularSetToSetCreation::storedToJson(*being);
            if (record.is_null()) throw std::runtime_error("stored Singular has no persistence codec");
            zj["storedSingulars"].push_back(std::move(record));
        }
    }
    writeZoneBounds(zone, zj);
    writeZoneAuthoredProperties(zone, zj);

    // The Zone's continuous field root used to exist live, participate in the
    // Formation, expose PropertyPaths, and then simply disappear from saves.
    // Persist the being itself — including its OntoMath ASTs and authored
    // dynamic properties — so a field that governs reality remains real
    // across the temporal boundary too.
    if (const auto* root = zone.spatialRoot()) {
        zj["spatialRoot"] = root->toJson();
    }

    if (!zone.additionalSpatialFields().empty()) {
        nlohmann::json fields = nlohmann::json::array();
        for (const auto& field : zone.additionalSpatialFields()) {
            if (field) fields.push_back(field->toJson());
        }
        if (!fields.empty()) zj["spatialFields"] = std::move(fields);
    }

    nlohmann::json lexemes = nlohmann::json::array();
    for (Singular* member : zone.formation().getMembers()) {

        auto* lexeme = dynamic_cast<Singularity::Language::Lexeme*>(member);
        if (!lexeme) continue;
        // Stored Lexemes have a complete codec record above. Emitting the
        // legacy projection too would overwrite restored typed references
        // with the old property decoder's monostate values on hydration.
        if (std::any_of(zone.storedSingulars().begin(), zone.storedSingulars().end(),
                        [&](const auto& stored) { return stored.get() == member; })) continue;
        nlohmann::json item = {
            {"id", lexeme->getIdentifier()},
            {"symbol", lexeme->getSymbol()}
        };
        nlohmann::json dyn = nlohmann::json::object();
        for (const auto& entry : lexeme->dynamicProperties()) {
            dyn[Earthcall::StringInterner::resolve(entry.first)] = propertyValueToJson(entry.second);
        }
        if (!dyn.empty()) {
            item["authoredProperties"] = std::move(dyn);
        }
        lexemes.push_back(item);

    }
    zj["lexemes"] = lexemes;
    zj["formationRelations"] = zone.formation().relations().toJson();

    // Paint lives on Material beings. Objects only store a materialId.
    // If those materials stay only in the session bag, loading another
    // save replaces them and Home comes back white. Carry the materials
    // this Zone/Home's objects name, so the identity file is the surface.
    nlohmann::json mats = nlohmann::json::array();
    std::unordered_set<std::string> seen;
    for (const auto& object : zj["world"]["objects"]) {
        const std::string mid = object.value("materialId", std::string{});
        if (mid.empty() || !seen.insert(mid).second) continue;
        if (auto m = materials.get(mid)) mats.push_back(m->toJson());
    }
    if (!mats.empty()) zj["materials"] = std::move(mats);

    if (TransferPolicy::instance().hasNonDefaultState()) {
        zj["transferPolicy"] = TransferPolicy::instance().toJson();
    }

    if (const auto* home = dynamic_cast<const Home*>(&zone)) {
        homeToJson(zj, *home);
    }
    return zj;
}

void applyZoneJson(Zone& zone, const nlohmann::json& zj, bool replaceObjects, bool restoreExistingLexemes) {
    if (!zj.is_object()) return;
    SingularPersistence::CohortScope cohortScope(true);
    if (zj.contains("materials")) {
        materials.mergeFromJson(zj["materials"]);
    }
    if (zj.contains("owner")) {
        zone.setOwner(zj.value("owner", std::string{}));
    }
    if (zj.contains("parentZone")) {
        zone.setParentZone(zj.value("parentZone", std::string{}));
    }
    if (zj.contains("scope") && zj["scope"].is_string()) {
        zone.setScope(scopeFromName(zj["scope"].get<std::string>()));
    }
    readZoneBounds(zone, zj);
    readZoneAuthoredProperties(zone, zj);
    if (zj.contains("qualities") && zj["qualities"].is_object()) {
        for (auto it = zj["qualities"].begin(); it != zj["qualities"].end(); ++it) {
            if (it.value().is_string()) {
                zone.setQuality(it.key(), it.value().get<std::string>());
            }
        }
    }
    if (zj.contains("deletable") && zj["deletable"].is_object()) {
        for (auto it = zj["deletable"].begin(); it != zj["deletable"].end(); ++it) {
            if (it.value().is_boolean()) {
                zone.setDeletable(it.key(), it.value().get<bool>());
            }
        }
    }

    // `replaceObjects=false` is the live-Zone merge used by loadState to
    // preserve unsaved work. The spatial FieldNode is live authored state too:
    // an older session snapshot must not rewind a Person's unsaved field/Law
    // edits. Fresh construction and explicit snapshot restoration use the
    // replacement path and may hydrate the persisted mathematical being.
    // Restore INTO the already-owned node rather than replacing its pointer so
    // Formation membership and lazily materialised PropertyRefs stay valid.
    if (replaceObjects && zj.contains("spatialRoot") && zj["spatialRoot"].is_object()) {
        if (auto* root = zone.spatialRoot()) root->applyJson(zj["spatialRoot"]);
    }

    if (replaceObjects) {
        zone.clearAdditionalSpatialFields();
        if (zj.contains("spatialFields") && zj["spatialFields"].is_array()) {
            for (const auto& fj : zj["spatialFields"]) {
                if (!fj.is_object()) continue;
                auto field = geom::FieldNode::fromJson(fj);
                if (field) zone.addSpatialField(std::move(field));
            }
        }
    }

    if (replaceObjects) {
        zone.clearOwnedObjects();
    }
    if (zone.getOwnedObjects().empty()) {
        if (zj.contains("world")) {
            zoneObjectsFromJson(zj["world"], zone);
        } else if (zj.contains("objects")) {
            zoneObjectsFromJson(zj, zone);
        }
    }
    if (zj.contains("storedSingulars")) {
        // Hydrate before stored graphs resolve source references. A second
        // relation pass must only rebind, never replay an older snapshot.
        hydrateZoneLexemes(zone, zj, restoreExistingLexemes);
        SingularSetToSetCreation::restoreStored(zone, zj["storedSingulars"], replaceObjects, restoreExistingLexemes);
    } else {
        if (replaceObjects) zone.clearStoredSingulars();
        hydrateZoneLexemes(zone, zj, restoreExistingLexemes);
    }
    // A non-empty zone here can mean two different things this function
    // cannot tell apart from replaceObjects alone: a Zone kept LIVE from the
    // running session (unsaved_preserve_test: another file's snapshot of the
    // same Zone must NOT touch it), or a Zone just hydrated from its identity
    // store a moment ago (where the World's later authoring SHOULD fill in
    // fields the store never captured — see mergeZoneObjectsFromJson).
    // Those callers are distinguishable at the call site, not here, so the
    // merge is invoked explicitly by ZoneManager's identity-store branch
    // rather than folded into this general-purpose function.
    // Bug #7: this used to be nested in the empty-objects branch above, so
    // a Zone that already held objects (kept live, or just hydrated from
    // the store) could never receive its relation graph or lexemes. Now
    // idempotent (see applyFormationRelations), it always runs.
    applyFormationRelations(zone, zj);
    if (zj.contains("transferPolicy")) {
        TransferPolicy::instance().loadFromJson(zj["transferPolicy"]);
    }
    if (auto* home = dynamic_cast<Home*>(&zone)) {
        homeFromJson(zj, *home);
    }
}

std::shared_ptr<Zone> makeZoneFromJson(const nlohmann::json& zj, bool restoreExistingLexemes) {
    // Identity, not display: MUST agree with zoneIdFromJson, the same
    // resolution every admission/dedup check in ZoneManager.cpp uses to
    // ask "is a Zone with this id already live?" Before this fix, this
    // function preferred "name" while zoneIdFromJson preferred
    // "identifier" — a record whose two fields differed (the common case
    // once identity/name are actually distinct concepts, e.g. the
    // BasicPixelChanger/"Basic Pixel Changer" case, or the
    // Basic2DButtonZone/"Basic 2D Button Zone" one that surfaced this)
    // could never be recognized as already-live, so every load of a
    // World naming it minted a fresh duplicate live Zone object sharing
    // the same eventual getIdentifier() as one already there — exactly
    // the ambiguity applyMatterFlatBuffer's Invariant 3 refusal surfaced.
    const std::string identifier = zoneIdFromJson(zj);
    const std::string safeIdentifier = identifier.empty() ? "Untitled Zone" : identifier;
    const std::string displayName = zj.value("name", safeIdentifier);
    std::string kind;
    if (zj.contains("qualities") && zj["qualities"].is_object()) {
        kind = zj["qualities"].value("kind", std::string{});
    }
    if (kind.empty()) kind = zj.value("kind", std::string{});
    const bool dwelling = (kind == Zone::kHomeKind || kind == Zone::kCommunityHomeKind
                           || safeIdentifier == "Home" || zj.value("being", std::string{}) == "home");
    std::shared_ptr<Zone> zone = dwelling
        ? std::shared_ptr<Zone>(std::make_shared<Home>(safeIdentifier, "strict"))
        : std::make_shared<Zone>(safeIdentifier, "strict");
    if (!displayName.empty() && displayName != safeIdentifier) {
        zone->setName(displayName);
    }
    applyZoneJson(*zone, zj, true, restoreExistingLexemes);
    return zone;
}

// Only qualify borrowed Objects whose actual owner can be witnessed.
// The original id remains the member name. This is no copy of the work.
nlohmann::json ZoneStoreGraph::document(const Zone& holder,const Roster& zones) {
    auto doc=zoneToJson(holder);
    if (!doc.contains("storedSingulars")) return doc;
    size_t i=0;
    for (const auto& being:holder.storedSingulars()) {
        auto& record=doc.at("storedSingulars").at(i++);
        if (record.at("codec")!="formation") continue;
        const auto& group=static_cast<const Formation&>(*being);
        for (auto* member:group.getMembers()) {
            auto* obj=dynamic_cast<Object*>(member);
            if (!obj) continue;
            const Zone* owner=nullptr;
            for (const auto& z:zones) if (z) {
                for (const auto& item:z->getOwnedObjects()) if (item.get()==obj) {
                    if (owner && owner!=z.get())
                        throw std::runtime_error("Ambiguous Formation member source: "+obj->getIdentifier());
                    owner=z.get();
                }
            }
            if (!owner || owner==&holder) continue;
            const auto id=obj->getIdentifier(), from=owner->getIdentifier();
            if (id.empty() || from.empty() ||
                std::count_if(zones.begin(),zones.end(),[&](const auto& z){return z && z->getIdentifier()==from;})!=1 ||
                std::count_if(owner->objects().begin(),owner->objects().end(),[&](const auto& o){return o && o->getIdentifier()==id;})!=1 ||
                std::count_if(group.getMembers().begin(),group.getMembers().end(),[&](auto* m){return m && m->getIdentifier()==id;})!=1)
                throw std::runtime_error("Cannot uniquely persist borrowed Formation member: "+id);
            record["memberZones"][id]=from;
        }
    }
    return doc;
}

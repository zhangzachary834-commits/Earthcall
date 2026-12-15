#include "ZonesOfEarth/ZoneManager.hpp"
#include "Law.hpp"
#include "ConstructedBeing/Singular/Creation/SingularSetToSetCreation.hpp"
#include "Identity/FirstMoverRegister.hpp"
#include "Identity/PersonPresence.hpp"
#include <string_view>

#include "ConstructedBeing/Singular/Property/ComputedProperty.hpp"
#include "Universe.hpp"
#include "LawAuditLogger.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"

#include <GLFW/glfw3.h>  // at top of file

#include <algorithm>
#include <atomic>
#include <cstdio>
#include <charconv>
#include <random>
#include <stdexcept>
#include <string_view>
#include <iterator>
#include <cstdint>
#include <limits>
#include <optional>
#include <unordered_set>

#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Person/Person.hpp"
#include "MathBinding.hpp"

namespace {
bool isPersonMotionProperty(const std::string& property) {
    return property == "position" || property == "velocity" ||
           property == "acceleration";
}

bool writesPersonsMotionWithoutActuationConsent(const ActionNode& action,
                                                Singular& subject,
                                                bool childrenOnNewborn = false) {
    // Constitutional boundary on positive body/location writes. A Law may
    // still read location to author a restriction such as "leave this private
    // area"; this scan visits destinations, not condition paths or inputs.
    const auto motionWrite = [&](const PropertyPath& destination,
                                 const std::string& namedProperty = std::string()) {
        // A Create child's plain path writes the newborn Object; its
        // qualified path can still reach a Person outside the newborn.
        if (childrenOnNewborn &&
            (destination.segments.empty() || destination.segments[0].empty() ||
             destination.segments[0][0] != '@')) return false;
        std::size_t startIndex = 0;
        Singular* bearer = resolveLawRoot(subject, destination, startIndex);
        const auto* person = dynamic_cast<const Person*>(bearer);
        if (!person) return false;
        const std::string& property = namedProperty.empty()
            ? (startIndex < destination.segments.size()
                ? destination.segments[startIndex] : namedProperty)
            : namedProperty;
        // Authorship records who originated the Law. It cannot testify that
        // this Person consents to this particular firing now. No Law
        // actuation-consent evidence exists yet, so this boundary refuses.
        return isPersonMotionProperty(property);
    };

    switch (action.kind) {
        case ActionNode::Kind::Set:
        case ActionNode::Kind::Add:
        case ActionNode::Kind::Scale:
        case ActionNode::Kind::Lerp:
        case ActionNode::Kind::Drive:
        case ActionNode::Kind::Map:
        case ActionNode::Kind::Flow:
            if (motionWrite(action.path)) return true;
            break;
        case ActionNode::Kind::RemoveProperty:
            // Removing a registered Property clears its slot. Clearing a
            // Person's motion Property is a motion write, including when the
            // Law's subject is someone else and the owner path is qualified.
            if (motionWrite(action.path, action.propertyName)) return true;
            break;
        default:
            break;
    }
    for (const ActionNode& child : action.children) {
        if (writesPersonsMotionWithoutActuationConsent(
                child, subject,
                childrenOnNewborn || action.kind == ActionNode::Kind::Create)) return true;
    }
    return false;
}

std::vector<std::string> formationMemberIds(const Formation& formation) {
    std::vector<std::string> ids;
    for (const auto* member : formation.getMembers()) {
        if (member) ids.push_back(member->getIdentifier());
    }
    return ids;
}
}

nlohmann::json Law::ApplicationRecord::toJson() const {
    // The node trace travels with the record: "Applied" says the branch was
    // reached, and this says what came of it. A reader that sees Applied with
    // every node's `wrote` false is looking at a law that did nothing, and
    // now it can tell.
    nlohmann::json nodes = nlohmann::json::array();
    for (const auto& node : trace.nodes) {
        nlohmann::json entry{{"action", node.actionName}, {"wrote", node.wrote}};
        if (!node.path.empty()) entry["path"] = node.path;
        if (!node.wrote) {
            entry["reason"] = node.note.empty()
                                  ? std::string(ActionNode::reasonName(node.reason))
                                  : node.note;
        }
        nodes.push_back(std::move(entry));
    }
    nlohmann::json record{
        {"timestamp", timestamp},
        {"lawId", lawId},
        {"targetId", targetId},
        {"result", Law::resultName(result)},
        {"changed", changedSomething()},
        {"conditions", conditionDescriptions},
        {"actions", actionDescriptions},
        {"nodes", nodes}
    };
    if (!refusalReason.empty()) record["refusalReason"] = refusalReason;
    return record;
}

Law::Law(const std::string& name)
    : _name(name) {
    initializeLawIdentity();
}

Law::Law(const std::string& name, const std::vector<Singular*>& authors)
    : _name(name) {
    initializeLawIdentity();
    setAuthors(authors);
}

namespace {
std::atomic<unsigned long long> g_nextLawId{1};

// A new Law gets its own opaque 128-bit history lineage. This is NOT its
// author-facing identifier, its world filename, or its Zone jurisdiction.
// It is minted once at construction and restored from saved Law JSON.
std::string mintDurableHistoryLineage() {
    static constexpr char hex[] = "0123456789abcdef";
    std::random_device entropy;
    std::string lineage = "law-history-";
    lineage.reserve(lineage.size() + 32);
    for (int i = 0; i < 16; ++i) {
        unsigned char byte = static_cast<unsigned char>(entropy());
        if (i == 6) byte = static_cast<unsigned char>((byte & 0x0f) | 0x40); // v4
        if (i == 8) byte = static_cast<unsigned char>((byte & 0x3f) | 0x80); // variant
        lineage.push_back(hex[byte >> 4]);
        lineage.push_back(hex[byte & 0x0f]);
    }
    return lineage;
}

bool validDurableHistoryLineage(const std::string& lineage) {
    constexpr std::string_view prefix = "law-history-";
    if (lineage.size() != prefix.size() + 32 ||
        lineage.compare(0, prefix.size(), prefix) != 0) return false;
    for (std::size_t i = prefix.size(); i < lineage.size(); ++i) {
        const char c = lineage[i];
        if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) return false;
    }
    return lineage[prefix.size() + 12] == '4' &&
           (lineage[prefix.size() + 16] == '8' ||
            lineage[prefix.size() + 16] == '9' ||
            lineage[prefix.size() + 16] == 'a' ||
            lineage[prefix.size() + 16] == 'b');
}

// A restored law id advances the fresh counter past itself — otherwise the
// next authored law collides with a loaded one and LawManager::add silently
// discards it (the register would "blur").
// Pure high-water calculation: rejected world loads must not permanently
// consume generated Law IDs, especially the exhausted sentinel.
std::optional<unsigned long long> nextLawIdAfterRestoring(const std::string& id) {
    constexpr std::string_view prefix = "law-";
    if (id.compare(0, prefix.size(), prefix) != 0) return std::nullopt;
    const char* first = id.data() + prefix.size();
    const char* last = id.data() + id.size();
    if (first == last) return std::nullopt;
    unsigned long long n = 0;
    const auto parsed = std::from_chars(first, last, n);
    // Only a complete decimal suffix reserves generated IDs. law-(max-1)
    // reserves max as the exhausted sentinel; law-max cannot advance.
    if (parsed.ec != std::errc{} || parsed.ptr != last ||
        n == std::numeric_limits<unsigned long long>::max()) return std::nullopt;
    return n + 1;
}

void claimLawIdAtLeast(const std::string& id) {
    const auto required = nextLawIdAfterRestoring(id);
    if (!required) return;
    unsigned long long current = g_nextLawId.load();
    while (*required > current &&
           !g_nextLawId.compare_exchange_weak(current, *required)) {
    }
}
} // namespace

void Law::initializeLawIdentity() {
    // Reserve a fresh identifier without allowing unsigned wraparound.
    // Once the sequence is exhausted, fail closed instead of minting law-0
    // or reusing a historical identifier.
    unsigned long long next = g_nextLawId.load();
    while (true) {
        if (next == std::numeric_limits<unsigned long long>::max()) {
            throw std::overflow_error("Generated Law identifiers exhausted");
        }
        if (g_nextLawId.compare_exchange_weak(next, next + 1)) break;
    }
    _lawId = "law-" + std::to_string(next);
    _durableHistoryLineage = mintDurableHistoryLineage();
    nameGroupFormations();
}

void Law::forkDurableHistoryLineage() {
    // Explicit authored fork: preserve the original Law's history, but do not
    // claim its records as the new Law's. Save As without a fork retains lineage.
    _durableHistoryLineage = mintDurableHistoryLineage();
}

void Law::setLawIdentifier(const std::string& id) {
    if (id.empty()) return;
    _lawId = id;
    claimLawIdAtLeast(_lawId);
    nameGroupFormations();
}

// The three groups are beings, so they need names a Person can write, not the
// generated `formation-N` that changes every run. Called from all three places
// the law id is decided — construction, load, and setLawIdentifier — because
// an id decided anywhere must carry its formations' names with it.
void Law::nameGroupFormations() {
    _authors.setIdentifier(_lawId + ".authors");
    _conditions.setIdentifier(_lawId + ".conditions");
    _targets.setIdentifier(_lawId + ".targets");
}

void Law::setName(const std::string& name) {
    _name = name.empty() ? "Law" : name;
}

void Law::addAuthor(Singular& author) {
    _authors.addMember(&author);
    recordProvenance("authored-by", *this, author, true, 1.0f);
    Singular::notifyPropertyChanged(this, "authors");
}

void Law::setAuthors(const std::vector<Singular*>& authors) {
    _authors.clear();
    for (auto* author : authors) {
        if (author) addAuthor(*author);
    }
    Singular::notifyPropertyChanged(this, "authors");
}

void Law::addConditionSubject(Singular& subject) {
    _conditions.addMember(&subject);
}

void Law::addConditionRelation(const std::shared_ptr<Relation>& relation) {
    _conditions.addRelation(relation);
}

void Law::clearConditionFormation() {
    _conditions.clear();
}

void Law::addTarget(Singular& target) {
    _targets.addMember(&target);
    recordProvenance("targets", *this, target, true, 1.0f);
    Singular::notifyPropertyChanged(this, "targets");
}

void Law::clearTargets() {
    _targets.clear();
    Singular::notifyPropertyChanged(this, "targets");
}

std::shared_ptr<Relation> Law::recordProvenance(const std::string& type,
                                                const Singular& a,
                                                const Singular& b,
                                                bool directed,
                                                float weight) {
    auto relation = std::make_shared<Relation>(type, a, b, directed, weight);
    _provenance.add(relation);
    return relation;
}

void Law::addCondition(const std::string& description,
                       ConditionPredicate predicate,
                       bool required) {
    _conditionPredicates.push_back(Condition{description, std::move(predicate), required});
}

void Law::clearConditions() {
    _conditionPredicates.clear();
}

bool Law::conditionsSatisfied(const Singular& target) const {
    if (_conditionPredicates.empty()) return true;

    ECA::Event event;
    event.type = "law-evaluate";
    event.subject = const_cast<Singular*>(&target);
    

    bool anySatisfied = false;
    for (const auto& condition : _conditionPredicates) {
        if (!condition.predicate) {
            if (condition.required && _conditionMode == ConditionMode::All) return false;
            continue;
        }

        const bool passed = condition.evaluate(event, target);
        anySatisfied = anySatisfied || passed;

        if (_conditionMode == ConditionMode::All && condition.required && !passed) {
            return false;
        }
        if (_conditionMode == ConditionMode::Any && passed) {
            return true;
        }
    }

    return _conditionMode == ConditionMode::All ? true : anySatisfied;
}

void Law::addAction(const std::string& description, ECA::ActionExecutor action) {
    _actions.push_back(Action{description, std::move(action)});
}

void Law::clearActions() {
    _actions.clear();
}

std::uint64_t Law::s_textRevision = 0;

void Law::setConditionModel(ConditionModel model) {
    _conditionModel = std::move(model);
    ++_conditionRevision;
    bumpTextRevision();
    recompile();
}

void Law::setActionModel(ActionModel model) {
    _actionModel = std::move(model);
    bumpTextRevision();
    recompile();
}

// Models are primary; the compiled ECA slots are derived. Only slots owned by
// a model are cleared — first-mover closures registered directly through
// addCondition/addAction survive untouched on model-less laws.
void Law::recompile() {
    _compiledGates.clear();
    _writesQualifiedRoots = false;
    if (_conditionModel) {
        _conditionPredicates.clear();
        addCondition(_conditionModel->describe(), _conditionModel->compile());
        
        std::vector<const ConditionNode*> gates;
        _conditionModel->collectHoistableGates(gates);
        for (const auto* gate : gates) {
            _compiledGates.push_back(gate->compile());
        }
    }
    if (_actionModel) {
        _actions.clear();
        addAction(_actionModel->describe(), _actionModel->compile());

        std::vector<PropertyPath> writes;
        _actionModel->collectPaths(writes);
        for (const PropertyPath& w : writes) {
            if (!w.segments.empty() && !w.segments.front().empty() &&
                w.segments.front()[0] == '@') {
                _writesQualifiedRoots = true;
                break;
            }
        }
    }
    rebuildRequiredProperties();
}

// The law's text names the vocabulary it needs; this reads it off once, at
// the same moment the closures are derived, so the per-tick sweep never pays
// to re-derive it.
void Law::rebuildRequiredProperties() {
    _requiredProperties.clear();

    std::vector<PropertyPath> paths;
    if (_conditionModel) _conditionModel->collectPaths(paths);
    if (_actionModel) _actionModel->collectPaths(paths);

    for (const auto& path : paths) {
        if (path.segments.empty()) continue;
        const std::string& root = path.segments.front();
        // Qualified roots address someone else; reserved time paths address
        // the clock. Neither is a claim about the subject.
        if (root.empty() || root[0] == '@' || root == "time") continue;
        if (std::find(_requiredProperties.begin(), _requiredProperties.end(), root) ==
            _requiredProperties.end()) {
            _requiredProperties.push_back(root);
        }
    }
}

// Does this being carry a property by this name, at all?
//
// Named once because TWO things now ask it: couldApplyTo below, and the
// vocabulary index the sweep is narrowed by (LawManager::refreshVocabularyIndex,
// FORMATION_RETE.md §8 rung 2). If the index tested membership even slightly
// differently — only the dynamic map, say — it would omit beings the filter
// would have kept, and an omitted candidate is a law that goes deaf with
// nothing reported. Widen where uncertain, never narrow: PROPHETIC_RETE.md §2.
//
// Same reasoning as ReteNetwork::alphaFeedsAnyBeta, which its header calls
// "named once so backfill and propagation cannot drift apart."
bool beingCarriesProperty(const Singular& being, const std::string& name) {
    Singular& b = const_cast<Singular&>(being);
    if (b.findProperty(name)) return true;
    // Authored properties are as real as first-mover ones: a law that reads a
    // granted `warmth` must still reach the beings a previous law granted it to.
    PropertyValue ignored;
    if (b.getDynamicProperty(name, ignored)) return true;

    // A PROPERTY'S NAME MAY ITSELF BE DOTTED, and this is where that bites.
    //
    // rebuildRequiredProperties stores a path's ROOT segment — `shape` for
    // `shape.fillet` — but Object registers the property under the whole dotted
    // name (`shape.fillet`, `shape.r`, `shape.kind`; ObjectProperties.cpp).
    // There is no property called `shape`. So an exact-name test answered NO
    // for every being in the world, couldApplyTo rejected all of them, and any
    // law on the SWEEP path that touched `shape.*` — in its condition or, just
    // as easily, in its action — reached nobody at all. Silently: the law was
    // registered, enabled, authored, and its condition was satisfiable.
    //
    // ConditionModel::compileToRete already hit this exact bug on the alpha
    // path and fixed it there with a `rootOf` helper, whose comment says "any
    // condition over a shape parameter matched nothing at all". The sweep half
    // was never given the same treatment. Found by gate_hoist_test §B.
    //
    // Matching the root WIDENS — a being with `shape.r` now answers yes to
    // `shape` — which is the only safe direction (PROPHETIC_RETE.md §2), and
    // couldApplyTo is a candidate filter that lawGetValue re-checks anyway.
    const std::string prefix = name + ".";
    for (Property* prop : b.listProperties()) {
        if (!prop) continue;
        const std::string& propName = prop->name();
        if (propName.size() > prefix.size() &&
            propName.compare(0, prefix.size(), prefix) == 0) {
            return true;
        }
    }
    return false;
}

bool Law::couldApplyTo(Singular& being) const {
    // No stated requirements = no filter. A law of pure kind-tests or pure
    // quantification really is about every being, and must keep sweeping.
    for (const std::string& name : _requiredProperties) {
        if (!beingCarriesProperty(being, name)) return false;
    }
    return true;
}

std::shared_ptr<Law> Law::fromJson(const nlohmann::json& j) {
    auto law = std::make_shared<Law>(j.value("name", std::string("Law")));
    // Preserve saved identity so provenance/Rete bindings keep meaning across
    // loads. (Guarding the fresh-id counter against restored ids is the world
    // loader's concern, as is reattaching authors/targets by identifier —
    // until authors are reattached the law stays Unauthored and cannot fire.)
    if (j.contains("id")) {
        law->_lawId = j["id"].get<std::string>();
        law->nameGroupFormations();
        claimLawIdAtLeast(law->_lawId);   // fresh ids stay fresh after loads
    }
    // Legacy saves have no lineage: mint a fresh one, but NEVER infer that
    // an unscoped identifier-keyed JSONL file belongs to it. Legacy history
    // remains on disk for explicit provenance-aware migration.
    if (j.contains("durableHistoryLineage")) {
        if (!j["durableHistoryLineage"].is_string() ||
            !validDurableHistoryLineage(j["durableHistoryLineage"].get<std::string>()))
            throw std::invalid_argument("Invalid Law durable-history lineage");
        law->_durableHistoryLineage = j["durableHistoryLineage"].get<std::string>();
    }
    law->setEnabled(j.value("enabled", true));
    // CLAMPED, deliberately. A save file is authored text like any other, and
    // the authority ceiling is the one thing authored text may never raise —
    // otherwise the anti-tyranny guarantee is a single hand-edited integer
    // away from meaningless. First movers receive their level through
    // grantAuthority at construction, in code, and never through here.
    law->setAuthorityLevel(j.value("authority", 0));
    law->setActivation(static_cast<Activation>(j.value("activation", 0)));
    law->setScope(static_cast<Scope>(j.value("scope", 0)));
    law->setDrives(j.value("drives", false));
    law->setRetrigger(static_cast<Retrigger>(j.value("retrigger", 0)));
    law->setConditionMode(j.value("conditionMode", std::string("all")) == "any"
                              ? ConditionMode::Any
                              : ConditionMode::All);
    if (j.contains("conditionModel")) {
        law->setConditionModel(ConditionNode::fromJson(j["conditionModel"]));
    }
    if (j.contains("actionModel")) {
        law->setActionModel(ActionNode::fromJson(j["actionModel"]));
    }
    // Authored compiler/root vocabulary lives on ordinary Laws too. Preserve
    // their granted properties through the same typed codec used by Objects.
    if (j.contains("authoredProperties") && j["authoredProperties"].is_object()) {
        for (auto it = j["authoredProperties"].begin(); it != j["authoredProperties"].end(); ++it)
            law->setDynamicProperty(it.key(), propertyValueFromJson(it.value()));
    }
    // The law's descent, restored. `toJson` has always written provenance and
    // this never read it back, so "synthesized-from" — the whole record of
    // which laws a higher law was made out of — survived exactly until the
    // next load. Authors and targets are still reattached by the world loader
    // (they are live members, not recorded edges); this is the ANCESTRY, and
    // it is recorded by identifier, so it restores here on its own.
    if (j.contains("provenance")) {
        law->_provenance.loadFromJson(j["provenance"], [law](const std::string& id) -> Singular* {
            if (id == law->getIdentifier()) return law.get();
            for (Singular* being : Universe::instance().beings()) {
                if (being && being->getIdentifier() == id) return being;
            }
            return nullptr;
        });
    }
    return law;
}

bool Law::hasAuthorityOver(const Law& other) const {
    if (this == &other) return false;

    // 1. Check directed reachability in Universe relations for "authority-over"
    std::unordered_set<const Singular*> visited;
    std::vector<const Singular*> queue;
    queue.push_back(this);
    visited.insert(this);

    auto allRelations = Universe::instance().relations();
    while (!queue.empty()) {
        const Singular* curr = queue.back();
        queue.pop_back();

        for (const auto* r : allRelations) {
            if (!r) continue;
            if (r->type == "authority-over" || (r->getTypeLexeme() && r->typeLabel() == "authority-over")) {
                if (r->a() == curr && r->b()) {
                    if (r->b() == &other) return true;
                    if (visited.insert(r->b()).second) {
                        queue.push_back(r->b());
                    }
                }
            }
        }
    }

    // 2. Fallback to legacy _authorityLevel when neither is connected in DAG
    return _authorityLevel > other.authorityLevel();
}

bool Law::hasEqualOrHigherStandingThan(const Law& other) const {
    if (this == &other) return true;
    if (hasAuthorityOver(other)) return true;
    if (other.hasAuthorityOver(*this)) return false;

    // Horizontal peers with no DAG relation
    return _authorityLevel >= other.authorityLevel();
}

Law::ApplicationResult Law::applyTo(Singular& target) {
    return applyToImpl(target, false);
}

Law::ApplicationResult Law::applyToAfterConditions(Singular& target) {
    return applyToImpl(target, true);
}

Law::ApplicationResult Law::applyToImpl(
    Singular& target, bool conditionsAlreadySatisfied) {
    ApplicationResult result = ApplicationResult::Applied;
    ActionNode::Trace trace;

    // When the target is itself a Law, this application is a METALAW — and
    // the Singularity-grounded ceiling applies: lower authority may not
    // govern higher. This single check is what keeps the civic order from
    // collapsing into either chaos or tyranny.
    const Law* targetLaw = dynamic_cast<const Law*>(&target);
    const Zone* targetZone = dynamic_cast<const Zone*>(&target);

    const bool lacksPersonMotionConsent = _actionModel &&
        writesPersonsMotionWithoutActuationConsent(*_actionModel, target);
    bool violatesKernelBoundary = lacksPersonMotionConsent;
    bool personMotionRefused = false;
    if (_actionModel) {
        std::vector<PropertyPath> paths;
        _actionModel->collectPaths(paths);

        for (const auto& p : paths) {
            if (p.segments.empty()) continue;
            const std::string& root = p.segments.front();

            // 3. Zone Exit Lock Rejection: Nobody can be locked in a zone against their will.
            if (targetZone) {
                if (root == "canExit") {
                    violatesKernelBoundary = true;
                    break;
                }
                // Local Ourverse gathering: no one may own it. Owner is
                // already read-only on Zone; this refuses any write path
                // that would seat a Singular over the gathering place.
                if (targetZone->isOurverseGathering() && root == "owner") {
                    violatesKernelBoundary = true;
                    break;
                }
            }
        }
    }

    bool selfAuthorityElevation = false;
    if (_actionModel) {
        std::vector<PropertyPath> paths;
        _actionModel->collectPaths(paths);
        for (const auto& p : paths) {
            if (p.segments.empty()) continue;
            std::size_t startIdx = 0;
            Singular* bearer = resolveLawRoot(target, p, startIdx);
            const Law* destLaw = dynamic_cast<const Law*>(bearer);
            if (!destLaw && targetLaw && startIdx == 0) destLaw = targetLaw;
            const std::string& propSeg = (startIdx < p.segments.size()) ? p.segments[startIdx] : p.segments.front();
            if (propSeg == "authorityLevel" || propSeg == "authority" || propSeg == "authorityOver" || propSeg == "isFirstMover") {
                if (!destLaw || destLaw == this || !hasAuthorityOver(*destLaw)) {
                    selfAuthorityElevation = true;
                    break;
                }
            }
        }
    }

    if (!_enabled) {
        result = ApplicationResult::Disabled;
    } else if (!isAuthored()) {
        result = ApplicationResult::Unauthored;
    } else if (targetLaw && !hasEqualOrHigherStandingThan(*targetLaw)) {
        result = ApplicationResult::AuthorityDenied;
    } else if (selfAuthorityElevation) {
        result = ApplicationResult::AuthorityDenied;
    } else if (violatesKernelBoundary) {
        result = ApplicationResult::AuthorityDenied;
        personMotionRefused = lacksPersonMotionConsent;
    } else if (_jurisdiction && !_jurisdiction->containsBeing(target)) {
        result = ApplicationResult::AuthorityDenied;
    } else if (!conditionsAlreadySatisfied && !conditionsSatisfied(target)) {
        result = ApplicationResult::ConditionsFailed;
        const std::string message = "Law \"" + getIdentifier() + "\" applied to \"" +
                                    target.getIdentifier() + "\" - CONDITIONS FAILED";
        const nlohmann::json details = {
            {"lawId", getIdentifier()},
            {"targetId", target.getIdentifier()},
            {"result", "ConditionsFailed"}
        };
        ECA::LawAuditLogger::instance().logForLaw(durableHistoryLineage(), "LAW", message, details);
        if (ECA::LawAuditLogger::instance().wouldLog("LAW")) {
            ECA::LawAuditLogger::instance().log("LAW", message, details);
        }
    } else if (_actions.empty()) {
        result = ApplicationResult::NoAction;
        const std::string message = "Law \"" + getIdentifier() + "\" applied to \"" +
                                    target.getIdentifier() + "\" - NO ACTIONS";
        const nlohmann::json details = {
            {"lawId", getIdentifier()},
            {"targetId", target.getIdentifier()},
            {"result", "NoAction"}
        };
        ECA::LawAuditLogger::instance().logForLaw(durableHistoryLineage(), "LAW", message, details);
        if (ECA::LawAuditLogger::instance().level() == ECA::LawAuditLogger::Level::Verbose) {
            ECA::LawAuditLogger::instance().log("LAW", message, details);
        }
    } else {
        ECA::Event event;
        event.type = "law-apply";
        event.subject = &target;
        event.object = this;
        

        // time.sinceApplied context: t=0 is when this law began holding for
        // this subject (continuous edge, or drive-session start); a plain
        // one-shot application begins NOW. The scope RESTORES rather than
        // clears, so a law applied from within another law's action hands
        // back the outer onset instead of erasing it.
        std::optional<Universe::OnsetScope> onsetScope;
        if (Universe::instance().hasClock()) {
            onsetScope.emplace(hasOnset(&target) ? onsetFor(&target)
                                                 : Universe::instance().now());
        }

        // Arm the trace and ambient execution policy context: every action node
        // reports into the trace and inherits this Law as authorizingLaw.
        ActionNode::TraceScope traceScope;
        TransferPolicy::ExecutionScope policyExecScope(this, &target);
        SingularSetToSetCreation::AuthorScope creationAuthors(_authors.getMembers());
        for (const auto& action : _actions) {
            action.run(event, target);
        }
        trace = traceScope.trace();

        // A law whose actions are hard-coded CLOSURES (the first-mover lane,
        // registered through addAction rather than compiled from a model) has
        // nothing to report into the trace — the closure is opaque. Silence
        // from an unobservable action is not evidence it did nothing, so it
        // is recorded as fired-and-effective. Only model-derived actions can
        // honestly claim to have written nothing.
        if (!_actionModel && !_actions.empty() && trace.nodes.empty()) {
            trace.nodes.push_back(ActionNode::NodeOutcome{
                "FirstMover", {}, true, PropertyPath::PathResult::Ok, {}});
        }
    }

    _applicationLog.push_back(makeRecord(&target, result));
    _applicationLog.back().trace = trace;
    if (personMotionRefused) {
        _applicationLog.back().refusalReason =
            "positive Person body/location write refused: no verified signed actuation consent";
    }

    if (result == ApplicationResult::Applied) {
        // Report what the NODES did, not merely that we got here. A law whose
        // every write failed used to log SUCCESS; now it says so, names the
        // first reason, and the record carries the rest.
        const bool wrote = trace.anyWrote();
        if (wrote) {
            for (const auto& node : trace.nodes) {
                if (node.wrote && !node.path.empty()) {
                    for (auto* author : _authors.getMembers()) {
                        if (author) {
                            target.addStakeholder(node.path, author->getIdentifier(), getIdentifier(), std::time(nullptr));
                        }
                    }
                }
            }
        }

        // WhileTrue that wrote nothing is a level, not an event. Logging it
        // every tick is the disk stall after loading a world of servos.
        const bool skipAudit = _activation == Activation::WhileTrue && !wrote;
        if (!skipAudit) {
            std::string message = "Law \"" + getIdentifier() + "\" applied to \"" +
                                  target.getIdentifier() + "\" - " +
                                  (trace.fired() ? (wrote ? "SUCCESS" : "NO EFFECT") : "NO NODES");
            if (!wrote && trace.fired()) {
                const auto& first = trace.nodes.front();
                message += " (" + first.actionName + ": " +
                           (first.note.empty() ? std::string(ActionNode::reasonName(first.reason))
                                               : first.note) + ")";
            }

            nlohmann::json nodesJson = nlohmann::json::array();
            for (const auto& node : trace.nodes) {
                nodesJson.push_back({{"action", node.actionName},
                                     {"path", node.path},
                                     {"wrote", node.wrote},
                                     {"reason", node.wrote ? "" : (node.note.empty()
                                         ? std::string(ActionNode::reasonName(node.reason))
                                         : node.note)}});
            }
            // Construct the event payload once for both observation surfaces.
            // The aggregate and per-Law JSONL records retain identical fields.
            const nlohmann::json details = {
                {"lawId", getIdentifier()},
                {"targetId", target.getIdentifier()},
                {"result", "Applied"},
                {"changed", wrote},
                {"nodes", std::move(nodesJson)}
            };
            if (ECA::LawAuditLogger::instance().wouldLog("LAW")) {
                ECA::LawAuditLogger::instance().log("LAW", message, details);
            }
            ECA::LawAuditLogger::instance().logForLaw(
                durableHistoryLineage(), "LAW", message, details);
        }
    }
    // Bounded memory: a WhileTrue law applies every tick — the log is a
    // window onto recent history, not an infinite ledger.
    constexpr std::size_t kMaxLogEntries = 256;
    if (_applicationLog.size() > kMaxLogEntries) {
        _applicationLog.erase(_applicationLog.begin(),
                              _applicationLog.end() - kMaxLogEntries);
    }
    publishAppliedEvent(&target, result);
    return result;
}

std::vector<Law::ApplicationRecord> Law::applyToTargets() {
    std::vector<ApplicationRecord> records;
    for (auto* target : _targets.getMembers()) {
        if (!target) continue;
        applyTo(*target);
        records.push_back(_applicationLog.back());
    }

    if (records.empty()) {
        auto record = makeRecord(nullptr, ApplicationResult::NoTarget);
        _applicationLog.push_back(record);
        publishAppliedEvent(nullptr, ApplicationResult::NoTarget);
        records.push_back(std::move(record));
    }
    return records;
}

Law::ApplicationRecord Law::makeRecord(Singular* target, ApplicationResult result) const {
    ApplicationRecord record;
    record.timestamp = std::time(nullptr);
    record.lawId = _lawId;
    record.targetId = target ? target->getIdentifier() : "";
    record.result = result;

    for (const auto& condition : _conditionPredicates) {
        record.conditionDescriptions.push_back(condition.description);
    }
    for (const auto& action : _actions) {
        record.actionDescriptions.push_back(action.description);
    }
    return record;
}

void Law::publishAppliedEvent(Singular* target, ApplicationResult result) const {
    AppliedEvent event{this, target, result, std::time(nullptr)};
    Core::EventBus::instance().publish(event);

    // String-typed echo: Person-authored laws bind to "law-applied" without
    // needing a compile-time event type — laws chaining on laws. (Only
    // successful applications echo; refusals are log-only.)
    //
    // Published ONLY when a law is actually bound to it. Every echo becomes a
    // fact, and every fact marks the network dirty — so an unheard echo cost
    // a whole extra evaluation round per tick, over every alpha node, for
    // nobody. Silence when nobody is listening is not a lost signal; it is
    // the absence of one.
    if (result == ApplicationResult::Applied &&
        Universe::instance().anyoneHears("law-applied")) {
        ECA::Event echo("law-applied", target, nullptr, std::time(nullptr));
        Core::EventBus::instance().publish(echo);
    }
}

nlohmann::json Law::toJson() const {
    // Only the recent tail persists — the law's TEXT is what must survive;
    // its full history bloated saves by megabytes.
    constexpr std::size_t kMaxSavedLogEntries = 16;
    nlohmann::json log = nlohmann::json::array();
    const std::size_t start = _applicationLog.size() > kMaxSavedLogEntries
                                  ? _applicationLog.size() - kMaxSavedLogEntries
                                  : 0;
    for (std::size_t i = start; i < _applicationLog.size(); ++i) {
        log.push_back(_applicationLog[i].toJson());
    }

    std::vector<std::string> conditionDescriptions;
    for (const auto& condition : _conditionPredicates) {
        conditionDescriptions.push_back(condition.description);
    }

    std::vector<std::string> actionDescriptions;
    for (const auto& action : _actions) {
        actionDescriptions.push_back(action.description);
    }

    nlohmann::json j{
        {"id", _lawId},
        {"durableHistoryLineage", _durableHistoryLineage},
        {"name", _name},
        {"enabled", _enabled},
        {"authority", _authorityLevel},
        {"activation", static_cast<int>(_activation)},
        {"scope", static_cast<int>(_scope)},
        {"drives", _drives},
        {"retrigger", static_cast<int>(_retrigger)},
        {"conditionMode", _conditionMode == ConditionMode::All ? "all" : "any"},
        {"authors", formationMemberIds(_authors)},
        {"conditionSubjects", formationMemberIds(_conditions)},
        {"targets", formationMemberIds(_targets)},
        {"provenance", _provenance.toJson()},
        {"conditionDescriptions", conditionDescriptions},
        {"actionDescriptions", actionDescriptions},
        {"applicationLog", log}
    };
    // The law's text — the part that makes behavior (not just descriptions)
    // survive save/load.
    if (_conditionModel) j["conditionModel"] = _conditionModel->toJson();
    if (_actionModel) j["actionModel"] = _actionModel->toJson();
    if (!dynamicProperties().empty()) {
        auto properties = nlohmann::json::object();
        for (const auto& [id, value] : dynamicProperties())
            properties[Earthcall::StringInterner::resolve(id)] = propertyValueToJson(value);
        j["authoredProperties"] = std::move(properties);
    }
    return j;
}

const char* Law::resultName(ApplicationResult result) {
    switch (result) {
        case ApplicationResult::Applied: return "applied";
        case ApplicationResult::Disabled: return "disabled";
        case ApplicationResult::Unauthored: return "unauthored";
        case ApplicationResult::NoTarget: return "no-target";
        case ApplicationResult::ConditionsFailed: return "conditions-failed";
        case ApplicationResult::NoAction: return "no-action";
        case ApplicationResult::AuthorityDenied: return "authority-denied";
    }
    return "unknown";
}

// A Law is a legible Singular: its own governable state addresses through
// PropertyPath like anything else, so a law targeting a law IS a metalaw.
// authorityLevel is deliberately absent — the ceiling is Singularity-granted,
// never law-modifiable.
void Law::registerEnabledProperty() {
    registerProperty(std::make_unique<ComputedProperty<Law, bool>>(
        "enabled", this, &Law::propEnabled, &Law::propSetEnabled));
}

std::shared_ptr<PropertyList> Law::propAuthors() const {
    auto list = std::make_shared<PropertyList>();
    for (const auto* member : _authors.getMembers()) {
        if (!member) continue;
        list->elements.emplace_back(member->getIdentifier());
    }
    return list;
}

std::shared_ptr<PropertyList> Law::propTargets() const {
    auto list = std::make_shared<PropertyList>();
    for (const auto* member : _targets.getMembers()) {
        if (!member) continue;
        list->elements.emplace_back(member->getIdentifier());
    }
    return list;
}

std::shared_ptr<PropertyList> Law::propAuthorityOver() const {
    auto list = std::make_shared<PropertyList>();
    auto allRelations = Universe::instance().relations();
    for (const auto* r : allRelations) {
        if (!r) continue;
        if (r->type == "authority-over" || (r->getTypeLexeme() && r->typeLabel() == "authority-over")) {
            if (r->a() == this && r->b()) {
                list->elements.emplace_back(r->b()->getIdentifier());
            }
        }
    }
    return list;
}

void Law::buildProperties() {
    registerEnabledProperty();
    registerProperty(std::make_unique<ComputedProperty<Law, int>>(
        "conditionMode", this, &Law::propConditionMode, &Law::propSetConditionMode));
    registerProperty(std::make_unique<ComputedProperty<Law, std::string>>(
        "name", this, &Law::propName, &Law::propSetName));
    registerProperty(std::make_unique<ComputedProperty<Law, bool>>(
        "drives", this, &Law::propDrives, &Law::propSetDrives));
    registerProperty(std::make_unique<ComputedProperty<Law, std::shared_ptr<PropertyList>>>(
        "authors", this, &Law::propAuthors));
    registerProperty(std::make_unique<ComputedProperty<Law, std::shared_ptr<PropertyList>>>(
        "targets", this, &Law::propTargets));
    registerProperty(std::make_unique<ComputedProperty<Law, std::shared_ptr<PropertyList>>>(
        "authorityOver", this, &Law::propAuthorityOver));
    registerProperty(std::make_unique<ComputedProperty<Law, bool>>(
        "isFirstMover", this, &Law::propIsFirstMover));
    registerProperty(std::make_unique<ComputedProperty<Law, int>>(
        "authority", this, &Law::propAuthority));
}

ReteToken ReteNetwork::alphaToken(const FactPtr& fact) {
    ReteToken token;
    token.facts.push_back(fact);
    if (fact->subject && !fact->subject->getIdentifier().empty()) token.bindings["subject"] = fact->subject->getIdentifier();
    else if (!fact->subjectId.empty()) token.bindings["subject"] = fact->subjectId;
    return token;
}

ReteToken ReteNetwork::joinSeed(const FactPtr& left) {
    ReteToken seed;
    seed.facts.push_back(left);
    if (left->subject && !left->subject->getIdentifier().empty()) seed.bindings["left"] = left->subject->getIdentifier();
    else if (!left->subjectId.empty()) seed.bindings["left"] = left->subjectId;
    return seed;
}

ReteToken ReteNetwork::joinedToken(const FactPtr& left, const FactPtr& right) {
    ReteToken token = joinSeed(left);
    token.facts.push_back(right);
    if (right->subject && !right->subject->getIdentifier().empty()) token.bindings["right"] = right->subject->getIdentifier();
    else if (!right->subjectId.empty()) token.bindings["right"] = right->subjectId;
    return token;
}

ReteToken ReteNetwork::joinedToken(const ReteToken& left, const FactPtr& right) {
    ReteToken token = left;
    token.facts.push_back(right);
    if (right->subject && !right->subject->getIdentifier().empty()) token.bindings["right"] = right->subject->getIdentifier();
    else if (!right->subjectId.empty()) token.bindings["right"] = right->subjectId;
    return token;
}

bool ReteNetwork::alphaFeedsAnyBeta(std::size_t alphaId) const {
    for (const auto& beta : _betaNodes) {
        if ((!beta.leftIsBeta && beta.leftId == alphaId) || beta.rightAlphaId == alphaId) return true;
    }
    return false;
}

bool ReteNetwork::alphaIsRead(std::size_t alphaId) const {
    auto binding = _alphaLawBindings.find(alphaId);
    if (binding != _alphaLawBindings.end() && !binding->second.empty()) return true;
    return alphaFeedsAnyBeta(alphaId);
}

void ReteNetwork::refillAlphaMemory(AlphaNode& alpha) {
    alpha.memory.clear();
    for (const auto& fact : _facts) {
        if (!alpha.predicate || alpha.predicate(fact)) {
            alpha.memory.push_back(fact);
            _factAlphaNodes[fact->id].push_back(alpha.id);
        }
    }
}

void ReteNetwork::refillBetaMemory(BetaNode& beta) {
    beta.memory.clear();
    const AlphaNode* right = findAlpha(beta.rightAlphaId);
    if (!right) return;
    
    if (beta.leftIsBeta) {
        auto it = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == beta.leftId; });
        if (it == _betaNodes.end()) return;
        const BetaNode* left = &(*it);
        
        for (const auto& leftToken : left->memory) {
            for (const auto& rightFact : right->memory) {
                const bool joined = beta.join ? beta.join(leftToken, rightFact)
                                              : (leftToken.facts.empty() ? false : (leftToken.facts[0]->subjectId == rightFact->subjectId));
                if (joined) beta.memory.push_back(joinedToken(leftToken, rightFact));
            }
        }
    } else {
        const AlphaNode* left = findAlpha(beta.leftId);
        if (!left) return;
        for (const auto& leftFact : left->memory) {
            const ReteToken seed = joinSeed(leftFact);
            for (const auto& rightFact : right->memory) {
                const bool joined = beta.join ? beta.join(seed, rightFact)
                                              : leftFact->subjectId == rightFact->subjectId;
                if (joined) beta.memory.push_back(joinedToken(leftFact, rightFact));
            }
        }
    }
}

std::string ReteNetwork::assertFact(FactPtr fact) {
    static std::atomic<unsigned long long> nextFactId{1};
    if (fact->id.empty()) {
        fact->id = "fact-" + std::to_string(nextFactId.fetch_add(1));
    }
    if (fact->subject && fact->subjectId.empty()) {
        fact->subjectId = fact->subject->getIdentifier();
    }
    // Both participants, because retractFactsAbout matches on either.
    if (fact->subject) _factParticipants.insert(fact->subject);
    if (fact->object)  _factParticipants.insert(fact->object);
    if (fact->subject && fact->isState && fact->type == "relation-state") {
        _relationStateIndex[fact->subject].insert(fact->attribute);
    }
    _facts.push_back(fact);
    const FactPtr& f = fact;
    _factById[f->id] = f;
    if (f->isState) {
        _stateFactsBySubjectAttr[f->subjectId + ":" + f->attribute].push_back(f);
        if (f->subject) {
            _stateFactsBySubjectPtrAttr[f->subject][f->attribute].push_back(f);
        }
    }

    propagateFact(f);
    return f->id;
}

void ReteNetwork::propagateFact(const FactPtr& f) {
    std::vector<std::size_t> activatedAlphas;
    for (auto& alpha : _alphaNodes) {
        auto bindingIt = _alphaLawBindings.find(alpha.id);
        const bool boundToLaw = bindingIt != _alphaLawBindings.end() && !bindingIt->second.empty();
        if (!boundToLaw && !alphaFeedsAnyBeta(alpha.id)) continue;

        if (!alpha.predicate || alpha.predicate(f)) {
            alpha.memory.push_back(f);
            activatedAlphas.push_back(alpha.id);
            _factAlphaNodes[f->id].push_back(alpha.id);

            if (boundToLaw) {
                _agendaFactIds.insert(f->id);
                for (const auto& lawId : bindingIt->second) {
                    _agenda.push_back(
                        ReteActivation{lawId, alphaToken(f), std::time(nullptr)});
                }
            }
        }
    }

    std::vector<std::size_t> activatedBetas;
    std::unordered_map<std::size_t, std::vector<ReteToken>> newBetaTokens;
    
    for (auto& beta : _betaNodes) {
        bool inLeftAlpha = !beta.leftIsBeta && std::find(activatedAlphas.begin(), activatedAlphas.end(), beta.leftId) != activatedAlphas.end();
        bool inLeftBeta = beta.leftIsBeta && std::find(activatedBetas.begin(), activatedBetas.end(), beta.leftId) != activatedBetas.end();
        bool inRight = std::find(activatedAlphas.begin(), activatedAlphas.end(), beta.rightAlphaId) != activatedAlphas.end();
        if (!inLeftAlpha && !inLeftBeta && !inRight) continue;

        const AlphaNode* right = findAlpha(beta.rightAlphaId);
        if (!right) continue;

        auto bindingIt = _betaLawBindings.find(beta.id);
        const bool hasLaw = bindingIt != _betaLawBindings.end() && !bindingIt->second.empty();
        bool betaActivated = false;

        if (beta.leftIsBeta) {
            auto it = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == beta.leftId; });
            if (it == _betaNodes.end()) continue;
            const BetaNode* left = &(*it);
            
            if (inLeftBeta) {
                for (const auto& leftToken : newBetaTokens[beta.leftId]) {
                    for (const auto& rightFact : right->memory) {
                        const bool joined = beta.join ? beta.join(leftToken, rightFact)
                                                      : (leftToken.facts.empty() ? false : (leftToken.facts[0]->subjectId == rightFact->subjectId));
                        if (!joined) continue;
                        const ReteToken token = joinedToken(leftToken, rightFact);
                        beta.memory.push_back(token);
                        for (const auto& tf : token.facts) _factBetaNodes[tf->id].push_back(beta.id);
                        newBetaTokens[beta.id].push_back(token);
                        betaActivated = true;
                        if (hasLaw) {
                            for (const auto& tf : token.facts) _agendaFactIds.insert(tf->id);
                            for (const auto& lawId : bindingIt->second) {
                                _agenda.push_back(ReteActivation{lawId, token, std::time(nullptr)});
                            }
                        }
                    }
                }
            }
            if (inRight) {
                for (const auto& leftToken : left->memory) {
                    const bool joined = beta.join ? beta.join(leftToken, f)
                                                  : (leftToken.facts.empty() ? false : (leftToken.facts[0]->subjectId == f->subjectId));
                    if (!joined) continue;
                    const ReteToken token = joinedToken(leftToken, f);
                    
                    bool isDuplicate = false;
                    if (inLeftBeta) {
                        for (const auto& nt : newBetaTokens[beta.id]) {
                            if (nt.facts == token.facts) { isDuplicate = true; break; }
                        }
                    }
                    if (isDuplicate) continue;
                    
                    beta.memory.push_back(token);
                    for (const auto& tf : token.facts) _factBetaNodes[tf->id].push_back(beta.id);
                    newBetaTokens[beta.id].push_back(token);
                    betaActivated = true;
                    if (hasLaw) {
                        for (const auto& tf : token.facts) _agendaFactIds.insert(tf->id);
                        for (const auto& lawId : bindingIt->second) {
                            _agenda.push_back(ReteActivation{lawId, token, std::time(nullptr)});
                        }
                    }
                }
            }
        } else {
            const AlphaNode* left = findAlpha(beta.leftId);
            if (!left) continue;
            
            if (inLeftAlpha) {
                for (const auto& rightFact : right->memory) {
                    const bool joined = beta.join ? beta.join(joinSeed(f), rightFact)
                                                  : f->subjectId == rightFact->subjectId;
                    if (!joined) continue;
                    const ReteToken token = joinedToken(f, rightFact);
                    beta.memory.push_back(token);
                    newBetaTokens[beta.id].push_back(token);
                    for (const auto& tf : token.facts) _factBetaNodes[tf->id].push_back(beta.id);
                    betaActivated = true;
                    if (hasLaw) {
                        for (const auto& tf : token.facts) _agendaFactIds.insert(tf->id);
                        for (const auto& lawId : bindingIt->second) {
                            _agenda.push_back(ReteActivation{lawId, token, std::time(nullptr)});
                        }
                    }
                }
            }
            if (inRight) {
                for (const auto& leftFact : left->memory) {
                    if (inLeftAlpha && leftFact->id == f->id) continue;
                    const bool joined = beta.join ? beta.join(joinSeed(leftFact), f)
                                                  : leftFact->subjectId == f->subjectId;
                    if (!joined) continue;
                    const ReteToken token = joinedToken(leftFact, f);
                    
                    bool isDuplicate = false;
                    if (inLeftAlpha) {
                        for (const auto& nt : newBetaTokens[beta.id]) {
                            if (nt.facts == token.facts) { isDuplicate = true; break; }
                        }
                    }
                    if (isDuplicate) continue;
                    
                    beta.memory.push_back(token);
                    for (const auto& tf : token.facts) _factBetaNodes[tf->id].push_back(beta.id);
                    newBetaTokens[beta.id].push_back(token);
                    betaActivated = true;
                    if (hasLaw) {
                        for (const auto& tf : token.facts) _agendaFactIds.insert(tf->id);
                        for (const auto& lawId : bindingIt->second) {
                            _agenda.push_back(ReteActivation{lawId, token, std::time(nullptr)});
                        }
                    }
                }
            }
        }
        
        if (betaActivated) activatedBetas.push_back(beta.id);
    }

}

void ReteNetwork::retractFirst(std::size_t count) {
    if (count == 0) return;
    if (count >= _facts.size()) {
        count = _facts.size();
    }

    std::unordered_set<std::string> removedIds;
    std::vector<FactPtr> new_facts;
    for (std::size_t i = 0; i < count; ++i) {
        if (!_facts[i]->isState) {
            removedIds.insert(_facts[i]->id);
        } else {
            new_facts.push_back(_facts[i]);
        }
    }

    std::unordered_set<std::size_t> affectedAlphas;
    std::unordered_set<std::size_t> affectedBetas;
    bool anyInAgenda = false;

    for (const auto& id : removedIds) {
        auto aIt = _factAlphaNodes.find(id);
        if (aIt != _factAlphaNodes.end()) {
            affectedAlphas.insert(aIt->second.begin(), aIt->second.end());
            _factAlphaNodes.erase(aIt);
        }
        auto bIt = _factBetaNodes.find(id);
        if (bIt != _factBetaNodes.end()) {
            affectedBetas.insert(bIt->second.begin(), bIt->second.end());
            _factBetaNodes.erase(bIt);
        }
        if (_agendaFactIds.count(id)) {
            anyInAgenda = true;
            _agendaFactIds.erase(id);
        }
        _factById.erase(id);
    }

    for (std::size_t alphaId : affectedAlphas) {
        AlphaNode* alpha = findAlpha(alphaId);
        if (alpha) {
            alpha->memory.erase(std::remove_if(alpha->memory.begin(), alpha->memory.end(), 
                [&](const FactPtr& f) { return removedIds.count(f->id); }), alpha->memory.end());
        }
    }
    for (std::size_t betaId : affectedBetas) {
        auto it = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == betaId; });
        if (it != _betaNodes.end()) {
            it->memory.erase(std::remove_if(it->memory.begin(), it->memory.end(), 
                [&](const ReteToken& t) { 
                    for (const auto& f : t.facts) if (removedIds.count(f->id)) return true;
                    return false;
                }), it->memory.end());
        }
    }
    if (anyInAgenda) {
        _agenda.erase(std::remove_if(_agenda.begin(), _agenda.end(), 
            [&](const ReteActivation& a) { 
                for (const auto& f : a.token.facts) if (removedIds.count(f->id)) return true;
                return false;
            }), _agenda.end());
    }

    _dirtyFacts.erase(std::remove_if(_dirtyFacts.begin(), _dirtyFacts.end(),
                                     [&](const FactPtr& f) { return removedIds.count(f->id) != 0; }),
                      _dirtyFacts.end());

    for (std::size_t i = count; i < _facts.size(); ++i) {
        new_facts.push_back(_facts[i]);
    }
    _facts = std::move(new_facts);
}

void ReteNetwork::detachFactConsequences(const FactPtr& fact) {
    if (!fact) return;
    const std::string& factId = fact->id;
    auto aIt = _factAlphaNodes.find(factId);
    if (aIt != _factAlphaNodes.end()) {
        for (std::size_t alphaId : aIt->second) {
            AlphaNode* alpha = findAlpha(alphaId);
            if (alpha) {
                auto mIt = std::find_if(alpha->memory.begin(), alpha->memory.end(),
                                        [&](const FactPtr& f) { return f->id == factId; });
                if (mIt != alpha->memory.end()) alpha->memory.erase(mIt);
            }
        }
        _factAlphaNodes.erase(aIt);
    }

    auto bIt = _factBetaNodes.find(factId);
    if (bIt != _factBetaNodes.end()) {
        for (std::size_t betaId : bIt->second) {
            auto bNodeIt = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == betaId; });
            if (bNodeIt != _betaNodes.end()) {
                bNodeIt->memory.erase(std::remove_if(bNodeIt->memory.begin(), bNodeIt->memory.end(),
                                                    [&](const ReteToken& token) {
                                                        for (const auto& f : token.facts) if (f->id == factId) return true;
                                                        return false;
                                                    }),
                                      bNodeIt->memory.end());
            }
        }
        _factBetaNodes.erase(bIt);
    }

    if (_agendaFactIds.count(factId)) {
        _agenda.erase(std::remove_if(_agenda.begin(), _agenda.end(),
                                     [&](const ReteActivation& act) {
                                         for (const auto& f : act.token.facts) if (f->id == factId) return true;
                                         return false;
                                     }),
                      _agenda.end());
        _agendaFactIds.erase(factId);
    }
}

bool ReteNetwork::retractFact(const std::string& factId) {
    auto factIt = _factById.find(factId);
    if (factIt == _factById.end()) return false;
    FactPtr fact = factIt->second;
    _factById.erase(factIt);

    if (fact->isState) {
        auto sIt = _stateFactsBySubjectAttr.find(fact->subjectId + ":" + fact->attribute);
        if (sIt != _stateFactsBySubjectAttr.end()) {
            auto& vec = sIt->second;
            vec.erase(std::remove_if(vec.begin(), vec.end(), [&](const FactPtr& f) { return f->id == factId; }), vec.end());
            if (vec.empty()) _stateFactsBySubjectAttr.erase(sIt);
        }
        if (fact->subject) {
            auto pIt = _stateFactsBySubjectPtrAttr.find(fact->subject);
            if (pIt != _stateFactsBySubjectPtrAttr.end()) {
                auto aIt = pIt->second.find(fact->attribute);
                if (aIt != pIt->second.end()) {
                    auto& vec = aIt->second;
                    vec.erase(std::remove_if(vec.begin(), vec.end(), [&](const FactPtr& f) { return f->id == factId; }), vec.end());
                    if (vec.empty()) pIt->second.erase(aIt);
                }
                if (pIt->second.empty()) _stateFactsBySubjectPtrAttr.erase(pIt);
            }
        }
        if (fact->type == "relation-state" && fact->subject) {
            auto rIt = _relationStateIndex.find(fact->subject);
            if (rIt != _relationStateIndex.end()) {
                rIt->second.erase(fact->attribute);
                if (rIt->second.empty()) _relationStateIndex.erase(rIt);
            }
        }
    }

    auto it = std::find_if(_facts.begin(), _facts.end(), [&](const FactPtr& f) { return f->id == factId; });
    if (it != _facts.end()) _facts.erase(it);

    detachFactConsequences(fact);

    return true;
}

bool ReteNetwork::hasRelationStateFact(const Singular* subject,
                                       const std::string& relationType) const {
    if (!subject) return false;
    auto it = _relationStateIndex.find(subject);
    return it != _relationStateIndex.end() && it->second.count(relationType) != 0;
}

bool ReteNetwork::retractRelationStateFact(const Singular* subject,
                                           const std::string& relationType) {
    if (!subject) return false;
    std::string factId;
    for (const auto& fact : _facts) {
        if (fact->isState && fact->type == "relation-state" && fact->subject == subject &&
            fact->attribute == relationType) {
            factId = fact->id;
            break;
        }
    }
    if (factId.empty()) return false;
    retractFact(factId);
    return true;
}

void ReteNetwork::retractStateFactsBySubject(const std::string& subjectId) {
    std::unordered_set<std::string> removedIds;
    // Only THIS subject's entries leave the relation-state index. It used to be
    // cleared wholesale, which made `hasRelationStateFact` answer "no" for every
    // being in the world after any one being's facts were retracted — so the
    // next seed, relation-formed handler or back-seed stacked a DUPLICATE edge
    // fact into every alpha memory that matched, for beings that had nothing to
    // do with the retraction. That guard exists precisely to stop "a standing
    // per-tick propagation tax and, over a session of relations forming and
    // dissolving, unbounded" growth (see hasRelationStateFact) — and clearing
    // the index quietly switched it off. Guarded by
    // tests/law/relation_state_index_test.cpp.
    // Collected from the facts actually removed, so this costs what the removal
    // costs — not a walk of the whole index asking every subject its name, which
    // is what the first version of this fix did (and which allocates a string
    // per entry on a path that runs for every destroyed being).
    std::unordered_set<const Singular*> removedSubjects;
    _facts.erase(std::remove_if(_facts.begin(), _facts.end(), [&](const FactPtr& fact) {
        if (fact->isState && fact->subjectId == subjectId) {
            removedIds.insert(fact->id);
            if (fact->type == "relation-state" && fact->subject) {
                removedSubjects.insert(fact->subject);
            }
            return true;
        }
        return false;
    }), _facts.end());
    for (const Singular* subject : removedSubjects) _relationStateIndex.erase(subject);

    if (removedIds.empty()) return;

    std::unordered_set<std::size_t> affectedAlphas;
    std::unordered_set<std::size_t> affectedBetas;
    bool anyInAgenda = false;

    for (const auto& id : removedIds) {
        auto factIt = _factById.find(id);
        if (factIt != _factById.end()) {
            const auto& fact = factIt->second;
            if (fact->isState) {
                auto sIt = _stateFactsBySubjectAttr.find(fact->subjectId + ":" + fact->attribute);
                if (sIt != _stateFactsBySubjectAttr.end()) {
                    auto& vec = sIt->second;
                    vec.erase(std::remove_if(vec.begin(), vec.end(), [&](const FactPtr& f) { return f->id == id; }), vec.end());
                    if (vec.empty()) _stateFactsBySubjectAttr.erase(sIt);
                }
                if (fact->subject) {
                    auto pIt = _stateFactsBySubjectPtrAttr.find(fact->subject);
                    if (pIt != _stateFactsBySubjectPtrAttr.end()) {
                        auto aIt = pIt->second.find(fact->attribute);
                        if (aIt != pIt->second.end()) {
                            auto& vec = aIt->second;
                            vec.erase(std::remove_if(vec.begin(), vec.end(), [&](const FactPtr& f) { return f->id == id; }), vec.end());
                            if (vec.empty()) pIt->second.erase(aIt);
                        }
                        if (pIt->second.empty()) _stateFactsBySubjectPtrAttr.erase(pIt);
                    }
                }
            }
            _factById.erase(factIt);
        }
        auto aIt = _factAlphaNodes.find(id);
        if (aIt != _factAlphaNodes.end()) {
            affectedAlphas.insert(aIt->second.begin(), aIt->second.end());
            _factAlphaNodes.erase(aIt);
        }
        auto bIt = _factBetaNodes.find(id);
        if (bIt != _factBetaNodes.end()) {
            affectedBetas.insert(bIt->second.begin(), bIt->second.end());
            _factBetaNodes.erase(bIt);
        }
        if (_agendaFactIds.count(id)) {
            anyInAgenda = true;
            _agendaFactIds.erase(id);
        }
    }

    for (std::size_t alphaId : affectedAlphas) {
        AlphaNode* alpha = findAlpha(alphaId);
        if (alpha) {
            alpha->memory.erase(std::remove_if(alpha->memory.begin(), alpha->memory.end(), 
                [&](const FactPtr& f) { return removedIds.count(f->id); }), alpha->memory.end());
        }
    }
    for (std::size_t betaId : affectedBetas) {
        auto it = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == betaId; });
        if (it != _betaNodes.end()) {
            it->memory.erase(std::remove_if(it->memory.begin(), it->memory.end(), 
                [&](const ReteToken& t) { 
                    for (const auto& f : t.facts) if (removedIds.count(f->id)) return true;
                    return false;
                }), it->memory.end());
        }
    }
    if (anyInAgenda) {
        _agenda.erase(std::remove_if(_agenda.begin(), _agenda.end(), 
            [&](const ReteActivation& a) { 
                for (const auto& f : a.token.facts) if (removedIds.count(f->id)) return true;
                return false;
            }), _agenda.end());
    }

    _dirtyFacts.erase(std::remove_if(_dirtyFacts.begin(), _dirtyFacts.end(),
                                     [&](const FactPtr& f) { return removedIds.count(f->id) != 0; }),
                      _dirtyFacts.end());
}

// Fast-path scalar pointer lookup for state fact dirtying.
// Bypasses subject->getIdentifier() materialization, key string construction,
// and string-key map hashing on the hottest callback path in the engine,
// eliminating heap allocations for non-SSO string identifiers.
bool ReteNetwork::markFactDirty(const Singular* subject, const std::string& attribute) {
    if (!subject) return false;
    auto pIt = _stateFactsBySubjectPtrAttr.find(subject);
    if (pIt == _stateFactsBySubjectPtrAttr.end()) return false;
    auto aIt = pIt->second.find(attribute);
    if (aIt == pIt->second.end() || aIt->second.empty()) return false;
    for (const auto& fact : aIt->second) {
        if (!fact->dirty) {
            fact->dirty = true;
            _dirtyFacts.push_back(fact);
        }
    }
    return true;
}

bool ReteNetwork::markFactDirty(const std::string& subjectId, const std::string& attribute) {
    auto it = _stateFactsBySubjectAttr.find(subjectId + ":" + attribute);
    if (it == _stateFactsBySubjectAttr.end() || it->second.empty()) return false;
    for (const auto& fact : it->second) {
        if (!fact->dirty) {
            fact->dirty = true;
            _dirtyFacts.push_back(fact);
        }
    }
    return true;
}

void ReteNetwork::refreshStateFact(const FactPtr& fact, nlohmann::json newValue) {
    if (!fact) return;

    // A persistent property changing value is not structural deletion.
    // Detach every consequence of the OLD value before mutating the shared
    // FactPtr: Alpha/Beta memories and agenda tokens retain FactPtr identity,
    // so mutating first would rewrite history under the old memberships.
    // Fact-store residency and ordering remain unchanged; only genuine
    // retractFact() removes from _facts.
    detachFactConsequences(fact);
    fact->value = std::move(newValue);
    propagateFact(fact);
}

void ReteNetwork::evaluateDirty() {
    std::vector<FactPtr> dirty = std::move(_dirtyFacts);
    _dirtyFacts.clear();
    
    for (auto& fact : dirty) {
        if (!fact->dirty) continue;
        fact->dirty = false;
        
        if (!fact->subject) continue;
        
        auto* prop = fact->subject->findProperty(fact->attribute);
        if (prop) {
            nlohmann::json newValue = propertyValueToJson(prop->value());
            const std::uint64_t currentPolicyRev = TransferPolicy::instance().accessPolicyRevision();
            if (fact->value == newValue && fact->policyRevision == currentPolicyRev) continue; // no value or policy change
            fact->policyRevision = currentPolicyRev;
            
            // The state fact persists. Invalidate consequences of its old
            // value, mutate the same identity in place, then discriminate the
            // new value. Do not erase/reappend _facts: its order is consumed
            // by retractFirst(), and a value change is not fact death.
            refreshStateFact(fact, std::move(newValue));
        }
    }
}

std::vector<std::string> ReteNetwork::retractFactsAbout(const Singular* being) {
    std::vector<std::string> orphanedSubjects;
    if (!being) return orphanedSubjects;
    if (_factParticipants.find(being) == _factParticipants.end()) {
        return orphanedSubjects;
    }
    std::unordered_set<std::string> removedIds;
    std::unordered_set<std::string> subjects;
    _facts.erase(std::remove_if(_facts.begin(), _facts.end(),
                                [&](const FactPtr& fact) {
                                    if (fact->subject == being || fact->object == being) {
                                        removedIds.insert(fact->id);
                                        if (fact->subject == being && !fact->subjectId.empty()) {
                                            subjects.insert(fact->subjectId);
                                        }
                                        return true;
                                    }
                                    return false;
                                }),
                 _facts.end());
    orphanedSubjects.assign(subjects.begin(), subjects.end());
    _factParticipants.erase(being);
    _relationStateIndex.erase(being);
    _stateFactsBySubjectPtrAttr.erase(being);
    if (removedIds.empty()) return orphanedSubjects;

    std::unordered_set<std::size_t> affectedAlphas;
    std::unordered_set<std::size_t> affectedBetas;
    bool anyInAgenda = false;

    for (const auto& id : removedIds) {
        auto factIt = _factById.find(id);
        if (factIt != _factById.end()) {
            const auto& fact = factIt->second;
            if (fact->isState) {
                auto sIt = _stateFactsBySubjectAttr.find(fact->subjectId + ":" + fact->attribute);
                if (sIt != _stateFactsBySubjectAttr.end()) {
                    auto& vec = sIt->second;
                    vec.erase(std::remove_if(vec.begin(), vec.end(), [&](const FactPtr& f) { return f->id == id; }), vec.end());
                    if (vec.empty()) _stateFactsBySubjectAttr.erase(sIt);
                }
            }
            _factById.erase(factIt);
        }
        auto aIt = _factAlphaNodes.find(id);
        if (aIt != _factAlphaNodes.end()) {
            affectedAlphas.insert(aIt->second.begin(), aIt->second.end());
            _factAlphaNodes.erase(aIt);
        }
        auto bIt = _factBetaNodes.find(id);
        if (bIt != _factBetaNodes.end()) {
            affectedBetas.insert(bIt->second.begin(), bIt->second.end());
            _factBetaNodes.erase(bIt);
        }
        if (_agendaFactIds.count(id)) {
            anyInAgenda = true;
            _agendaFactIds.erase(id);
        }
    }

    for (std::size_t alphaId : affectedAlphas) {
        AlphaNode* alpha = findAlpha(alphaId);
        if (alpha) {
            alpha->memory.erase(std::remove_if(alpha->memory.begin(), alpha->memory.end(),
                                              [&](const FactPtr& fact) { return removedIds.count(fact->id); }),
                               alpha->memory.end());
        }
    }
    for (std::size_t betaId : affectedBetas) {
        auto it = std::find_if(_betaNodes.begin(), _betaNodes.end(), [&](const BetaNode& b) { return b.id == betaId; });
        if (it != _betaNodes.end()) {
            it->memory.erase(std::remove_if(it->memory.begin(), it->memory.end(),
                                            [&](const ReteToken& token) {
                                                for (const auto& f : token.facts) if (removedIds.count(f->id)) return true;
                                                return false;
                                            }),
                             it->memory.end());
        }
    }
    if (anyInAgenda) {
        _agenda.erase(std::remove_if(_agenda.begin(), _agenda.end(),
                                     [&](const ReteActivation& act) {
                                         for (const auto& fact : act.token.facts) if (removedIds.count(fact->id)) return true;
                                         return false;
                                     }),
                      _agenda.end());
    }

    _dirtyFacts.erase(std::remove_if(_dirtyFacts.begin(), _dirtyFacts.end(),
                                     [&](const FactPtr& f) { return removedIds.count(f->id) != 0; }),
                      _dirtyFacts.end());

    return orphanedSubjects;
}

void ReteNetwork::clearFacts() {
    _facts.clear();
    _factParticipants.clear();
    _relationStateIndex.clear();
    _stateFactsBySubjectAttr.clear();
    _stateFactsBySubjectPtrAttr.clear();
    _factById.clear();
    _factAlphaNodes.clear();
    _factBetaNodes.clear();
    _agendaFactIds.clear();
    _dirtyFacts.clear();
    _agenda.clear();
    for (auto& alpha : _alphaNodes) alpha.memory.clear();
    for (auto& beta : _betaNodes) beta.memory.clear();
}

std::size_t ReteNetwork::addAlphaNode(const std::string& description, AlphaPredicate predicate,
                                     AlphaSource source) {
    AlphaNode node;
    node.id = _nextNodeId++;
    node.description = description;
    node.predicate = std::move(predicate);
    node.source = source;
    const std::size_t id = node.id;
    _alphaNodes.push_back(std::move(node));
    if (id >= _alphaIndexById.size()) {
        _alphaIndexById.resize(id + 1, static_cast<std::size_t>(-1));
    }
    _alphaIndexById[id] = _alphaNodes.size() - 1;
    return id;
}

std::size_t ReteNetwork::addBetaNode(const std::string& description,
                                     bool leftIsBeta,
                                     std::size_t leftId,
                                     std::size_t rightAlphaId,
                                     BetaJoin join) {
    BetaNode node;
    node.id = _nextNodeId++;
    node.description = description;
    node.leftIsBeta = leftIsBeta;
    node.leftId = leftId;
    node.rightAlphaId = rightAlphaId;
    node.join = std::move(join);
    _betaNodes.push_back(std::move(node));
    BetaNode& added = _betaNodes.back();

    // Creating the beta is what makes its two alphas read. Until now they may
    // have been skipped by every assert, so refill them and then build the
    // join over what is already there — otherwise this node is permanently
    // blind to every fact that predates it.
    if (!added.leftIsBeta) {
        if (AlphaNode* left = findAlpha(added.leftId)) refillAlphaMemory(*left);
    }
    // Technically rightAlphaId can equal leftId if both point to the same Alpha node, so we only refill once
    if (added.leftIsBeta || added.rightAlphaId != added.leftId) {
        if (AlphaNode* right = findAlpha(added.rightAlphaId)) refillAlphaMemory(*right);
    }
    refillBetaMemory(added);
    return added.id;
}

void ReteNetwork::bindLawToAlpha(const std::string& lawId, std::size_t alphaNodeId) {
    if (lawId.empty()) return;

    AlphaNode* alpha = findAlpha(alphaNodeId);
    if (!alpha) {
        // No such node (yet). Record the binding so a later node with this id
        // is bound, but there is nothing to backfill from.
        _alphaLawBindings[alphaNodeId].push_back(lawId);
        return;
    }

    // Refill BEFORE recording the binding: while nothing read this node,
    // assertFact skipped it, so its memory can be stale by every fact now
    // live. Once a law is on it the node is read and stays current.
    if (!alphaIsRead(alphaNodeId)) refillAlphaMemory(*alpha);

    _alphaLawBindings[alphaNodeId].push_back(lawId);

    // Live facts are this law's backlog. Queue them for THIS law only — laws
    // already bound to the node were queued when their own facts arrived and
    // must not fire twice.
    const std::time_t now = std::time(nullptr);
    for (const auto& fact : alpha->memory) {
        _agenda.push_back(ReteActivation{lawId, alphaToken(fact), now});
    }
}

void ReteNetwork::bindLawToBeta(const std::string& lawId, std::size_t betaNodeId) {
    if (lawId.empty()) return;
    _betaLawBindings[betaNodeId].push_back(lawId);

    // Beta memory is kept current from creation onward (addBetaNode refills
    // it), so the backlog is simply whatever the join already holds.
    const std::time_t now = std::time(nullptr);
    for (const auto& beta : _betaNodes) {
        if (beta.id != betaNodeId) continue;
        for (const auto& token : beta.memory) {
            _agenda.push_back(ReteActivation{lawId, token, now});
        }
        break;
    }
}

void ReteNetwork::unbindLaw(const std::string& lawId) {
    for (auto& binding : _alphaLawBindings) {
        auto& laws = binding.second;
        laws.erase(std::remove(laws.begin(), laws.end(), lawId), laws.end());
    }
    for (auto& binding : _betaLawBindings) {
        auto& laws = binding.second;
        laws.erase(std::remove(laws.begin(), laws.end(), lawId), laws.end());
    }
    // Dropping the binding is not enough: activations queued by earlier
    // propagation still sit on the agenda, and the next tick drains them --
    // so an "unbound" law keeps firing from its backlog. Every other
    // retraction path (truncateFacts, retractFact) purges the agenda; these
    // two were the omission that made unbinding cosmetic.
    purgeAgendaOf(lawId);
    dropUnboundAlphaNodes();
}

void ReteNetwork::unbindLawFromAlpha(const std::string& lawId, std::size_t alphaNodeId) {
    auto it = _alphaLawBindings.find(alphaNodeId);
    if (it == _alphaLawBindings.end()) return;
    auto& laws = it->second;
    laws.erase(std::remove(laws.begin(), laws.end(), lawId), laws.end());
    // Activations do not record which alpha queued them, so only purge once
    // this law has no alpha binding left to fire it -- otherwise unbinding
    // one trigger would silently cancel pending work from another.
    bool stillBound = false;
    for (const auto& binding : _alphaLawBindings) {
        if (std::find(binding.second.begin(), binding.second.end(), lawId) !=
            binding.second.end()) {
            stillBound = true;
            break;
        }
    }
    if (!stillBound) purgeAgendaOf(lawId);
    dropUnboundAlphaNodes();
}

void ReteNetwork::purgeAgendaOf(const std::string& lawId) {
    _agenda.erase(std::remove_if(_agenda.begin(), _agenda.end(),
                                 [&](const ReteActivation& a) { return a.lawId == lawId; }),
                  _agenda.end());
}

std::size_t ReteNetwork::internAuthoredAlpha(const std::string& conditionKey,
                                             const std::string& description,
                                             AlphaPredicate predicate) {
    // The findAlpha check is load-bearing, exactly as it is in internTypeAlpha:
    // dropUnboundAlphaNodes can remove a node this map still names. Ids are
    // never reused, so a stale entry resolves to nothing rather than to the
    // wrong node, and we rebuild.
    auto existing = _authoredAlphaIndex.find(conditionKey);
    if (existing != _authoredAlphaIndex.end() && findAlpha(existing->second)) {
        return existing->second;
    }
    const std::size_t id = addAlphaNode(description, std::move(predicate),
                                        AlphaSource::Authored);
    _authoredAlphaIndex[conditionKey] = id;
    return id;
}

std::size_t ReteNetwork::internTypeAlpha(const std::string& eventType) {
    auto existing = _typeAlphaIndex.find(eventType);
    if (existing != _typeAlphaIndex.end() && findAlpha(existing->second)) {
        return existing->second;
    }
    const std::size_t id = addAlphaNode(
        "type == " + eventType,
        [eventType](const FactPtr& f) { return f->type == eventType; },
        AlphaSource::Interned);
    _typeAlphaIndex[eventType] = id;
    return id;
}

bool ReteNetwork::hearsType(const std::string& eventType) const {
    auto interned = _typeAlphaIndex.find(eventType);
    if (interned == _typeAlphaIndex.end()) return false;
    auto binding = _alphaLawBindings.find(interned->second);
    if (binding != _alphaLawBindings.end() && !binding->second.empty()) return true;
    for (const auto& beta : _betaNodes) {
        if ((!beta.leftIsBeta && beta.leftId == interned->second) || beta.rightAlphaId == interned->second) {
            auto betaBinding = _betaLawBindings.find(beta.id);
            if (betaBinding != _betaLawBindings.end() && !betaBinding->second.empty()) return true;
        }
    }
    return false;
}

bool ReteNetwork::hasForeignBoundAlpha() const {
    for (const auto& binding : _alphaLawBindings) {
        if (binding.second.empty()) continue;
        const AlphaNode* alpha = findAlpha(binding.first);
        if (alpha && alpha->source == AlphaSource::Foreign) return true;
    }
    return false;
}

bool ReteNetwork::hasOpaqueBoundAlpha() const {
    for (const auto& binding : _alphaLawBindings) {
        if (binding.second.empty()) continue;
        bool interned = false;
        for (const auto& entry : _typeAlphaIndex) {
            if (entry.second == binding.first) { interned = true; break; }
        }
        if (!interned) return true;   // an unreadable predicate: assume it listens
    }
    return false;
}

// A node nobody is bound to can never produce an activation. Propagation
// already skips it, but it still costs the beta scan on every assert and a
// full refill on every bind, so reclaim it rather than letting a session's
// worth of rebinds and world loads pile up.
void ReteNetwork::dropUnboundAlphaNodes() {
    std::vector<std::size_t> doomed;
    for (const auto& alpha : _alphaNodes) {
        auto binding = _alphaLawBindings.find(alpha.id);
        const bool boundToLaw = binding != _alphaLawBindings.end() && !binding->second.empty();
        if (boundToLaw) continue;
        // A beta node reading this alpha still needs it alive.
        bool feedsBeta = false;
        for (const auto& beta : _betaNodes) {
            if ((!beta.leftIsBeta && beta.leftId == alpha.id) || beta.rightAlphaId == alpha.id) {
                feedsBeta = true;
                break;
            }
        }
        if (!feedsBeta) doomed.push_back(alpha.id);
    }
    if (doomed.empty()) return;

    for (std::size_t id : doomed) {
        _alphaLawBindings.erase(id);
        for (auto it = _typeAlphaIndex.begin(); it != _typeAlphaIndex.end();) {
            it = it->second == id ? _typeAlphaIndex.erase(it) : std::next(it);
        }
    }
    _alphaNodes.erase(
        std::remove_if(_alphaNodes.begin(), _alphaNodes.end(),
                       [&doomed](const AlphaNode& alpha) {
                           return std::find(doomed.begin(), doomed.end(), alpha.id) !=
                                  doomed.end();
                       }),
        _alphaNodes.end());

    // Alpha ids are stable but vector indices are not: erase compacts survivors.
    // Rebuild the direct-address table after pruning so every surviving id
    // resolves to its new vector position and removed ids resolve to invalid.
    std::fill(_alphaIndexById.begin(), _alphaIndexById.end(),
              static_cast<std::size_t>(-1));
    for (std::size_t i = 0; i < _alphaNodes.size(); ++i) {
        _alphaIndexById[_alphaNodes[i].id] = i;
    }
}

std::vector<ReteActivation> ReteNetwork::drainAgenda() {
    std::vector<ReteActivation> drained = std::move(_agenda);
    _agenda.clear();
    return drained;
}

nlohmann::json ReteNetwork::toJson() const {
    nlohmann::json factsJson = nlohmann::json::array();
    for (const auto& fact : _facts) {
        factsJson.push_back({
            {"id", fact->id},
            {"type", fact->type},
            {"subjectId", fact->subjectId},
            {"attribute", fact->attribute},
            {"value", fact->value}
        });
    }

    nlohmann::json alphaJson = nlohmann::json::array();
    for (const auto& alpha : _alphaNodes) {
        alphaJson.push_back({
            {"id", alpha.id},
            {"description", alpha.description},
            {"memorySize", alpha.memory.size()}
        });
    }

    nlohmann::json betaJson = nlohmann::json::array();
    for (const auto& beta : _betaNodes) {
        betaJson.push_back({
            {"id", beta.id},
            {"description", beta.description},
            {"leftIsBeta", beta.leftIsBeta},
            {"leftId", beta.leftId},
            {"rightAlphaId", beta.rightAlphaId},
            {"memorySize", beta.memory.size()}
        });
    }

    nlohmann::json agendaJson = nlohmann::json::array();
    for (const auto& activation : _agenda) {
        nlohmann::json factIds = nlohmann::json::array();
        for (const auto& fact : activation.token.facts) factIds.push_back(fact->id);
        agendaJson.push_back({
            {"lawId", activation.lawId},
            {"timestamp", activation.timestamp},
            {"factIds", factIds},
            {"bindings", activation.token.bindings}
        });
    }

    return nlohmann::json{
        {"facts", factsJson},
        {"alphaNodes", alphaJson},
        {"betaNodes", betaJson},
        {"agenda", agendaJson}
    };
}

const ReteNetwork::AlphaNode* ReteNetwork::findAlpha(std::size_t id) const {
    if (id >= _alphaIndexById.size()) return nullptr;
    const std::size_t index = _alphaIndexById[id];
    if (index == static_cast<std::size_t>(-1) || index >= _alphaNodes.size()) {
        return nullptr;
    }
    return &_alphaNodes[index];
}

ReteNetwork::AlphaNode* ReteNetwork::findAlpha(std::size_t id) {
    if (id >= _alphaIndexById.size()) return nullptr;
    const std::size_t index = _alphaIndexById[id];
    if (index == static_cast<std::size_t>(-1) || index >= _alphaNodes.size()) {
        return nullptr;
    }
    return &_alphaNodes[index];
}

std::vector<Singular*> ReteNetwork::collectTerminalSubjects(
    const std::vector<std::size_t>& terminalIds) const {
    // Collect unique subjects from terminal node memories.
    // Terminal IDs may refer to alpha or beta nodes — we check both.
    std::unordered_set<Singular*> seen;
    std::vector<Singular*> result;

    for (std::size_t termId : terminalIds) {
        // Check alpha nodes first.
        const AlphaNode* alpha = findAlpha(termId);
        if (alpha) {
            for (const auto& fact : alpha->memory) {
                if (fact->subject && seen.insert(fact->subject).second) {
                    result.push_back(fact->subject);
                }
            }
            continue;
        }
        // Check beta nodes.
        for (const auto& beta : _betaNodes) {
            if (beta.id != termId) continue;
            for (const auto& token : beta.memory) {
                Singular* subj = nullptr;
                for (const auto& fact : token.facts) {
                    if (fact->subject) { subj = fact->subject; break; }
                }
                if (subj && seen.insert(subj).second) {
                    result.push_back(subj);
                }
            }
            break;
        }
    }
    return result;
}

std::shared_ptr<Law> LawManager::createLaw(const std::string& name,
                                           const std::vector<Singular*>& authors) {
    auto law = std::make_shared<Law>(name, authors);
    add(law);
    return law;
}

std::shared_ptr<Law> LawManager::createLaw(const std::string& name,
                                           const std::string& identifier,
                                           const std::vector<Singular*>& authors) {
    // An explicit identity is a creation key, not a display-name alias.
    // Refuse duplicates here so callers never receive a fresh Law that add()
    // silently declined to register because the identifier already exists.
    if (!identifier.empty() && find(identifier)) {
        return nullptr;
    }

    auto law = std::make_shared<Law>(name, authors);
    if (!identifier.empty()) {
        law->setLawIdentifier(identifier);
    }
    add(law);
    return law;
}

void LawManager::add(const std::shared_ptr<Law>& law) {
    if (!law) return;
    const std::string id = law->getIdentifier();
    // Re-registering the exact same Law is idempotent, but a distinct Law
    // with the same authored identifier must never vanish silently. Reject
    // before touching the register or publishing any registration event.
    if (auto existing = _lawById.find(id); existing != _lawById.end()) {
        if (existing->second == law.get()) return;
        throw std::invalid_argument(
            "Duplicate live Law identifier; choose a distinct identifier before registering");
    }

    // Two simultaneously registered Laws cannot own the same durable history.
    // A restored/copied Law must explicitly fork before being registered as
    // another authored Law; silently sharing its JSONL file would merge lives.
    for (const auto& registered : _laws) {
        if (registered && registered->durableHistoryLineage() == law->durableHistoryLineage()) {
            throw std::invalid_argument(
                "Duplicate live Law history lineage; fork before registering a distinct Law");
        }
    }

    _laws.push_back(law);
    _lawById[id] = law.get();
    _lawFormation.addMember(law.get());
    // The register changed, so every conclusion the Prophetic index drew
    // about it is now about a different set of laws.
    Law::bumpTextRevision();

    // Compile continuous laws' conditions into Rete terminals at registration
    // time, so the O(Matching) path is ready from the first tick.
    if (law->activation() != Law::Activation::OnEvent &&
        law->conditionModel()) {
        compileConditionsToRete(*law);
    }

    LawRegisteredEvent event{law, std::time(nullptr)};
    Core::EventBus::instance().publish(event);

    ECA::Event echo("law-registered", law.get(), nullptr, std::time(nullptr));
    Core::EventBus::instance().publish(echo);
}

// The one manager that owns the static Singular hooks. They are statics with
// no owner of their own, and a LawManager is usually block-scoped in tests, so
// somebody has to put them back.
static LawManager* s_singularHookOwner = nullptr;
static LawManager* s_liveLawManager = nullptr;

LawManager* LawManager::live() { return s_liveLawManager; }
void LawManager::setLive(LawManager* manager) { s_liveLawManager = manager; }

LawManager::~LawManager() {
    if (s_liveLawManager == this) {
        s_liveLawManager = nullptr;
    }
    // connectToEventBus() creates two callbacks that capture this. Revoke only
    // this manager's registrations before its storage disappears; other
    // subsystems' listeners remain untouched.
    if (_ecaEventSubscription || _customEventSubscription) {
        auto& eventBus = Core::EventBus::instance();
        eventBus.unsubscribe(_ecaEventSubscription);
        eventBus.unsubscribe(_customEventSubscription);
        _ecaEventSubscription = {};
        _customEventSubscription = {};
    }
    _connected = false;

    if (s_singularHookOwner == this) {
        Singular::setPropertyChangeCallback(nullptr);
        Singular::setBeingReleasedCallback(nullptr);
        Universe::instance().setEventInterest(nullptr);
        s_singularHookOwner = nullptr;
    }
}

void LawManager::connectToEventBus() {
    // The adapter listens to the graph's own announcements: see SlowAdapter.hpp
    // for why a road that cannot hear `relation-formed` goes stale invisibly.
    _adapter.observe();
    if (_connected) return;
    _connected = true;
    s_singularHookOwner = this;

    // "Is anyone listening for this?" — which lets a law skip publishing an
    // echo nobody hears (see Law::publishAppliedEvent). Asked of the NETWORK
    // rather than the trigger table, because laws can be bound to alpha
    // nodes directly (the graph editor does, and so do tests); a trigger-only
    // answer would call those laws deaf and silently stop feeding them.
    // Captured by `this`; the owning static hook is cleared by the destructor.
    Universe::instance().setEventInterest([this](const std::string& type) {
        return _rete.hearsType(type) || _rete.hasForeignBoundAlpha();
    });

    // A being that stops existing takes its facts with it. Facts hold RAW
    // participant pointers, so one left behind is a dangling read on the next
    // tick — and until now only the law-driven unmaking path retracted them,
    // which left every being freed by ordinary scope exit (a stack-local
    // Object, a Law and the provenance Relations it owns) behind as a corpse
    // in the fact list. It went unnoticed because almost nothing ever
    // RE-READ those facts: property changes on a ComputedProperty never
    // marked them dirty. Now that they do, this is load-bearing.
    //
    // The pointer is all this may touch — see Singular::notifyBeingReleased.
    Singular::setBeingReleasedCallback([this](const Singular* being) {
        for (const std::string& subjectId : _rete.retractFactsAbout(being)) {
            _seededSubjects.erase(subjectId);
        }
        _seededBeingPointers.erase(being);
        for (auto& law : _laws) {
            law->forgetSubject(being);
        }
        _relationStateToRevalidate.erase(being);
        _adapter.forgetBeing(being);
        // …and every RELATION that held it lets go of the pointer, keeping the
        // name. Relations outlive their endpoints all the time (a Formation, a
        // provenance record, a test's own graph), and aId()/bId() call a
        // virtual through the pointer — so a stale endpoint is not a stale
        // read, it is an abort in whatever next asks the graph a question.
        // This is the one hook that hears about every being's death, so it is
        // where the graph finds out too.
        RelationManager::forgetBeingEverywhere(being);
    });

    Singular::setPropertyChangeCallback([this](Singular* owner, const std::string& name) {
        if (!owner) return;
        // A Relation RETYPED through its property: its endpoints' edge facts
        // are keyed on the type, so the old type's may now be stale and the new
        // type's missing. The old type is already overwritten, so every type in
        // play is re-checked for both ends. Before the Prophetic gate on
        // purpose: this is the edge-fact stream, not a property read.
        if (name == "type") {
            if (auto* relation = dynamic_cast<Relation*>(owner)) {
                for (const std::string& type : _relationTypesInPlay) {
                    queueRelationStateRevalidation(*relation, type);
                }
                _dirty = true;
            }
        }
        // Prophetic Rete, Pass 1/2: a property no authored condition can read
        // cannot matter, whoever just wrote it. markFactDirty scans the whole
        // fact list — one state fact per property per being — so this is the
        // difference between O(world) and O(1) on the single hottest callback
        // in the engine. It answers "no" only where the abstract
        // interpretation PROVED no; see LawManager::propheticHears.
        if (!propheticHears(name)) return;
        // Fast-path: O(1) scalar pointer lookup bypassing string heap allocations and concatenation
        if (!_rete.markFactDirty(owner, name)) {
            // No fact existed for this (being, property). Not "unchanged" —
            // UNKNOWN. seedStateFacts runs once per being, ever, so a property
            // granted after that being was first seen had nothing to dirty and
            // would never acquire a fact: the reactive path could not see it,
            // and a WhileTrue law reading it never reached that being again.
            // Deaf, permanently, with nothing reported — the failure
            // PROPHETIC_RETE.md §2 forbids, and the same shape as the relation
            // deafness of §1.2(a). Found by vocabulary_index_test §B.
            //
            // Only for beings the network has already met: one it has not is
            // the first-tick seed's job, and asserting here would race it.
            const std::string subjectId = owner->getIdentifier();
            if (_seededSubjects.count(subjectId)) {
                if (Property* prop = owner->findProperty(name)) {
                    auto stateFact = std::make_shared<ReteFact>();
                    stateFact->type = "property-state";
                    stateFact->subject = owner;
                    stateFact->subjectId = subjectId;
                    stateFact->attribute = prop->name();
                    stateFact->value = propertyValueToJson(prop->value());
                    stateFact->isState = true;
                    stateFact->dirty = false;
                    stateFact->policyRevision = TransferPolicy::instance().accessPolicyRevision();
                    _rete.assertFact(stateFact);
                }
            }
        }
        _dirty = true;
    });

    _ecaEventSubscription = Core::EventBus::instance().subscribe<ECA::Event>([this](const ECA::Event& e) {
        std::string subjectId = e.subject ? e.subject->getIdentifier() : "null";

        if (ECA::LawAuditLogger::instance().wouldLog("EVENT")) {
            // Only the audit payload needs the object identifier; Rete uses subjectId.
            std::string objectId = e.object ? e.object->getIdentifier() : "null";
            ECA::LawAuditLogger::instance().log("EVENT", "Event \"" + e.type + "\" triggered (Subject: " + subjectId + ", Object: " + objectId + ")", {
                {"eventType", e.type},
                {"eventId", e.getIdentifier()},
                {"subjectId", subjectId},
                {"objectId", objectId},
                {"timestamp", e.timestamp().toJson()}
            });
            // Events are broadcast to all laws, not specifically owned by a single law unless we are inside applyTo.
            // In applyTo we already added logForLaw.
            // This is the global event subscription, so it doesn't belong to one law.
        }

        // A being that has just left the world is released from every law
        // that named it. Formations hold RAW pointers and nothing else
        // releases them, so without this a law targeting a deleted object
        // dereferences freed memory every tick for the rest of the session.
        // This covers beings unmade by the delete tool as well as by law.
        if ((e.type == "object-destroyed" || e.type == "relation-destroyed") && e.subject) {
            releaseFromLaws(e.subject);
            _rete.retractStateFactsBySubject(e.subject->getIdentifier());
        }
        // The endpoints' edge facts, decided next tick — see
        // LawManager::_relationStateToRevalidate for why not here.
        if (e.type == "relation-destroyed" && e.subject) {
            if (auto* relation = dynamic_cast<Relation*>(e.subject)) {
                queueRelationStateRevalidation(*relation, relation->type);
                if ((relation->type == "authority-over" ||
                     (relation->getTypeLexeme() && relation->typeLabel() == "authority-over")) &&
                    relation->a()) {
                    Singular::notifyPropertyChanged(relation->a(), "authorityOver");
                }
            }
        }

        
        auto fact = std::make_shared<ReteFact>();
        fact->type = e.type;
        fact->subject = e.subject;
        fact->subjectId = subjectId;
        fact->object = e.object;
        fact->occurrence = std::make_shared<ECA::Event>(e);
        _rete.assertFact(fact);
        _dirty = true;

        if ((e.type == "object-created" || e.type == "relation-formed") && e.subject) {
            seedStateFacts(e.subject);
        }

        // The edge itself, for BOTH endpoints.
        //
        // seedStateFacts(e.subject) above is not this. On "relation-formed"
        // the subject is the RELATION being (RelationManager.cpp: `echo.subject
        // = r.get()`), so that call snapshots the Relation's own properties —
        // correct, and worth keeping — while emitting no relation-state fact
        // for either endpoint. And because seedStateFacts is gated by
        // _seededSubjects, an already-known endpoint returned immediately even
        // when it was passed one.
        //
        // So no edge formed after a being's first tick was ever indexed, and a
        // continuous `Related` law compiles terminals — which means it never
        // falls through to the sweep, never receives a candidate, and never
        // re-checks. Deaf, permanently, with nothing reported anywhere.
        // FORMATION_RETE.md §1.2(a); guarded by rete_relation_state_test.
        if (e.type == "relation-formed" && e.subject) {
            if (auto* relation = dynamic_cast<Relation*>(e.subject)) {
                if (_relationTypesInPlay.count(relation->type)) {
                    // Both ends are safe to name HERE, and only here: an edge
                    // being formed this instant has two live endpoints. The
                    // back-seed below cannot assume that and does not.
                    assertRelationStateFact(relation->a(), relation->type);
                    assertRelationStateFact(relation->b(), relation->type);
                }
            }
        }
    });

    _customEventSubscription = Core::EventBus::instance().subscribe<Core::Event::Custom>([this](const Core::Event::Custom& e) {
        if (!e.relation) return;
        
        std::string evType = e.relation->type;
        std::string aId = e.relation->aId();
        std::string bId = e.relation->bId();
        
        if (ECA::LawAuditLogger::instance().wouldLog("EVENT")) {
            ECA::LawAuditLogger::instance().log("EVENT", "Custom Event \"" + evType + "\" triggered (Id: " + e.relation->getIdentifier() + ")", {
                {"eventType", evType},
                {"eventId", e.relation->getIdentifier()},
                {"sourceId", aId},
                {"targetId", bId}
            });
        }
        
        auto fact = std::make_shared<ReteFact>();
        fact->type = evType;
        fact->subject = e.relation->a();
        fact->subjectId = aId;
        fact->object = e.relation->b();
        
        _rete.assertFact(fact);
        _dirty = true;
    });


    // Per-node action outcomes reach the audit log through the application
    // record (Law::applyTo), which knows the law, the subject, AND whether
    // the write landed. A second, thinner line per successful node here was
    // duplicate noise on the hot path.
}

// ---------------------------------------------------------------------------
// Prophetic Rete — the ahead-of-time half.
//
// Zach's realization (`docs/architecture/law/B-time Rete.md`): in Earthcall
// nothing changes by itself. Every change comes from a Law doing authored
// mathematics on an exposed property, or from a First Mover. The Laws are
// data, and they exist before they fire — so the engine can work out where a
// change could possibly matter BEFORE the change happens, and only has to
// resolve the concrete value when it does.
//
// This is where that ahead-of-time work is kept current. The analysis lives in
// PropheticRete.cpp; all that happens here is deciding when to redo it.
// ---------------------------------------------------------------------------

void LawManager::syncProphetic() {
    const std::uint64_t revision = Law::textRevision();
    if (_propheticRevision == revision) return;   // the law text has not moved

    _prophetic.rebuild(_laws);
    _propheticRevision = revision;

    // Say what was concluded. A condition no authored law can drive into its
    // satisfying range is exactly the thing an author stares at wondering why
    // their law never fires, and the engine already knows.
    for (const auto& finding : _prophetic.unreachable()) {
        const std::string message = "Law \"" + finding.lawId +
            "\" has a condition on " + finding.path + " that cannot be satisfied: " + finding.why;
        const nlohmann::json details = {
            {"lawId", finding.lawId},
            {"path", finding.path},
            {"why", finding.why},
            {"selfImpossible", finding.selfImpossible}
        };
        // The prophetic index reports the authored id. Resolve its live Law
        // before writing; a stale finding must never create an ambiguous
        // identifier-keyed history file.
        if (Law* sourceLaw = find(finding.lawId)) {
            ECA::LawAuditLogger::instance().logForLaw(
                sourceLaw->durableHistoryLineage(), "LAW", message, details);
        }
        if (ECA::LawAuditLogger::instance().wouldLog("LAW")) {
            ECA::LawAuditLogger::instance().log("LAW", message, details);
        }
    }
}

bool LawManager::propheticHears(const std::string& propertyName) const {
    ++_propheticCounters.asked;

    // Three ways to fail open, in the order they are cheapest to check.
    //
    // (1) STALE. A law was added, removed, or edited since the last rebuild,
    //     so the index describes a different law set than the one that is
    //     live. One integer compare, and it is the reason the gate is safe to
    //     consult from a callback that runs between ticks.
    if (_propheticRevision != Law::textRevision()) return true;
    // (2) INCOMPLETE. Some law reads through a closure, a collision test, or a
    //     condition kind this build cannot read. Nothing may be pruned around
    //     a law whose reads are not enumerable.
    if (!_prophetic.complete()) return true;
    // (3) FOREIGN ALPHA. A node bound with a hand-written predicate (the graph
    //     editor, a test, a channel) matches on whatever it likes, and no law
    //     text accounts for it. Deliberately NOT hasOpaqueBoundAlpha(), which
    //     counts every compiled condition too — an authored condition's reads
    //     are exactly the law's own text, which this index has read.
    if (_rete.hasForeignBoundAlpha()) return true;

    if (_prophetic.anyConditionReads(propertyName)) return true;
    ++_propheticCounters.filtered;
    return false;
}

std::vector<Law::ApplicationRecord> LawManager::tick() {
    // (A one-shot dump of every registered law lived here from 698059e0, the
    // same performance commit that lost the OnBecomeTrue edge check. It printed
    // to stderr on the first tick of every process — every test run, every app
    // launch — and said nothing anyone was reading. Removed 2026-09-16. What a
    // Person or an agent needs from a law register is in the Law Author window
    // and in LawAuditLogger, both of which can be asked rather than shouted.)
    auto T0 = glfwGetTime();

    syncProphetic();
    // A derived reading registered or removed since the terminals were built
    // changes which conditions may be indexed at all: every law re-decides.
    if (_compiledDerivedReadingRevision != derivedReadingRevision()) {
        _compiledDerivedReadingRevision = derivedReadingRevision();
        _compiledConditionRevision.clear();
    }
    for (const auto& law : _laws) {
        if (law) syncReteCompilation(*law);
    }
    auto T1 = glfwGetTime();

    // Introduce any being the network has not met. Only while connected: the
    // property-change callback installed by connectToEventBus() is what keeps
    // a seeded fact current, and a snapshot nothing refreshes is worse than no
    // snapshot — the reactive path would answer confidently from stale values.
    // Disconnected, the sweep below reads the beings themselves and is right.
    //
    // The first sweep seeds every available being. Further sweeps are needed
    // only after a structural revision: admitted/released beings or new authored
    // property names bump that revision. In between, connectToEventBus() keeps
    // existing facts current through the property-change and relation callbacks.
    // This avoids the temporary Universe::beings() vector on steady frames.
    // dynamic_property_reachability_test witnesses BOTH invalidation paths.
    if (_connected) {
        const uint64_t currentRevision = Universe::instance().structuralRevision();
        if (_lastSeededStructuralRevision != currentRevision) {
            _lastSeededStructuralRevision = currentRevision;
            for (Singular* being : Universe::instance().beings()) {
                seedStateFacts(being);
            }
        }
    }

    refreshVocabularyIndex();
    revalidateRelationStateFacts();

    auto T2 = glfwGetTime();

    if (_rete.hasDirtyFacts()) {
        _rete.evaluateDirty();
        _dirty = true;
    }

    std::vector<Law::ApplicationRecord> records;
    for (int round = 0; round < _maxChainRounds && _dirty; ++round) {
        _dirty = false;
        const std::size_t consumed = _rete.facts().size();
        std::vector<ReteActivation> agenda = _rete.drainAgenda();
        for (const auto& activation : agenda) {
            Law* law = find(activation.lawId);
            if (!law) continue;
            if (law->activation() != Law::Activation::OnEvent) continue;
            Singular* subject = activation.token.facts.empty()
                                    ? nullptr
                                    : activation.token.facts.front()->subject;
            Singular* eventObject = activation.token.facts.empty()
                                        ? nullptr
                                        : activation.token.facts.front()->object;

            // Keep the Event Singular itself available while these nodes
            // evaluate. Rete owns the copy because the EventBus publisher may
            // already have returned; participant aliases remain compatible.
            const Event* occurrence = nullptr;
            const auto& triggers = triggersOf(law->getIdentifier());
            for (const auto& fact : activation.token.facts) {
                if (fact && fact->occurrence &&
                    (triggers.empty() ||
                     std::find(triggers.begin(), triggers.end(), fact->type) != triggers.end())) {
                    occurrence = fact->occurrence.get();
                    break;
                }
            }
            Universe::EventScope eventScope(
                occurrence ? occurrence->subject : subject,
                occurrence ? occurrence->object : eventObject,
                occurrence);

            if (law->scope() == Law::Scope::Everyone) {
                std::vector<Singular*> subjects = sweepSubjects(*law);
                for (Singular* being : subjects) {
                    if (!being || Universe::instance().isUnmade(being)) continue;
                    bool usedDirect = false;
                    if (!candidateConditionsSatisfied(*law, *being, &usedDirect)) continue;
                    if (law->drives() &&
                        hasDriveSession(law->getIdentifier(), being->getIdentifier())) {
                        if (law->retrigger() == Law::Retrigger::Absorb) continue;
                        restartDriveSession(*law, being->getIdentifier());
                    }
                    applyAndMaybeDrive(*law, *being, records, usedDirect);
                }
                continue;
            }

            if (!subject || Universe::instance().isUnmade(subject)) continue;
            if (law->drives() &&
                hasDriveSession(law->getIdentifier(), subject->getIdentifier())) {
                if (law->retrigger() == Law::Retrigger::Absorb) {
                    continue;
                }
                restartDriveSession(*law, subject->getIdentifier());
            }
            applyAndMaybeDrive(*law, *subject, records);
        }
        _rete.retractFirst(consumed);
    }

    const std::vector<std::shared_ptr<Law>> continuousLaws = _laws;
    for (const auto& law : continuousLaws) {
        if (!law || law->activation() == Law::Activation::OnEvent) continue;
        if (!law->isEnabled() || !law->isAuthored()) continue;

        const std::string lawId = law->getIdentifier();

        if (!gatesHold(*law)) {
            std::vector<const Singular*> released;
            for (const auto& [subject, held] : law->conditionMemory()) {
                if (held) released.push_back(subject);
            }
            for (const Singular* subject : released) {
                law->rememberConditionState(subject, false);
                law->forgetOnset(subject);
            }
            continue;
        }

        auto termIt = _reteTerminals.find(lawId);
        const bool hasTerminals =
            _connected && termIt != _reteTerminals.end() && !termIt->second.empty();



        if (hasTerminals && (law->activation() == Law::Activation::WhileTrue || law->activation() == Law::Activation::OnBecomeTrue)) {
            std::vector<std::size_t> termIds;
            termIds.reserve(termIt->second.size());
            for (const auto& info : termIt->second) termIds.push_back(info.nodeId);

            std::vector<Singular*> subjects = _rete.collectTerminalSubjects(termIds);

            const auto& targets = law->targets().getMembers();
            if (!targets.empty()) {
                std::unordered_set<const Singular*> allowed(targets.begin(), targets.end());
                subjects.erase(std::remove_if(subjects.begin(), subjects.end(),
                                              [&allowed](Singular* s) {
                                                  return allowed.count(s) == 0;
                                              }),
                               subjects.end());
            }

            // DEPARTURE (FORMATION_RETE.md §8 rung 7, 2026-09-15). Terminal
            // membership is a CANDIDATE set, not the truth. An alpha keeps a
            // subject for as long as ANY fact about it once passed, but its
            // predicate reads the whole subject: `Compare(x > y)` filters on `x`,
            // so when `y` makes it false no fact re-evaluates and the subject
            // stays. The same holds for InRegion, Zone, and a typed Related whose
            // far end changed. Such a subject was never released: an OnBecomeTrue
            // law never re-armed (it fired once in its lifetime), and a WhileTrue
            // law's onset (`time.sinceApplied`) never reset. So every candidate's
            // condition is decided against the live world here — membership
            // proposes, the condition decides (PROPHETIC_RETE.md §2).
            //
            // EXACTLY ONE evaluation per candidate, and that is load-bearing for
            // cost. Law::applyTo already evaluates the condition, so a subject
            // about to be applied is verified BY the application: `Applied` means
            // it held, `ConditionsFailed` means it did not. A separate
            // conditionsSatisfied() runs only where nothing is applied (an
            // OnBecomeTrue subject already holding, an absorbed drive) or where
            // applyTo refused before reaching the condition (authority,
            // jurisdiction). Verifying first AND applying doubled a quantifier
            // law's tick (118 -> 218 ms at 320 beings, quantifier_scaling_test).
            //
            // WHICH SUBJECTS FIRE — still LOAD-BEARING, and lost twice before
            // (04c52ed4, 698059e0):
            //   WhileTrue    is a LEVEL: applied to every candidate, every tick;
            //                the ones whose application fails the condition
            //                are released.
            //   OnBecomeTrue is an EDGE: applied only to a candidate that was
            //                NOT holding; one already holding is checked, not
            //                applied. CLAUDE.md: "Event-transitions must be
            //                edges, not levels." Guarded by
            //                tests/law/edge_reactive_path_test.cpp (edges) and
            //                tests/law/reactive_departure_test.cpp (departure).
            //
            // Onset is recorded BEFORE applying, as it always was, so an action
            // reading time.sinceApplied on its first tick sees 0; it is withdrawn
            // if the application shows the condition did not hold.
            std::unordered_set<const Singular*> matching;
            matching.reserve(subjects.size());
            const bool level = law->activation() == Law::Activation::WhileTrue;
            for (Singular* subject : subjects) {
                if (!subject || Universe::instance().isUnmade(subject)) continue;
                const bool wasHolding = law->lastConditionState(subject);

                if (!level && wasHolding) {
                    if (law->conditionsSatisfied(*subject)) matching.insert(subject);
                    continue;   // released below if it no longer holds
                }

                if (!wasHolding) {
                    law->rememberConditionState(subject, true);
                    if (Universe::instance().hasClock()) {
                        law->rememberOnset(subject, Universe::instance().now());
                    }
                }

                bool holds = false;
                if (law->drives()) {
                    const std::string subjectId = subject->getIdentifier();
                    if (hasDriveSession(lawId, subjectId) &&
                        law->retrigger() == Law::Retrigger::Absorb) {
                        holds = law->conditionsSatisfied(*subject);
                    } else {
                        if (hasDriveSession(lawId, subjectId)) {
                            restartDriveSession(*law, subjectId);
                        }
                        const Law::ApplicationResult result =
                            applyAndMaybeDrive(*law, *subject, records);
                        holds = result == Law::ApplicationResult::Applied ||
                                (result != Law::ApplicationResult::ConditionsFailed &&
                                 law->conditionsSatisfied(*subject));
                    }
                } else {
                    const Law::ApplicationResult result =
                        applyAndMaybeDrive(*law, *subject, records);
                    holds = result == Law::ApplicationResult::Applied ||
                            (result != Law::ApplicationResult::ConditionsFailed &&
                             law->conditionsSatisfied(*subject));
                }

                if (holds) {
                    matching.insert(subject);
                } else if (!wasHolding) {
                    law->rememberConditionState(subject, false);
                    law->forgetOnset(subject);
                }
            }

            std::vector<const Singular*> released;
            for (const auto& [subject, held] : law->conditionMemory()) {
                if (held && matching.count(subject) == 0) released.push_back(subject);
            }
            for (const auto* subject : released) {
                law->rememberConditionState(subject, false);
                law->forgetOnset(subject);
            }
            continue;
        }

        // OnBecomeTrue and laws without Rete terminals: full sweep path.
        std::vector<Singular*> subjects = sweepSubjects(*law);

        for (Singular* subject : subjects) {
            if (!subject || Universe::instance().isUnmade(subject)) continue;
            bool usedDirect = false;
            const bool holds = candidateConditionsSatisfied(*law, *subject, &usedDirect);
            const bool wasHolding = law->lastConditionState(subject);
            law->rememberConditionState(subject, holds);

            if (holds && !wasHolding && Universe::instance().hasClock()) {
                law->rememberOnset(subject, Universe::instance().now());
            } else if (!holds && wasHolding) {
                law->forgetOnset(subject);
            }

            const bool fire = law->activation() == Law::Activation::WhileTrue
                                  ? holds
                                  : (holds && !wasHolding);
            if (!fire) continue;
            // The condition was decided just above, on this subject, with
            // nothing in between: deciding it again inside applyTo doubled the
            // sweep's cost (442 vs 233 ms/tick for a bare ForAll at 320 beings,
            // quantifier_scaling_test, once quantifiers stopped carrying an
            // unsound alpha — disjunction_candidate_test). The reactive path
            // already applies exactly once per candidate; this is the same rule.
            // A restarted drive session is the one intervening step, so then
            // the condition is re-checked as before.
            bool decided = true;
            if (law->drives() &&
                hasDriveSession(law->getIdentifier(), subject->getIdentifier())) {
                if (law->retrigger() == Law::Retrigger::Absorb) {
                    continue;
                }
                restartDriveSession(*law, subject->getIdentifier());
                decided = usedDirect;
            }
            applyAndMaybeDrive(*law, *subject, records, decided);
        }
    }
    auto T3 = glfwGetTime();
    runDriveSessions(records);
    auto T4 = glfwGetTime();
    reapUnmade();
    auto T5 = glfwGetTime();

    _tickTiming.syncMs  = static_cast<float>((T1 - T0) * 1000.0);
    _tickTiming.seedMs  = static_cast<float>((T2 - T1) * 1000.0);
    _tickTiming.evalMs  = static_cast<float>((T3 - T2) * 1000.0);
    _tickTiming.driveMs = static_cast<float>((T4 - T3) * 1000.0);
    _tickTiming.reapMs  = static_cast<float>((T5 - T4) * 1000.0);
    _tickTiming.totalMs = static_cast<float>((T5 - T0) * 1000.0);

    return records;
}

Law::ApplicationResult LawManager::applyAndMaybeDrive(
    Law& law, Singular& subject,
    std::vector<Law::ApplicationRecord>& records,
    bool conditionsAlreadySatisfied) {
    const Law::ApplicationResult result =
        conditionsAlreadySatisfied ? law.applyToAfterConditions(subject)
                                   : law.applyTo(subject);
    if (law.applicationLog().empty()) return result;
    const Law::ApplicationRecord& record = law.applicationLog().back();
    records.push_back(record);

    if (result != Law::ApplicationResult::Applied) return result;
    maybeStartDriveSession(law, subject);
    return result;
}

bool LawManager::gatesHold(const Law& law) const {
    const auto& compiledGates = law.compiledGates();
    if (compiledGates.empty()) return true;

    // A gate ignores its subject, so ANY Singular answers it identically — and
    // the law itself is one, always alive, and never a member of the world it
    // is asked about. Deliberately not a member of the population: a world may
    // legitimately be empty at this moment.
    ECA::Event probe;
    probe.type = "law-gate";
    Singular& standIn = const_cast<Law&>(law);
    bool gatesInitiallyTrue = true;
    for (const auto& predicate : compiledGates) {
        if (!predicate(probe, standIn)) {
            gatesInitiallyTrue = false;
            break;
        }
    }

    // If the gate is already false, the law won't run AT ALL, so it can't possibly
    // execute its actions to flip the gate. We can safely hoist the FALSE!
    if (!gatesInitiallyTrue) return false;

    // THE GUARD THAT MAKES HOISTING TRUE SOUND.
    // If the gates are TRUE, but the law writes to a qualified root, the law might 
    // flip the gate to FALSE partway through its per-subject execution.
    // In that case, we CANNOT hoist the true! We must return true to force the 
    // per-subject fallback loop to evaluate the gate properly for each subject.
    if (law.writesQualifiedRoots()) {
        return true;
    }

    return true;
}

// Rebuild the vocabulary index, but only when the world's shape has moved.
//
// One pass over the beings for ALL laws, replacing one pass PER LAW. In a
// steady frame — nothing made, unmade, or granted a property — this is a single
// integer compare and returns immediately.
//
// The index is keyed on the property names some law requires. That set only
// grows within a session and is cheap to check, so a law authored later cannot
// find a name missing from the index: a new name forces a rebuild too, exactly
// as a structural change does. Missing a name would omit candidates, and an
// omitted candidate is a law gone deaf (PROPHETIC_RETE.md §2) — so the check is
// conservative in the safe direction and rebuilds when unsure.
void LawManager::refreshVocabularyIndex() const {
    const uint64_t revision = Universe::instance().structuralRevision();
    const uint64_t textRevision = Law::textRevision();
    // Nothing has moved: not the shape of the world, not a word of law text.
    // Two integer compares, and this is the whole of a steady frame's sweep
    // preparation. Before, the name set below was rebuilt on every call —
    // see _vocabularyNamesRevision for what that cost.
    if (revision == _vocabularyBuiltAt && textRevision == _vocabularyNamesRevision) return;

    std::unordered_set<std::string> wanted;
    for (const auto& law : _laws) {
        if (!law) continue;
        for (const std::string& name : law->requiredProperties()) wanted.insert(name);
    }
    _vocabularyNamesRevision = textRevision;

    // Law text moved but the vocabulary it names did not (an action edited, a
    // law renamed): the index still describes the right names.
    if (revision == _vocabularyBuiltAt && wanted == _indexedNames) return;

    _vocabularyIndex.clear();
    _indexedNames = std::move(wanted);
    _vocabularyBuiltAt = revision;
    if (_indexedNames.empty()) return;

    // Pre-populate _vocabularyIndex for all _indexedNames so that vector addresses
    // remain stable, and build a lookup map from string_view to target vector pointers.
    // This avoids string allocations and map lookups inside the being iteration loop.
    std::unordered_map<std::string_view, std::vector<Singular*>*> vectorMap;
    vectorMap.reserve(_indexedNames.size());
    for (const std::string& name : _indexedNames) {
        vectorMap[name] = &_vocabularyIndex[name];
    }

    // ONE PASS PER BEING, not one per (being, name).
    //
    // This loop used to call beingCarriesProperty for every indexed name, and
    // that function walks listProperties() to catch dotted children (`shape`
    // matching `shape.fillet`). So a rebuild materialised each being's whole
    // property list once PER NAME. Measured in Synthesis Studio Living (535
    // beings, 43 names): one rebuild cost 132-208 ms — a visible freeze on any
    // tick that granted a property or admitted a being, since those are exactly
    // what move structuralRevision. Now the list is walked ONCE per being, and
    // each name it finds is tested against the indexed set.
    //
    // Bolt Optimization: Direct pointer map lookup and vector pointer set collection
    // avoids temporary std::string allocations and std::unordered_map lookups per property
    // per being during vocabulary index building.
    //
    // The membership rule is unchanged, and must stay that way: this index and
    // Law::couldApplyTo have to agree, or the sweep proposes candidates the
    // filter rejects (wasted work) or omits ones it would accept (a silently
    // deaf law). Guarded by tests/law/vocabulary_index_test.cpp §H, which asks
    // both invariants of every being: nothing reached that couldApplyTo
    // rejects, and nothing whose condition holds left unreached.
    for (Singular* being : Universe::instance().beings()) {
        if (!being) continue;
        // Asked the other way round: what does THIS being carry that some law
        // names? Looking each indexed name up on the being instead costs a
        // linear scan of its property names per name (findProperty walks a
        // parallel array) — the 43 scans per being this used to pay.
        // listProperties() materialises every authored property's bridge, so
        // this walk sees dynamic properties too, which is what keeps the
        // membership rule identical to beingCarriesProperty's.
        std::unordered_set<std::vector<Singular*>*> carried;
        for (Property* prop : being->listProperties()) {
            if (!prop) continue;
            const std::string propNameStr = prop->name();
            const std::string_view propName = propNameStr;
            auto hit = vectorMap.find(propName);
            if (hit != vectorMap.end()) carried.insert(hit->second);
            // The dotted-child rule: a being carrying `shape.fillet` carries `shape`.
            for (std::size_t dot = propName.find('.'); dot != std::string_view::npos;
                 dot = propName.find('.', dot + 1)) {
                auto root = vectorMap.find(propName.substr(0, dot));
                if (root != vectorMap.end()) carried.insert(root->second);
            }
        }
        for (std::vector<Singular*>* vec : carried) {
            vec->push_back(being);
        }
    }

    // Clean up empty vector entries to match previous behavior where unreferenced
    // indexed names had no key in _vocabularyIndex.
    for (auto it = _vocabularyIndex.begin(); it != _vocabularyIndex.end(); ) {
        if (it->second.empty()) {
            it = _vocabularyIndex.erase(it);
        } else {
            ++it;
        }
    }
}

// Choose the highest CURRENT SOUND candidate tier for one Law.
//
// The important split is temporal:
//   refreshCandidateRoute() may inspect the structures that describe the Law;
//   sweepSubjects() consumes ONE cached answer.
//
// So a steady frame pays one map lookup plus revision/generation comparisons,
// not "try adapter, then scan all required properties, then fall back". The
// selected tier can still iterate its RESULT set — O(matches) is the point —
// but deciding WHICH structure to trust is O(1) per Law after refresh.
//
// Currency follows DERIVED_STATE_LEDGER.md: law text, world structure and the
// relation graph are distinct signals. An adapter road is selected only when
// its law condition revision matches, it is current, and it is STRICTLY
// narrower than the lower vocabulary/sweep candidate set. Equal-width higher
// tiers are refused: a higher label that buys no narrowing is pure overhead.
void LawManager::refreshCandidateRoute(const Law& law) const {
    const std::string lawId = law.getIdentifier();
    const std::uint64_t textRevision = Law::textRevision();
    const std::uint64_t structural = Universe::instance().structuralRevision();
    const bool hasGraph = Universe::instance().hasRelationGeneration();
    const std::size_t graph = hasGraph ? Universe::instance().relationGeneration() : 0;
    const std::uint64_t adapterGeneration =
        _useSlowAdapter ? _adapter.candidateGenerationFor(lawId) : 0;

    auto existing = _candidateRoutes.find(lawId);
    if (existing != _candidateRoutes.end()) {
        const CandidateRoute& route = existing->second;
        if (route.lawTextRevision == textRevision &&
            route.conditionRevision == law.conditionRevision() &&
            route.structuralRevision == structural &&
            route.hasRelationGeneration == hasGraph &&
            (!hasGraph || route.relationGeneration == graph) &&
            route.adapterRouteGeneration == adapterGeneration) {
            return;
        }
    }

    ++_candidateRouteRefreshCount;
    CandidateRoute chosen;
    chosen.lawTextRevision = textRevision;
    chosen.conditionRevision = law.conditionRevision();
    chosen.structuralRevision = structural;
    chosen.relationGeneration = graph;
    chosen.hasRelationGeneration = hasGraph;
    chosen.adapterRouteGeneration = adapterGeneration;

    // Tier 0 floor: whole eligible world. We need only its CARDINALITY here,
    // not the vector itself, to decide whether a higher tier is narrower.
    std::size_t lowerCount = Universe::instance().beings().size();

    // Tier 2 vocabulary route. Its "route" is simply the rarest required name.
    // Pick it when the index is refreshed, not once per use of sweepSubjects.
    const auto& required = law.requiredProperties();
    if (!required.empty()) {
        refreshVocabularyIndex();
        chosen.tier = CandidateTier::Vocabulary;
        const std::vector<Singular*>* seed = nullptr;
        for (const std::string& name : required) {
            auto it = _vocabularyIndex.find(name);
            if (it == _vocabularyIndex.end()) {
                // Proven empty is the narrowest possible vocabulary answer.
                chosen.vocabularySeed = name;
                lowerCount = 0;
                seed = nullptr;
                break;
            }
            if (!seed || it->second.size() < seed->size()) {
                seed = &it->second;
                chosen.vocabularySeed = name;
            }
        }
        if (seed) lowerCount = seed->size();
    }

    // Higher retained-road tiers. AdapterRoad remains the discovery layer.
    // A sound single positive conjunctive road can now GRADUATE into a direct
    // Law -> concrete-bearer route and stop re-proving the same category edge
    // on every event.
    if (_useSlowAdapter) {
        const auto routeRevision = _adapterRouteRevision.find(lawId);
        const bool routesMatchLaw =
            routeRevision != _adapterRouteRevision.end() &&
            routeRevision->second == law.conditionRevision();

        const std::vector<Singular*>* road = nullptr;
        if (routesMatchLaw && _adapter.candidateViewFor(lawId, road) && road) {
            bool madeDirect = false;
            const ConditionModel* model = law.conditionModel();

            if (_useLawDirect && model && law.conditionPredicateCount() == 1) {
                std::vector<std::pair<std::string, std::string>> routes;
                model->collectCategoryRoutes(routes);
                if (routes.size() == 1) {
                    std::vector<Singular*> direct;
                    direct.reserve(road->size());
                    for (Singular* being : *road) {
                        if (!being || Universe::instance().isUnmade(being)) continue;
                        // required-property membership is structural currency:
                        // dynamic property insert/erase bumps structuralRevision.
                        if (law.couldApplyTo(*being)) direct.push_back(being);
                    }

                    // Equal-width Direct is still useful: unlike an equal-width
                    // AdapterRoad, it removes a proved condition conjunct.
                    if (direct.size() <= lowerCount) {
                        chosen.tier = CandidateTier::LawDirect;
                        chosen.vocabularySeed.clear();
                        chosen.directSubjects = std::move(direct);
                        chosen.directRelationType = routes[0].first;
                        chosen.directOtherId = routes[0].second;
                        chosen.directResidual =
                            model->compileAssumingCategoryRoute(
                                chosen.directRelationType, chosen.directOtherId);
                        madeDirect = true;
                    }
                }
            }

            if (!madeDirect && road->size() < lowerCount) {
                chosen.tier = CandidateTier::AdapterRoad;
                chosen.vocabularySeed.clear();
            }
        }
    }

    _candidateRoutes[lawId] = std::move(chosen);
}

std::string LawManager::candidateTierFor(const Law& law) const {
    refreshCandidateRoute(law);
    auto it = _candidateRoutes.find(law.getIdentifier());
    if (it == _candidateRoutes.end()) return "sweep";
    switch (it->second.tier) {
        case CandidateTier::LawDirect:   return "law-direct";
        case CandidateTier::AdapterRoad: return "adapter-road";
        case CandidateTier::Vocabulary: return "vocabulary";
        case CandidateTier::Sweep:       return "sweep";
    }
    return "sweep";
}

// Who a law sweeps when it has no targets Formation: consume one cached,
// current route and let couldApplyTo / the condition remain the truth.
std::vector<Singular*> LawManager::sweepSubjects(const Law& law) const {
    const auto& targets = law.targets().getMembers();
    if (!targets.empty()) {
        // An explicit targets Formation is the author's own answer to "whom".
        std::vector<Singular*> chosen;
        chosen.reserve(targets.size());
        for (Singular* target : targets) {
            if (target && !Universe::instance().isUnmade(target)) chosen.push_back(target);
        }
        return chosen;
    }

    refreshCandidateRoute(law);
    auto routeIt = _candidateRoutes.find(law.getIdentifier());
    if (routeIt == _candidateRoutes.end()) {
        // Defensive widening. A missing cache entry may cost a sweep; it must
        // never cost a Law its subjects.
        return Universe::instance().beings();
    }

    const CandidateRoute& route = routeIt->second;

    if (route.tier == CandidateTier::LawDirect) {
        std::vector<Singular*> chosen;
        chosen.reserve(route.directSubjects.size());
        for (Singular* being : route.directSubjects) {
            if (being && !Universe::instance().isUnmade(being)) {
                chosen.push_back(being);
            }
        }
        return chosen;
    }

    if (route.tier == CandidateTier::AdapterRoad) {
        const std::vector<Singular*>* travelled = nullptr;
        if (_adapter.candidateViewFor(law.getIdentifier(), travelled) && travelled) {
            std::vector<Singular*> chosen;
            chosen.reserve(travelled->size());
            for (Singular* being : *travelled) {
                if (!being || Universe::instance().isUnmade(being)) continue;
                if (law.couldApplyTo(*being)) chosen.push_back(being);
            }
            return chosen;
        }

        // The road went stale between selection and consumption. Refuse it,
        // invalidate the decision and immediately descend one rung.
        invalidateCandidateRoute(law.getIdentifier());
        refreshCandidateRoute(law);
        routeIt = _candidateRoutes.find(law.getIdentifier());
        if (routeIt == _candidateRoutes.end()) return Universe::instance().beings();
    }

    const CandidateRoute& fallback = routeIt->second;
    if (fallback.tier == CandidateTier::Vocabulary) {
        refreshVocabularyIndex();
        auto seedIt = _vocabularyIndex.find(fallback.vocabularySeed);
        if (seedIt == _vocabularyIndex.end()) return {};

        std::vector<Singular*> chosen;
        chosen.reserve(seedIt->second.size());
        for (Singular* being : seedIt->second) {
            if (!being || Universe::instance().isUnmade(being)) continue;
            if (law.couldApplyTo(*being)) chosen.push_back(being);
        }
        return chosen;
    }

    // Tier 0: complete over-approximating floor.
    return Universe::instance().beings();
}

bool LawManager::candidateConditionsSatisfied(
    const Law& law, const Singular& subject, bool* usedLawDirect) const {
    if (usedLawDirect) *usedLawDirect = false;

    // A/B fidelity: Direct OFF is the immediately-pre-Direct executor, not
    // "pre-Direct plus one new map/currency check per candidate".
    if (!_useLawDirect) return law.conditionsSatisfied(subject);

    // sweepSubjects() selected/refreshed the route immediately before the
    // candidate loop. Consume that one decision; do not re-run route selection
    // once per candidate and turn O(1)-per-Law planning into O(matches).
    auto it = _candidateRoutes.find(law.getIdentifier());
    if (it == _candidateRoutes.end() ||
        it->second.tier != CandidateTier::LawDirect ||
        !it->second.directResidual) {
        return law.conditionsSatisfied(subject);
    }

    if (usedLawDirect) *usedLawDirect = true;
    ECA::Event event;
    event.type = "law-evaluate";
    event.subject = const_cast<Singular*>(&subject);
    return it->second.directResidual(event, subject);
}

// ---------------------------------------------------------------------------
// The reaper. Every pass of the tick is done; no snapshot vector, no agenda
// activation, and no applyTo stack frame still holds a pointer to a victim.
// Only now is it safe to free — and before freeing, every Formation that
// names the victim must let go, because Formations hold RAW pointers and
// Zone::removeObject only releases the ones held by other Objects. A law
// targeting a destroyed object used to dereference freed memory every tick
// for the rest of the session.
// ---------------------------------------------------------------------------
void LawManager::reapUnmade() {
    if (!Universe::instance().hasUnmakings()) return;
    // Snapshot the victims for the fact purge below; reapUnmadeBeings consumes
    // the queue and does the freeing.
    const std::vector<Singular*> victims = Universe::instance().unmakings();

    // Release from OUR laws directly rather than waiting for the
    // "object-destroyed" announcement to come back around. The subscription
    // still exists — it is what catches beings the delete tool unmakes — but
    // a LawManager's own bookkeeping must not depend on whether it is
    // currently connected to the bus.
    // Laws among the victims are retired by THIS manager: they are ours to
    // free, not a Zone's objects. Collected before anything is released.
    std::vector<std::string> retiredLaws;
    for (Singular* victim : victims) {
        auto* law = dynamic_cast<Law*>(victim);
        if (law && !law->isFirstMover() && find(law->getIdentifier()) == law) {
            retiredLaws.push_back(law->getIdentifier());
        }
    }
    for (Singular* victim : victims) {
        releaseFromLaws(victim);
    }
    reapUnmadeBeings();
    // The unmaking announcement became a fact carrying a pointer that is now
    // dangling, and facts outlive the round that asserted them. Purge them:
    // a law that responds to unmaking hears it live, through the bus, while
    // the being still exists — it must not be handed the corpse next tick.
    for (Singular* victim : victims) {
        _rete.retractFactsAbout(victim);
    }
    // Only now, with no fact or Law still pointing at them, free the Laws —
    // and take them out of the active Zone's authored closure so Save Zone
    // stops naming them.
    for (const auto& id : retiredLaws) {
        remove(id);
        if (ZoneManager* zones = ZoneManager::live()) zones->retireLawFromActiveZone(id);
    }
}

// The freeing itself, callable without a LawManager: a compiled Destroy node
// fired by a tool or a test defers exactly the same way, and something has to
// finish what it started.
void reapUnmadeBeings() {
    if (!Universe::instance().hasUnmakings()) return;
    std::vector<Singular*> victims = Universe::instance().takeUnmakings();
    Universe::instance().bumpStructuralRevision();

    // Collect the Zones BEFORE any removal: beings() rebuilds from the
    // provider each call, and a Zone is not what we are freeing anyway.
    std::vector<Zone*> zones;
    for (Singular* being : Universe::instance().beings()) {
        if (auto* zone = dynamic_cast<Zone*>(being)) zones.push_back(zone);
    }

    for (Singular* victim : victims) {
        auto* asObject = dynamic_cast<Object*>(victim);
        if (!asObject) continue;
        for (Zone* zone : zones) {
            if (zone->removeObject(asObject)) break;   // publishes object-destroyed
        }
    }
}

// A being that leaves the world leaves every law that named it. Called by the
// reaper and by the "object-destroyed" subscriber, so beings unmade by the
// delete tool are released too — not only the ones a law unmade.
void LawManager::releaseFromLaws(Singular* being) {
    if (!being) return;
    for (const auto& law : _laws) {
        if (!law) continue;
        const bool hadTarget = law->targets().hasMember(being);
        const bool hadAuthor = law->authors().hasMember(being);
        law->targets().removeMember(being);
        law->conditions().removeMember(being);
        law->authors().removeMember(being);
        if (hadTarget) Singular::notifyPropertyChanged(law.get(), "targets");
        if (hadAuthor) Singular::notifyPropertyChanged(law.get(), "authors");
    }
    const std::string id = being->getIdentifier();
    // Forget that we introduced it to the network, so an id reused by a later
    // being is seeded afresh instead of being taken for one we already know.
    _seededSubjects.erase(id);
    _seededBeingPointers.erase(being);
    _driveSessions.erase(
        std::remove_if(_driveSessions.begin(), _driveSessions.end(),
                       [&id, this](const DriveSession& s) {
                           if (s.subjectId == id) {
                               _driveSessionKeys.erase({s.lawId, s.subjectId});
                               return true;
                           }
                           return false;
                       }),
        _driveSessions.end());
}

void LawManager::restartDriveSession(Law& law, const std::string& subjectId) {
    // The retrigger IS a new t=0 (the author chose Restart): the session
    // keeps its identity but its clock and event participants begin again.
    if (!Universe::instance().hasClock()) return;
    const double now = Universe::instance().now();
    for (auto& session : _driveSessions) {
        if (session.lawId != law.getIdentifier() || session.subjectId != subjectId) {
            continue;
        }
        session.onset = now;
        session.eventSubjectId.clear();
        session.eventObjectId.clear();
        if (Universe::instance().hasApplicationEvent()) {
            if (Singular* s = Universe::instance().applicationEventSubject()) {
                session.eventSubjectId = s->getIdentifier();
            }
            if (Singular* o = Universe::instance().applicationEventObject()) {
                session.eventObjectId = o->getIdentifier();
            }
        }
        Singular* subject = nullptr;
        for (Singular* being : Universe::instance().beings()) {
            if (being && being->getIdentifier() == subjectId) { subject = being; break; }
        }
        if (subject) {
            law.rememberOnset(subject, now);
        }
        return;
    }
}

void LawManager::maybeStartDriveSession(Law& law, Singular& subject) {
    // Driving is the law's AUTHORED choice, not an inference from what it
    // reads. WhileTrue needs no session — it re-applies on its own.
    if (!law.drives()) return;
    if (law.activation() == Law::Activation::WhileTrue) return;
    if (!Universe::instance().hasClock()) return;

    const std::string subjectId = subject.getIdentifier();
    for (const auto& session : _driveSessions) {
        if (session.lawId == law.getIdentifier() && session.subjectId == subjectId) {
            return;   // already driving this subject
        }
    }
    const double onset = Universe::instance().now();
    law.rememberOnset(&subject, onset);
    DriveSession session;
    session.lawId = law.getIdentifier();
    session.subjectId = subjectId;
    session.onset = onset;
    // Remember the launching event's participants (when there is one) so
    // "@event.*" paths keep resolving for the drive's whole life.
    if (Universe::instance().hasApplicationEvent()) {
        if (Singular* s = Universe::instance().applicationEventSubject()) {
            session.eventSubjectId = s->getIdentifier();
        }
        if (Singular* o = Universe::instance().applicationEventObject()) {
            session.eventObjectId = o->getIdentifier();
        }
    }
    _driveSessionKeys.insert({law.getIdentifier(), subjectId});
    _driveSessions.push_back(std::move(session));
}

void LawManager::runDriveSessions(std::vector<Law::ApplicationRecord>& records) {
    if (_driveSessions.empty() || !Universe::instance().hasClock()) return;
    const double now = Universe::instance().now();

    // ONE snapshot for the whole pass. Universe::beings() rebuilds the vector
    // from the provider on every call — every object, law, relation, and zone
    // in the world — and this used to happen three times per session per tick
    // (subject, event subject, event object).
    const std::vector<Singular*> beings = Universe::instance().beings();

    for (auto it = _driveSessions.begin(); it != _driveSessions.end();) {
        Law* law = find(it->lawId);
        const auto findBeing = [&](const std::string& id) -> Singular* {
            if (id.empty()) return nullptr;
            for (Singular* being : beings) {
                if (being && being->getIdentifier() == id) return being;
            }
            if (law) {
                for (Singular* target : law->targets().getMembers()) {
                    if (!target || Universe::instance().isUnmade(target)) continue;
                    if (target->getIdentifier() == id) return target;
                }
            }
            return nullptr;
        };
        Singular* subject = law ? findBeing(it->subjectId) : nullptr;

        // A law or being that left the world ends its sessions silently.
        if (!law || !subject || !law->isEnabled()) {
            if (law && subject) law->forgetOnset(subject);
            _driveSessionKeys.erase({it->lawId, it->subjectId});
            it = _driveSessions.erase(it);
            continue;
        }

        // The launching event's participants stay addressable ("@event.*")
        // for the drive's whole life; a participant that left the world
        // resolves to nothing. Restores on every exit path.
        Universe::EventScope eventScope(findBeing(it->eventSubjectId),
                                        findBeing(it->eventObjectId));

        // The authored bounds ARE the duration — and ANY bound variable may
        // cut them (time, another being's position, the subject's own
        // state). The drive lives while the function is still defined for
        // the subject; checked in the law's application context so
        // time.sinceApplied resolves like any other input variable. A law
        // whose action has no bounded function drives until disabled.
        bool alive = true;
        if (law->hasActionModel()) {
            Universe::OnsetScope onsetScope(it->onset);
            alive = law->actionModel()->definedFor(*subject);
        }
        if (!alive && now > it->onset) {
            law->forgetOnset(subject);
            Core::EventBus::instance().publish(
                ECA::Event{"law-drive-finished", subject, nullptr, std::time(nullptr)});
            _driveSessionKeys.erase({it->lawId, it->subjectId});
            it = _driveSessions.erase(it);
            continue;
        }

        // The starting tick already applied the law (t=0) when it fired.
        if (now > it->onset) {
            // The session owns this drive's t=0 — reassert it so applyTo's
            // context matches even if the law's edge memory moved meanwhile.
            law->rememberOnset(subject, it->onset);
            law->applyTo(*subject);
            if (!law->applicationLog().empty()) {
                records.push_back(law->applicationLog().back());
            }
        }
        ++it;
    }
}

bool LawManager::remove(const std::string& lawId) {
    auto it = std::find_if(_laws.begin(), _laws.end(), [&](const std::shared_ptr<Law>& law) {
        return law && law->getIdentifier() == lawId;
    });
    if (it == _laws.end()) return false;

    _rete.unbindLaw(lawId);
    _triggers.erase(lawId);
    _reteTerminals.erase(lawId);
    _compiledConditionRevision.erase(lawId);
    _lawFormation.removeMember(it->get());

    // Detach the owning reference before final destruction. Singular's
    // release callback walks the live Law register; destroying a Law while
    // its shared_ptr is still visible here makes that callback call into a
    // half-destructed Law.
    std::shared_ptr<Law> removed = std::move(*it);
    _laws.erase(it);
    _lawById.erase(lawId);
    removed.reset();
    _adapter.forgetLaw(lawId);
    Law::bumpTextRevision();

    _driveSessions.erase(
        std::remove_if(_driveSessions.begin(), _driveSessions.end(),
                       [&lawId, this](const DriveSession& s) {
                           if (s.lawId == lawId) {
                               _driveSessionKeys.erase({s.lawId, s.subjectId});
                               return true;
                           }
                           return false;
                       }),
        _driveSessions.end());

    return true;
}

void LawManager::bindTrigger(const std::string& lawId, const std::string& eventType) {
    if (eventType.empty()) return;
    auto& bound = _triggers[lawId];
    if (std::find(bound.begin(), bound.end(), eventType) != bound.end()) return;
    bound.push_back(eventType);
    _rete.bindLawToAlpha(lawId, _rete.internTypeAlpha(eventType));
    // Binding backfills any still-live fact of this type onto the agenda. Mark
    // the manager dirty so a round actually drains that backlog — a law bound
    // mid-tick (laws may create laws) would otherwise wait for the next
    // unrelated event before hearing what was already asserted. Only when
    // something is genuinely pending, so an ordinary bind on a quiet network
    // does not buy a wasted round.
    if (!_rete.agenda().empty()) _dirty = true;
}

void LawManager::unbindTrigger(const std::string& lawId, const std::string& eventType) {
    auto it = _triggers.find(lawId);
    if (it == _triggers.end()) return;
    auto& bound = it->second;
    const bool had = std::find(bound.begin(), bound.end(), eventType) != bound.end();
    bound.erase(std::remove(bound.begin(), bound.end(), eventType), bound.end());
    // Surgical: unbind this law from THAT type's shared node. The old code
    // tore down every binding and rebuilt the survivors on brand-new nodes,
    // which leaked a node per call and left the other laws bound to nodes
    // that were about to be orphaned.
    if (had) {
        _rete.unbindLawFromAlpha(lawId, _rete.internTypeAlpha(eventType));
    }
    if (bound.empty()) _triggers.erase(it);
}

const std::vector<std::string>& LawManager::triggersOf(const std::string& lawId) const {
    static const std::vector<std::string> kNone;
    auto it = _triggers.find(lawId);
    return it == _triggers.end() ? kNone : it->second;
}

void LawManager::seedStateFacts(Singular* being) {
    if (!being) return;
    // Fast path: avoid virtual getIdentifier() and string allocations on every tick
    // if this pointer is already known to have been seeded.
    if (_seededBeingPointers.count(being)) return;

    const std::string subjectId = being->getIdentifier();
    if (subjectId.empty()) return;
    if (!_seededSubjects.insert(subjectId).second) {
        _seededBeingPointers.insert(being);
        return;   // already known
    }
    _seededBeingPointers.insert(being);

    for (auto* prop : being->listProperties()) {
        if (!prop) continue;
        auto stateFact = std::make_shared<ReteFact>();
        stateFact->type = "property-state";
        stateFact->subject = being;
        stateFact->subjectId = subjectId;
        stateFact->attribute = prop->name();
        stateFact->value = propertyValueToJson(prop->value());
        stateFact->isState = true;
        stateFact->dirty = false;
        stateFact->policyRevision = TransferPolicy::instance().accessPolicyRevision();
        _rete.assertFact(stateFact);
    }

    // A being's EDGES are state too.
    //
    // ConditionNode::compileToRete has always filtered Related alphas on a
    // "relation-state" fact type — and nothing in the tree ever asserted one.
    // So a Related condition inside a CONTINUOUS law compiled to a terminal
    // that no fact could ever reach, and because a law with terminals never
    // falls through to the sweep, the law was deaf with no error anywhere:
    // exactly what PROPHETIC_RETE.md §2 forbids. Every "every instance of this
    // category, every tick" law in the tree was in that state, the Synthesis
    // Studio's slider among them.
    //
    // One candidate fact per (endpoint, relation type). A typed Related
    // alpha admits the full type even while a Formation is mounting.
    // Application and departure check the live graph for the actual edge.
    // Only the relation's own TYPE is read here, never its far endpoint.
    // `Relation::bId()` dereferences `_b` for a virtual getIdentifier(), and a
    // relation whose far end has already been destroyed is a real thing to
    // find in a graph — control_patterns_test holds several, left behind by
    // scoped Objects. This loop is not the place to discover that: it runs on
    // every being on the first tick, and one stale edge would take the whole
    // engine down. No far endpoint is needed to seed a candidate.
    // Narrowed to the relation types some law actually names. A Related alpha
    // filters on nothing but the type, so a fact whose type no condition
    // mentions can wake no node — this is a provably-IMPOSSIBLE narrowing, the
    // only kind PROPHETIC_RETE.md §2 permits, and it keeps a graph of hundreds
    // of edges from asserting a fact per edge per being.
    // BOTH ENDPOINTS, not only the source. This loop used to read
    // `relation->a() != being`, so the network could traverse a->b and never
    // b->a — the one structural gap FORMATION_RETE.md §2 names. A law whose
    // condition looked along an edge from the far side matched nobody, and
    // said nothing about it.
    //
    // Comparing `relation->b()` is a POINTER compare and does not dereference
    // the far end, which is what keeps the guarantee below intact.
    if (!_relationTypesInPlay.empty()) {
        std::vector<Relation*> edges;
        if (!Universe::instance().relationsInvolving(*being, edges)) {
            edges = Universe::instance().relations();
        }
        for (Relation* relation : edges) {
            if (!relation) continue;
            if (relation->a() != being && relation->b() != being) continue;
            if (!_relationTypesInPlay.count(relation->type)) continue;
            assertRelationStateFact(being, relation->type);
        }
    }
}

// Emit edge facts for relation types that have only just entered play.
//
// Iterates BEINGS and asks which relations touch each of them, rather than
// iterating relations and naming their endpoints. That is not a stylistic
// choice: the being comes from the Universe provider, so it is alive and safe
// to dereference for its identifier, whereas a relation's endpoint may already
// have been destroyed — control_patterns_test holds several such edges, left
// behind by scoped Objects, and naming one would take the whole engine down.
// The far end is compared by POINTER and never read.
//
// Bounded: runs only on the compile that first introduces a type, and the
// vocabulary only grows, so the whole session pays one pass per distinct
// relation type. This must stay off the per-tick path — see the To-Do item
// about moving per-frame seeding to admission.
void LawManager::backSeedRelationStateFacts(const std::unordered_set<std::string>& types) {
    if (types.empty()) return;
    const std::vector<Relation*> relations = Universe::instance().relations();
    if (relations.empty()) return;
    for (Singular* being : Universe::instance().beings()) {
        if (!being) continue;
        std::vector<Relation*> edges;
        if (!Universe::instance().relationsInvolving(*being, edges)) {
            edges = relations;
        }
        for (Relation* relation : edges) {
            if (!relation) continue;
            if (relation->a() != being && relation->b() != being) continue;
            if (!types.count(relation->type)) continue;
            assertRelationStateFact(being, relation->type);
        }
    }
}

// One edge fact for one endpoint. Shared by the first-tick seed above, the
// relation-formed handler, and the back-seed in compileConditionsToRete, so
// the three cannot drift into asserting differently shaped facts — the same
// reasoning as ReteNetwork's alphaToken/joinedToken helpers.
//
// Deliberately NOT gated by _seededSubjects: see the header.
void LawManager::assertRelationStateFact(Singular* endpoint, const std::string& relationType) {
    if (!endpoint) return;
    const std::string subjectId = endpoint->getIdentifier();
    if (subjectId.empty()) return;
    // Idempotent. An alpha filters on `attribute` alone, so a second identical
    // fact wakes exactly the nodes the first already woke and tells them
    // nothing new — it only makes every future propagation scan longer.
    // Skipping it is not a narrowing: the fact it would have added is already
    // live and already in those memories.
    if (_rete.hasRelationStateFact(endpoint, relationType)) return;
    auto edgeFact = std::make_shared<ReteFact>();
    edgeFact->type = "relation-state";
    edgeFact->subject = endpoint;
    edgeFact->subjectId = subjectId;
    edgeFact->attribute = relationType;
    edgeFact->isState = true;
    edgeFact->dirty = false;
    _rete.assertFact(edgeFact);
}

// See the header: the retraction half of the edge-fact stream.
void LawManager::queueRelationStateRevalidation(const Relation& relation,
                                                const std::string& relationType) {
    if (!_relationTypesInPlay.count(relationType)) return;   // no fact was ever asserted
    if (Singular* a = relation.a()) _relationStateToRevalidate[a].insert(relationType);
    if (Singular* b = relation.b()) _relationStateToRevalidate[b].insert(relationType);
}

void LawManager::revalidateRelationStateFacts() {
    if (_relationStateToRevalidate.empty()) return;
    auto pending = std::move(_relationStateToRevalidate);
    _relationStateToRevalidate.clear();

    std::vector<Relation*> edges;
    for (const auto& entry : pending) {
        // Non-const only because the Universe and fact APIs take Singular*;
        // nothing here writes to the being.
        Singular* being = const_cast<Singular*>(entry.first);
        const auto& types = entry.second;
        if (!being || Universe::instance().isUnmade(being)) continue;
        if (!Universe::instance().relationsInvolving(*being, edges)) {
            edges = Universe::instance().relations();
        }
        const std::string beingId = being->getIdentifier();
        const auto involves = [&](const Relation& r) {
            // Pointer when bound, kept identifier when not — the same identity
            // rule the Related predicate uses (ConditionModel.cpp).
            const auto isBeing = [&](const Singular* ptr, const std::string& keptId) {
                return ptr ? ptr == being : (!beingId.empty() && keptId == beingId);
            };
            return isBeing(r.a(), r.a() ? std::string() : r.aId()) ||
                   isBeing(r.b(), r.b() ? std::string() : r.bId());
        };
        for (const std::string& type : types) {
            const bool stillHeld = std::any_of(edges.begin(), edges.end(), [&](Relation* r) {
                return r && r->type == type && involves(*r);
            });
            if (stillHeld) {
                // A retype can make an edge newly of this type; make sure the
                // fact exists (idempotent).
                assertRelationStateFact(being, type);
            } else if (_rete.retractRelationStateFact(being, type)) {
                _dirty = true;
            }
        }
    }
}

// Hand the adapter the roads a law travels, when its TEXT changes rather than
// per tick.
//
// Deliberately NOT inside compileConditionsToRete: that runs only for laws that
// want Rete terminals (`activation() != OnEvent`), and the laws that actually
// reach sweepSubjects — where the adapter is read — are OnEvent laws scoped to
// Everyone. Hooking the compile path registered roads for exactly the laws that
// never use them, and none for the ones that do. Found by
// slow_adapter_parity_test, which measured the adapter serving nothing at all.
void LawManager::syncAdapterRoutes(Law& law) {
    if (!_useSlowAdapter) return;   // off means off: nothing noted, nothing walked
    const std::string lawId = law.getIdentifier();
    auto known = _adapterRouteRevision.find(lawId);
    if (known != _adapterRouteRevision.end() && known->second == law.conditionRevision()) {
        return;
    }
    _adapterRouteRevision[lawId] = law.conditionRevision();
    if (!law.conditionModel()) {
        _adapter.forgetLaw(lawId);
        return;
    }
    std::vector<std::pair<std::string, std::string>> routes;
    law.conditionModel()->collectCategoryRoutes(routes);
    _adapter.noteLaw(lawId, routes);
}

std::size_t LawManager::serviceSlowAdapterClock(double wallSeconds) {
    if (!_useSlowAdapter) return 0;

    // Priming establishes this clock's own next Moment. In particular, enabling
    // the adapter does NOT make the frame that enabled it perform maintenance.
    if (!_slowAdapterClockPrimed) {
        _slowAdapterClockPrimed = true;
        _slowAdapterNextAt = wallSeconds + kSlowAdapterPeriodSeconds;
        return 0;
    }
    if (wallSeconds < _slowAdapterNextAt) return 0;

    // Never replay missed periods. A long foreground stall must not be followed
    // by N maintenance slices in one frame; the slow clock resumes from now.
    _slowAdapterNextAt = wallSeconds + kSlowAdapterPeriodSeconds;
    ++_slowAdapterMaintenanceRuns;

    // Route discovery belongs to the same slow temporal domain as route
    // maintenance. A Law edited between maintenance Moments simply falls back
    // to the complete sweep until this catches up (sweepSubjects verifies the
    // condition revision before consulting the adapter).
    for (const auto& law : _laws) {
        if (law) syncAdapterRoutes(*law);
    }

    return _adapter.step(Relevance::SlowAdapter::Budget{});
}

void LawManager::syncReteCompilation(Law& law) {
    const std::string lawId = law.getIdentifier();
    const bool wantsRete =
        law.activation() != Law::Activation::OnEvent && law.conditionModel() != nullptr;

    auto revIt = _compiledConditionRevision.find(lawId);
    const bool alreadyCompiled = revIt != _compiledConditionRevision.end();

    if (!wantsRete) {
        // Cleared its condition, or became an OnEvent law. Terminals compiled
        // from a condition it no longer holds would keep queueing it.
        if (alreadyCompiled) {
            _rete.unbindLaw(lawId);
            _reteTerminals.erase(lawId);
            _compiledConditionRevision.erase(revIt);
        }
        return;
    }

    if (alreadyCompiled && revIt->second == law.conditionRevision()) return;
    compileConditionsToRete(law);
}

void LawManager::compileConditionsToRete(Law& law) {
    const std::string lawId = law.getIdentifier();
    // Every relation type this law names joins the seeding vocabulary. Only
    // grows: a type that was in play stays in play for the session, which
    // costs a few facts and can never make a law deaf.
    //
    // But growing the vocabulary is not enough on its own. seedStateFacts only
    // emits edge facts for types ALREADY in play when it ran, and it runs once
    // per being — so a law authored after the world was seeded named a type
    // nobody had ever emitted a fact for, and was deaf to every edge that
    // already existed. Same defect as the relation-formed handler above, one
    // step removed: FORMATION_RETE.md §1.2(a) calls this its second shape.
    //
    // So: back-seed the types this compile is the FIRST to name.
    if (law.conditionModel()) {
        std::unordered_set<std::string> named;
        law.conditionModel()->collectRelationTypes(named);
        std::unordered_set<std::string> newlyInPlay;
        for (const std::string& type : named) {
            if (_relationTypesInPlay.insert(type).second) newlyInPlay.insert(type);
        }
        if (!newlyInPlay.empty()) backSeedRelationStateFacts(newlyInPlay);
    }
    // Stamped first, and unconditionally: the paths below that give up early
    // (no model, nothing compilable) are still a complete answer for THIS
    // revision, and re-deciding it every tick would be a standing tax.
    _compiledConditionRevision[lawId] = law.conditionRevision();


    // Unbind old terminals for this law (if recompiling).
    auto oldIt = _reteTerminals.find(lawId);
    if (oldIt != _reteTerminals.end()) {
        // The old condition nodes are still in the rete — we need to unbind
        // the law from them. The nodes themselves will be dropped by
        // dropUnboundAlphaNodes if nothing else reads them.
        _rete.unbindLaw(lawId);
        _reteTerminals.erase(oldIt);
    }

    if (!law.conditionModel()) return;
    const ConditionModel& model = *law.conditionModel();

    // A condition reading through a derived reading (`growth.evaluation.value`)
    // reads something no change fact announces: the report moves when a BOUND
    // INPUT does, and nothing dirties the subject's facts then. Terminals
    // would admit the subject only on the edits that happen to touch its
    // `growth.*` facts, and the law would go deaf to the rest. No index; the
    // continuous sweep decides it every tick against the live reading.
    // Codex's admission rule, 2026-10-19 23:58; witnessed by
    // tests/law/derived_reading_law_test.cpp.
    if (model.readsUntrackedDerivedReading()) return;

    // Compile the tree into the rete network, getting terminal node IDs.
    std::vector<std::size_t> terminals = model.compileToRete(_rete, lawId);
    if (terminals.empty()) return;

    // Determine whether each terminal is an alpha or beta node.
    std::vector<TerminalInfo> infos;
    infos.reserve(terminals.size());
    for (std::size_t termId : terminals) {
        bool isBeta = !_rete.isAlphaNode(termId);
        infos.push_back({termId, isBeta});

        // Bind the law to each terminal so that the Rete network knows to
        // queue activations for this law when facts match.
        if (isBeta) {
            _rete.bindLawToBeta(lawId, termId);
        } else {
            _rete.bindLawToAlpha(lawId, termId);
        }
    }
    _reteTerminals[lawId] = std::move(infos);
}

void LawManager::loadFromJson(const nlohmann::json& j) {
    // A non-object payload has no Law fields; treating it as an empty world
    // would silently erase every authored Law during replace-all.
    if (!j.is_object())
        throw std::invalid_argument("Invalid Law world payload; expected an object");
    // A JSON integer may be an unsigned 64-bit value or exceed C++ int range.
    // Reject it BEFORE replace-all rather than silently narrowing or throwing
    // after destroying the existing Law register.
    const auto fitsPersistedInt = [](const nlohmann::json& value) {
        if (value.is_number_unsigned())
            return value.get<std::uint64_t>() <=
                   static_cast<std::uint64_t>(std::numeric_limits<int>::max());
        if (!value.is_number_integer()) return false;
        const auto number = value.get<std::int64_t>();
        return number >= static_cast<std::int64_t>(std::numeric_limits<int>::min()) &&
               number <= static_cast<std::int64_t>(std::numeric_limits<int>::max());
    };
    if (j.contains("maxChainRounds") && !fitsPersistedInt(j["maxChainRounds"]))
        throw std::invalid_argument("Invalid Law maxChainRounds");
    // Reject conflicting persisted histories BEFORE replace-all mutates the
    // live register. Two different Laws (including engine-owned First Movers)
    // must never append to the same lineage-scoped JSONL file.
    std::unordered_set<std::string> persistedLineages;
    // Duplicate authored identifiers would otherwise be silently discarded by
    // add(), including an authored Law that shadows an engine-owned First Mover.
    // Reject these before replace-all can discard the previous live world.
    std::unordered_set<std::string> persistedLawIds;
    for (const auto& existing : _laws) {
        if (existing && existing->isFirstMover())
            persistedLawIds.insert(existing->getIdentifier());
    }
    if (j.contains("laws")) {
        if (!j["laws"].is_array())
            throw std::invalid_argument("Invalid authored Laws array");
        for (const auto& savedLaw : j["laws"]) {
            if (!savedLaw.is_object())
                throw std::invalid_argument("Invalid authored Law entry");
            // Law::fromJson consumes these primitive fields only after the old
            // register is destroyed. Fail closed on malformed types up front.
            for (const char* field : {"name", "conditionMode"}) {
                auto value = savedLaw.find(field);
                if (value != savedLaw.end() && !value->is_string())
                    throw std::invalid_argument("Invalid authored Law string field");
            }
            for (const char* field : {"enabled", "drives"}) {
                auto value = savedLaw.find(field);
                if (value != savedLaw.end() && !value->is_boolean())
                    throw std::invalid_argument("Invalid authored Law boolean field");
            }
            for (const char* field : {"authority", "activation", "scope", "retrigger"}) {
                auto value = savedLaw.find(field);
                if (value != savedLaw.end() && !fitsPersistedInt(*value))
                    throw std::invalid_argument("Invalid authored Law integer field");
            }
            // Nested models are parsed by Law::fromJson after replace-all.
            // Parse them once here as a read-only preflight, so malformed
            // paths, kinds, bindings or descendants cannot erase live Laws.
            for (const char* field : {"conditionModel", "actionModel"}) {
                auto model = savedLaw.find(field);
                if (model == savedLaw.end()) continue;
                if (!model->is_object())
                    throw std::invalid_argument("Invalid authored Law model object");
                try {
                    if (std::string_view(field) == "conditionModel")
                        (void)ConditionNode::fromJson(*model);
                    else
                        (void)ActionNode::fromJson(*model);
                } catch (const nlohmann::json::exception&) {
                    throw std::invalid_argument("Invalid authored Law nested model");
                }
            }
            // Authored properties use a typed, potentially throwing codec in
            // Law::fromJson. Preflight every present property before replace-all
            // so malformed nested values cannot erase the previous Law register.
            // Preserve the legacy behavior of ignoring non-object containers.
            auto authoredProperties = savedLaw.find("authoredProperties");
            if (authoredProperties != savedLaw.end() && authoredProperties->is_object()) {
                for (auto property = authoredProperties->begin();
                     property != authoredProperties->end(); ++property) {
                    try {
                        (void)propertyValueFromJson(property.value());
                    } catch (const nlohmann::json::exception&) {
                        throw std::invalid_argument("Invalid authored Law property value");
                    }
                }
            }
            // RelationManager::loadFromJson deserializes each provenance edge
            // after the previous Law register has been destroyed. Preflight
            // the same codec without binding live endpoints, so malformed
            // relation types, events, attachments or typed properties cannot
            // turn a rejected world into a partially replaced one. A legacy
            // non-array provenance payload is still ignored by that loader.
            auto provenance = savedLaw.find("provenance");
            if (provenance != savedLaw.end() && provenance->is_array()) {
                for (const auto& edge : *provenance) {
                    try {
                        (void)Relation::fromJson(edge);
                    } catch (const nlohmann::json::exception&) {
                        throw std::invalid_argument("Invalid authored Law provenance relation");
                    }
                }
            }
            auto idIt = savedLaw.find("id");
            if (idIt != savedLaw.end()) {
                if (!idIt->is_string() || idIt->get<std::string>().empty())
                    throw std::invalid_argument("Invalid authored Law identifier");
                if (!persistedLawIds.insert(idIt->get<std::string>()).second)
                    throw std::invalid_argument("Duplicate persisted Law identifier");
            }
            // A malformed reference list would otherwise throw only after
            // replace-all has already removed the previous world's Laws.
            // Validate the shape before mutating the live register.
            for (const char* field : {"authors", "targets"}) {
                auto references = savedLaw.find(field);
                if (references == savedLaw.end()) continue;
                if (!references->is_array())
                    throw std::invalid_argument("Invalid authored Law reference list");
                for (const auto& reference : *references) {
                    if (!reference.is_string())
                        throw std::invalid_argument("Invalid authored Law reference identifier");
                }
            }
            auto it = savedLaw.find("durableHistoryLineage");
            if (it == savedLaw.end()) continue; // Legacy Law: fresh lineage on restore.
            if (!it->is_string() ||
                !validDurableHistoryLineage(it->get<std::string>()))
                throw std::invalid_argument("Invalid authored Law history lineage");
            if (!persistedLineages.insert(it->get<std::string>()).second)
                throw std::invalid_argument("Duplicate persisted Law history lineage");
        }
    }
    // Trigger payloads are consumed after replace-all too; reject malformed
    // entries before any existing Law or First Mover history is disturbed.
    if (j.contains("triggers")) {
        const auto& triggers = j["triggers"];
        if (!triggers.is_object())
            throw std::invalid_argument("Invalid authored Law trigger map");
        for (auto it = triggers.begin(); it != triggers.end(); ++it) {
            if (!it.value().is_array())
                throw std::invalid_argument("Invalid authored Law trigger list");
            for (const auto& trigger : it.value()) {
                if (!trigger.is_string())
                    throw std::invalid_argument("Invalid authored Law trigger type");
            }
        }
    }
    // First Movers are absent from authored "laws", but their persisted
    // histories share the same uniqueness namespace.
    if (j.contains("firstMoverHistoryLineages")) {
        const auto& histories = j["firstMoverHistoryLineages"];
        if (!histories.is_object())
            throw std::invalid_argument("Invalid First Mover history lineage map");
        for (const auto& law : _laws) {
            if (!law || !law->isFirstMover()) continue;
            auto it = histories.find(law->getIdentifier());
            if (it == histories.end()) continue;
            if (!it->is_string() ||
                !validDurableHistoryLineage(it->get<std::string>()))
                throw std::invalid_argument("Invalid First Mover history lineage");
            if (!persistedLineages.insert(it->get<std::string>()).second)
                throw std::invalid_argument("Duplicate persisted Law history lineage");
        }
    }
    // Law::fromJson constructs a fresh Law (and consumes one generated ID)
    // before restoring its explicit persisted ID. Calculate the post-reservation
    // high-water mark WITHOUT changing the process-global counter: a rejected
    // world must not exhaust future Law creation as a side effect.
    unsigned long long nextAfterRestore = g_nextLawId.load();
    for (const auto& reservedId : persistedLawIds) {
        if (const auto required = nextLawIdAfterRestoring(reservedId))
            nextAfterRestore = std::max(nextAfterRestore, *required);
    }
    // Preflight the available ID budget before replacing any authored Law or
    // First Mover history. World-load callers must serialize Law construction.
    if (j.contains("laws") &&
        j["laws"].size() > std::numeric_limits<unsigned long long>::max() -
                               nextAfterRestore) {
        throw std::overflow_error("Insufficient generated Law identifiers for world load");
    }
    // Only a validated, sufficiently funded world may reserve explicit IDs.
    // Reserve them before constructing legacy Laws without an "id", or a
    // legacy constructor could collide with a later explicit saved identifier.
    for (const auto& reservedId : persistedLawIds) {
        claimLawIdAtLeast(reservedId);
    }
    // Replace-all, like the world loader — EXCEPT first movers, whose truth
    // lives in the engine and survives every load.
    std::vector<std::shared_ptr<Law>> firstMovers;
    for (const auto& law : _laws) {
        if (!law) continue;
        if (law->isFirstMover()) {
            firstMovers.push_back(law);
            continue;
        }
        _rete.unbindLaw(law->getIdentifier());
        _lawFormation.removeMember(law.get());
        _triggers.erase(law->getIdentifier());
        _reteTerminals.erase(law->getIdentifier());
        _compiledConditionRevision.erase(law->getIdentifier());
    }
    std::vector<std::shared_ptr<Law>> oldLaws = std::move(_laws);
    _laws = std::move(firstMovers);
    _lawById.clear();
    for (const auto& law : _laws) {
        if (law) _lawById[law->getIdentifier()] = law.get();
    }
    oldLaws.clear();
    _driveSessions.clear();
    _driveSessionKeys.clear();
    Law::bumpTextRevision();
    _reteTerminals.clear();
    _compiledConditionRevision.clear();

    if (j.contains("maxChainRounds")) {
        _maxChainRounds = j["maxChainRounds"].get<int>();
    } else {
        _maxChainRounds = 8;
    }

    const auto findBeing = [](const std::string& id) -> Singular* {
        for (Singular* being : Universe::instance().beings()) {
            if (being && being->getIdentifier() == id) return being;
        }
        // A keyed Person still answers to a name the migration ledger signed
        // over to their key (Laws authored as "Zach" before Zach had one).
        for (Singular* being : Universe::instance().beings()) {
            if (auto* person = dynamic_cast<Person*>(being);
                person && Identity::personAnswersTo(*person, id)) return being;
        }
        // A Law authored by a foreign First Mover (MCP) names that mover's
        // cryptographic id. It reattaches only while the mover stands.
        return Identity::FirstMoverRegister::instance().authorFor(id);
    };

    // Rebind surviving First Movers BEFORE registering authored Laws. Otherwise
    // a stale lineage from the previous world can falsely collide with an
    // incoming authored Law, even when the saved world assigns distinct
    // histories to both. Preflight above validates their persisted uniqueness.
    // Restore the persisted history of each engine-owned First Mover without
    // deserializing its authority or executable definition. These engine Laws
    // survive replace-all loads, so a legacy world (or missing map entry) must
    // NOT inherit the previously loaded world's lineage. Mint a fresh,
    // unclaimed history instead of attributing another world's records.
    const nlohmann::json* histories = j.contains("firstMoverHistoryLineages")
        ? &j["firstMoverHistoryLineages"] : nullptr;
    for (const auto& law : _laws) {
        if (!law || !law->isFirstMover()) continue;
        if (histories) {
            auto it = histories->find(law->getIdentifier());
            if (it != histories->end()) {
                law->_durableHistoryLineage = it->get<std::string>();
                continue;
            }
        }
        law->forkDurableHistoryLineage();
    }

    if (j.contains("laws")) {
        for (const auto& lj : j["laws"]) {
            auto law = Law::fromJson(lj);
            // World references reattach BY IDENTIFIER. An author who is not
            // in the world stays detached: the law remains Unauthored and
            // cannot fire — visible in the Law Author, never silent.
            if (lj.contains("authors")) {
                for (const auto& idJson : lj["authors"]) {
                    if (Singular* being = findBeing(idJson.get<std::string>())) {
                        law->addAuthor(*being);
                    }
                }
            }
            if (lj.contains("targets")) {
                for (const auto& idJson : lj["targets"]) {
                    if (Singular* being = findBeing(idJson.get<std::string>())) {
                        law->addTarget(*being);
                    }
                }
            }
            add(law);
        }
    }
    if (j.contains("triggers")) {
        for (auto it = j["triggers"].begin(); it != j["triggers"].end(); ++it) {
            // A trigger for a law that is not in the register binds nothing
            // real: it creates a live binding on an alpha node whose
            // activations resolve to null every tick, forever. Saved worlds
            // accumulate these as laws come and go.
            if (!find(it.key())) continue;
            for (const auto& type : it.value()) {
                bindTrigger(it.key(), type.get<std::string>());
            }
        }
    }

    // Re-apply the Person's first-mover gates onto the engine-owned survivors.
    // Missing keys leave the first mover at its boot default (on, except
    // channels that opt in disabled). A first mover that is not in this
    // world yet cannot be addressed — that is the same covenant as authors.
    if (j.contains("firstMoverEnabled") && j["firstMoverEnabled"].is_object()) {
        for (auto it = j["firstMoverEnabled"].begin(); it != j["firstMoverEnabled"].end(); ++it) {
            Law* law = find(it.key());
            if (!law || !law->isFirstMover()) continue;
            if (it.value().is_boolean()) law->setEnabled(it.value().get<bool>());
        }
    }

    // Compile continuous laws' conditions into Rete terminals.
    // This must happen after add() and after trigger binding, because the
    // condition model needs to be set and the Rete network populated.
    for (const auto& law : _laws) {
        if (!law) continue;
        if (law->activation() == Law::Activation::OnEvent) continue;
        if (!law->conditionModel()) continue;
        compileConditionsToRete(*law);
    }
}

Law* LawManager::find(const std::string& lawId) const {
    auto it = _lawById.find(lawId);
    if (it != _lawById.end()) return it->second;
    return nullptr;
}

std::vector<std::shared_ptr<Law>> LawManager::getByAuthor(const std::string& authorId) const {
    std::vector<std::shared_ptr<Law>> result;
    for (const auto& law : _laws) {
        if (!law) continue;
        for (auto* author : law->authors().getMembers()) {
            if (author && author->getIdentifier() == authorId) {
                result.push_back(law);
                break;
            }
        }
    }
    return result;
}

std::vector<Law::ApplicationRecord> LawManager::applyAllTo(Singular& target) {
    std::vector<Law::ApplicationRecord> records;
    for (const auto& law : _laws) {
        if (!law) continue;
        law->applyTo(target);
        if (!law->applicationLog().empty()) {
            records.push_back(law->applicationLog().back());
        }
    }
    return records;
}

std::vector<Law::ApplicationRecord> LawManager::applyAllToTargets() {
    std::vector<Law::ApplicationRecord> records;
    for (const auto& law : _laws) {
        if (!law) continue;
        auto lawRecords = law->applyToTargets();
        records.insert(records.end(), lawRecords.begin(), lawRecords.end());
    }
    return records;
}

void LawManager::forkAllDurableHistoryLineages() {
    // An explicit copied-world fork must re-key BOTH authored Laws and the
    // surviving engine-owned First Movers. Never reuse a source-world lineage,
    // even if the copied Law was renamed or a previous fork is already live.
    // Prepare every new identity first: failure cannot partially fork the
    // register or rewrite any previously saved world's history.
    std::unordered_set<std::string> forbidden;
    for (const auto& law : _laws) {
        if (law) forbidden.insert(law->durableHistoryLineage());
    }

    std::vector<std::pair<Law*, std::string>> staged;
    staged.reserve(_laws.size());
    for (const auto& law : _laws) {
        if (!law) continue;
        bool minted = false;
        std::string lineage;
        for (int attempt = 0; attempt < 8; ++attempt) {
            lineage = mintDurableHistoryLineage();
            if (forbidden.insert(lineage).second) {
                minted = true;
                break;
            }
        }
        if (!minted)
            throw std::runtime_error("Unable to mint distinct copied-world Law history");
        staged.emplace_back(law.get(), std::move(lineage));
    }
    for (auto& [law, lineage] : staged) {
        law->_durableHistoryLineage = std::move(lineage);
    }
}

nlohmann::json LawManager::toJson() const {
    nlohmann::json arr = nlohmann::json::array();
    nlohmann::json firstMoverEnabled = nlohmann::json::object();
    nlohmann::json firstMoverHistoryLineages = nlohmann::json::object();
    for (const auto& law : _laws) {
        if (!law) continue;
        // First movers' truth lives in the engine (physics laws persist in
        // their own save section); serializing the bridge would forge it.
        // Their ENABLED bit is not engine truth — it is the Person's choice
        // to set a first mover down so authored law can take over. Persist
        // only that bit, keyed by the stable slug.
        if (law->isFirstMover()) {
            firstMoverEnabled[law->getIdentifier()] = law->isEnabled();
            firstMoverHistoryLineages[law->getIdentifier()] = law->durableHistoryLineage();
            continue;
        }
        arr.push_back(law->toJson());
    }
    nlohmann::json triggersJson = nlohmann::json::object();
    for (const auto& entry : _triggers) {
        triggersJson[entry.first] = entry.second;
    }
    return nlohmann::json{
        {"laws", arr},
        {"triggers", triggersJson},
        {"formationMembers", formationMemberIds(_lawFormation)},
        {"rete", _rete.toJson()},
        {"firstMoverEnabled", firstMoverEnabled},
        {"firstMoverHistoryLineages", firstMoverHistoryLineages},
        {"maxChainRounds", _maxChainRounds}
    };
}

#include "MathBinding.hpp"
void resolveSemanticTokenSlowPath(Singular* root, PropertyValue& out) {
    if (!root || !std::holds_alternative<std::shared_ptr<PropertyDict>>(out)) return;

    const auto& dict = std::get<std::shared_ptr<PropertyDict>>(out);
    if (!dict) return;

    auto itType = dict->elements.find("_type");
    if (itType == dict->elements.end() ||
        !std::holds_alternative<std::string>(itType->second) ||
        std::get<std::string>(itType->second) != "projection") {
        return;
    }

    auto itTarget = dict->elements.find("target");
    if (itTarget == dict->elements.end() ||
        !std::holds_alternative<std::string>(itTarget->second)) {
        return;
    }

    root->readAuthoredPropertyProjectionColors(
        Earthcall::StringInterner::intern(std::get<std::string>(itTarget->second)), out);
}

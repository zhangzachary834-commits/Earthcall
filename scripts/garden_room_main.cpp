// Isolated First Mover desktop entry point, commissioned by Zach.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:08 PST
#include "Singularity/Core/Engine.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Input/Interaction/InteractionChannel.hpp"
#include "Singularity/Input/Keyboard/KeyboardHandler.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Network/WebSocketServer.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp"
#include "Relation/Formation/MembershipWatch.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/RoleMembership.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "Person/Person.hpp"
#include <GLFW/glfw3.h>
#include "checkpoint_occurrence.hpp"
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string_view>
#include <chrono>
#include <utility>
#include <imgui.h>

extern ZoneManager mgr;
namespace fs = std::filesystem;
using Json = nlohmann::json;
static void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

#ifdef GARDEN_ROOM_VERIFY
// Armed only after the host has recorded the independent expected ID.
// Ignore earlier writes of companion identities within the same save.
static fs::path interruptTarget;
static bool interruptAfterRename=false;
namespace SaveSystem {
void testPublicationBoundary(const fs::path& path, bool published) {
    if (path==interruptTarget && published==interruptAfterRename)
        std::_Exit(published ? 84 : 83);
}
}
#endif

#include "garden_projection.hpp"

// No permanent engine listener. This host consumes desktop requests only
// from its own trial, after dispatch, with a matching local release.
namespace {
struct Session {
#ifdef GARDEN_ROOM_VERIFY
    std::string interruption;
#endif
    Core::Engine& app;
    LawManager& laws;
    const Json& recipe;
    std::vector<std::string> held, temporary;
    std::string boundView;
    std::map<std::string, std::vector<std::string>> boundLawsByWork;
    bool dirty = true;
    std::vector<ECA::Event> clicks, requests, projections;
    Core::EventBus& bus = Core::EventBus::instance();
    Core::EventBus::SubscriptionToken token;

    Session(Core::Engine& engine, const Json& manifest)
        : app(engine), laws(*engine.getLawManager()), recipe(manifest) {
        token = bus.subscribe<ECA::Event>([this](const ECA::Event& e) {
            if (e.type=="object-created" || e.type=="object-destroyed") dirty = true;
            if (e.type=="surface-projection-requested") projections.push_back(e);
            if (e.type=="object-clicked" && e.object==app.getPerson()) clicks.push_back(e);
            for (const auto& r : recipe.at("routes"))
                if (e.type==r.at("event")) { requests.push_back(e); break; }
        });
    }
    ~Session() {
        bus.unsubscribe(token);
        clear();
        for (const auto& holder : held) mgr.releaseZoneClosure(holder);
    }
    void clear() {
        for (auto& id : temporary) laws.remove(id);
        temporary.clear();
        boundLawsByWork.clear();
        boundView.clear();
    }
    static size_t index(const std::string& id) {
        size_t result = mgr.zones().size();
        for (size_t i=0; i<mgr.zones().size(); ++i) {
            if (!mgr.zones()[i] || mgr.zones()[i]->getIdentifier()!=id) continue;
            require(result==mgr.zones().size(), "Ambiguous Zone "+id);
            result=i;
        }
        require(result<mgr.zones().size(), "Missing Zone "+id);
        return result;
    }
    // A missing or ambiguous role dependency refuses this publication.
    // Lookup observes loaded Zones only and never changes presentation.
    static std::shared_ptr<Zone> uniqueLoadedZone(const std::string& id) {
        std::shared_ptr<Zone> found;
        for (const auto& z:mgr.zones()) if (z && z->getIdentifier()==id) {
            if (found) return {};
            found=z;
        }
        return found;
    }

    static Singular* target(const std::string& id) {
        auto& z = mgr.active();
        Singular* match = z.getIdentifier()==id ? &z : nullptr;
        for (auto& obj : z.getOwnedObjects()) {
            if (!obj || obj->getIdentifier()!=id) continue;
            require(!match, "Ambiguous target "+id);
            match=obj.get();
        }
        require(match, "Missing target "+id);
        return match;
    }

    // Temporary trial receipt bridge for an authored source-side write.
    // Replace with Law-visible actor and destination evidence on the receipt.
    // Resolve only inside the invited provider. A missing or duplicate key
    // must fail before dispatch, never by choosing the first candidate.
    static Singular* sourceActor(const Json& spec) {
        auto& zone=*mgr.zones()[index(spec.at("zone"))];
        const auto selector=spec.at("selector").get<std::string>();
        auto selected=PropertyPath::parse(spec.at("selected").get<std::string>());
        auto key=PropertyPath::parse(spec.at("key").get<std::string>());
        PropertyValue wanted;
        bool found=false;
        for (auto& obj:zone.getOwnedObjects()) {
            if (!obj || obj->getIdentifier()!=selector) continue;
            if (found || selected.getValue(*obj,wanted)!=PropertyPath::PathResult::Ok) return nullptr;
            found=true;
        }
        if (!found || !std::holds_alternative<std::string>(wanted) || std::get<std::string>(wanted).empty())
            return nullptr;
        Singular* result=nullptr;
        for (auto& obj:zone.getOwnedObjects()) {
            PropertyValue candidate;
            if (!obj || key.getValue(*obj,candidate)!=PropertyPath::PathResult::Ok || candidate!=wanted) continue;
            if (result) return nullptr;
            result=obj.get();
        }
        return result;
    }

    std::set<std::string> ambiguousSources;
    double lastBindMs = 0.0;
    size_t lastBoundWorks = 0;

    static void showFeedback(const std::string& message) {
        const auto view = mgr.active().getIdentifier();
        if (view == "SwatchHouse") {
            for (auto& obj : mgr.active().getOwnedObjects()) {
                if (obj && obj->getIdentifier() == "room-title") {
                    PropertyPath::parse("displayName").setValue(*obj, PropertyValue(message));
                    break;
                }
            }
        } else if (view == "ShapeGarden") {
            for (auto& obj : mgr.active().getOwnedObjects()) {
                if (obj && obj->getIdentifier() == "room-guide") {
                    PropertyPath::parse("displayName").setValue(*obj, PropertyValue(message));
                    break;
                }
            }
        }
    }

    static bool isSavePending(Singular& openBtn) {
        PropertyValue v;
        return PropertyPath::parse("savePending").getValue(openBtn, v) == PropertyPath::PathResult::Ok &&
               v == PropertyValue(true);
    }

    static void setSavePending(Singular& openBtn, bool pending) {
        openBtn.setDynamicProperty("savePending", PropertyValue(pending));
    }

    void updateLinkAvailability() {
        if (mgr.active().getIdentifier() != "SwatchHouse") return;
        Singular* openBtn = nullptr;
        for (auto& obj : mgr.active().getOwnedObjects()) {
            if (obj && obj->getIdentifier() == "room-open") { openBtn = obj.get(); break; }
        }
        if (!openBtn || isSavePending(*openBtn)) return;
        PropertyValue listedV, dispV, origV;
        const bool listed = PropertyPath::parse("listed").getValue(*openBtn, listedV) == PropertyPath::PathResult::Ok &&
                            listedV == PropertyValue(true);
        const bool noExhibit = PropertyPath::parse("displayName").getValue(*openBtn, dispV) == PropertyPath::PathResult::Ok &&
                               dispV == PropertyValue(std::string("No exhibit"));
        if (!listed || !noExhibit) return;
        std::string orig;
        if (PropertyPath::parse("original").getValue(*openBtn, origV) == PropertyPath::PathResult::Ok &&
            std::holds_alternative<std::string>(origV)) {
            orig = std::get<std::string>(origV);
        }
        PropertyPath::parse("displayName").setValue(*openBtn, PropertyValue(std::string("Unavailable")));
        showFeedback(ambiguousSources.count(orig)
                         ? "GARDEN ROOM    /    Duplicate work ID — opening refused"
                         : "GARDEN ROOM    /    Exhibit unavailable — link preserved");
    }

    // Late-bind the same authored Law records to each generated identifier.
    // No target is inferred from list order. The guards in the data check
    // edition, birth serial, selection and relations on every application.
    void bind() {
        const auto t0 = std::chrono::steady_clock::now();
        dirty=false;
        ambiguousSources.clear();
        const auto& groups = recipe.at("templates");
        const auto view = mgr.active().getIdentifier();
        if (view != boundView) {
            clear();
            boundView = view;
        }
        if (!groups.contains(view)) {
            lastBoundWorks = 0;
            lastBindMs = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
            return;
        }
        const auto& source = *mgr.zones()[index(recipe.at("source"))];
        const auto predicate = PropertyPath::parse(recipe.at("predicate").get<std::string>());
        std::map<std::string, int> counts;
        for (auto& obj : source.getOwnedObjects()) {
            if (obj) ++counts[obj->getIdentifier()];
        }
        for (const auto& [id, count] : counts) {
            if (count > 1) {
                ambiguousSources.insert(id);
                std::cerr << "Ambiguous source " << id << " (" << count << " candidates skipped)" << std::endl;
            }
        }
        std::set<std::string> validNow;
        for (auto& obj : source.getOwnedObjects()) {
            if (!obj) continue;
            const auto id = obj->getIdentifier();
            if (ambiguousSources.count(id)) continue;
            PropertyValue flag;
            if (predicate.getValue(*obj, flag)!=PropertyPath::PathResult::Ok || flag!=PropertyValue(true)) continue;
            require(!id.empty() && id.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")==std::string::npos,
                    "Unsafe path component");
            validNow.insert(id);
        }
        // Retire temporary Laws only for works that disappeared or turned ambiguous.
        for (auto it = boundLawsByWork.begin(); it != boundLawsByWork.end(); ) {
            if (validNow.count(it->first)) {
                ++it;
                continue;
            }
            for (const auto& lid : it->second) {
                laws.remove(lid);
                temporary.erase(std::remove(temporary.begin(), temporary.end(), lid), temporary.end());
            }
            it = boundLawsByWork.erase(it);
        }
        std::vector<std::string> specDumps;
        specDumps.reserve(groups.at(view).size());
        for (auto& spec : groups.at(view)) specDumps.push_back(spec.dump());
        for (const auto& id : validNow) {
            if (boundLawsByWork.count(id)) continue;
            std::vector<std::string> created;
            for (const auto& tmpl : specDumps) {
                auto text = tmpl;
                const std::string slot = "__WORK__";
                for (size_t p=0; (p=text.find(slot,p))!=std::string::npos; p+=id.size())
                    text.replace(p,slot.size(),id);
                const auto record = Json::parse(text);
                const auto& data = record.at("law");
                require(data.at("authors")==Json::array({recipe.at("author")}) &&
                        data.at("authority")==0, "Unexpected template author or authority");
                auto law = Law::fromJson(data);
                require(law && !laws.find(law->getIdentifier()), "Duplicate template Law");
                law->addAuthor(*app.getPerson());
                for (auto& ref : data.at("targets")) law->addTarget(*target(ref));
                laws.add(law);
                temporary.push_back(law->getIdentifier());
                created.push_back(law->getIdentifier());
                for (auto& event : record.at("triggers")) laws.bindTrigger(temporary.back(),event);
            }
            boundLawsByWork.emplace(id, std::move(created));
        }
        lastBoundWorks = boundLawsByWork.size();
        lastBindMs = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    }
    void settle() {
        for (int i=0; i<4; ++i) laws.tick();
        updateLinkAvailability();
    }
    void open() {
        // First Mover host bridge until trial lifetimes can be authored
        // directly. A distinct holder never borrows another mount's lease.
        for (const auto& zone : recipe.value("heldZones",std::vector<std::string>{})) {
            const auto holder="garden-room-session:"+zone;
            require(mgr.heldZone(holder).empty() && mgr.holdZoneClosure(holder,index(zone)),
                    "Cannot hold trial Zone "+zone);
            held.push_back(holder);
        }
        require(mgr.switchTo(index(recipe.at("start"))), "Cannot open trial");
        bind();
        settle();
    }
    std::string lastRefusal;
    void finish(bool release) {
        lastRefusal.clear();
        auto fired=std::exchange(requests, {});
        auto pressed=std::exchange(clicks, {});
        if (dirty) bind();
        auto work=std::exchange(projections,{});
        if (release && fired.empty() && work.size()==1 && pressed.size()==1 &&
            work.front().subject==pressed.front().subject && mgr.active().getIdentifier()=="PixelAtelier") {
            auto* source=work.front().subject;
            try {
                auto* queue=target("garden-stencil-cut");
                const bool cut=source==queue;
                require(cut || source==target("garden-stencil-round"),"Unexpected request");
                auto id=std::get<std::string>(GardenProjection::read(*source,*queue,"liveTarget"));
                auto* obj=dynamic_cast<Object*>(target(id));
                require(obj && id.rfind("garden-orbit-",0)==0,"Unexpected destination");
                GardenProjection::apply(*source,*queue,*obj,cut ? "cut" : "round");
                PropertyPath::parse("displayName").setValue(*target("garden-stencil-status"),
                    PropertyValue(std::string(cut ? "Shape applied" : "Round restored")));
            } catch (const std::exception& e) {
                lastRefusal=e.what();
                std::cerr<<"Projection refused: "<<lastRefusal<<std::endl;
                PropertyPath::parse("displayName").setValue(*target("garden-stencil-status"),
                    PropertyValue(std::string(lastRefusal=="Blank painting" ? "Blank painting" : "Shape refused")));
            }
            return;
        }
        if (fired.empty()) {
            if (release && pressed.empty()) lastRefusal="no-request-and-no-click";
            else if (release) lastRefusal="click-without-route-request";
            return;
        }
        if (!release) { lastRefusal="no-release-or-unfocused"; return; }
        if (pressed.size()!=1) { lastRefusal="unexpected-click-count-"+std::to_string(pressed.size()); return; }
        if (fired.size()!=1) { lastRefusal="unexpected-request-count-"+std::to_string(fired.size()); return; }
        const auto& request=fired.front();
        if (request.subject!=pressed.front().subject) { lastRefusal="request-subject-mismatch"; return; }
        const Json* route=nullptr;
        for (const auto& r : recipe.at("routes")) {
            if (mgr.active().getIdentifier()!=r.at("source") || request.type!=r.at("event") ||
                request.subject!=target(r.at("button")) ||
                request.object!=mgr.zones()[index(r.at("destination"))].get()) continue;
            require(!route,"Ambiguous navigation request");
            route=&r;
        }
        if (!route) { lastRefusal="unmatched-route"; return; }
        const std::string destId = route->at("destination");
        const auto dest=index(destId);
        const bool isRetry = route->at("event") == "save-retry-requested";
        if (isRetry) {
            Singular* openBtn = target("room-open");
            PropertyValue listedV, origV;
            const bool listed = PropertyPath::parse("listed").getValue(*openBtn, listedV) == PropertyPath::PathResult::Ok &&
                                listedV == PropertyValue(true);
            std::string orig;
            if (PropertyPath::parse("original").getValue(*openBtn, origV) == PropertyPath::PathResult::Ok &&
                std::holds_alternative<std::string>(origV)) {
                orig = std::get<std::string>(origV);
            }
            setSavePending(*openBtn, false);
            showFeedback(listed && !orig.empty() ? ("GARDEN ROOM    /    " + orig)
                                                 : "GARDEN ROOM    /    Create or select a work");
            if (!mgr.persistZone(dest)) {
                setSavePending(*openBtn, true);
                showFeedback("SAVE FAILED FOR " + destId + " — click here to retry");
                throw std::runtime_error("Save retry failed for " + destId);
            }
            settle();
            return;
        }
        std::vector<size_t> saves;
        for (const auto& id:route->at("save")) saves.push_back(index(id.get<std::string>()));
        if (!saves.empty() && !mgr.persistZoneGroup(saves)) {
            const auto detail=saves.size()==1 ?
                "Save failed for "+route->at("save").at(0).get<std::string>()+" — work kept; retry" :
                std::string("Save failed for Zone group — reopen to check recovery");
            showFeedback(detail);
            throw std::runtime_error(detail);
        }
        if (dest!=mgr.currentIndex()) {
            clear();
            if (!mgr.switchTo(dest)) {
                bind();
                showFeedback("Cannot open " + destId + " — staying here");
                throw std::runtime_error("Cannot open " + destId);
            }
            bind();
        }
        // Temporary First Mover checkpoint adapter. V3 follows two actual
        // EventScope occurrences (arrival -> request -> confirmation).
        // Retire when Laws can pass that lineage into storage and verify
        // the durable outcome. V1 and V2 keep their original contracts.
        const bool byEvent=route->contains("requireEvent");
        const auto receipt=route->find(byEvent ? "requireEvent" : "requireRebind");
        Singular* observer=nullptr;
        Singular* writer=nullptr;
        CellId priorCell{};
        PropertyValue priorIntent;
        Core::EventBus::SubscriptionToken listener;
        unsigned confirmations=0;
        const bool correlated=byEvent && recipe.at("schema")>=3;
        std::string arrivalId, requestId;
        unsigned arrivals=0, issued=0;
        bool replayed=false;
        if (receipt!=route->end()) {
            observer=target(receipt->at("target"));
            require(PropertyPath::parse(receipt->at("intent")).getValue(*observer,priorIntent)==
                    PropertyPath::PathResult::Ok,"Cannot read requested change");
            if (byEvent) {
                require(std::holds_alternative<bool>(priorIntent),"Expected a toggle request");
                const auto* expected=laws.find(receipt->at(std::get<bool>(priorIntent) ? "whenFalse" : "whenTrue"));
                require(expected,"Missing confirmation Law");
                writer=receipt->contains("sourceActor") ? sourceActor(receipt->at("sourceActor")) : observer;
                require(writer,"Missing or ambiguous receipt source");
                const auto type=receipt->at("event").get<std::string>();
                const auto* issuer=correlated ? laws.find(receipt->at("requester")) : nullptr;
                const auto ask=correlated ? receipt->at("request").get<std::string>() : std::string{};
                require(!correlated || (issuer && !ask.empty() && ask!=type),"Missing request Law or event");
                listener=bus.subscribe<ECA::Event>([&,expected,type,issuer,ask](const ECA::Event& e) {
                    // Copies retain identity. A duplicate publication of the
                    // requested occurrence can otherwise supply a second try
                    // after the actual attempt was denied.
                    if (correlated && e.occurrenceId()==arrivalId) ++arrivals;
                    if (correlated && e.occurrenceId()==requestId) replayed=true;
                    if (e.subject!=observer) return;
                    const auto ctx=TransferPolicy::currentContext();
                    const auto* cause=Universe::instance().applicationEvent();
                    if (correlated && e.type==ask && ctx.authorizingLaw==issuer &&
                        ctx.actor==&mgr.active() && cause && cause->occurrenceId()==arrivalId) {
                        if (++issued==1) requestId=e.occurrenceId();
                    }
                    if (e.type!=type || ctx.authorizingLaw!=expected || ctx.actor!=writer) return;
                    if (!correlated || (issued==1 && cause && cause->occurrenceId()==requestId))
                        ++confirmations;
                });
            } else {
                priorCell=observer->getPropertyCell(receipt->at("property").get<std::string>());
            }
        }
        try {
            // Temporary First Mover adapter. Pin the exact source owners
            // for this dispatch. The route declares dependencies, while the
            // ordinary condition reads and grouped write retain authority.
            std::optional<MembershipWatch> participants;
            std::vector<std::function<bool()>> roles;
            std::optional<GroupedReadSet> validation;
            if (route->contains("readSet")) {
                const auto& spec=route->at("readSet");
                const auto sourceId=recipe.at("source").get<std::string>();
                const auto slot=index(sourceId);
                const auto source=mgr.zones().at(slot);
                const auto members=source->getOwnedObjects();
                // The route may require uninterrupted ordered source membership.
                // This is independent of Formation, containment and access policy.
                const auto continuous=spec.value("continuousSourceRoster",false);
                const auto rosterRevision=source->objectRosterRevision();
                std::vector<std::string> ids;
                for (const auto& obj:members) ids.push_back(obj?obj->getIdentifier():"");
                if (spec.contains("continuousSourceMembers")) {
                    participants.emplace();
                    const auto& claims=spec.at("continuousSourceMembers");
                    require(claims.is_array() && !claims.empty(),"Expected source member claims");
                    for (const auto& claim:claims) {
                        const auto key=claim.at("member").get<std::string>();
                        const auto via=claim.at("via").get<std::string>();
                        require(!key.empty() && (via=="roster" || via=="formation"),
                                "Invalid source member claim");
                        // Resolve only among the source Objects pinned by this route.
                        // A missing or ambiguous witness cannot be repaired mid-dispatch.
                        const Object* participant=nullptr;
                        for (size_t i=0;i<ids.size();++i) if (ids[i]==key) {
                            if (participant) { participant=nullptr; break; }
                            participant=members[i].get();
                        }
                        if (via=="formation") {
                            const auto& direct=source->formation();
                            participants->requirePresent(direct,participant,direct.hasMember(participant));
                        } else participants->requirePresent(*source,participant,participant!=nullptr);
                    }
                }
                if (spec.contains("continuousRoleMembers")) {
                    if (!participants) participants.emplace();
                    const auto& claims=spec.at("continuousRoleMembers");
                    require(claims.is_array() && !claims.empty(),"Expected role membership claims");
                    for (const auto& claim:claims) {
                        const auto from=claim.at("relationZone").get<std::string>();
                        const auto in=claim.at("formationZone").get<std::string>();
                        const auto origin=uniqueLoadedZone(from), holder=uniqueLoadedZone(in);
                        auto check=watchRoleMembership(*participants,origin,claim.at("role"),
                                                       holder,claim.at("formation"));
                        roles.emplace_back([from,in,origin,holder,check=std::move(check)] {
                            return origin && holder && uniqueLoadedZone(from)==origin &&
                                   uniqueLoadedZone(in)==holder && check();
                        });
                    }
                }
                validation.emplace(spec.at("scope").get<std::string>(),
                    [source,sourceId,slot,members,ids,continuous,rosterRevision,&participants,&roles] {
                        for (const auto& current:roles) if (!current()) return false;
                        if (participants && !participants->uninterrupted()) return false;
                        if (continuous && source->objectRosterRevision()!=rosterRevision) return false;
                        if (slot>=mgr.zones().size() || mgr.zones()[slot]!=source ||
                            source->getIdentifier()!=sourceId || source->getOwnedObjects()!=members) return false;
                        for (size_t i=0;i<members.size();++i)
                            if (members[i] && members[i]->getIdentifier()!=ids[i]) return false;
                        return true;
                    });
                const auto root="@"+sourceId+".";
                if (spec.contains("alternativeSource")) {
                    const auto& branch=spec.at("alternativeSource");
                    const auto* subject=target(branch.at("subject").get<std::string>());
                    for (const auto& key:branch.at("keys"))
                        validation->watch(root,*source,key.get<std::string>(),false,subject);
                }
                for (const auto& key:spec.at("requiredSource"))
                    validation->watch(root,*source,key.get<std::string>(),true);
                for (size_t i=0;i<members.size();++i) {
                    if (!members[i] || !boundLawsByWork.count(ids[i])) continue;
                    const auto prefix=root+ids[i]+".";
                    for (const auto& key:spec.at("requiredMember"))
                        validation->watch(prefix,*members[i],key.get<std::string>(),true);
                    for (const auto& key:spec.at("whenRead"))
                        validation->watch(prefix,*members[i],key.get<std::string>(),false);
                }
            }
            for (const auto* key : {"release","arrival"}) {
                const auto type=route->at(key).get<std::string>();
                if (type.empty()) continue;
                ECA::Event edge{type,&mgr.active(),nullptr,std::time(nullptr)};
                if (correlated && std::string_view(key)=="arrival") arrivalId=edge.occurrenceId();
                bus.publish(edge);
            }
            settle();
        } catch (...) {
            if (listener) bus.unsubscribe(listener);
            throw;
        }
        if (listener) bus.unsubscribe(listener);
        if (observer) {
            require(target(receipt->at("target"))==observer,"Observer changed during arrival");
            const auto intent=PropertyPath::parse(receipt->at("intent"));
            PropertyValue after;
            require(intent.getValue(*observer,after)==PropertyPath::PathResult::Ok,
                    "Cannot confirm requested change");
            bool confirmed;
            if (byEvent) {
                confirmed=(!correlated || (arrivals==1 && issued==1 && !replayed)) && confirmations==1 &&
                          after==PropertyValue(!std::get<bool>(priorIntent));
            } else {
                const auto cell=observer->getPropertyCell(receipt->at("property").get<std::string>());
                confirmed=cell!=priorCell && cell.valid() && !PropertyCellTable::instance().isExpired(cell);
            }
            if (confirmed && byEvent && receipt->contains("sourceActor")) {
                const auto& spec=receipt->at("sourceActor");
                const auto dst=observer->getPropertyCell(spec.at("destination").get<std::string>());
                confirmed=sourceActor(spec)==writer && dst.valid() && !PropertyCellTable::instance().isExpired(dst)
                       && dst==writer->getPropertyCell(spec.at("source").get<std::string>());
            }
            // The marker describes the last confirmed binding, never an
            // entry, a compensating restore, or a permission grant.
            if (confirmed && correlated && recipe.at("schema")>=4) {
                const auto candidate=PropertyPath::parse(receipt->at("candidate").get<std::string>());
                const auto marker=PropertyPath::parse(receipt->at("occurrence").get<std::string>());
                confirmed=CheckpointOccurrence::matches(*observer,candidate,requestId) &&
                          !CheckpointOccurrence::matches(*observer,marker,requestId);
                if (confirmed) {
                    bus.publish(ECA::Event{receipt->at("accepted").get<std::string>(),observer,
                                           nullptr,std::time(nullptr)});
                    settle();
                    PropertyValue finalIntent;
                    confirmed=target(receipt->at("target"))==observer &&
                              CheckpointOccurrence::matches(*observer,marker,requestId) &&
                              CheckpointOccurrence::matches(*observer,candidate,requestId) &&
                              intent.getValue(*observer,finalIntent)==PropertyPath::PathResult::Ok &&
                              finalIntent==after;
                }
#ifdef GARDEN_ROOM_VERIFY
                if (confirmed && !interruption.empty()) {
                    std::ofstream evidence(interruption+".id");
                    evidence << requestId;
                    evidence.close();
                    require(evidence.good(), "Cannot record expected request");
                    if (interruption=="before-save") std::_Exit(81);
                    if (interruption=="before-rename" || interruption=="after-rename") {
                        interruptTarget=SaveSystem::homeIdentityPath(destId);
                        interruptAfterRename=interruption=="after-rename";
                    }
                }
#endif
            }
            if (!confirmed) {
                if (!propertyValueUnchanged(priorIntent,after)) {
                    bus.publish(ECA::Event{receipt->at("refused").get<std::string>(),&mgr.active(),
                                           nullptr,std::time(nullptr)});
                    settle();
                    require(intent.getValue(*observer,after)==PropertyPath::PathResult::Ok &&
                            propertyValueUnchanged(priorIntent,after),"Request restoration failed");
                }
                throw std::runtime_error("Binding change refused — no checkpoint");
            }
        }
        if (route->at("checkpoint").get<bool>()) {
            Singular* openBtn = (destId == "SwatchHouse") ? target("room-open") : nullptr;
            if (openBtn) setSavePending(*openBtn, false);
            if (!mgr.persistZone(dest)) {
                if (openBtn) {
                    setSavePending(*openBtn, true);
                    showFeedback("SAVE FAILED FOR " + destId + " — click here to retry");
                }
                throw std::runtime_error("Arrival save failed for " + destId);
            }
#ifdef GARDEN_ROOM_VERIFY
            if (correlated && interruption=="after-save") std::_Exit(82);
#endif
        }
    }
};
} // namespace

#ifdef GARDEN_ROOM_VERIFY
#include "../scratch/probes/garden_room_walk.hpp"
#else
static bool pressedEdge=false;
static bool released=false;
static double pressX=0.0, pressY=0.0, releaseX=0.0, releaseY=0.0;
static GLFWmousebuttonfun previous=nullptr;
static void mouse(GLFWwindow* window, int button, int action, int mods) {
    if (button==GLFW_MOUSE_BUTTON_LEFT) {
        double cx=0.0, cy=0.0;
        glfwGetCursorPos(window,&cx,&cy);
        if (action==GLFW_PRESS) { pressedEdge=true; pressX=cx; pressY=cy; }
        if (action==GLFW_RELEASE) { released=true; releaseX=cx; releaseY=cy; }
    }
    if (previous) previous(window,button,action,mods);
}
static void run(Session& session, const std::string&) {
    auto* window=session.app.window();
    previous=glfwSetMouseButtonCallback(window,mouse);
    auto* channel=Singularity::Input::InteractionChannel::find(session.laws);
    const bool traceInput=std::getenv("GARDEN_ROOM_TRACE_INPUT") &&
                          std::string(std::getenv("GARDEN_ROOM_TRACE_INPUT"))=="1";
    std::cerr<<"Trial ready in "<<mgr.active().getIdentifier()<<std::endl;
    auto last=std::chrono::steady_clock::now();
    unsigned long long frame=0;
    while (!glfwWindowShouldClose(window)) {
        const auto now=std::chrono::steady_clock::now();
        pressedEdge=false;
        released=false;
        ++frame;
        session.app.tick(std::min(.05f,std::chrono::duration<float>(now-last).count()));
        last=now;
        const bool hadEvent=pressedEdge || released || !session.requests.empty();
        if (released || !session.requests.empty())
            std::cerr<<"Trial input in "<<mgr.active().getIdentifier()
                     <<" focused="<<glfwGetWindowAttrib(window,GLFW_FOCUSED)
                     <<" captured="<<ImGui::GetIO().WantCaptureMouse
                     <<" locked="<<channel->pointerLocked<<" hover="<<channel->hoveredId
                     <<" clicks="<<session.clicks.size()<<" requests="<<session.requests.size()<<std::endl;
        const bool focused=glfwGetWindowAttrib(window,GLFW_FOCUSED)!=0;
        try {
            session.finish(released && focused);
            if (traceInput && hadEvent) {
                int wx=0,wy=0,ww=0,wh=0,fw=0,fh=0;
                glfwGetWindowPos(window,&wx,&wy);
                glfwGetWindowSize(window,&ww,&wh);
                glfwGetFramebufferSize(window,&fw,&fh);
                const int* vp=session.app.getCamera() ? session.app.getCamera()->getViewport() : nullptr;
                std::cerr<<"[trace] frame="<<frame
                         <<" press=("<<pressX<<","<<pressY<<") release=("<<releaseX<<","<<releaseY<<")"
                         <<" winPos=("<<wx<<","<<wy<<") win=("<<ww<<"x"<<wh<<") fb=("<<fw<<"x"<<fh<<")"
                         <<" vp="<<(vp ? std::to_string(vp[0])+","+std::to_string(vp[1])+","+std::to_string(vp[2])+"x"+std::to_string(vp[3]) : "none")
                         <<" hit="<<channel->hoveredId
                         <<" world=("<<channel->pointerWorld.x<<","<<channel->pointerWorld.y<<","<<channel->pointerWorld.z<<")"
                         <<(session.lastRefusal.empty() ? "" : " refusal="+session.lastRefusal)<<std::endl;
            }
        } catch (const std::exception& e) {
            std::cerr<<e.what()<<std::endl;
            glfwSetWindowTitle(window,("Garden Room trial | "+std::string(e.what())).c_str());
        }
    }
    glfwSetMouseButtonCallback(window,previous);
}
#endif

int main(int argc, char** argv) try {
    const auto root=fs::current_path()/"data";
    require(argc==2 && std::getenv("EARTHCALL_DATA") && root==std::getenv("EARTHCALL_DATA") &&
            fs::canonical(root)==root && fs::exists("AGENTS.md") && fs::is_empty("saves") &&
            fs::exists(root/"data-home.json"), "Use the isolated launcher");
    const auto manifest=Json::parse(std::ifstream(root/"garden-room.json"));
    const std::string author="did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga";
    require(manifest.at("author")==author &&
            (manifest.at("schema")==1 || manifest.at("schema")==2 || manifest.at("schema")==3 || manifest.at("schema")==4 || manifest.at("schema")==5),"Unknown trial");
    SaveSystem::setSaveRoot(root.string());
#ifdef GARDEN_ROOM_VERIFY
    if (std::string_view(argv[1])=="recover-role-interrupt") {
        interruptTarget=root/"homes"/"SwatchHouse"/"home.ecform";
        interruptAfterRename=true;
    }
#endif
    auto& app=Core::Engine::instance();
    require(app.init(1,argv), "Engine init");
    Singularity::Network::WebSocketServer::instance().stop();
    require(fs::canonical(SaveSystem::rootPath())==root, "Unexpected save root");
    glfwSetWindowTitle(app.window(),"Earthcall | Garden Room trial | Use Save & return Home before closing");
    glfwSetWindowAttrib(app.window(),GLFW_RESIZABLE,GLFW_FALSE);
    app.getKeyboardHandler()->disable();
    app.getMouseHandler()->setCursorLocked(false);
    app.getMouseHandler()->disable();
    app.getMainMenu().close();
    glfwSetInputMode(app.window(),GLFW_CURSOR,GLFW_CURSOR_NORMAL);
    auto* person=app.getPerson();
    require(person->setPersonId(Identity::SingularId::parse(author)),"Trial identity");
    person->position()=glm::vec3(0,0,6);
    person->cameraForward=glm::vec3(0,0,-1);
    app.getCamera()->setFront(person->cameraForward);
    auto* input=Singularity::Input::InteractionChannel::find(*app.getLawManager());
    require(input, "No input channel");
    input->setPointingPerson(person);
    {
        Session session(app,manifest);
        session.open();
        run(session,argv[1]);
    }
    app.shutdown();
    return 0;
} catch (const std::exception& e) {
    std::cerr<<"Garden Room failed: "<<e.what()<<std::endl;
    return 1;
}

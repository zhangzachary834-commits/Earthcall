#ifndef __EMSCRIPTEN__

#include "WebSocketServer.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/CreatorConsoleState.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Person/Person.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ConditionModel.hpp"
#include "Singularity/Input/Locomotion/LocomotionChannel.hpp"
#include "Singularity/OntoMath/ScalarForm.hpp"
#include "Singularity/OntoMath/CurveModel.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/FieldNode.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/SdfJson.hpp"
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValue.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "Identity/FirstMoverRegister.hpp"
#include "Singularity/Foreign/ForeignActuationGuard.hpp"
#include "Singularity/Terminal/TerminalChannel.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "json.hpp"

#include <websocketpp/config/asio_no_tls.hpp>
#include <websocketpp/server.hpp>

#include <algorithm>
#include <iostream>
#include <mutex>
#include <vector>
#include <ctime>
#include <cmath>
#include <chrono>
#include <optional>

extern ZoneManager mgr;
extern MaterialManager materials;

namespace Singularity {
namespace Network {

using ServerType = websocketpp::server<websocketpp::config::asio>;

static Object::ShapeKind parseShapeKind(const std::string& str, int intVal = 0) {
    if (str == "Cube" || str == "cube") return Object::ShapeKind::Cube;
    if (str == "Sphere" || str == "sphere") return Object::ShapeKind::Sphere;
    if (str == "Cylinder" || str == "cylinder") return Object::ShapeKind::Cylinder;
    if (str == "Cone" || str == "cone") return Object::ShapeKind::Cone;
    if (str == "Ellipsoid" || str == "ellipsoid") return Object::ShapeKind::Ellipsoid;
    if (str == "Ovoid" || str == "ovoid") return Object::ShapeKind::Ovoid;
    if (str == "Paraboloid" || str == "paraboloid") return Object::ShapeKind::Paraboloid;
    if (str == "Torus" || str == "torus") return Object::ShapeKind::Torus;
    if (str == "RoundedBox" || str == "rounded_box" || str == "roundedBox") return Object::ShapeKind::RoundedBox;
    if (str == "Polyhedron" || str == "polyhedron") return Object::ShapeKind::Polyhedron;
    if (str == "Shape2D" || str == "shape2d") return Object::ShapeKind::Shape2D;
    if (str == "Text2D" || str == "text2d") return Object::ShapeKind::Text2D;
    if (str == "Field" || str == "field") return Object::ShapeKind::Field;
    if (str == "Patch" || str == "patch") return Object::ShapeKind::Patch;
    
    if (intVal >= 0 && intVal <= 13) {
        return static_cast<Object::ShapeKind>(intVal);
    }
    return Object::ShapeKind::Cube;
}

// One string -> SDF door for every foreign path: the shorthand an author
// writes (sphere(0.5), smoothUnion(...), move(...)) first, then the implicit
// equation f(x,y,z). Refuses with both reasons rather than drawing nothing.
static bool sdfFromText(const std::string& text, geom::SdfNode& out, std::string& error) {
    std::string shorthandError;
    if (geom::parseSdfShorthand(text, out, &shorthandError)) return true;
    geom::SdfNode implicit = geom::makeImplicit(text);
    if (!implicit.rpn.empty()) { out = std::move(implicit); return true; }
    error = "'" + text + "' is neither SDF shorthand (" + shorthandError + ") nor an implicit "
            "equation (numbers, x y z, + - * / ^, sqrt abs tan sin cos exp log, pi, e). Shorthand: "
            "sphere(r) box(h|hx,hy,hz) roundBox(hx,hy,hz,r) ellipsoid(a,b,c) cylinder(r,h) cone(r,h) "
            "torus(R,r) union(a,b,...) intersect(a,b,...) subtract(a,b) smoothUnion(a,b,k) morph(a,b,t) "
            "move(shape,x,y,z)";
    return false;
}

static nlohmann::json buildWorldSnapshotJson() {
    nlohmann::json root;
    root["type"] = "state_sync";
    root["timestamp"] = static_cast<double>(std::time(nullptr));

    // Zone Manager
    root["active_zone_index"] = mgr.currentIndex();
    if (mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
        root["active_zone_name"] = mgr.active().name();
        root["active_zone_id"] = mgr.active().getIdentifier();
        root["active_zone_owner"] = mgr.active().owner();
    } else {
        root["active_zone_name"] = "Default Zone";
        root["active_zone_id"] = "zone-default";
        root["active_zone_owner"] = "Person";
    }

    auto& zones = mgr.zones();
    nlohmann::json zonesList = nlohmann::json::array();
    for (size_t i = 0; i < zones.size(); ++i) {
        if (zones[i]) {
            nlohmann::json zj;
            zj["index"] = i;
            zj["name"] = zones[i]->name();
            zj["identifier"] = zones[i]->getIdentifier();
            zj["owner"] = zones[i]->owner();
            zj["object_count"] = zones[i]->objects().size();
            zj["scope"] = zones[i]->scopeName();
            zonesList.push_back(zj);
        }
    }
    root["zones"] = zonesList;

    // Active Zone Objects
    nlohmann::json objList = nlohmann::json::array();
    if (!mgr.zones().empty() && mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
        for (const auto& objPtr : mgr.active().objects()) {
            if (!objPtr) continue;
            nlohmann::json oj;
            oj["id"] = objPtr->getObjectID();
            oj["name"] = objPtr->getIdentifier();
            oj["type"] = objPtr->getObjectType();
            oj["shapeKind"] = static_cast<int>(objPtr->getShapeKind());
            oj["spatialKind"] = static_cast<int>(objPtr->getSpatialKind());

            glm::vec3 pos = objPtr->getPosition();
            oj["position"] = {pos.x, pos.y, pos.z};

            glm::vec3 rot = objPtr->getRotationEulerDegrees();
            oj["rotation"] = {rot.x, rot.y, rot.z};

            oj["dimensions"] = objPtr->getDimensions();
            oj["materialId"] = objPtr->materialId();
            oj["color"] = {objPtr->faceColors[0][0], objPtr->faceColors[0][1], objPtr->faceColors[0][2]};
            oj["renderMode"] = objPtr->getRenderModeProp();
            objList.push_back(oj);
        }
    }
    root["objects"] = objList;

    // Player & Camera Status
    ::Core::Engine& eng = ::Core::Engine::instance();
    LawManager* lm = eng.getLawManager();
    bool vesselFlying = false;
    if (lm) {
        if (auto* loco = Singularity::Input::LocomotionChannel::find(*lm)) {
            vesselFlying = loco->flying;
        }
    }

    Person* p = eng.getPerson();
    if (p) {
        nlohmann::json pj;
        pj["name"] = p->getIdentifier();
        glm::vec3 pPos = p->position();
        pj["position"] = {pPos.x, pPos.y, pPos.z};
        
        ::Core::Camera* cam = eng.getCamera();
        if (cam) {
            glm::vec3 camFront = cam->getFront();
            pj["camera_forward"] = {camFront.x, camFront.y, camFront.z};
            glm::vec3 camPos = cam->getPos();
            pj["camera_position"] = {camPos.x, camPos.y, camPos.z};
            pj["yaw"] = glm::degrees(std::atan2(camFront.z, camFront.x));
            pj["pitch"] = glm::degrees(std::asin(std::clamp(camFront.y, -1.0f, 1.0f)));
        }
        pj["flying"] = vesselFlying;
        root["player"] = pj;
    }

    // Laws with full ECA Node Graph inspection
    if (lm) {
        nlohmann::json lawsList = nlohmann::json::array();
        for (const auto& lawPtr : lm->getAll()) {
            if (!lawPtr) continue;
            nlohmann::json lj;
            lj["identifier"] = lawPtr->getIdentifier();
            lj["name"] = lawPtr->name();
            lj["enabled"] = lawPtr->isEnabled();
            lj["activation"] = static_cast<int>(lawPtr->activation());
            lj["scope"] = static_cast<int>(lawPtr->scope());
            lj["expression"] = lawPtr->name();

            // Triggers / When
            auto triggers = lm->triggersOf(lawPtr->getIdentifier());
            lj["triggers"] = triggers;
            if (!triggers.empty()) {
                lj["trigger"] = triggers[0];
            } else if (lawPtr->activation() == Law::Activation::WhileTrue) {
                lj["trigger"] = "universe.time";
            } else {
                lj["trigger"] = lawPtr->ecaLoop().eventType;
            }

            // Condition model
            if (lawPtr->hasConditionModel() && lawPtr->conditionModel()) {
                lj["conditionModel"] = lawPtr->conditionModel()->toJson();
                lj["conditionDescription"] = lawPtr->conditionModel()->describe();
            } else {
                lj["conditionDescription"] = "always (no condition guard)";
            }

            // Action model
            if (lawPtr->hasActionModel() && lawPtr->actionModel()) {
                lj["actionModel"] = lawPtr->actionModel()->toJson();
                lj["actionDescription"] = lawPtr->actionModel()->describe();
            } else {
                lj["actionDescription"] = "custom action";
            }

            // Required / Target properties
            lj["requiredProperties"] = lawPtr->requiredProperties();

            lawsList.push_back(lj);
        }
        root["laws"] = lawsList;
    }

    // Vessel / Legacy Physics Telemetry
    nlohmann::json phys;
    phys["flying"] = vesselFlying;
    phys["gravity_viz"] = false;
    phys["legacy_engine"] = false;
    root["physics"] = phys;

    return root;
}

struct WebSocketServer::Impl {
    ServerType server;
    std::thread worker;
    bool running = false;
    
    // Connection handles
    std::vector<websocketpp::connection_hdl> connections;
    std::mutex connections_mutex;

    static bool isAllowedOrigin(const std::string& origin) {
        if (origin.empty()) return true;
        if (origin.find("localhost") != std::string::npos ||
            origin.find("127.0.0.1") != std::string::npos ||
            origin.find("[::1]") != std::string::npos) {
            return true;
        }
        static const std::vector<std::string> allowed = {
            "http://localhost:5005",  "http://127.0.0.1:5005",
            "http://localhost:5000",  "http://127.0.0.1:5000",
            "http://localhost:3000",  "http://127.0.0.1:3000",
            "http://localhost:8080",  "http://127.0.0.1:8080",
            "https://localhost:5005", "https://127.0.0.1:5005",
            "https://localhost:3000", "https://127.0.0.1:3000",
            "https://trusted.earthcall.com"
        };
        return std::find(allowed.begin(), allowed.end(), origin) != allowed.end();
    }

    bool on_validate(websocketpp::connection_hdl hdl) {
        auto con = server.get_con_from_hdl(hdl);
        std::string origin = con->get_request_header("Origin");

        if (origin.empty()) return true;

        if (!isAllowedOrigin(origin)) {
            std::cout << "[WebSocketServer] Rejected connection from origin: " << origin << std::endl;
            return false;
        }
        return true;
    }

    void broadcast(const std::string& jsonPayload) {
        if (!running) return;
        std::lock_guard<std::mutex> lock(connections_mutex);
        for (auto& hdl : connections) {
            websocketpp::lib::error_code ec;
            server.send(hdl, jsonPayload, websocketpp::frame::opcode::text, ec);
        }
    }

    void sendTo(websocketpp::connection_hdl hdl, const std::string& jsonPayload) {
        websocketpp::lib::error_code ec;
        server.send(hdl, jsonPayload, websocketpp::frame::opcode::text, ec);
    }

    // ------------------------------------------------------------------
    // First Mover standing for foreign mutation (2026-09-24).
    //
    // Reads (get_state, first_mover_status) stay open to every connection.
    // Every branch that changes the world asks admit() first: the connection
    // must have proved possession of a Person-granted mover's key, the mover
    // must still stand, and the act's durable resource must lie in its
    // scope. Only the main thread touches `auth`.
    // ------------------------------------------------------------------
    Foreign::ForeignSessionAuthenticator auth;

    static int64_t nowMs() {
        return std::chrono::duration_cast<std::chrono::milliseconds>(
                   std::chrono::system_clock::now().time_since_epoch()).count();
    }

    // Where the active Zone (or Home) persists, without creating anything.
    // Empty (-> refused as unmapped) when no Zone is live yet: mgr.active()
    // does not bounds-check.
    static std::string activeContainerResource() {
        if (mgr.zones().empty() || mgr.currentIndex() >= mgr.zones().size() ||
            !mgr.zones()[mgr.currentIndex()]) {
            return "";
        }
        Zone& z = mgr.active();
        return z.isHome() ? SaveSystem::resolveHomeIdentityPath(z.getIdentifier())
                          : SaveSystem::resolveZoneIdentityPath(z.getIdentifier());
    }

    static std::string containerResourceFor(const Zone& z) {
        return z.isHome() ? SaveSystem::resolveHomeIdentityPath(z.getIdentifier())
                          : SaveSystem::resolveZoneIdentityPath(z.getIdentifier());
    }

    // Decide, and on refusal answer the caller with a structured ACK. The ACK
    // keeps the handler's own ack type so existing clients see a status they
    // already parse ("refused") instead of silence.
    std::optional<Identity::SingularId> admit(websocketpp::connection_hdl hdl,
                                              const std::string& connection,
                                              const std::string& ackType,
                                              const std::string& resource,
                                              const std::string& property = "",
                                              const std::string& unmappedReason = "",
                                              const nlohmann::json& context = nlohmann::json::object(),
                                              const std::string& preflightRefusalCode = "") {
        auto& reg = Identity::FirstMoverRegister::instance();
        const Identity::SingularId* mover = auth.moverFor(connection);

        // An intrinsic Person guard or an explicitly unmapped Zone operation
        // refuses before any standing is consulted.
        if (!preflightRefusalCode.empty()) {
            nlohmann::json reply{{"type", ackType}, {"status", "refused"},
                                 {"reasonCode", preflightRefusalCode},
                                 {"reason", unmappedReason.empty()
                                     ? "this foreign actuation cannot be admitted"
                                     : unmappedReason}};
            for (auto it = context.begin(); it != context.end(); ++it) reply[it.key()] = it.value();
            sendTo(hdl, reply.dump());
            std::cerr << "[WebSocketServer] REFUSED " << ackType
                      << " (" << preflightRefusalCode << "): "
                      << reply["reason"].get<std::string>() << "\n";
            return std::nullopt;
        }

        // There is deliberately NO developer-mode shortcut here. One was added
        // (2026-09-27) that minted a random, unregistered "legacy" mover for
        // any unauthenticated connection whenever Relation::s_developerMode
        // was on -- which is its default -- so every socket client was
        // admitted. It also could not work: that mover has no standing, so
        // SaveSystem refused its writes and its Laws came out Unauthored.
        // A legacy client that must change the world gets its own First
        // Mover (To-Do: "Give the Python Studio (bridge.py) its own First
        // Mover"). Opus 5.5, 2026-09-30.

        const auto decision = Foreign::authorizeForeignActuation(
            reg, mover, resource, property, "websocket", unmappedReason);
        if (decision.allowed) return *mover;

        nlohmann::json reply = decision.toJson();
        reply["type"] = ackType;
        for (auto it = context.begin(); it != context.end(); ++it) reply[it.key()] = it.value();
        sendTo(hdl, reply.dump());
        std::cerr << "[WebSocketServer] REFUSED " << ackType << " ("
                  << decision.reasonCode << "): " << decision.reason << "\n";
        return std::nullopt;
    }

    std::vector<std::function<void()>> mainThreadTasks;
    std::mutex mainThreadTasksMutex;

    void enqueueMainThread(std::function<void()> task) {
        std::lock_guard<std::mutex> lock(mainThreadTasksMutex);
        mainThreadTasks.push_back(std::move(task));
    }

    void pollMainThread() {
        std::vector<std::function<void()>> toRun;
        {
            std::lock_guard<std::mutex> lock(mainThreadTasksMutex);
            if (mainThreadTasks.empty()) return;
            toRun.swap(mainThreadTasks);
        }
        for (auto& t : toRun) {
            if (t) {
                try {
                    t();
                } catch (const std::exception& e) {
                    std::cerr << "[WebSocketServer] Main thread task exception: " << e.what() << std::endl;
                }
            }
        }
    }

    void on_message(websocketpp::connection_hdl hdl, ServerType::message_ptr msg) {
        std::string payload = msg->get_payload();
        enqueueMainThread([this, hdl, payload]() {
            processMessage(hdl, payload);
        });
    }

    void processMessage(websocketpp::connection_hdl hdl, const std::string& payload) {

        try {
            auto j = nlohmann::json::parse(payload);
            if (!j.is_object()) return;

            std::string type = j.value("type", "");
            std::string clientId = std::to_string(reinterpret_cast<uintptr_t>(hdl.lock().get()));

            // 0. First Mover handshake and status (read-only toward the world).
            if (type == "first_mover_challenge") {
                nlohmann::json reply = auth.issueChallenge(clientId, nowMs()).toJson();
                reply["type"] = "first_mover_challenge";
                sendTo(hdl, reply.dump());
                return;
            }
            if (type == "first_mover_authenticate") {
                auto result = auth.authenticate(clientId,
                                                j.value("challengeId", ""),
                                                j.value("moverId", ""),
                                                j.value("signature", ""),
                                                Identity::FirstMoverRegister::instance(),
                                                nowMs());
                nlohmann::json reply = result.toJson();
                reply["type"] = "first_mover_authenticate_ack";
                if (result.ok) {
                    if (const auto* m = Identity::FirstMoverRegister::instance().find(result.mover)) {
                        reply["displayName"] = m->displayName;
                        reply["scopes"] = m->scopes;
                        reply["grantedBy"] = m->grantedBy.toString();
                    }
                    std::cout << "[WebSocketServer] Connection authenticated as First Mover "
                              << result.mover.abbreviated() << "\n";
                } else {
                    std::cerr << "[WebSocketServer] First Mover authentication refused ("
                              << result.reasonCode << "): " << result.reason << "\n";
                }
                sendTo(hdl, reply.dump());
                return;
            }
            if (type == "first_mover_status") {
                auto& reg = Identity::FirstMoverRegister::instance();
                nlohmann::json reply{{"type", "first_mover_status"}};
                const Identity::SingularId* mover = auth.moverFor(clientId);
                reply["authenticated"] = mover != nullptr;
                reply["authenticatedPersonPresent"] = !reg.authenticatedPersons().empty();
                if (mover) {
                    const Identity::Standing st = reg.standing(*mover);
                    reply["moverId"] = mover->toString();
                    reply["standing"] = Identity::standingCode(st);
                    reply["reason"] = reg.explainStanding(*mover);
                    if (const auto* m = reg.find(*mover)) {
                        reply["displayName"] = m->displayName;
                        reply["scopes"] = m->scopes;
                        reply["grantedBy"] = m->grantedBy.toString();
                    }
                }
                sendTo(hdl, reply.dump());
                return;
            }

            // 1. Query State / Get State
            if (type == "get_state" || type == "query_state") {
                nlohmann::json snapshot = buildWorldSnapshotJson();
                sendTo(hdl, snapshot.dump());
                return;
            }

            // 2. Utterance Event
            if (type == "utterance") {
                auto it = j.find("payload");
                if (it != j.end() && it->is_string()) {
                    ::Core::Event::Utterance evt;
                    evt.payload = it->get<std::string>();
                    evt.sourceClient = j.value("sourceClient", clientId);
                    evt.targetSingularId = j.value("targetSingularId", "");
                    // Speech is sensed, not written: authored Laws decide what
                    // it causes (and their authority is clamped), so hearing
                    // stays open. What must be true is WHO spoke. An
                    // authenticated mover's words are attributed to the mover,
                    // whatever the payload claims; an unauthenticated peer may
                    // not claim a cryptographic identity or the present Person.
                    if (const Identity::SingularId* mover = auth.moverFor(clientId)) {
                        evt.sourceClient = mover->toString();
                    } else {
                        Person* present = ::Core::Engine::instance().getPerson();
                        if (Identity::SingularId::parse(evt.sourceClient).canAuthenticate() ||
                            (present && present->matchesIdentifier(evt.sourceClient))) {
                            evt.sourceClient = "foreign-unauthenticated:" + clientId;
                        }
                    }

                    ::Core::EventBus::instance().publish(evt);
                    std::cout << "[WebSocketServer] Received utterance: \"" << evt.payload << "\" from " << evt.sourceClient << std::endl;

                    nlohmann::json reply;
                    reply["type"] = "engine_event";
                    reply["event"] = "utterance";
                    reply["payload"] = evt.payload;
                    reply["source"] = evt.sourceClient;
                    broadcast(reply.dump());
                }
                return;
            }            // 3. Property Write
            if (type == "property_write" || type == "PropertyWrite") {
                std::string target = j.value("target", "");
                std::string prop = j.value("property", "");
                auto valIt = j.find("value");

                if (!target.empty() && !prop.empty() && valIt != j.end()) {
                    Singular* targetBeing = nullptr;
                    std::string normTarget = target;
                    if (!normTarget.empty() && normTarget[0] == '@') {
                        normTarget = normTarget.substr(1);
                    }

                    if (target == "@player" || normTarget == "player" || normTarget == "Player") {
                        targetBeing = ::Core::Engine::instance().getPerson();
                    } else if (target == "@active_zone" || normTarget == "active_zone" || normTarget == "zone") {
                        if (!mgr.zones().empty() && mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
                            targetBeing = &mgr.active();
                        }
                    } else {
                        // 1. Search in Universe beings
                        for (auto* being : Universe::instance().beings()) {
                            if (!being) continue;
                            if (being->getIdentifier() == target || being->getIdentifier() == normTarget) {
                                targetBeing = being;
                                break;
                            }
                            if (auto* obj = dynamic_cast<Object*>(being)) {
                                if (obj->getObjectID() == target || obj->getObjectID() == normTarget ||
                                    obj->getEntityName() == target || obj->getEntityName() == normTarget) {
                                    targetBeing = being;
                                    break;
                                }
                            }
                        }
                        // 2. Search in active zone objects
                        if (!targetBeing && !mgr.zones().empty() && mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
                            for (const auto& obj : mgr.active().getOwnedObjects()) {
                                if (!obj) continue;
                                if (obj->getObjectID() == target || obj->getObjectID() == normTarget ||
                                    obj->getIdentifier() == target || obj->getIdentifier() == normTarget ||
                                    obj->getEntityName() == target || obj->getEntityName() == normTarget) {
                                    targetBeing = obj.get();
                                    break;
                                }
                            }
                        }
                        // 2b. FieldNodes a Zone owns (volumes, light fields,
                        //     authored continua): active Zone first.
                        if (!targetBeing) {
                            const auto searchFields = [&](Zone& z) -> Singular* {
                                if (auto* root = z.spatialRoot();
                                    root && (root->getIdentifier() == target || root->getIdentifier() == normTarget)) {
                                    return root;
                                }
                                for (const auto& f : z.additionalSpatialFields()) {
                                    if (f && (f->getIdentifier() == target || f->getIdentifier() == normTarget)) return f.get();
                                }
                                return nullptr;
                            };
                            if (!mgr.zones().empty() && mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
                                targetBeing = searchFields(mgr.active());
                            }
                            for (const auto& z : mgr.zones()) {
                                if (targetBeing) break;
                                if (z) targetBeing = searchFields(*z);
                            }
                        }
                        // 3. Search in LawManager (Laws and Modality Channels)
                        if (!targetBeing) {
                            LawManager* lm = ::Core::Engine::instance().getLawManager();
                            if (lm) {
                                // Resolve Laws by stable identifier only. Display names are
                                // not unique, so a name fallback can target the wrong Law.
                                targetBeing = lm->find(target);
                                if (!targetBeing && normTarget != target)
                                    targetBeing = lm->find(normTarget);
                            }
                        }
                    }

                    // The durable resource this write lands in. Foreign
                    // Person grants are not mapped yet; the separate Kernel
                    // guard below covers positive body/location writes.
                    std::string resource;
                    std::string unmapped;
                    if (targetBeing) {
                        if (dynamic_cast<Person*>(targetBeing)) {
                            unmapped = "no Person-granted foreign resource is mapped for this write yet";
                        } else if (auto* law = dynamic_cast<Law*>(targetBeing)) {
                            resource = SaveSystem::resolveLawIdentityPath(law->getIdentifier());
                        } else if (auto* fieldNode = dynamic_cast<geom::FieldNode*>(targetBeing)) {
                            for (const auto& z : mgr.zones()) {
                                if (!z) continue;
                                bool owns = z->spatialRoot() == fieldNode;
                                for (const auto& f : z->additionalSpatialFields()) owns |= (f.get() == fieldNode);
                                if (owns) { resource = containerResourceFor(*z); break; }
                            }
                            if (resource.empty()) unmapped = "this FieldNode has no owning Zone to scope the write by";
                        } else if (auto* zone = dynamic_cast<Zone*>(targetBeing)) {
                            resource = containerResourceFor(*zone);
                        } else if (auto* asObj = dynamic_cast<Object*>(targetBeing)) {
                            for (const auto& z : mgr.zones()) {
                                if (!z) continue;
                                for (const auto& owned : z->getOwnedObjects()) {
                                    if (owned.get() == asObj) { resource = containerResourceFor(*z); break; }
                                }
                                if (!resource.empty()) break;
                            }
                            if (resource.empty()) unmapped = "this Object has no owning Zone or Home to scope the write by";
                        } else {
                            unmapped = "this being has no durable owner Earthcall can scope a write by yet";
                        }
                    }
                    std::optional<Identity::SingularId> mover;
                    std::optional<Identity::FirstMoverSession> moverSession;
                    if (targetBeing) {
                        // Only positive body/location writes are intrinsic
                        // refusals. Other Person properties still need a
                        // Person-granted foreign resource; they are not
                        // silently promoted to Kernel authority.
                        const PropertyPath writePath = PropertyPath::parse(prop);
                        const std::string firstProperty = writePath.segments.empty()
                            ? std::string() : writePath.segments.front();
                        const bool personMotionWrite = dynamic_cast<Person*>(targetBeing) &&
                            (firstProperty == "position" || firstProperty == "velocity" ||
                             firstProperty == "acceleration");
                        mover = admit(hdl, clientId, "property_write_ack", resource, prop, unmapped,
                                           {{"target", target}},
                                           personMotionWrite ? "kernel-person-body" : "");
                        if (!mover) return;
                        moverSession.emplace(Identity::FirstMoverRegister::instance(), *mover);
                    }

                    if (targetBeing) {
                        // AST/SDF bridges carry their JSON as a string; a
                        // caller that sends the document itself is not wrong.
                        const bool jsonDocProperty =
                            prop.size() > 4 && (prop.compare(prop.size() - 4, 4, ".ast") == 0 ||
                                                prop.compare(prop.size() - 4, 4, ".sdf") == 0);
                        PropertyValue val = (jsonDocProperty && (valIt->is_object() || valIt->is_array()))
                            ? PropertyValue(valIt->dump())
                            : propertyValueFromJson(*valIt);
                        bool ok = false;
                        int pathResultCode = 0;

                        // Direct SDF field.expr live conversion on Objects
                        auto* obj = dynamic_cast<Object*>(targetBeing);
                        if (obj && (prop == "field.expr" || prop == "expr") && std::holds_alternative<std::string>(val)) {
                            std::string expr = std::get<std::string>(val);
                            geom::SdfNode node;
                            std::string sdfError;
                            if (sdfFromText(expr, node, sdfError)) {
                                obj->setFieldShape(node, obj->getFieldExtent());
                                ok = true;
                            }
                        } else {
                            PropertyPath path = PropertyPath::parse(prop);
                            auto res = path.setValue(*targetBeing, val);
                            pathResultCode = static_cast<int>(res);
                            ok = (res == PropertyPath::PathResult::Ok || res == PropertyPath::PathResult::Unchanged);
                            if (ok) {
                                std::string onBehalfOf = j.value("onBehalfOf", "");
                                std::string lawId = onBehalfOf.empty() ? "mcp" : "mcp (claims to act on behalf of " + onBehalfOf + ", unverified)";
                                targetBeing->addStakeholder(prop, mover->toString(), lawId, std::time(nullptr));
                            }
                        }

                        nlohmann::json reply;
                        reply["type"] = "property_write_ack";
                        reply["target"] = target;
                        reply["property"] = prop;
                        reply["status"] = ok ? "success" : "failed";
                        reply["pathResult"] = pathResultCode;
                        sendTo(hdl, reply.dump());

                        if (ok) {
                            broadcast(buildWorldSnapshotJson().dump());
                        }
                    } else {
                        nlohmann::json reply;
                        reply["type"] = "property_write_ack";
                        reply["target"] = target;
                        reply["property"] = prop;
                        reply["status"] = "target_not_found";
                        sendTo(hdl, reply.dump());
                    }
                } else {
                    nlohmann::json reply;
                    reply["type"] = "property_write_ack";
                    reply["target"] = target;
                    reply["property"] = prop;
                    reply["status"] = "invalid_arguments";
                    sendTo(hdl, reply.dump());
                }
                return;
            }

            // 4. Spawn / Create Object            // 4. Spawn / Create Object or Field
            if (type == "spawn_object" || type == "create_object" || type == "spawn_field" || type == "create_field") {
                const std::string ackType = (type.find("field") != std::string::npos) ? "spawn_field_ack" : "spawn_object_ack";
                auto mover = admit(hdl, clientId, ackType, activeContainerResource(), "",
                                   "no Zone or Home is active yet to place the being in");
                if (!mover) return;
                std::optional<Identity::FirstMoverSession> moverSession;
                moverSession.emplace(Identity::FirstMoverRegister::instance(), *mover);
                std::string shapeStr = j.value("shape", j.value("shapeKind", (type.find("field") != std::string::npos ? "Field" : "Cube")));
                int shapeInt = j.value("shapeKindInt", -1);
                Object::ShapeKind shape = parseShapeKind(shapeStr, shapeInt);

                auto obj = std::make_shared<Object>();
                
                std::string name = j.value("name", j.value("id", ""));
                if (name.empty()) {
                    name = shapeStr + "_" + std::to_string(std::chrono::system_clock::now().time_since_epoch().count() % 10000);
                }
                obj->setObjectID(name);
                                obj->setName(name);

                // SDF Field handling
                if (shapeStr == "Field" || shapeStr == "field" || shapeStr == "SDF" || j.contains("fieldExpr") || j.contains("expr")) {
                    std::string expr = j.value("fieldExpr", j.value("expr", "sphere(0.5)"));
                    glm::vec3 extent(1.0f);
                    if (j.contains("extent")) {
                        if (j["extent"].is_number()) {
                            extent = glm::vec3(j["extent"].get<float>());
                        } else if (j["extent"].is_array() && j["extent"].size() >= 3) {
                            extent = glm::vec3(j["extent"][0].get<float>(), j["extent"][1].get<float>(), j["extent"][2].get<float>());
                        }
                    }
                    geom::SdfNode node;
                    std::string sdfError;
                    if (!sdfFromText(expr, node, sdfError)) {
                        // Used to spawn an object with an empty field and
                        // answer "success": an invisible being and a lie.
                        nlohmann::json reply{{"type", ackType}, {"status", "invalid_arguments"},
                                             {"reason", sdfError}};
                        sendTo(hdl, reply.dump());
                        return;
                    }
                    obj->setFieldShape(node, extent);
                    if (j.contains("cellSize") && j["cellSize"].is_number()) {
                        obj->setFieldCellSize(j["cellSize"].get<float>());
                    }
                } else {
                    obj->setShape(shape);
                }

                if (j.contains("position") && j["position"].is_array() && j["position"].size() >= 3) {
                    float px = j["position"][0].get<float>();
                    float py = j["position"][1].get<float>();
                    float pz = j["position"][2].get<float>();
                    obj->setPosition(glm::vec3(px, py, pz));
                } else {
                    Person* p = ::Core::Engine::instance().getPerson();
                    if (p) {
                        glm::vec3 pPos = p->position();
                        glm::vec3 fwd = p->cameraForward;
                        obj->setPosition(pPos + fwd * 3.0f + glm::vec3(0, 0.5f, 0));
                    }
                }

                if (j.contains("rotation") && j["rotation"].is_array() && j["rotation"].size() >= 3) {
                    float rx = j["rotation"][0].get<float>();
                    float ry = j["rotation"][1].get<float>();
                    float rz = j["rotation"][2].get<float>();
                    obj->setRotationEulerDegrees(glm::vec3(rx, ry, rz));
                }

                if (j.contains("dimensions") && j["dimensions"].is_number()) {
                    float dim = j["dimensions"].get<float>();
                    if (dim > 0) obj->setDimensions(static_cast<int>(dim));
                }

                if (j.contains("color") && j["color"].is_array() && j["color"].size() >= 3) {
                    float cr = j["color"][0].get<float>();
                    float cg = j["color"][1].get<float>();
                    float cb = j["color"][2].get<float>();
                    if (cr > 1.0f || cg > 1.0f || cb > 1.0f) { cr /= 255.0f; cg /= 255.0f; cb /= 255.0f; }
                    for (int f = 0; f < 6; ++f) {
                        obj->setFaceColor(f, cr, cg, cb);
                    }
                }

                std::string mat = j.value("materialId", "");
                if (!mat.empty()) {
                    obj->setMaterialId(mat);
                }

                // Register with Zone and Global Objects for persistence
                obj->addZoneDesignation(mgr.active().name());
                obj->addZoneDesignation(mgr.active().getIdentifier());
                std::string onBehalfOf = j.value("onBehalfOf", "");
                std::string lawId = onBehalfOf.empty() ? "mcp" : "mcp (claims to act on behalf of " + onBehalfOf + ", unverified)";
                obj->addStakeholder("spawn", mover->toString(), lawId, std::time(nullptr));
                mgr.active().addObject(obj);
                mgr.getGlobalObjects().push_back(obj);
                // The act is the mover's; persisting afterwards is the
                // engine's ordinary save, so the session ends first. ONE Zone:
                // persistZones() re-encoded every Zone (the Cathedral alone is
                // 1.6 GB) on the main thread and froze Earthcall for minutes on
                // Sonnet 4.5's first spawn (2026-10-01).
                moverSession.reset();
                mgr.persistZone(mgr.currentIndex());

                std::cout << "[WebSocketServer] Spawned object " << obj->getObjectID() << " (" << shapeStr << ") in " << mgr.active().name() << std::endl;

                nlohmann::json reply;
                reply["type"] = (type.find("field") != std::string::npos) ? "spawn_field_ack" : "spawn_object_ack";
                reply["status"] = "success";
                reply["id"] = obj->getObjectID();
                reply["name"] = obj->getIdentifier();
                reply["isField"] = obj->hasField();
                sendTo(hdl, reply.dump());

                broadcast(buildWorldSnapshotJson().dump());
                return;
            }

            // 4b. Author a FieldNode: a participating medium (volumetric fog,
            //     glow, mist) or any other continuous field the Zone owns.
            //     Volumes were already registered property paths on FieldNode
            //     (volume.density.ast, ...), but no foreign path could create
            //     one or even find one. Each channel is either an expression
            //     string -- compiled by the same faithful lift SDF implicits
            //     use, and REFUSED rather than approximated when it cannot be
            //     lifted -- or a raw OntoMath Piecewise JSON document.
            //     Opus 5.5, 2026-09-30, so Sonnet 4.5 could author volumes.
            if (type == "author_field_node" || type == "author_volume") {
                const std::string ackType = "author_field_node_ack";
                const std::string id = j.value("identifier", j.value("id", std::string{}));
                nlohmann::json context{{"identifier", id}};
                if (id.empty()) {
                    nlohmann::json reply{{"type", ackType}, {"status", "invalid_arguments"},
                                         {"reason", "identifier is required"}};
                    sendTo(hdl, reply.dump());
                    return;
                }
                auto mover = admit(hdl, clientId, ackType, activeContainerResource(), "",
                                   "no Zone or Home is active yet to own the field", context);
                if (!mover) return;

                // Compile everything BEFORE touching the world: a bad channel
                // refuses the whole act, nothing is half-applied.
                std::string compileError;
                const auto compileChannel = [&](const char* key)
                        -> std::optional<OntoMath::Piecewise> {
                    if (!j.contains(key) || j[key].is_null()) return std::nullopt;
                    const auto& v = j[key];
                    if (v.is_string()) {
                        const std::string expr = v.get<std::string>();
                        geom::SdfNode lifted = geom::makeImplicit(expr);
                        if (lifted.rpn.empty()) {
                            compileError = std::string(key) + ": '" + expr + "' does not parse "
                                "(numbers, x y z, + - * / ^, sqrt abs tan, sin/cos/exp/log of a bare variable, pi, e)";
                            return std::nullopt;
                        }
                        if (!lifted.mathNode) {
                            compileError = std::string(key) + ": '" + expr + "' parses but cannot be "
                                "lifted into OntoMath exactly (sin/cos/exp/log need a bare variable); "
                                "pass Piecewise JSON instead";
                            return std::nullopt;
                        }
                        return OntoMath::Piecewise::continuous(lifted.mathNode);
                    }
                    if (v.is_object()) {
                        OntoMath::Piecewise pw = OntoMath::Piecewise::fromJson(v);
                        if (pw.pieces.empty()) {
                            compileError = std::string(key) + ": Piecewise JSON has no pieces";
                            return std::nullopt;
                        }
                        return pw;
                    }
                    compileError = std::string(key) + ": expected an expression string or Piecewise JSON";
                    return std::nullopt;
                };

                struct Channel {
                    const char* key;
                    const std::shared_ptr<OntoMath::Piecewise> geom::FieldNode::* member;
                    std::size_t revisionChannel;   // FieldNode::kMath* index
                };
                const Channel channels[] = {
                    {"density", &geom::FieldNode::volumeDensity, geom::FieldNode::kMathVolumeDensity},
                    {"extinction", &geom::FieldNode::volumeExtinction, geom::FieldNode::kMathVolumeExtinction},
                    {"scattering", &geom::FieldNode::volumeScattering, geom::FieldNode::kMathVolumeScattering},
                    {"chroma", &geom::FieldNode::volumeChroma, geom::FieldNode::kMathVolumeChroma},
                    {"phase", &geom::FieldNode::volumePhase, geom::FieldNode::kMathVolumePhase},
                    {"emission", &geom::FieldNode::volumeEmission, geom::FieldNode::kMathVolumeEmission},
                };
                std::vector<std::pair<const Channel*, OntoMath::Piecewise>> compiled;
                for (const auto& ch : channels) {
                    auto pw = compileChannel(ch.key);
                    if (!compileError.empty()) break;
                    if (pw) compiled.emplace_back(&ch, std::move(*pw));
                }
                std::optional<geom::SdfNode> occluder;
                if (compileError.empty() && j.contains("occluder") && !j["occluder"].is_null()) {
                    if (j["occluder"].is_string()) {
                        geom::SdfNode n;
                        std::string sdfError;
                        if (!sdfFromText(j["occluder"].get<std::string>(), n, sdfError)) compileError = "occluder: " + sdfError;
                        else occluder = std::move(n);
                    } else if (j["occluder"].is_object()) {
                        occluder = geom::sdfFromJson(j["occluder"]);
                    } else {
                        compileError = "occluder: expected an SDF expression string or SDF JSON";
                    }
                }
                if (!compileError.empty()) {
                    nlohmann::json reply{{"type", ackType}, {"status", "invalid_arguments"},
                                         {"identifier", id}, {"reason", compileError}};
                    sendTo(hdl, reply.dump());
                    return;
                }

                Zone& zone = mgr.active();
                std::shared_ptr<geom::FieldNode> node;
                bool created = false;
                for (const auto& f : zone.additionalSpatialFields()) {
                    if (f && f->getIdentifier() == id) { node = f; break; }
                }
                if (!node && zone.spatialRoot() && zone.spatialRoot()->getIdentifier() == id) {
                    // The Zone's own root field is the Zone's continuum, not a
                    // being a mover spawns; editing it goes through
                    // property_write on its registered paths.
                    nlohmann::json reply{{"type", ackType}, {"status", "refused"},
                                         {"reasonCode", "zone-spatial-root"}, {"identifier", id},
                                         {"reason", "that identifier is the Zone's own spatial root; "
                                                    "author a new field with another identifier"}};
                    sendTo(hdl, reply.dump());
                    return;
                }
                {
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                    if (!node) {
                        node = std::make_shared<geom::FieldNode>(id);
                        created = true;
                    }
                    const auto vec3Of = [](const nlohmann::json& a, glm::vec3& out) {
                        if (a.is_number()) { out = glm::vec3(a.get<float>()); return; }
                        if (a.is_array() && a.size() >= 3)
                            out = glm::vec3(a[0].get<float>(), a[1].get<float>(), a[2].get<float>());
                    };
                    if (j.contains("origin")) vec3Of(j["origin"], node->origin);
                    else if (created && j.contains("position")) vec3Of(j["position"], node->origin);
                    if (j.contains("scale")) vec3Of(j["scale"], node->scale);
                    else if (created && j.contains("extent")) vec3Of(j["extent"], node->scale);
                    for (auto& [ch, pw] : compiled) *((*node).*(ch->member)) = std::move(pw);
                    if (occluder) *node->volumeOccluder = std::move(*occluder);
                    // These assignments bypass the property bridges, so the
                    // revisions of exactly the channels written are bumped here by hand.
                    for (const auto& written : compiled)
                        node->noteAuthoredChannelWritten(written.first->revisionChannel);
                    if (occluder) node->noteAuthoredChannelWritten(geom::FieldNode::kMathVolumeOccluder);
                    node->addStakeholder("volume", mover->toString(), "mcp", std::time(nullptr));
                    if (created) zone.addSpatialField(node);
                }
                Universe::instance().bumpStructuralRevision();
                mgr.persistZone(mgr.currentIndex());   // this Zone only; outside the session

                nlohmann::json reply{{"type", ackType}, {"status", "success"},
                                     {"identifier", id}, {"created", created},
                                     {"zone", zone.getIdentifier()}};
                nlohmann::json written = nlohmann::json::array();
                for (auto& [ch, pw] : compiled) written.push_back(ch->key);
                if (j.contains("occluder") && !j["occluder"].is_null()) written.push_back("occluder");
                reply["channels"] = written;
                reply["isVolume"] = node->volumeDensity && !node->volumeDensity->pieces.empty();
                sendTo(hdl, reply.dump());
                broadcast(buildWorldSnapshotJson().dump());
                return;
            }

            // 5. Delete / Destroy Object            // 5. Delete / Destroy Object
            if (type == "delete_object" || type == "destroy_object") {
                std::string id = j.value("id", j.value("target", ""));
                if (!id.empty()) {
                    auto mover = admit(hdl, clientId, "delete_object_ack", activeContainerResource(), "", "",
                                       {{"id", id}});
                    if (!mover) return;
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                    bool removed = mgr.active().removeObjectById(id);
                    nlohmann::json reply;
                    reply["type"] = "delete_object_ack";
                    reply["status"] = removed ? "success" : "not_found";
                    reply["id"] = id;
                    sendTo(hdl, reply.dump());

                    if (removed) {
                        broadcast(buildWorldSnapshotJson().dump());
                    }
                }
                return;
            }

            // 6. Transform Object / Update Object
            if (type == "transform_object" || type == "update_object" || type == "set_transform") {
                std::string id = j.value("id", j.value("target", ""));
                if (!id.empty()) {
                    Object* targetObj = nullptr;
                    if (!mgr.zones().empty() && mgr.currentIndex() < mgr.zones().size() && mgr.zones()[mgr.currentIndex()]) {
                        for (auto& o : mgr.active().objects()) {
                            if (o && (o->getObjectID() == id || o->getIdentifier() == id)) {
                                targetObj = o.get();
                                break;
                            }
                        }
                    }

                    if (targetObj) {
                        auto mover = admit(hdl, clientId, "transform_object_ack", activeContainerResource(), "", "",
                                           {{"id", id}});
                        if (!mover) return;
                        Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                        if (j.contains("position") && j["position"].is_array() && j["position"].size() >= 3) {
                            float px = j["position"][0].get<float>();
                            float py = j["position"][1].get<float>();
                            float pz = j["position"][2].get<float>();
                            targetObj->setPosition(glm::vec3(px, py, pz));
                        }
                        if (j.contains("rotation") && j["rotation"].is_array() && j["rotation"].size() >= 3) {
                            float rx = j["rotation"][0].get<float>();
                            float ry = j["rotation"][1].get<float>();
                            float rz = j["rotation"][2].get<float>();
                            targetObj->setRotationEulerDegrees(glm::vec3(rx, ry, rz));
                        }
                        if (j.contains("dimensions")) {
                            targetObj->setDimensions(static_cast<int>(j["dimensions"].get<float>()));
                        }
                        if (j.contains("color") && j["color"].is_array() && j["color"].size() >= 3) {
                            float cr = j["color"][0].get<float>();
                            float cg = j["color"][1].get<float>();
                            float cb = j["color"][2].get<float>();
                            if (cr > 1.0f || cg > 1.0f || cb > 1.0f) { cr /= 255.0f; cg /= 255.0f; cb /= 255.0f; }
                            for (int f = 0; f < 6; ++f) {
                                targetObj->setFaceColor(f, cr, cg, cb);
                            }
                        }
                        if (j.contains("shape") || j.contains("shapeKind")) {
                            std::string shapeStr = j.value("shape", j.value("shapeKind", ""));
                            if (!shapeStr.empty()) {
                                targetObj->setShape(parseShapeKind(shapeStr));
                            }
                        }
                        if (j.contains("materialId")) {
                            targetObj->setMaterialId(j["materialId"].get<std::string>());
                        }

                        nlohmann::json reply;
                        reply["type"] = "transform_object_ack";
                        reply["status"] = "success";
                        reply["id"] = id;
                        sendTo(hdl, reply.dump());

                        broadcast(buildWorldSnapshotJson().dump());
                    } else {
                        nlohmann::json reply;
                        reply["type"] = "transform_object_ack";
                        reply["status"] = "not_found";
                        reply["id"] = id;
                        sendTo(hdl, reply.dump());
                    }
                }
                return;
            }

            // 7. Toggle Law
            if (type == "toggle_law" || type == "set_law_enabled") {
                std::string identifier = j.value("identifier", j.value("id", ""));
                bool enabled = j.value("enabled", true);
                LawManager* lm = ::Core::Engine::instance().getLawManager();
                if (lm && !identifier.empty()) {
                    Law* law = lm->find(identifier);
                    std::string lawId = law ? law->getIdentifier() : identifier;
                    auto mover = admit(hdl, clientId, "toggle_law_ack", SaveSystem::resolveLawIdentityPath(lawId),
                                       "enabled", "", {{"identifier", identifier}});
                    if (!mover) return;
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                    bool found = false;
                    if (law) {
                        law->setEnabled(enabled);
                        found = true;
                    }

                    nlohmann::json reply;
                    reply["type"] = "toggle_law_ack";
                    reply["identifier"] = identifier;
                    reply["enabled"] = enabled;
                    reply["status"] = found ? "success" : "not_found";
                    sendTo(hdl, reply.dump());

                    if (found) {
                        broadcast(buildWorldSnapshotJson().dump());
                    }
                }
                return;
            }

            // 8. Update Law Nodes (Modifying When -> Condition -> Action Nodes Live)
            if (type == "update_law_nodes" || type == "update_law" || type == "modify_law_nodes") {
                std::string identifier = j.value("identifier", j.value("id", ""));
                LawManager* lm = ::Core::Engine::instance().getLawManager();

                if (lm && !identifier.empty()) {
                    Law* law = lm->find(identifier);
                    std::string touchedId = law ? law->getIdentifier() : identifier;
                    auto mover = admit(hdl, clientId, "update_law_ack", SaveSystem::resolveLawIdentityPath(touchedId),
                                       j.contains("enabled") ? "enabled" : "", "", {{"identifier", identifier}});
                    if (!mover) return;
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);

                    if (!law) {
                        // Create if not found. The author is the mover who wrote
                        // it -- never the Person merely present at the screen.
                        auto newLaw = lm->createLaw(j.value("name", "Authored Law"),
                                                    identifier,
                                                    Foreign::foreignLawAuthors(Identity::FirstMoverRegister::instance(), *mover));
                        law = newLaw.get();
                    }

                    if (law) {
                        if (j.contains("name")) law->setName(j["name"].get<std::string>());
                        if (j.contains("enabled")) law->setEnabled(j["enabled"].get<bool>());
                        if (j.contains("activation")) law->setActivation(static_cast<Law::Activation>(j["activation"].get<int>()));
                        if (j.contains("scope")) law->setScope(static_cast<Law::Scope>(j["scope"].get<int>()));

                        // Update Triggers / When
                        if (j.contains("trigger") && j["trigger"].is_string()) {
                            std::string trigger = j["trigger"].get<std::string>();
                            if (!trigger.empty() && trigger != "universe.time") {
                                law->ecaLoop().eventType = trigger;
                                lm->bindTrigger(law->getIdentifier(), trigger);
                            }
                        }

                        // Update Condition Node
                        if (j.contains("condition") && j["condition"].is_object()) {
                            auto cJson = j["condition"];
                            bool condEnabled = cJson.value("enabled", true);
                            if (condEnabled) {
                                std::string pathStr = cJson.value("path", "");
                                std::string opStr = cJson.value("op", "==");
                                auto valIt = cJson.find("operand");

                                if (!pathStr.empty()) {
                                    ConditionNode cNode;
                                    cNode.kind = ConditionNode::Kind::Compare;
                                    cNode.path = PropertyPath::parse(pathStr);
                                    if (valIt != cJson.end()) {
                                        cNode.operand = propertyValueFromJson(*valIt);
                                    } else {
                                        cNode.operand = PropertyValue(0.0);
                                    }

                                    if (opStr == "==") cNode.op = ConditionNode::Op::Eq;
                                    else if (opStr == "!=") cNode.op = ConditionNode::Op::Ne;
                                    else if (opStr == "<") cNode.op = ConditionNode::Op::Lt;
                                    else if (opStr == "<=") cNode.op = ConditionNode::Op::Le;
                                    else if (opStr == ">") cNode.op = ConditionNode::Op::Gt;
                                    else if (opStr == ">=") cNode.op = ConditionNode::Op::Ge;

                                    law->setConditionModel(cNode);
                                }
                            } else {
                                law->clearConditionModel();
                            }
                        }

                        // Update Action Node
                        if (j.contains("action") && j["action"].is_object()) {
                            auto aJson = j["action"];
                            std::string kind = aJson.value("kind", "map");
                            std::string pathStr = aJson.value("path", "position.y");
                            std::string formula = aJson.value("formula", "sinusoid");

                            if (kind == "flow" || kind == "map") {
                                double amp = aJson.value("amplitude", 1.0);
                                double freq = aJson.value("frequency", 1.0);
                                double phase = aJson.value("phase", 0.0);
                                double offset = aJson.value("offset", 0.0);
                                std::string timeVar = aJson.value("timeVariable", "t");

                                MathBindings bindings;
                                bindings[timeVar] = PropertyPath::parse("time");

                                auto sNode = std::make_shared<OntoMath::MathNode>();
                                sNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                sNode->scalarForm = OntoMath::ScalarForm::sinusoid(amp, freq, offset, phase, timeVar);

                                if (kind == "flow") {
                                    law->setActionModel(ActionNode::flow(pathStr, OntoMath::Piecewise::continuous(sNode), bindings));
                                } else {
                                    law->setActionModel(ActionNode::map(pathStr, OntoMath::Piecewise::continuous(sNode), bindings));
                                }
                            } else if (kind == "set") {
                                auto valIt = aJson.find("value");
                                if (valIt != aJson.end()) {
                                    law->setActionModel(ActionNode::set(pathStr, propertyValueFromJson(*valIt)));
                                }
                            } else if (kind == "spawn") {
                                std::string conceptId = aJson.value("concept", "shape-cube");
                                law->setActionModel(ActionNode::spawn(conceptId));
                            } else if (kind == "destroy") {
                                law->setActionModel(ActionNode::destroy());
                            }
                        }

                        law->recompile();
                        std::cout << "[WebSocketServer] Successfully modified Law Nodes for: " << law->name() << " (@" << law->getIdentifier() << ")" << std::endl;

                        nlohmann::json reply;
                        reply["type"] = "update_law_ack";
                        reply["status"] = "success";
                        reply["identifier"] = law->getIdentifier();
                        sendTo(hdl, reply.dump());

                        broadcast(buildWorldSnapshotJson().dump());
                    }
                }
                return;
            }            // 9. Create / Author Law
            if (type == "create_law" || type == "author_law" || type == "inject_law") {
                std::string name = j.value("name", "Authored Law");
                std::string identifier = j.value("identifier", j.value("id", ""));
                if (identifier.empty()) {
                    identifier = "law-" + std::to_string(std::chrono::system_clock::now().time_since_epoch().count() % 1000000);
                }
                if (!identifier.empty() && identifier[0] == '@') {
                    identifier = identifier.substr(1);
                }
                int activation = j.value("activation", 0);
                std::string trigger = j.value("trigger", "");

                LawManager* lm = ::Core::Engine::instance().getLawManager();

                // Re-authoring an existing Law re-enables it; that is a write
                // of `enabled`, which TransferPolicy gates like any other.
                // Authorize against the Law that will ACTUALLY be touched by identifier.
                Law* existing = lm ? lm->find(identifier) : nullptr;
                bool reenables = existing != nullptr;
                std::string touchedId = existing ? existing->getIdentifier() : identifier;
                auto mover = admit(hdl, clientId, "create_law_ack", SaveSystem::resolveLawIdentityPath(touchedId),
                                   reenables ? "enabled" : "", "", {{"identifier", identifier}});
                if (!mover) return;
                // The Zero-G preset also switches physics-gravity off: that is
                // an act on a second Law, and it needs its own standing.
                const bool zeroGPreset = identifier == "law-zero-g" ||
                                         name.find("Zero-G") != std::string::npos ||
                                         name.find("Zero Gravity") != std::string::npos;
                if (zeroGPreset &&
                    !admit(hdl, clientId, "create_law_ack", SaveSystem::resolveLawIdentityPath("physics-gravity"),
                           "enabled", "", {{"identifier", identifier}})) {
                    return;
                }
                Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);

                if (lm) {
                    std::shared_ptr<Law> law;
                    if (existing) {
                        existing->setEnabled(true);
                        for (auto& l : lm->getAll()) {
                            if (l.get() == existing) {
                                law = l;
                                break;
                            }
                        }
                    } else {
                        // Truthful authorship (plan section 13.1): the mover
                        // wrote this Law. Before 2026-09-24 this line recorded
                        // the present Person as author of text a model emitted.
                        law = lm->createLaw(name, identifier, Foreign::foreignLawAuthors(Identity::FirstMoverRegister::instance(), *mover));
                    }

                    if (law) {
                        law->setEnabled(true);
                        law->setScope(Law::Scope::Everyone);

                        // 1. Raw AST Deserialization (matching internal engine format)
                        if (j.contains("actionModel") && j["actionModel"].is_object()) {
                            law->setActionModel(ActionNode::fromJson(j["actionModel"]));
                        }
                        if (j.contains("conditionModel") && j["conditionModel"].is_object()) {
                            law->setConditionModel(ConditionNode::fromJson(j["conditionModel"]));
                        }

                        // 2. Structured Condition Compilation
                        if (j.contains("condition") && j["condition"].is_object()) {
                            auto cJson = j["condition"];
                            bool condEnabled = cJson.value("enabled", true);
                            if (condEnabled) {
                                std::string pathStr = cJson.value("path", "");
                                std::string opStr = cJson.value("op", "==");
                                auto valIt = cJson.find("operand");

                                if (!pathStr.empty()) {
                                    ConditionNode cNode;
                                    cNode.kind = ConditionNode::Kind::Compare;
                                    cNode.path = PropertyPath::parse(pathStr);
                                    if (valIt != cJson.end()) {
                                        cNode.operand = propertyValueFromJson(*valIt);
                                    } else {
                                        cNode.operand = PropertyValue(0.0);
                                    }

                                    if (opStr == "==") cNode.op = ConditionNode::Op::Eq;
                                    else if (opStr == "!=") cNode.op = ConditionNode::Op::Ne;
                                    else if (opStr == "<") cNode.op = ConditionNode::Op::Lt;
                                    else if (opStr == "<=") cNode.op = ConditionNode::Op::Le;
                                    else if (opStr == ">") cNode.op = ConditionNode::Op::Gt;
                                    else if (opStr == ">=") cNode.op = ConditionNode::Op::Ge;

                                    law->setConditionModel(cNode);
                                }
                            }
                        }

                        // 3. Structured Action Compilation
                        if (j.contains("action") && j["action"].is_object() && !j.contains("actionModel")) {
                            auto aJson = j["action"];
                            std::string kind = aJson.value("kind", "flow");
                            std::string pathStr = aJson.value("path", "position.y");
                            std::string formula = aJson.value("formula", "sin");

                            if (kind == "flow" || kind == "map") {
                                auto sNode = std::make_shared<OntoMath::MathNode>();
                                sNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                MathBindings bindings;

                                if (formula == "sin" || formula == "sinusoid" || formula == "sine") {
                                    double amp = aJson.value("amplitude", 1.0);
                                    double freq = aJson.value("frequency", 1.0);
                                    double phase = aJson.value("phase", 0.0);
                                    double offset = aJson.value("offset", 0.0);
                                    std::string timeVar = aJson.value("timeVariable", "t");
                                    bindings[timeVar] = PropertyPath::parse("time");
                                    sNode->scalarForm = OntoMath::ScalarForm::sinusoid(amp, freq, offset, phase, timeVar);
                                } else if (formula == "linear") {
                                    double rate = aJson.value("rate", aJson.value("amplitude", 1.0));
                                    bindings["t"] = PropertyPath::parse("time");
                                    sNode->scalarForm = OntoMath::ScalarForm::variable("t", 1.0, rate);
                                } else if (formula == "toggle") {
                                    bindings["o"] = PropertyPath::parse(pathStr);
                                    sNode->scalarForm = OntoMath::ScalarForm::variable("o", 1.0, -1.0); sNode->scalarForm.terms.push_back(OntoMath::Term{1.0, {}});
                                } else {
                                    double constVal = aJson.value("value", aJson.value("offset", 1.0));
                                    sNode->scalarForm = OntoMath::ScalarForm::constant(constVal);
                                }

                                if (kind == "flow") {
                                    law->setActionModel(ActionNode::flow(pathStr, OntoMath::Piecewise::continuous(sNode), bindings));
                                } else {
                                    law->setActionModel(ActionNode::map(pathStr, OntoMath::Piecewise::continuous(sNode), bindings));
                                }
                            } else if (kind == "set") {
                                auto valIt = aJson.find("value");
                                if (valIt != aJson.end()) {
                                    law->setActionModel(ActionNode::set(pathStr, propertyValueFromJson(*valIt)));
                                }
                            } else if (kind == "spawn") {
                                std::string conceptId = aJson.value("concept", "shape-cube");
                                law->setActionModel(ActionNode::spawn(conceptId));
                            } else if (kind == "destroy") {
                                law->setActionModel(ActionNode::destroy());
                            }
                        }

                        // 4. Built-in Preset Templates (if no custom action provided)
                        if (!law->hasActionModel()) {
                            if (identifier == "law-zero-g" || name.find("Zero-G") != std::string::npos || name.find("Zero Gravity") != std::string::npos) {
                                law->setActivation(Law::Activation::WhileTrue);
                                auto gNode = std::make_shared<OntoMath::MathNode>();
                                gNode->op = OntoMath::MathNode::Op::VectorConstruct;
                                auto makeConst = [](double val) {
                                    auto n = std::make_unique<OntoMath::MathNode>();
                                    n->op = OntoMath::MathNode::Op::ScalarLeaf;
                                    n->scalarForm = OntoMath::ScalarForm::constant(val);
                                    return n;
                                };
                                gNode->children.push_back(makeConst(0.0));
                                gNode->children.push_back(makeConst(9.81));
                                gNode->children.push_back(makeConst(0.0));
                                law->setActionModel(ActionNode::flow("velocity", OntoMath::Piecewise::continuous(gNode), MathBindings{}));
                                
                                for (auto& otherLaw : lm->getAll()) {
                                    if (otherLaw && otherLaw->getIdentifier() == "physics-gravity") {
                                        otherLaw->setEnabled(false);
                                    }
                                }
                            } else if (identifier == "law-color-pulse" || name.find("Color Pulse") != std::string::npos || name.find("Pulsator") != std::string::npos) {
                                law->setActivation(Law::Activation::WhileTrue);
                                MathBindings vibBindings;
                                vibBindings["t"] = PropertyPath::parse("time");
                                auto sNode = std::make_shared<OntoMath::MathNode>();
                                sNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                sNode->scalarForm = OntoMath::ScalarForm::sinusoid(0.5, 2.0, 0.5, 0.0, "t");
                                law->setActionModel(ActionNode::map("color.r", OntoMath::Piecewise::continuous(sNode), vibBindings));
                            } else if (identifier == "law-satellite-orbit" || name.find("Orbit") != std::string::npos || name.find("Satellite") != std::string::npos) {
                                law->setActivation(Law::Activation::WhileTrue);
                                MathBindings timeBinding;
                                timeBinding["t"] = PropertyPath::parse("time");

                                auto xNode = std::make_shared<OntoMath::MathNode>();
                                xNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                xNode->scalarForm = OntoMath::ScalarForm::sinusoid(5.0, 1.0, 0.0, 1.5707963, "t");

                                auto zNode = std::make_shared<OntoMath::MathNode>();
                                zNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                zNode->scalarForm = OntoMath::ScalarForm::sinusoid(5.0, 1.0, 0.0, 0.0, "t");

                                ActionNode mapX = ActionNode::map("position.x", OntoMath::Piecewise::continuous(xNode), timeBinding);
                                ActionNode mapZ = ActionNode::map("position.z", OntoMath::Piecewise::continuous(zNode), timeBinding);

                                law->setActionModel(ActionNode::parallel({mapX, mapZ}));
                            } else if (identifier == "law-kinetic-bounce" || name.find("Bounce") != std::string::npos || activation == 1) {
                                law->setActivation(Law::Activation::OnEvent);
                                law->ecaLoop().eventType = "contact-began";
                                law->setScope(Law::Scope::Subject);
                                lm->bindTrigger(law->getIdentifier(), "contact-began");

                                auto bounceNode = std::make_shared<OntoMath::MathNode>();
                                bounceNode->op = OntoMath::MathNode::Op::ScalarLeaf;
                                bounceNode->scalarForm = OntoMath::ScalarForm::constant(12.0);

                                law->setActionModel(ActionNode::map("velocity.y", OntoMath::Piecewise::continuous(bounceNode), MathBindings{}));
                            } else {
                                law->setActivation(static_cast<Law::Activation>(activation));
                            }
                        }

                        // Event trigger binding
                        if (!trigger.empty() && trigger != "universe.time") {
                            law->setActivation(Law::Activation::OnEvent);
                            law->ecaLoop().eventType = trigger;
                            lm->bindTrigger(law->getIdentifier(), trigger);
                        }

                        law->recompile();
                        std::cout << "[WebSocketServer] Authored Law: " << law->name() << " (@" << law->getIdentifier() << ")" << std::endl;
                    }

                    nlohmann::json reply;
                    reply["type"] = "create_law_ack";
                    reply["status"] = "success";
                    reply["identifier"] = identifier;
                    reply["name"] = name;
                    sendTo(hdl, reply.dump());

                    broadcast(buildWorldSnapshotJson().dump());
                } else {
                    nlohmann::json reply;
                    reply["type"] = "create_law_ack";
                    reply["status"] = "law_manager_unavailable";
                    sendTo(hdl, reply.dump());
                }
                return;
            }

            // 9b. The Law Line, for a foreign First Mover: one natural-language
            //     sentence ("on object-clicked if @self.color.r < 0.5 then set
            //     color.r to 1"), parsed by the Terminal channel's own grammar
            //     and vocabulary, authored by the proven mover. '?' previews and
            //     '??' searches -- both read-only, open to anyone. Opus 5.5,
            //     2026-09-30, so Sonnet 4.5 could use Zach's new Law CLI.
            if (type == "law_sentence" || type == "author_law_sentence") {
                const std::string ackType = "law_sentence_ack";
                const std::string text = j.value("text", j.value("sentence", std::string{}));
                std::string id = j.value("identifier", j.value("id", std::string{}));
                if (!id.empty() && id[0] == '@') id = id.substr(1);
                nlohmann::json context{{"identifier", id}, {"text", text}};

                const bool readOnly = Terminal::TerminalChannel::isReadOnlySentence(text);
                std::optional<Identity::SingularId> mover;
                if (!readOnly) {
                    // The gate first, as create_law does: a refusal must not
                    // depend on whether a LawManager happens to be bound.
                    mover = admit(hdl, clientId, ackType,
                                  id.empty() ? std::string{} : SaveSystem::resolveLawIdentityPath(id), "",
                                  "an identifier is required so the Law can be held to the mover's granted "
                                  "scope (e.g. sonnet-<name>)", context);
                    if (!mover) return;
                }

                LawManager* lm = ::Core::Engine::instance().getLawManager();
                auto* terminal = lm ? Terminal::TerminalChannel::find(*lm) : nullptr;
                if (!lm || !terminal) {
                    nlohmann::json reply{{"type", ackType}, {"text", text},
                                         {"status", lm ? "terminal_channel_unavailable" : "law_manager_unavailable"}};
                    sendTo(hdl, reply.dump());
                    return;
                }

                const auto replyWith = [&](const Terminal::TerminalChannel::ForeignSentence& r) {
                    nlohmann::json reply{{"type", ackType}, {"status", r.status}, {"text", text},
                                         {"preview", r.preview}};
                    if (!r.lawId.empty()) reply["identifier"] = r.lawId;
                    if (!r.detail.empty()) reply["detail"] = r.detail;
                    if (!r.error.empty()) reply["reason"] = r.error;
                    if (!r.candidates.empty()) reply["candidates"] = r.candidates;
                    if (!r.openClauses.empty()) reply["openClauses"] = r.openClauses;
                    sendTo(hdl, reply.dump());
                };

                if (readOnly) {
                    replyWith(terminal->authorForeign(*lm, text, {}, ""));
                    return;
                }

                // Adopting the Law into the active Zone edits that Zone's
                // authored closure (its lawRefs): the mover needs that too.
                const bool adopts = ZoneManager::live() != nullptr;
                if (adopts && !admit(hdl, clientId, ackType, activeContainerResource(), "",
                                     "no Zone or Home is active to hold the Law", context)) {
                    return;
                }

                Terminal::TerminalChannel::ForeignSentence r;
                {
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                    r = terminal->authorForeign(*lm, text,
                            Foreign::foreignLawAuthors(Identity::FirstMoverRegister::instance(), *mover), id);
                }
                if (r.status == "authored" && adopts) {
                    // Durable now: the Zone's lawRefs and the Law's own root
                    // (persistZone writes both) -- the engine's save of THIS
                    // Zone, outside the mover session like every other persist.
                    mgr.persistZone(mgr.currentIndex());
                    r.detail += " · persisted with the Zone";
                }
                replyWith(r);
                if (r.status == "authored") broadcast(buildWorldSnapshotJson().dump());
                return;
            }

            // 10. Delete Law
            if (type == "delete_law" || type == "remove_law") {
                std::string identifier = j.value("identifier", j.value("id", ""));
                if (!identifier.empty() && identifier[0] == '@') {
                    identifier = identifier.substr(1);
                }
                LawManager* lm = ::Core::Engine::instance().getLawManager();
                if (lm && !identifier.empty()) {
                    auto mover = admit(hdl, clientId, "delete_law_ack", SaveSystem::resolveLawIdentityPath(identifier),
                                       "", "", {{"identifier", identifier}});
                    if (!mover) return;
                    Identity::FirstMoverSession moverSession(Identity::FirstMoverRegister::instance(), *mover);
                    bool removed = lm->remove(identifier);
                    nlohmann::json reply;
                    reply["type"] = "delete_law_ack";
                    reply["status"] = removed ? "success" : "not_found";
                    reply["identifier"] = identifier;
                    sendTo(hdl, reply.dump());

                    if (removed) {
                        broadcast(buildWorldSnapshotJson().dump());
                    }
                } else {
                    nlohmann::json reply;
                    reply["type"] = "delete_law_ack";
                    reply["status"] = "invalid_identifier";
                    reply["identifier"] = identifier;
                    sendTo(hdl, reply.dump());
                }
                return;
            }
            // 11. Switch Zone
            if (type == "switch_zone" || type == "change_zone") {
                // This changes the active Zone's authored Law closure, not a
                // Person's derived location. No foreign Zone activation
                // resource is mapped yet; keep no latent switch path.
                (void)admit(hdl, clientId, "switch_zone_ack", "", "",
                            "foreign Zone activation has no authorized resource mapping",
                            nlohmann::json::object(), "unmapped-resource");
                return;
            }

            // 12. Create Zone
            if (type == "create_zone") {
                std::string zname = j.value("name", "New Zone");
                std::string kind = j.value("kind", "zone");
                const bool dwelling = kind.find("home") != std::string::npos;
                auto mover = admit(hdl, clientId, "create_zone_ack",
                                   dwelling ? SaveSystem::resolveHomeIdentityPath(zname)
                                            : SaveSystem::resolveZoneIdentityPath(zname),
                                   "", "", {{"name", zname}});
                if (!mover) return;
                Person* p = ::Core::Engine::instance().getPerson();
                std::string owner = p ? p->getIdentifier() : "Person";
                // Authorized above against this exact new Zone's path. No
                // session around the call: authorZone ends in persistZones(),
                // the engine's rewrite of EVERY Zone, which under this mover's
                // scope would half-succeed and log a refusal per other Zone
                // (same reasoning as spawn's moverSession.reset()).
                std::shared_ptr<Zone> made = mgr.authorZone(zname, owner, kind);
                nlohmann::json reply{{"type", "create_zone_ack"},
                                     {"status", made ? "success" : "failed"},
                                     {"name", zname}};
                if (made) reply["identifier"] = made->getIdentifier();
                sendTo(hdl, reply.dump());
                broadcast(buildWorldSnapshotJson().dump());
                return;
            }

            // 13. Teleport Player
            if (type == "teleport_player" || type == "teleport") {
                (void)admit(hdl, clientId, "teleport_ack", "", "",
                            "a Person's body is guarded in C++; no foreign First Mover may move it",
                            nlohmann::json::object(), "kernel-person-body");
                return;
            }

            // 14. Physics Controls
            if (type == "set_physics") {
                if (!admit(hdl, clientId, "set_physics_ack", "", "",
                           "flying and gravity visualization are process-global Person locomotion "
                           "settings with no durable resource a mover can be scoped to yet")) {
                    return;
                }
                if (j.contains("flying") && j["flying"].is_boolean()) {
                    if (auto* lm = ::Core::Engine::instance().getLawManager()) {
                        if (auto* loco = Singularity::Input::LocomotionChannel::find(*lm)) {
                            PropertyPath::parse("flying").setValue(
                                *loco, PropertyValue(j["flying"].get<bool>()));
                        }
                    }
                }
                broadcast(buildWorldSnapshotJson().dump());
                return;
            }            // 15. Quick Save / Save World
            if (type == "quick_save" || type == "save_world") {
                // A world save writes the Person's profile and every Zone at
                // once; under a mover's scope it could only half-succeed.
                // Foreign acts that persist (spawn, create_zone) persist their
                // own Zone; everything else is saved by the Person's engine.
                if (!admit(hdl, clientId, "save_ack", "", "",
                           "a world save writes the Person's profile and every Zone at once and "
                           "cannot be scoped to one mover's grant")) {
                    return;
                }
                try {
                    SaveContext ctx;
                    ::Core::Engine& eng = ::Core::Engine::instance();
                    ctx.camera = eng.getCamera();
                    ctx.mouseHandler = eng.getMouseHandler();
                    ctx.currentColor = Rendering::getCreatorConsoleState().currentColor;
                    ctx.person = eng.getPerson();
                    ctx.lawManager = eng.getLawManager();
                    ctx.ourverse = &eng.getOurverse();
                    ctx.worldTime = eng.worldTimePtr();
                    std::string customName = j.value("name", "");
                    mgr.saveStateWithLog(customName, ctx);

                    nlohmann::json reply;
                    reply["type"] = "save_ack";
                    reply["status"] = "success";
                    reply["name"] = customName;
                    sendTo(hdl, reply.dump());
                } catch (const std::exception& e) {
                    std::cerr << "[WebSocketServer] Save error: " << e.what() << std::endl;
                    nlohmann::json reply;
                    reply["type"] = "save_ack";
                    reply["status"] = "failed";
                    reply["error"] = e.what();
                    sendTo(hdl, reply.dump());
                }
                return;
            }            // Echo fallback
            nlohmann::json echo;
            echo["status"] = "received";
            echo["echo"] = j;
            sendTo(hdl, echo.dump());

        } catch (const std::exception& e) {
            std::cerr << "[WebSocketServer] Failed to process message: " << e.what() << std::endl;
        }
    }

    void on_open(websocketpp::connection_hdl hdl) {
        {
            std::lock_guard<std::mutex> lock(connections_mutex);
            connections.push_back(hdl);
        }
        std::cout << "[WebSocketServer] Client connected from " 
                  << server.get_con_from_hdl(hdl)->get_remote_endpoint() << std::endl;
        
        try {
            nlohmann::json snapshot = buildWorldSnapshotJson();
            sendTo(hdl, snapshot.dump());
        } catch (const std::exception& e) {
            std::cerr << "[WebSocketServer] Error sending initial snapshot: " << e.what() << std::endl;
        }
    }

    void on_close(websocketpp::connection_hdl hdl) {
        std::lock_guard<std::mutex> lock(connections_mutex);
        auto it = std::find_if(connections.begin(), connections.end(),
            [&hdl](const websocketpp::connection_hdl& c) {
                return !c.owner_before(hdl) && !hdl.owner_before(c);
            });
        if (it != connections.end()) {
            connections.erase(it);
        }
        // Authentication ends with the connection. Queued, not immediate:
        // `auth` belongs to the main thread, and queue order guarantees this
        // runs before any message from a later connection at the same address.
        const std::string connection = std::to_string(reinterpret_cast<uintptr_t>(hdl.lock().get()));
        enqueueMainThread([this, connection]() { auth.drop(connection); });
        std::cout << "[WebSocketServer] Client disconnected." << std::endl;
    }
};

void WebSocketServer::pollMainThread() {
    if (_impl) _impl->pollMainThread();
}

WebSocketServer& WebSocketServer::instance() {
    static WebSocketServer instance;
    return instance;
}

WebSocketServer::WebSocketServer() : _impl(std::make_unique<Impl>()) {
    _impl->server.clear_access_channels(websocketpp::log::alevel::all);
    _impl->server.set_access_channels(websocketpp::log::alevel::access_core);
    
    _impl->server.init_asio();
    _impl->server.set_reuse_addr(true);
    _impl->server.set_max_message_size(4 * 1024 * 1024); // 4 MB limit
    
    _impl->server.set_validate_handler(std::bind(&Impl::on_validate, _impl.get(), std::placeholders::_1));
    _impl->server.set_message_handler(std::bind(&Impl::on_message, _impl.get(), std::placeholders::_1, std::placeholders::_2));
    _impl->server.set_open_handler(std::bind(&Impl::on_open, _impl.get(), std::placeholders::_1));
    _impl->server.set_close_handler(std::bind(&Impl::on_close, _impl.get(), std::placeholders::_1));
}

WebSocketServer::~WebSocketServer() {
    stop();
}

void WebSocketServer::start(uint16_t port) {
    if (_impl->running) return;

    try {
        _impl->server.reset();
        _impl->server.set_reuse_addr(true);
        websocketpp::lib::error_code ec;
        _impl->server.listen("127.0.0.1", std::to_string(port), ec);
        if (ec) {
            std::cerr << "[WebSocketServer] Warning: Failed to listen on ws://127.0.0.1:" << port 
                      << " (" << ec.message() << "). Port is already in use by another instance or process.\n"
                      << "[WebSocketServer] WebSocket bridge disabled for this session; Earthcall will continue running." 
                      << std::endl;
            return;
        }

        _impl->server.start_accept(ec);
        if (ec) {
            std::cerr << "[WebSocketServer] Warning: Failed to accept connections on ws://127.0.0.1:" << port 
                      << " (" << ec.message() << ")." << std::endl;
            return;
        }

        _impl->running = true;
        _impl->worker = std::thread([this, port]() {
            std::cout << "[WebSocketServer] Earthcall C++ WebSocket Server listening on ws://127.0.0.1:" << port << std::endl;
            try {
                _impl->server.run();
            } catch (const std::exception& e) {
                std::cerr << "[WebSocketServer] Worker error: " << e.what() << std::endl;
            } catch (...) {
                std::cerr << "[WebSocketServer] Worker unknown error." << std::endl;
            }
        });
    } catch (const std::exception& e) {
        std::cerr << "[WebSocketServer] Exception starting server: " << e.what() 
                  << ". Earthcall will continue running without WebSocket bridge." << std::endl;
        _impl->running = false;
    } catch (...) {
        std::cerr << "[WebSocketServer] Unknown exception starting server. Earthcall will continue running without WebSocket bridge." << std::endl;
        _impl->running = false;
    }
}

void WebSocketServer::stop() {
    if (!_impl->running) return;
    _impl->running = false;

    try {
        websocketpp::lib::error_code ec;
        _impl->server.stop_listening(ec);
        {
            std::lock_guard<std::mutex> lock(_impl->connections_mutex);
            for (auto& hdl : _impl->connections) {
                websocketpp::lib::error_code close_ec;
                _impl->server.close(hdl, websocketpp::close::status::normal, "Server shutting down", close_ec);
            }
            _impl->connections.clear();
        }
        _impl->server.stop();

        if (_impl->worker.joinable()) {
            _impl->worker.join();
        }
    } catch (const std::exception& e) {
        std::cerr << "[WebSocketServer] Exception stopping server: " << e.what() << std::endl;
    } catch (...) {
        std::cerr << "[WebSocketServer] Unknown exception stopping server." << std::endl;
    }
}

void WebSocketServer::broadcast(const std::string& jsonPayload) {
    _impl->broadcast(jsonPayload);
}

void WebSocketServer::broadcastStateSync() {
    if (!_impl->running) return;
    try {
        nlohmann::json snapshot = buildWorldSnapshotJson();
        _impl->broadcast(snapshot.dump());
    } catch (const std::exception& e) {
        std::cerr << "[WebSocketServer] broadcastStateSync error: " << e.what() << std::endl;
    }
}

bool WebSocketServer::isRunning() const {
    return _impl->running;
}

} // namespace Network
} // namespace Singularity

#endif // __EMSCRIPTEN__

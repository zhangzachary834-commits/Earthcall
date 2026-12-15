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
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "Person/Person.hpp"
#include <GLFW/glfw3.h>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <chrono>
#include <utility>
#include <imgui.h>

extern ZoneManager mgr;
namespace fs = std::filesystem;
using Json = nlohmann::json;
static void require(bool ok, const std::string& message) {
    if (!ok) throw std::runtime_error(message);
}

// No permanent engine listener. This host consumes desktop requests only
// from its own trial, after dispatch, with a matching local release.
namespace {
struct Session {
    Core::Engine& app;
    LawManager& laws;
    const Json& recipe;
    std::vector<std::string> temporary;
    std::string boundView;
    std::map<std::string, std::vector<std::string>> boundLawsByWork;
    bool dirty = true;
    std::vector<ECA::Event> clicks, requests;
    Core::EventBus& bus = Core::EventBus::instance();
    Core::EventBus::SubscriptionToken token;

    Session(Core::Engine& engine, const Json& manifest)
        : app(engine), laws(*engine.getLawManager()), recipe(manifest) {
        token = bus.subscribe<ECA::Event>([this](const ECA::Event& e) {
            if (e.type=="object-created" || e.type=="object-destroyed") dirty = true;
            if (e.type=="object-clicked" && e.object==app.getPerson()) clicks.push_back(e);
            for (const auto& r : recipe.at("routes"))
                if (e.type==r.at("event")) { requests.push_back(e); break; }
        });
    }
    ~Session() {
        bus.unsubscribe(token);
        clear();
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
        std::vector<std::string> savedPrior;
        for (auto& id : route->at("save")) {
            const std::string zid = id.get<std::string>();
            if (!mgr.persistZone(index(zid))) {
                const std::string detail = savedPrior.empty()
                    ? ("Save failed for " + zid + " — work kept; retry")
                    : ("Save failed for " + zid + " (" + savedPrior.back() + " saved) — retry");
                showFeedback(detail);
                throw std::runtime_error("Save failed for " + zid);
            }
            savedPrior.push_back(zid);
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
        for (const auto* key : {"release","arrival"}) {
            const auto type=route->at(key).get<std::string>();
            if (!type.empty()) bus.publish(ECA::Event{type,&mgr.active(),nullptr,std::time(nullptr)});
        }
        settle();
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
    require(manifest.at("author")==author && manifest.at("schema")==1,"Unknown trial");
    SaveSystem::setSaveRoot(root.string());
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

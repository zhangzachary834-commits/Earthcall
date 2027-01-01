// Witness for "The Merry Dancers", Zach's aurora Zone (2026-11-03, made again 2026-12-31,
// its sky and its mountains again 2027-01-01).
//
// Beauty is Zach's verdict, not this test's: see the Person Verification List. This asks whether
// what the Zone says about itself is true of the saved numbers, through the same store, type
// checks, shader emitter, pointer and Laws the app uses.
//
//   1. It hydrates with its Laws; every Material resolves; the ice, being see-through, is last.
//   2. Everything COMPILES to WGSL as the app compiles it: each Field with its Material's colour
//      and answer under the Zone's own lights, and each medium. A refused shader draws nothing.
//   3. A Person's eyes are in the open, and so is the way out over the ice. In the first version
//      they were inside the snow, and nothing here had asked.
//   4. The lights bring the sky its news: the hour, and how long ago it was touched.
//   5. The dance moves, burns green and magenta, and is the same dance in the ice.
//      It hangs at a height: whoever walks goes along under it, and whoever stands does not.
//   6. Stars are points.
//  6b. The mountains are land: each stands on the ground, has a far side, and is in the open sky.
//   7. Left alone, the Zone is silent. Touched, by the app's own pointer, the ice rings once from
//      the place, and the sky sings once, 6.6 seconds later; then both can be touched again.
//   8. The engine renders both voices and refuses neither.
//   9. Save Zone keeps it.
//
// The source Zone is copied and never written. argv[1] may name a different SaveRoot.
// Claude Code / Claude Opus 5.5 / session ed9d515b-d6ac-4098-a7f9-ce71d02406b3 / 2026-11-03.
// For the Zone as it now is: Claude Code / session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-31, 2027-01-01.

#include "support/test_harness.hpp"

#include "ConstructedBeing/Singular/Object/Geometry/FieldNode.hpp"
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "Singularity/Audio/AudioSystem.hpp"
#include "Singularity/OntoMath/ScalarForm.hpp"
#include "Singularity/Screen/AuthorableLight.hpp"
#include "Singularity/Screen/AuthoredView.hpp"
#include "Singularity/Screen/RadianceSource.hpp"
#include "Singularity/Screen/RenderMaterial.hpp"
#include "Singularity/Screen/VolumeDensity.hpp"
#include "Singularity/Screen/WebGPU/SdfWgsl.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"

#include <cmath>
#include <iostream>
#include <map>

namespace fs = std::filesystem;

namespace {
const char* kZoneId = "The Merry Dancers";
int g_checks = 0;
int g_failures = 0;

void check(bool ok, const std::string& what) {
    ++g_checks;
    if (!ok) ++g_failures;
    std::cout << (ok ? "  ok: " : "  FAILED: ") << what << std::endl;
}

std::map<std::string, PropertyValue> namesAt(const glm::vec3& p, double t) {
    return {{"p", PropertyValue(p)}, {"x", PropertyValue(p.x)}, {"y", PropertyValue(p.y)}, {"z", PropertyValue(p.z)},
            {"t", PropertyValue(static_cast<float>(t))}};
}

bool colourOf(const OntoMath::Piecewise& what, const std::map<std::string, PropertyValue>& names, glm::vec3& out) {
    const auto r = what.evaluate(names);
    if (!r) return false;
    if (const auto* v = std::get_if<glm::vec3>(&r.value())) { out = *v; return std::isfinite(v->x + v->y + v->z); }
    return false;
}

// What a surface at `at` is told by every light of the Zone, as sourceSample_* works it out.
glm::vec3 lightAt(const Zone& zone, const glm::vec3& at, double t) {
    glm::vec3 total(0.f);
    for (const auto& f : zone.additionalSpatialFields()) {
        Rendering::AuthorableLightState light;
        if (!f || !Rendering::readAuthorableLight(*f, light) || !light.enabled) continue;
        glm::vec3 chroma(1.f);
        if (f->lightChroma && !colourOf(*f->lightChroma, namesAt(at - light.position, t), chroma)) continue;
        total += chroma * (light.intensity * light.ambient / 0.2f);
    }
    return total;
}

Object* find(const Zone& zone, const std::string& id) {
    for (const auto& o : zone.getOwnedObjects()) if (o && o->getIdentifier() == id) return o.get();
    return nullptr;
}

double number(Singular& being, const std::string& path) {
    PropertyValue v;
    double n = std::nan("");
    if (lawGetValue(being, PropertyPath::parse(path), v)) propertyValueToNumber(v, n);
    return n;
}

std::string text(Singular& being, const std::string& path) {
    PropertyValue v;
    if (!lawGetValue(being, PropertyPath::parse(path), v)) return "";
    const auto* s = std::get_if<std::string>(&v);
    return s ? *s : "";
}
}  // namespace

int main(int argc, char** argv) {
    std::cout << "The Merry Dancers: the Zone's claims about itself\n";
    const fs::path repoRoot = fs::path(__FILE__).parent_path().parent_path().parent_path();
    const fs::path source = argc > 1 ? fs::path(argv[1]) : repoRoot / "saves";
    check(fs::exists(source / "zones" / kZoneId), "the Zone is there");

    const fs::path scratch = fs::temp_directory_path() /
        ("earthcall-merry-dancers-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    fs::create_directories(scratch / "zones");
    fs::create_directories(scratch / "homes");
    fs::create_directories(scratch / "laws");
    fs::copy(source / "zones" / kZoneId, scratch / "zones" / kZoneId, fs::copy_options::recursive);
    if (fs::exists(source / "laws"))
        for (const auto& law : fs::directory_iterator(source / "laws"))
            if (law.path().filename().string().rfind("law-merry-", 0) == 0)
                fs::copy(law.path(), scratch / "laws" / law.path().filename(), fs::copy_options::recursive);
    SaveSystem::setSaveRoot(scratch.string());
    const nlohmann::json original = SaveSystem::readZoneIdentity(kZoneId);
    check(original.value("owner", "") == "Zach", "owned by the Person who asked for it");

    // --- 1. Hydration ------------------------------------------------------------
    TestSupport::BootedEngineHarness h("Zach");
    h.zones.bindLive();
    size_t index = 0;
    while (index < h.zones.zones().size() && h.zones.zones()[index]->getIdentifier() != kZoneId) ++index;
    check(index < h.zones.zones().size() && h.zones.switchTo(index), "the Zone hydrates and can be entered");
    if (index == h.zones.zones().size()) return 1;
    const std::shared_ptr<Zone> zone = h.zones.zones()[index];
    const auto& objects = zone->getOwnedObjects();
    const auto& fields = zone->additionalSpatialFields();
    check(objects.size() == original["world"]["objects"].size() && objects.size() == 57, "57 beings hydrate");

    int seeThrough = 0;
    bool resolve = true, answers = true;
    for (const auto& o : objects) {
        const auto m = o ? materials.get(o->materialId()) : nullptr;
        if (!m) { resolve = false; continue; }
        if (!m->environmentResponseExpr || m->environmentResponseExpr->pieces.empty()) answers = false;
        if (m->opacity < 1.f) ++seeThrough;
    }
    check(resolve, "every being's Material resolves");
    check(answers, "every Material's look is its answer to the light");
    const auto last = materials.get(objects.back()->materialId());
    check(objects.back()->getIdentifier() == "merry.ice" && last && last->opacity < 1.f && seeThrough == 1,
          "the ice is the one see-through being, and is drawn after everything seen through it");
    int laws = 0;
    for (const auto& law : h.lawManager.getAll()) if (law && law->isAuthored() && law->isEnabled()) ++laws;
    check(laws == 5, "its five Laws are awake, each with an author");
    Object* sky = find(*zone, "merry.sky");
    Object* crystal = find(*zone, "merry.crystal");
    check(sky && crystal, "the sky and the crystal are there");
    if (!sky || !crystal) return 1;
    // The app's historical far plane once clipped the sky, unseen by every other check here.
    const float dome = sky->getFieldExtent().x, reach = Rendering::authoredFarPlane(zone->spatialRoot(), 100.0f, 0.1f);
    check(reach > dome * 1.5f, "the Zone's far plane reaches the sky, and past it from anywhere nearby");

    // --- 2. Everything compiles, as the renderer compiles it ----------------------
    std::vector<Rendering::RadianceSourceBinding> lights;
    std::vector<const geom::FieldNode*> media;
    if (auto* root = zone->spatialRoot()) {
        Rendering::AuthorableLightState light;
        check(!Rendering::readAuthorableLight(*root, light), "the old ambient light is dark: it would wash the sky out");
    }
    for (const auto& f : fields) {
        if (!f) continue;
        Rendering::VolumeDensityBinding medium;
        if (Rendering::readVolumeDensity(*f, 20.0, 1.0 / 60, medium)) media.push_back(f.get());
        Rendering::AuthorableLightState light;
        if (!Rendering::readAuthorableLight(*f, light)) continue;
        Rendering::RadianceSourceBinding s;
        s.producerId = f->getIdentifier();
        s.position = light.position;
        s.coefficients = glm::vec4(light.intensity, light.ambient, light.diffuse, light.specular);
        s.chromaExpr = f->lightChroma.get();
        lights.push_back(s);
    }
    check(lights.size() == 3 && media.size() == 2, "three lights, and two media: the mist and the smoke");
    size_t refused = 0, bytes = 0;
    std::map<std::string, bool> seen;                                  // the spruces share one Material but no two are one shape
    for (const auto& o : objects) {
        const RenderMaterial m = resolveRenderMaterial(o->materialId(), {});           // what the renderer is handed
        const auto program = sdfwgsl::compile(o->getFieldData(), nullptr, m.colorExpr.get(), nullptr, nullptr, nullptr, &lights,
                                              nullptr, sdfwgsl::DensityInputKind::None, nullptr, nullptr, nullptr, nullptr, nullptr,
                                              m.responseExpr.get(), &m.responseBindings, m.environmentResponseExpr.get());
        if (!program.ok) { ++refused; std::cout << "       " << o->getIdentifier() << ": " << program.error << std::endl; }
        if (!seen[o->materialId()]) { seen[o->materialId()] = true; bytes += program.wgsl.size(); }
    }
    std::cout << "       one shader of each look: " << bytes / 1024 << " KiB of WGSL" << std::endl;
    check(refused == 0, "every being compiles to WGSL with its look, under the Zone's lights");
    for (const auto* n : media) {
        const auto d = sdfwgsl::inspectDensityExpression(n->volumeDensity.get());
        const auto e = sdfwgsl::inspectEmissionExpression(n->volumeEmission.get());
        if (!d.ok || !e.ok) std::cout << "       " << d.error << " " << e.error << std::endl;
        check(d.ok && e.ok, n->getIdentifier() + ": density and emission compile");
    }

    // --- 3. A place to stand -------------------------------------------------------
    // Where the app puts a Person, the way ahead of them, and beside the lantern and the house: the
    // eyes, and the body as LocomotionChannel samples it.
    {
        std::string met;
        for (const glm::vec3& feet : {glm::vec3(0, 0, 3), glm::vec3(0, 0, -5), glm::vec3(0, 0, -40), glm::vec3(-1.2f, 0, -1.6f), glm::vec3(13.5f, 0, -51)}) {
            for (const glm::vec3& off : {glm::vec3(0), glm::vec3(.3f, 0, 0), glm::vec3(-.3f, 0, 0), glm::vec3(0, 0, .3f), glm::vec3(0, 0, -.3f)}) {
                for (const auto& o : objects) {
                    o->updateCollisionZone(o->getTransform());
                    glm::vec3 push(0.f);
                    if (o->computePointPenetration(feet + off + glm::vec3(0, 0.9f, 0), push)) met += " " + o->getIdentifier();
                }
            }
        }
        if (!met.empty()) std::cout << "       inside:" << met << std::endl;
        check(met.empty(), "eyes 0.9 m up are in the open where a Person arrives, and wherever they are led");
    }

    // --- 4. The lights bring the sky its news --------------------------------------
    const auto look = materials.get(sky->materialId());
    const glm::vec3 north = glm::normalize(glm::vec3(0.1f, 0.45f, -0.9f)) * dome;
    {
        const glm::vec3 a = lightAt(*zone, north, 100.0), b = lightAt(*zone, north, 107.5);
        check(std::abs(a.x - 100.f) < 0.05f && std::abs(b.x - 107.5f) < 0.05f, "red is the seconds");
        check(std::abs(a.y) < 1e-6f && std::abs(a.z) < 1e-6f, "nothing has touched it");
        const glm::vec3 here = lightAt(*zone, glm::vec3(0.f, 0.f, -3.f), 100.0);
        check(here.x < 3.f && here.y > 0.f, "and under the sky the same lights are light, not numbers");
    }
    // What is seen from `eye`, looking along `way`: where that line of sight is stopped, and the answer there.
    auto skyFrom = [&](const glm::vec3& eye, const glm::vec3& way, double t, glm::vec3& out) {
        const glm::vec3 go = glm::normalize(way);
        const float b = glm::dot(eye, go);
        const glm::vec3 p = eye + go * (-b + std::sqrt(b * b - glm::dot(eye, eye) + dome * dome));
        auto names = namesAt(p, t);
        names.erase("t");                                              // an answer to light is not given the time
        const glm::vec3 to = -go;
        names["n"] = PropertyValue(to);
        names["wo.x"] = PropertyValue(to.x); names["wo.y"] = PropertyValue(to.y); names["wo.z"] = PropertyValue(to.z);
        names["surfaceColor"] = PropertyValue(glm::vec3(1.f));
        names["environmentRadiance"] = PropertyValue(lightAt(*zone, p, t));
        return colourOf(*look->environmentResponseExpr, names, out);
    };
    auto skyAt = [&](const glm::vec3& way, double t, glm::vec3& out) { return skyFrom(glm::vec3(0.f), way, t, out); };

    // --- 5. The dance -------------------------------------------------------------
    {
        const auto began = std::chrono::steady_clock::now();
        double moved = 0.0, level = 0.0, worstImage = 0.0, brightest = 0.0;
        int asked = 0, evaluated = 0, green = 0, magenta = 0;
        // The look rolls bright light off to white. This is its way back to light.
        const auto unrolled = [](double kept) { return 4.0 * (std::pow(std::max(1.0 - kept * kept, 1e-6), -0.25) - 1.0); };
        for (float el = 0.22f; el < 1.4f; el += 0.17f) {
            for (float az = -2.6f; az < -0.5f; az += 0.19f) {
                const glm::vec3 way(std::cos(el) * std::cos(az), std::sin(el), std::cos(el) * std::sin(az));
                glm::vec3 now(0.f), later(0.f), hours(0.f), image(0.f);
                ++asked;
                if (!skyAt(way, 20.0, now) || !skyAt(way, 24.0, later) || !skyAt(way, 7212.0, hours) ||
                    !skyAt(glm::vec3(way.x, -way.y, way.z), 20.0, image)) continue;
                ++evaluated;
                moved += glm::length(later - now);
                level += glm::length(now);
                brightest = std::max(brightest, static_cast<double>(now.y));
                if (now.y > 1.3f * std::max(now.x, now.z)) ++green;
                if (std::min(now.x, now.z) > 1.3f * now.y) ++magenta;
                // The image is the same light, less by one share for all three colours.
                const double r = unrolled(image.x) / unrolled(now.x), g = unrolled(image.y) / unrolled(now.y), b = unrolled(image.z) / unrolled(now.z);
                worstImage = std::max({worstImage, std::abs(r / g - 1.0), std::abs(b / g - 1.0)});
            }
        }
        const double change = level > 0.0 ? moved / level : 0.0;
        std::cout << "       " << evaluated << " ways, 4 looks each, in "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - began).count() << " s: moved " << change << " of its level in 4 s, green "
                  << green << ", magenta " << magenta << ", brightest " << brightest << ", worst image error " << worstImage << std::endl;
        check(evaluated == asked, "every way of the sky evaluates, and still does after two hours");
        check(change > 0.02 && change < 0.8, "the dance moves, and does not flicker");
        check(green > asked / 10, "it burns green");
        // Zach called the first sky's magenta crowns over green the most insane thing he had seen here.
        // A paler sky than that once passed every other check in this file.
        check(magenta > asked / 10, "and magenta over the green: red and blue together, well above it");
        check(brightest > 0.35, "and it is bright");
        check(worstImage < 0.02, "the ice holds the same sky, dimmed alike in every colour");
    }
    {
        // A sky painted on a shell answers to where the line of sight ends. Over 200 m that moves by four
        // degrees at this shell, and a step moves it not at all. This one is asked from where the eye stands.
        double walked = 0.0, stepped = 0.0, level = 0.0, low = 0.0, lowLevel = 0.0;
        bool evaluated = true;
        for (float az = -2.6f; az < -0.5f; az += 0.19f) {
            for (float el : {0.12f, 0.9f, 1.1f, 1.3f}) {
                const glm::vec3 way(std::cos(el) * std::cos(az), std::sin(el), std::cos(el) * std::sin(az));
                glm::vec3 here(0.f), there(0.f), aside(0.f);
                evaluated = skyFrom({0, .9f, 3}, way, 20.0, here) && skyFrom({200, .9f, 3}, way, 20.0, there) && skyFrom({1, .9f, 3}, way, 20.0, aside) && evaluated;
                (el < 0.5f ? low : walked) += glm::length(there - here);
                (el < 0.5f ? lowLevel : level) += glm::length(here);
                if (el > 0.5f) stepped += glm::length(aside - here);
            }
        }
        std::cout << "       overhead, 200 m on changes " << walked / level << " of its level and 1 m " << stepped / level << "; near the horizon 200 m changes "
                  << low / lowLevel << std::endl;
        check(evaluated && walked / level > 0.12, "the curtains hang over places: walk, and the ones overhead go by");
        check(stepped / level < 0.03, "and a step does not shake them");
        check(low / lowLevel < 0.6 * walked / level, "and the far ones keep stiller than the near ones, as far things do");
    }

    // --- 6. Stars are points --------------------------------------------------------
    {
        // A sample is star-lit if it stands above the mean of its neighbours a fifth of a degree off,
        // whichever way one steps. A ray of the dance is as fine as that, but along it the light goes on.
        // An earlier star kernel divided by a radius squared that OntoMath guards, and lit whole cells:
        // 43% of the sky.
        int samples = 0, lit = 0;
        for (float el = 0.35f; el < 1.40f; el += 0.0871f) {
            for (float az = 0.f; az < 6.28f; az += 0.1481f) {
                const glm::vec3 way(std::cos(el) * std::cos(az), std::sin(el), std::cos(el) * std::sin(az));
                const glm::vec3 around(-std::sin(az), 0.f, std::cos(az)), up = glm::cross(around, way);
                glm::vec3 centre(0.f), one(0.f), other(0.f);
                bool evaluated = skyAt(way, 20.0, centre), stands = true;
                for (int k = 0; k < 6 && evaluated && stands; ++k) {
                    const float turn = 0.5235988f * static_cast<float>(k);           // a sixth of half a turn
                    const glm::vec3 aside = (3.f / 960.f) * (std::cos(turn) * around + std::sin(turn) * up);
                    evaluated = skyAt(way + aside, 20.0, one) && skyAt(way - aside, 20.0, other);
                    stands = centre.y - 0.5f * (one.y + other.y) > 0.02f;
                }
                if (!evaluated) continue;
                ++samples;
                if (stands) ++lit;
            }
        }
        std::cout << "       star-lit samples " << lit << " of " << samples << std::endl;
        check(samples > 400 && lit < samples / 50, "stars are points, not cells of light");
    }

    // --- 6b. The mountains are land -------------------------------------------------
    {
        int mountains = 0, land = 0;
        glm::vec3 push(0.f);
        for (const auto& o : objects) {
            if (o->getIdentifier().rfind("merry.mountain.", 0) != 0) continue;
            ++mountains;
            o->updateCollisionZone(o->getTransform());
            const glm::vec3 middle = o->getPosition(), half = o->getFieldExtent();
            const auto within = [&](const glm::vec3& at) { return o->computePointPenetration(at, push); };
            float top = 0.f;                                           // the highest rock anywhere in it
            for (float x = -0.35f; x <= 0.35f; x += 0.05f)
                for (float z = -0.35f; z <= 0.35f; z += 0.05f)
                    for (float y = top + 10.f; y < half.y; y += 10.f)
                        if (within(middle + glm::vec3(x * half.x, y, z * half.z))) top = y;
            const bool stands = top > 180.f && top < half.y - 15.f;    // and the box does not cut it off
            const bool open = !within(middle + glm::vec3(0, half.y - 5.f, 0)) && !within(middle + glm::vec3(0.97f * half.x, 20.f, 0)) &&
                              !within(middle - glm::vec3(0, 0, 0.97f * half.z) + glm::vec3(0, 20.f, 0)) && !within(middle + glm::vec3(0, 20.f, 0.97f * half.z));
            std::cout << "       " << o->getIdentifier() << ": " << top << " m" << std::endl;
            if (stands && open && glm::length(glm::vec2(middle.x, middle.z)) + half.x < dome) ++land;
        }
        check(mountains == 6 && land == 6, "six mountains, each standing hundreds of metres high with open air over it, before it and behind it");
    }

    // --- 6c. The isles end in a shoreline ----------------------------------------------
    {
        // Where a being lies within a hair of nothing, the renderer takes the hair for a hit from far off:
        // past their rims the isles once lay 2 cm under the ice, and were drawn as square tiles of snow.
        int isles = 0, clear = 0;
        for (const auto& o : objects) {
            if (o->getIdentifier().rfind("merry.isle.", 0) != 0) continue;
            ++isles;
            const glm::vec3 half = o->getFieldExtent();
            float nearest = 1e9f;
            for (float x : {-1.f, 1.f}) for (float z : {-1.f, 1.f})
                nearest = std::min(nearest, geom::evalSdf(o->getFieldData(), {x * half.x, 0.f, z * half.z}));
            if (nearest > 1.f) ++clear;
        }
        check(isles == 3 && clear == 3, "the corners of an isle's box are empty, so it is drawn with a shoreline and not as a tile");
    }

    // --- 7. A touch ------------------------------------------------------------------
    struct Heard { std::string who, voice; double at, pitch, loud; glm::vec3 from; };
    std::vector<Heard> heard;
    registerAudioSinkChecked([&](Singular& who, double pitch, double loud, const std::string& voice, std::string&) {
        const auto* o = dynamic_cast<Object*>(&who);
        heard.push_back({who.getIdentifier(), voice, h.worldTime, pitch, loud, o ? o->getPosition() : glm::vec3(0.f)});
        return true;
    });
    const auto advance = [&](double to) {
        while (h.worldTime < to - 1e-6) {
            const double step = std::min(1.0 / 60, to - h.worldTime);
            h.worldTime += step;
            Universe::instance().setClock(h.worldTime, step);
            h.lawManager.tick();
        }
    };
    std::vector<Object*> near;
    for (const auto& o : objects) near.push_back(o.get());
    const auto press = [&](float yaw, float pitch) {
        const auto began = std::chrono::steady_clock::now();
        const float y = glm::radians(yaw), p = glm::radians(pitch);
        Singularity::Input::InteractionChannel::Sense sense;
        sense.rayOrigin = glm::vec3(0, 0.9f, 3);
        sense.rayDirection = {std::cos(y) * std::cos(p), std::sin(p), std::sin(y) * std::cos(p)};
        h.interaction->observe(sense, near);
        sense.left = true;
        h.interaction->observe(sense, near);
        sense.left = false;
        h.interaction->observe(sense, near);
        std::cout << "       at " << yaw << ", " << pitch << ": " << h.interaction->hoveredId << " "
                  << std::chrono::duration<double>(std::chrono::steady_clock::now() - began).count() << " s" << std::endl;
        return h.interaction->hoveredId;
    };
    const auto age = [&](double t) {                                    // as the sky reads it
        const glm::vec3 told = lightAt(*zone, north, t);
        return t + 1000.0 - (told.z - 1.15 * told.y);
    };
    {
        // Every way one can point, something is there; and the ice and the sky are where they look to be.
        const auto began = std::chrono::steady_clock::now();
        int nothing = 0, asked = 0;
        Singularity::Input::InteractionChannel::Sense sense;
        for (float pitch = -60.f; pitch <= 88.f; pitch += 7.4f)
            for (float yaw = -180.f; yaw < 180.f; yaw += 15.f) {
                const float y = glm::radians(yaw), p = glm::radians(pitch);
                sense.rayOrigin = glm::vec3(0, 0.9f, 3);
                sense.rayDirection = {std::cos(y) * std::cos(p), std::sin(p), std::sin(y) * std::cos(p)};
                h.interaction->observe(sense, near);
                ++asked;
                if (h.interaction->hoveredId.empty()) ++nothing;
            }
        const double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - began).count();
        std::cout << "       pointing at nothing: " << nothing << " of " << asked << ", all of it meshed in " << took << " s" << std::endl;
        // The engine meshes a Field whole when a pointer's ray first meets its box. One sheet of snow with a
        // shoreline, fine enough and out to the horizon, held the app for minutes.
        check(took < 15.0, "and looking round for the first time does not stop the app");
        check(nothing == 0, "wherever a Person points from where they arrive, something is there");
        bool beyond = false;                     // a kilometre off, between the mountains
        for (float yaw = -180.f; yaw < 180.f; yaw += 5.f) {
            const float y = glm::radians(yaw), p = glm::radians(-0.045f);
            sense.rayDirection = {std::cos(y) * std::cos(p), std::sin(p), std::sin(y) * std::cos(p)};
            h.interaction->observe(sense, near);
            beyond = beyond || h.interaction->hoveredId == "merry.plain";
        }
        check(beyond, "and the snow goes on past the near shore");
    }
    advance(3.0);
    check(heard.empty(), "a Person arrives in silence");
    const std::string touched = press(-78, -9);
    const glm::vec3 place = h.interaction->pointerWorld;
    check(touched == "merry.ice", "a pointer over the ice finds the ice");
    advance(3.5);
    check(heard.size() == 1 && heard[0].who == "merry.crystal" && heard[0].voice == "merry.ice" && heard[0].at < 3.1, "touched, it rings, once and at once");
    if (!heard.empty()) {
        std::cout << "       pitch " << heard[0].pitch << ", loudness " << heard[0].loud << std::endl;
        check(glm::length(glm::vec2(heard[0].from.x - place.x, heard[0].from.z - place.z)) < 0.01f, "from the crystal, which now lies where it was touched");
        check(heard[0].pitch > 340 && heard[0].pitch < 540 && heard[0].loud > 0.4, "at a pitch and a strength it can be heard at");
    }
    check(std::abs(age(3.5) - 0.5) < 0.1, "the sky is told how long ago");
    advance(9.5);
    check(heard.size() == 1, "then it holds its breath");
    advance(12.5);
    check(heard.size() == 2 && heard[1].voice == "merry.sky" && std::abs(heard[1].at - 9.6) < 0.1, "and 6.6 seconds after the touch the sky sings, once");
    check(press(-90, 50) == "merry.sky", "a pointer over the sky finds the sky");
    advance(25.0);
    check(heard.size() == 3 && heard[2].voice == "merry.sky" && std::abs(heard[2].at - 19.1) < 0.1, "the sky can be touched too: it sings, and the ice does not ring");
    press(-84, -20);
    advance(40.0);
    check(heard.size() == 5, "and the ice can be touched again");
    check(press(-104, 10) == "merry.mountain.horn", "a pointer over the great horn finds the mountain and not the sky behind it");
    advance(50.0);
    check(heard.size() == 6 && heard[5].voice == "merry.sky" && std::abs(heard[5].at - 46.6) < 0.1, "and the sky answers for the mountains");
    // The world's time is kept in a session's save, and not in a Zone's own. So a Zone saved after a touch
    // and opened by itself begins again at nought, and the second of that touch comes round once more.
    press(-84, -20);
    advance(51.0);
    h.worldTime = 0.0;
    Universe::instance().setClock(0.0, 0.0);
    advance(60.0);
    check(heard.size() == 7 && age(50.5) > 90.0, "a touch from before the clock was set back is let go: nothing answers when nobody has called");
    registerAudioSinkChecked(nullptr);

    // --- 8. The voices ------------------------------------------------------------------
    for (const char* singer : {"merry.ice", "merry.sky"}) {
        Object* o = find(*zone, singer);
        const std::string form = o ? text(*o, "acoustic.form") : "";
        check(!form.empty(), std::string(singer) + " has a voice of its own");
        if (form.empty()) continue;
        Core::Audio::SoundingReport report;
        const auto wave = Core::Audio::renderForm(OntoMath::Piecewise::fromJson(nlohmann::json::parse(form)), text(*o, "acoustic.timeVariable"),
                                                  number(*o, "acoustic.duration"), 48000, {}, &report);
        float peak = 0.f;
        for (float s : wave) peak = std::max(peak, std::abs(s));
        std::cout << "       " << singer << ": " << wave.size() / 48000.0 << " s, peak " << peak << " " << report.refusal << std::endl;
        check(!wave.empty() && !report.refused && report.undefinedSamples == 0 && report.clampedSamples == 0 && peak > 0.1f && std::abs(wave.back()) < 1e-3f,
              "the engine sounds it whole, unclipped, and it dies away to nothing");
    }

    // --- 9. Save Zone keeps it ------------------------------------------------------------
    {
        glm::vec3 before(0.f), after(0.f);
        check(h.zones.persistZone(index), "Save Zone succeeds inside the temporary SaveRoot");
        const auto saved = SaveSystem::readZoneIdentity(kZoneId);
        check(saved.value("owner", "") == "Zach", "ownership survives");
        check(saved["world"]["objects"].size() == original["world"]["objects"].size() && saved["world"]["objects"].back().value("objectID", "") == "merry.ice",
              "every being survives, and the ice is still last");
        check(saved["spatialFields"].size() == original["spatialFields"].size(), "every light and medium survives");
        check(saved.contains("lawRefs") && saved["lawRefs"].size() == 5, "it still names its Laws");
        check(saved["spatialRoot"]["authoredProperties"].contains("view.farPlane"), "the authored far plane survives");
        bool provenance = true;
        for (const char* kind : {"spatialFields", "objects"})
            for (const auto& e : std::string(kind) == "objects" ? saved["world"]["objects"] : saved[kind]) {
                const auto props = e.value("authoredProperties", nlohmann::json::object());
                if (!props.contains("injected_by") || !props.contains("authors")) provenance = false;
            }
        check(provenance, "every being, light and medium keeps its authors and injected_by");
        bool sameSky = false;
        for (const auto& m : saved["materials"]) {
            if (m.value("name", "") != "merry.sky") continue;
            const bool had = skyAt(north, 20.0, before);
            look->environmentResponseExpr = std::make_shared<OntoMath::Piecewise>(OntoMath::Piecewise::fromJson(m["environmentResponseExpr"]));
            sameSky = had && skyAt(north, 20.0, after) && glm::length(before - after) < 1e-4f;
        }
        check(sameSky, "read back from the file, the sky is the same sky");
    }

    SaveSystem::setSaveRoot("");
    std::error_code ec;
    fs::remove_all(scratch, ec);

    std::cout << "\n" << (g_checks - g_failures) << "/" << g_checks << " checks passed\n";
    return g_failures ? 1 : 0;
}

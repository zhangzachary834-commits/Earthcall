// The Basic Pixel Changer, held to its authored save and its actual Sense-Act
// route: Zone activation -> stable Law root -> screen-space observation ->
// object-clicked -> Law -> Screen channel -> copy-on-write Material pixels.
// This test never invokes the legacy World loader or reconstructs the changer
// Law in C++, so deleting/drifting either authored identity makes it fail.

#include "support/test_harness.hpp"
#include "ConstructedBeing/Material/Material.hpp"
#include "Singularity/Core/CreationChannel.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/Storage/Serialization/ConstructedBeing/ObjectSerialization.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"

#include <cassert>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <variant>
#include <vector>

namespace {
int failures = 0;

struct TempSaveRoot {
    std::filesystem::path path;
    ~TempSaveRoot() {
        std::error_code ignored;
        std::filesystem::remove_all(path, ignored);
    }
};

void check(bool condition, const char* message) {
    if (!condition) {
        ++failures;
        std::printf("  FAILED: %s\n", message);
    } else {
        std::printf("  ok: %s\n", message);
    }
}

Object* findObject(Zone& zone, const std::string& id) {
    for (const auto& object : zone.getOwnedObjects()) {
        if (object && object->getIdentifier() == id) return object.get();
    }
    return nullptr;
}

Object* findPicker(Zone& zone) {
    return findObject(zone, "material-color-picker");
}

glm::vec3 texel(const FaceTexture& texture, int x, int y) {
    const std::size_t offset = static_cast<std::size_t>(y * texture.width + x) * 4;
    return glm::vec3(texture.pixels[offset], texture.pixels[offset + 1],
                     texture.pixels[offset + 2]) / 255.0f;
}

bool near(const glm::vec3& a, const glm::vec3& b) {
    return glm::length(a - b) < 0.01f;
}
} // namespace

int main() {
    std::printf("=== Basic Pixel Changer: authored Law and property elevation ===\n");
    std::filesystem::path sourceRoot = "saves";
    if (!std::filesystem::exists(sourceRoot / "zones/BasicPixelChanger/zone.json") &&
        std::filesystem::exists("../saves/zones/BasicPixelChanger/zone.json")) {
        sourceRoot = "../saves";
    }
    const auto sourceZone = std::filesystem::absolute(
        sourceRoot / "zones/BasicPixelChanger/zone.json");
    const auto sourceLaw = std::filesystem::absolute(
        sourceRoot / "laws/law-basic-pixel-changer/law.json");
    if (!std::filesystem::exists(sourceZone) || !std::filesystem::exists(sourceLaw)) {
        std::fprintf(stderr, "basic_pixel_changer_test: authored Zone/Law root is missing\n");
        return 1;
    }
    TempSaveRoot isolated{
        std::filesystem::temp_directory_path() /
        ("earthcall-basic-pixel-" + std::to_string(
            std::chrono::steady_clock::now().time_since_epoch().count()))};
    std::filesystem::create_directories(isolated.path / "zones/BasicPixelChanger");
    std::filesystem::create_directories(isolated.path / "laws/law-basic-pixel-changer");
    std::filesystem::copy_file(sourceZone,
                               isolated.path / "zones/BasicPixelChanger/zone.json");
    std::filesystem::copy_file(sourceLaw,
                               isolated.path / "laws/law-basic-pixel-changer/law.json");
    const std::array<const char*, 7> pickerLawIds{
        "law-material-color-picker-red", "law-material-color-picker-green",
        "law-material-color-picker-blue", "law-material-color-picker-chromatic",
        "law-material-color-picker-value", "law-material-color-picker-apply",
        "law-basic-pixel-export"};
    for (const char* lawId : pickerLawIds) {
        const auto source = sourceRoot / "laws" / lawId / "law.json";
        const auto destination = isolated.path / "laws" / lawId / "law.json";
        std::filesystem::create_directories(destination.parent_path());
        std::filesystem::copy_file(source, destination);
    }
    SaveSystem::setSaveRoot(isolated.path.string());

    const auto emptyZone = [](const std::string& id) {
        return nlohmann::json{
            {"identifier", id}, {"name", id}, {"scope", "Local"},
            {"formationRelations", nlohmann::json::array()},
            {"lexemes", nlohmann::json::array()},
            {"materials", nlohmann::json::array()},
            {"world", {{"objects", nlohmann::json::array()}}}
        };
    };
    auto missingLawZone = emptyZone("MissingLawRoot");
    missingLawZone["lawRefs"] = {"law-that-does-not-exist"};
    check(SaveSystem::writeZoneIdentity("MissingLawRoot", missingLawZone),
          "missing-root refusal fixture written in isolated store");
    check(SaveSystem::writeZoneIdentity("NoLaws", emptyZone("NoLaws")),
          "law-free departure fixture written in isolated store");

    TestSupport::BootedEngineHarness harness("Zach");
    Singularity::Core::CreationChannel::syncRegister(harness.lawManager);
    Singularity::Screen::ScreenChannel::syncRegister(harness.lawManager);

    std::shared_ptr<Zone> zone;
    for (std::size_t i = 0; i < harness.zones.zones().size(); ++i) {
        if (harness.zones.zones()[i] &&
            findObject(*harness.zones.zones()[i], "basic-pixel-canvas")) {
            check(harness.zones.switchTo(i),
                  "Creator Console Zone activation resolves the complete Law closure");
            zone = harness.zones.zones()[i];
            break;
        }
    }
    assert(zone);
    Object* canvas = findObject(*zone, "basic-pixel-canvas");
    Object* picker = findPicker(*zone);
    Object* redStrip = findObject(*zone, "material-color-picker-red");
    Object* greenStrip = findObject(*zone, "material-color-picker-green");
    Object* blueStrip = findObject(*zone, "material-color-picker-blue");
    Object* chromaticField = findObject(*zone, "material-color-picker-chromatic");
    Object* valueStrip = findObject(*zone, "material-color-picker-value");
    auto* creation = Singularity::Core::CreationChannel::find(harness.lawManager);
    auto* law = harness.lawManager.find("law-basic-pixel-changer");
    check(canvas != nullptr, "authored canvas loaded");
    check(picker != nullptr, "authored Material color picker loaded");
    check(redStrip != nullptr && greenStrip != nullptr && blueStrip != nullptr,
          "authored RGB picker strips loaded");
    check(chromaticField != nullptr && valueStrip != nullptr,
          "authored 2D chromatic field and value strip loaded");
    check(creation != nullptr, "Creation channel supplies the selected color Property");
    check(law != nullptr && law->isAuthored(), "changer Law loaded with a recorded author");
    if (!canvas || !picker || !redStrip || !greenStrip || !blueStrip ||
        !chromaticField || !valueStrip || !creation || !law) return 1;

    const glm::vec3 initialColor(0.10f, 0.70f, 0.25f);
    picker->setDynamicProperty("selectedColor", PropertyValue(initialColor));
    creation->activeColor = initialColor; // compatibility bridge, not the pixel source
    // Use the exact complete set and order the live engine supplies. A hand-
    // curated list hid screen objects that could participate in hit selection.
    std::vector<Object*> reachable;
    for (const auto& object : zone->getOwnedObjects()) {
        if (object) reachable.push_back(object.get());
    }
    const auto frame = [&](float x, float y, bool left) {
        Singularity::Input::InteractionChannel::Sense sense;
        sense.pointerX = x;
        sense.pointerY = y;
        sense.left = left;
        sense.rayOrigin = glm::vec3(0.0f, 0.0f, 10.0f);
        sense.rayDirection = glm::vec3(0.0f, 0.0f, -1.0f);
        harness.interaction->observe(sense, reachable);
        harness.lawManager.tick();
    };

    // The chromatic field is a normal Sense-Act instrument: u authors hue,
    // 1-v authors saturation, and a six-piece OntoMath model maps HSV to RGB.
    // At (u=.5, v=.25), HSV(.5,.75,1) is cyan (0.25,1,1).
    frame(860.0f, 170.0f, false);
    frame(860.0f, 170.0f, true);
    frame(860.0f, 170.0f, false);
    Property* selectedColorProperty = picker->findProperty("selectedColor");
    check(selectedColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(selectedColorProperty->value()) &&
              near(std::get<glm::vec3>(selectedColorProperty->value()),
                   glm::vec3(0.25f, 1.0f, 1.0f)),
          "2D hue-saturation click maps through authored OntoMath into RGB");

    // The separate Value slider supplies the missing third HSV dimension.
    // It preserves hue/saturation and scales the selected cyan to 40% value.
    frame(830.0f, 420.0f, false);
    frame(830.0f, 420.0f, true);
    frame(830.0f, 420.0f, false);
    check(selectedColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(selectedColorProperty->value()) &&
              near(std::get<glm::vec3>(selectedColorProperty->value()),
                   glm::vec3(0.10f, 0.40f, 0.40f)),
          "value slider completes the full HSV color range through a Law");

    // Direct component sliders remain available as the basic form. Red=.25
    // changes only that channel, leaving the green/blue values at .40.
    frame(785.0f, 501.0f, false);
    frame(785.0f, 501.0f, true);
    frame(785.0f, 501.0f, false);
    const glm::vec3 pickedColor(0.25f, 0.40f, 0.40f);
    check(selectedColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(selectedColorProperty->value()) &&
              near(std::get<glm::vec3>(selectedColorProperty->value()), pickedColor),
          "direct red slider changes one selectedColor component through a Law");
    check(near(creation->activeColor, pickedColor),
          "picker Law mirrors selectedColor into the Creation channel bridge");
    Property* paintColorProperty = canvas->findProperty("paintColor");
    check(paintColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(paintColorProperty->value()) &&
              near(std::get<glm::vec3>(paintColorProperty->value()), pickedColor),
          "picker Law hands the authored color to the canvas paintColor Property");
    auto targetMaterial = materials.get("authored-color-target");
    check(targetMaterial != nullptr && near(targetMaterial->baseColor,
                                             pickedColor),
          "picker Law applies the selected color to the authored target Material");

    // Canvas is (160,100)..(672,612).  This is precisely u=.25, v=.75,
    // which addresses texel (16,48) of the lazily-created 64x64 texture.
    frame(288.0f, 484.0f, false);
    check(std::fabs(harness.interaction->hoveredU - 0.25f) < 1e-5f &&
              std::fabs(harness.interaction->hoveredV - 0.75f) < 1e-5f,
          "2D Sense reports normalized surface coordinates");
    frame(288.0f, 484.0f, true);
    frame(288.0f, 484.0f, false);

    auto material = materials.get("material.basic-pixel-canvas");
    check(material != nullptr && material->faceTextures.size() == 1,
          "first pixel write gives the canvas its own one-face Material");
    if (!material || material->faceTextures.empty()) return 1;
    FaceTexture& texture = material->faceTextures[0];
    check(near(texel(texture, 16, 48), pickedColor),
          "click changes exactly the addressed texel to the authored picker color");
    check(near(texel(texture, 15, 48), glm::vec3(1.0f)),
          "neighboring texel remains unchanged");

    // Drag red slider from u=0.25 (785px) to u=0.75 (935px) at y=501px
    frame(785.0f, 501.0f, false);
    frame(785.0f, 501.0f, true);
    frame(935.0f, 501.0f, true);
    check(selectedColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(selectedColorProperty->value()) &&
              std::abs(std::get<glm::vec3>(selectedColorProperty->value()).r - 0.75f) < 1e-3f,
          "dragging a slider continuously updates the selected color channel");
    frame(935.0f, 501.0f, false);

    // Verify tool buttons do not overwrite selected color
    Property* brushRadProp = canvas->findProperty("brushRadius");
    // Click BRUSH [2px] at (78, 101)
    frame(78.0f, 101.0f, false);
    frame(78.0f, 101.0f, true);
    frame(78.0f, 101.0f, false);
    check(brushRadProp != nullptr &&
              std::holds_alternative<double>(brushRadProp->value()) &&
              std::abs(std::get<double>(brushRadProp->value()) - 2.0) < 1e-4,
          "clicking brush tool sets canvas brushRadius to 2px");
    check(selectedColorProperty != nullptr &&
              std::holds_alternative<glm::vec3>(selectedColorProperty->value()) &&
              std::abs(std::get<glm::vec3>(selectedColorProperty->value()).r - 0.75f) < 1e-3f,
          "clicking brush tool preserves active selectedColor");

    // Click PEN [1px] at (78, 71)
    frame(78.0f, 71.0f, false);
    frame(78.0f, 71.0f, true);
    frame(78.0f, 71.0f, false);
    check(brushRadProp != nullptr &&
              std::holds_alternative<double>(brushRadProp->value()) &&
              std::abs(std::get<double>(brushRadProp->value()) - 1.0) < 1e-4,
          "clicking pen tool sets canvas brushRadius to 1px");

    // Click FILL INK at (78, 161)
    frame(78.0f, 161.0f, false);
    frame(78.0f, 161.0f, true);
    frame(78.0f, 161.0f, false);
    std::cout << "DEBUG fill color expected: (" << std::get<glm::vec3>(selectedColorProperty->value()).r << ", "
              << std::get<glm::vec3>(selectedColorProperty->value()).g << ", "
              << std::get<glm::vec3>(selectedColorProperty->value()).b << ") actual (0,0): ("
              << texel(texture, 0, 0).r << ", " << texel(texture, 0, 0).g << ", " << texel(texture, 0, 0).b << ")" << std::endl;
    check(near(texel(texture, 0, 0), std::get<glm::vec3>(selectedColorProperty->value())) &&
          near(texel(texture, 63, 63), std::get<glm::vec3>(selectedColorProperty->value())),
          "clicking fill tool flood fills canvas with active selectedColor");

    // Click CLEAR [WHT] at (78, 191)
    frame(78.0f, 191.0f, false);
    frame(78.0f, 191.0f, true);
    frame(78.0f, 191.0f, false);
    check(near(texel(texture, 0, 0), glm::vec3(1.0f)) &&
          near(texel(texture, 63, 63), glm::vec3(1.0f)),
          "clicking clear tool resets canvas to white");

    // --- Studio v2 checks ---
    // Live Harmony Tones automatically track selectedColor (0.75, 0.40, 0.40).
    Object* toneLight = findObject(*zone, "swatch-tone-light");
    Object* toneMid = findObject(*zone, "swatch-tone-mid");
    Object* toneDark = findObject(*zone, "swatch-tone-dark");
    Object* toneAccent = findObject(*zone, "swatch-tone-accent");
    auto lightMat = materials.get("swatch-tone-light-material");
    auto midMat = materials.get("swatch-tone-mid-material");
    auto darkMat = materials.get("swatch-tone-dark-material");
    auto accentMat = materials.get("swatch-tone-accent-material");
    const glm::vec3 expectedBase(0.75f, 0.40f, 0.40f);
    const glm::vec3 expectedTint = glm::vec3(0.45f) + 0.55f * expectedBase;
    const glm::vec3 expectedMid = 0.78f * expectedBase;
    const glm::vec3 expectedShade = 0.40f * expectedBase;
    const glm::vec3 expectedComp = glm::vec3(1.0f) - expectedBase;
    auto checkTone = [&](Object* obj, const std::shared_ptr<Material>& mat,
                         const glm::vec3& exp, const char* label) {
        Property* sc = obj ? obj->findProperty("swatchColor") : nullptr;
        check(sc && std::holds_alternative<glm::vec3>(sc->value()) &&
                  near(std::get<glm::vec3>(sc->value()), exp) &&
                  mat && near(mat->baseColor, exp),
              label);
    };
    checkTone(toneLight, lightMat, expectedTint, "live harmony TINT tracks selectedColor");
    checkTone(toneMid, midMat, expectedMid, "live harmony MIDTONE tracks selectedColor");
    checkTone(toneDark, darkMat, expectedShade, "live harmony SHADE tracks selectedColor");
    checkTone(toneAccent, accentMat, expectedComp, "live harmony COMPLEMENT tracks selectedColor");

    // MARKER [4px] sets brushRadius to 4px and WIDE [6px] sets it to 6px.
    frame(78.0f, 504.0f, false);
    frame(78.0f, 504.0f, true);
    frame(78.0f, 504.0f, false);
    check(brushRadProp && std::abs(std::get<double>(brushRadProp->value()) - 4.0) < 1e-4,
          "clicking MARKER [4px] sets brushRadius to 4px");
    // Stamp with 4px marker at canvas center (416, 356) -> (32, 32), check radius-3 spread.
    frame(416.0f, 356.0f, false);
    frame(416.0f, 356.0f, true);
    frame(416.0f, 356.0f, false);
    check(near(texel(texture, 32, 32), expectedBase) &&
              near(texel(texture, 35, 32), expectedBase) &&
              near(texel(texture, 29, 32), expectedBase),
          "4px marker paints a 7x7 stamp (radius-3 spread)");

    // Continuous Bresenham drag stroke from (16, 16) -> (32, 16) draws midpoint (24, 16).
    frame(78.0f, 71.0f, false);
    frame(78.0f, 71.0f, true);
    frame(78.0f, 71.0f, false); // PEN [1px]
    frame(288.0f, 228.0f, false);
    frame(288.0f, 228.0f, true);
    frame(416.0f, 228.0f, true);
    frame(416.0f, 228.0f, false);
    check(near(texel(texture, 24, 16), expectedBase),
          "continuous drag stroke interpolates midpoint texel with zero gap");

    // ERASER [WHT] sets paintColor & ACTIVE BRUSH bar white while PRESERVING selectedColor,
    // target material, and brushRadius — AND stays white across repeated canvas clicks!
    auto brushPreviewMat = materials.get("material-brush-preview");
    frame(78.0f, 131.0f, false);
    frame(78.0f, 131.0f, true);
    frame(78.0f, 131.0f, false);
    check(paintColorProperty && near(std::get<glm::vec3>(paintColorProperty->value()), glm::vec3(1.0f)) &&
              brushPreviewMat && near(brushPreviewMat->baseColor, glm::vec3(1.0f)) &&
              selectedColorProperty && near(std::get<glm::vec3>(selectedColorProperty->value()), expectedBase) &&
              targetMaterial && near(targetMaterial->baseColor, expectedBase),
          "ERASER sets paintColor & ACTIVE BRUSH white while preserving selectedColor and target");
    // Two separate clicks on painted pixels must BOTH erase to white.
    frame(416.0f, 356.0f, false);
    frame(416.0f, 356.0f, true);
    frame(416.0f, 356.0f, false);
    frame(416.0f + 8.0f, 356.0f, false);
    frame(416.0f + 8.0f, 356.0f, true);
    frame(416.0f + 8.0f, 356.0f, false);
    check(near(texel(texture, 32, 32), glm::vec3(1.0f)) &&
              near(texel(texture, 33, 32), glm::vec3(1.0f)),
          "ERASER remains active across repeated canvas clicks");

    // Clicking WIDE [6px] exits ERASER, restores paintColor = selectedColor, and sets radius 6px.
    frame(78.0f, 532.0f, false);
    frame(78.0f, 532.0f, true);
    frame(78.0f, 532.0f, false);
    check(brushRadProp && std::abs(std::get<double>(brushRadProp->value()) - 6.0) < 1e-4 &&
              paintColorProperty && near(std::get<glm::vec3>(paintColorProperty->value()), expectedBase) &&
              brushPreviewMat && near(brushPreviewMat->baseColor, expectedBase),
          "WIDE [6px] sets radius 6px and restores paintColor from selectedColor");

    // Clicking live Harmony SHADE [40%] sets selectedColor & paintColor to expectedShade.
    frame(1135.0f, 478.0f, false);
    frame(1135.0f, 478.0f, true);
    frame(1135.0f, 478.0f, false);
    check(selectedColorProperty && near(std::get<glm::vec3>(selectedColorProperty->value()), expectedShade) &&
              paintColorProperty && near(std::get<glm::vec3>(paintColorProperty->value()), expectedShade),
          "clicking live SHADE harmony swatch applies computed shade color");

    // CLEAR [BLK] resets canvas to dark (0.04, 0.04, 0.06).
    frame(78.0f, 560.0f, false);
    frame(78.0f, 560.0f, true);
    frame(78.0f, 560.0f, false);
    check(near(texel(texture, 0, 0), glm::vec3(0.04f, 0.04f, 0.06f)) &&
              near(texel(texture, 63, 63), glm::vec3(0.04f, 0.04f, 0.06f)),
          "clicking CLEAR [BLK] resets canvas to dark studio backdrop");

    // Restore PEN [1px], reset to white canvas for the ElevatePixels checks, and check export Law identity.
    frame(78.0f, 71.0f, false);
    frame(78.0f, 71.0f, true);
    frame(78.0f, 71.0f, false);
    frame(78.0f, 191.0f, false);
    frame(78.0f, 191.0f, true);
    frame(78.0f, 191.0f, false);
    check(harness.lawManager.find("law-basic-pixel-export") != nullptr &&
              harness.lawManager.find("law-basic-pixel-export")->isAuthored(),
          "EXPORT PNG Law root loads with a recorded author");

    // A single sample becomes an ordinary, enumerable, writable Property only
    // when authored into the being.  No 4096-property explosion is required.
    ActionNode elevateOne = ActionNode::addProperty(
        "", "surface.pixel.0.3.4", PropertyValue(glm::vec3(0.2f, 0.3f, 0.9f)));
    elevateOne.compile()(ECA::Event{"test-pixel-elevation", canvas, nullptr,
                                    std::time(nullptr)}, *canvas);
    Property* pixel = canvas->findProperty("surface.pixel.0.3.4");
    check(pixel != nullptr, "one pixel can be elevated by authored AddProperty");
    check(pixel != nullptr && near([&]() { PropertyValue val; canvas->readAuthoredPropertyProjectionColors(Earthcall::StringInterner::intern("surface.pixel.0.3.4"), val); return std::get<glm::vec3>(val); }(),
                                   glm::vec3(0.2f, 0.3f, 0.9f)),
          "elevated pixel reads live texture state");
    check(pixel && pixel->setValue(PropertyValue(glm::vec3(0.9f, 0.1f, 0.2f))) &&
              near(texel(texture, 3, 4), glm::vec3(0.9f, 0.1f, 0.2f)),
          "Property write reaches the same texture sample");

    // A named set is selected by authored OntoMath definedness.  This selector
    // defines the left quarter (u <= .25); there is no rectangle/region enum.
    OntoMath::Piecewise selector;
    selector.inputVariable = "u";
    OntoMath::Piecewise::Piece leftQuarter;
    leftQuarter.hasHi = true;
    leftQuarter.hi = 0.25;
    leftQuarter.includeHi = true;
    leftQuarter.mathNode = OntoMath::MathNode::fromLegacyExpression(
        OntoMath::ScalarForm::constant(1.0));
    selector.pieces.push_back(std::move(leftQuarter));
    canvas->setDynamicProperty("test.face", PropertyValue(0));
    ActionNode elevateRegion;
    elevateRegion.kind = ActionNode::Kind::ElevatePixels;
    elevateRegion.propertyName = "authored.left-quarter";
    elevateRegion.pixelFacePath = PropertyPath::parse("test.face");
    elevateRegion.mapFunction = selector;
    elevateRegion.compile()(ECA::Event{"test-region-elevation", canvas, nullptr,
                                       std::time(nullptr)}, *canvas);
    Property* region = canvas->findProperty("authored.left-quarter");
    check(region != nullptr,
          "authored ElevatePixels makes an OntoMath-defined set a named Property");
    const PropertyValue regionSnapshot = region ? [&]() { PropertyValue val; canvas->readAuthoredPropertyProjectionColors(Earthcall::StringInterner::intern("authored.left-quarter"), val); return val; }() : PropertyValue{};
    const auto* regionValue = std::get_if<std::shared_ptr<PropertyList>>(&regionSnapshot);
    check(regionValue && *regionValue && (*regionValue)->elements.size() == 16u * 64u,
          "named Property contains exactly the samples in OntoMath's defined set");
    check(region && region->setValue(PropertyValue(glm::vec3(0.05f, 0.15f, 0.85f))) &&
              near(texel(texture, 15, 20), glm::vec3(0.05f, 0.15f, 0.85f)) &&
              near(texel(texture, 16, 20), glm::vec3(1.0f)),
          "one Property write changes the selected set and no preset shape decides its bounds");

    nlohmann::json serializedCanvas = *canvas;
    check(serializedCanvas["authoredProperties"].contains("surface.pixel.0.3.4") &&
              serializedCanvas["authoredProperties"].contains("authored.left-quarter") &&
              serializedCanvas["authoredProperties"].contains(
                  "surface.selection.authored.left-quarter"),
          "pixel and OntoMath-set elevations persist as authored Properties");

    const ActionNode roundTrip = ActionNode::fromJson(law->actionModel()->toJson());
    check(roundTrip.kind == ActionNode::Kind::WritePixel &&
              roundTrip.pixelColorPath.toString() == "paintColor",
          "authored WritePixel reads its canvas-local color and round-trips without hidden defaults");
    const ActionNode regionRoundTrip = ActionNode::fromJson(elevateRegion.toJson());
    check(regionRoundTrip.kind == ActionNode::Kind::ElevatePixels &&
              regionRoundTrip.propertyName == "authored.left-quarter" &&
              regionRoundTrip.mapFunction.print() == selector.print(),
          "authored OntoMath pixel-set definition round-trips");

    harness.zones.persistZones();
    const nlohmann::json persistedZone = SaveSystem::readZoneIdentity("BasicPixelChanger");
    const nlohmann::json persistedLaw =
        SaveSystem::readLawIdentity("law-basic-pixel-changer");
    check(persistedZone.value("lawRefs", nlohmann::json::array()) ==
              nlohmann::json::array({"law-basic-pixel-changer",
                                     "law-material-color-picker-red",
                                     "law-material-color-picker-green",
                                     "law-material-color-picker-blue",
                                     "law-material-color-picker-chromatic",
                                     "law-material-color-picker-value",
                                     "law-material-color-picker-apply",
                                     "law-basic-pixel-export"}),
          "Zone persistence preserves its authored stable Law references");
    check(persistedLaw.value("identifier", std::string{}) == "law-basic-pixel-changer" &&
              persistedLaw.value("authors", nlohmann::json::array()) ==
                  nlohmann::json::array({"Zach"}) &&
              persistedLaw["law"].value("authors", nlohmann::json::array()) ==
                  nlohmann::json::array({"Zach"}) &&
              persistedLaw.value("triggers", nlohmann::json::array()) ==
                  nlohmann::json::array({"object-clicked"}),
          "shared Law root persists identity, Person author, and trigger");

    const std::size_t basicIndex = harness.zones.currentIndex();
    std::size_t missingIndex = harness.zones.zones().size();
    std::size_t noLawsIndex = harness.zones.zones().size();
    for (std::size_t i = 0; i < harness.zones.zones().size(); ++i) {
        const auto& candidate = harness.zones.zones()[i];
        if (!candidate) continue;
        if (candidate->getIdentifier() == "MissingLawRoot") missingIndex = i;
        if (candidate->getIdentifier() == "NoLaws") noLawsIndex = i;
    }
    check(missingIndex < harness.zones.zones().size() &&
              !harness.zones.switchTo(missingIndex) &&
              harness.zones.currentIndex() == basicIndex &&
              harness.lawManager.find("law-basic-pixel-changer") != nullptr,
          "missing Law root refuses atomically and leaves the current Zone working");
    check(noLawsIndex < harness.zones.zones().size() &&
              harness.zones.switchTo(noLawsIndex) &&
              harness.lawManager.find("law-basic-pixel-changer") == nullptr,
          "leaving the Zone releases its Zone-scoped Law");
    check(harness.zones.switchTo(basicIndex) &&
              harness.lawManager.find("law-basic-pixel-changer") != nullptr,
          "re-entering the Zone restores and rebinds its shared Law root");

    // A legacy session embeds the same Law identity with its old Creator
    // Console color path. Loading that compatibility bag happens after Zone
    // activation; the shared Zone Law root must remain authoritative.
    nlohmann::json staleLaw =
        SaveSystem::readLawIdentity("law-basic-pixel-changer")["law"];
    staleLaw["actionModel"]["pixelColorPath"] = "@creation-channel.activeColor";
    const nlohmann::json legacyWorld{
        {"currentZoneId", "BasicPixelChanger"},
        {"zoneRefs", nlohmann::json::array({{{"identifier", "BasicPixelChanger"}}})},
        {"authoredLaws",
         {{"laws", nlohmann::json::array({staleLaw})},
          {"triggers", {{"law-basic-pixel-changer",
                          nlohmann::json::array({"object-clicked"})}}},
          {"formationMembers",
           nlohmann::json::array({"law-basic-pixel-changer"})}}},
    };
    const auto legacyPath = isolated.path / "worlds/legacy-pixel-color.ecform";
    std::filesystem::create_directories(legacyPath.parent_path());
    {
        std::ofstream out(legacyPath);
        out << legacyWorld.dump(2) << '\n';
    }
    harness.loadWorld(legacyPath.string());
    Law* afterLegacyLoad = harness.lawManager.find("law-basic-pixel-changer");
    const ActionNode afterLegacyAction = afterLegacyLoad
        ? ActionNode::fromJson(afterLegacyLoad->actionModel()->toJson())
        : ActionNode{};
    check(afterLegacyLoad != nullptr &&
              afterLegacyAction.pixelColorPath.toString() == "paintColor",
          "Zone Law root overrides a legacy World's Creator Console color copy");
    check(harness.lawManager.find("law-material-color-picker-chromatic") != nullptr &&
              harness.lawManager.find("law-material-color-picker-apply") != nullptr,
          "legacy World load preserves the active Zone's complete picker Law closure");

    // Prove the post-load lived path, not merely the serialized field.
    zone = harness.zones.zones()[harness.zones.currentIndex()];
    canvas = findObject(*zone, "basic-pixel-canvas");
    picker = findPicker(*zone);
    reachable.clear();
    for (const auto& object : zone->getOwnedObjects()) {
        if (object) reachable.push_back(object.get());
    }
    frame(935.0f, 170.0f, false);
    frame(935.0f, 170.0f, true);
    frame(935.0f, 170.0f, false);
    paintColorProperty = canvas ? canvas->findProperty("paintColor") : nullptr;
    const glm::vec3 postLoadColor =
        paintColorProperty && std::holds_alternative<glm::vec3>(paintColorProperty->value())
            ? std::get<glm::vec3>(paintColorProperty->value())
            : glm::vec3(-1.0f);
    frame(600.0f, 580.0f, false);
    frame(600.0f, 580.0f, true);
    frame(600.0f, 580.0f, false);
    auto postLoadMaterial = materials.get("material.basic-pixel-canvas");
    check(canvas != nullptr && picker != nullptr && postLoadMaterial != nullptr &&
              !postLoadMaterial->faceTextures.empty() &&
              near(texel(postLoadMaterial->faceTextures[0], 55, 60), postLoadColor),
          "after legacy load, the authored picker color visibly reaches the addressed pixel");

    std::printf("%s (%d failure%s)\n", failures ? "FAIL" : "PASS", failures,
                failures == 1 ? "" : "s");
    return failures == 0 ? 0 : 1;
}

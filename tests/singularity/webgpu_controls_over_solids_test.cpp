// Screen-space controls stand in front of the world, whatever else is in it.
//
// Solids are batched: drawObject only queues them, and a flush records them. A
// volume or a direct Screen picture flushes on its way past. A Zone with neither
// used to reach endFrame with its solids still queued, so they were recorded
// AFTER the 2D controls and covered them, while the hidden controls still took
// the clicks. Found 2026-12-24 in the Garden Room's rooms.
//
// The frame below follows EngineRender's order with real Objects.
#include "support/webgpu_offscreen_frame.hpp"

#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"

#include <glm/ext/matrix_clip_space.hpp>
#include <glm/ext/matrix_transform.hpp>

namespace {
constexpr uint32_t W = 96, H = 72;
using Pixels = std::vector<TestSupport::OffscreenFrame::Pixel>;
int failures = 0;
void check(bool ok, const char* what) {
    std::printf("%s: %s\n", ok ? "ok" : "FAIL", what);
    if (!ok) ++failures;
}
std::unique_ptr<Object> plate(float x, float y, float width, float height, glm::vec3 color) {
    auto object = std::make_unique<Object>();
    Object::ShapeParams shape;
    shape.width2D = width; shape.height2D = height;
    object->setShape(Object::ShapeKind::Shape2D, shape);
    object->setX2D(x); object->setY2D(y);
    object->setFaceColor(0, color.r, color.g, color.b);
    return object;
}
} // namespace

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0);
    TestSupport::OffscreenFrame frame;
    if (!frame.init(W, H)) { std::printf("FAIL: no WebGPU device\n"); return 1; }
    WebGpuRenderer& renderer = frame.renderer;
    const glm::vec3 eye(0, 0, 4);
    renderer.setCamera(glm::lookAt(eye, glm::vec3(0), glm::vec3(0, 1, 0)),
                       glm::perspectiveZO(glm::radians(45.f), float(W) / H, .1f, 100.f), eye);

    // A mesh on the left, a raymarched Field on the right, and a nearer mesh
    // overlapping the Field, so the solids' own depth order is on trial too.
    Object cube, ball, near;
    cube.setTransform(glm::translate(glm::mat4(1), {-1.0f, 0, 0}));
    ball.setFieldShape(geom::SdfNode::leaf(geom::SdfPrim::Sphere, glm::vec3(.8f)), glm::vec3(.2f, .9f, .2f));
    ball.setTransform(glm::translate(glm::mat4(1), {1.0f, 0, 0}));
    near.setTransform(glm::scale(glm::translate(glm::mat4(1), {1.0f, -.5f, 1.0f}), glm::vec3(.4f)));

    // The plates are painted, so they cross as images; the border and the bare
    // strip below cross as flat triangles and lines.
    const auto left = plate(16, 28, 20, 16, {0, 0, 1}), right = plate(60, 20, 20, 16, {1, 0, 1});
    enum class Overlay { None, Empty, Plates };
    uint32_t drawCalls = 0;
    const auto render = [&](Overlay overlay, bool solidAfterControls = false) {
        frame.begin({0, 0, 0, 1});
        for (Object* solid : {&cube, &ball, &near}) {
            if (solidAfterControls && solid == &near) continue;
            renderer.setModel(solid->getTransform());
            solid->drawObject();
        }
        renderer.setModel(glm::mat4(1));
        renderer.composeVolumes(); // no medium and no Screen picture in this Zone
        if (overlay != Overlay::None) {
            renderer.begin2D(W, H);
            if (overlay == Overlay::Plates) {
                left->draw2DObject(W, H);
                right->draw2DObject(W, H);
                renderer.drawTris2D({{0, 66}, {96, 66}, {96, 72}, {0, 66}, {96, 72}, {0, 72}}, {1, 1, 0, 1});
            }
            renderer.end2D();
        }
        if (solidAfterControls) { renderer.setModel(near.getTransform()); near.drawObject(); }
        const Pixels pixels = frame.end();
        drawCalls = renderer.frameStats().drawCalls;
        return pixels;
    };
    const auto at = [](const Pixels& pixels, int x, int y) { return pixels[size_t(y) * W + x]; };
    const auto isBlack = [](const TestSupport::OffscreenFrame::Pixel& p) { return p[0] + p[1] + p[2] < 12; };

    const Pixels world = render(Overlay::None);
    const uint32_t worldDraws = drawCalls;
    check(!isBlack(at(world, 26, 36)) && !isBlack(at(world, 70, 28)),
          "the mesh and the Field really do stand behind the two plates");
    check(render(Overlay::Empty) == world && drawCalls == worldDraws,
          "opening the 2D bracket changes no solid pixel and adds no draw");

    const Pixels dressed = render(Overlay::Plates);
    bool leftWhole = true, rightWhole = true, elsewhere = true, strip = true;
    int covered = 0;
    for (int y = 0; y < int(H); ++y) for (int x = 0; x < int(W); ++x) {
        const auto p = at(dressed, x, y);
        const auto inside = [&](int x0, int y0, int margin) {
            return x >= x0 + margin && x < x0 + 20 - margin && y >= y0 + margin && y < y0 + 16 - margin;
        };
        if (inside(16, 28, 2)) { leftWhole &= p[2] > 240 && p[0] < 12 && p[1] < 12; ++covered; }
        else if (inside(60, 20, 2)) { rightWhole &= p[0] > 240 && p[2] > 240 && p[1] < 12; ++covered; }
        else if (y >= 67) strip &= p[0] > 240 && p[1] > 240 && p[2] < 12;
        else if (y < 65 && !inside(16, 28, -2) && !inside(60, 20, -2)) elsewhere &= p == at(world, x, y);
    }
    const auto l = at(dressed, 26, 36), r = at(dressed, 70, 28);
    std::printf("    over the mesh (%d,%d,%d), over the Field (%d,%d,%d), %d plate pixels\n",
                l[0], l[1], l[2], r[0], r[1], r[2], covered);
    check(leftWhole, "a control over a mesh is whole");
    check(rightWhole, "a control over a raymarched Field is whole");
    check(strip, "flat 2D triangles are whole");
    check(elsewhere, "every pixel beyond the controls is the undressed world's");

    // A solid queued after the bracket still lands, with the depth it would have had.
    check(render(Overlay::Empty, true) == world, "a solid drawn after the bracket keeps its place in depth");

    frame.shutdown();
    std::printf("controls over solids: %d failures\n", failures);
    return failures ? 1 : 0;
}

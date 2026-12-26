// Object — rendering subsystem (split from Object.cpp).
// drawCube / smooth / complex / field / drawObject / highlight outline / drawPolyhedron + GL helpers.

#include "Object.hpp"
#include "Contour.hpp"
#include "AngleTools.hpp"
#include "Automation/AutomationEvents.hpp"
#include "Singularity/Screen/Renderer.hpp"
#include "Singularity/Screen/RenderMaterial.hpp"
#include "ConstructedBeing/Material/MaterialManager.hpp"

extern MaterialManager materials;
#include "Singularity/OntoMath/ScalarForm.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/Menu/stb_easy_font.h"   // draw2DObject's labels
#include <string>
#include <GLFW/glfw3.h>
#include <glm/gtc/quaternion.hpp>
#include <vector>
#include <algorithm>
#include <cstring>
#include <cstdlib> // for rand()
#include <cmath>   // for mathematical functions
#include <limits>  // for numeric_limits
#include <optional>
#include <utility>
#include <map>
#include <stdexcept>
#include <unordered_set>
#include <unordered_map>
#include <atomic>
#include "Singularity/Screen/HighlightSystem.hpp"

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

// ---------------------------------------------------------------------
// Modified drawCube to bind per-face texture
// ---------------------------------------------------------------------

// --- Legacy primitive meshes (Milestone 2: behind the renderer boundary) ----
// The legacy ShapeKind::Sphere/Cylinder/Cone/Cube paths used to emit immediate-
// mode GL here. They are now built as TessMeshes and drawn through the Renderer
// like every other surface. These are UNIT shapes (radius 0.5, height 1) — the
// object's size comes from its transform — so each mesh is constant and built
// exactly once, then shared. The vertex math (axis +Z, outward normals, GLU-style
// texture coords) is preserved from the gluSphere/gluCylinder/gluDisk conventions.
//
// Winding note: there is no backface culling anywhere in the app, so triangulating
// the old quad strips in any consistent order is safe — per-vertex normals carry
// the lighting, and they are preserved exactly.
namespace {

geom::TessVertex vtx(const glm::vec3& p, const glm::vec3& n, const glm::vec2& uv) {
    geom::TessVertex v; v.pos = p; v.normal = n; v.uv = uv; return v;
}

// A row of quad-strip vertices [a0,b0,a1,b1,...] → triangles, appended to m.
void appendQuadStrip(geom::TessMesh& m, const std::vector<geom::TessVertex>& s) {
    for (size_t i = 0; i + 3 < s.size(); i += 2) {
        m.tris.push_back(s[i]);   m.tris.push_back(s[i + 1]); m.tris.push_back(s[i + 2]);
        m.tris.push_back(s[i + 1]); m.tris.push_back(s[i + 3]); m.tris.push_back(s[i + 2]);
    }
}

// Bake a transform into a copy of a mesh (positions by xf, normals by its inverse-
// transpose). Lets the cylinder/cone caps be positioned once instead of via the GL
// matrix stack at draw time.
geom::TessMesh transformedMesh(const geom::TessMesh& src, const OntoMath::MatrixValue& authoredTransform) {
    geom::TessMesh m = src;
    for (auto& v : m.tris) {
        const auto position = OntoMath::transformPoint(authoredTransform, v.pos);
        const auto normal = OntoMath::transformNormal(authoredTransform, v.normal);
        if (!position || !normal) return src;
        v.pos = *position;
        v.normal = glm::normalize(*normal);
    }
    return m;
}

// gluSphere(radius, slices, stacks): lat/long sphere about the Z axis.
geom::TessMesh buildSphereMesh(float radius, int slices, int stacks) {
    geom::TessMesh m;
    std::vector<geom::TessVertex> row;
    for (int i = 0; i < stacks; ++i) {
        float phi0 = M_PI * float(i) / stacks, phi1 = M_PI * float(i + 1) / stacks;
        float z0 = radius * cosf(phi0), r0 = radius * sinf(phi0);
        float z1 = radius * cosf(phi1), r1 = radius * sinf(phi1);
        float t0 = 1.0f - float(i) / stacks, t1 = 1.0f - float(i + 1) / stacks;
        row.clear();
        for (int j = 0; j <= slices; ++j) {
            float theta = 2.0f * M_PI * float(j) / slices, ct = cosf(theta), st = sinf(theta);
            float s = float(j) / slices;
            row.push_back(vtx({r0 * ct, r0 * st, z0}, {r0 * ct / radius, r0 * st / radius, z0 / radius}, {s, t0}));
            row.push_back(vtx({r1 * ct, r1 * st, z1}, {r1 * ct / radius, r1 * st / radius, z1 / radius}, {s, t1}));
        }
        appendQuadStrip(m, row);
    }
    return m;
}

// gluCylinder(base, top, height, slices, stacks): open side surface along +Z from
// z=0 (radius base) to z=height (radius top). top=0 gives a cone.
geom::TessMesh buildCylinderSideMesh(float baseR, float topR, float height, int slices, int stacks) {
    float dr = topR - baseR;
    float invLen = 1.0f / sqrtf(height * height + dr * dr);
    float nr = height * invLen, nz = -dr * invLen;
    geom::TessMesh m;
    std::vector<geom::TessVertex> row;
    for (int k = 0; k < stacks; ++k) {
        float f0 = float(k) / stacks, f1 = float(k + 1) / stacks;
        float z0 = height * f0, r0 = baseR + dr * f0;
        float z1 = height * f1, r1 = baseR + dr * f1;
        row.clear();
        for (int j = 0; j <= slices; ++j) {
            float theta = 2.0f * M_PI * float(j) / slices, ct = cosf(theta), st = sinf(theta);
            float s = float(j) / slices;
            row.push_back(vtx({r0 * ct, r0 * st, z0}, {nr * ct, nr * st, nz}, {s, f0}));
            row.push_back(vtx({r1 * ct, r1 * st, z1}, {nr * ct, nr * st, nz}, {s, f1}));
        }
        appendQuadStrip(m, row);
    }
    return m;
}

// gluDisk(inner, outer, slices, loops): flat disk in the z=0 plane, +Z normal.
geom::TessMesh buildDiskMesh(float innerR, float outerR, int slices, int loops) {
    geom::TessMesh m;
    std::vector<geom::TessVertex> row;
    for (int l = 0; l < loops; ++l) {
        float r0 = innerR + (outerR - innerR) * float(l) / loops;
        float r1 = innerR + (outerR - innerR) * float(l + 1) / loops;
        row.clear();
        for (int j = 0; j <= slices; ++j) {
            float theta = 2.0f * M_PI * float(j) / slices, ct = cosf(theta), st = sinf(theta);
            row.push_back(vtx({r0 * ct, r0 * st, 0.0f}, {0, 0, 1},
                              {r0 * ct / (2 * outerR) + 0.5f, r0 * st / (2 * outerR) + 0.5f}));
            row.push_back(vtx({r1 * ct, r1 * st, 0.0f}, {0, 0, 1},
                              {r1 * ct / (2 * outerR) + 0.5f, r1 * st / (2 * outerR) + 0.5f}));
        }
        appendQuadStrip(m, row);
    }
    return m;
}

// One cube face (2 triangles) with an outward normal and full [0,1] UVs.
geom::TessMesh buildCubeFaceMesh(int f) {
    static const struct { float nx, ny, nz; float vx[4][3]; } faceData[6] = {
        { 1,0,0,  { {0.5f,-0.5f,-0.5f}, {0.5f,0.5f,-0.5f}, {0.5f,0.5f,0.5f}, {0.5f,-0.5f,0.5f} } },
        {-1,0,0,  { {-0.5f,-0.5f,-0.5f}, {-0.5f,-0.5f,0.5f}, {-0.5f,0.5f,0.5f}, {-0.5f,0.5f,-0.5f} } },
        { 0,1,0,  { {-0.5f,0.5f,-0.5f}, {-0.5f,0.5f,0.5f}, {0.5f,0.5f,0.5f}, {0.5f,0.5f,-0.5f} } },
        { 0,-1,0, { {-0.5f,-0.5f,-0.5f}, {0.5f,-0.5f,-0.5f}, {0.5f,-0.5f,0.5f}, {-0.5f,-0.5f,0.5f} } },
        { 0,0,1,  { {-0.5f,-0.5f,0.5f}, {0.5f,-0.5f,0.5f}, {0.5f,0.5f,0.5f}, {-0.5f,0.5f,0.5f} } },
        { 0,0,-1, { {-0.5f,-0.5f,-0.5f}, {-0.5f,0.5f,-0.5f}, {0.5f,0.5f,-0.5f}, {0.5f,-0.5f,-0.5f} } }
    };
    const auto& fd = faceData[f];
    glm::vec3 n(fd.nx, fd.ny, fd.nz);
    geom::TessVertex a = vtx({fd.vx[0][0], fd.vx[0][1], fd.vx[0][2]}, n, {0, 0});
    geom::TessVertex b = vtx({fd.vx[1][0], fd.vx[1][1], fd.vx[1][2]}, n, {1, 0});
    geom::TessVertex c = vtx({fd.vx[2][0], fd.vx[2][1], fd.vx[2][2]}, n, {1, 1});
    geom::TessVertex d = vtx({fd.vx[3][0], fd.vx[3][1], fd.vx[3][2]}, n, {0, 1});
    geom::TessMesh m;
    m.tris = {a, b, c, a, c, d};
    return m;
}

// Cached unit meshes, built on first use (pure CPU — no GL context needed). The
// cylinder/cone are centred on Z in [-0.5, 0.5] to match the old draw transforms.
const geom::TessMesh& cubeFace(int f)          { static geom::TessMesh m[6]; static bool init=false; if(!init){for(int i=0;i<6;++i)m[i]=buildCubeFaceMesh(i);init=true;} return m[f]; }
// All 6 faces concatenated into one mesh, for the common case where every face
// resolves the same paint (see Object::drawCube): one draw instead of six. A
// static built once, like cubeFace() above, so GpuMeshCache can also cache its
// vertex buffer across frames rather than re-uploading it every draw.
const geom::TessMesh& mergedCubeMesh() {
    static geom::TessMesh m = [] {
        geom::TessMesh merged;
        for (int f = 0; f < 6; ++f) {
            const geom::TessMesh& face = cubeFace(f);
            merged.tris.insert(merged.tris.end(), face.tris.begin(), face.tris.end());
        }
        return merged;
    }();
    return m;
}
const geom::TessMesh& sphereUnitMesh()         { static geom::TessMesh m = buildSphereMesh(0.5f, 16, 16); return m; }
const geom::TessMesh& cylinderSideMesh() {
    static geom::TessMesh m = [] {
        const auto placement = OntoMath::affineTranslation({0, 0, -0.5f});
        return placement ? transformedMesh(buildCylinderSideMesh(0.5f, 0.5f, 1.0f, 16, 4), *placement)
                         : buildCylinderSideMesh(0.5f, 0.5f, 1.0f, 16, 4);
    }();
    return m;
}
const geom::TessMesh& coneSideMesh() {
    static geom::TessMesh m = [] {
        const auto placement = OntoMath::affineTranslation({0, 0, -0.5f});
        return placement ? transformedMesh(buildCylinderSideMesh(0.5f, 0.0f, 1.0f, 16, 4), *placement)
                         : buildCylinderSideMesh(0.5f, 0.0f, 1.0f, 16, 4);
    }();
    return m;
}
// Bottom/base cap: at local z=-0.5, flipped to face -Z (as the old glRotatef 180 did).
const geom::TessMesh& capBottomMesh() {
    static geom::TessMesh m = [] {
        const auto translation = OntoMath::affineTranslation({0, 0, -0.5f});
        const auto rotation = OntoMath::affineAxisAngle({1, 0, 0}, M_PI);
        const auto placement = translation && rotation
            ? OntoMath::affineCompose(*translation, *rotation)
            : std::nullopt;
        return placement ? transformedMesh(buildDiskMesh(0.0f, 0.5f, 32, 1), *placement)
                         : buildDiskMesh(0.0f, 0.5f, 32, 1);
    }();
    return m;
}
// Top cap: at local z=+0.5, facing +Z.
const geom::TessMesh& capTopMesh() {
    static geom::TessMesh m = [] {
        const auto placement = OntoMath::affineTranslation({0, 0, 0.5f});
        return placement ? transformedMesh(buildDiskMesh(0.0f, 0.5f, 32, 1), *placement)
                         : buildDiskMesh(0.0f, 0.5f, 32, 1);
    }();
    return m;
}

} // namespace

void Object::drawCube() const {
    // Each face CAN carry its own painted texture, so the general path is six
    // separate drawMesh calls — like drawComplexModel's patches. But the common
    // case is an unpainted cube or a cube with identical face paint, where every
    // face resolves the exact same RenderMaterial and texture handle, and six draws
    // for one uniform box is pure driver overhead. Decided fresh every draw, from
    // the resolved albedo.
    auto mat = materials.resolveOrDefault(_materialId);
    if (!mat) return;
    mat->syncAllFaceTextures();

    auto getFaceAlbedo = [&](size_t face) -> FaceAlbedo {
        if (face >= mat->faceTextures.size()) return {};
        const FaceTexture& ft = mat->faceTextures[face];
        const size_t expected = static_cast<size_t>(ft.width) * ft.height * 4;
        if (ft.width <= 0 || ft.height <= 0 || ft.pixels.size() != expected) return {};
        if (ft.id == 0 && !ft.pixels.empty()) ft.uploadToGPU();
        return {ft.id, ft.pixels.data(), ft.width, ft.height};
    };

    const FaceAlbedo first = getFaceAlbedo(0);
    bool allFacesSame = true;
    for (int f = 1; f < 6 && allFacesSame; ++f) {
        const FaceAlbedo fa = getFaceAlbedo(f);
        allFacesSame = (fa.handle == first.handle &&
                        fa.width == first.width &&
                        fa.height == first.height &&
                        (first.handle != 0 || fa.pixels == first.pixels));
    }
    if (allFacesSame) {
        currentRenderer().drawMesh(mergedCubeMesh(), resolveRenderMaterial(*mat, first));
        return;
    }
    RenderMaterial faceMaterial = resolveRenderMaterial(*mat, first);
    for (int f = 0; f < 6; ++f) {
        setFaceAlbedo(faceMaterial, getFaceAlbedo(f));
        currentRenderer().drawMesh(cubeFace(f), faceMaterial);
    }
}


// Render a triangle-soup tessellation in immediate mode (legacy GL path).
// The four topology draw paths now go through the Renderer boundary
// (OPENGL_MIGRATION_PLAN.md, Milestone 2): resolve this object's Material being
// into a RenderMaterial (stamped with the per-face albedo texture) and hand the
// cached mesh to currentRenderer().drawMesh. No raw GL here anymore — the backend
// (OpenGLRenderer today, WebGpuRenderer at M5) owns it. faceTextures is the paint;
// the material is the tint + light response; drawMesh composes them.

// One face's albedo, in both the handle and CPU-pixel forms — see FaceAlbedo.
// Empty when this object has no paint for that face, which leaves the surface
// showing its material baseColor alone.
#include "ConstructedBeing/Material/MaterialManager.hpp"
extern MaterialManager materials;

FaceAlbedo Object::faceAlbedo(size_t face) const {
    auto mat = materials.resolveOrDefault(_materialId);
    if (!mat || face >= mat->faceTextures.size()) return {};
    const FaceTexture& ft = mat->faceTextures[face];
    // A backend uploading from `pixels` trusts `width` and `height` to describe it. If the two
    // ever disagree it would read past the end of the buffer, so treat a mismatch
    // as "no paint" rather than handing out an overrun.
    const size_t expected = static_cast<size_t>(ft.width) * ft.height * 4;
    if (ft.width <= 0 || ft.height <= 0 || ft.pixels.size() != expected) return {};
    // Loaded paint restores CPU pixels; the GPU handle is 0 until something
    // uploads. First draw after a load is that something. uploadToGPU is
    // const (the handle is mutable); the paint itself does not change.
    if (ft.id == 0 && !ft.pixels.empty()) ft.uploadToGPU();
    return {ft.id, ft.pixels.data(), ft.width, ft.height};
}

// ---------------------------------------------------------------------------
// Paint: copy-on-write over the shared Material beings. See the note on
// Object::ownMaterial in Object.hpp for why this is not simply "paint the
// material you reference".
// ---------------------------------------------------------------------------
#include "ConstructedBeing/Material/PaintToolSurface.hpp"

std::shared_ptr<Material> Object::ownMaterial() {
    const std::string ownName = getIdentifier();
    const std::string ownId   = "material." + ownName;
    if (_materialId == ownId) {
        if (auto mine = materials.get(ownId)) return mine;
    }

    // Carry over the appearance of whatever was being shared, so the first
    // stroke changes the paint and nothing else: an object painted while it
    // wore material.clay stays clay-coloured under the new paint.
    auto shared = materials.resolveOrDefault(_materialId);
    auto mine = materials.create(ownName);
    if (shared && shared.get() != mine.get()) {
        mine->baseColor    = shared->baseColor;
        mine->opacity      = shared->opacity;
        mine->shininess    = shared->shininess;
        mine->specular     = shared->specular;
        mine->ambient      = shared->ambient;
        mine->diffuse      = shared->diffuse;

        // Person-authored Material properties are appearance truth too. Copy
        // their top-level PropertyValue bindings with the same semantics as
        // Singular's ordinary copy: value types diverge naturally; explicitly
        // shared container/field identities remain shared until an author
        // rebinds them. A paint stroke must never leave responseExpr pointing
        // at a property that existed only on the shared ancestor.
        for (const auto& [id, value] : shared->dynamicProperties()) {
            mine->setDynamicProperty(id, value);
        }

        // Authored appearance mathematics is Material truth too. Copy-on-write
        // must preserve it when paint causes an Object to diverge from a shared
        // Material, but the new Material must own an independent AST so future
        // Law/property edits cannot mutate the shared being through pointer aliasing.
        if (shared->colorExpr) {
            mine->colorExpr = std::make_shared<OntoMath::Piecewise>(
                OntoMath::Piecewise::fromJson(shared->colorExpr->toJson()));
            mine->bumpRevision();
        }
        if (shared->responseExpr) {
            mine->responseExpr = std::make_shared<OntoMath::Piecewise>(
                OntoMath::Piecewise::fromJson(shared->responseExpr->toJson()));
            mine->bumpResponseRevision();
        }
        if (shared->environmentResponseExpr) {
            mine->environmentResponseExpr = std::make_shared<OntoMath::Piecewise>(
                OntoMath::Piecewise::fromJson(shared->environmentResponseExpr->toJson()));
            mine->bumpEnvironmentResponseRevision();
        }

        mine->faceTextures = shared->faceTextures;
        // The copies are this material's own paint now; a texture handle
        // belongs to the buffer the backend uploaded, so let each re-upload
        // rather than two materials sharing one handle.
        for (FaceTexture& ft : mine->faceTextures) ft.id = 0;
    }
    _materialId = ownId;
    return mine;
}

void Object::initFaceTextures() {
    auto mine = ownMaterial();
    if (!mine) return;
    const int faces = getFaces() > 0 ? getFaces() : 1;
    mine->initFaceTextures(faces);
}

int Object::getTextureResolution() const {
    auto mat = materials.resolveOrDefault(_materialId);
    if (mat) return mat->getTextureResolution();
    return 64;
}

void Object::setTextureResolution(const int& res) {
    if (res <= 0 || res > 4096) return;
    if (auto curMat = materials.resolveOrDefault(_materialId)) {
        const int expectedFaces = getFaces() > 0 ? getFaces() : 1;
        if (static_cast<int>(curMat->faceTextures.size()) == expectedFaces &&
            curMat->getTextureResolution() == res) {
            const size_t expectedBytes = static_cast<size_t>(res) * res * 4;
            bool allMatch = true;
            for (const auto& ft : curMat->faceTextures) {
                if (ft.width != res || ft.height != res || ft.pixels.size() != expectedBytes) {
                    allMatch = false;
                    break;
                }
            }
            if (allMatch) return;
        }
    }
    auto mine = ownMaterial();
    if (!mine) return;
    const int faces = getFaces() > 0 ? getFaces() : 1;
    if (mine->faceTextures.empty()) {
        mine->initFaceTextures(faces, res, res);
    } else {
        mine->setTextureResolution(res);
    }
}

void Object::setFaceColor(int faceIndex, float r, float g, float b) {
    if (faceIndex >= 0 && faceIndex < 6) {
        faceColors[faceIndex][0] = r;
        faceColors[faceIndex][1] = g;
        faceColors[faceIndex][2] = b;
    }
    auto mine = ownMaterial();
    if (!mine) return;
    // A face can only be painted once there is paint to put it on. The
    // textures follow the geometry's face count, so seeding them here is what
    // keeps a shape change from leaving stale faces behind.
    const int faces = getFaces() > 0 ? getFaces() : 1;
    if (static_cast<int>(mine->faceTextures.size()) != faces) {
        mine->initFaceTextures(faces);
    }
    PaintToolSurface(*mine).fillFaceColor(faceIndex, r, g, b);
}

namespace {
struct PixelAddress {
    int face = -1;
    int x = -1;
    int y = -1;
};

bool parsePixelAddress(const std::string& name, PixelAddress& out) {
    std::vector<std::string> fields;
    std::size_t begin = 0;
    while (begin <= name.size()) {
        const std::size_t end = name.find('.', begin);
        fields.push_back(name.substr(begin, end == std::string::npos ? end : end - begin));
        if (end == std::string::npos) break;
        begin = end + 1;
    }
    if (fields.size() != 5 || fields[0] != "surface" || fields[1] != "pixel") return false;
    try {
        const auto parseWholeInt = [](const std::string& field) {
            std::size_t consumed = 0;
            const int value = std::stoi(field, &consumed);
            if (consumed != field.size()) throw std::invalid_argument("trailing characters");
            return value;
        };
        out.face = parseWholeInt(fields[2]);
        out.x = parseWholeInt(fields[3]);
        out.y = parseWholeInt(fields[4]);
    } catch (...) {
        return false;
    }
    return out.face >= 0 && out.x >= 0 && out.y >= 0;
}

glm::vec3 readTexel(const FaceTexture& ft, int x, int y) {
    const std::size_t offset = static_cast<std::size_t>(y * ft.width + x) * 4;
    return glm::vec3(ft.pixels[offset], ft.pixels[offset + 1], ft.pixels[offset + 2]) /
           255.0f;
}

constexpr const char* kSelectionPrefix = "surface.selection.";

bool selectionDefinition(const Object& object, const std::string& propertyName,
                         int& face, OntoMath::Piecewise& selector) {
    const auto id = Earthcall::StringInterner::intern(
        std::string(kSelectionPrefix) + propertyName);
    const auto found = object.dynamicProperties().find(id);
    if (found == object.dynamicProperties().end()) return false;
    const auto* encoded = std::get_if<std::string>(&found->second);
    if (!encoded) return false;
    try {
        const nlohmann::json definition = nlohmann::json::parse(*encoded);
        face = definition.value("face", -1);
        if (face < 0 || !definition.contains("selector")) return false;
        selector = OntoMath::Piecewise::fromJson(definition["selector"]);
        return true;
    } catch (...) {
        return false;
    }
}

bool selectorIncludes(const OntoMath::Piecewise& selector, float u, float v,
                      const Object& subject) {
    const std::map<std::string, PropertyValue> vars{
        {"u", PropertyValue(static_cast<double>(u))},
        {"v", PropertyValue(static_cast<double>(v))},
    };
    return selector.evaluate(vars, &subject).has_value();
}

std::vector<glm::ivec2> selectedTexels(const FaceTexture& ft,
                                       const OntoMath::Piecewise& selector,
                                       const Object& subject) {
    std::vector<glm::ivec2> selected;
    for (int y = 0; y < ft.height; ++y) {
        for (int x = 0; x < ft.width; ++x) {
            const float u = (static_cast<float>(x) + 0.5f) / ft.width;
            const float v = (static_cast<float>(y) + 0.5f) / ft.height;
            if (selectorIncludes(selector, u, v, subject)) selected.emplace_back(x, y);
        }
    }
    return selected;
}
} // namespace

bool Object::writeSurfacePixel(int faceIndex, const glm::vec2& uv,
                               const glm::vec3& color) {
    const int faces = getFaces() > 0 ? getFaces() : 1;
    if (faceIndex < 0 || faceIndex >= faces || !std::isfinite(uv.x) ||
        !std::isfinite(uv.y) || uv.x < 0.0f || uv.x > 1.0f || uv.y < 0.0f ||
        uv.y > 1.0f || !std::isfinite(color.r) || !std::isfinite(color.g) ||
        !std::isfinite(color.b)) {
        endSurfaceStroke();
        return false;
    }
    auto mine = ownMaterial();
    if (!mine) return false;
    if (static_cast<int>(mine->faceTextures.size()) != faces) {
        mine->initFaceTextures(faces);
    }
    FaceTexture& ft = mine->faceTextures[static_cast<std::size_t>(faceIndex)];

    int brushRadius = 1;
    Property* bProp = findProperty("brushRadius");
    if (!bProp) bProp = findProperty("brushSize");
    if (bProp) {
        const auto& v = bProp->value();
        if (std::holds_alternative<double>(v)) {
            brushRadius = std::max(1, static_cast<int>(std::floor(std::get<double>(v))));
        } else if (std::holds_alternative<float>(v)) {
            brushRadius = std::max(1, static_cast<int>(std::floor(std::get<float>(v))));
        } else if (std::holds_alternative<int>(v)) {
            brushRadius = std::max(1, std::get<int>(v));
        }
    }

    bool ok = false;
    if (_lastStrokeFace == faceIndex && _lastStrokeUV.x >= 0.0f && _lastStrokeUV.y >= 0.0f) {
        ok = ft.writeLine(_lastStrokeUV, uv, color, brushRadius);
    } else {
        ok = ft.writePixelWithRadius(uv, color, brushRadius);
    }
    _lastStrokeFace = faceIndex;
    _lastStrokeUV = uv;

    if (!ok) return false;

    // An elevated sample/set is an ordinary Property: a direct Screen act
    // touching it wakes the same change feed as a PropertyPath write.
    const int px = std::min(ft.width - 1, static_cast<int>(std::floor(uv.x * ft.width)));
    const int py = std::min(ft.height - 1, static_cast<int>(std::floor(uv.y * ft.height)));
    for (const auto& entry : dynamicProperties()) {
        const std::string name = Earthcall::StringInterner::resolve(entry.first);
        PixelAddress pixel;
        if (parsePixelAddress(name, pixel)) {
            if (pixel.face == faceIndex && pixel.x == px && pixel.y == py) {
                notifyPropertyChanged(this, name);
            }
            continue;
        }
        int selectionFace = -1;
        OntoMath::Piecewise selector;
        if (selectionDefinition(*this, name, selectionFace, selector) &&
            selectionFace == faceIndex && selectorIncludes(selector, uv.x, uv.y, *this)) {
            notifyPropertyChanged(this, name);
        }
    }
    return true;
}

bool Object::elevateSurfaceRegionProperty(const std::string& propertyName,
                                          int faceIndex,
                                          const OntoMath::Piecewise& selector,
                                          std::string& reason) {
    PixelAddress reservedPixel;
    if (propertyName.empty() || propertyName.rfind(kSelectionPrefix, 0) == 0 ||
        parsePixelAddress(propertyName, reservedPixel)) {
        reason = "property name is empty or reserved for exact pixels/selection definitions";
        return false;
    }
    if (selector.pieces.empty()) {
        reason = "OntoMath selector has no defined pieces";
        return false;
    }
    const int faces = getFaces() > 0 ? getFaces() : 1;
    if (faceIndex < 0 || faceIndex >= faces) {
        reason = "selected face is outside the Object's surface";
        return false;
    }
    if (Property* existing = findProperty(propertyName);
        existing && !hasDynamicProperty(propertyName)) {
        reason = "would shadow first-mover property '" + propertyName + "'";
        return false;
    }

    auto mine = ownMaterial();
    if (!mine) {
        reason = "Object could not own a paint Material";
        return false;
    }
    if (static_cast<int>(mine->faceTextures.size()) != faces) mine->initFaceTextures(faces);
    const FaceTexture& ft = mine->faceTextures[static_cast<std::size_t>(faceIndex)];
    const auto selected = selectedTexels(ft, selector, *this);
    _regionCache[propertyName] = selected;
    auto colors = std::make_shared<PropertyList>();
    colors->elements.reserve(selected.size());
    for (const glm::ivec2& xy : selected) {
        colors->elements.emplace_back(readTexel(ft, xy.x, xy.y));
    }

    const nlohmann::json definition{{"face", faceIndex},
                                    {"selector", selector.toJson()}};
    if (!setDynamicProperty(std::string(kSelectionPrefix) + propertyName,
                            PropertyValue(definition.dump())) ||
        !setDynamicProperty(propertyName, PropertyValue(colors))) {
        reason = "surface selection could not be installed as a Property";
        return false;
    }
    return true;
}

bool Object::recognizesAuthoredPropertyProjection(Earthcall::StringId id) const {
    const std::string name = Earthcall::StringInterner::resolve(id);
    PixelAddress pixel;
    if (parsePixelAddress(name, pixel)) return true;
    int face = -1;
    OntoMath::Piecewise selector;
    return selectionDefinition(*this, name, face, selector);
}


bool Object::readAuthoredPropertyProjection(Earthcall::StringId id,
                                            PropertyValue& out) const {
    const std::string name = Earthcall::StringInterner::resolve(id);
    PixelAddress pixel;
    int face = -1;
    OntoMath::Piecewise selector;
    const bool single = parsePixelAddress(name, pixel);
    if (single) face = pixel.face;
    else if (!selectionDefinition(*this, name, face, selector)) return false;
    auto mat = materials.resolveOrDefault(_materialId);
    if (!mat || face < 0 || face >= static_cast<int>(mat->faceTextures.size())) return false;
    const FaceTexture& ft = mat->faceTextures[static_cast<std::size_t>(face)];
    
    auto dict = std::make_shared<PropertyDict>();
    dict->elements["_type"] = PropertyValue(std::string("projection"));
    dict->elements["target"] = PropertyValue(name);
    dict->elements["revision"] = PropertyValue(static_cast<double>(ft.revision));
    out = PropertyValue(std::move(dict));
    return true;
}

bool Object::readAuthoredPropertyProjectionColors(Earthcall::StringId id,
                                            PropertyValue& out) const {
    const std::string name = Earthcall::StringInterner::resolve(id);
    PixelAddress pixel;
    int face = -1;
    OntoMath::Piecewise selector;
    const bool single = parsePixelAddress(name, pixel);
    if (single) face = pixel.face;
    else if (!selectionDefinition(*this, name, face, selector)) return false;
    auto mat = materials.resolveOrDefault(_materialId);
    if (!mat || face < 0 || face >= static_cast<int>(mat->faceTextures.size())) return false;
    const FaceTexture& ft = mat->faceTextures[static_cast<std::size_t>(face)];
    const std::size_t expected = static_cast<std::size_t>(ft.width) * ft.height * 4;
    if (ft.width <= 0 || ft.height <= 0 || ft.pixels.size() != expected) return false;
    if (single) {
        if (pixel.x >= ft.width || pixel.y >= ft.height) return false;
        out = PropertyValue(readTexel(ft, pixel.x, pixel.y));
        return true;
    }
    std::vector<glm::ivec2> selected;
    auto it = _regionCache.find(name);
    if (it != _regionCache.end()) {
        selected = it->second;
    } else {
        selected = selectedTexels(ft, selector, *this);
        _regionCache[name] = selected;
    }
    auto list = std::make_shared<PropertyList>();
    list->elements.reserve(selected.size());
    for (const glm::ivec2& xy : selected) {
        list->elements.emplace_back(readTexel(ft, xy.x, xy.y));
    }
    out = PropertyValue(std::move(list));
    return true;
}

bool Object::writeAuthoredPropertyProjection(Earthcall::StringId id,
                                             const PropertyValue& value) {
    const std::string name = Earthcall::StringInterner::resolve(id);
    PixelAddress pixel;
    int face = -1;
    OntoMath::Piecewise selector;
    const bool single = parsePixelAddress(name, pixel);
    if (single) face = pixel.face;
    else if (!selectionDefinition(*this, name, face, selector)) return false;
    auto mine = ownMaterial();
    if (!mine) return false;
    const int faces = getFaces() > 0 ? getFaces() : 1;
    if (face < 0 || face >= faces) return false;
    if (static_cast<int>(mine->faceTextures.size()) != faces) {
        int w = 0, h = 0;
        if (!mine->faceTextures.empty()) {
            w = mine->faceTextures[0].width;
            h = mine->faceTextures[0].height;
        }
        mine->initFaceTextures(faces, w, h);
    }
    FaceTexture& ft = mine->faceTextures[static_cast<std::size_t>(face)];
    std::vector<glm::ivec2> selected;
    if (single) {
        if (pixel.x >= ft.width || pixel.y >= ft.height) return false;
        selected.emplace_back(pixel.x, pixel.y);
    } else {
        auto it = _regionCache.find(name);
        if (it != _regionCache.end()) {
            selected = it->second;
        } else {
            selected = selectedTexels(ft, selector, *this);
            _regionCache[name] = selected;
        }
    }

    std::vector<glm::vec3> colors;
    if (const auto* one = std::get_if<glm::vec3>(&value)) {
        colors.assign(selected.size(), *one);
    } else if (const auto* list = std::get_if<std::shared_ptr<PropertyList>>(&value);
               list && *list) {
        for (const PropertyValue& item : (*list)->elements) {
            const auto* color = std::get_if<glm::vec3>(&item);
            if (!color) return false;
            colors.push_back(*color);
        }
    } else {
        return false;
    }
    if (colors.size() != selected.size()) return false;
    return ft.writeSamples(selected, colors);
}

void Object::rebuildRenderSdfCaches() const {
    if (!_renderSdfCachesDirty) return;

    _smoothRenderSdf.reset();
    _complexRenderSdf.reset();
    _complexPatchRenderSdfs.clear();

    if (_hasSmooth) {
        _smoothRenderSdf = geom::sdfFromSmooth(smoothData);
    } else if (_hasComplex) {
        geom::SdfNode whole;
        if (geom::sdfFromComplex(complexData, whole)) {
            _complexRenderSdf = std::move(whole);
        } else {
            _complexPatchRenderSdfs.resize(complexData.patches.size());
            for (size_t i = 0; i < complexData.patches.size(); ++i) {
                const auto& patch = complexData.patches[i];
                if (patch.type == geom::SurfacePatch::Type::Smooth) {
                    _complexPatchRenderSdfs[i] = geom::sdfFromSmooth(patch.smooth);
                }
            }
        }
    }

    _renderSdfCachesDirty = false;
}

void Object::drawSmoothModel() const {
    Renderer& r = currentRenderer();
    const RenderMaterial mat = resolveRenderMaterial(_materialId, faceAlbedo(0));
    // Identity is the quadric / parametric surface. The cached mesh is a
    // drawing approximation for backends that cannot march it. Routing
    // OpenGL through drawImplicit would re-tessellate every frame.
    // RenderMode::Mesh opts a Law OUT of the exact analytic path even where
    // the backend supports it — trading exactness for the instanced draw
    // path only tessellated meshes get.
    bool analytic = (_renderMode == RenderMode::Analytic);
    if (_renderMode == RenderMode::Auto) {
        // Auto follows the active backend's exact-implicit capability even in
        // headless/native contexts where no LawManager exists. When a
        // ScreenChannel is present its readable capability property may
        // override that substrate default, but the channel's absence is not a
        // reason to silently demote WebGPU to a tessellated approximation.
        analytic = r.rendersImplicitExactly();
        if (auto* laws = LawManager::live()) {
            if (auto* sc = Singularity::Screen::ScreenChannel::find(*laws)) {
                PropertyValue v;
                if (sc->getDynamicProperty("rendersImplicitExactly", v)) {
                    if (const bool* b = std::get_if<bool>(&v)) analytic = *b;
                }
            }
        }
    }
    
    if (analytic) {
        rebuildRenderSdfCaches();
        const float extent = std::max(std::max(std::abs(smoothData.axes.x),
                                               std::abs(smoothData.axes.y)),
                                      std::abs(smoothData.axes.z)) + 0.25f;
        if (_smoothRenderSdf) {
            r.drawImplicit(*_smoothRenderSdf, glm::vec3(std::max(extent, 0.6f)), mat, nullptr,
                           getMemoId(), getSdfStructureRevision(), nullptr,
                           getSdfParameterRevision());
        }
        return;
    }
    if (_smoothMesh) r.drawMesh(*_smoothMesh, mat);
}

void Object::drawComplexModel() const {
    Renderer& r = currentRenderer();
    // A capped cylinder / cone IS the round quadric plus planar caps.
    // The UV side mesh and N-gon disks are a drawing cache. Backends that
    // can march an SDF draw the primitive instead, same door as spheres.
    // RenderMode::Mesh opts out of that, same reasoning as drawSmoothModel.
    bool analytic = (_renderMode == RenderMode::Analytic);
    if (_renderMode == RenderMode::Auto) {
        // Auto follows the active backend's exact-implicit capability even in
        // headless/native contexts where no LawManager exists. When a
        // ScreenChannel is present its readable capability property may
        // override that substrate default, but the channel's absence is not a
        // reason to silently demote WebGPU to a tessellated approximation.
        analytic = r.rendersImplicitExactly();
        if (auto* laws = LawManager::live()) {
            if (auto* sc = Singularity::Screen::ScreenChannel::find(*laws)) {
                PropertyValue v;
                if (sc->getDynamicProperty("rendersImplicitExactly", v)) {
                    if (const bool* b = std::get_if<bool>(&v)) analytic = *b;
                }
            }
        }
    }
    if (analytic) {
        rebuildRenderSdfCaches();
        if (_complexRenderSdf) {
            float rExt = std::max(_shapeParams.r, _shapeParams.halfH);
            if (_shapeKind == ShapeKind::RoundedBox) {
                rExt = 0.5f + _shapeParams.fillet;
            }
            rExt += 0.25f;
            r.drawImplicit(*_complexRenderSdf, glm::vec3(std::max(rExt, 0.6f)),
                           resolveRenderMaterial(_materialId, faceAlbedo(0)), nullptr,
                           getMemoId(), getSdfStructureRevision(), nullptr,
                           getSdfParameterRevision());
            return;
        }
        if (complexData.patches.empty()) return;
        RenderMaterial mat = resolveRenderMaterial(_materialId, {});
        for (size_t i = 0; i < complexData.patches.size(); ++i) {
            const auto& patch = complexData.patches[i];
            setFaceAlbedo(mat, faceAlbedo(static_cast<int>(i)));
            if (patch.type == geom::SurfacePatch::Type::Smooth) {
                const float extent = std::max(std::abs(patch.smooth.axes.x),
                    std::max(std::abs(patch.smooth.zTrim.x), std::abs(patch.smooth.zTrim.y))) + 0.25f;
                if (i < _complexPatchRenderSdfs.size() && _complexPatchRenderSdfs[i]) {
                    r.drawImplicit(*_complexPatchRenderSdfs[i],
                                   glm::vec3(std::max(extent, 0.6f)), mat, nullptr,
                                   getMemoId(static_cast<int>(i) + 1), getSdfStructureRevision(), nullptr,
                                   getSdfParameterRevision());
                }
            } else if (i < _complexMeshes.size()) {
                r.drawMesh(_complexMeshes[i], mat);
            }
        }
        return;
    }
    // Each patch is a real face, drawn with its own face texture so the round side
    // and the flat caps can be painted independently.
    if (_complexMeshes.empty()) return;
    RenderMaterial patchMaterial = resolveRenderMaterial(_materialId, {});
    for (size_t i = 0; i < _complexMeshes.size(); ++i) {
        setFaceAlbedo(patchMaterial, faceAlbedo(static_cast<int>(i)));
        r.drawMesh(_complexMeshes[i], patchMaterial);
    }
}

void Object::drawFieldModel() const {
    Renderer& r = currentRenderer();
    const RenderMaterial mat = resolveRenderMaterial(_materialId, faceAlbedo(0));

    // A field IS its distance function; the mesh is only ever an approximation of
    // it at some resolution. Where the backend can evaluate the function directly
    // (WebGPU raymarches it), hand over the function and skip the mesh entirely —
    // no tessellation seams, and the surface is exact at any zoom. Backends that
    // cannot fall back to the cached mesh, which is why this asks rather than
    // always calling drawImplicit.
    bool analytic = (_renderMode == RenderMode::Analytic);
    if (_renderMode == RenderMode::Auto) {
        // Auto follows the active backend's exact-implicit capability even in
        // headless/native contexts where no LawManager exists. When a
        // ScreenChannel is present its readable capability property may
        // override that substrate default, but the channel's absence is not a
        // reason to silently demote WebGPU to a tessellated approximation.
        analytic = r.rendersImplicitExactly();
        if (auto* laws = LawManager::live()) {
            if (auto* sc = Singularity::Screen::ScreenChannel::find(*laws)) {
                PropertyValue v;
                if (sc->getDynamicProperty("rendersImplicitExactly", v)) {
                    if (const bool* b = std::get_if<bool>(&v)) analytic = *b;
                }
            }
        }
    }
    if (analytic) {
        // HeightGrid is derived acceleration data, not field identity. Demand-
        // build it only when the active backend can actually consume it; while
        // WebGPU's grazing-root DDA hand-off is quarantined, constructing the
        // grid here would have no downstream reader.
        const geom::HeightGrid* hg = nullptr;
        if (r.usesHeightGridDda()) {
            const geom::HeightGrid& cached = getHeightGrid();
            if (cached.dimX > 0) hg = &cached;
        }
        r.drawImplicit(getFieldData(), getFieldExtent(), mat, nullptr,
                       getMemoId(), getSdfStructureRevision(), hg,
                       getSdfParameterRevision());
        return;
    }
    rebuildFieldMesh();
    r.drawMesh(_fieldMesh, mat);
}

void Object::drawPatchModel() const {
    // A Bezier patch is an OPEN surface, not a closed volume — its back is visible.
    // doubleSided tells the renderer to light both faces (GL two-sided model today,
    // cull-none in WebGPU), so the underside isn't dark.
    RenderMaterial mat = resolveRenderMaterial(_materialId, faceAlbedo(0));
    mat.doubleSided = true;
    currentRenderer().drawMesh(_patchMesh, mat);
}

void Object::drawObject() const {
    // Identity is topology (quadric / complex / field / patch). The 16-slice
    // glu sphere/cylinder/cone meshes are a render cache of last resort for
    // objects that lost _hasSmooth — they must not BE the sphere. Rebuild
    // the named kind instead of drawing that tessellation.
    if (!_hasField && !_hasComplex && !_hasSmooth && !_hasPatch) {
        switch (_shapeKind) {
            case ShapeKind::Sphere:
            case ShapeKind::Ellipsoid:
            case ShapeKind::Ovoid:
            case ShapeKind::Paraboloid:
            case ShapeKind::Torus:
            case ShapeKind::Cylinder:
            case ShapeKind::Cone:
            case ShapeKind::RoundedBox:
                const_cast<Object*>(this)->setShape(_shapeKind, _shapeParams);
                break;
            default:
                break;
        }
    }
    if (_hasField)   { drawFieldModel();   return; }
    if (_hasComplex) { drawComplexModel(); return; }
    if (_hasSmooth)  { drawSmoothModel();  return; }
    if (_hasPatch)   { drawPatchModel();   return; }
    switch (_shapeKind) {
        case ShapeKind::Cube:
            drawCube();
            break;
        case ShapeKind::Polyhedron:
            drawPolyhedron();
            break;
        default:
            break;
    }
}

// Render a glowing outline around the object's collision zone using multiple scaled passes
void Object::drawHighlightOutline() const {
    using Rendering::HighlightSystem;
    bool sel = HighlightSystem::isSelected(this);
    bool cand = HighlightSystem::isLawCandidate(this);
    if (!sel && !cand) return;

    // Choose color: yellow for selection, red for law-candidate
    glm::vec3 color = sel ? glm::vec3(1.0f, 0.9f, 0.2f) : glm::vec3(1.0f, 0.2f, 0.2f);

    // Trace the ACTUAL shape (local space — the model transform is already applied
    // by the caller), not an AABB. Flat-faced shapes get a crisp edge wireframe;
    // curved / field shapes get a translucent additive glow shell hugging them.
    // Two passes each: the outer pass is fainter and wider/larger for a soft glow.
    // All GL now lives in the renderer's drawLines/drawOverlay; here we only decide
    // the shape, colour, and pass falloff.
    Renderer& r = currentRenderer();
    auto wire = [&](const std::vector<std::pair<glm::vec3, glm::vec3>>& edges) {
        for (int p = 0; p < 2; ++p)
            r.drawLines(edges, glm::vec4(color, 0.65f - 0.3f * p), 2.0f + 2.5f * p, Blend::Alpha);
    };
    auto shell = [&](const geom::TessMesh& m) {
        for (int p = 0; p < 2; ++p)
            r.drawOverlay(m, glm::vec4(color, 0.16f - 0.06f * p), 1.0f + 0.02f * (p + 1), true);
    };

    if (_shapeKind == ShapeKind::Polyhedron && !polyhedronData.vertices.empty()) {
        std::vector<std::pair<glm::vec3, glm::vec3>> edges;
        for (const auto& face : polyhedronData.faces)
            for (size_t k = 0; k < face.size(); ++k)
                edges.emplace_back(polyhedronData.vertices[face[k]],
                                   polyhedronData.vertices[face[(k + 1) % face.size()]]);
        wire(edges);
    } else if (_hasField) {
        rebuildFieldMesh();
        shell(_fieldMesh);
    } else if (_hasSmooth) {
        if (_smoothMesh) shell(*_smoothMesh);
    } else if (_hasPatch) {
        shell(_patchMesh);
    } else if (_hasComplex) {
        // Additive blending sums the same triangles regardless of grouping, so
        // shelling per patch matches the old single merged mesh.
        for (const auto& pm : _complexMeshes) shell(pm);
    } else {
        // Legacy unit cube wireframe.
        const float h = 0.5f;
        glm::vec3 v[8] = {
            {-h,-h,-h},{ h,-h,-h},{ h, h,-h},{-h, h,-h},
            {-h,-h, h},{ h,-h, h},{ h, h, h},{-h, h, h}
        };
        std::vector<std::pair<glm::vec3, glm::vec3>> edges = {
            {v[0],v[1]},{v[1],v[2]},{v[2],v[3]},{v[3],v[0]},
            {v[4],v[5]},{v[5],v[6]},{v[6],v[7]},{v[7],v[4]},
            {v[0],v[4]},{v[1],v[5]},{v[2],v[6]},{v[3],v[7]}
        };
        wire(edges);
    }
}

// Build one TessMesh per polyhedron face (centroid fan, Newell normal, per-face
// projected UVs — identical to what drawPolyhedron used to emit immediately).
// Cached: rebuilt only when polyhedronData changes (drawPolyhedron sets the dirty
// flag), never per frame — the same invariant the topology caches hold.
void Object::rebuildPolyhedronMeshes() const {
    _polyhedronDirty = false;
    _polyhedronFaceMeshes.clear();
    if (polyhedronData.vertices.empty() || polyhedronData.faces.empty()) return;

    for (const auto& face : polyhedronData.faces) {
        geom::TessMesh mesh;
        if (face.size() < 3) { _polyhedronFaceMeshes.push_back(std::move(mesh)); continue; }

        glm::vec3 v0 = polyhedronData.vertices[face[0]];
        glm::vec3 normal = PolyhedronData::computeNewellNormal(polyhedronData.vertices, face);
        glm::vec3 tangent = glm::normalize(glm::cross(fabs(normal.y) < 0.99f ? glm::vec3(0,1,0) : glm::vec3(1,0,0), normal));
        glm::vec3 bitangent = glm::normalize(glm::cross(normal, tangent));

        float minU = 1e9f, maxU = -1e9f, minV = 1e9f, maxV = -1e9f;
        std::vector<glm::vec2> projected;
        projected.reserve(face.size());
        for (int idx : face) {
            const glm::vec3& v = polyhedronData.vertices[idx];
            float u = glm::dot(v - v0, tangent);
            float vv = glm::dot(v - v0, bitangent);
            projected.emplace_back(u, vv);
            minU = std::min(minU, u); maxU = std::max(maxU, u);
            minV = std::min(minV, vv); maxV = std::max(maxV, vv);
        }

        glm::vec3 centroid(0.0f);
        for (int idx : face) centroid += polyhedronData.vertices[idx];
        centroid /= static_cast<float>(face.size());
        float du = std::max(1e-6f, maxU - minU);
        float dv = std::max(1e-6f, maxV - minV);
        float cU = (glm::dot(centroid - v0, tangent) - minU) / du;
        float cV = (glm::dot(centroid - v0, bitangent) - minV) / dv;

        for (size_t i = 0; i < face.size(); ++i) {
            size_t i0 = i;
            size_t i1 = (i + 1) % face.size();
            int vi0 = face[i0];
            int vi1 = face[i1];
            if (vi0 < 0 || vi0 >= static_cast<int>(polyhedronData.vertices.size())) continue;
            if (vi1 < 0 || vi1 >= static_cast<int>(polyhedronData.vertices.size())) continue;
            const glm::vec3& p0 = polyhedronData.vertices[vi0];
            const glm::vec3& p1 = polyhedronData.vertices[vi1];
            float u0 = (projected[i0].x - minU) / du; float v0uv = (projected[i0].y - minV) / dv;
            float u1 = (projected[i1].x - minU) / du; float v1uv = (projected[i1].y - minV) / dv;

            mesh.tris.push_back(vtx(centroid, normal, {cU, cV}));
            mesh.tris.push_back(vtx(p0, normal, {u0, v0uv}));
            mesh.tris.push_back(vtx(p1, normal, {u1, v1uv}));
        }
        _polyhedronFaceMeshes.push_back(std::move(mesh));
    }
}

void Object::drawPolyhedron() const {
    if (_polyhedronDirty) rebuildPolyhedronMeshes();
    // Each face is a separate mesh so it binds its own painted texture, exactly
    // as the immediate-mode version did — now through the renderer boundary.
    if (_polyhedronFaceMeshes.empty()) return;
    RenderMaterial faceMaterial = resolveRenderMaterial(_materialId, {});
    for (size_t f = 0; f < _polyhedronFaceMeshes.size(); ++f) {
        setFaceAlbedo(faceMaterial, faceAlbedo(f));
        currentRenderer().drawMesh(_polyhedronFaceMeshes[f], faceMaterial);
    }
}

// ---------------------------------------------------------------------
// The 2D label.
//
// A control that cannot say what it is is not a control — it is a colored
// rectangle a Person has to guess at, which is what the Synthesis Studio
// shipped as (audit SYNTHESIS_STUDIO_AUDIT_2026-09-02 §A2): fifteen authored
// `controlLabel`s, none of which reached a pixel.
//
// The text is READ FROM THE BEING, never decided here. `label2D` first, then
// the control vocabulary's `controlLabel`, then `displayName` — the same
// authored property names law text already writes. A being with none of them
// draws no text at all; the renderer does not invent a caption out of an
// identifier.
// ---------------------------------------------------------------------
namespace {

std::string authoredLabel(const Singular& being) {
    for (const char* name : {"label2D", "controlLabel", "displayName"}) {
        PropertyValue v;
        if (being.getDynamicProperty(name, v) && std::holds_alternative<std::string>(v)) {
            const std::string& s = std::get<std::string>(v);
            if (!s.empty()) return s;
        }
    }
    return {};
}

// stb_easy_font's cell is 16 px tall at scale 1 and ~6 px per character wide.
constexpr float kGlyphCell = 16.0f;
constexpr float kGlyphAdvance = 6.0f;

// Black or white, whichever the fill can actually carry. Rec. 601 luma is
// close enough for a two-way choice and needs no color-space machinery.
glm::vec4 readableOn(const glm::vec4& fill) {
    const float luma = 0.299f * fill.r + 0.587f * fill.g + 0.114f * fill.b;
    return luma > 0.55f ? glm::vec4(0.06f, 0.07f, 0.09f, 1.0f)
                        : glm::vec4(0.97f, 0.97f, 0.95f, 1.0f);
}

// Draw `text` with its top-left at (x, y), scaled so the cell is `pixelHeight`
// tall. Returns the width it occupied, so a caller can centre by measuring.
float drawLabelText(const std::string& text, float x, float y,
                    float pixelHeight, const glm::vec4& color) {
    if (text.empty()) return 0.0f;
    char buf[24000];
    const int quads = stb_easy_font_print(0.0f, 0.0f, const_cast<char*>(text.c_str()),
                                          nullptr, buf, sizeof(buf));
    if (quads <= 0) return 0.0f;
    const float scale = pixelHeight / kGlyphCell;
    std::vector<glm::vec2> tris = draw::easyFontToTris(buf, quads);
    for (glm::vec2& p : tris) p = glm::vec2(x, y) + p * scale;
    currentRenderer().drawTris2D(tris, color);
    return static_cast<float>(text.size()) * kGlyphAdvance * scale;
}

} // namespace

void Object::draw2DObject(uint32_t screenW, uint32_t screenH) const {
    // Shape2D is a screen-space axis-aligned rectangle. It is drawn AFTER the
    // 3D pass, in a begin2D / end2D bracket, so depth testing is off and the
    // ortho is already (0,0) top-left to (screenW,screenH) bottom-right —
    // in WINDOW POINTS (Renderer::begin2D's contract), the same space
    // InteractionChannel picks in.
    //
    // Color comes from faceColors[0], matching the 3D convention so a law
    // that sets "color" paints both 3D and 2D objects with the same path.
    // Width/height come from ShapeParams::width2D / height2D, already
    // registered as shape.width2D and shape.height2D.
    (void)screenW; (void)screenH;
    const float x0 = _x2D;
    const float y0 = _y2D;
    const float x1 = x0 + _shapeParams.width2D;
    const float y1 = y0 + _shapeParams.height2D;
    const glm::vec4 color(faceColors[0][0], faceColors[0][1], faceColors[0][2], 1.0f);
    const std::string label = authoredLabel(*this);

    // Text2D is the label WITHOUT a plate behind it — a caption, a title, a
    // legend. It carries no fill and no border, and its color is faceColors[0]
    // directly rather than a contrast pick, because there is no ground here to
    // contrast against. `shape.height2D` sets the type size.
    if (_shapeKind == ShapeKind::Text2D) {
        const float size = _shapeParams.height2D > 0.0f ? _shapeParams.height2D : kGlyphCell;
        drawLabelText(label, x0, y0, size, color);
        return;
    }

    // A Shape2D is also the screen carrier for authored pixel content.  Once
    // its Material has a face texture, show those samples directly; until
    // then it remains the same inexpensive flat plate as before.
    const std::vector<glm::vec2> tris = {
        {x0, y0}, {x1, y0}, {x1, y1},
        {x0, y0}, {x1, y1}, {x0, y1},
    };
    const FaceAlbedo albedo = faceAlbedo(0);
    auto mat = materials.resolveOrDefault(_materialId);
    const glm::vec4 tint(mat ? mat->baseColor : glm::vec3(1.0f),
                         mat ? mat->opacity : 1.0f);
    if (albedo.pixels && albedo.width > 0 && albedo.height > 0) {
        currentRenderer().drawImage2D(
            albedo.pixels, static_cast<uint32_t>(albedo.width),
            static_cast<uint32_t>(albedo.height), glm::vec4(x0, y0, x1, y1), tint);
    } else {
        currentRenderer().drawTris2D(tris, color);
    }

    // Border: a 1px outline (darkened fill color for contrast).
    const glm::vec4 borderColor(color.r * 0.6f, color.g * 0.6f, color.b * 0.6f, 1.0f);
    const std::vector<glm::vec2> border = {
        {x0, y0}, {x1, y0},
        {x1, y0}, {x1, y1},
        {x1, y1}, {x0, y1},
        {x0, y1}, {x0, y0},
    };
    // Authored raster reconstructions need adjoining regions without invented
    // seams. Existing plates retain their border unless the author says otherwise.
    PropertyValue borderVisible;
    const bool showBorder = !getDynamicProperty("border.visible", borderVisible) ||
        !std::holds_alternative<bool>(borderVisible) || std::get<bool>(borderVisible);
    if (showBorder) currentRenderer().drawLines2D(border, borderColor, 1.0f);

    // …and the label centred on the plate, in whichever of black or white the
    // fill can carry. Type size is `label.size2D` when the being authored one,
    // otherwise a fraction of the plate's height, capped so a long label in a
    // short button still fits its box rather than spilling past the border.
    if (label.empty()) return;
    const float boxW = x1 - x0;
    const float boxH = y1 - y0;
    if (boxW <= 4.0f || boxH <= 4.0f) return;

    float size = 0.0f;
    PropertyValue authoredSize;
    double n = 0.0;
    if (getDynamicProperty("label.size2D", authoredSize) &&
        propertyValueToNumber(authoredSize, n) && n > 0.0) {
        size = static_cast<float>(n);
    } else {
        size = boxH * 0.5f;
    }
    const float widest = (boxW - 8.0f) / (static_cast<float>(label.size()) * kGlyphAdvance);
    size = std::min(size, widest * kGlyphCell);
    size = std::min(size, boxH - 6.0f);
    if (size < 5.0f) return;

    const float textW = static_cast<float>(label.size()) * kGlyphAdvance * (size / kGlyphCell);
    drawLabelText(label, x0 + (boxW - textW) * 0.5f, y0 + (boxH - size) * 0.5f,
                  size, readableOn(color));
}

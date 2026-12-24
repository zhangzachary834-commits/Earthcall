#include "Singularity/Screen/RenderMaterial.hpp"

#include "ConstructedBeing/Material/Material.hpp"
#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"

#include <algorithm>
#include <iterator>
#include <set>
#include <unordered_map>
#include <vector>

extern MaterialManager materials; // global Material beings (globals.cpp)

namespace {
using ResponseExpr = std::shared_ptr<OntoMath::Piecewise>;
using BoundPath = std::pair<std::string, PropertyPath>;

// Every surface resolves its Material every frame, so the PropertyPaths a response
// names are collected and parsed once per authored equation. Derived state: only the
// path list is retained, keyed by the same expression identity and revision that own
// the compiled program. Bound VALUES are never cached; they are read on every call.
// See docs/architecture/law/DERIVED_STATE_LEDGER.md.
struct BoundPathEntry {
    std::weak_ptr<OntoMath::Piecewise> direct, environment;
    uint32_t directRevision = 0, environmentRevision = 0;
    std::vector<BoundPath> paths; // sorted by path text
};

const std::vector<BoundPath>& boundPathsOf(const RenderMaterial& rm) {
    using Key = std::pair<const OntoMath::Piecewise*, const OntoMath::Piecewise*>;
    struct KeyHash {
        std::size_t operator()(const Key& k) const {
            const std::size_t a = std::hash<const void*>{}(k.first);
            return a ^ (std::hash<const void*>{}(k.second) + 0x9e3779b9u + (a << 6) + (a >> 2));
        }
    };
    static thread_local std::unordered_map<Key, BoundPathEntry, KeyHash> cache;
    static thread_local std::size_t pruneAt = 256;

    const Key key{rm.responseExpr.get(), rm.environmentResponseExpr.get()};
    auto it = cache.find(key);
    // lock() rather than the raw key alone: a freed equation's address can be reused.
    if (it != cache.end() &&
        it->second.direct.lock() == rm.responseExpr &&
        it->second.environment.lock() == rm.environmentResponseExpr &&
        it->second.directRevision == rm.responseRevision &&
        it->second.environmentRevision == rm.environmentResponseRevision) {
        return it->second.paths;
    }

    std::set<std::string> names;
    const auto collect = [&](const ResponseExpr& expr) {
        if (!expr) return;
        for (const auto& piece : expr->pieces) {
            if (piece.mathNode) piece.mathNode->collectPropertyBindings(names);
            if (piece.whereLEZero) piece.whereLEZero->collectPropertyBindings(names);
        }
    };
    collect(rm.responseExpr);
    collect(rm.environmentResponseExpr);

    if (it == cache.end() && cache.size() >= pruneAt) {
        for (auto e = cache.begin(); e != cache.end();) {
            const bool dead = (e->first.first && e->second.direct.expired()) ||
                              (e->first.second && e->second.environment.expired());
            e = dead ? cache.erase(e) : std::next(e);
        }
        pruneAt = std::max<std::size_t>(256, cache.size() * 2);
    }

    BoundPathEntry entry;
    entry.direct = rm.responseExpr;
    entry.environment = rm.environmentResponseExpr;
    entry.directRevision = rm.responseRevision;
    entry.environmentRevision = rm.environmentResponseRevision;
    for (const auto& name : names) entry.paths.emplace_back(name, PropertyPath::parse(name));
    return (cache[key] = std::move(entry)).paths;
}

// Exact value identity. The common GPU-bindable types are written as raw bytes; any
// other type keeps its canonical JSON text, which the compiler goes on to refuse.
void appendValueIdentity(std::string& out, const PropertyValue& value) {
    out += static_cast<char>('A' + value.index());
    const auto raw = [&](const auto& v) {
        out.append(reinterpret_cast<const char*>(&v), sizeof(v));
    };
    if (const auto* f = std::get_if<float>(&value)) return raw(*f);
    if (const auto* d = std::get_if<double>(&value)) return raw(*d);
    if (const auto* i = std::get_if<int>(&value)) return raw(*i);
    if (const auto* v = std::get_if<glm::vec3>(&value)) return raw(*v);
    try {
        const std::string encoded = propertyValueToJson(value).dump();
        out += std::to_string(encoded.size()) + ":" + encoded;
    } catch (...) {
        out += "<unserializable>";
    }
}
} // namespace

RenderMaterial resolveRenderMaterial(const Material& m, const FaceAlbedo& albedo) {
    RenderMaterial rm;
    rm.baseColor = m.baseColor;
    rm.opacity   = m.opacity;
    rm.shininess = m.shininess;
    rm.specular  = m.specular;
    rm.ambient   = m.ambient;
    rm.diffuse   = m.diffuse;
    rm.colorExpr = m.colorExpr;
    rm.colorRevision = m.getRevision();
    rm.responseExpr = m.responseExpr;
    rm.responseRevision = m.getResponseRevision();

    // A legacy Material inherits the default direct receiver law as an
    // equation, but Bind paths resolve against THIS Material.
    if (!rm.responseExpr) {
        if (auto fallback = materials.defaultMaterial();
            fallback && fallback.get() != &m) {
            rm.responseExpr = fallback->responseExpr;
            rm.responseRevision = fallback->getResponseRevision();
        }
    }

    // An explicit local direct response opts out of inherited legacy
    // environment. Legacy Materials inherit the default environment equation,
    // again binding values against the receiving Material.
    if (m.environmentResponseExpr) {
        rm.environmentResponseExpr = m.environmentResponseExpr;
        rm.environmentResponseRevision = m.getEnvironmentResponseRevision();
    } else if (!m.responseExpr) {
        if (auto fallback = materials.defaultMaterial();
            fallback && fallback.get() != &m) {
            rm.environmentResponseExpr = fallback->environmentResponseExpr;
            rm.environmentResponseRevision =
                fallback->getEnvironmentResponseRevision();
        }
    }

    if (rm.responseExpr || rm.environmentResponseExpr) {
        std::string fingerprint;
        for (const auto& [name, path] : boundPathsOf(rm)) {
            fingerprint += std::to_string(name.size()) + ":" + name + "=";
            PropertyValue value;
            // The funnel takes a mutable subject for its write twin; this only reads.
            if (lawGetValue(const_cast<Material&>(m), path, value)) {
                appendValueIdentity(fingerprint, value);
                rm.responseBindings.emplace(name, std::move(value));
            } else {
                fingerprint += "<unresolved>";
            }
            fingerprint += ";";
        }
        rm.responseBindingIdentity = std::move(fingerprint);
    }

    setFaceAlbedo(rm, albedo);
    return rm;
}

void setFaceAlbedo(RenderMaterial& rm, const FaceAlbedo& albedo) {
    rm.textureId    = albedo.handle;
    rm.albedoPixels = albedo.pixels;
    rm.albedoWidth  = albedo.width;
    rm.albedoHeight = albedo.height;
}

RenderMaterial resolveRenderMaterial(const std::string& materialId,
                                     const FaceAlbedo& albedo) {
    if (auto m = materials.resolveOrDefault(materialId)) {
        return resolveRenderMaterial(*m, albedo);
    }
    return resolveRenderMaterial(Material(), albedo);
}

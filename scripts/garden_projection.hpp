// Temporary Garden host driver. The launcher compiles an archived field into
// a local region and its derived RGBA plate. Replace with a Law-authored
// field-to-surface projection with registered whole-plate publication.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-29
#pragma once
#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include <sys/socket.h>
#include <unistd.h>
extern MaterialManager materials;

namespace GardenProjection {
using Result = PropertyPath::PathResult;
static AccessContext context(Singular& actor, AccessOp op) {
    auto ctx=TransferPolicy::currentContext(op);
    ctx.actor=&actor;
    ctx.originZone=ctx.targetZone=&mgr.active();
    return ctx;
}

static PropertyValue read(Singular& actor, Singular& owner, const char* name) {
    PropertyValue v;
    require(PropertyPath::parse(name).getValue(owner,v,0,context(actor,AccessOp::Read))==Result::Ok,"Read refused");
    return v;
}

// Inherited local socket only. Never execute a command named by save data.
static void transfer(int fd, void* p, size_t size, bool sending=false) {
    auto* bytes=static_cast<char*>(p);
    while (size) {
        const auto n=sending ? send(fd,bytes,size,0) : recv(fd,bytes,size,0);
        if (n<0 && errno==EINTR) continue;
        require(n>0,"Projection connection lost");
        bytes+=n;
        size-=n;
    }
}

static bool apply(Singular& actor, Object& obj) {
    const auto key=obj.getIdentifier();
    auto name=std::get<std::string>(read(actor,obj,"material"));
    require(name==std::get<std::string>(read(actor,obj,"projectionMaterial")),"Unexpected material");
    auto mat=materials.get(name);
    require(mat && mat->faceTextures.size()==1,"Expected one face");
    for (auto& zone:mgr.zones()) if (zone) for (auto& other:zone->getOwnedObjects())
        if (other && other.get()!=&obj && materials.get(other->materialId())==mat)
            throw std::runtime_error("Shared plate");
    auto& face=mat->faceTextures.front();
    require(!face.useLayers && face.layers.empty(),"Layered plate");
    const auto region=PropertyPath::parse("interaction.region");
    auto slot=region.resolve(obj,0);
    require(slot.owner==&obj && !slot.cellId.valid() && obj.isPlainDynamicSlot(slot.rootPropertyId),
            "Expected local region");
    Json request={{"key",key},{"operation",std::get<std::string>(read(actor,actor,"intent"))}};
    const auto imprint=std::get<std::string>(read(actor,actor,"imprint"));
    if (!imprint.empty()) {
        request["imprint"]=imprint;
        for (auto axis:{"columns","rows"}) request[axis]=propertyValueToJson(read(actor,actor,axis)).at("v");
    }
    auto msg=request.dump()+"\n";
    const auto* inherited=std::getenv("EARTHCALL_PROJECTION_FD");
    require(inherited && msg.size()<1024,"No projection channel");
    const int fd=std::stoi(inherited);
    timeval timeout{5,0};
    require(setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof(timeout))==0 &&
            setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof(timeout))==0,"Projection timeout setup");
#ifdef SO_NOSIGPIPE
    int on=1;
    require(setsockopt(fd,SOL_SOCKET,SO_NOSIGPIPE,&on,sizeof(on))==0,"Projection socket setup");
#endif
    // An interrupted frame cannot be consumed by a later request.
    struct Frame {
        int fd;
        bool complete=false;
        ~Frame() { if (!complete) shutdown(fd,SHUT_RDWR); }
    } frame{fd};
    transfer(fd,msg.data(),msg.size(),true);
    uint32_t length;
    transfer(fd,&length,sizeof(length));
    require(length>0 && length<=4*1024*1024,"Projection header refused");
    std::string header(length,' ');
    transfer(fd,header.data(),length);
    auto reply=Json::parse(header);
    if (reply.value("empty",false)) { frame.complete=true; return false; }
    if (reply.contains("error")) {
        frame.complete=true;
        throw std::runtime_error(reply.at("error").get<std::string>());
    }
    int side=reply.at("side");
    require(side>0 && side<=1024,"Invalid plate");
    std::vector<uint8_t> pixels(4*side*side);
    transfer(fd,pixels.data(),pixels.size());
    frame.complete=true;
    auto value=propertyValueFromJson(reply.at("region"));
    require(reply.at("region").at("t")=="scalar_field" && value.index()==read(actor,obj,"interaction.region").index(),
            "Invalid field");
    // Match the plain, unshared subset of compileTogether. Finish every
    // access check before publishing either slot or notifying observers.
    auto& policy=TransferPolicy::instance();
    auto revision=policy.accessPolicyRevision();
    auto admit=[&](Singular& owner,const char* path,bool plain=false) {
        auto s=PropertyPath::parse(path).resolve(owner,0);
        require(s.owner==&owner && !s.cellId.valid() && s.trailingComponent.empty() &&
                (!s.prop || s.prop->isStructurallyWritable()) &&
                (plain ? owner.isPlainDynamicSlot(s.rootPropertyId) : s.prop!=nullptr) &&
                policy.checkAccess(owner,s,nullptr,context(actor,AccessOp::Write)),path);
        return s.rootPropertyId;
    };
    admit(*mat,"textureResolution");
    admit(obj,"textureResolution");
    admit(obj,"face.0.resolution");
    auto fieldId=admit(obj,"interaction.region",true);
    auto sourceId=admit(obj,"stencilSource",true);
    auto* field=obj.getDynamicPropertyPtr(fieldId);
    auto* source=obj.getDynamicPropertyPtr(sourceId);
    require(policy.accessPolicyRevision()==revision && field && source &&
            field->index()==value.index() && std::holds_alternative<std::string>(*source),
            "Surface changed");
    PropertyValue provenance(request.dump());
    *field=std::move(value);
    *source=std::move(provenance);
    face.pixels.swap(pixels);
    face.width=face.height=side;
    mat->textureWidth=mat->textureHeight=mat->textureResolution=side;
    ++face.revision;
    face.uploadToGPU();
    for (auto path:{"interaction.region","stencilSource","face.0.resolution","textureResolution"})
        Singular::notifyPropertyChanged(&obj,path);
    Singular::notifyPropertyChanged(mat.get(),"textureResolution");
    return true;
}
}

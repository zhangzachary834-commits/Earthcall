// Probe-only framebuffer for an occluded Metal window. Kernel handles only.
// Same scene and draw calls. The Engine's ImGui overlay and presentation do
// not enter this texture. Adapted from webgpu_volumetric_mist_test.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 19:54 PST
#pragma once
#include "Singularity/Screen/WebGPU/WebGpuRenderer.hpp"
#include "Singularity/Screen/WebGPU/WgpuDevice.hpp"
#include <cstring>

struct OffscreenTarget final : WebGpuRenderer {
    wgpu::Device gpu;
    WGPUTexture texture = nullptr;
    WGPUTextureView view = nullptr;
    Renderer* previous = nullptr;
    void start() {
        require(gpu.init() && init(gpu), "offscreen device and pipelines");
        previous = &currentRenderer();
        setCurrentRenderer(this);
        std::cout<<"Offscreen WebGPU viewport only"<<std::endl;
    }
    void applyBeginFrame(uint32_t w, uint32_t h, const glm::vec4& color) override {
        if (!texture) {
            WGPUTextureDescriptor td{};
            td.dimension=WGPUTextureDimension_2D;
            td.size={w,h,1};
            td.format=WGPUTextureFormat_RGBA8Unorm;
            td.mipLevelCount=td.sampleCount=1;
            td.usage=WGPUTextureUsage_RenderAttachment | WGPUTextureUsage_CopySrc;
            texture=wgpuDeviceCreateTexture(gpu.device,&td);
            require(texture,"offscreen texture");
            view=wgpuTextureCreateView(texture,nullptr);
        }
        require(view && w==wgpuTextureGetWidth(texture) && h==wgpuTextureGetHeight(texture),
                "constant offscreen framebuffer dimensions");
        beginFrameOffscreen(view,w,h,color);
    }
    bool readPixels(uint8_t* out,uint32_t w,uint32_t h) override {
        if (!out || !texture || w!=wgpuTextureGetWidth(texture) || h!=wgpuTextureGetHeight(texture))
            return false;
        const uint32_t stride=(w*4+255)&~255u;
        WGPUBufferDescriptor bd{};
        bd.usage=WGPUBufferUsage_MapRead | WGPUBufferUsage_CopyDst;
        bd.size=uint64_t(stride)*h;
        auto buffer=wgpuDeviceCreateBuffer(gpu.device,&bd);
        if (!buffer) return false;
        auto enc=wgpuDeviceCreateCommandEncoder(gpu.device,nullptr);
        WGPUTexelCopyTextureInfo src{};
        src.texture=texture;
        src.aspect=WGPUTextureAspect_All;
        WGPUTexelCopyBufferInfo dst{};
        dst.buffer=buffer;
        dst.layout.bytesPerRow=stride;
        dst.layout.rowsPerImage=h;
        WGPUExtent3D size{w,h,1};
        wgpuCommandEncoderCopyTextureToBuffer(enc,&src,&dst,&size);
        auto cmd=wgpuCommandEncoderFinish(enc,nullptr);
        wgpuQueueSubmit(gpu.queue,1,&cmd);
        wgpuCommandBufferRelease(cmd);
        wgpuCommandEncoderRelease(enc);
        int state=0;
        WGPUBufferMapCallbackInfo cb{};
        cb.mode=WGPUCallbackMode_AllowProcessEvents;
        cb.userdata1=&state;
        cb.callback=[](WGPUMapAsyncStatus s,WGPUStringView,void* data,void*) {
            *static_cast<int*>(data)=s==WGPUMapAsyncStatus_Success ? 1 : -1;
        };
        wgpuBufferMapAsync(buffer,WGPUMapMode_Read,0,bd.size,cb);
        while (!state) wgpuDevicePoll(gpu.device,true,nullptr);
        bool ok=false;
        if (state>0) {
            const auto* bytes=static_cast<const uint8_t*>(wgpuBufferGetConstMappedRange(buffer,0,bd.size));
            if (bytes) {
                for (uint32_t y=0;y<h;++y) std::memcpy(out+y*w*4,bytes+y*stride,w*4);
                ok=true;
            }
            wgpuBufferUnmap(buffer);
        }
        wgpuBufferRelease(buffer);
        return ok;
    }
    ~OffscreenTarget() override {
        if (previous) setCurrentRenderer(previous);
        if (view) wgpuTextureViewRelease(view);
        if (texture) wgpuTextureRelease(texture);
        shutdown();
        if (gpu.queue) wgpuQueueRelease(gpu.queue);
        if (gpu.device) wgpuDeviceRelease(gpu.device);
        if (gpu.adapter) wgpuAdapterRelease(gpu.adapter);
        if (gpu.instance) wgpuInstanceRelease(gpu.instance);
    }
};

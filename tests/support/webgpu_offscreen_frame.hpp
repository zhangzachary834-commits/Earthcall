#pragma once
// One offscreen WebGPU target with whole-frame readback, for tests that judge
// the pixels a Person would see rather than the text of a shader.
#include "Singularity/Screen/WebGPU/WebGpuRenderer.hpp"
#include "Singularity/Screen/WebGPU/WgpuDevice.hpp"

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>

namespace TestSupport {

struct OffscreenFrame {
    using Pixel = std::array<int, 4>;
    wgpu::Device gpu;
    WebGpuRenderer renderer;
    WGPUTexture texture = nullptr;
    WGPUTextureView view = nullptr;
    WGPUBuffer readback = nullptr;
    uint32_t width = 0, height = 0, stride = 0;

    // False means this machine has no WebGPU device: an environment result.
    // Must precede any Object construction (it installs the current renderer).
    bool init(uint32_t w, uint32_t h) {
        width = w; height = h; stride = (w * 4 + 255) / 256 * 256;
        if (!gpu.init() || !renderer.init(gpu, WGPUTextureFormat_RGBA8Unorm)) return false;
        setCurrentRenderer(&renderer);
        WGPUTextureDescriptor td = {};
        td.usage = WGPUTextureUsage_RenderAttachment | WGPUTextureUsage_CopySrc;
        td.dimension = WGPUTextureDimension_2D;
        td.size = {w, h, 1};
        td.format = WGPUTextureFormat_RGBA8Unorm;
        td.mipLevelCount = 1; td.sampleCount = 1;
        texture = wgpuDeviceCreateTexture(gpu.device, &td);
        view = wgpuTextureCreateView(texture, nullptr);
        WGPUBufferDescriptor bd = {};
        bd.usage = WGPUBufferUsage_CopyDst | WGPUBufferUsage_MapRead;
        bd.size = uint64_t(stride) * h;
        readback = wgpuDeviceCreateBuffer(gpu.device, &bd);
        return texture && view && readback;
    }

    void begin(const glm::vec4& clear) { renderer.beginFrameOffscreen(view, width, height, clear); }

    std::vector<Pixel> end() {
        renderer.endFrame();
        WGPUCommandEncoder encoder = wgpuDeviceCreateCommandEncoder(gpu.device, nullptr);
        WGPUTexelCopyTextureInfo source = {};
        source.texture = texture; source.aspect = WGPUTextureAspect_All;
        WGPUTexelCopyBufferInfo destination = {};
        destination.buffer = readback;
        destination.layout.bytesPerRow = stride; destination.layout.rowsPerImage = height;
        WGPUExtent3D extent = {width, height, 1};
        wgpuCommandEncoderCopyTextureToBuffer(encoder, &source, &destination, &extent);
        WGPUCommandBuffer command = wgpuCommandEncoderFinish(encoder, nullptr);
        wgpuQueueSubmit(gpu.queue, 1, &command);
        wgpuCommandBufferRelease(command);
        wgpuCommandEncoderRelease(encoder);
        struct Mapping { bool done = false, ok = false; } mapping;
        WGPUBufferMapCallbackInfo callback = {};
        callback.mode = WGPUCallbackMode_AllowProcessEvents;
        callback.userdata1 = &mapping;
        callback.callback = [](WGPUMapAsyncStatus status, WGPUStringView, void* data, void*) {
            auto& m = *static_cast<Mapping*>(data);
            m.ok = status == WGPUMapAsyncStatus_Success; m.done = true;
        };
        wgpuBufferMapAsync(readback, WGPUMapMode_Read, 0, uint64_t(stride) * height, callback);
        while (!mapping.done) wgpuInstanceProcessEvents(gpu.instance);
        std::vector<Pixel> pixels(size_t(width) * height);
        if (!mapping.ok) { std::printf("FAIL: frame readback\n"); return pixels; }
        const auto* bytes = static_cast<const uint8_t*>(
            wgpuBufferGetConstMappedRange(readback, 0, uint64_t(stride) * height));
        for (uint32_t y = 0; y < height; ++y)
            for (uint32_t x = 0; x < width; ++x)
                for (int c = 0; c < 4; ++c)
                    pixels[size_t(y) * width + x][c] = bytes[size_t(y) * stride + x * 4 + c];
        wgpuBufferUnmap(readback);
        return pixels;
    }

    void shutdown() {
        if (readback) wgpuBufferRelease(readback);
        if (view) wgpuTextureViewRelease(view);
        if (texture) wgpuTextureRelease(texture);
        renderer.shutdown();
        setCurrentRenderer(nullptr);
    }
};

} // namespace TestSupport

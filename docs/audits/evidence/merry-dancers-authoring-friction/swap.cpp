// Stands between the unchanged engine and wgpu: DUMP_DIR writes every shader, SWAP_DIR replaces one with <hash>.wgsl when it exists.
#include <webgpu/webgpu.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
extern "C" WGPUShaderModule __real_wgpuDeviceCreateShaderModule(WGPUDevice, const WGPUShaderModuleDescriptor*);
extern "C" WGPUShaderModule __wrap_wgpuDeviceCreateShaderModule(WGPUDevice d, const WGPUShaderModuleDescriptor* desc) {
    auto* src = reinterpret_cast<const WGPUShaderSourceWGSL*>(desc->nextInChain);
    if (!src || src->chain.sType != WGPUSType_ShaderSourceWGSL) return __real_wgpuDeviceCreateShaderModule(d, desc);
    std::string code(src->code.data, src->code.length == WGPU_STRLEN ? std::strlen(src->code.data) : src->code.length);
    unsigned long long h = 1469598103934665603ull; for (unsigned char c : code) { h ^= c; h *= 1099511628211ull; }
    char name[32]; std::snprintf(name, sizeof name, "%016llx", h);
    if (const char* o = std::getenv("DUMP_DIR")) std::ofstream(std::string(o) + "/" + name + ".wgsl") << code;
    if (const char* i = std::getenv("SWAP_DIR")) {
        std::ifstream f(std::string(i) + "/" + name + ".wgsl");
        if (f) { std::stringstream b; b << f.rdbuf(); std::string sw = b.str(); std::printf("SWAPPED %s %zu -> %zu ok=\n", name, code.size(), sw.size());
            WGPUShaderSourceWGSL s2 = *src; s2.code = {sw.data(), sw.size()}; WGPUShaderModuleDescriptor d2 = *desc; d2.nextInChain = &s2.chain;
            return __real_wgpuDeviceCreateShaderModule(d, &d2); } }
    return __real_wgpuDeviceCreateShaderModule(d, desc);
}

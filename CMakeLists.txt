cmake_minimum_required(VERSION 3.5)
if(APPLE)
    project(Earthcall VERSION 1.0 LANGUAGES C CXX OBJCXX)
else()
    project(Earthcall VERSION 1.0 LANGUAGES C CXX)
endif()

set(CMAKE_PREFIX_PATH "${CMAKE_CURRENT_SOURCE_DIR}/local_deps" CACHE PATH "" FORCE)
set(CMAKE_INCLUDE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/include" CACHE PATH "" FORCE)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/local_deps/include)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED True)

# Emit build/compile_commands.json — the compilation database clangd reads to
# learn each translation unit's real include paths and flags. Without it clangd
# guesses, and on a tree with vendored OpenSSL, imgui, glm and wgpu headers it
# guesses badly: every include resolves to nothing and the whole file reports as
# errors, so symbol lookup silently falls back to text search.
#
# This matters beyond the editor. An agent that can ask "where is
# ObjectConcept::apply defined" gets one answer from the language server; without
# the database it greps, reads several candidate files, and pays for all of them.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# Set compile options
add_compile_options(-Wall -Wextra)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE "Release" CACHE STRING "Choose the type of build" FORCE)
endif()

# We need OpenGL, OpenSSL, ZLIB
find_package(OpenGL)

if(NOT APPLE AND NOT EXISTS "/usr/include/GL/gl.h")
    set(OpenGL_FOUND FALSE CACHE BOOL "" FORCE)
endif()
find_library(UUID_LIB uuid)
find_package(Threads REQUIRED)

if (NOT EMSCRIPTEN)
    find_package(ZLIB REQUIRED)
    find_package(OpenSSL REQUIRED)
endif()

# macOS specific frameworks
if(APPLE)
    find_library(COCOA_FW Cocoa)
    find_library(WEBKIT_FW WebKit)
    find_library(COREAUDIO_FW CoreAudio)
    find_library(AUDIOTOOLBOX_FW AudioToolbox)
    find_library(SECURITY_FW Security)
    find_library(METAL_FW Metal)
    find_library(QUARTZCORE_FW QuartzCore)
    find_library(COREFOUNDATION_FW CoreFoundation)
    find_library(IOKIT_FW IOKit)
    find_library(FOUNDATION_FW Foundation)
    find_library(APPKIT_FW AppKit)
endif()

list(APPEND CMAKE_INCLUDE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/include")

# Include directories
include_directories(
    ${CMAKE_CURRENT_SOURCE_DIR}/src
	${CMAKE_CURRENT_SOURCE_DIR}/src/s
    ${CMAKE_CURRENT_SOURCE_DIR}/src/ZonesOfEarth
    ${CMAKE_CURRENT_SOURCE_DIR}/src/Person/Body
    ${CMAKE_CURRENT_SOURCE_DIR}/imgui
    ${CMAKE_CURRENT_SOURCE_DIR}/local_deps/include
	${CMAKE_CURRENT_SOURCE_DIR}/third_party/miniaudio
)

# Fetch standalone ASIO, WebSocketPP, and GLFW
include(FetchContent)

list(APPEND CMAKE_INCLUDE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/include")

FetchContent_Declare(
    glfw
    GIT_REPOSITORY https://github.com/glfw/glfw.git
    GIT_TAG 3.3.8
)
set(GLFW_BUILD_DOCS OFF CACHE BOOL "" FORCE)
set(GLFW_BUILD_TESTS OFF CACHE BOOL "" FORCE)
set(GLFW_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
set(X11_Xrandr_INCLUDE_PATH "${CMAKE_SOURCE_DIR}/local_deps/include" CACHE PATH "" FORCE)
set(X11_Xinerama_INCLUDE_PATH "${CMAKE_SOURCE_DIR}/local_deps/include" CACHE PATH "" FORCE)
set(X11_Xcursor_INCLUDE_PATH "${CMAKE_SOURCE_DIR}/local_deps/include" CACHE PATH "" FORCE)
set(X11_Xi_INCLUDE_PATH "${CMAKE_SOURCE_DIR}/local_deps/include" CACHE PATH "" FORCE)
if(NOT APPLE AND NOT EMSCRIPTEN)
    set(GLFW_BUILD_X11 OFF CACHE BOOL "" FORCE)
    set(GLFW_BUILD_WAYLAND OFF CACHE BOOL "" FORCE)
endif()
if (NOT EMSCRIPTEN)
    if(APPLE AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/glfw_install/lib/libglfw3.a")
        add_library(glfw STATIC IMPORTED)
        set_target_properties(glfw PROPERTIES IMPORTED_LOCATION "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/glfw_install/lib/libglfw3.a")
        target_include_directories(glfw INTERFACE "${CMAKE_CURRENT_SOURCE_DIR}/local_deps/glfw_install/include")
        set(GLFW_LIB glfw)
    else()
        FetchContent_MakeAvailable(glfw)
        set(GLFW_LIB glfw)
    endif()

    include_directories(${glfw_SOURCE_DIR}/include)

endif()

FetchContent_Declare(
    flatbuffers
    GIT_REPOSITORY https://github.com/google/flatbuffers.git
    GIT_TAG v25.12.19
)
set(FLATBUFFERS_BUILD_TESTS OFF CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(flatbuffers)
include_directories(${flatbuffers_SOURCE_DIR}/include)

if (NOT EMSCRIPTEN)
    FetchContent_Declare(
        asio
        GIT_REPOSITORY https://github.com/chriskohlhoff/asio.git
        GIT_TAG asio-1-28-0
    )
    FetchContent_MakeAvailable(asio)

    FetchContent_Declare(
        websocketpp
        GIT_REPOSITORY https://github.com/zaphoyd/websocketpp.git
        GIT_TAG 0.8.2
    )
    FetchContent_MakeAvailable(websocketpp)
    
    include_directories(
        ${asio_SOURCE_DIR}/asio/include
        ${websocketpp_SOURCE_DIR}
    )
    add_definitions(-DASIO_STANDALONE -D_WEBSOCKETPP_CPP11_STL_)
endif()

FetchContent_Declare(
    vhacd
    GIT_REPOSITORY https://github.com/kmammou/v-hacd.git
    GIT_TAG v4.1.0
)
set(ENABLE_TESTING OFF CACHE BOOL "" FORCE)
FetchContent_MakeAvailable(vhacd)

include_directories(
    ${vhacd_SOURCE_DIR}/include
)

add_definitions(-DGL_SILENCE_DEPRECATION)

# --- Core App Sources ---
file(GLOB_RECURSE SRC_FILES 
    "src/*.cpp"
)

# Exclude standalone main files and WebGPU from core sources
list(FILTER SRC_FILES EXCLUDE REGEX "src/main.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Singularity/Storage/MigrateSaves.cpp")
# Standalone tools carry their own main(); they must not enter the core lib.
list(FILTER SRC_FILES EXCLUDE REGEX "src/Identity/MigrateIdentitiesTool.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Identity/FirstMoverTool.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Singularity/Storage/EarthcallFmtTool.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Singularity/Screen/WebGPU/.*")
list(FILTER SRC_FILES EXCLUDE REGEX "src/entry.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "src/terminal_entry.cpp")
list(FILTER SRC_FILES EXCLUDE REGEX "smoke_.*")
list(FILTER SRC_FILES EXCLUDE REGEX "scratch/.*")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Legacy Depricated/.*")
list(FILTER SRC_FILES EXCLUDE REGEX "src/Singularity/Foreign/py/.*")

set(IMGUI_DIR "imgui")
set(IMGUI_SOURCES
    ${IMGUI_DIR}/imgui.cpp
    ${IMGUI_DIR}/imgui_demo.cpp
    ${IMGUI_DIR}/imgui_draw.cpp
    ${IMGUI_DIR}/imgui_tables.cpp
    ${IMGUI_DIR}/imgui_widgets.cpp
    ${IMGUI_DIR}/backends/imgui_impl_glfw.cpp
)
if(NOT EMSCRIPTEN AND OpenGL_FOUND)
    list(APPEND IMGUI_SOURCES ${IMGUI_DIR}/backends/imgui_impl_opengl2.cpp)
endif()

# Compile native WebKit integration sources as Objective-C++ on Apple.
if(APPLE)
    set_source_files_properties(src/Singularity/Foreign/Web/RealWebView.cpp PROPERTIES LANGUAGE OBJCXX)
    set_source_files_properties(src/Singularity/Foreign/Web/WebIntegration.cpp PROPERTIES LANGUAGE OBJCXX)
    set_source_files_properties(src/Singularity/Foreign/Web/DomMirrorBridge.cpp PROPERTIES LANGUAGE OBJCXX)
endif()

# Unicode decoding/segmentation at the terminal modality boundary. Pinned,
# vendored source keeps builds offline and independent of platform locales.
add_library(earthcall_utf8proc STATIC third_party/utf8proc/utf8proc.c)
target_include_directories(earthcall_utf8proc PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/third_party/utf8proc)
target_compile_definitions(earthcall_utf8proc PRIVATE UTF8PROC_STATIC)
set_property(SOURCE src/Singularity/Terminal/LineEditor.cpp APPEND PROPERTY
    INCLUDE_DIRECTORIES ${CMAKE_CURRENT_SOURCE_DIR}/third_party/utf8proc)
set_property(SOURCE src/Singularity/Terminal/LineEditor.cpp APPEND PROPERTY
    COMPILE_DEFINITIONS UTF8PROC_STATIC)
set_target_properties(earthcall_utf8proc PROPERTIES C_STANDARD 99 C_STANDARD_REQUIRED YES)

# Object library for shared code
add_library(earthcall_core OBJECT ${SRC_FILES} ${IMGUI_SOURCES})
target_link_libraries(earthcall_core PUBLIC earthcall_utf8proc)
if(NOT EMSCRIPTEN AND OpenGL_FOUND)
    target_link_libraries(earthcall_core PUBLIC OpenGL::GL)
else()
    target_compile_definitions(earthcall_core PUBLIC NO_OPENGL_RENDERER GLFW_INCLUDE_NONE)
endif()
if(NOT APPLE AND NOT EXISTS "/usr/include/GL/gl.h")
    target_compile_definitions(earthcall_core PUBLIC GLFW_INCLUDE_NONE)
endif()
if (NOT EMSCRIPTEN)
    target_link_libraries(earthcall_core PUBLIC
        ${GLFW_LIB}
        ZLIB::ZLIB
        OpenSSL::SSL
        OpenSSL::Crypto
        ${CMAKE_DL_LIBS}
        Threads::Threads
    )
    if (NOT APPLE)
        # <uuid/uuid.h>'s symbols (uuid_generate/uuid_unparse, used by
        # Lexeme.cpp) ship in libSystem on Apple platforms, so UUID_LIB is
        # NOTFOUND there and must not be linked (or even referenced
        # unconditionally — CMake errors at generate time on a NOTFOUND
        # variable used in target_link_libraries). Elsewhere they need
        # util-linux's separate libuuid.
        if (NOT UUID_LIB)
            message(FATAL_ERROR "libuuid not found (required by Lexeme.cpp's uuid_generate on non-Apple platforms)")
        endif()
        target_link_libraries(earthcall_core PUBLIC ${UUID_LIB})
    endif()
endif()
if(APPLE AND NOT EMSCRIPTEN)
    target_link_libraries(earthcall_core PUBLIC 
        ${GLFW_LIB}
        ${COCOA_FW}
        ${WEBKIT_FW}
        ${COREAUDIO_FW}
        ${AUDIOTOOLBOX_FW}
        ${SECURITY_FW}
        ${IOKIT_FW}
        ${COREFOUNDATION_FW}
        ${FOUNDATION_FW}
    )
endif()

if(NOT EMSCRIPTEN)
    # --- Main Executable ---
    add_executable(earthcall src/entry.cpp)
    target_link_libraries(earthcall PRIVATE earthcall_core)

    # --- Terminal Executable ---
    add_executable(earthcall_terminal src/terminal_entry.cpp)
    target_link_libraries(earthcall_terminal PRIVATE earthcall_core)

    # Optional off-Apple wgpu-native (see the webgpu_* test branch below).
    set(EARTHCALL_WGPU_NATIVE_LIBRARY "" CACHE FILEPATH
        "Linux/other: wgpu-native library built from the vendored tag; enables webgpu_* tests on a software Vulkan device")
    # --- wgpu-native (vendored) ---
    set(WGPU_NATIVE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/third_party/wgpu)
    include_directories(${WGPU_NATIVE_DIR}/include)

    # --- WebGPU App ---
    set(WEBGPU_APP_SOURCES ${SRC_FILES})
    list(FILTER WEBGPU_APP_SOURCES EXCLUDE REGEX "src/Singularity/Screen/WebGPU/smoke_.*")

    set(IMGUI_WEBGPU_SOURCES
        ${IMGUI_DIR}/imgui.cpp
        ${IMGUI_DIR}/imgui_demo.cpp
        ${IMGUI_DIR}/imgui_draw.cpp
        ${IMGUI_DIR}/imgui_tables.cpp
        ${IMGUI_DIR}/imgui_widgets.cpp
        ${IMGUI_DIR}/backends/imgui_impl_glfw.cpp
        ${IMGUI_DIR}/backends/imgui_impl_wgpu.cpp
    )
    # Add WebGPU specific sources
    list(APPEND WEBGPU_APP_SOURCES 
        src/Singularity/Screen/WebGPU/WebGpuRenderer.cpp
        src/Singularity/Screen/WebGPU/SdfWgsl.cpp
        src/Singularity/Screen/WebGPU/GpuBufferPool.cpp
        src/Singularity/Screen/WebGPU/GpuMeshCache.cpp
    )
    if(APPLE)
        list(APPEND WEBGPU_APP_SOURCES src/Singularity/Screen/WebGPU/WebGpuContext.mm)
        set_source_files_properties(src/Singularity/Screen/WebGPU/WebGpuContext.mm PROPERTIES LANGUAGE OBJCXX)
    endif()

    add_executable(earthcall_webgpu src/entry.cpp ${WEBGPU_APP_SOURCES} ${IMGUI_WEBGPU_SOURCES})
    target_link_libraries(earthcall_webgpu PRIVATE earthcall_utf8proc)
    target_include_directories(earthcall_webgpu PRIVATE ${WGPU_NATIVE_DIR}/include)
    target_compile_definitions(earthcall_webgpu PRIVATE EARTHCALL_WEBGPU IMGUI_IMPL_WEBGPU_BACKEND_WGPU GLFW_INCLUDE_NONE)

    if(APPLE)
        target_link_libraries(earthcall_webgpu PRIVATE
            $<$<BOOL:${OPENGL_FOUND}>:OpenGL::GL>
            ${WGPU_NATIVE_DIR}/lib/libwgpu_native.a
            ${GLFW_LIB}
            ${COCOA_FW}
            ${WEBKIT_FW}
            ${COREAUDIO_FW}
            ${AUDIOTOOLBOX_FW}
            ${SECURITY_FW}
            ${METAL_FW}
            ${QUARTZCORE_FW}
            ${COREFOUNDATION_FW}
            ${IOKIT_FW}
            ${FOUNDATION_FW}
            ${APPKIT_FW}
            ZLIB::ZLIB
            OpenSSL::SSL
            OpenSSL::Crypto
        )
    else()
        target_link_libraries(earthcall_webgpu PRIVATE
            $<$<BOOL:${OPENGL_FOUND}>:OpenGL::GL>
            ${WGPU_NATIVE_DIR}/lib/libwgpu_native.a
            ${GLFW_LIB}
            ZLIB::ZLIB
            OpenSSL::SSL
            OpenSSL::Crypto
            ${CMAKE_DL_LIBS}
            Threads::Threads
        )
    endif()

    # --- Tools ---
    add_executable(migrate_identities src/Identity/MigrateIdentitiesTool.cpp)
    target_link_libraries(migrate_identities PRIVATE earthcall_core)
    # A Person grants a First Mover standing; the MCP bridge signs with it.
    add_executable(earthcall_first_mover src/Identity/FirstMoverTool.cpp)
    target_link_libraries(earthcall_first_mover PRIVATE earthcall_core)
    # earthcall-fmt
    add_executable(earthcall_fmt src/Singularity/Storage/EarthcallFmtTool.cpp)
    target_link_libraries(earthcall_fmt PRIVATE earthcall_core)

    # Earthcall.app — the installed macOS app (scripts/macos/package_app.sh).
    # Not in ALL: building it signs and assembles a bundle, which a test or dev
    # build should never pay for. scripts/macos/install_app.sh builds it.
    if(APPLE AND TARGET earthcall_webgpu)
        add_custom_target(earthcall_app
            COMMAND ${CMAKE_SOURCE_DIR}/scripts/macos/package_app.sh ${CMAKE_BINARY_DIR}
            DEPENDS earthcall_webgpu earthcall_first_mover
            WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
            COMMENT "Assembling and signing Earthcall.app"
            VERBATIM)
    endif()

    # --- Tests ---
    enable_testing()
    file(GLOB_RECURSE TEST_FILES "tests/*.cpp")

    # Tests written against an API that does not exist yet. They are KEPT as the
    # specification of a feature still to be built, and are still configured as
    # targets you can ask for by name — but they are excluded from the default
    # target, so `cmake --build build` is not red for work nobody has started.
    # ctest reports them "Not Run". Take a name off this list the moment the
    # feature it describes lands.
    #
    #   (none right now — webgpu_particle_test landed 2026-08-24: drawParticles
    #    added to WebGpuRenderer, see WebGpuRenderer.cpp)
    set(PENDING_FEATURE_TESTS "")
    set(ALL_ACTIVE_TEST_TARGETS "")

    foreach(TEST_SOURCE ${TEST_FILES})
        get_filename_component(TEST_NAME ${TEST_SOURCE} NAME_WE)

        if (${TEST_NAME} STREQUAL "syntactic_parser_test" OR ${TEST_NAME} STREQUAL "utterance_test")
            add_executable(${TEST_NAME} ${TEST_SOURCE})
            target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
        elseif (${TEST_NAME} STREQUAL "voice_test" OR ${TEST_NAME} STREQUAL "voice_part_test")
            add_executable(${TEST_NAME} ${TEST_SOURCE})
            target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
        elseif (${TEST_NAME} STREQUAL "brush_system_test")
            add_executable(${TEST_NAME} ${TEST_SOURCE})
            target_include_directories(${TEST_NAME} PRIVATE ${GLFW_SOURCE_DIR}/include ${GLFW_SOURCE_DIR}/deps)
            target_compile_definitions(${TEST_NAME} PRIVATE GLFW_INCLUDE_NONE)
            target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
        elseif (${TEST_NAME} STREQUAL "sdf_wgsl_parameter_refresh_test" OR
                 ${TEST_NAME} STREQUAL "gyroid_reliquary_test" OR
                 ${TEST_NAME} STREQUAL "veiled_hour_test" OR
                 ${TEST_NAME} STREQUAL "merry_dancers_test" OR
            ${TEST_NAME} STREQUAL "sky_island_sanctuary_test" OR
            ${TEST_NAME} STREQUAL "tetra_craft_zone_native_test" OR
            ${TEST_NAME} STREQUAL "primordial_spinning_cube_test" OR
                 ${TEST_NAME} STREQUAL "mcp_authoring_surfaces_test" OR
                 ${TEST_NAME} STREQUAL "volume_shared_subexpression_test" OR
                 ${TEST_NAME} STREQUAL "ams_living_ink_substrate_test" OR
                 ${TEST_NAME} STREQUAL "volume_ray_segment_transport_test" OR
                 ${TEST_NAME} STREQUAL "volume_ray_radial_segmentation_test")
            # Pure codegen witness: it exercises SdfWgsl::compile/collectParams
            # but never creates a WebGPU device. Link only the compiler source so
            # the test stays runnable on CPU-only CI instead of masquerading as
            # a webgpu_* integration test.
            #
            # gyroid_reliquary_test is here for the same reason and with a
            # sharper edge. It runs the production WGSL emitter over an authored
            # Zone's radiance, chroma, angular, medium and geometry expressions
            # on the CPU, purely to READ BACK its refusals. That is the only
            # way to catch a Zone that is mathematically perfect and cannot be
            # drawn: this one declared `"input": "p"` on every Piecewise, which
            # emitPiecewise resolves through pointComponent, which binds no
            # such variable — so every field refused to compile and the log
            # spammed one line per frame per source, while 72 green checks
            # agreed the Zone was perfect. No CPU evaluator cares (MathNode
            # binds `p` happily), so this needs the real emitter.
            add_executable(${TEST_NAME}
                ${TEST_SOURCE}
                src/Singularity/Screen/WebGPU/SdfWgsl.cpp)
            target_link_libraries(${TEST_NAME} PRIVATE
                earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto
                ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
        elseif (${TEST_NAME} MATCHES "webgpu_.*" OR ${TEST_NAME} STREQUAL "gpu_mastery_test" OR ${TEST_NAME} STREQUAL "sky_island_sanctuary_test")
            set(WEBGPU_TEST_EXTRA_SRCS
                src/Singularity/Screen/WebGPU/WebGpuRenderer.cpp
                src/Singularity/Screen/WebGPU/SdfWgsl.cpp
                src/Singularity/Screen/WebGPU/GpuBufferPool.cpp
                src/Singularity/Screen/WebGPU/GpuMeshCache.cpp)
            if(APPLE)
                list(APPEND WEBGPU_TEST_EXTRA_SRCS src/Singularity/Screen/WebGPU/WebGpuContext.mm)
                set_source_files_properties(src/Singularity/Screen/WebGPU/WebGpuContext.mm PROPERTIES LANGUAGE OBJCXX)
            endif()
            add_executable(${TEST_NAME} ${TEST_SOURCE} ${WEBGPU_TEST_EXTRA_SRCS})
            target_include_directories(${TEST_NAME} PRIVATE ${WGPU_NATIVE_DIR}/include)
            target_compile_definitions(${TEST_NAME} PRIVATE EARTHCALL_WEBGPU IMGUI_IMPL_WEBGPU_BACKEND_WGPU)
            if(APPLE AND EXISTS "${WGPU_NATIVE_DIR}/lib/libwgpu_native.a")
                target_link_libraries(${TEST_NAME} PRIVATE
                    earthcall_core
                    ${WGPU_NATIVE_DIR}/lib/libwgpu_native.a
                    ${GLFW_LIB}
                    ${COCOA_FW}
                    ${WEBKIT_FW}
                    ${COREAUDIO_FW}
                    ${AUDIOTOOLBOX_FW}
                    ${SECURITY_FW}
                    ${METAL_FW}
                    ${QUARTZCORE_FW}
                    ${COREFOUNDATION_FW}
                    ${IOKIT_FW}
                    ${FOUNDATION_FW}
                    ${APPKIT_FW}
                    ZLIB::ZLIB
                    OpenSSL::SSL
                    OpenSSL::Crypto
                    OpenGL::GL
                )
            elseif(NOT APPLE AND EARTHCALL_WGPU_NATIVE_LIBRARY AND EXISTS "${EARTHCALL_WGPU_NATIVE_LIBRARY}")
                # Off-Apple software lane (2026-10-17): a wgpu-native built from the
                # SAME tag as third_party/wgpu/wgpu-native-meta (cargo build --release),
                # running on Mesa lavapipe (llvmpipe Vulkan on the CPU). It executes the
                # real WGSL pipelines offscreen: valid for same-backend A/B pixel
                # comparisons, NOT Metal evidence. Still built by name only.
                set_target_properties(${TEST_NAME} PROPERTIES EXCLUDE_FROM_ALL TRUE)
                target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${EARTHCALL_WGPU_NATIVE_LIBRARY}
                    ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads m)
            else()
                set_target_properties(${TEST_NAME} PROPERTIES EXCLUDE_FROM_ALL TRUE)
                target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
            endif()
        else()
            add_executable(${TEST_NAME} ${TEST_SOURCE})
            # uuid (non-Apple only, and NOTFOUND-guarded) already comes in
            # transitively via earthcall_core's PUBLIC link libraries above.
            target_link_libraries(${TEST_NAME} PRIVATE earthcall_core ${GLFW_LIB} OpenSSL::SSL OpenSSL::Crypto ZLIB::ZLIB ${CMAKE_DL_LIBS} Threads::Threads)
        endif()

        # Shared fixtures (test_save_helper.hpp, test_harness.hpp). Source files live under
        # tests/<region>/; ctest target names stay NAME_WE of the .cpp.
        target_include_directories(${TEST_NAME} PRIVATE ${CMAKE_SOURCE_DIR}/tests ${CMAKE_SOURCE_DIR}/tests/support)
        target_compile_options(${TEST_NAME} PRIVATE -UNDEBUG)
        if (${TEST_NAME} IN_LIST PENDING_FEATURE_TESTS OR (NOT APPLE AND (${TEST_NAME} MATCHES "webgpu_.*" OR ${TEST_NAME} STREQUAL "gpu_mastery_test" OR ${TEST_NAME} STREQUAL "sky_island_sanctuary_test")))
            set_target_properties(${TEST_NAME} PROPERTIES EXCLUDE_FROM_ALL TRUE)
        else()
            list(APPEND ALL_ACTIVE_TEST_TARGETS ${TEST_NAME})
        endif()
        set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${TEST_SOURCE}")
        file(STRINGS "${TEST_SOURCE}" SAVE_GUARD_USAGE REGEX "TestSupport::RealSaveTreeGuard")
        if (UNIX AND SAVE_GUARD_USAGE)
            # Assertions and killed tests do not unwind C++ destructors.
            # The parent owns recovery at the same paths legacy fixtures use.
            find_program(EARTHCALL_GUARD_PYTHON NAMES python3 python REQUIRED)
            add_test(NAME ${TEST_NAME} COMMAND ${EARTHCALL_GUARD_PYTHON}
                ${CMAKE_SOURCE_DIR}/tests/support/run_guarded_test.py $<TARGET_FILE:${TEST_NAME}>)
            set_tests_properties(${TEST_NAME} PROPERTIES TIMEOUT 330)
        elseif (${TEST_NAME} STREQUAL "law_line_zone_test")
            # The app home is live; saves/ is frozen. Layer the current authored
            # seed into an isolated fixture so new Metalaws are actually tested.
            find_program(EARTHCALL_LAW_LINE_PYTHON NAMES python3 python REQUIRED)
            add_test(NAME ${TEST_NAME} COMMAND ${EARTHCALL_LAW_LINE_PYTHON}
                ${CMAKE_SOURCE_DIR}/tests/singularity/run_law_line_zone_test.py $<TARGET_FILE:${TEST_NAME}>)
        else()
            add_test(NAME ${TEST_NAME} COMMAND ${TEST_NAME})
        endif()

        # ctest's default WORKING_DIRECTORY for an add_test() target is the
        # build tree, not the source tree. synthesis_studio_app_test opens an
        # authored save by a bare "saves/..." path (test_observation_load_test's
        # equivalent fixture is optional and skips when absent; this one is the
        # test's actual subject, so it must resolve), so it needs the source
        # root as its CWD like the `lag` custom target above already gets.
        # The same applies to every test whose SUBJECT is an authored save read
        # by a bare "saves/..." path. Both Living Studio tests failed under
        # ctest and passed from the source root, and they failed QUIETLY:
        # synthesis_studio_living_test returns 1 before its first tick, and
        # synthesis_studio_full_store_boot_test reports that it could not
        # discover the Zone. A measurement pass on 2026-09-15 read that silence
        # as "this world never sweeps" and drew a wrong conclusion from it.
        # Add a test here when its fixture is an authored save it must find,
        # rather than one it creates in a temp SaveRoot.
        if (${TEST_NAME} STREQUAL "synthesis_studio_app_test" OR
            ${TEST_NAME} STREQUAL "synthesis_studio_living_test" OR
            ${TEST_NAME} STREQUAL "synthesis_studio_full_store_boot_test" OR
            ${TEST_NAME} STREQUAL "person_home_migration_boot_test" OR
            ${TEST_NAME} STREQUAL "prism_cathedral_test" OR
            ${TEST_NAME} STREQUAL "gyroid_reliquary_test" OR
            ${TEST_NAME} STREQUAL "veiled_hour_test" OR
            ${TEST_NAME} STREQUAL "merry_dancers_test" OR
            ${TEST_NAME} STREQUAL "sky_island_sanctuary_test" OR
            ${TEST_NAME} STREQUAL "tetra_craft_zone_native_test" OR
            ${TEST_NAME} STREQUAL "primordial_spinning_cube_test" OR
            ${TEST_NAME} STREQUAL "zone_material_corpus_test" OR
            ${TEST_NAME} STREQUAL "gift_shop_guardrail_test" OR
            ${TEST_NAME} STREQUAL "web_designer_modality_test" OR
            ${TEST_NAME} MATCHES "^foreign_web_dom_")
            set_tests_properties(${TEST_NAME} PROPERTIES
                WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
        endif()

        # The lag probe measures durations, so it must not be measured while
        # three other tests are fighting it for the machine: RUN_SERIAL makes
        # ctest give it the box to itself. (It survives contention either way
        # — it detects a moving machine and stops enforcing its timings — but
        # a run where nothing is enforced is a run that checked nothing.)
        #
        # The Formation Rete scaling probes are the same kind of measurement and
        # need the same courtesy: they compare a law's cost against a control
        # arm and assert the RATIO, which contention can skew because the arms
        # run one after another. Both passed alone and failed inside a parallel
        # ctest run on 2026-09-16 (category_membership 1.2x alone against a 4x
        # guard; quantifier_scaling 0.619 alone against a 0.65 guard, 0.72 under
        # a concurrent build — measured with the change under test stubbed out,
        # so it was the machine, not the change).
        if (${TEST_NAME} STREQUAL "frame_lag_test" OR
            ${TEST_NAME} STREQUAL "webgpu_micro_mastery_lag_test" OR
            ${TEST_NAME} STREQUAL "category_membership_scaling_test" OR
            ${TEST_NAME} STREQUAL "quantifier_scaling_test" OR
            ${TEST_NAME} STREQUAL "law_direct_stress_test")
            set_tests_properties(${TEST_NAME} PROPERTIES
                RUN_SERIAL TRUE
                TIMEOUT 300
                LABELS "lag")
        endif()
    endforeach()

    if (UNIX)
        add_test(NAME save_tree_guard_supervision_test COMMAND ${EARTHCALL_GUARD_PYTHON}
            ${CMAKE_SOURCE_DIR}/tests/support/test_save_tree_guard.py)
        set_tests_properties(save_tree_guard_supervision_test PROPERTIES TIMEOUT 60)
    endif()

    # `cmake --build build --target lag` — the frame-cost probe on its own.
    # It is in the ordinary ctest run too, but it is the one test that takes
    # tens of seconds and prints a report worth reading, so it gets a name you
    # can ask for directly. Add --rebaseline by hand when re-recording
    # tests/singularity/frame_lag_baseline.txt.
    if (UNIX)
        set(EARTHCALL_LAG_COMMAND ${EARTHCALL_GUARD_PYTHON}
            ${CMAKE_SOURCE_DIR}/tests/support/run_guarded_test.py $<TARGET_FILE:frame_lag_test>)
    else()
        set(EARTHCALL_LAG_COMMAND frame_lag_test)
    endif()
    add_custom_target(lag
        COMMAND ${EARTHCALL_LAG_COMMAND}
        DEPENDS frame_lag_test
        WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
        USES_TERMINAL
        COMMENT "Measuring what a frame of Earthcall costs"
    )

    add_custom_target(test_all
        COMMAND ${CMAKE_CTEST_COMMAND} --output-on-failure
        DEPENDS ${ALL_ACTIVE_TEST_TARGETS}
        COMMENT "Building and running all active Earthcall test suites"
    )
    add_custom_target(check DEPENDS test_all)
endif()

# --- WebAssembly / Emscripten Build ---
if (EMSCRIPTEN)
    set(WASM_APP_SOURCES ${SRC_FILES})
    list(FILTER WASM_APP_SOURCES EXCLUDE REGEX "src/Singularity/Screen/WebGPU/smoke_.*")
    # Exclude macOS specific webviews
    list(FILTER WASM_APP_SOURCES EXCLUDE REGEX "src/Singularity/Foreign/Web/RealWebView.*")
    list(FILTER WASM_APP_SOURCES EXCLUDE REGEX "src/Singularity/Foreign/Web/WebIntegration.*")
    # Exclude Legacy OpenGL renderer but keep GluCompat
    list(FILTER WASM_APP_SOURCES EXCLUDE REGEX "src/Singularity/Screen/GL/OpenGLRenderer.cpp")
    # Also exclude native AudioToolbox/CoreAudio dependencies if needed

    # Add back WebGPU sources since they were excluded from SRC_FILES globally
    file(GLOB_RECURSE WEBGPU_SOURCES "src/Singularity/Screen/WebGPU/*.cpp")
    list(FILTER WEBGPU_SOURCES EXCLUDE REGEX "smoke_.*")
    list(APPEND WASM_APP_SOURCES ${WEBGPU_SOURCES})

    set(IMGUI_WASM_SOURCES
        ${IMGUI_DIR}/imgui.cpp
        ${IMGUI_DIR}/imgui_demo.cpp
        ${IMGUI_DIR}/imgui_draw.cpp
        ${IMGUI_DIR}/imgui_tables.cpp
        ${IMGUI_DIR}/imgui_widgets.cpp
        ${IMGUI_DIR}/backends/imgui_impl_glfw.cpp
        ${IMGUI_DIR}/backends/imgui_impl_wgpu.cpp
    )

    add_executable(earthcall_wasm src/entry.cpp ${WASM_APP_SOURCES} ${IMGUI_WASM_SOURCES})
    target_compile_definitions(earthcall_wasm PRIVATE EARTHCALL_WEBGPU IMGUI_IMPL_WEBGPU_BACKEND_DAWN)
    target_compile_options(earthcall_wasm PRIVATE "--use-port=emdawnwebgpu" "-sUSE_GLFW=3" "-sUSE_ZLIB=1")
    
    # Emscripten linker flags for WebGPU, asyncify, glfw, and embind
    set_target_properties(earthcall_wasm PROPERTIES LINK_FLAGS
        "--use-port=emdawnwebgpu -s ASYNCIFY=1 -s WASM=1 -s ALLOW_MEMORY_GROWTH=1 -s USE_GLFW=3 -s USE_ZLIB=1 --bind -O3 -s ASSERTIONS=1"
    )
    # Output name
    set_target_properties(earthcall_wasm PROPERTIES OUTPUT_NAME "earthcall")
    set_target_properties(earthcall_wasm PROPERTIES SUFFIX ".js")
endif()


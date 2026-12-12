# Ambient Zone Spatial Audio

**Status:** ✅ Completed and Verified (2026-10-07)  
**Stakeholder:** Zach (Verified native execution)

## Objective
Author a Zone with a soft, pleasant, non-buzzing environmental sound that spatially pans left to right, using *only* Earthcall's existing procedural audio and Law architectures—no new C++ domain classes for sounds.

## Implementation Details

### 1. The Sound Emitter
Three spherical Objects (Root, Fifth, Ninth) were seeded into `saves/zones/Ambient Zone/zone.json`.
Instead of hardcoding a sound file or creating an `AudioEmitter` class (adhering to Refusal 1: No new C++ class for a domain noun), the sound is generated purely via authored `acoustic.*` properties:
- `acoustic.isSoundEmitter = true` (Triggers `AudioSystem` instance creation)
- `acoustic.waveType = "sine"` (Smooth tone, unlike harsh saw/square waves)
- Frequencies for a lush major ninth chord (A2: 110Hz, E3: 164.81Hz, B3: 246.94Hz)
- `acoustic.lowpassCutoff = 300.0` (Heavily muffles the sound, simulating a soft environmental wind/drone rather than a raw synthesizer)
- `acoustic.amplitude = 0.6` (Pleasant volume level)

### 2. The Spatial Panning Law
Earthcall's `AudioSystem` natively uses `miniaudio` spatialization linked to macOS CoreAudio. This means stereo panning naturally occurs when an Object moves relative to the camera in 3D space.

Rather than building a fake "panning" property, three mathematical Laws were authored (`law-ambient-pan-root`, `-fifth`, `-ninth`):
- **Condition**: Targets any object where `acoustic.isSoundEmitter == true`.
- **Action**: Binds the object's `position.x` property to a Sine wave expression evaluated over time (`5.0 * sin(0.5 * time)`).

### 3. Result
When the Zone is loaded, the Law infinitely oscillating the orb's physical X-position causes CoreAudio to spatially pan the 140Hz lowpass-filtered drone from the left speaker/headphone to the right, and back again, continuously. Zach verified this directly on native Apple Headphones.


## Preserved Agenda entry 637

The original entry below is preserved verbatim from the Agenda snapshot; its relative paths use the `docs/Agenda/Tasks/` base. Historical status and evidence are as originally recorded.

```text
- ✅ **Ambient Zone Spatial Audio (2026-10-07)** — done and verified (2026-10-07; Zach verified native panning): Authored a lush generative chord (A2, E3, B3) using 3 pure-data muffled sine wave orbs and 3 separate mathematical panning Laws to swirl them independently, natively driving CoreAudio spatial left-to-right panning without any custom C++ classes. -> [full task](Specific%20Tasks/Audio%20and%20Spatialization/Ambient_Zone_Spatial_Audio/Ambient_Zone_Spatial_Audio.md)
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*

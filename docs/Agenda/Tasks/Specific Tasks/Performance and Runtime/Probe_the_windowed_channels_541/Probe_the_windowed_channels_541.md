# Probe the windowed channels

Original performance entry from the [preserved Agenda](../../../To-do%20list%20original%20before%20documentation%20organization.md), reproduced verbatim with its original status and evidence.

```text
- **Probe the three windowed channels** — locomotion, creation tools, interaction. They
  need a live GLFW window and an ImGui frame, so `frame_lag_test` steps the frame without
  them. `InteractionChannel::step` picks the being under the pointer over every object in
  the Zone, every frame, and is the most likely lag among them.
```

*Organization: Codex · GPT-6.1 Terra · session `01a2690d-1505-7cd0-8f9a-5748581823f9` · 2026-12-11T23:41:01-08:00.*

# TouchDesigner Studio Kit

Claude's working knowledge base + starter toolkit for Mike's TouchDesigner
projects. Goal: generate audio-reactive visuals and video clips for use in
Ableton Live via **Videosync 2** (Showsync), controlled live with **TouchOSC**.

## Contents

| Path | What it is |
|------|-----------|
| `docs/01-fundamentals.md` | TD architecture: operator families, cooking, the audio-reactive + feedback patterns |
| `docs/02-python-in-touchdesigner.md` | Programming TD with Python: API cheat sheet, builder-script pattern, extensions |
| `docs/03-ableton-videosync-pipeline.md` | Three routes into Ableton: rendered files, live Spout, TDAbleton data |
| `docs/04-touchosc-control.md` | Wiring TouchOSC to TD parameters over OSC |
| `scripts/build_audio_reactive_starter.py` | **Run this first** — builds a complete audio-reactive feedback visual in your project |
| `glsl/plasma_flow.glsl` | Domain-warped FBM plasma shader for a GLSL TOP (audio-reactive) |

## Quick start

1. Clone/pull this repo onto the PC (e.g. into
   `C:\Users\Mike\Documents\projects\Touch Designer\repo`).
2. Open your TD project ("Claude td one").
3. Open the Textport (**Alt+T**) and run:
   ```python
   exec(open(r'C:\Users\Mike\Documents\projects\Touch Designer\repo\touchdesigner\scripts\build_audio_reactive_starter.py').read())
   ```
4. Dive into `/project1/audio_reactive`. Play music near the mic (or point
   `audio_in` at a loopback device) and watch it move.
5. Report back what you see — screenshots help — and Claude iterates.

## The plan

1. ✅ Starter: audio-reactive feedback network (script-built, idempotent)
2. GLSL plasma wired into the feedback loop
3. Bar-synced HAP/H.264 loop exports → Videosync clips in Live
4. TDAbleton hookup: visuals follow Live's tempo/levels/macros exactly
5. Live Spout feed → Videosync External In (realtime performance rig)
6. TouchOSC performance panel (XY feedback control, scene switching)
7. Grow a reusable `.tox` instrument library as pieces mature

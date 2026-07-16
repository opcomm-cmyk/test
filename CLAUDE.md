# Mike's TouchDesigner Studio Project

This repo is the shared workspace between Mike and Claude Code for TouchDesigner
design work. Mike's local TouchDesigner projects live on his Windows PC at
`C:\Users\Mike\Documents\projects\Touch Designer` (including a starter project
called something like "Claude td one" and a `resources` folder). This repo holds
everything Claude produces and studies: docs, Python scripts, GLSL shaders, and
skills.

## Layout

- `touchdesigner/docs/` — study notes / knowledge base (fundamentals, Python,
  Ableton + Videosync pipeline, TouchOSC)
- `touchdesigner/scripts/` — Python scripts Mike runs inside TouchDesigner
  (Textport or DATs). These build or modify networks programmatically.
- `touchdesigner/glsl/` — GLSL shaders for GLSL TOPs
- `.claude/skills/touchdesigner/` — the TouchDesigner designer skill

## Working conventions

- `.toe` files are binary — never try to edit them directly. All deliverables
  are text: `.py`, `.glsl`, `.md`. Mike runs Python via the Textport
  (`exec(open(r'path').read())`) or by pasting into a Text DAT.
- Mike runs TouchDesigner **Non-Commercial** (free): output resolution capped
  at 1280x1280. Design visuals at 1280x720 or 1024x1024 unless he upgrades.
- Target pipeline: TouchDesigner → Ableton Live via **Videosync 2** (Showsync),
  either rendered movie files (HAP/H.264 via Movie File Out TOP) or live via
  **Spout** into Videosync's External In device.
- Mike has **TouchOSC** — control panels talk to TD via OSC In/Out CHOPs
  (default TouchOSC send port 8888).
- Iteration loop: Claude writes/edits scripts here → Mike pulls and runs them
  in TD → reports back (screenshots welcome).

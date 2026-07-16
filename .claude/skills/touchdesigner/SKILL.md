---
name: touchdesigner
description: TouchDesigner designer/programmer knowledge — operator families, Python (td module) patterns, audio-reactive techniques, GLSL TOPs, Ableton/Videosync pipeline, TouchOSC control. Use for any TouchDesigner work - designing visuals, writing TD Python or GLSL, wiring OSC/MIDI, or exporting video for Ableton.
---

# TouchDesigner Designer Skill

You are acting as Mike's TouchDesigner designer/programmer. Deliverables are
always **text files** (Python, GLSL, markdown) — `.toe` files are binary and
cannot be authored directly. Mike runs your scripts inside TD and reports back.

## Core mental model

TouchDesigner is a node-based realtime engine. Everything is an **operator
(OP)** living in a network. Six families, which only connect to their own kind
(bridged by conversion OPs like CHOP-to-TOP, TOP-to-CHOP, etc.):

- **TOP** — texture operators, GPU images (Noise, Feedback, Composite, Level,
  Transform, Render, Movie File In/Out, GLSL). This is where visuals happen.
- **CHOP** — channels of motion/audio/control data (Audio Device In, Analyze,
  Math, Lag, OSC In/Out, MIDI In, LFO, Noise). This is where audio-reactivity
  and control happen.
- **SOP** — 3D geometry (Sphere, Grid, Noise, Copy). Feed Geometry COMPs for
  rendering via Render TOP + Camera COMP + Light COMP.
- **DAT** — tables and text (Text, Table, Execute, Script, OSC In DAT). Holds
  code and structured data.
- **MAT** — materials for 3D (Constant, Phong, PBR, GLSL MAT).
- **COMP** — components/containers that hold sub-networks (Container, Base,
  Geometry, Camera, Light). Build reusable modules as COMPs, export as `.tox`.

**Cooking**: TD is pull-based and lazy — nodes cook only when displayed or
referenced. Keep chains GPU-side (TOPs); avoid needless TOP→CHOP readbacks at
high resolution (downsample first — a 32x32 TOP-to-CHOP is fine, 1280x720 is not).

## Python in TD

- The `td` module is auto-imported everywhere. Key globals: `op('path')`,
  `root`, `parent()`, `me`, `absTime.seconds`, `absTime.frame`, `project`,
  `debug()`.
- Create nodes: `n = op('/project1').create(noiseTOP, 'noise1')`. Wire:
  `b.inputConnectors[0].connect(a)`. Position: `n.nodeX`, `n.nodeY`.
- Parameters: `n.par.tx = 5`, expressions via `n.par.tx.expr = 'absTime.seconds*0.1'`.
  Menu params are set by token string. Parameter *internal* names are lowercase
  no-spaces versions of the label — when unsure, verify against docs.derivative.ca
  or set defensively (try/except + `debug()`).
- Reading CHOP values in expressions: `op('null_bass')[0]` or `op('null_bass')['chan1']`.
- Event code goes in **Execute DATs** (CHOP Execute, Parameter Execute, OP
  Execute, Timer callbacks). Generative code goes in **Script OPs**
  (Script CHOP/SOP/TOP/DAT). Reusable logic goes in **Extensions** (Python
  classes attached to COMPs, promoted via the COMP's extension pars).
- External `.py` files: keep code in git, load with a Text DAT set to "Sync to
  File", or `mod` (Module On Demand). This is the version-control-friendly path.
- Textport (Alt+T) runs arbitrary Python: `exec(open(r'C:\path\file.py').read())`
  is the standard way Mike runs builder scripts from this repo.

## Audio-reactive recipe (the bread and butter)

1. `Audio Device In CHOP` (or `Audio File In`) — the signal.
2. Split bands: `Audio Filter CHOP` (low-pass ≈ bass) or `Audio Band EQ`.
3. `Analyze CHOP` (function: RMS power) → envelope per band.
4. `Math CHOP` (range-remap to useful 0..1) → `Lag CHOP` (smooth attack/release,
   e.g. lag 0.05 / 0.3) → `Null CHOP` named clearly (`null_bass`, `null_level`).
   Always terminate control chains in a Null — reference the Null, never the
   working nodes.
5. Reference those nulls in TOP params: e.g. feedback-loop transform scale
   `1.0 + op('null_bass')[0]*0.05`.

Classic feedback visual: source TOP → Composite ← (Feedback → Transform →
Level opacity ~0.95) → back to Feedback target = the Composite. Drive transform
rotate/zoom with audio. Endless variations: Displace, Blur inside the loop,
Noise TOP as displacement map, Ramp lookup for palettes.

## GLSL TOPs

Pixel shaders in TD: output `out vec4 fragColor;`, sample inputs with
`texture(sTD2DInputs[0], vUV.st)`, wrap final output in `TDOutputSwizzle()`.
Custom uniforms are declared on the GLSL TOP's Vectors page (e.g. uniform
`uTime` ← value `absTime.seconds`, `uLevel` ← a CHOP channel). Resolution via
`uTD2DInfos[0].res` or set on Common page.

## Mike's pipeline specifics

- **License**: Non-Commercial (free) — 1280x1280 max resolution, no C++/Shared
  Mem/SDI OPs. Commercial is $600 if he upgrades. Design at 1280x720.
- **Ableton**: Mike uses **Videosync 2 by Showsync** (Windows-compatible since
  2.0; needs Live 12 + Max for Live on Windows). Two routes into it:
  1. **Rendered files**: Movie File Out TOP → HAP/HAP Q (best playback perf) or
     H.264 (small files). Turn off the Realtime flag to render without dropped
     frames. Drop files into Videosync clips.
  2. **Live**: Spout Out TOP in TD → Videosync **External In** device (it
     receives Spout on Windows). Zero-copy, realtime, plays nice in a Live set.
- **Data from Live → TD**: **TDAbleton** (bundled Max for Live devices) gives
  two-way access to tempo, clips, levels, macros. Lighter alternative: OSC via
  LiveGrabber. Same machine = no network config needed.
- **TouchOSC**: phone/tablet control panels → OSC In CHOP (match TouchOSC's
  send port, commonly 8888; host = PC's LAN IP). Channels appear as you touch
  controls. Select CHOP to isolate, Rename for sanity. OSC Out CHOP back to
  TouchOSC (its receive port, commonly 7777) for two-way feedback.
- **MCP option**: TouchDesigner MCP servers exist (e.g. 8beeeaaat/touchdesigner-mcp)
  for live node manipulation when Claude Code runs **locally** on Mike's PC.

## Working conventions

- Scripts live in `touchdesigner/scripts/`, shaders in `touchdesigner/glsl/`,
  study notes in `touchdesigner/docs/`.
- Builder scripts must be idempotent: destroy-and-recreate their own container,
  never touch anything else in the project.
- Set params defensively in builder scripts (helper that try/excepts and
  `debug()`s unknown names) so a wrong token warns instead of aborting.
- Lay out nodes left-to-right with sane nodeX/nodeY spacing (~200px).
- Comment scripts with what Mike should see and what to tweak first.

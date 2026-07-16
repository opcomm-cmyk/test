# TouchDesigner Fundamentals — Study Notes

## What TouchDesigner is

A node-based, realtime visual programming environment by Derivative. You build
**networks** of **operators (OPs)** that process data every frame. Unlike After
Effects (timeline, offline render), TD is a live engine — it renders at
framerate, forever, and reacts to inputs (audio, MIDI, OSC, sensors) in real
time. That's why it pairs so well with music.

## The six operator families

| Family | Data | Typical use |
|--------|------|-------------|
| **TOP** | GPU textures (images) | All 2D visuals: noise, feedback, compositing, video in/out, shaders |
| **CHOP** | Channels (arrays of samples) | Audio, LFOs, envelopes, OSC/MIDI, control signals |
| **SOP** | 3D geometry (points/prims) | Meshes, instancing sources, procedural geometry |
| **DAT** | Text & tables | Python code, config tables, OSC/MIDI message logs |
| **MAT** | Materials | Shading 3D geometry (Phong, PBR, GLSL) |
| **COMP** | Components | Containers holding sub-networks; UI panels; 3D objects (Geometry, Camera, Light) |

Rules of thumb:
- Wires connect only within a family. Bridges: `CHOP to TOP`, `TOP to CHOP`,
  `DAT to CHOP`, `SOP to DAT`, etc.
- Besides wires, any parameter can **reference** any operator via Python
  expressions — this is how a CHOP drives a TOP's parameter.
- COMPs nest networks. Build every reusable module inside a Container or Base
  COMP; export/import as `.tox` files (these are shareable and text-adjacent —
  the unit of reuse, since `.toe` project files are monolithic binaries).

## Cooking (the execution model)

TD is **pull-based and lazy**: an operator "cooks" (recomputes) only when
something downstream needs it this frame — a viewer, an export, a reference.
Consequences:

- Dead branches cost nothing.
- A single always-cooking node (e.g. a Noise TOP with an animated param) makes
  its whole downstream chain cook every frame.
- Performance debugging = finding what cooks unnecessarily
  (middle-click nodes for cook times; Performance Monitor for the full picture).

## Performance instincts

- Stay on the GPU: TOP→TOP chains are nearly free; TOP→CHOP readbacks stall the
  pipeline — if you must analyze an image, downsample it first (e.g. 32x32).
- Resolution is the #1 cost lever in TOP chains. Set it once, early — most TOPs
  inherit input resolution.
- Terminate control chains in **Null CHOPs** and reference the null. It
  decouples your references from your working nodes so you can re-plumb freely.
- `Lag CHOP` / `Filter CHOP` smooth jittery control signals (audio envelopes,
  OSC from a phone) — nearly every control signal wants smoothing.

## The audio-reactive pattern (memorize this)

```
Audio Device In CHOP          (the live signal — pick the device/loopback)
  └─ Audio Filter CHOP        (low-pass → "bass"; or Audio Band EQ for bands)
      └─ Analyze CHOP         (RMS power → an envelope)
          └─ Math CHOP        (remap raw RMS to a useful 0..1 range)
              └─ Lag CHOP     (fast attack, slow release: e.g. 0.05 / 0.3)
                  └─ Null CHOP  ← name it (null_bass) and reference THIS
```

Then in any TOP parameter: `1.0 + op('null_bass')[0] * 0.05`.

## The feedback-loop pattern (instant "wow")

```
source TOP (Noise / Render / video)
   └─ Composite TOP  ◄──────────────┐
         └─ (display / out)         │
   Feedback TOP (target=Composite)  │
   └─ Transform TOP (tiny rotate+zoom)
       └─ Level TOP (opacity ≈ 0.95) ┘  → wired into Composite input 2
```

Each frame the previous output is transformed, faded, and stacked under the new
frame — trails, tunnels, smears. Drive the Transform's rotate/zoom and the
Level's opacity with audio nulls and it becomes alive. Put a Displace or Blur
inside the loop for liquid/organic motion.

## 3D in 60 seconds

`Geometry COMP` (contains SOPs) + `Camera COMP` + `Light COMP` → `Render TOP`.
The Render TOP output is just a TOP — feed it into the same feedback/composite
toolkit as any 2D source. **Instancing** (on the Geometry COMP) turns one mesh
into thousands, positioned by CHOP/TOP/DAT data — the workhorse of generative
3D in TD.

## License realities (Mike's setup)

- **Non-Commercial (free)**: full node library minus Pro OPs (C++, Shared Mem,
  SDI), **max 1280x1280 resolution**, keys are per-machine. No time limit.
- **Commercial ($600)**: full resolution, commercial use.
- Practical: design and learn at **1280x720** — nothing about the craft
  changes at higher res, so the free version is a genuinely good school.

# TouchDesigner → Ableton Live (Videosync) Pipeline — Study Notes

Mike's paid Ableton video plugin is **Videosync 2 by Showsync**
(videosync.showsync.com) — "the visual engine for Ableton Live". It treats
video like audio inside Live: video clips in Session/Arrangement, warped and
launched like audio clips, with Max for Live video devices as "instruments"
and "effects".

Platform note: Videosync was Mac-only for years; **version 2.0 (Sept 2024)
added Windows support**. On Windows it needs **Live 12 + Max for Live
(Max 8.6+)**. Worth checking Mike's Live version.

## Three ways to get TD visuals into Live

### Route 1 — Render movie files (simplest, most reliable)

TouchDesigner's **Movie File Out TOP** records any TOP stream to disk.

- **Codecs**: H.264/H.265 (GPU-encoded, small files), **HAP / HAP Q**
  (GPU-decoded, the VJ standard — best scrubbing/looping playback performance,
  bigger files), NotchLC, ProRes, Animation.
- For Videosync clip playback, **HAP** is the pro choice; H.264 is fine to
  start and much smaller.
- **Non-realtime rendering**: turn off the Realtime flag (top of the TD UI) —
  TD renders every frame without drops, however long each takes. This is how
  you export clean loops even of heavy networks.
- Loop-friendly export: render bar-synced durations (e.g. 8 bars at your
  track's BPM → duration = 8 * 4 * 60/BPM seconds) so clips warp cleanly
  in Live.
- Free-license note: exports cap at 1280x1280 like everything else. 1280x720
  loops are perfectly serviceable in a live set.

Workflow: build visual → Movie File Out TOP → record toggle on/off → drop the
file into a Videosync track in Live → warp/launch like audio.

### Route 2 — Live video via Spout (realtime, the fun one)

**Spout** is Windows' GPU texture-sharing protocol (Syphon on macOS). Zero-copy,
zero-latency video between apps on the same machine.

- TD side: **Spout Out TOP** (Syphon Spout Out) — name the sender.
- Live side: Videosync's **External In** device receives Spout/Syphon sources
  and treats the incoming stream like any Videosync instrument — composite it,
  effect it, mix it with clips.
- Result: TD generates reactive visuals live; Ableton mixes/places them in the
  set. Audio-reactive TD + clip-based Videosync content layered together.

### Route 3 — Data the other way: Ableton → TD

To make TD visuals *follow the music* precisely (not just listen to a mic):

- **TDAbleton** (ships with TD): a set of Max for Live devices + TD components
  giving two-way access to almost everything in a Live set — tempo, song
  position, clip state, track levels, device parameters, rack macros. Same
  machine = zero config; the tdAbleton component just connects.
- Lighter alternatives: **LiveGrabber** (free M4L, OSC senders) or
  **ricolivetd** for simple note/automation → OSC.
- Or route Ableton's audio into TD directly (Audio Device In CHOP with a
  loopback/virtual cable, or TDAbleton's audio analyzer device) for the
  envelope-follower approach.

## The full loop Mike is aiming at

```
Ableton Live 12 ──(TDAbleton: tempo, levels, macros)──► TouchDesigner
      ▲                                                      │
      │                                                      ▼
  Videosync ◄──(Spout live)── or ◄──(HAP/H.264 files)── visuals
      │
      ▼
  projector / recording                    TouchOSC (phone) ──OSC──► TD params
```

Start with Route 1 (files) — it works today with zero moving parts. Add
TDAbleton for musical sync, then Spout for live performance, then TouchOSC as
the hands-on controller.

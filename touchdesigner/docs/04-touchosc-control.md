# TouchOSC → TouchDesigner — Study Notes

TouchOSC turns Mike's phone/tablet into a wireless control surface. TD speaks
OSC natively via CHOPs — this is a 5-minute setup.

## Setup

1. **Same network**: phone and PC on the same Wi-Fi/LAN.
2. **TouchOSC** → Connections → OSC: set **Host** to the PC's LAN IP
   (find it: `ipconfig` → IPv4). Common convention: **Send Port 8888**,
   **Receive Port 7777**.
3. **TD**: drop an **OSC In CHOP**, set Network Port to **8888**, Active on.
4. Touch a control in TouchOSC → a channel appears in the OSC In CHOP, named
   by its OSC address (e.g. `/1/fader1`).

## Wiring controls to parameters

```
OSC In CHOP → Select CHOP (channel: */fader1) → Math CHOP (range) → Lag CHOP → Null CHOP (null_fader1)
```

Then any parameter: `op('null_fader1')[0]`. Same discipline as audio: isolate
with Select, remap with Math, smooth with Lag, terminate in a named Null.

Useful OSC In CHOP parameters:
- **OSC Address Scope** — include/exclude patterns (e.g. drop accelerometer
  spam: `^*accxyz*`).
- **Queued** — enable to avoid dropped messages under load.

## Two-way (feedback to the phone)

**OSC Out CHOP** → Network Address = phone's IP, Port = TouchOSC's *receive*
port (7777). Rename channels to match the control addresses (Rename CHOP:
`/1/fader1`) and TouchOSC moves its own controls — so the panel reflects
preset recalls or automation.

## Design notes for Mike's rig

- Build one TouchOSC page per "instrument": XY pad for the feedback transform
  (rotate/zoom), faders for intensity/decay/palette, toggles for scene
  switches.
- In TD, keep a single `osc_control` Base COMP that owns the OSC In and
  publishes clean named nulls — every visual references those nulls, so
  remapping the panel never breaks the visuals.
- TouchOSC's newer editor also does MIDI-over-network; OSC is preferred for TD
  (named addresses, floats, no 7-bit quantization).

# build_audio_reactive_starter.py
#
# Builds a complete audio-reactive feedback visual inside /project1,
# self-contained in a container named 'audio_reactive'. Safe to re-run:
# it destroys and rebuilds ONLY its own container.
#
# HOW TO RUN (inside TouchDesigner):
#   1. Open the Textport:  Alt+T  (or Dialogs > Textport and DATs)
#   2. Type (adjust the path to wherever you cloned this repo):
#        exec(open(r'C:\Users\Mike\Documents\projects\Touch Designer\repo\touchdesigner\scripts\build_audio_reactive_starter.py').read())
#   3. Dive into /project1/audio_reactive (double-click it) to see the network.
#
# WHAT YOU SHOULD SEE:
#   A colorful noise field smearing into rotating feedback trails that pump
#   with the bass of whatever audio device 'audio_in' is listening to.
#
# AUDIO NOTE:
#   'audio_in' listens to your default input device (usually the mic).
#   To react to Ableton/system audio, either enable "Stereo Mix"/a loopback
#   driver (e.g. VB-Audio Cable) and pick it on audio_in's Device parameter,
#   or later use TDAbleton to pull levels straight from Live.
#
# KNOBS TO PLAY WITH FIRST:
#   decay.par.opacity      (0.90 = short trails ... 0.99 = long smears)
#   xform_loop rotate/scale expressions (the motion of the feedback)
#   range_bass fromrange2  (sensitivity: lower = more reactive)
#   noise_src period/type  (the character of the source texture)


def setpar(o, name, val):
    """Set a parameter if it exists; warn instead of crash on a bad token."""
    p = getattr(o.par, name, None)
    if p is None:
        debug('missing par:', o.path, name)
        return
    try:
        p.val = val
    except Exception as e:
        debug('could not set', o.path, name, e)


def setexpr(o, name, expr):
    p = getattr(o.par, name, None)
    if p is None:
        debug('missing par:', o.path, name)
        return
    try:
        p.expr = expr
    except Exception as e:
        debug('could not set expr', o.path, name, e)


def build():
    proj = op('/project1')
    if proj is None:
        debug('No /project1 found — adjust the path in build() for your project.')
        return

    old = proj.op('audio_reactive')
    if old is not None:
        old.destroy()

    c = proj.create(containerCOMP, 'audio_reactive')
    c.nodeX, c.nodeY = 0, -400

    X = 200  # horizontal node spacing

    # ---------------- audio analysis chain (bass envelope) ----------------
    audio = c.create(audiodeviceinCHOP, 'audio_in')
    audio.nodeX, audio.nodeY = 0, -300

    fbass = c.create(audiofilterCHOP, 'filter_bass')
    fbass.nodeX, fbass.nodeY = X, -300
    setpar(fbass, 'filter', 'lowpass')
    setpar(fbass, 'cutofflog', 120)          # Hz — the bass band
    fbass.inputConnectors[0].connect(audio)

    abass = c.create(analyzeCHOP, 'analyze_bass')
    abass.nodeX, abass.nodeY = X * 2, -300
    setpar(abass, 'function', 'rms')         # RMS power envelope
    abass.inputConnectors[0].connect(fbass)

    rbass = c.create(mathCHOP, 'range_bass')
    rbass.nodeX, rbass.nodeY = X * 3, -300
    setpar(rbass, 'fromrange1', 0.0)
    setpar(rbass, 'fromrange2', 0.15)        # sensitivity: raw RMS mapped to 0..1
    setpar(rbass, 'torange1', 0.0)
    setpar(rbass, 'torange2', 1.0)
    rbass.inputConnectors[0].connect(abass)

    lbass = c.create(limitCHOP, 'limit_bass')
    lbass.nodeX, lbass.nodeY = X * 4, -300
    setpar(lbass, 'type', 'clamp')
    setpar(lbass, 'min', 0.0)
    setpar(lbass, 'max', 1.0)
    lbass.inputConnectors[0].connect(rbass)

    gbass = c.create(lagCHOP, 'lag_bass')
    gbass.nodeX, gbass.nodeY = X * 5, -300
    setpar(gbass, 'lag1', 0.05)              # fast attack
    setpar(gbass, 'lag2', 0.30)              # slow release
    gbass.inputConnectors[0].connect(lbass)

    nbass = c.create(nullCHOP, 'null_bass')
    nbass.nodeX, nbass.nodeY = X * 6, -300
    nbass.inputConnectors[0].connect(gbass)

    # ---------------- visual chain (feedback loop) ----------------
    noise = c.create(noiseTOP, 'noise_src')
    noise.nodeX, noise.nodeY = 0, 0
    setpar(noise, 'outputresolution', 'custom')
    setpar(noise, 'resolutionw', 1280)       # free-license ceiling is 1280x1280
    setpar(noise, 'resolutionh', 720)
    setpar(noise, 'mono', False)             # RGB noise = free color palette
    setexpr(noise, 'tz', 'absTime.seconds*0.05')   # slow evolution

    comp = c.create(compositeTOP, 'comp_loop')
    comp.nodeX, comp.nodeY = X * 3, 0
    setpar(comp, 'operand', 'add')

    fb = c.create(feedbackTOP, 'feedback1')
    fb.nodeX, fb.nodeY = 0, -150
    setpar(fb, 'top', 'comp_loop')           # loop closes here

    xform = c.create(transformTOP, 'xform_loop')
    xform.nodeX, xform.nodeY = X, -150
    setexpr(xform, 'rotate', '0.2 + op("null_bass")[0]*2.0')
    setexpr(xform, 'sx', '1.002 + op("null_bass")[0]*0.01')
    setexpr(xform, 'sy', '1.002 + op("null_bass")[0]*0.01')

    decay = c.create(levelTOP, 'decay')
    decay.nodeX, decay.nodeY = X * 2, -150
    setpar(decay, 'opacity', 0.96)           # trail length lives here

    # wire the loop: noise -> comp[0];  feedback -> xform -> decay -> comp[1]
    comp.inputConnectors[0].connect(noise)
    xform.inputConnectors[0].connect(fb)
    decay.inputConnectors[0].connect(xform)
    comp.inputConnectors[1].connect(decay)

    hue = c.create(hsvadjustTOP, 'hue_drift')
    hue.nodeX, hue.nodeY = X * 4, 0
    setexpr(hue, 'hueoffset', '(absTime.seconds*8) % 360')
    hue.inputConnectors[0].connect(comp)

    final = c.create(nullTOP, 'null_final')
    final.nodeX, final.nodeY = X * 5, 0
    final.inputConnectors[0].connect(hue)
    final.viewer = True

    out = c.create(outTOP, 'out1')
    out.nodeX, out.nodeY = X * 6, 0
    out.inputConnectors[0].connect(final)

    # ---------------- movie export (off by default) ----------------
    rec = c.create(moviefileoutTOP, 'record')
    rec.nodeX, rec.nodeY = X * 6, -150
    setpar(rec, 'file', 'render/audio_reactive.0.mp4')
    rec.inputConnectors[0].connect(final)
    # To export: toggle record.par.record = True, let it run, toggle off.
    # For flawless frames on heavy networks, turn OFF the Realtime flag
    # (top of the TD window) while recording. For Videosync clips, consider
    # switching the codec parameter to HAP.

    # show the result on the container itself
    setpar(c, 'top', 'null_final')

    # in-network usage notes
    readme = c.create(textDAT, 'README')
    readme.nodeX, readme.nodeY = 0, 150
    readme.text = (
        "AUDIO-REACTIVE FEEDBACK STARTER\n"
        "- audio_in listens to the default input device; change its Device\n"
        "  parameter to a loopback (e.g. VB-Audio Cable) to react to Ableton.\n"
        "- null_bass is the clean 0..1 bass envelope; reference it anywhere:\n"
        "      op('null_bass')[0]\n"
        "- Trail length: decay.opacity | Motion: xform_loop | Look: noise_src\n"
        "- Record a clip: toggle 'record' (Movie File Out TOP), Realtime off\n"
        "  for perfect frames. Files land in the project's render/ folder.\n"
    )

    debug('audio_reactive built OK — dive in and press play.')


build()

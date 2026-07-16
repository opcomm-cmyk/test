# Python in TouchDesigner — Study Notes

TD embeds a full Python 3 interpreter; the `td` module is auto-imported in
every script context. Python is how Claude "programs" TD without opening the
GUI: builder scripts, callbacks, extensions, expressions.

## Where Python lives

| Context | What it's for |
|---------|---------------|
| **Parameter expressions** | One-liners evaluated per cook: `absTime.seconds*0.1`, `op('null_bass')[0]` |
| **Textport** (Alt+T) | Interactive console. Run repo scripts: `exec(open(r'C:\...\script.py').read())` |
| **Execute DATs** | Event callbacks: CHOP Execute (channel changed), Parameter Execute, OP Execute, Execute (frame start), Timer callbacks |
| **Script OPs** | A CHOP/SOP/TOP/DAT whose output is computed by your Python each cook |
| **Extensions** | Python classes attached to COMPs — the "real software" layer for reusable components |
| **Text DAT + Sync to File** | Keeps a DAT mirrored to an external `.py` on disk — the git-friendly bridge |

## Core API cheat sheet

```python
op('/project1/noise1')      # absolute path
op('noise1')                # relative to current component
parent()                    # containing COMP
root                        # the root component "/"
me                          # the operator this script lives in
absTime.seconds, absTime.frame
debug('msg', value)         # print with source location (better than print)

# Create / destroy / wire
n = op('/project1').create(noiseTOP, 'noise1')
n.destroy()
b.inputConnectors[0].connect(a)     # wire a → b's first input
n.nodeX, n.nodeY = 200, 0           # layout position
n.viewer = True                      # node viewer on

# Parameters
n.par.tx = 5                        # set value
n.par.tx.expr = 'absTime.seconds'   # set expression (mode switches automatically)
n.par.resolutionw = 1280            # internal names: lowercase, no spaces
n.pars('t?')                        # wildcard lookup: tx, ty, tz
# Menu params take token strings: comp.par.operand = 'add'

# Reading CHOPs
op('null_bass')[0]                  # first channel, current value
op('null_bass')['level']            # by channel name
op('pattern1').numpyArray()         # bulk data as numpy
```

Gotcha: parameter **internal names** are the lowercase label with spaces
removed, but not always guessable ('Cutoff Frequency' → `cutofflog`). When
writing builder scripts, verify against docs.derivative.ca or set defensively.

## Builder-script pattern (how this repo delivers networks)

Since `.toe` files are binary, Claude ships Python that *constructs* the
network. Conventions used in `touchdesigner/scripts/`:

```python
def setpar(o, name, val):
    """Set a parameter if it exists; warn instead of crash on bad tokens."""
    p = getattr(o.par, name, None)
    if p is None:
        debug('missing par:', o.path, name)
        return
    try:
        p.val = val
    except Exception as e:
        debug('could not set', o.path, name, e)
```

- Idempotent: the script destroys and recreates **its own container only**.
- Everything is namespaced inside one Container COMP so it can't stomp on
  Mike's work.
- Node positions laid out left→right, ~200px apart, so the network reads
  like a diagram when opened.

## Extensions (for later, when components grow up)

```python
class AudioReactorExt:
    def __init__(self, ownerComp):
        self.ownerComp = ownerComp

    def SetIntensity(self, v):       # Capitalized = promoted, callable as
        op('level1').par.opacity = v # parent.AudioReactor.SetIntensity(0.5)
```

Attach on the COMP's Extension parameters; access via `ext.AudioReactorExt` or
promoted names. This is the pattern for building Mike a reusable "instrument"
library over time.

## Module On Demand (`mod`) — external code

`mod.utils.myfunc()` imports `utils` from a Text DAT (or synced file) at
runtime. Combined with "Sync to File" Text DATs pointing at this repo's `.py`
files, TD picks up Claude's edits on save — the tightest edit loop available
without an MCP server.

## The MCP upgrade path

If Claude Code runs **locally** on Mike's PC, a TouchDesigner MCP server
(e.g. `8beeeaaat/touchdesigner-mcp`) lets Claude create/wire/inspect nodes in
the live TD process directly — no copy-paste. Worth setting up once the
script-based workflow feels limiting.

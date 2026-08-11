# Genre Cartography — four models of the genre space

An interactive instrument for testing **which mental model of music-genre
space rings true**. The same 53 test genres are portrayed by four different
organizing principles, side by side; pick a genre, compare its four
portraits, and vote for the model that reads it best.

Open `viz/index.html` in any browser — it is fully self-contained (no
network, no build tools needed at view time).

## The four models

| # | Panel | Organizing principle | Data source |
|---|-------|---------------------|-------------|
| I | **Constellation** | Obsidian-style force graph: genres as nodes, similarity/descent as links | [regorxxx/Music-Graph](https://github.com/regorxxx/Music-Graph) — all 767 styles, 1,924 links, positioned by the graph's own distance weights |
| II | **Terrain** | Continuous 2-D acoustic map: up = mechanical/electric, down = organic, left = denser/atmospheric, right = spikier/bouncier | [Every Noise at Once](https://everynoise.com) positions (Glenn McDonald), 6,132 genres, via the scraped snapshot in [ben-tanen/spotify-genre-map](https://github.com/ben-tanen/spotify-genre-map) (May 2023) |
| III | **Taxonomy** | Strict hierarchy / mindmap: music → supercluster → cluster → supergenre → genre | Music-Graph's supergenre matrices |
| IV | **Phylogeny** | Evolutionary descent over time: x = year of emergence, curves = parent → child | Curated table in `scripts/build_dataset.py` (mainstream music-history consensus, cross-checked against musicmap.info and Wikipedia genre articles; every genre carries a one-line sourceable note shown on hover) |

Family colors are constant across all four views (8 validated categorical
hues + neutral for Song Traditions), so a genre keeps its identity as you
move between models.

## Using it

- **Select** a genre from the left rail, the search box, or by clicking any
  labeled node in any panel. The selection cross-highlights in all four views
  (ancestor chain in IV, root path in III, direct links in I).
- **Pan/zoom** panels I and II (drag + wheel); zoom in far enough on the
  Terrain and every background genre names itself. **⤢** maximizes a panel.
- **Vote** in the bottom bar: "which model reads this genre most true?"
  Rate each model overall with the 5 dots in its header; add notes with ✎.
- **Export verdict** (top right) produces a markdown summary of votes,
  ratings, and notes — paste it back to Claude to drive the next iteration.
  Verdicts persist in the browser's localStorage.

## Rebuilding

```
node  scripts/extract_musicgraph.js   # Music-Graph JS descriptors -> data/musicgraph.json
python3 scripts/build_dataset.py      # + data/enao-genres.csv + curated table -> data/dataset.json
node  scripts/bake_layout.js          # deterministic force layout -> data/graph-layout.json
python3 scripts/assemble_page.py      # inject data into viz/template.html -> viz/index.html
```

`extract_musicgraph.js` expects a clone of Music-Graph next to it (see the
path at the top of the script); the extracted JSON is committed, so the
other three steps run standalone.

## Data provenance & accuracy notes

- **Music-Graph** (I, III): community-curated similarity graph built for
  foobar2000 playlist tooling; node colors in panel I are the project's own
  `map_colors`. Its "origin" links are kinship (they mix ancestors and
  descendants), which is why panel IV uses a separately curated, *directed*
  descent table instead.
- **Every Noise at Once** (II): algorithmic positions from Spotify audio
  analysis. The site stopped updating in late 2023, so this is a frozen
  snapshot; axes here are normalized to the panel, preserving ordering and
  the axis semantics but not the original aspect ratio.
- **Curated phylogeny** (IV): years mark emergence as a *named, recognized
  scene*, which is inherently ±a few years; parents list primary influences
  only. Corrections welcome — edit `TEST_GENRES` in
  `scripts/build_dataset.py` and rebuild.
- Candidate sources evaluated but not (yet) wired in: FMA `genres.csv`
  hierarchy, voltraco/genres categorized list, AcousticBrainz multi-source
  genre annotations (interesting for a future "who disagrees about this
  genre?" panel).

#!/usr/bin/env node
// Bake a deterministic force-directed layout for the full Music-Graph
// (styles + supergenre hubs) so the viz page loads with a stable layout.
// Reads  data/musicgraph.json  ->  writes data/graph-layout.json
const fs = require('fs');
const path = require('path');

const DATA = path.join(__dirname, '..', 'data');
const mg = JSON.parse(fs.readFileSync(path.join(DATA, 'musicgraph.json'), 'utf8'));

// Deterministic PRNG (mulberry32) — same layout on every run.
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rand = mulberry32(20260811);

// ---------------------------------------------------------------- nodes
const nodes = new Map(); // name -> {id, name, kind, supergenre}
function addNode(name, kind) {
  if (!nodes.has(name)) nodes.set(name, { name, kind, supergenre: null });
  return nodes.get(name);
}

const styleToSupergenre = new Map();
for (const [sg, styles] of mg.style_supergenre) {
  addNode(sg, 'hub');
  for (const s of styles || []) {
    addNode(s, 'style');
    if (!styleToSupergenre.has(s)) styleToSupergenre.set(s, sg);
  }
}
// Styles that appear only in cluster/origin matrices.
for (const key of ['style_cluster', 'style_primary_origin', 'style_secondary_origin']) {
  for (const [parent, children] of mg[key]) {
    addNode(parent, nodes.get(parent)?.kind || 'style');
    for (const c of children || []) addNode(c, nodes.get(c)?.kind || 'style');
  }
}
for (const [name, n] of nodes) n.supergenre = styleToSupergenre.get(name) || (n.kind === 'hub' ? name : null);

// ---------------------------------------------------------------- edges
// Distances follow Music-Graph's own weights (smaller = closer).
const W = mg.weights;
const edges = [];
const seen = new Set();
function addEdge(a, b, type, dist) {
  if (a === b || !nodes.has(a) || !nodes.has(b)) return;
  const k = a < b ? a + '|' + b : b + '|' + a;
  if (seen.has(k)) return;
  seen.add(k);
  edges.push({ a, b, type, dist });
}

for (const [sg, styles] of mg.style_supergenre)
  for (const s of styles || []) addEdge(s, sg, 'membership', W.intra_supergenre);
for (const [parent, children] of mg.style_cluster)
  for (const c of children || []) addEdge(parent, c, 'cluster', W.cluster);
for (const [parent, children] of mg.style_primary_origin)
  for (const c of children || []) addEdge(parent, c, 'origin', W.primary_origin);
for (const [parent, children] of mg.style_secondary_origin)
  for (const c of children || []) addEdge(parent, c, 'origin2', W.secondary_origin);
// Hub-to-hub cohesion: supergenres grouped in the same cluster attract.
for (const [, sgs] of mg.style_supergenre_cluster) {
  const list = (sgs || []).filter((s) => nodes.has(s));
  for (let i = 0; i < list.length; i++)
    for (let j = i + 1; j < list.length; j++)
      addEdge(list[i], list[j], 'hubcluster', W.supergenre_cluster * 4);
}

const names = [...nodes.keys()];
const idx = new Map(names.map((n, i) => [n, i]));
const N = names.length;
console.log(`${N} nodes, ${edges.length} edges`);

// ---------------------------------------------------------------- forces
// Init: hubs on a big circle, styles jittered near their hub.
const hubs = names.filter((n) => nodes.get(n).kind === 'hub');
const hubAngle = new Map(hubs.map((h, i) => [h, (i / hubs.length) * Math.PI * 2]));
const R = 1400;
const px = new Float64Array(N), py = new Float64Array(N);
names.forEach((n, i) => {
  const node = nodes.get(n);
  const anchor = node.kind === 'hub' ? n : node.supergenre;
  const a = anchor && hubAngle.has(anchor) ? hubAngle.get(anchor) : rand() * Math.PI * 2;
  const r = node.kind === 'hub' ? R : R + (rand() - 0.5) * 500;
  px[i] = Math.cos(a) * r + (rand() - 0.5) * 220;
  py[i] = Math.sin(a) * r + (rand() - 0.5) * 220;
});

const E = edges.map((e) => ({ i: idx.get(e.a), j: idx.get(e.b), rest: 30 + e.dist * 2.2 }));
const degree = new Float64Array(N);
for (const e of E) { degree[e.i]++; degree[e.j]++; }

const ITER = 600;
for (let it = 0; it < ITER; it++) {
  const t = 1 - it / ITER;
  const fx = new Float64Array(N), fy = new Float64Array(N);
  // Repulsion (O(n^2), fine offline).
  for (let i = 0; i < N; i++) {
    for (let j = i + 1; j < N; j++) {
      let dx = px[i] - px[j], dy = py[i] - py[j];
      let d2 = dx * dx + dy * dy + 0.01;
      if (d2 > 640000) continue; // cutoff 800px
      const f = 16000 / d2;
      const d = Math.sqrt(d2);
      dx /= d; dy /= d;
      fx[i] += dx * f; fy[i] += dy * f;
      fx[j] -= dx * f; fy[j] -= dy * f;
    }
  }
  // Springs.
  for (const e of E) {
    let dx = px[e.j] - px[e.i], dy = py[e.j] - py[e.i];
    const d = Math.sqrt(dx * dx + dy * dy) + 0.01;
    const f = (d - e.rest) * 0.012;
    dx /= d; dy /= d;
    fx[e.i] += dx * f * d * 0.02 + dx * f;
    fy[e.i] += dy * f * d * 0.02 + dy * f;
    fx[e.j] -= dx * f * d * 0.02 + dx * f;
    fy[e.j] -= dy * f * d * 0.02 + dy * f;
  }
  // Gentle centering.
  for (let i = 0; i < N; i++) {
    fx[i] -= px[i] * 0.0012;
    fy[i] -= py[i] * 0.0012;
    const step = Math.min(18, Math.hypot(fx[i], fy[i])) * (0.25 + 0.75 * t);
    const mag = Math.hypot(fx[i], fy[i]) + 0.001;
    px[i] += (fx[i] / mag) * step;
    py[i] += (fy[i] / mag) * step;
  }
}

const colorOf = new Map((mg.map_colors || []).map(([n, c]) => [n, c]));
const out = {
  nodes: names.map((n, i) => {
    const node = nodes.get(n);
    return {
      name: n,
      label: n.replace(/_supergenre$/, ''),
      kind: node.kind,
      sg: node.supergenre,
      deg: degree[i],
      color: colorOf.get(n) || colorOf.get(node.supergenre) || null,
      x: Math.round(px[i] * 10) / 10,
      y: Math.round(py[i] * 10) / 10,
    };
  }),
  edges: edges.map((e) => [idx.get(e.a), idx.get(e.b), e.type]),
};
fs.writeFileSync(path.join(DATA, 'graph-layout.json'), JSON.stringify(out));
console.log('wrote data/graph-layout.json',
  Math.round(fs.statSync(path.join(DATA, 'graph-layout.json')).size / 1024) + 'KB');

// Extract Music-Graph descriptor matrices to JSON
const fs = require('fs');
const vm = require('vm');

const src = fs.readFileSync('Music-Graph/main/music_graph/music_graph_descriptors_xxx.js', 'utf8');
const ctx = {
  asciify: (s) => s,
  console,
  Set,
  Map,
  module: { exports: {} },
  require: () => ({}),
};
vm.createContext(ctx);
// The file declares `const music_graph_descriptors = {...}` then runs an IIFE.
// Append an export hook so we can read it out of the context.
vm.runInContext(src + '\n; globalThis.__out = music_graph_descriptors;', ctx);

const d = ctx.__out;
const pick = (k) => (d[k] || []).map(([parent, children]) => [parent, children]);

const out = {
  style_supergenre_supercluster: pick('style_supergenre_supercluster'),
  style_supergenre_cluster: pick('style_supergenre_cluster'),
  style_supergenre: pick('style_supergenre'),
  style_cluster: pick('style_cluster'),
  style_primary_origin: pick('style_primary_origin'),
  style_secondary_origin: pick('style_secondary_origin'),
  style_weak_substitutions: pick('style_weak_substitutions'),
  style_substitutions: pick('style_substitutions'),
  map_colors: (d.map_colors || []).map(([node, color]) => [node, color]),
  weights: {
    primary_origin: d.primary_origin,
    secondary_origin: d.secondary_origin,
    weak_substitutions: d.weak_substitutions,
    cluster: d.cluster,
    intra_supergenre: d.intra_supergenre,
    supergenre_cluster: d.supergenre_cluster,
    supergenre_supercluster: d.supergenre_supercluster,
    inter_supergenre: d.inter_supergenre,
  },
};
fs.writeFileSync('musicgraph.json', JSON.stringify(out));
console.log('supergenres:', out.style_supergenre.length,
  '| clusters:', out.style_cluster.length,
  '| primary origins:', out.style_primary_origin.length,
  '| secondary origins:', out.style_secondary_origin.length);

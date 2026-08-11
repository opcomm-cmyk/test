#!/usr/bin/env python3
"""Inject data/dataset.json + data/graph-layout.json into viz/template.html
-> viz/index.html (fully self-contained page)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

def slurp_json(name):
    with open(os.path.join(ROOT, 'data', name)) as f:
        # compact re-dump; escape </script> so inline embedding is safe
        return json.dumps(json.load(f), separators=(',', ':')).replace('</', '<\\/')

tpl = open(os.path.join(ROOT, 'viz', 'template.html')).read()
assert '/*__DATASET__*/' in tpl and '/*__LAYOUT__*/' in tpl
out = tpl.replace('/*__DATASET__*/', slurp_json('dataset.json'))
out = out.replace('/*__LAYOUT__*/', slurp_json('graph-layout.json'))
path = os.path.join(ROOT, 'viz', 'index.html')
with open(path, 'w') as f:
    f.write(out)
print(f"wrote viz/index.html ({os.path.getsize(path)//1024} KB)")

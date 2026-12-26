"""Build web/graph.json and web/index.html from tree.txt and links.txt.  Usage: python3 taxonomy/build.py"""
import json, re, sys
from pathlib import Path
here = Path(__file__).parent; web = here.parent / 'web'
# GitHub guesses a repo's language from file sizes; these guesses are wrong or unhelpful for the filter
LANG = {n: l for l, ns in {
    'Python': 'PyBoolNet|VesSAP|PyNN|neuron_reduce|HAMUX|NeuralPlayground|tensortools|OASIS|AMICO|fMRIPrep|AutoRA|speechBCI|nejm-brain-to-text|MEArec|ArviZ|FlyBrainLab|Connectome Mapper 3|Ethoscope|AlphaPept|hBayesDM',
    'MATLAB': 'cbm|ISETBio|BCILAB|NIRS Brain AnalyzIR|BrainNet Viewer', 'R': 'lme4|nlmixr2', 'C++': 'openSMILE|CasADi|cuSNN|SpikeGLX|Lab Streaming Layer', 'Java': 'Fiji|OpenBCI GUI', 'NMODL': 'ICGenealogy channels|Hay L5b pyramidal cell|Blue Brain showcase',
    'Hardware': 'Open Ephys acquisition board|ONIX|BioAmp EXG Pill|UCLA Miniscope V4|FED3|Apollo implant|Cyclops|PUMA|UC2|MINI2P|Pulse Pal|Cerebro',
    'Data or list': 'CNO|SNIRF|NWB schema|Electrophysiology data list|Electrophysiology software list|EEG-Datasets|awesome-neuroscience|Open computational neuroscience resources|awesome-connectomics|awesome-fly|awesome-neuroimaging|awesome-bci|awesome-computational-neuroscience|awesome-neural-geometry|imaging_tools|Computational Cognitive Neuroscience|ModelDB|Open Source Brain|NeuroMorpho.Org|Channelpedia|awesome_neuropixels|Open Neuromorphic|Event-based vision resources|PRIME-RE|Cell Ontology|Brain Data Standards Ontology|NIF Ontology|Speech health datasets|Natural Stories'}.items() for n in ns.split('|')}
nodes, ids, stack, errs = [{'n': 'Neuroscience', 'p': -1, 'd': 0, 'a': [], 't': ''}], {}, [0], []
for ln, raw in enumerate((here / 'tree.txt').read_text().splitlines(), 1):
    if not raw.strip() or raw.startswith('#'): continue
    m = re.match(r'^( *)(.+?)(?: \[(.+?)\])?(?: : (.+))?$', raw)
    ind, name, al, note = m.groups(); d = len(ind) // 2 + 1
    if len(ind) % 2 or d > len(stack): errs.append(f'line {ln}: bad indent'); continue
    if name.lower() in ids: errs.append(f'line {ln}: duplicate "{name}"')
    stack = stack[:d]; ids[name.lower()] = len(nodes)
    nodes.append({'n': name, 'p': stack[-1], 'd': d, 'a': [x.strip() for x in al.split(';')] if al else [], 't': note or ''})
    stack.append(len(nodes) - 1)
links = []
for ln, raw in enumerate((here / 'links.txt').read_text().splitlines(), 1):
    if not raw.strip() or raw.startswith('#'): continue
    m = re.match(r'^(.+?) ~ (.+?) : (.+)$', raw)
    if not m: errs.append(f'links {ln}: cannot parse'); continue
    a, b, why = m.groups()
    for x in (a, b):
        if x.lower() not in ids: errs.append(f'links {ln}: unknown "{x}"')
    if a.lower() in ids and b.lower() in ids: links.append([ids[a.lower()], ids[b.lower()], why])
meta = json.loads((here / 'tools_meta.json').read_text()); tools, skipped, names = [], [], set()
for ln, raw in enumerate((here / 'tools.txt').read_text().splitlines(), 1):
    if not raw.strip() or raw[0] == '#': continue
    f = [x.strip() for x in raw.split(' | ')]
    if len(f) != 4: errs.append(f'tools {ln}: needs 4 fields'); continue
    ref, name, tops, note = f; m = meta.get(ref, {})
    tops = tops.split('; '); names.add(name)
    for t in tops:
        if t.lower() not in ids: errs.append(f'tools {ln}: unknown topic "{t}"')
    if m.get('status') != 'ok': skipped.append(ref); continue   # only verified links reach the site
    lang = ref.split('{')[1].rstrip('}') if '{' in ref else m.get('lang') or 'Other'
    lang = LANG.get(name) or {'Jupyter Notebook': 'Python', 'Matlab': 'MATLAB'}.get(lang, lang)
    tools.append([name, m['url'], lang, m.get('stars'), m.get('pushed'), int(bool(m.get('archived'))), note, [ids[t.lower()] for t in tops if t.lower() in ids]])
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
con = {norm(k): v for k, v in json.loads((here / 'modeldb_concepts.json').read_text()).items()}
for n in nodes:
    c = next((con[norm(x)] for x in [n['n'], *n['a']] if norm(x) in con), None)
    if c: n['c'] = int(c)
for ln, raw in enumerate((here / 'models.txt').read_text().splitlines(), 1):
    if not raw.strip() or raw[0] == '#': continue
    t, i, title = [x.strip() for x in raw.split(' | ', 2)]
    if t.lower() not in ids: errs.append(f'models {ln}: unknown topic "{t}"')
    else: nodes[ids[t.lower()]].setdefault('m', []).append([int(i), title])
errs += [f'LANG: no tool named {n}' for n in LANG if n not in names]
if errs: sys.exit('\n'.join(errs))
data = json.dumps({'nodes': nodes, 'links': links, 'tools': tools}, ensure_ascii=False, separators=(',', ':'))
(web / 'graph.json').write_text(data)
(web / 'index.html').write_text((web / 'template.html').read_text().replace('/*DATA*/null', data.replace('</', '<\\/')))
leaf = len(nodes) - len({n['p'] for n in nodes if n['p'] >= 0})
print(f'{len(nodes)-1} topics, {sum(n["d"]==1 for n in nodes)} branches, {leaf} leaves, {len(links)} cross-links, {sum(len(n["a"]) for n in nodes)} aliases')
has = {t for x in tools for t in x[7]} | {i for i, n in enumerate(nodes) if n.get('m')}; par = {n['p'] for n in nodes}
print(f'{len(tools)} tools, {len(skipped)} skipped as unverified {skipped[:5]}; {sum(i in has for i in range(len(nodes)) if i not in par)} of {leaf} leaf topics have a tool or model')

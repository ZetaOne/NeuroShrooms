"""Build web/graph.json and web/index.html from tree.txt and links.txt.  Usage: python3 taxonomy/build.py"""
import json, re, sys
from pathlib import Path
here = Path(__file__).parent; web = here.parent / 'web'
nodes, ids, stack, errs = [{'n': 'Computational neuroscience', 'p': -1, 'd': 0, 'a': [], 't': ''}], {}, [0], []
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
if errs: sys.exit('\n'.join(errs))
data = json.dumps({'nodes': nodes, 'links': links}, ensure_ascii=False, separators=(',', ':'))
(web / 'graph.json').write_text(data)
(web / 'index.html').write_text((web / 'template.html').read_text().replace('/*DATA*/null', data.replace('</', '<\\/')))
leaf = len(nodes) - len({n['p'] for n in nodes if n['p'] >= 0})
print(f'{len(nodes)-1} topics, {sum(n["d"]==1 for n in nodes)} branches, {leaf} leaves, {len(links)} cross-links, {sum(len(n["a"]) for n in nodes)} aliases')

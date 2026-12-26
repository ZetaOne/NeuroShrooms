"""Check every tool in tools.txt and save live GitHub details to tools_meta.json.
Usage: python3 taxonomy/check_tools.py [--refresh]     (no login needed; a few minutes)
--refresh keeps a tool's last good details when a check fails, and drops it only after 4 refreshes in a row find the page gone."""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error, concurrent.futures as cf
from pathlib import Path
here = Path(__file__).parent; out = here / 'tools_meta.json'
old = json.loads(out.read_text()) if out.exists() else {}
meta = {} if '--refresh' in sys.argv else old
refs = list(dict.fromkeys(l.split(' | ')[0].strip() for l in (here / 'tools.txt').read_text().splitlines() if l.strip() and l[0] != '#'))
meta = {r: m for r, m in meta.items() if r in refs and m.get('status') == 'ok'}
def get(url, t=15):
    h = {'User-Agent': 'Mozilla/5.0 (link checker)'}; key = os.environ.get('GITHUB_TOKEN')
    if key and url.startswith('https://api.github.com/'): h['Authorization'] = 'Bearer ' + key
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=t)
def save(m): out.write_text(json.dumps(m, indent=0, ensure_ascii=False))
def details(names, keep=None):
    """names -> {lowercase full name: details}; the search API takes many repo: filters per call"""
    got = {}
    for i in range(0, len(names), 60):
        q = ' '.join('repo:' + n for n in names[i:i+60]) + ' fork:true'
        for _ in range(8):
            try: items = json.load(get('https://api.github.com/search/repositories?per_page=100&q=' + urllib.parse.quote(q)))['items']; break
            except urllib.error.HTTPError as e:
                if e.code == 422: items = []; break
                time.sleep(12)   # GitHub allows 10 searches a minute, or 30 with a token
        else: sys.exit('GitHub search is rate limited; try again in a minute')
        for x in items: got[x['full_name'].lower()] = dict(status='ok', url=x['html_url'], stars=x['stargazers_count'], lang=x['language'], pushed=x['pushed_at'][:7], archived=x['archived'], license=(x['license'] or {}).get('spdx_id'), about=(x['description'] or '')[:140])
        if keep: keep(got)      # a new run carries on from here if this one is stopped
    return got
def visit(ref):
    url = ref.split(' {')[0] if ref.startswith('http') else 'https://github.com/' + ref
    try:
        with get(url) as r: return ref, 'ok', r.geturl()
    except urllib.error.HTTPError as e: return ref, str(e.code), url
    except Exception as e: return ref, type(e).__name__, url
gh = [r for r in refs if not r.startswith('http') and r not in meta]
d = details(gh, None if '--refresh' in sys.argv else lambda d: save({**meta, **{r: d[r.lower()] for r in gh if r.lower() in d}})); meta.update({r: d[r.lower()] for r in gh if r.lower() in d})
moved = {}
with cf.ThreadPoolExecutor(4) as ex:
    for ref, st, url in ex.map(visit, [r for r in refs if r not in meta]):
        g = re.match(r'https://github\.com/([^/]+/[^/?#]+)$', url)
        if st == 'ok' and g and not ref.startswith('http'): moved[ref] = g[1]
        else: meta[ref] = {'status': st, 'url': url}
        if st != 'ok': print('BAD', st, ref)
if moved:
    d = details(list(moved.values()))
    for r, n in moved.items():
        print('MOVED', r, '->', n); meta[r] = d.get(n.lower(), {'status': 'ok', 'url': 'https://github.com/' + n})
for r in refs:
    o, m = old.get(r, {}), meta.get(r, {})
    if o.get('status') != 'ok' or o is m: continue
    if m.get('status') == 'ok':
        if 'stars' in o and 'stars' not in m: meta[r] = {**o, 'url': m['url']}
        continue
    gone = o.get('gone', 0) + (m.get('status') in ('404', '410'))
    if gone < 4: meta[r] = {**o, 'gone': gone}; print('KEPT', r, 'gone count', gone)
    else: print('DROPPED', r)
save(meta)
print(sum(m['status'] == 'ok' for m in meta.values()), 'of', len(refs), 'tools verified')

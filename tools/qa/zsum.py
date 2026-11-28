"""zscan.py's report grouped by the source lines that made the two faces, biggest first: one helper can cause
dozens of overlaps on several maps, and fixing it there fixes them all. python3 tools/qa/zsum.py zscan.json [min_px]"""
import json, sys, collections
r = json.load(open(sys.argv[1])); MIN = int(sys.argv[2]) if len(sys.argv) > 2 else 0
groups = collections.defaultdict(lambda: {'px': 0, 'n': 0, 'maps': set(), 'ex': None})
for m, v in r.items():
    for e in v['pairs']:
        if e['px'] < MIN: continue
        la = ' || '.join(e['a'].get('lines', [])[:2]) or '?'; lb = ' || '.join(e['b'].get('lines', [])[:2]) or '?'
        g = groups[tuple(sorted([la, lb]))]; g['px'] += e['px']; g['n'] += 1; g['maps'].add(m)
        if not g['ex'] or e['px'] > g['ex']['px']: g['ex'] = e
for key, g in sorted(groups.items(), key=lambda kv: -kv[1]['px']):
    e = g['ex']
    print('%6d px %3d pairs  %s   e.g. at %s n %s' % (g['px'], g['n'], ','.join(sorted(g['maps'])), e['pt'], e['n']))
    print('      A: ' + key[0][:190]); print('      B: ' + key[1][:190])
    print('      bbA %s  bbB %s' % (e['a']['bb'], e['b']['bb']))

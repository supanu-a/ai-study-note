import json, random, sys
from playwright.sync_api import sync_playwright
random.seed(7)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
cases = []; errors = []
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page()
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.on('console', lambda m: m.type == 'error' and errors.append(m.text))
    pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    meta = pg.evaluate("() => window.__LAB.EX.map(e => ({id: e.id, controls: e.controls}))")
    for e in meta:
        states = []
        default = {c['k']: c['def'] for c in e['controls']}
        states.append(default)
        for _ in range(N):
            st = {}
            for c in e['controls']:
                t = c['type']
                if t == 'range':
                    step = c.get('step', 1); k = int(round((c['max'] - c['min']) / step))
                    st[c['k']] = round(c['min'] + random.randint(0, k) * step, 2)
                    if st[c['k']] == int(st[c['k']]): st[c['k']] = int(st[c['k']])
                elif t == 'choice': st[c['k']] = random.choice(c['options'])[0]
                elif t == 'text': st[c['k']] = random.choice(c['samples'])
                elif t == 'votes': st[c['k']] = [random.choice(c['names']) for _ in range(random.randint(1, 9))]
            states.append(st)
        for st in states:
            r = pg.evaluate("([id, s]) => { const e = window.__LAB.byId[id]; return {code: e.code(s).map(l => l.replace(/^»/, '')).join('\\n'), out: e.out(s), viz: e.viz(s).length, why: e.why(s).length, stats: JSON.stringify(e.stats(s))}; }", [e['id'], st])
            cases.append({'id': e['id'], 'state': st, **r})
    b.close()
json.dump(cases, open('cases.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(cases), 'cases; page errors:', errors[:5])

import json, math, random
from playwright.sync_api import sync_playwright
from PIL import Image
random.seed(1)
circ = [{'shape': 'poly', 'n': n, 'r': r} for n in range(3, 41) for r in range(10, 101)] + [{'shape': 'circle', 'n': 3, 'r': r} for r in range(10, 101)]
thumbs = [{'w': random.randrange(100, 2001, 10), 'h': random.randrange(100, 2001, 10), 'bw': random.randrange(50, 601, 10), 'bh': random.randrange(50, 601, 10)} for _ in range(4000)]
gray = [{'r': random.randint(0, 255), 'g': random.randint(0, 255), 'b': random.randint(0, 255)} for _ in range(3000)]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    f = "([id, ss]) => ss.map(s => window.__LAB.byId[id].out(s))"
    jc = pg.evaluate(f, ['2026-11-30-d23-coin-circularity', circ])
    jt = pg.evaluate(f, ['2026-11-19-d17-pillow-thumbnail-menu', thumbs])
    jg = pg.evaluate(f, ['2026-11-20-d18-canvas-gray-bbox', gray])
    b.close()
bad = 0
def circularity(area, perimeter): return 4 * math.pi * area / perimeter ** 2
for s, o in zip(circ, jc):
    if s['shape'] == 'circle': r = s['r']; area = math.pi * r * r; per = 2 * math.pi * r
    else: n, r = s['n'], s['r']; area = n * r * r * math.sin(2 * math.pi / n) / 2; per = 2 * n * r * math.sin(math.pi / n)
    c = circularity(area, per); py = f'{round(c, 3)} {"동전" if c >= 0.85 else "동전 아님"}'
    if py != o: bad += 1; print('circ', s, py, o) if bad < 5 else None
for s, o in zip(thumbs, jt):
    im = Image.new('RGB', (s['w'], s['h'])); im.thumbnail((s['bw'], s['bh']))
    if str(im.size) != o: bad += 1; print('thumb', s, im.size, o) if bad < 10 else None
for s, o in zip(gray, jg):
    rgb = (s['r'], s['g'], s['b']); px = Image.new('RGB', (1, 1), rgb).convert('L').getpixel((0, 0))
    if f'{rgb} {px}\n{sum(rgb)//3}' != o: bad += 1; print('gray', s, px, o) if bad < 10 else None
print('checked', len(circ) + len(thumbs) + len(gray), 'bad', bad)

# 25 재현율 · 26 다수결: 모든 슬라이더 값을 실제 Python 계산과 비교
from math import comb
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    f = "([id, ss]) => ss.map(s => window.__LAB.byId[id].out(s))"
    rs = [{'cut': c} for c in range(0, 91)]
    vs = [{'n': n, 'pct': p} for n in range(1, 26, 2) for p in range(50, 96, 5)]
    jr = pg.evaluate(f, ['2026-12-02-ml-25-tp-fn-recall', rs]); jv = pg.evaluate(f, ['2026-12-03-ml-26-random-forest-vote', vs])
    b.close()
bad2 = 0
S = [12, 25, 31, 18, 40, 22, 55, 15, 28, 62, 48, 80]; Y = [0] * 9 + [1] * 3
for s, o in zip(rs, jr):
    TP = FP = FN = TN = 0
    for i in range(12):
        p = 1 if S[i] >= s['cut'] else 0
        if p and Y[i]: TP += 1
        elif p: FP += 1
        elif Y[i]: FN += 1
        else: TN += 1
    py = f"TN FP FN TP {TN} {FP} {FN} {TP}\n정확도 {round((TP + TN) / 12, 3)}\n정밀도 {round(TP / (TP + FP), 3) if TP + FP else 0.0}\n재현율 {round(TP / (TP + FN), 3)}"
    if py != o: bad2 += 1; print('recall', s, repr(py), repr(o))
for s, o in zip(vs, jv):
    n, p = s['n'], s['pct'] / 100; win = 0
    for k in range(n // 2 + 1, n + 1): win += comb(n, k) * p ** k * (1 - p) ** (n - k)
    if str(round(win, 3)) != o: bad2 += 1; print('vote', s, round(win, 3), o)
print('checked', len(rs) + len(vs), 'bad', bad2)

# 27 KNN: 모든 조합(데이터·k·거리·투표·새 점 위치)의 코드를 실제로 실행해 출력 비교
import io, contextlib
ks = [{'data': d, 'k': k, 'metric': m, 'w': w, 'px': x + .5, 'py': y + .5} for d in ['two', 'odd', 'three'] for k in range(1, 12) for m in ['e', 'm'] for w in [0, 1] for x in range(12) for y in range(8)]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    jk = pg.evaluate("([id, ss]) => ss.map(s => { const e = window.__LAB.byId[id]; return [e.code(s).map(l => l.replace(/^»/, '')).join('\\n'), e.out(s)]; })", ['2026-12-04-ml-27-knn', ks])
    b.close()
bad3 = 0
for s, (code, o) in zip(ks, jk):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): exec(code, {})
    if buf.getvalue().rstrip('\n') != o: bad3 += 1; print('knn', s, repr(buf.getvalue()), repr(o)) if bad3 < 5 else None
print('checked', len(ks), 'bad', bad3)

# 28 원-핫 vs 번호: 모든 조합의 코드를 실제로 실행해 출력 비교
P = ['창가', '거실', '베란다']
ps = [{'enc': e, 'ord': o, 'a': a, 'b': b} for e in ['num', 'oh'] for o in range(3) for a in P for b in P]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    jp = pg.evaluate("([id, ss]) => ss.map(s => { const e = window.__LAB.byId[id]; return [e.code(s).map(l => l.replace(/^»/, '')).join('\\n'), e.out(s)]; })", ['2026-12-07-ml-28-preprocess-pipeline', ps])
    b.close()
bad4 = 0
for s, (code, o) in zip(ps, jp):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): exec(code, {})
    if buf.getvalue().rstrip('\n') != o: bad4 += 1; print('onehot', s, repr(buf.getvalue()), repr(o))
print('checked', len(ps), 'bad', bad4)

# 29 MAE vs RMSE: 모든 조합의 코드를 실제로 실행해 출력 비교
rs = [{'small': a, 'big': c} for a in range(0, 5) for c in range(0, 13)]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    jr = pg.evaluate("([id, ss]) => ss.map(s => { const e = window.__LAB.byId[id]; return [e.code(s).map(l => l.replace(/^»/, '')).join('\\n'), e.out(s)]; })", ['2026-12-08-ml-29-regression-metrics', rs])
    b.close()
bad5 = 0
for s, (code, o) in zip(rs, jr):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): exec(code, {})
    if buf.getvalue().rstrip('\n') != o: bad5 += 1; print('metrics', s, repr(buf.getvalue()), repr(o))
print('checked', len(rs), 'bad', bad5)

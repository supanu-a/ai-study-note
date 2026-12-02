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

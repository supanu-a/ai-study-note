from playwright.sync_api import sync_playwright
errs = []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h, tag in [(1280, 900, 'd'), (390, 844, 'm')]:
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
        pg.screenshot(path=__import__('tempfile').gettempdir() + f'/lab-list-{tag}.png', full_page=True)
        ids = pg.evaluate("() => window.__LAB.EX.map(e => e.id)")
        for i in ids:
            pg.evaluate(f"location.hash = 'x-{i}'"); pg.wait_for_timeout(60)
            ov = pg.evaluate("() => [document.documentElement.scrollWidth > innerWidth, [...document.querySelectorAll('main *')].filter(el => { const r = el.getBoundingClientRect(); return r.right > innerWidth + 1 && !el.closest('pre') && !el.closest('.fig'); }).map(el => el.tagName + '.' + el.className).slice(0, 3)]")
            if ov[0] or ov[1]: print(tag, i, ov)
        for i in ['2026-10-29-d01-movie-fare', '2026-11-13-d12-threshold-morph-contour', '2026-11-23-d19-pandas-series-df', '2026-12-02-ml-25-stratify']:
            pg.evaluate(f"location.hash = 'x-{i}'"); pg.wait_for_timeout(80)
            pg.screenshot(path=__import__('tempfile').gettempdir() + f'/lab-{i[11:20]}-{tag}.png', full_page=True)
    # interactions
    pg = b.new_page(viewport={'width': 1280, 'height': 900}); pg.goto(__import__('pathlib').Path('site/lab.html').resolve().as_uri())
    pg.click('a.card[href="#x-2026-11-06-d07-dict-date"]'); pg.click('button[data-vote="박"]'); pg.click('button[data-vote="박"]')
    print('votes out:', pg.inner_text('#output'))
    pg.evaluate("location.hash='x-2026-11-05-d06-regex-exception'"); pg.wait_for_timeout(50); pg.fill('#c-t', 'Hello_1'); print('regex out:', pg.inner_text('#output'))
    pg.evaluate("location.hash='x-2026-11-04-d05-return-change'"); pg.wait_for_timeout(50)
    box = pg.locator('#c-m').bounding_box(); pg.mouse.click(box['x'] + box['width'] * 0.9, box['y'] + box['height'] / 2); print('change out:', pg.inner_text('#output'))
    pg.click('button[data-step="m"][data-d="1"]'); print('after ▶:', pg.inner_text('#o-m'))
    pg.click('button[data-k="c"][aria-pressed="false"]'); print('coins:', pg.inner_text('#output'))
    pg.click('#reset'); print('reset:', pg.inner_text('#output'))
    pg.click('text=복습 노트 열기'); print('note link ->', pg.url.split('/')[-1])
    b.close()
print('errors', errs)

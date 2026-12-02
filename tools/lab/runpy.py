import json, io, os, sys, tempfile, contextlib, warnings, collections
warnings.filterwarnings('ignore')
import logging; logging.disable(logging.CRITICAL)
cases = json.load(open('cases.json', encoding='utf-8'))
os.chdir(tempfile.mkdtemp())
bad = collections.Counter(); shown = 0
for c in cases:
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): exec(compile(c['code'], c['id'], 'exec'), {'__name__': '__main__'})
        got = buf.getvalue().rstrip('\n')
    except Exception as ex:
        got = 'EXC ' + repr(ex)
    if got != c['out']:
        bad[c['id']] += 1
        if shown < 12:
            shown += 1; print('MISMATCH', c['id'], c['state'], '\n  py :', repr(got), '\n  js :', repr(c['out']))
print('total', len(cases), 'mismatch', sum(bad.values()), dict(bad))

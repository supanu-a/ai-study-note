"""단어장(site/data/words.json) 검사: out이 있는 예시 코드는 실제로 실행해 출력이 글자 하나까지 같은지 본다.
사용: python tools/words_check.py [site/data/words.json]  → 'words ok N' 또는 틀린 단어 목록, 종료 코드 1"""
import contextlib, io, json, sys

path = sys.argv[1] if len(sys.argv) > 1 else 'site/data/words.json'
words = json.load(open(path, encoding='utf-8'))['words']
bad, seen = [], set()
for x in words:
    for k in ('g', 'w', 'say', 'mean'):
        if not x.get(k):
            bad.append((x.get('w'), f'{k} 없음'))
    if x['w'] in seen:
        bad.append((x['w'], '중복'))
    seen.add(x['w'])
    if 'out' in x:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(x['code'], {})
        except Exception as e:
            bad.append((x['w'], f'실행 오류 {type(e).__name__}: {e}'))
            continue
        got = buf.getvalue().rstrip('\n')
        if got != x['out']:
            bad.append((x['w'], f'출력 다름: {got!r} != {x["out"]!r}'))
for w, why in bad:
    print('BAD', w, '-', why)
print(f'words bad {len(bad)}' if bad else f'words ok {len(words)}')
sys.exit(1 if bad else 0)

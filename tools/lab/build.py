import hashlib, re
src=open('tools/lab/lab.src.html', encoding='utf-8').read()
st=open('tools/lab/strat_compact.json', encoding='utf-8').read().strip()
out=src.replace('__STRAT__', st)
open('site/lab.html','w', encoding='utf-8', newline='').write(out)
# 브라우저·GitHub Pages 캐시가 예전 실험실을 보여 주지 않도록, index.html의 실험실 링크에 내용 해시를 붙인다
v=hashlib.sha1(out.encode('utf-8')).hexdigest()[:8]
p='site/index.html'
idx=open(p, encoding='utf-8', newline='').read()
new=re.sub(r'href="lab\.html(\?v=[0-9a-f]+)?', 'href="lab.html?v='+v, idx)
if new!=idx: open(p,'w', encoding='utf-8', newline='').write(new)
print('built', v)

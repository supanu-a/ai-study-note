import json
src=open('tools/lab/lab.src.html', encoding='utf-8').read()
st=open('tools/lab/strat_compact.json', encoding='utf-8').read().strip()
open('site/lab.html','w', encoding='utf-8', newline='').write(src.replace('__STRAT__', st))
print('built')

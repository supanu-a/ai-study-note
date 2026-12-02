import json
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
temp = [41,44,47,50,52,53,55,56,58,59,61,62, 66,70,73,78]
vib  = [2.1,1.8,2.5,2.0,2.7,2.2,3.0,2.4,2.9,3.1,2.6,3.3, 4.8,3.2,5.1,5.6]
y = ["정상"]*12 + ["이상"]*4
X = [[t,v] for t,v in zip(temp,vib)]
idx = list(range(16))
out = {}
for ts in [0.25, 0.5]:
    for strat in [0,1]:
        for seed in range(10):
            Xtr,Xte,ytr,yte,itr,ite = train_test_split(X,y,idx,test_size=ts,random_state=seed,stratify=y if strat else None)
            m = DecisionTreeClassifier(random_state=42).fit(Xtr,ytr)
            out[f"{ts}|{strat}|{seed}"] = {"test": ite, "ab": yte.count("이상"), "score": float(m.score(Xte,yte))}
print(json.dumps({k:(v['ab'],v['score']) for k,v in out.items() if k.startswith('0.25|0')}, ensure_ascii=False))
json.dump(out, open('strat.json','w', encoding='utf-8'))
# fit-predict thresholds
X0 = [[150, 15], [140, 14.5], [160, 16],[110, 10], [120, 11.5], [100, 9.5]]
fp = {}
for w in range(121, 171):
    Xw = [r[:] for r in X0]; Xw[1][0] = w
    m = DecisionTreeClassifier(random_state=42).fit(Xw,[1,1,1,0,0,0])
    t = m.tree_
    fp[w] = [int(t.feature[0]), float(t.threshold[0]), int(t.node_count)]
print(set(tuple(v[:1]+[v[2]]) for v in fp.values()), fp[140], fp[121], fp[170])
json.dump(fp, open('fp.json','w', encoding='utf-8'))

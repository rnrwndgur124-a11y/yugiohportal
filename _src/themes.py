import json,re,collections,sys
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/claude/ygodata/master.json'))
def clean(s): return re.sub(r'<rt>.*?</rt>|</?ruby>','',s or '')
by=collections.defaultdict(list)
for c in d:
    k=clean((c.get('name')or{}).get('ko'))
    if not k or not c.get('konami_id'): continue
    for s in c.get('series') or []: by[s].append((k,c['konami_id']))
STOP={'마술사','다크','체인지','펜듈럼','드래곤','기사','워리어','히어로','모스','싱크','버스터','마법사','전사','소환','융합','엑시즈','링크','카드','몬스터','의 ','진화','토큰'}
OVR={'Sky Striker':'섬도희','Blue-Eyes':'푸른 눈의 백룡','Elemental HERO':'엘리멘틀 히어로','Synchro':None,'Number':'넘버즈 (No.)','Harpie':'해피','D/D':'DD','Blackwing':'BF (블랙윙)'}
out={}
for s,items in by.items():
    ns=[k for k,_ in items]
    if len(ns)<5: continue
    if s in OVR:
        nm=OVR[s]
    else:
        sub=collections.Counter()
        for n in ns:
            seen=set()
            for i in range(len(n)):
                for L in range(2,9):
                    t=n[i:i+L]
                    if len(t)==L: seen.add(t)
            sub.update(seen)
        need=len(ns)*.6
        cands=[(len(t.strip()),c,t) for t,c in sub.items() if c>=need and len(t.strip())>=2]
        if not cands: continue
        nm=max(cands)[2].strip()
        # extend left/right while coverage stays
        cov=sum(1 for n in ns if nm in n)
        for _ in range(10):
            grown=False
            for side in (0,1):
                ext=collections.Counter()
                for n in ns:
                    i=n.find(nm)
                    if i<0: continue
                    if side==0 and i>0: ext[n[i-1]+nm]+=1
                    if side==1 and i+len(nm)<len(n): ext[nm+n[i+len(nm)]]+=1
                if ext:
                    t,c=ext.most_common(1)[0]
                    if c>=cov and t.strip()==t: nm=t;grown=True
            if not grown: break
        nm=nm.strip(' －-·')
        if nm.startswith('의 '): nm=nm[2:]
        if nm.endswith('의') and len(nm)>=3: nm=nm[:-1].strip()
        if len(nm)<2 or nm in STOP: continue
    if not nm: continue
    out[s]={'ko':nm,'ids':sorted({i for _,i in items})}
best={}
for s,v in out.items():
    k=v['ko']
    if k not in best or len(v['ids'])>len(out[best[k]]['ids']): best[k]=s
out={s:out[s] for s in best.values()}
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else '/home/claude/build/themes.json','w'),ensure_ascii=False)
print(len(out))
import random;random.seed(3)
for s in random.sample(list(out),30):print(s,'→',out[s]['ko'],len(out[s]['ids']))

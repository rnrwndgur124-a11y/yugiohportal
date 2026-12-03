import json,re,sys,os
d=json.load(open(sys.argv[1]))
def cl(x):
    x=re.sub(r'<rt>.*?</rt>','',x or '');x=re.sub(r'<br\s*/?>','\n',x);return re.sub(r'<[^>]+>','',x).strip()
T={}
for c in d:
    k=c.get('konami_id')
    if not k: continue
    t=cl((c.get('text') or {}).get('ko'));p=cl((c.get('pendulum_effect') or {}).get('ko'))
    if t or p: T[k]=[t,p] if p else [t]
out=sys.argv[2] if len(sys.argv)>2 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'texts.json')
PM={}
for c in d:
    k=c.get('konami_id')
    if k and c.get('password'): PM[int(c['password'])]=k
json.dump(PM,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'passmap.json'),'w'))
json.dump(T,open(out,'w'),ensure_ascii=False,separators=(',',':'));print('texts',len(T))

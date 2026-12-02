import json,re,collections,sys
B='/home/claude/build'
pm={int(k):v for k,v in json.load(open(B+'/passmap.json')).items()}
pm.update({5043012:13082,10000010:5000,10000080:11927,10000090:12234,14558128:12950,18144507:4678,41463182:13927,46986415:4041,81439174:5236,101303084:22330,101403030:23841})
cards={c['i']:c for c in json.load(open('/home/claude/duelsise/cards.json'))}
TH=json.load(open('/home/claude/duelsise/themes.json'))
EXTRA={'Sacred Beasts':'삼환마','Sacred Beast':'삼환마','Light and Darkness Ritual':'빛과 어둠의 의식','Angelechy':'앤젤레키','Fiendsmith':'참악','Ryzeal':'라이젤','Yummy':'야미','Raise Moon':'레이즈 문','Dark Magician':'블랙 매지션','Snake-Eye':'스네이크아이','Branded':'낙인','Maliss':'M∀LICE','Radiant Typhoon':'현람한','Tenpai Dragon':'천배룡','Power Patron':'감옥신','Elfnote':'엘펜노츠','Harpie':'하피','Amazoness':'아마조네스','Ars Magna':'아르스＝마그나','Mitsurugi':'미츠루기','Toon':'툰','Unchained':'언체인드','Sky Striker':'섬도희','K9':'K9','Blitzclique':'블리츠클리크','Azamina':'아자미나'}
pairs=dict((en,ko) for ko,en,sl,ids in TH);pairs.update(EXTRA)
en2ko=sorted(pairs.items(),key=lambda x:-len(x[0]))
def arch(title):
    t=title;found=[]
    for en,ko in en2ko:
        m=re.search(r'(?<![A-Za-z])'+re.escape(en)+r'(?![a-z])',t,flags=re.I)
        if m:
            found.append((m.start(),ko));t=t[:m.start()]+' '*len(en)+t[m.end():]
    found.sort();out=[]
    for _,k in found:
        if k not in out: out.append(k)
    return out or [title]
def dec(z):
    o={}
    for t in z.split('_'):
        if not t: continue
        a,_,q=t.partition('.');k=pm.get(int(a,36))
        if k: o[k]=o.get(k,0)+int(q or 1)
    return o
decks=[]
for l in open(sys.argv[1]):
    slug,f,tn,date,pl,title,info,code=l.rstrip('\n').split('\t')
    m,e,s=(code.split('~')+['','',''])[:3]
    place,_,player=info.partition('|')
    decks.append(dict(slug=slug,f=f,tn=tn,date=date,pl=pl,title=title,place=place.strip(),player=player.strip(),m=dec(m),e=dec(e),s=dec(s),arch=arch(title)))
N={'o':sum(d['f']=='O' for d in decks),'t':sum(d['f']=='T' for d in decks)}
use=collections.defaultdict(lambda:{'o':[0,0,0],'t':[0,0,0]})
for d in decks:
    k='o' if d['f']=='O' else 't'
    for c,q in {**d['m'],**d['e']}.items(): use[c][k][0]+=1;use[c][k][1]+=q
    for c in d['s']: use[c][k][2]+=1
tot=len(decks)
overall={c:(v['o'][0]+v['t'][0])/tot for c,v in use.items()}
staple={c for c,r in overall.items() if r>0.3}
cnt=collections.Counter();pair=collections.Counter();thc=collections.defaultdict(collections.Counter)
for d in decks:
    S=set(d['m'])|set(d['e'])
    for c in S:
        cnt[c]+=1
        for t in d['arch'][:2]: thc[c][t]+=1
    L=sorted(S)
    for i,a in enumerate(L):
        for b in L[i+1:]: pair[(a,b)]+=1;pair[(b,a)]+=1
withs=collections.defaultdict(list)
for (a,b),n in pair.items():
    if b in staple or n<2: continue
    withs[a].append((n/cnt[a],n,b))
META={'n':N,'total':tot,'range':'2026.11.8~11.29','cards':{},'staple':sorted(staple)}
for c,v in use.items():
    if c not in cards: continue
    ent={}
    for k in ('o','t'):
        a=v[k]
        if a[0] or a[2]: ent[k]=[a[0],round(a[1]/a[0],2) if a[0] else 0,a[2]]
    ent['th']=[t for t,_ in thc[c].most_common(6)]
    ent['w']=[b for _,_,b in sorted(withs[c],reverse=True) if b in cards][:10]
    META['cards'][str(c)]=ent
json.dump(META,open(B+'/meta.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(decks,open(B+'/tdecks.json','w'),ensure_ascii=False)
for f in 'OT':
    ac=collections.Counter(d['arch'][0] for d in decks if d['f']==f);print(f,ac.most_common(12))

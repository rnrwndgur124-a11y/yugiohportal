import json,sys,re
def clean(x):
    x=re.sub(r'<rt>.*?</rt>','',x or '');return re.sub(r'<[^>]+>','',x)
d=json.load(open(sys.argv[1]))
RACE={'Dragon':'드래곤','Spellcaster':'마법사','Zombie':'언데드','Warrior':'전사','Beast-Warrior':'야수전사','Beast':'야수','Winged Beast':'비행야수','Fiend':'악마','Fairy':'천사','Insect':'곤충','Dinosaur':'공룡','Reptile':'파충류','Fish':'어류','Sea Serpent':'해룡','Machine':'기계','Thunder':'번개','Aqua':'물','Pyro':'화염','Rock':'암석','Plant':'식물','Psychic':'사이킥','Divine-Beast':'환신야수','Wyrm':'환룡','Cyberse':'사이버스','Illusion':'환상마'}
FR={'Normal':'일반','Effect':'효과','Fusion':'융합','Synchro':'싱크로','Xyz':'엑시즈','Link':'링크','Ritual':'의식','Pendulum':'펜듈럼','Tuner':'튜너','Flip':'리버스','Toon':'툰','Spirit':'스피릿','Union':'유니온','Gemini':'듀얼'}
ATT={'DARK':'어둠','LIGHT':'빛','EARTH':'땅','WATER':'물','FIRE':'화염','WIND':'바람','DIVINE':'신'}
PROP={'Normal':'일반','Quick-Play':'속공','Continuous':'지속','Equip':'장착','Field':'필드','Ritual':'의식','Counter':'카운터'}
RAR={'Secret Rare (Special Red Version)':'시크릿 (스페셜 레드)','Secret Rare (Special Blue Version)':'시크릿 (스페셜 블루)','Secret Parallel Rare':'시크릿 패러렐','Super Parallel Rare':'슈퍼 패러렐','Ultra Parallel Rare':'울트라 패러렐','Grand Master Rare':'그랜드 마스터','Millennium Super Rare':'밀레니엄 슈퍼','Extra Secret Parallel Rare':'엑스트라 시크릿 패러렐','Millennium Ultra Rare':'밀레니엄 울트라','Millennium Gold Rare':'밀레니엄 골드','Millennium Secret Rare':'밀레니엄 시크릿','10000 Secret Rare':'10000 시크릿','Common':'노멀','Normal Rare':'노멀','Rare':'레어','Super Rare':'슈퍼','Ultra Rare':'울트라','Secret Rare':'시크릿','Ultimate Rare':'얼티미트','Collector\'s Rare':'컬렉터즈','Starlight Rare':'스타라이트','Quarter Century Secret Rare':'쿼터센추리 시크릿','Prismatic Secret Rare':'프리즈매틱 시크릿','Gold Rare':'골드','Ghost Rare':'고스트','Extra Secret Rare':'엑스트라 시크릿','Holographic Rare':'홀로그래픽','Parallel Rare':'패러렐','Normal Parallel Rare':'노멀 패러렐','Millennium Rare':'밀레니엄','20th Secret Rare':'20th 시크릿','Premium Gold Rare':'프리미엄 골드','Gold Secret Rare':'골드 시크릿','Kaiba Corporation Rare':'KC 레어','Ultra Rare (Pharaoh\'s Rare)':'파라오 레어','Short Print':'숏프린트','Super Short Print':'슈퍼숏프린트'}
out=[]
for c in d:
    nm=c.get('name',{});ko=clean(nm.get('ko'));nk=0
    if not c.get('konami_id'): continue
    if not ko:
        ko=clean(nm.get('ja')) or nm.get('en') or ''
        nk=1
        if not ko: continue
    t=c.get('card_type')
    if t=='Monster':
        parts=[p.strip() for p in (c.get('monster_type_line') or '').split('/')]
        race=RACE.get(parts[0],parts[0]) if parts else ''
        fr=[FR.get(p,p) for p in parts[1:]]
        kind=('M',race,'·'.join(fr),ATT.get(c.get('attribute'),c.get('attribute') or ''),c.get('level') if c.get('level') is not None else (c.get('rank') if c.get('rank') is not None else c.get('link_arrows') and len(c['link_arrows'])),c.get('atk'),c.get('def'))
        lv=c.get('level');rk=c.get('rank');lk=len(c.get('link_arrows') or [])
        lvs=('레벨 %s'%lv) if lv is not None else ('랭크 %s'%rk) if rk is not None else ('링크 %s'%lk) if lk else ''
        info=[race,'·'.join(fr),ATT.get(c.get('attribute'),''),lvs]
        stat=[c.get('atk'),c.get('def')]
    else:
        info=[('마법' if t=='Spell' else '함정'),PROP.get(c.get('property'),c.get('property') or '')]
        stat=None
    ks=[]
    seen=set()
    for s in (c.get('sets') or {}).get('ko',[]) or []:
        code=s.get('set_number') or ''
        rs=[RAR.get(r,r) for r in (s.get('rarities') or [])]
        key=code
        if not code or key in seen: continue
        seen.add(key);ks.append([code,'/'.join(rs)])
    lim=(c.get('limit_regulation') or {}).get('ocg')
    ex=1 if t=='Monster' and any(z in (c.get('monster_type_line') or '') for z in ('Fusion','Synchro','Xyz','Link')) else 0
    if lim=='Not yet released': info.append('OCG 미발매')
    out.append({'x':ex,'i':c.get('konami_id'),'k':ko,'j':clean(nm.get('ja')),'e':nm.get('en') or '','t':t[0] if t else '','f':[x for x in info if x],'s':stat,'ks':ks,'l':{'Forbidden':'금지','Limited':'제한','Semi-Limited':'준제한'}.get(lim,''),'nk':nk,'u':1 if (c.get('sets') or {}).get('ja') and not ks else 0})
for o in out:
    for k in list(o):
        if o[k] in ('',None,[],0) and k not in ('i',): del o[k]
    if o.get('s')==[None,None]: del o['s']
json.dump(out,open('cards.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out))

#!/usr/bin/env python3
"""유희왕 정보포털 정적 사이트 빌더.
사용: python3 build.py --site https://도메인 [--adsense ca-pub-XXXX] [--gsc 코드] [--naver 코드] [--email 메일]
"""
import json, os, re, shutil, argparse, html, math
from articles import ARTICLES, DATE

ap = argparse.ArgumentParser()
ap.add_argument('--site', default='https://yugioh-portal.example')
ap.add_argument('--adsense', default='')      # ca-pub-XXXXXXXXXXXXXXXX
ap.add_argument('--gsc', default='')          # google-site-verification
ap.add_argument('--naver', default='')        # naver-site-verification
ap.add_argument('--email', default='')
ap.add_argument('--out', default='/home/claude/site_out')
ap.add_argument('--data', default='/home/claude/duelsise')
ap.add_argument('--prices', default='')
A = ap.parse_args()
SITE = A.site.rstrip('/')
OUT = A.out
BUILD = os.path.dirname(os.path.abspath(__file__))
YT = 'https://www.youtube.com/@%EB%9D%BC%EC%9D%98%EC%9D%B5%EC%8B%A0%EB%A3%A1'
DATE_DOT = DATE.replace('-', '.')
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)

cards = json.load(open(os.path.join(A.data,'cards.json')))
BANH = {}
try:
    import unicodedata as _ud0
    _nk0 = lambda x: re.sub(r'[\s・･\-－―‐=＝]', '', _ud0.normalize('NFKC', x or '')).lower()
    _J0 = {}
    for _c in json.load(open(os.path.join(A.data, 'cards.json'))):
        if _c.get('j'): _J0.setdefault(_nk0(_c['j']), _c['i'])
    for _L in reversed(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ban_history.json')))['lists']):
        for _sec, _n, _t in _L['ch']:
            _id = _J0.get(_nk0(_n))
            if _id is not None:
                _t2 = _t.replace('新規・', '새로 ').replace('⇒', ' → ').replace('準制限', '준제한').replace('禁止', '금지').replace('制限', '제한').replace('解除', '무제한')
                BANH.setdefault(_id, []).append((_L['date'], _t2))
except Exception as _ex:
    print('ban history skip', _ex)
TEXTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'texts.json')))
try: META = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'meta.json')))
except Exception: META = {'cards':{},'n':{}}
try: TDECKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tdecks.json')))
except Exception: TDECKS = []
setnames = json.load(open(os.path.join(BUILD, 'setnames.json')))
BYID = {c['i']: c for c in cards if c.get('i')}
from collections import Counter as _C
NAMECNT = _C(c['k'] for c in cards)

PCODE_KO = {'UT01':'유틸리티 셀렉션','BETB':'비욘드 더 브레이브','WPP7':'월드 프리미어 팩 2026','SYP3':'시너지 팩 03 -히어로즈 유니버스-','26LP':'리미티드 팩 WORLD CHAMPIONSHIP 2026','RV01':'레볼루션 부스터 -툰 / 위치크래프트 / 언체인드-','CORI':'카오스 오리진즈','LOCR':'리미트 오버 컬렉션 -더 라이벌즈-','LOCH':'리미트 오버 컬렉션 -더 히어로즈-','LOSP':'리미트 오버 스페셜 팩','BLZD':'블레이징 도미니온','26PP':'프리미엄 팩 2026','TW03':'터미널 월드 3','SYP2':'시너지 팩 02 -더 제너레이션 넥스트-','CH02':'THE CHRONICLES DECK 정령술의 마스터','BPRO':'버스트 프로토콜','DDS1':'디럭스 듀얼 세트 섬도희','AE25':'어드밴스드 이벤트 팩 2026 Vol.2','AE24':'어드밴스드 이벤트 팩 2026 Vol.1','SD48':'스트럭처 덱 -파워 오브 펠로우즈-','WPP6':'월드 프리미어 팩 2025','DBPR':'팬텀 리벤저스','ULSP':'얼티미트 스페셜 팩','DOOD':'둠 오브 디멘션즈','TTP1':'택티컬 트라이 팩 -흑마도 / 히어로 / 미캉코-','25PP':'프리미엄 팩 2025','DUAD':'듀얼리스트 어드밴스','PRTB':'프리즈마틱 트리니티 박스','DBJH':'저스티스 헌터즈'}
PDATE = {'UT01':'2026.11.12','BETB':'2026.10.13','WPP7':'2026.09.17','SYP3':'2026.09.10','26LP':'2026.08.29','RV01':'2026.08.13','CORI':'2026.07.14','LOCR':'2026.06.23','LOCH':'2026.05.15','BLZD':'2026.04.09','26PP':'2026.03.24','TW03':'2026.03.05','SYP2':'2026.02.11','CH02':'2026.02.05','BPRO':'2026.01.07','DDS1':'2026.10.15','SD48':'2025.12.19','WPP6':'2025.12.12','DBPR':'2025.11.21','ULSP':'2025.10.31','DOOD':'2025.09.26','TTP1':'2025.09.16','DUAD':'2025.07.18','PRTB':'2025.07.18','DBJH':'2025.06.11'}
# 조사한 시세 (2026.11.25)
TRACK = {
 '블랙 매지션': {'kr':('QCAC-KR018',2500,9),'jp':(80,'R','TTP1-JP004')},
 '블랙 매지션 걸': {'kr':('MFC-KR000',142500,8),'jp':(7980,'QCSE','QCAC-JP019')},
 '푸른 눈의 백룡': {'kr':('20AP-KR000',50000,21),'jp':(50,'N','SD47-JP001')},
 '붉은 눈의 흑룡': {'kr':('SDJ-KR001',13500,6),'jp':(80,'UR','QCAC-JP022')},
 '오시리스의 천공룡': {'kr':('MVP1-KR051',9500,4),'jp':(320,'UR','LPST-JP046')},
 '라의 익신룡': {'kr':('15AX-KRY59',20000,2),'jp':(680,'UR','LPST-JP048')},
 '오벨리스크의 거신병': {'kr':('15AX-KRY58',18000,3),'jp':(320,'UR','LPST-JP047')},
 '봉인된 엑조디아': {'kr':('GS06-KR010',1000,3),'jp':(120,'P-N','20AP-JP011')},
 '증식의 G': {'kr':('RC03-KR004',2000,3),'jp':(80,'N','TT02-JPA10')},
 '무한포영': {'kr':('RC03-KR049',3000,3),'jp':(500,'R','TTP1-JP090')},
 '하루 우라라': {'kr':('RC03-KR010',8500,2),'jp':(220,'N','SD48-JP017')},
 '무덤의 지명자': {'kr':('RC03-KR040',650,4),'jp':(50,'N','SD48-JP027')},
 '해피의 깃털': {'kr':('QCAC-KR024',500,2),'jp':(80,'N','TT01-JPB19')},
 '원시생명체 니비루': {'kr':('QCAC-KR010',1950,2),'jp':(120,'SR','QCAC-JP010')},
 '궁극의 푸른 눈의 백룡': {'kr':('PP01-KR010',9250,4),'jp':(320,'N','MSC1-JP001')},
 '스타더스트 드래곤': {'kr':('DP00-KRSE1',25000,7),'jp':(50,'N','SD48-JP036')},
}

# ---------- pack index ----------
packs = {}
for c in cards:
    for code, rar in c.get('ks', []):
        if '-' not in code: continue
        p = code.split('-')[0]
        packs.setdefault(p, []).append((code, c['i'], c['k'], rar))
def pname(p):
    return PCODE_KO.get(p) or setnames.get(p) or p
def num_key(code):
    m = re.search(r'(\d+)$', code); return (re.sub(r'\d+$', '', code), int(m.group(1)) if m else 0)
for p in packs: packs[p].sort(key=lambda x: num_key(x[0]))

# ---------- layout ----------
ICON = {'home':'<path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/>','cards':'<rect x="6" y="3" width="12" height="18" rx="1.5"/><circle cx="12" cy="12" r="3"/>','prices':'<path d="M4 19h16M6 15l4-4 3 3 5-6"/>','deck':'<rect x="5" y="7" width="11" height="14" rx="1.5"/><path d="M9 3h9a1.5 1.5 0 0 1 1.5 1.5V17"/>','news':'<rect x="4" y="5" width="16" height="15" rx="1.5"/><path d="M4 10h16M9 3v4M15 3v4"/>','guide':'<path d="M5 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H5zM19 4h-4a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h4z"/>'}
NAV = [('home','홈','/'),('cards','카드','/#cards'),('prices','시세','/#prices'),('deck','덱','/#deck'),('news','소식','/packs/'),('guide','가이드','/guide/')]
_ADP = os.path.join(BUILD, 'adsense.txt')
if not A.adsense and os.path.exists(_ADP):
    _v = open(_ADP).read().strip()
    if re.fullmatch(r'ca-pub-\d{10,20}', _v): A.adsense = _v
_nv = os.path.join(BUILD, 'naver_verify.txt')
NAVER_V = open(_nv).read().strip() if os.path.exists(_nv) else ''
NAVER_V = NAVER_V if re.fullmatch(r'[0-9a-f]{20,64}', NAVER_V) else ''
# 카카오 애드핏: _src/adfit.json = {"pc":"DAN-xxxx","mo":"DAN-yyyy"} (애드핏에서 받은 광고 단위 ID)
try: ADFIT = json.load(open(os.path.join(BUILD, 'adfit.json')))
except Exception: ADFIT = {}
ADFIT = {k: v for k, v in ADFIT.items() if k in ('pc', 'mo') and isinstance(v, str) and re.fullmatch(r'DAN-[A-Za-z0-9]{6,30}', v)}
def adfit_slot():
    if not ADFIT: return ''
    h = '<div class="adslot" aria-label="광고"><span class="adlab">광고</span>'
    if ADFIT.get('pc'): h += f'<ins class="kakao_ad_area adp" style="display:none" data-ad-unit="{ADFIT["pc"]}" data-ad-width="728" data-ad-height="90"></ins>'
    if ADFIT.get('mo'): h += f'<ins class="kakao_ad_area adm" style="display:none" data-ad-unit="{ADFIT["mo"]}" data-ad-width="320" data-ad-height="100"></ins>'
    return h + '<script async src="https://t1.daumcdn.net/kas/static/ba.min.js"></script></div>'

def head_common(title, desc, path, og_type='website', noindex=False, og_image=''):
    url = SITE + path
    h = ['<meta charset="utf-8">','<meta name="viewport" content="width=device-width, initial-scale=1">',
         f'<title>{e(title)}</title>', f'<meta name="description" content="{e(desc)}">',
         f'<link rel="canonical" href="{e(url)}">',
         f'<meta property="og:site_name" content="유희왕 정보포털">', f'<meta property="og:title" content="{e(title)}">',
         f'<meta property="og:description" content="{e(desc)}">', f'<meta property="og:type" content="{og_type}">',
         f'<meta property="og:url" content="{e(url)}">', f'<meta property="og:locale" content="ko_KR">',
         f'<meta property="og:image" content="{e(og_image or SITE + "/assets/og.png")}">', '<meta name="twitter:card" content="summary_large_image">', '<meta name="theme-color" content="#0a0a0b">',
         '<link rel="icon" href="/favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="/icon-192.png">', '<link rel="manifest" href="/manifest.webmanifest">',
         '<link rel="alternate" type="application/rss+xml" title="유희왕 정보포털" href="/rss.xml">']
    if noindex: h.append('<meta name="robots" content="noindex">')
    if A.gsc: h.append(f'<meta name="google-site-verification" content="{e(A.gsc)}">')
    if NAVER_V: h.append(f'<meta name="naver-site-verification" content="{e(NAVER_V)}">')
    if A.naver: h.append(f'<meta name="naver-site-verification" content="{e(A.naver)}">')
    if A.adsense: h.append(f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(A.adsense)}" crossorigin="anonymous"></script>')
    return '\n'.join(h)

import hashlib as _hl
def _ver(fn):
    try: return _hl.md5(open(os.path.join(BUILD, fn),'rb').read()).hexdigest()[:8]
    except Exception: return '1'
VCSS, VPRICE, VSTATS = _ver('site.css'), _ver('price.js'), _ver('stats.js')
def page(title, desc, path, body, active='', jsonld=None, og_type='website', noindex=False, crumbs=None, og_image=''):
    nav = ''.join(f'<a href="{href}"{" aria-current=\"page\"" if k==active else ""}><svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg><span>{l}</span></a>' for k,l,href in NAV)
    ld = []
    if crumbs:
        ld.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(crumbs)]})
    if jsonld: ld.extend(jsonld if isinstance(jsonld, list) else [jsonld])
    ldh = ''.join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False)}</script>' for x in ld)
    bc = ''
    if crumbs:
        bc = '<nav class="bc" aria-label="현재 위치">' + ' <span>›</span> '.join(f'<a href="{u}">{e(n)}</a>' if i < len(crumbs)-1 else f'<span aria-current="page">{e(n)}</span>' for i,(n,u) in enumerate(crumbs)) + '</nav>'
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
{head_common(title, desc, path, og_type, noindex, og_image)}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800&family=Inter:wght@500;600;700&display=swap" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;800&family=Inter:wght@500;600;700&display=swap"></noscript>
<link rel="stylesheet" href="/assets/site.css?v={VCSS}">
{ldh}
</head>
<body>
<div class="topbar"><div class="tin"><a class="brand" href="/">유희왕 <b>정보포털</b><small>비공식 팬 포털</small></a><form class="tsearch" role="search" action="/" onsubmit="var v=this.q.value.trim();if(v)location.href='/#s-'+encodeURIComponent(v);return false"><input name="q" type="search" placeholder="카드 검색 (초성 OK)" aria-label="카드 검색" autocomplete="off"></form><nav class="mainnav" aria-label="메뉴">{nav}</nav></div></div>
<main class="wrap pg">{bc}{body}{adfit_slot() if (not noindex and path not in ("/about/","/privacy/","/terms/","/contact/","/404.html")) else ""}</main>
<footer><div class="wrap fw"><div class="instb"><button type="button" class="btn" data-install hidden>📱 유희왕 정보포털 앱으로 설치</button><p id="iosinst" class="mute" hidden>아이폰: Safari 아래 공유 버튼 → 「홈 화면에 추가」를 누르세요.</p></div>
<div><a class="fbrand" href="/">유희왕 정보포털</a><p>카드 검색 · 시세 · 금제 · 덱 빌더 · 팩 발매 정보를 모은 비공식 팬 포털이에요.</p></div>
<div><p class="fl"><a href="/about/">소개</a><a href="/guide/">가이드</a><a href="/ban/">금제 리스트</a><a href="/meta/">대회 채용률</a><a href="/recipe/">덱 레시피</a><a href="/card-search/">카드 검색</a><a href="https://www.youtube.com/@%EB%9D%BC%EC%9D%98%EC%9D%B5%EC%8B%A0%EB%A3%A1" target="_blank" rel="noopener">운영자 유튜브 라의익신룡</a><a href="/deck-recommend/">덱 추천</a><a href="/deck-builder/">덱 빌더</a><a href="/hand-calculator/">확률 계산기</a><a href="/life-calculator/">라이프 계산기</a><a href="/pack-sim/">팩 시뮬레이터</a><a href="/structure-deck/">스트럭처 덱</a><a href="/rank/">랭킹</a><a href="/release/">발매 목록</a><a href="/quiz/">카드 퀴즈</a><a href="/packs/">팩별 카드</a><a href="/unreleased/">한판 미발매 카드</a><a href="/theme/">카드군</a><a href="/#decks">덱 공유</a><a href="/#trade">카드 거래</a><a href="/#talk">토론</a><a href="/updates/">업데이트 기록</a><a href="/privacy/">개인정보처리방침</a><a href="/terms/">이용약관</a><a href="/contact/">문의</a></p>
<p>이 사이트는 코나미 및 권리자와 관계없는 비공식 팬 사이트예요. 카드 그림은 YGOPRODeck에서 받아 참고용으로 보여주며, 저작권자가 요청하면 바로 내려요. 시세는 조사일 기준 참고 정보이며 실제 거래가와 다를 수 있어요.</p>
<p>카드 데이터 · <a href="https://github.com/DawnbrandBots/yaml-yugi" rel="noopener">YAML Yugi</a> (AGPL-3.0), 가공 데이터 <a href="/cards.json">cards.json</a> 공개 · 유희왕 관련 명칭의 권리는 ©Studio Dice/SHUEISHA, TV TOKYO, KONAMI에 있어요.</p></div>
<p class="credit">카드 이름·이미지의 저작권은 ©Studio Dice/SHUEISHA, TV TOKYO, KONAMI에 있어요. 이미지 삭제를 원하시면 <a href="/contact/">문의</a>로 알려주세요.</p></div></footer><script src="/assets/price.js?v={VPRICE}" defer></script><script src="/assets/stats.js?v={VSTATS}" defer></script>
</body>
</html>'''

def write(path, content):
    fp = os.path.join(OUT, path.lstrip('/'))
    if path.endswith('/'): fp = os.path.join(fp, 'index.html')
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w', encoding='utf-8').write(content)

# ---------- helpers ----------
def kind_text(c):
    f = c.get('f', [])
    if c.get('t') == 'M':
        race = f[0] if f else ''
        frames = f[1] if len(f) > 1 else ''
        attr = next((x for x in f if x in ('빛','어둠','땅','물','화염','바람','신')), '')
        lv = next((x for x in f if x.startswith(('레벨','랭크','링크'))), '')
        s = f'{attr} 속성 {race}족 {frames.replace("·"," ")} 몬스터'.strip()
        return s + (f'({lv})' if lv else '')
    prop = f[1] if len(f) > 1 else ''
    return f'{prop} {"마법" if c.get("t")=="S" else "함정"} 카드'.strip()
def max_copies(c): return {'금지':0,'제한':1,'준제한':2}.get(c.get('l',''),3)
def odb(i): return f'https://www.db.yugioh-card.com/yugiohdb/card_search.action?ope=2&cid={i}&request_locale=ko'
from urllib.parse import quote as _q
def qa(i): return f'https://www.db.yugioh-card.com/yugiohdb/faq_search.action?ope=4&cid={i}&request_locale=ja'
def nv(k): return 'https://search.shopping.naver.com/search/all?query=' + _q('유희왕 ' + k)
def jn(k): return 'https://web.joongna.com/search/' + _q('유희왕 ' + k)
THEMES = json.load(open(os.path.join(A.data,'themes.json')))
_RS0 = {'앤젤레키':'angelechy','삼환마':'sacred-beasts','빛과 어둠의 의식':'light-and-darkness-ritual','참악':'fiendsmith','라이젤':'ryzeal','레이즈 문':'raise-moon','블랙 매지션':'dark-magician','스네이크아이':'snake-eye','낙인':'branded','M∀LICE':'maliss','현람한':'radiant-typhoon','천배룡':'tenpai-dragon','감옥신':'power-patron','엘펜노츠':'elfnote','하피':'harpie','아마조네스':'amazoness','아르스＝마그나':'ars-magna','미츠루기':'mitsurugi','툰':'toon','언체인드':'unchained','섬도희':'sky-striker','블리츠클리크':'blitzclique','아자미나':'azamina'}
_TS0 = {t[0]: t[2] for t in THEMES}
REC_AVAIL = {}
for _ko, _n in __import__('collections').Counter(t for d in TDECKS for t in d['arch'][:2]).items():
    _sl = _RS0.get(_ko) or _TS0.get(_ko) or (re.sub(r'[^a-z0-9]+', '-', _ko.lower()).strip('-') if re.search(r'[a-z]', _ko.lower()) else None)
    if _n >= 2 and _sl and _sl != 'not-found': REC_AVAIL[_ko] = _sl
THC = {}
for ko, en, sl, ids in THEMES:
    for i in ids: THC.setdefault(i, []).append((ko, sl))
def bj(k): return 'https://m.bunjang.co.kr/search/products?q=' + __import__('urllib.parse',fromlist=['quote']).quote('유희왕 ' + k)
def yj(j):
    import unicodedata, urllib.parse
    return 'https://yuyu-tei.jp/sell/ygo/s/search?search_word=' + urllib.parse.quote(unicodedata.normalize('NFKC', j))
def won(n): return f'{n:,}원'

# ---------- card pages ----------
UNOTE = '<p class="unote"><b>한글판 미발매</b> 일본판으로만 나온 카드예요. 한글판 발매 전까지는 일판으로 구하거나 한글판 수록을 기다려야 해요. <a href="/unreleased/">한판 미발매 카드 전체 보기 →</a></p>'
PRICES = {}
_pp = A.prices or os.path.join(A.data,'prices.json')
if os.path.exists(_pp):
    PRICES = json.load(open(_pp))
def ovp(i):
    v = (PRICES.get('p') or {}).get(str(i))
    if v:
        return f'<div class="ovp" data-id="{i}"><span class="lab">해외 시세 · TCGplayer·Cardmarket 중 낮은 값 원화 환산</span><b>약 {v[0]:,}원</b><small>영문판 기준 · {e(PRICES.get("d",""))}</small></div>'
    return f'<div class="ovp" data-id="{i}"><span class="lab">해외 시세</span><small>매일 자동으로 갱신돼요</small></div>'
# 팩 개봉 시뮬레이터에 넣을 한글판 정규 부스터(새 정규 부스터가 나오면 맨 앞에 코드 추가)
PSIM_CODES = ('BETB', 'CORI', 'BLZD', 'BPRO', 'DOOD', 'DUAD')
_PSIM_OF = {}
for _pc in PSIM_CODES:
    for _x in packs.get(_pc, []): _PSIM_OF.setdefault(_x[1], _pc)
def qsum(i, k):
    it = []
    t = TRACK.get(k)
    if t and t.get('kr') and t['kr'][1]: it.append(f'<a href="#px"><small>한판 시세</small><b>{won(t["kr"][1])}</b></a>')
    v = (PRICES.get('p') or {}).get(str(i))
    if v: it.append(f'<a href="#px"><small>해외 시세</small><b>약 {int(v[0]):,}원</b></a>')
    m = META['cards'].get(str(i)) or {}
    if m.get('o') and META['n'].get('o'): it.append(f'<a href="#use"><small>OCG 대회 채용률</small><b>{m["o"][0]/META["n"]["o"]*100:.0f}%</b></a>')
    elif m.get('t') and META['n'].get('t'): it.append(f'<a href="#use"><small>TCG 대회 채용률</small><b>{m["t"][0]/META["n"]["t"]*100:.0f}%</b></a>')
    return f'<div class="qsum">{"".join(it)}</div>' if it else ''
NKNOTE = '<p class="unote"><b>한글명 미정</b> 아직 한글판으로 나오지 않아 공식 한국어 이름이 없어요. 일본어 이름으로 표시하고, 한글판이 나오면 한국어 이름으로 바꿔요.</p>'
def cp_card(c):
    if is_thin(c) or not c.get('ks'): return ''
    codes = list(dict.fromkeys(k[0].split('-')[0] for k in c['ks'] if k and '-' in k[0]))
    items = [(cp_pack_query(pc), f'{pname(pc)} 쿠팡에서 보기') for pc in codes[:2] if len({r[1] for r in packs.get(pc, [])}) >= 3]
    b = cp_block(items)
    return f'<section class="sec"><h2>이 카드가 들어 있는 상품 사기</h2>{b}</section>' if b else ''

THMEM = {}
for _t in THEMES: THMEM[_t[2]] = _t[3]
def card_faq(c):
    m = META.get('cards', {}).get(str(c['i']))
    if not m: return ''
    k = c['k']; lim = c.get('l') or ''
    mx = {'금지': 0, '제한': 1, '준제한': 2}.get(lim, 3)
    qa = []
    qa.append((f'{k}는 덱에 몇 장까지 넣을 수 있나요?', f'현재 OCG 금제 기준 <b>{lim or "제한 없음"}</b>이라 {"덱에 넣을 수 없어요" if mx == 0 else f"메인·엑스트라·사이드를 합쳐 {mx}장까지 넣을 수 있어요"}. 금제는 1·4·7·10월에 바뀌니 <a href="/ban/">최신 금제</a>를 확인하세요.'))
    th = [x for x in m.get('th', []) if x in REC_AVAIL][:3]
    o = m.get('o'); N = META['n']
    if o and N.get('o'):
        qa.append((f'{k}는 대회에서 얼마나 쓰이나요?', f'최근 일본·아시아 OCG 대회 상위권 덱 {N["o"]}개 중 {o[0]}개({o[0]/N["o"]*100:.0f}%)가 넣었고, 넣은 덱은 평균 {o[1]:.1f}장을 썼어요.' + (f' 주로 {", ".join(f"<a href=\"/recipe/{REC_AVAIL[x]}/\">{e(x)}</a>" for x in th)} 덱에서 쓰여요.' if th else '')))
    elif th:
        qa.append((f'{k}는 어떤 덱에서 쓰나요?', '최근 대회에서는 ' + ', '.join(f'<a href="/recipe/{REC_AVAIL[x]}/">{e(x)}</a>' for x in th) + ' 덱에서 쓰였어요.'))
    pv = (PRICES.get('p') or {}).get(str(c['i']))
    ks = c.get('ks', [])
    if pv or ks:
        qa.append((f'{k} 가격은 얼마인가요?', (f'해외 시세는 1장에 약 {int(pv[0]):,}원이에요({PRICES.get("d","")} 기준, 영문판 최저가 원화 환산). ' if pv else '') + (f'한글판은 {len(ks)}개 버전이 있어서 카드 번호와 레어도에 따라 값이 달라요. 아래 「시세」의 한판 시세 바로가기로 같은 번호 매물을 비교하세요.' if ks else '아직 한글판이 없어요.')))
    return '<section class="sec"><h2>자주 묻는 질문</h2>' + ''.join(f'<h3 class="eh">{e(q)}</h3><p>{a2}</p>' for q, a2 in qa) + '</section>'

def sib_sec(c):
    th = THC.get(c['i'], [])
    if not th: return ''
    ko, sl = th[0]
    ids = [x for x in THMEM.get(sl, []) if x != c['i'] and x in BYID and not is_thin(BYID[x])]
    if not ids: return ''
    # 대회 채용 많은 순 → 나머지
    sc = lambda x: -((META.get('cards', {}).get(str(x)) or {}).get('o') or [0])[0]
    ids = sorted(ids, key=sc)[:12]
    rec = f' · <a href="/recipe/{REC_AVAIL[ko]}/">{e(ko)} 덱 레시피 →</a>' if ko in REC_AVAIL else ''
    return f'<section class="sec"><h2>「{e(ko)}」 카드군의 다른 카드</h2><ul class="grid2">' + ''.join(f'<li><a href="/card/{x}/">{e(BYID[x]["k"])}</a></li>' for x in ids) + f'</ul><p><a href="/theme/{sl}/">{e(ko)} 카드 {len(THMEM.get(sl, []))}장 전체 보기 →</a>{rec}</p></section>'

def effect_sec(c):
    t = TEXTS.get(str(c['i']))
    if not t: return ''
    h = ''
    if len(t) > 1 and t[1]:
        h += f'<h3 class="eh">펜듈럼 효과</h3><p class="eff">{e(t[1]).replace(chr(10),"<br>")}</p><h3 class="eh">몬스터 효과</h3>'
    h += f'<p class="eff">{e(t[0]).replace(chr(10),"<br>")}</p>'
    return f'<section class="sec"><h2>카드 효과</h2>{h}<p class="mute">한글판 공식 카드 텍스트 기준이에요. 실제 처리 방법은 아래 「판정 Q&amp;A」에서 확인하세요.</p></section>'
def meta_sec(c):
    m = META['cards'].get(str(c['i']))
    if not m: return ''
    N = META['n']; rows = ''
    for key, lab in (('o','일본·아시아 OCG 대회'),('t','미국·유럽 TCG 대회')):
        v = m.get(key)
        if v and N.get(key):
            rows += f'<tr><td>{lab}</td><td><b>{v[0]/N[key]*100:.1f}%</b> <small>({v[0]}/{N[key]}덱)</small></td><td>평균 {v[1]:.1f}장</td><td>{"사이드 " + str(v[2]) + "덱" if len(v)>2 and v[2] else "-"}</td></tr>'
    if not rows: return ''
    th = ''.join((f'<a href="/recipe/{REC_AVAIL[x]}/">{e(x)} 덱 레시피</a>' if x in REC_AVAIL else f'<span>{e(x)}</span>') for x in m.get('th',[])[:6])
    wi = ''.join(f'<li><a href="/card/{x}/">{e(BYID[x]["k"])}</a></li>' for x in m.get('w',[]) if x in BYID)[:4000]
    _PL={'Winner':'우승','Runner-Up':'준우승','3rd Place':'3위','Top 4':'4강','Top 8':'8강','Top 16':'16강','Top 32':'32강','Top 64':'64강'}
    def _pl(x):
        for k2,v2 in _PL.items():
            if k2 in x: return v2
        return ''
    def _rk(x):
        for n2,k2 in enumerate(_PL):
            if k2 in x: return n2
        return 9
    _dl = sorted([d for d in TDECKS if str(c['i']) in d['m'] or str(c['i']) in d['e'] or c['i'] in d['m'] or c['i'] in d['e']], key=lambda d: (d['f'] != 'O', _rk(d['place']), -int(re.sub(r'[^0-9]','',d['pl']) or 0)))[:8]
    _dt = ('<h3 class="eh">이 카드가 들어간 대회 입상 덱</h3><table class="tb"><thead><tr><th>대회</th><th>순위</th><th>덱</th><th>넣은 장수</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(d["tn"])} <small>{e(d["date"])}</small></td><td>{_pl(d["place"])}</td><td><a href="https://ygoprodeck.com/deck/{e(d["slug"])}" target="_blank" rel="noopener nofollow">{e(" ".join(d["arch"][:3]))}</a></td><td>{(d["m"].get(str(c["i"])) or d["m"].get(c["i"]) or d["e"].get(str(c["i"])) or d["e"].get(c["i"]) or 0)}장</td></tr>' for d in _dl) + '</tbody></table>') if _dl else ''
    return (f'<section class="sec" id="use"><h2>대회에서 얼마나 쓰이나</h2><p class="mute">최근 대회 상위 덱 {META.get("total",0)}개({e(META.get("range",""))}) 중 메인·엑스트라에 넣은 비율이에요. <a href="/meta/">전체 채용률 순위 보기 →</a></p>'
            f'<table class="tb"><thead><tr><th>대회</th><th>채용률</th><th>넣은 장수</th><th>사이드 채용</th></tr></thead><tbody>{rows}</tbody></table>'
            + (f'<p class="mute" style="margin-top:10px">주로 쓰인 덱</p><div class="tags">{th}</div>' if th else '')
            + (f'<h3 class="eh">같이 자주 쓰이는 카드</h3><ul class="grid2">{wi}</ul>' if wi else '') + _dt + '</section>')

# ---------- 쿠팡 파트너스 ----------
def _jl(n, d):
    fp = os.path.join(BUILD, n)
    try: return json.load(open(fp))
    except Exception: return d
CP_CFG = _jl('coupang.json', {})            # {"tracking":"AF1234567","banner_id":123456} : 가입 후 채움
CP_LINKS = {**_jl('coupang_links.json', {}), **_jl('coupang_manual.json', {})}   # 검색어 → 파트너스 링크
CP_QUERIES = set()
CP_NOTE = '<p class="cpnote">이 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>'
def cp_q(q):
    CP_QUERIES.add(q); return CP_LINKS.get(q)
def cp_btn(q, label):
    u = cp_q(q)
    if not u or not u.startswith('https://link.coupang.com/'): return ''
    return f'<a class="btn cpbtn" href="{e(u)}" target="_blank" rel="sponsored nofollow noopener">{e(label)}</a>'
def cp_banner():
    bid, tr = CP_CFG.get('banner_id'), CP_CFG.get('tracking')
    if not (isinstance(bid, int) and isinstance(tr, str) and re.fullmatch(r'AF\d{5,10}', tr)): return ''
    return (f'<section class="sec cpwrap"><h2>관련 상품</h2><script src="https://ads-partners.coupang.com/g.js"></script>'
            f'<script>new PartnersCoupang.G({{"id":{bid},"template":"carousel","trackingCode":"{tr}","width":"680","height":"140","tsource":""}});</script>{CP_NOTE}</section>')
def cp_pack_query(p):
    nm = pname(p)
    return f'유희왕 {nm}' if re.search(r'[가-힣]', nm) else f'유희왕 {p}'
def cp_block(items):
    btns = ''.join(cp_btn(q, l) for q, l in items)
    return f'<div class="cpbox">{btns}{CP_NOTE}</div>' if btns else ''

NAMEEN = __import__('collections').Counter((c['k'], c.get('e')) for c in cards)
def eff_list(cs, lim=40, n=150):
    out = ''
    for c in cs[:lim]:
        t = (TEXTS.get(str(c['i'])) or [''])[0].replace(chr(10), ' ')
        if t: out += f'<li><a href="/card/{c["i"]}/"><b>{e(c["k"])}</b></a><p>{e(t[:n])}{"…" if len(t) > n else ""}</p></li>'
    return f'<ul class="efl">{out}</ul>' if out else ''

def is_thin(c):
    # 한글 효과도 없고 대회 데이터도 없는 카드(주로 한글판 미발매)는 검색에 내보내지 않는다 (애드센스: 내용이 적은 페이지)
    return str(c['i']) not in TEXTS and str(c['i']) not in META.get('cards', {})

def card_page(c):
    i = c['i']; k = c['k']; j = c.get('j',''); en = c.get('e','')
    ks = c.get('ks', [])
    lim = c.get('l') or ''
    mx = max_copies(c)
    lim_txt = f'{lim} ({mx}장까지)' if lim else '제한 없음 (3장까지)'
    if lim == '금지': lim_txt = '금지 (덱에 넣을 수 없음)'
    rep = ks[0] if ks else None
    first = f'{e(k)}{"(" + e(j) + ")" if j else ""}은(는) {e(kind_text(c))}이에요. '
    first += (f'한글판으로 {len(ks)}개 버전이 나왔고, ' if ks else '아직 한글판 수록 정보가 없고, ')
    first += f'현재 OCG 금제는 <b>{e(lim_txt)}</b>이에요.'
    stats = ''
    if c.get('s'):
        a, d = c['s'][0], (c['s'][1] if len(c['s'])>1 else None)
        stats = f'<div class="kv"><span>공격력</span><b>{e(a if a is not None else "?")}</b>' + (f'<span>수비력</span><b>{e(d)}</b>' if d is not None else '') + '</div>'
    _mm = (META['cards'].get(str(i)) or {}).get('o'); _r = (_mm[0]/META['n']['o']) if _mm and META['n'].get('o') else 0
    _hb = ('<span class="tagb hot">HOT · 대회 채용률 ' + f'{_r*100:.0f}%</span>') if _r >= 0.4 else (('<span class="tagb pop">인기 · 대회 채용 ' + f'{_r*100:.0f}%</span>') if _r >= 0.1 else '')
    tags = _hb + ''.join(f'<span>{e(x)}</span>' for x in c.get('f',[])) + (f'<span class="ban">{e(lim)}</span>' if lim else '')
    vrows = ''.join(f'<tr><td><a href="/pack/{e(code.split("-")[0])}/">{e(code)}</a></td><td>{e(r or "레어도 미상")}</td><td>{e(pname(code.split("-")[0]))}</td></tr>' for code, r in ks)
    vt = f'<table class="tb"><thead><tr><th>카드 번호</th><th>레어도</th><th>수록 상품</th></tr></thead><tbody>{vrows}</tbody></table>' if ks else '<p class="mute">한글판 수록 정보가 아직 없어요. 일본판·영문판으로만 나온 카드일 수 있어요.</p>'
    t = TRACK.get(k)
    price = ''
    if t:
        kc, km, kn = t['kr']; jy, jr, jc = t['jp']
        price = f'<div class="pgrid"><div class="pbox"><span class="lab">한판 · 번개장터 매물 중간값</span><b>{won(km)}</b><small>{e(kc)} · 매물 {kn}개{" (적음)" if kn<5 else ""} · {DATE_DOT} 조사</small></div><div class="pbox"><span class="lab">일판 최저가 · 유유테이 (재고 있음)</span><b>¥{jy:,}</b><small>{e(jr)} · {e(jc)} · {DATE_DOT} 조사</small></div></div>'
    links = f'<div class="links"><a href="{e(bj(k))}" rel="noopener" target="_blank">한판 시세 보기 · 번개장터 ↗</a>' + (f'<a href="{e(yj(j))}" rel="noopener" target="_blank">일판 시세 보기 · 유유테이 ↗</a>' if j else '') + f'<a href="{e(nv(k))}" rel="noopener" target="_blank">새 상품 가격 · 네이버쇼핑 ↗</a><a href="{e(jn(k))}" rel="noopener" target="_blank">중고 매물 · 중고나라 ↗</a><a href="{e(odb(i))}" rel="noopener" target="_blank">그림·효과 보기 · 공식 카드 DB ↗</a><a href="{e(qa(i))}" rel="noopener" target="_blank">판정 Q&amp;A 보기 · 공식 DB (일본어) ↗</a></div>'
    # 같은 팩 카드
    rel = ''
    if rep:
        p = rep[0].split('-')[0]
        sib = [x for x in packs.get(p, []) if x[1] != i]
        seen=set(); sib2=[]
        for x in sib:
            if x[1] in seen: continue
            seen.add(x[1]); sib2.append(x)
        sib2 = sib2[:12]
        if sib2:
            rel = f'<section class="sec"><h2>{e(pname(p))} 수록 카드</h2><ul class="grid2">' + ''.join(f'<li><a href="/card/{x[1]}/">{e(x[2])}</a><small>{e(x[0])}</small></li>' for x in sib2) + f'</ul><p><a class="more" href="/pack/{e(p)}/">{e(p)} 전체 카드 보기 →</a></p></section>'
    ptxt = ''
    if mx > 0:
        def prob(K, n, N=40): return 1 - math.comb(N-K, n)/math.comb(N, n)
        rows = ''.join(f'<tr><td>{K}장</td><td>{prob(K,5)*100:.1f}%</td><td>{prob(K,6)*100:.1f}%</td></tr>' for K in range(1, mx+1))
        ptxt = f'<section class="sec"><h2>덱에 넣으면 첫 패에 올 확률</h2><p class="mute">40장 덱 기준, 1장 이상 뽑을 확률이에요. 금제 때문에 {mx}장까지만 계산했어요.</p><table class="tb sm"><thead><tr><th>넣은 장수</th><th>선공 5장</th><th>후공 6장</th></tr></thead><tbody>{rows}</tbody></table><p><a href="/guide/probability/">확률 계산 원리 보기 →</a></p></section>'
    _ALI = {9455: '증G', 13631: '무포', 9279: '드롤', 8933: '뵐러', 19188: 'S:P 리틀나이트', 14741: '니비루', 13587: '와라시', 20500: '후와로스', 12950: '우라라'}
    alt = ' · '.join(x for x in [k.replace(' ','') if ' ' in k else '', j, en, ('흔히 「' + _ALI[i] + '」') if i in _ALI else ''] if x)
    _ns = k.replace(' ', '')
    _eff = (TEXTS.get(str(i)) or [''])[0].replace(chr(10), ' ')
    _m = META['cards'].get(str(i)) or {}
    _use = (f" 대회 상위 덱 채용률 {_m['o'][0]/META['n']['o']*100:.0f}%." if _m.get('o') and META['n'].get('o') else '')
    _pv = (PRICES.get('p') or {}).get(str(i))
    desc = (f'유희왕 {k}' + (f'({j})' if j else '') + ' 효과·시세·금제.' + (f' 효과: {_eff[:70]}…' if _eff else '') + (f' 해외 시세 약 {int(_pv[0]):,}원.' if _pv else '') + f' OCG {lim_txt}.' + _use)[:160]
    tk = (f'{k} ({en})' + (f' #{i}' if NAMEEN[(k, en)] > 1 else '')) if NAMECNT[k] > 1 and en else (f'{k} #{i}' if NAMECNT[k] > 1 else k)
    title = f'{tk} 효과·시세·금제' + (f' ({_ns})' if _ns != k and NAMECNT[k] == 1 else '') + ' - 유희왕 카드 | 유희왕 정보포털'
    body = f'''<article class="card">
<header class="ch"><figure class="cimgw"><img class="cimg" src="/img/{i}.jpg" alt="{e(k)} 카드 그림" width="210" height="306" onerror="this.parentNode.classList.add('noimg')"><a class="thumb" href="{e(odb(i))}" target="_blank" rel="noopener" aria-label="{e(k)} 그림 보기 (공식 카드 DB)"><span>그림·효과<br>보기</span></a></figure>
<div><p class="kick">{e(kind_text(c))}</p><h1>{e(k)}</h1>{f'<p class="alt">{e(alt)}</p>' if alt else ''}<div class="tags">{tags}</div>{stats}{qsum(i, k)}</div></header>
<p class="lead2">{first}</p>{NKNOTE if c.get('nk') else ''}{UNOTE if c.get('u') else ''}{''.join(f'<a class="thl" href="/theme/{sl}/">카드군 · {e(ko)} 전체 보기 →</a>' for ko, sl in THC.get(i, []))}
<div class="acts"><a class="btn" href="/#c-{i}">덱 빌더에 담기 · 관심 카드</a><a class="btn ghost" href="/ban/">금제 리스트 보기</a>{(f'<a class="btn ghost" href="/pack-sim/?p={_PSIM_OF[i]}">이 카드가 든 팩 까보기</a>') if i in _PSIM_OF else ""}<button type="button" class="btn ghost" data-share>공유하기</button></div>
{effect_sec(c)}{meta_sec(c)}{card_faq(c)}{sib_sec(c)}{cp_card(c)}{cp_banner() if not is_thin(c) else ''}<section class="sec" id="px"><h2>시세</h2>{ovp(i)}{price}{links}<p class="mute">시세 보는 법이 궁금하다면 <a href="/guide/price/">한판·일판 시세 보는 법</a>을 읽어보세요.</p></section>
<section class="sec"><h2>한글판 수록 버전 {len(ks)}개</h2>{vt}<p class="mute">같은 카드도 카드 번호와 레어도에 따라 가격이 달라요. <a href="/guide/card-number/">카드 번호 읽는 법</a></p></section>
<section class="sec"><h2>금제</h2><p>현재 OCG 기준 <b>{e(lim_txt)}</b>. 메인·엑스트라·사이드 덱을 합쳐 {mx}장까지 넣을 수 있어요. <span class="mute">데이터 {DATE_DOT} 기준</span></p>{(('<p>2026년 금제 변화: ' + ' → '.join(f'<b>{int(d[5:7])}월</b> {e(t)}' for d, t in BANH[i]) + ' <a href="/ban/history/">금제 변경 이력 전체 →</a></p>') if i in BANH else '')}</section>
{ptxt}{rel}
<p class="report">정보가 틀렸나요? 카드 이름과 바로잡을 내용을 <a href="/contact/">문의</a>로 보내주시면 확인 후 고칠게요.</p>
</article>'''
    crumbs = [('홈','/'),('카드','/#cards'),(k, f'/card/{i}/')]
    return page(title, desc, f'/card/{i}/', body, active='cards', crumbs=crumbs, noindex=is_thin(c), og_image=f'{SITE}/img/{i}.jpg')

n_cards = 0
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for c in cards:
    if not c.get('i'): continue
    write(f'/card/{c["i"]}/', card_page(c)); n_cards += 1

def _tbuy(ko, mem):
    ids = {c['i'] for c in mem}
    cnt = __import__('collections').Counter()
    for c in mem:
        for k in c.get('ks', []):
            code = (k[0] if isinstance(k, (list, tuple)) else k).split('-')[0]
            cnt[code] += 1
    top = [(code, n2) for code, n2 in cnt.most_common(8) if code in packs][:6]
    if len(top) < 2: return ''
    rows = ''.join(f'<tr><td><a href="/pack/{e(code)}/">{e(pname(code))}</a> <small>{e(code)}</small></td><td>{n2}장</td></tr>' for code, n2 in top)
    return f'<section class="sec"><h2>{e(ko)} 카드가 많이 든 한글판 상품</h2><p>「{e(ko)}」 카드를 모으려면 아래 상품부터 보세요. 같은 카드가 여러 상품에 다시 들어간 경우가 많아서, 수록 장수가 많은 상품이 효율적이에요. 미개봉 상품 대신 필요한 카드만 싱글로 사는 게 쌀 때도 있으니 카드 페이지의 시세도 같이 확인하세요.</p><table class="tb"><thead><tr><th>상품</th><th>{e(ko)} 카드</th></tr></thead><tbody>{rows}</tbody></table></section>'
def _tmeta(ko):
    L = [d for d in TDECKS if ko in d.get('arch', [])] if 'TDECKS' in globals() else []
    if not L: return ''
    o = sum(1 for d in L if d['f'] == 'O'); w = sum(1 for d in L if d['place'].startswith('Winner'))
    return f'<section class="sec"><h2>{e(ko)} 대회 성적</h2><p>최근 대회 상위권 덱 {META.get("total",0)}개 중 <b>{len(L)}개</b>가 「{e(ko)}」를 썼어요(일본·아시아 OCG {o}개{f", 우승 {w}번" if w else ""}). <a href="/meta/">대회 덱 분포·채용률 전체 보기 →</a></p></section>'

def _packhot(rows):
    ids = list(dict.fromkeys(r[1] for r in rows))
    L = sorted(((META['cards'][str(x)]['o'][0], x) for x in ids if str(x) in META.get('cards', {}) and META['cards'][str(x)].get('o')), reverse=True)[:8]
    if not L or not META['n'].get('o'): return ''
    return '<section class="sec"><h2>이 팩에서 대회에 많이 쓰이는 카드</h2><p class="mute">최근 일본·아시아 OCG 대회 상위권 덱 기준 채용률이에요.</p><table class="tb"><thead><tr><th>카드</th><th>대회 채용률</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="/card/{x}/">{e(BYID[x]["k"])}</a></td><td>{n/META["n"]["o"]*100:.0f}%</td></tr>' for n, x in L if x in BYID) + '</tbody></table></section>'

# ---------- pack pages ----------
for p, rows in packs.items():
    nm = pname(p)
    uniq = len({r[1] for r in rows})
    trs = ''.join(f'<tr><td>{e(code)}</td><td><a href="/card/{cid}/">{e(k)}</a></td><td>{e(r or "레어도 미상")}</td></tr>' for code, cid, k, r in rows)
    dt = PDATE.get(p)
    body = f'''<header class="phead"><p class="kick">팩 코드 {e(p)}{" · 한글판 " + dt + " 발매" if dt else ""}</p><h1>{e(nm)} 수록 카드 목록</h1>
<p class="lead2">{e(nm)}({e(p)})에 들어 있는 한글판 카드 {uniq}종을 카드 번호 순으로 정리했어요. 카드 이름을 누르면 시세와 금제, 다른 수록 버전을 볼 수 있어요.</p></header>
{cp_block([(cp_pack_query(p), '쿠팡에서 이 상품 보기')]) if uniq >= 3 else ''}<table class="tb"><thead><tr><th>카드 번호</th><th>카드 이름</th><th>레어도</th></tr></thead><tbody>{trs}</tbody></table>
{(f'<p class="acts"><a class="btn" href="/pack-sim/?p={p}">이 팩 까보기 · 개봉 시뮬레이터</a></p>' if p in PSIM_CODES else '')}{_packhot(rows)}<section class="sec"><h2>레어도 구성</h2><p>{e(' · '.join(f'{k2} {v2}장' for k2, v2 in __import__('collections').Counter(r or '레어도 미상' for _, _, _, r in rows).most_common()))}</p></section>
{('<section class="sec"><h2>수록 카드 효과 미리보기</h2>' + eff_list([BYID[x] for x in dict.fromkeys(r[1] for r in rows) if x in BYID]) + '</section>') if eff_list([BYID[x] for x in dict.fromkeys(r[1] for r in rows) if x in BYID]) else ''}'''
    write(f'/pack/{p}/', page((f'유희왕 {nm} ({p})' if nm != p else f'유희왕 {p}') + ' 수록 카드 목록·시세·레어도 | 유희왕 정보포털', f'{nm}({p}) 한글판 수록 카드 {uniq}종 목록. 카드 번호, 레어도, 시세 바로가기.', f'/pack/{p}/', body, active='news', crumbs=[('홈','/'),('팩별 카드','/packs/'),(f'{nm}', f'/pack/{p}/')], noindex=uniq < 3))

# packs index
recent = sorted([p for p in packs if p in PDATE], key=lambda p: PDATE[p], reverse=True)
rec_html = ''.join(f'<tr><td>{PDATE[p]}</td><td><a href="/pack/{p}/">{e(pname(p))}</a></td><td>{e(p)}</td><td>{len({r[1] for r in packs[p]})}종</td></tr>' for p in recent)
allp = sorted(packs, key=lambda p: p)
all_html = ''.join(f'<li><a href="/pack/{e(p)}/"><b>{e(p)}</b> {e(pname(p))}</a><small>{len({r[1] for r in packs[p]})}종</small></li>' for p in allp)
body = f'''<header class="phead"><h1>한글판 팩별 수록 카드</h1><p class="lead2">유희왕 한글판 상품 {len(packs)}개의 수록 카드를 팩 코드별로 정리했어요. 최근 발매 상품은 발매일 순으로, 나머지는 팩 코드 순으로 볼 수 있어요.</p></header>
<section class="sec"><h2>최근 한글판 발매</h2><table class="tb"><thead><tr><th>발매일</th><th>상품</th><th>코드</th><th>수록</th></tr></thead><tbody>{rec_html}</tbody></table><p class="mute">발매일은 유희왕 공식 카드 데이터베이스 기준이에요.</p></section>
<section class="sec"><h2>전체 상품 (팩 코드 순)</h2><ul class="plist2">{all_html}</ul></section>'''
write('/packs/', page('유희왕 한글판 팩별 수록 카드 목록 | 유희왕 정보포털', f'유희왕 한글판 상품 {len(packs)}개의 수록 카드 목록. 최신 팩 발매일과 카드 번호, 레어도를 한눈에.', '/packs/', body, active='news', crumbs=[('홈','/'),('팩별 카드','/packs/')]))

# ---------- ban page ----------
g = {'금지':[], '제한':[], '준제한':[]}
for c in cards:
    if c.get('l') in g: g[c['l']].append(c)
cols = ''.join(f'<section class="bcol"><h2>{k} <small>{len(v)}장 · {"0장" if k=="금지" else ("1장까지" if k=="제한" else "2장까지")}</small></h2><ul>' + ''.join(f'<li><a href="/card/{c["i"]}/">{e(c["k"])}</a></li>' for c in sorted(v, key=lambda x: x['k'])) + '</ul></section>' for k, v in g.items())
body = f'''<header class="phead"><h1>유희왕 최신 금제 리스트 (OCG)</h1><p class="lead2">한국과 일본에서 쓰는 OCG 기준 금지 {len(g["금지"])}장, 제한 {len(g["제한"])}장, 준제한 {len(g["준제한"])}장이에요. 카드 이름을 누르면 시세와 수록 버전을 볼 수 있어요. 데이터 {DATE_DOT} 기준이며, 대회 전에는 공식 발표를 꼭 확인하세요.</p>
<p><a href="/ban/history/">2026년 금제 변경 이력 →</a> · <a href="/guide/banlist/">금제 읽는 법 보기 →</a> · <a href="/#deck">덱 빌더에서 금제 자동 확인 →</a></p></header>
<div class="ban3">{cols}</div>'''
try:
    _bh0 = json.load(open(os.path.join(BUILD, 'ban_history.json')))['lists'][0]
    import unicodedata as _ud1
    _nk1 = lambda x: re.sub(r'[\s・･\-－―‐=＝]', '', _ud1.normalize('NFKC', x or '')).lower()
    _J1 = {}
    for _c in cards:
        if _c.get('j'): _J1.setdefault(_nk1(_c['j']), _c)
    def _tr1(t): return t.replace('新規・', '새로 ').replace('⇒', ' → ').replace('準制限', '준제한').replace('禁止', '금지').replace('制限', '제한').replace('解除', '무제한')
    _rows1 = ''.join(f'<li>' + (f'<a href="/card/{_J1[_nk1(n)]["i"]}/">{e(_J1[_nk1(n)]["k"])}</a>' if _nk1(n) in _J1 else e(n)) + f' <small>{e(_tr1(t))}</small></li>' for sec, n, t in _bh0['ch'])
    body = body.replace('<div class="ban3">', f'<section class="sec"><h2>{int(_bh0["date"][5:7])}월 금제에서 바뀐 카드 {len(_bh0["ch"])}장</h2><ul class="grid2">{_rows1}</ul><p><a href="/ban/history/">2026년 금제 변경 이력 전체 →</a></p></section><div class="ban3">', 1)
except Exception as _ex:
    print('ban changes skip', _ex)

write('/ban/', page(f'유희왕 금제 리스트 {DATE[:7].replace("-",".")} 최신 · 금지카드·제한카드 목록 | 유희왕 정보포털', f'유희왕 OCG 최신 금제. 금지 {len(g["금지"])}장, 제한 {len(g["제한"])}장, 준제한 {len(g["준제한"])}장 전체 목록과 카드별 시세.', '/ban/', body, active='deck', crumbs=[('홈','/'),('금제 리스트','/ban/')]))

# ---------- guide ----------
_GCAT = [('처음 시작·규칙', ['beginner', 'glossary', 'summon', 'turn-phase', 'card-types', 'chain-rule', 'damage-step', 'banlist', 'probability', 'deck-size']),
         ('환경·덱 레시피', ['meta-2026-12', 'hand-traps', 'side-deck', 'staple-spell-trap', 'staple-extra-deck']),
         ('카드 사기·시세·관리', ['price', 'rarity', 'card-number', 'safe-trade', 'condition', 'fake-card', 'sleeve', 'ocg-release-2027'])]
def _gli(a): return f'<li><a href="/guide/{a["slug"]}/"><b>{e(a["title"])}</b><span>{e(a["desc"])}</span></a></li>'
_gused = {x for _, L in _GCAT for x in L}
_gby = {a['slug']: a for a in ARTICLES}
_gsec = []
for _gt, _gl in _GCAT:
    _items = [_gby[x] for x in _gl if x in _gby]
    if _gt == '환경·덱 레시피': _items += [a for a in ARTICLES if a['slug'] not in _gused and '덱 레시피' in a['title']]
    if _items: _gsec.append((_gt, _items))
_grest = [a for a in ARTICLES if a['slug'] not in _gused and '덱 레시피' not in a['title']]
if _grest: _gsec.insert(0, ('새로 올라온 가이드', _grest))
gl = '<p class="toc2">' + ' · '.join(f'<a href="#gc{i}">{t} ({len(L)})</a>' for i, (t, L) in enumerate(_gsec)) + '</p>' + ''.join(f'<section class="sec" id="gc{i}"><h2>{t}</h2><ul class="alist">' + ''.join(_gli(a) for a in L) + '</ul></section>' for i, (t, L) in enumerate(_gsec)) + '<section class="sec"><h2>바로 쓰는 도구</h2><ul class="alist"><li><a href="/life-calculator/"><b>라이프 계산기</b><span>실물 듀얼할 때 LP·턴·타이머</span></a></li><li><a href="/hand-calculator/"><b>첫 패 확률 계산기</b><span>넣은 장수로 첫 패에 올 확률</span></a></li><li><a href="/pack-sim/"><b>팩 개봉 시뮬레이터</b><span>최신 부스터 미리 까 보기</span></a></li><li><a href="/deck-recommend/"><b>덱 추천</b><span>대회 성적·덱 가격·한판 발매 여부 비교</span></a></li><li><a href="/ydk/"><b>.ydk 변환</b><span>덱 리스트와 덱 파일 서로 바꾸기</span></a></li></ul></section>'

write('/guide/', page('유희왕 가이드: 티어덱·덱 레시피·패트랩·입문·시세·금제 | 유희왕 정보포털', '유희왕 2026년 12월 티어덱, 대회 우승 덱 레시피, 패트랩·범용 카드 채용률, 덱 장수, 입문 규칙, 시세 보는 법, 금제, 중고 거래 안전 수칙까지.', '/guide/', f'<header class="phead"><h1>유희왕 가이드</h1><p class="lead2">처음 시작하는 사람부터 카드를 사고파는 사람까지, 꼭 알아야 할 내용 {len(ARTICLES)}편을 직접 정리했어요.</p></header>{gl}' + (('<section class="sec"><h2>덱 준비물</h2>' + _gb + '</section>') if (_gb := cp_block([('유희왕 카드 슬리브','카드 슬리브'),('유희왕 덱 케이스','덱 케이스'),('유희왕 플레이매트','플레이매트'),('유희왕 스트럭처 덱','스트럭처 덱')])) else ''), active='guide', crumbs=[('홈','/'),('가이드','/guide/')]))
# ---------- 기본 가이드에 사이트 데이터로 만든 최신 섹션 덧붙이기 ----------
from math import comb as _comb
def _p1(N, K, n):
    return 1 - (_comb(N-K, n) / _comb(N, n)) if K > 0 else 0
def _faq(qs):
    return '<section class="sec"><h2>자주 묻는 질문</h2>' + ''.join(f'<h3 class="eh">{e(q)}</h3><p>{a2}</p>' for q, a2 in qs) + '</section>'
def guide_extra(slug):
    C = cards; out = ''
    if slug == 'rarity':
        rc = __import__('collections').Counter()
        for c in C:
            for k in c.get('ks', []):
                if len(k) > 1:
                    for r in k[1].split('/'): rc[r.strip()] += 1
        out += '<section class="sec"><h2>한글판 레어도별 카드 수</h2><p>이 포털 데이터에 있는 한글판 수록 정보 전체를 레어도별로 센 숫자예요(한 버전이 여러 레어도로 나오면 각각 셌어요). 아래로 갈수록 드문 레어도예요.</p><table class="tb"><thead><tr><th>레어도</th><th>수록 수</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(r)}</td><td>{n:,}</td></tr>' for r, n in rc.most_common(18)) + '</tbody></table></section>'
        out += _faq([('같은 카드인데 레어도가 다르면 성능도 다른가요?', '아니요. 레어도는 가공 차이일 뿐이라 효과와 공격력·수비력은 똑같아요. 대회에서는 어떤 레어도든 똑같이 쓸 수 있어요.'), ('쿼터센추리 시크릿은 언제부터 나왔나요?', '유희왕 OCG 25주년 무렵의 상품부터 쓰이기 시작했어요. 같은 상품 안에서도 가장 드물게 들어 있어서 인기 카드는 가격 차이가 커요.'), ('레어도는 어디서 확인하나요?', '카드 페이지의 「한글판 수록」 표에 카드 번호별 레어도가 나와요. 팩 페이지에서는 그 팩의 레어도 구성을 한눈에 볼 수 있어요.')])
    elif slug == 'banlist':
        bl = {x: [c for c in C if c.get('l') == x] for x in ('금지', '제한', '준제한')}
        hot = [(META['cards'][str(c['i'])]['o'][0], c) for c in bl['제한'] + bl['준제한'] if str(c['i']) in META.get('cards', {}) and META['cards'][str(c['i'])].get('o')]
        hot.sort(key=lambda x: -x[0])
        out += f'<section class="sec"><h2>지금 금제 숫자 ({DATE} 기준)</h2><table class="tb"><tbody><tr><th>금지</th><td>{len(bl["금지"])}장</td></tr><tr><th>제한 (1장)</th><td>{len(bl["제한"])}장</td></tr><tr><th>준제한 (2장)</th><td>{len(bl["준제한"])}장</td></tr></tbody></table><p>전체 목록은 <a href="/ban/">금제 리스트</a>에서 볼 수 있어요. 이 숫자는 매일 아침 공개 데이터베이스에서 자동으로 갱신돼요.</p></section>'
        if hot and META['n'].get('o'):
            out += '<section class="sec"><h2>제한·준제한인데도 대회에서 많이 쓰는 카드</h2><p>장수가 묶여 있어도 넣을 가치가 있다는 뜻이에요. 최근 일본·아시아 OCG 대회 상위권 덱 기준이에요.</p><ul>' + ''.join(f'<li><a href="/card/{c["i"]}/">{e(c["k"])}</a> ({e(c["l"])}) — 채용률 {n/META["n"]["o"]*100:.0f}%</li>' for n, c in hot[:10]) + '</ul></section>'
        out += _faq([('금제는 언제 바뀌나요?', 'OCG 금제는 보통 1월·4월·7월·10월에 새로 시행돼요. 발표는 시행 몇 주 전에 나와요.'), ('친구랑 할 때도 금제를 지켜야 하나요?', '친선 듀얼은 서로 합의하면 자유예요. 공인 대회와 카드샵 대회는 반드시 지켜야 해요.'), ('해외(TCG) 금제를 따라도 되나요?', '한국 대회는 OCG 금제 기준이에요. 해외 덱 레시피를 참고할 때는 이 포털 덱 빌더에 넣어 OCG 금제 위반을 확인하세요.')])
    elif slug == 'probability':
        rows = ''
        for N in (40, 41, 42, 45, 50, 60):
            rows += f'<tr><td>{N}장</td>' + ''.join(f'<td>{_p1(N, K, 5)*100:.1f}%</td>' for K in (1, 2, 3, 6, 9)) + '</tr>'
        out += f'<section class="sec"><h2>덱 장수별 선공 첫 패 확률 (5장)</h2><p>같은 역할 카드를 몇 장 넣었을 때, 선공 첫 패 5장에 1장 이상 들어올 확률이에요. 6장·9장은 비슷한 역할의 카드를 여러 종류 합친 경우예요.</p><table class="tb mtb"><thead><tr><th>덱</th><th>1장</th><th>2장</th><th>3장</th><th>6장</th><th>9장</th></tr></thead><tbody>{rows}</tbody></table><p>40장에서 45장으로 늘리면 3장 넣은 카드를 첫 패에 볼 확률이 {_p1(40,3,5)*100:.1f}%에서 {_p1(45,3,5)*100:.1f}%로 떨어져요. 대회 상위권 덱 대부분이 40~41장인 이유예요(<a href="/guide/deck-size/">대회 덱 장수 통계</a>).</p></section>'
        ht = sum(1 for k, v in META.get('cards', {}).items() if v.get('o') and META['n'].get('o') and v['o'][0] / META['n']['o'] >= 0.5)
        out += f'<section class="sec"><h2>패 트랩은 몇 장 넣을까</h2><p>패 트랩을 합쳐 9장 넣으면 선공 첫 패에 1장 이상 들어올 확률은 {_p1(40,9,5)*100:.1f}%, 12장이면 {_p1(40,12,5)*100:.1f}%예요. 최근 OCG 대회 상위권 덱에서 절반 이상이 쓰는 카드는 {ht}종이에요. 종류별 채용률은 <a href="/guide/hand-traps/">패 트랩 총정리</a>에서 볼 수 있어요.</p></section>'
    elif slug == 'card-number':
        kc = __import__('collections').Counter(k[0].split('-')[0] for c in C for k in c.get('ks', []) if '-' in k[0])
        out += f'<section class="sec"><h2>한글판 상품 코드 통계</h2><p>이 포털 데이터에는 한글판 상품 코드가 <b>{len(kc)}종</b>, 한글판 카드 번호가 <b>{sum(kc.values()):,}개</b> 있어요. 카드가 많이 들어 있는 상품 순서예요.</p><table class="tb"><thead><tr><th>상품 코드</th><th>상품</th><th>수록 번호</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="/pack/{p2}/">{e(p2)}</a></td><td>{e(pname(p2))}</td><td>{n}</td></tr>' for p2, n in kc.most_common(12) if p2 in packs) + '</tbody></table><p>최근 상품 순서는 <a href="/release/">한글판 발매 목록</a>에서 볼 수 있어요.</p></section>'
        out += _faq([('KR 대신 JP나 EN이 찍힌 카드도 한국 대회에서 쓸 수 있나요?', '한국 공인 대회는 한글판(KR) 카드 사용이 원칙이에요. 대회마다 규정이 다를 수 있으니 참가 전 공지를 확인하세요.'), ('번호 맨 끝이 000인 카드는 뭔가요?', '상품의 대표 카드나 특별판에 붙는 경우가 많아요. 일반 번호보다 수량이 적어 가격이 높은 편이에요.')])
    elif slug == 'beginner':
        if RECIPES:
            out += '<section class="sec"><h2>첫 덱 고르기: 지금 대회에서 강한 덱</h2><p>규칙을 익혔다면 대회에서 실제로 쓰이는 덱을 보고 따라 짜는 게 가장 빨라요. 아래는 최근 대회 상위권 덱으로 계산한 레시피예요. 누르면 카드 리스트와 덱 가격이 나오고 덱 빌더로 바로 가져갈 수 있어요.</p><ul>' + ''.join(f'<li><a href="/recipe/{sl}/">{e(ko)} 덱 레시피</a> — 상위권 {n}덱, 표준 덱 가격 약 {pr:,}원</li>' for ko, sl, n, no, w, best, pr in RECIPES[:8] if pr) + '</ul></section>'
        out += _faq([('처음엔 무엇부터 사야 하나요?', '같은 테마의 스트럭처 덱이나 덱 단위 상품을 사서 규칙을 익히고, 그다음 원하는 테마의 부스터·싱글 카드를 모으는 게 일반적이에요. 최근 상품은 <a href="/release/">발매 목록</a>에 있어요.'), ('카드 효과는 어디서 보나요?', '모든 카드 페이지에 한글판 공식 효과가 있어요. 처리가 헷갈리면 카드 페이지의 공식 판정 Q&A 링크를 확인하세요.'), ('덱이 금제에 맞는지 어떻게 확인하나요?', '<a href="/#deck">덱 빌더</a>에 카드를 넣으면 현재 OCG 금제 위반을 자동으로 알려줘요.')])
    elif slug == 'price':
        usd = PRICES.get('usd')
        out += f'<section class="sec"><h2>이 포털의 시세 기준 ({PRICES.get("d", DATE)})</h2><ul><li>해외 시세: TCGplayer와 Cardmarket 중 낮은 값을 그날 환율로 바꿨어요' + (f'(1달러 = {usd:,.0f}원)' if usd else '') + '. 매일 새벽 갱신돼요.</li><li>한판 시세: 모든 카드 페이지에서 번개장터·중고나라 검색으로 바로 이동해요. 우리 게시판 거래 글이 있으면 판매 희망가 중간값도 보여줘요.</li><li>대회에서 쓰는 카드 중 비싼 카드는 <a href="/rank/meta-price/">비싼 카드 순위</a>, 오늘 오르내린 카드는 <a href="/rank/">랭킹</a>에서 볼 수 있어요.</li></ul></section>'
        out += _faq([('해외 시세와 한판 시세가 왜 다른가요?', '발매 시기, 수록 레어도, 국내 공급량이 달라서예요. 해외 시세는 흐름을 보는 참고용으로 쓰고, 실제 거래는 한판 매물의 중간값을 기준으로 하세요.'), ('금제 발표 때 가격이 왜 움직이나요?', '금지·제한되는 카드는 수요가 줄어 값이 떨어지고, 풀리거나 새 덱에 필요한 카드는 값이 오르는 경우가 많아요.')])
    elif slug == 'safe-trade':
        out += _faq([('우리 게시판에서 거래할 때 주의할 점은?', '게시판은 판매자와 구매자를 이어줄 뿐 결제를 맡지 않아요. 전화번호·계좌번호는 글에 쓸 수 없게 막혀 있으니, 안전결제가 되는 플랫폼이나 직거래를 이용하세요. 문제가 있는 글은 「신고」를 눌러주세요.'), ('가품은 어떻게 구별하나요?', '정품과 나란히 놓고 글자 굵기·색, 홀로그램 반짝임, 뒷면 색과 테두리, 카드 두께를 비교하세요. 시세보다 지나치게 싼 고가 카드는 특히 조심하세요.'), ('사기를 당했다면?', '대화 기록과 입금 내역을 모아 플랫폼 고객센터와 경찰청 사이버수사국에 신고하세요.')])
    elif slug == 'condition':
        out += _faq([('슬리브는 꼭 써야 하나요?', '대회에서는 카드 보호와 섞기 편의 때문에 거의 모든 사람이 써요. 비싼 카드는 이너 슬리브 + 겉 슬리브 두 겹이 기본이에요.'), ('감정 카드를 받으면 대회에서 쓸 수 있나요?', '케이스에 봉인돼 있어서 덱에 넣을 수 없어요. 감정은 수집·거래용이에요.'), ('휜 카드는 펴질까요?', '두꺼운 책 사이에 며칠 끼워 두면 조금 나아지기도 하지만 완전히 돌아오진 않아요. 처음부터 습기를 피해 보관하는 게 가장 좋아요.')])
    return out


# ---------- legal & info ----------
email = A.email
contact_mail = f'<p>이메일: <b>{e(email)}</b></p>' if email else '<p>이메일: <b>(운영자 이메일을 여기에 넣어주세요)</b></p>'
write('/about/', page('유희왕 정보포털 소개 · 운영 원칙 | 유희왕 정보포털', '유희왕 정보포털은 카드 효과·시세·금제·대회 채용률·덱 공유를 한곳에 모은 비공식 팬 포털이에요. 데이터 출처와 갱신 주기, 운영 원칙을 안내해요.', '/about/', f'''<article class="prose"><h1>유희왕 정보포털 소개</h1>
<p>유희왕 정보포털은 유희왕 OCG를 즐기는 사람들이 여러 사이트를 돌아다니지 않고 필요한 정보를 한곳에서 찾을 수 있도록 만든 비공식 팬 포털이에요. 카드를 사기 전에 효과와 시세를 확인하고, 대회에서 실제로 얼마나 쓰이는지 보고, 덱을 짜서 다른 사람과 나누는 과정을 한 사이트에서 끝낼 수 있게 하는 것이 목표예요.</p>
<h2>무엇을 볼 수 있나요</h2><ul>
<li><b>카드 {n_cards:,}장</b> — 한글판 공식 카드 효과, 한글판 수록 버전(카드 번호·레어도), 현재 OCG 금제, 첫 패 확률</li>
<li><b>시세</b> — 해외 시세(TCGplayer·Cardmarket 중 낮은 값을 원화로 환산, 매일 갱신)와 한판·일판 시세 바로가기, 게시판 실제 거래 글</li>
<li><b><a href="/meta/">대회 채용률</a></b> — 최근 대회 상위권 덱 {META.get("total",0)}개를 이 사이트가 직접 집계한 덱 분포와 카드별 채용률</li>
<li><b><a href="/ban/">금제 리스트</a></b>와 <b><a href="/packs/">한글판 팩별 수록 카드</a></b>, <a href="/unreleased/">한판 미발매 카드</a></li>
<li><b>덱 빌더와 <a href="/#decks">덱 공유 게시판</a></b> — 금제 자동 확인, 덱 가격 계산, 덱 이미지 저장, 추천</li>
<li><b><a href="/guide/">가이드</a></b> — 입문 규칙, 시세 보는 법, 카드 번호 읽는 법 같은 글</li></ul>
<h2>정보는 어디서 오나요</h2><ul>
<li>카드 목록·한글 카드 이름·한글판 수록 정보·카드 효과: 공개 데이터베이스 YAML Yugi (AGPL-3.0). 이 사이트가 가공한 데이터는 <a href="/cards.json">cards.json</a>으로 공개해요.</li>
<li>발매일·판정: 유희왕 공식 카드 데이터베이스(링크로 연결)</li>
<li>해외 시세·카드 그림: YGOPRODeck 공개 API (카드 그림 저작권은 아래 권리자에게 있어요)</li>
<li>대회 결과·덱 리스트: YGOPRODeck 대회 기록. 덱 분류와 채용률 계산은 이 사이트가 직접 해요.</li></ul>
<h2>업데이트 주기</h2><p>매일 새벽 해외 시세와 카드 그림을, 매일 아침 새 카드·한글판 수록·금제·카드 효과를 공개 데이터베이스에서 받아 모든 페이지를 다시 만들어요. 대회 데이터는 정기적으로 다시 집계하고, 새 소식은 <a href="/updates/">업데이트 기록</a>에 남겨요.</p>
<h2>운영 원칙</h2><ul>
<li>확인된 사실만 싣고, 출처와 기준일을 함께 적어요. 시세는 참고용이며 실제 거래가와 다를 수 있어요.</li>
<li>틀린 정보는 <a href="/contact/">문의</a>로 알려주시면 확인 후 바로 고쳐요.</li>
<li>게시판은 가품·프록시 거래, 개인정보 노출, 욕설·도배를 막고 있어요. 신고 3번이 쌓인 글은 자동으로 가려지고, 운영자가 매일 확인해요. 자세한 내용은 <a href="/terms/">이용약관</a>과 <a href="/community/">커뮤니티 이용 안내</a>를 확인하세요.</li>
{'<li>쿠팡 파트너스 활동으로 상품 링크를 통한 구매에 대해 일정액의 수수료를 받을 수 있어요. 수수료 여부와 관계없이 정보는 같은 기준으로 써요.</li>' if (CP_LINKS or CP_CFG) else ''}<li>광고가 실릴 수 있으며, 광고는 콘텐츠와 구분해 표시해요. 광고 쿠키에 대한 내용은 <a href="/privacy/">개인정보처리방침</a>에 있어요.</li></ul>
<h2>운영자</h2><p>유희왕 플레이어이자 카드 수집가가 직접 만들고 관리해요. 직접 카드를 사고팔며 겪은 불편함에서 출발했어요. 연락: <a href="/contact/">문의 페이지</a></p>
<p class="mute">이 사이트는 코나미 및 권리자와 관계없는 비공식 팬 사이트예요. 카드 이름·그림의 저작권은 ©Studio Dice/SHUEISHA, TV TOKYO, KONAMI에 있어요.</p></article>''', crumbs=[('홈','/'),('소개','/about/')]))
write('/privacy/', page('개인정보처리방침 | 유희왕 정보포털', '유희왕 정보포털 개인정보처리방침: 수집하는 정보, 게시판 저장 정보, 방문 통계, Google 광고 쿠키와 맞춤 광고 끄는 방법을 안내해요.', '/privacy/', f'''<article class="prose"><h1>개인정보처리방침</h1><p class="mute">시행일 {DATE_DOT}</p>
<p>유희왕 정보포털(이하 "사이트")은 이용자의 개인정보를 소중히 여기며, 관련 법령을 지켜요.</p>
<h2>1. 수집하는 개인정보</h2><p>사이트는 회원가입을 받지 않으며 이름, 연락처 같은 개인정보를 직접 수집하지 않아요. 이용자가 문의를 위해 이메일을 보내는 경우, 답변에 필요한 범위에서 이메일 주소와 문의 내용을 보관하고 답변 후 지체 없이 삭제해요.</p>
<h2>2. 기기에 저장되는 정보</h2><p>덱 빌더의 덱, 관심 카드, 환율 설정은 이용자의 브라우저(로컬 저장소)에만 저장돼요. 이 정보는 사이트 서버로 전송되지 않으며, 브라우저 설정에서 언제든 지울 수 있어요.</p>
<h2>3. 쿠키와 광고</h2><p>사이트는 Google 애드센스, 카카오 애드핏 등 제3자 광고를 게재할 수 있어요. 카카오 애드핏 광고는 카카오의 개인정보처리방침에 따라 쿠키 등으로 광고를 보여줘요. Google을 포함한 제3자 광고 업체는 쿠키를 사용해 이용자의 이 사이트 및 다른 사이트 방문 기록을 바탕으로 광고를 게재할 수 있어요. 이용자는 <a href="https://adssettings.google.com" rel="noopener">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있고, <a href="https://www.aboutads.info" rel="noopener">www.aboutads.info</a>에서 제3자 업체의 맞춤 광고 쿠키를 거부할 수 있어요. Google의 광고 쿠키 사용에 관한 내용은 <a href="https://policies.google.com/technologies/ads" rel="noopener">Google 광고 정책</a>에서 확인할 수 있어요.</p>
<h2>4. 방문 통계</h2><p>사이트 개선을 위해 자체 방문 통계를 사용해요. 방문 수, 본 페이지 이름, 들어온 경로(검색·직접 등), 머문 시간 같은 <b>합계 숫자만</b> 저장하고, IP 주소나 기기 정보처럼 개인을 알아볼 수 있는 정보는 저장하지 않아요. 오늘 이미 방문했는지 구분하려고 이용자 브라우저 저장소(localStorage)에 날짜 하나를 기록하며, 브라우저 데이터를 지우면 함께 지워져요.</p>
<h2>5. 외부 링크</h2><p>사이트에는 번개장터, 유유테이, 공식 카드 데이터베이스 등 외부 사이트 링크가 있어요. 외부 사이트의 개인정보 처리는 해당 사이트의 방침을 따라요.</p>
<h2>6. 문의</h2><p>개인정보 관련 문의는 <a href="/contact/">문의 페이지</a>로 연락해 주세요.</p>
<h2>7. 게시판</h2><p>카드 거래·토론 게시판에 글이나 댓글을 쓰면 닉네임, 글 내용, 작성 시각, 그리고 글쓴이 확인용 무작위 익명 ID가 저장돼요(Google Firebase). 이름·전화번호·이메일은 받지 않아요. 글은 작성자가 지우거나 운영자가 규정에 따라 지울 때까지 보관돼요. 내 글 삭제를 원하면 <a href="/contact/">문의</a>로 알려주세요.</p>
<h2>8. 변경</h2><p>이 방침이 바뀌면 이 페이지에 시행일과 함께 알려드려요.</p></article>''', crumbs=[('홈','/'),('개인정보처리방침','/privacy/')]))
write('/terms/', page('이용약관 | 유희왕 정보포털', '유희왕 정보포털 이용약관: 사이트 성격, 정보의 정확성, 시세 정보, 게시판 이용 규칙과 금지 행위, 데이터 라이선스를 안내해요.', '/terms/', f'''<article class="prose"><h1>이용약관</h1><p class="mute">시행일 {DATE_DOT}</p>
<h2>1. 사이트의 성격</h2><p>유희왕 정보포털은 코나미 및 유희왕 권리자와 관계없는 비공식 팬 사이트예요. 유희왕 관련 명칭과 저작물의 권리는 ©Studio Dice/SHUEISHA, TV TOKYO, KONAMI에 있어요.</p>
<h2>2. 정보의 정확성</h2><p>카드 정보, 금제, 발매일, 시세는 공개 자료를 바탕으로 정리한 참고 정보예요. 정확하게 유지하려고 노력하지만 오류나 지연이 있을 수 있어요. 대회 규정과 금제는 공식 발표를, 거래 가격은 판매처를 반드시 다시 확인하세요. 사이트 정보를 근거로 한 거래나 판단의 결과에 대해 사이트는 책임지지 않아요.</p>
<h2>3. 시세 정보</h2><p>한판 시세는 중고 거래 플랫폼의 판매 매물 가격(실거래가 아님)의 중간값, 일판 시세는 일본 카드샵의 판매가를 조사일 기준으로 요약한 값이에요. 개별 판매자 정보는 싣지 않아요.</p>
<h2>4. 외부 링크와 광고</h2><p>사이트에는 외부 사이트 링크와 광고가 포함될 수 있어요. 일부 링크는 제휴 링크일 수 있으며, 이 경우 해당 페이지에 따로 표시해요.</p>
<h2>5. 데이터 라이선스</h2><p>카드 목록 데이터는 YAML Yugi(AGPL-3.0)를 바탕으로 하며, 이 사이트가 가공한 카드 데이터 파일은 같은 라이선스로 공개해요.</p>
<h2>6. 금지 행위</h2><p>사이트를 자동으로 대량 수집하거나 서비스 운영을 방해하는 행위를 금지해요.</p>
<h2>7. 게시판 이용</h2><p>카드 거래·토론 게시판의 글과 댓글은 쓴 사람에게 책임이 있어요. 사이트는 거래 당사자가 아니며 거래를 중개하거나 보증하지 않아요. 가품·프록시 카드 거래, 욕설·비방, 다른 사람의 개인정보 게시, 광고·도배는 금지예요. 이런 글은 알리지 않고 지울 수 있고, 신고가 3번 쌓인 글은 자동으로 가려져요.</p>
<h2>8. 카드 이미지</h2><p>카드 이미지는 YGOPRODeck에서 받아 참고용으로 보여줘요. 이미지의 권리는 코나미에 있으며, 권리자가 요청하면 바로 내려요.</p></article>''', crumbs=[('홈','/'),('이용약관','/terms/')]))
write('/contact/', page('문의 | 유희왕 정보포털', '유희왕 정보포털에 정보 오류 제보, 제휴, 기타 문의를 남겨주세요.', '/contact/', f'''<article class="prose"><h1>문의</h1>
<p>잘못된 카드 정보, 시세 오류 제보, 추가해 줬으면 하는 기능, 제휴 문의 모두 환영해요.</p>{contact_mail}
<h2>이렇게 보내주시면 빨리 처리돼요</h2><ul><li><b>카드 정보 오류</b>: 카드 이름(또는 카드 주소), 틀린 부분, 맞는 내용과 근거(공식 데이터베이스 링크 등)</li><li><b>시세 오류</b>: 카드 이름, 버전(카드 번호·레어도), 보신 가격과 출처</li><li><b>게시판 신고</b>: 글 제목이나 주소와 문제 내용(사기 의심·가품·개인정보 노출 등). 급한 경우 글의 「신고」 버튼도 함께 눌러주세요.</li><li><b>내 글 삭제 요청</b>: 글 제목과 쓴 날짜</li><li><b>제휴·광고 문의</b>: 회사(채널) 이름과 제안 내용</li></ul>
<h2>답변</h2><p>보통 1~3일 안에 답장드려요. 카드 정보·시세 오류는 확인되는 대로 다음 날 아침 업데이트에 반영하고 <a href="/updates/">업데이트 기록</a>에 남겨요.</p>

<p class="mute">보내주신 이메일 주소와 내용은 답변에만 쓰고, 답변 후 삭제해요. 자세한 내용은 <a href="/privacy/">개인정보처리방침</a>을 확인하세요.</p></article>''', crumbs=[('홈','/'),('문의','/contact/')]))
write('/404.html', page('페이지를 찾을 수 없어요 | 유희왕 정보포털', '요청한 페이지를 찾을 수 없어요.', '/404.html', '<article class="prose"><h1>페이지를 찾을 수 없어요</h1><p>주소가 바뀌었거나 없는 페이지예요. 찾던 카드가 있다면 바로 검색해 보세요.</p><form class="nf" onsubmit="var v=this.q.value.trim();if(v)location.href=\'/#s-\'+encodeURIComponent(v);return false"><input name="q" type="search" placeholder="카드 이름·초성(예: ㅎㄹㅇㄹㄹ)" aria-label="카드 검색"><button class="btn" type="submit">검색</button></form><h2>많이 찾는 곳</h2><ul><li><a href="/recipe/">대회 덱 레시피</a> · <a href="/deck-recommend/">덱 추천</a></li><li><a href="/ban/">최신 금제 리스트</a> · <a href="/ban/history/">금제 변경 이력</a></li><li><a href="/life-calculator/">라이프 계산기</a> · <a href="/pack-sim/">팩 개봉 시뮬레이터</a> · <a href="/hand-calculator/">첫 패 확률 계산기</a></li><li><a href="/#deck">덱 빌더</a> · <a href="/#price">카드 시세</a> · <a href="/guide/">가이드</a></li></ul><p><a class="btn" href="/">홈으로</a></p></article>', noindex=True))

# ---------- assets ----------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
shutil.copy(os.path.join(BUILD, 'site.css'), os.path.join(OUT, 'assets', 'site.css'))
shutil.copy(os.path.join(BUILD, 'price.js'), os.path.join(OUT, 'assets', 'price.js'))
shutil.copy(os.path.join(BUILD, 'stats.js'), os.path.join(OUT, 'assets', 'stats.js'))
if os.path.exists(os.path.join(BUILD, 'og.png')): shutil.copy(os.path.join(BUILD, 'og.png'), os.path.join(OUT, 'assets', 'og.png'))
if os.path.isdir(os.path.join(BUILD, 'repo_extra')): shutil.copytree(os.path.join(BUILD, 'repo_extra'), OUT, dirs_exist_ok=True)
open(os.path.join(OUT, 'favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#0a0a0b"/><rect x="18" y="10" width="28" height="44" rx="3" fill="none" stroke="#e0323d" stroke-width="3"/><path d="M32 22 36 30 44 32 36 34 32 42 28 34 20 32 28 30Z" fill="#e0323d"/></svg>')
json.dump({"name":"유희왕 정보포털","short_name":"유희왕포털","description":"유희왕 카드 효과·시세·금제·덱 빌더·덱 레시피","start_url":"/?src=app","scope":"/","display":"standalone","background_color":"#0a0a0b","theme_color":"#0a0a0b","lang":"ko","icons":[{"src":"/icon-192.png","sizes":"192x192","type":"image/png","purpose":"any maskable"},{"src":"/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"},{"src":"/favicon.svg","sizes":"any","type":"image/svg+xml"}],"shortcuts":[{"name":"라이프 계산기","url":"/life-calculator/"},{"name":"덱 빌더","url":"/#deck"},{"name":"카드 검색","url":"/#cards"},{"name":"덱 레시피","url":"/recipe/"},{"name":"시세","url":"/#price"}]}, open(os.path.join(OUT,'manifest.webmanifest'),'w'), ensure_ascii=False)
for _f in ('sw.js','icon-192.png','icon-512.png'):
    if os.path.exists(os.path.join(BUILD,_f)): shutil.copy(os.path.join(BUILD,_f), os.path.join(OUT,_f))
shutil.copy(os.path.join(A.data,'cards.json'), os.path.join(OUT, 'cards.json'))
if META.get('cards'):
    _mt=sorted(((v['o'][0],int(c)) for c,v in META['cards'].items() if v.get('o') and v['o'][0]),reverse=True)[:40]
    json.dump([[c,n] for n,c in _mt],open(os.path.join(OUT,'meta-top.json'),'w'))
shutil.copy(os.path.join(A.data,'themes.json'), os.path.join(OUT, 'themes.json'))
# app home
app = open(os.path.join(A.data,'index.html'), encoding='utf-8').read()
app_head = head_common('유희왕 카드 시세·효과·금제·덱 레시피 · 티어덱 | 유희왕 정보포털', '유희왕 카드 1만 4천여 장 검색, 한판·일판 시세, 최신 OCG 금제, 덱 빌더와 첫 패 확률, 한글판 팩 발매 정보를 한곳에. 비공식 팬 포털.', '/')
app = re.sub(r'<meta charset="utf-8">\s*<meta name="viewport"[^>]*>\s*<title>[^<]*</title>\s*<meta name="description"[^>]*>', app_head.replace('\\','\\\\'), app, count=1)
app = re.sub(r'<meta property="og:title"[^>]*>\s*<meta property="og:description"[^>]*>\s*<meta property="og:type"[^>]*>\s*', '', app, count=1)
app = app.replace("fetch('cards.json')", "fetch('/cards.json')").replace("fetch('themes.json')", "fetch('/themes.json')")
app = app.replace('href="cards.json"', 'href="/cards.json"')
ld_site = {"alternateName": ["유희왕포털", "유희왕 정보 포털"], "@context":"https://schema.org","@type":"WebSite","name":"유희왕 정보포털","url":SITE+'/',"inLanguage":"ko","potentialAction":{"@type":"SearchAction","target":SITE+'/?q={search_term_string}',"query-input":"required name=search_term_string"}}
app = app.replace('</body>', f'<script src="/assets/stats.js?v={VSTATS}" defer></script>\n</body>', 1)
app = app.replace('</head>', f'<script type="application/ld+json">{json.dumps(ld_site,ensure_ascii=False)}</script>\n</head>', 1)
app = app.replace('</head>', '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': '유희왕 정보포털', 'url': SITE + '/', 'logo': SITE + '/icon-512.png'}, ensure_ascii=False) + '</script>\n</head>', 1)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(app)

# ---------- sitemap / robots / rss / ads.txt ----------
BUILD_DATE = (__import__('datetime').datetime.utcnow() + __import__('datetime').timedelta(hours=9)).strftime('%Y-%m-%d')
_LM = {f'/guide/{a["slug"]}/': a.get('date', DATE) for a in ARTICLES}
def urlset(urls):
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<url><loc>{e(SITE+u)}</loc><lastmod>{_LM.get(u, BUILD_DATE)}</lastmod></url>' for u in urls) + '\n</urlset>\n'
# ---------- themes ----------
BYI = {c['i']: c for c in cards if c.get('i')}
for ko, en, sl, ids in THEMES:
    mem = sorted([BYI[i] for i in ids if i in BYI], key=lambda c: (c.get('t','M'), c['k']))
    grp = {'M':'몬스터','S':'마법','T':'함정'}
    secs = ''
    for t in 'MST':
        L = [c for c in mem if c.get('t') == t]
        if not L: continue
        rows = ''.join(f'<tr><td><a href="/card/{c["i"]}/">{e(c["k"])}</a></td><td>{e(" · ".join((c.get("f") or [])[:4]))}</td><td>{e(c.get("l") or "")}</td><td>{e(c["ks"][0][0]) if c.get("ks") else "한판 미발매"}</td></tr>' for c in L)
        secs += f'<section class="sec"><h2>{grp[t]} {len(L)}장</h2><table class="tb"><thead><tr><th>카드</th><th>정보</th><th>금제</th><th>대표 한글판 번호</th></tr></thead><tbody>{rows}</tbody></table></section>'
    nb = sum(1 for c in mem if c.get('l')); nu = sum(1 for c in mem if c.get('u'))
    body = f'''<header class="phead"><p class="kick">카드군 · {e(en)}</p><h1>{e(ko)} 카드 목록</h1>
<p class="lead2">「{e(ko)}」 카드군({e(en)})에 속한 카드 {len(mem)}장을 몬스터·마법·함정으로 나눠 정리했어요. 금제에 걸린 카드는 {nb}장{f", 한글판이 아직 없는 카드는 {nu}장" if nu else ""}이에요. 카드 이름을 누르면 한판·일판 시세와 수록 팩을 볼 수 있어요. 데이터 {DATE_DOT} 기준.</p>
<p><a href="/#cards">앱에서 카드군 「{e(ko)}」로 검색·덱 짜기 →</a>{(' · <a href="/recipe/' + REC_AVAIL[ko] + '/"><b>대회 덱 레시피 보기 →</b></a>') if ko in REC_AVAIL else ''}</p></header>{secs}{_tmeta(ko)}{_tbuy(ko, mem)}{('<section class="sec"><h2>' + e(ko) + ' 카드 효과 한눈에</h2><p class="mute">한글판 공식 텍스트 앞부분이에요. 카드를 누르면 전체 효과와 시세가 나와요.</p>' + eff_list(mem) + '</section>') if eff_list(mem) else ''}'''
    write(f'/theme/{sl}/', page(f'유희왕 {ko} 덱 카드 목록·덱 레시피 ({en}) {len(mem)}장 | 유희왕 정보포털', f'유희왕 {ko}({en}) 카드군 {len(mem)}장 전체 목록. 금제, 한글판 카드 번호, 한판·일판 시세 바로가기.', f'/theme/{sl}/', body, active='cards', crumbs=[('홈','/'),('카드군','/theme/'),(ko, f'/theme/{sl}/')]))
TH_SORT = sorted(THEMES, key=lambda x: x[0])
tl = ''.join(f'<li><a href="/theme/{sl}/"><b>{e(ko)}</b> {e(en)}</a><small>{len(ids)}장</small></li>' for ko, en, sl, ids in TH_SORT)
write('/theme/', page(f'유희왕 카드군(테마) {len(THEMES)}개 전체 목록 | 유희왕 정보포털', f'유희왕 카드군(테마) {len(THEMES)}개의 소속 카드 목록. 섬도희, 하루 우라라 같은 테마별 카드와 금제, 시세를 한눈에.', '/theme/', f'<header class="phead"><h1>카드군(테마) 전체 목록</h1><p class="lead2">유희왕 카드군 {len(THEMES)}개를 가나다순으로 정리했어요. 덱을 짤 테마를 고르거나, 같은 카드군 카드를 한 번에 찾을 때 써보세요.</p></header>' + (('<section class="sec"><h2>대회에서 많이 쓰인 테마</h2><p class="mute">최근 대회 상위권 덱 기준이에요. 덱 레시피에서 표준 덱 리스트와 가격을 볼 수 있어요.</p><ul class="alist">' + ''.join(f'<li><a href="/recipe/{sl}/"><b>{e(ko)} 덱 레시피</b><span>상위권 {n}덱</span></a></li>' for ko, sl, n in sorted(((k2, v2, sum(1 for d in TDECKS if k2 in d['arch'][:2])) for k2, v2 in REC_AVAIL.items()), key=lambda x: -x[2])[:12]) + '</ul></section>') if REC_AVAIL else '') + f'<section class="sec"><h2>가나다순 전체</h2><ul class="plist2">{tl}</ul></section>', active='cards', crumbs=[('홈','/'),('카드군','/theme/')]))

# ---------- community landing ----------
write('/community/', page('유희왕 덱 공유·덱 레시피·카드 거래 게시판 | 유희왕 정보포털', '유희왕 덱 레시피를 올리고 추천받고, 버튼 한 번으로 내 덱 빌더에 가져가세요. 덱 가격 자동 계산, 카드 거래·토론 게시판까지.', '/community/',
 '''<header class="phead"><h1>유희왕 커뮤니티</h1><p class="lead2">카드를 사고팔고, 환경과 덱 이야기를 나누는 곳이에요. 거래 글에는 그 카드의 국내·해외 시세가 같이 떠서 적정 가격인지 바로 알 수 있어요.</p>
<div class="acts"><a class="btn" href="/#decks">덱 공유 게시판</a><a class="btn ghost" href="/#trade">카드 거래</a><a class="btn ghost" href="/#talk">토론·질문</a></div></header>
<section class="sec"><h2>덱 공유</h2><p>덱 빌더에서 덱을 만들고 「덱 게시판에 올리기」를 누르면 끝이에요. 올린 덱에는 카드 그림, 덱을 맞추는 데 드는 대략적인 가격, 현재 금제 위반 여부가 자동으로 붙어요. 다른 사람은 추천하고 댓글을 달고, 「내 덱 빌더로 가져오기」 한 번으로 그 덱을 그대로 가져가요. 덱 이미지 저장과 카톡·SNS 공유도 돼요.</p></section>
<section class="sec"><h2>거래 안전 수칙</h2><ul><li>선입금만 요구하면 거절하세요. 가능하면 안전결제나 직거래를 쓰세요.</li><li>실물 사진은 날짜와 닉네임을 적은 쪽지와 함께 찍어 달라고 하세요.</li><li>시세보다 너무 싼 매물은 사기일 수 있어요. 게시판이 「시세보다 매우 쌈 · 주의」로 표시해 줘요.</li><li>상대 연락처·계좌는 <a href="https://thecheat.co.kr" rel="noopener">더치트</a>에서 먼저 조회하세요.</li><li>전화번호·계좌번호는 게시판에 쓸 수 없어요. 연락은 댓글이나 카카오톡 오픈채팅 링크로 해요.</li><li>가품·프록시 카드 거래는 금지예요. 신고가 3번 쌓이면 글이 가려져요.</li></ul></section>
<section class="sec"><h2>토론 게시판 말머리</h2><p>환경 토론 · 덱 질문 · 룰 질문 · 정보 · 잡담. 덱 빌더의 「공유 링크 복사」로 덱을 붙여 넣으면 다른 사람이 바로 열어볼 수 있어요.</p></section>''', crumbs=[('홈','/'),('커뮤니티','/community/')]))

# ---------- unreleased ----------
UN = sorted([c for c in cards if c.get('u')], key=lambda c: -c['i'])
un_rows = ''.join(f'<tr><td><a href="/card/{c["i"]}/">{e(c["k"])}</a></td><td>{e(c.get("j",""))}</td><td>{e(kind_text(c))}</td><td>{e(c.get("l") or "")}</td></tr>' for c in UN)
write('/unreleased/', page(f'유희왕 한글판 미발매 카드 {len(UN)}장 (일본판만 발매) | 유희왕 정보포털', f'일본판(OCG)으로만 나오고 한글판은 아직 없는 유희왕 카드 {len(UN)}장 목록. 최신 카드부터, 금제와 일판 시세 바로가기.', '/unreleased/',
 f'''<header class="phead"><h1>한글판 미발매 카드</h1><p class="lead2">일본판으로는 나왔지만 한글판으로는 아직 나오지 않은 카드 {len(UN)}장이에요. 보통 한글판은 일본보다 몇 달 늦게 나오기 때문에, 대회에 바로 쓰고 싶다면 일판을 사고 아니면 한글판을 기다리는 경우가 많아요. 최신 카드가 위에 있어요. 데이터 {DATE_DOT} 기준.</p>
<p><a href="/#cards">앱에서 「한판 미발매」 탭으로 검색하기 →</a></p></header>
<table class="tb"><thead><tr><th>카드 이름</th><th>일본어 이름</th><th>종류</th><th>금제</th></tr></thead><tbody>{un_rows}</tbody></table>''', active='cards', crumbs=[('홈','/'),('한판 미발매 카드','/unreleased/')]))

# ---------- updates ----------
UPD = [('2026.12.08 (저녁)','가이드 2편 추가: 「링크 소환 방법」(링크 수·링크 마커·링크 앞, 소재 세는 법, 2020년 마스터 룰 엑스트라 몬스터 존 규칙, 대회 덱 223개 링크 몬스터 순위), 「효과 종류 정리」(기동·유발·유발 즉시·지속·리버스 효과 차이와 한글판 몬스터 9,409장 효과 문장 통계, 공식 룰북 기준). 「첫 패 확률」에 덱 장수별·두 카드 동시·2장 이상 확률표와 대회 덱 패트랩 장수 통계 보강.'),('2026.12.08','가이드 「카드 효과 읽는 법」 추가: 코스트(「~하고 발동할 수 있다」)·대상·「이 카드명의 1턴에 1번」과 장당 1턴에 1번 차이·「때」와 「경우」 타이밍·「그 후」「추가로」·발동 무효와 효과 무효를 한글판 카드 효과 13,881장 표현 통계와 함께 정리.'),('2026.12.07 (저녁)','가이드 2편 추가: 「동시에 발동하는 효과 체인 순서」(강제 효과·임의 효과 3단계 우선순위, 코나미 공식 Q&A 기준), 「위치크래프트 덱 레시피」(할레 WCQ 준우승 등 위치크래프트 마기스토스 페어리테일 대회 덱 4개 채용 카드, RV01 신규 카드 역할). 「입문 가이드」에 이기는 방법·필드 존 구조·마법과 함정 쓰는 때 표와 첫 덱 고르는 법 보강.'),('2026.12.07','대회 데이터 갱신: YCS 볼로냐(12/5, 2,395명) 등 12월 5일 해외 대회 상위 덱 33개를 더해 대회 상위 덱 223개(2026.11.8~12.5)로 채용률·티어·덱 레시피 다시 계산. 「최근 대회 우승」에 YCS 볼로냐(＠이그니스터 M∀LICE 우승)와 제29회 Mogi배 3인 팀전(11/29) 추가. 가이드 「맬리스(M∀LICE) 덱 레시피」 추가(대회 상위 덱 4개 채용 카드, 한글판 금제 차이).'),('2026.12.06 (저녁)','가이드 2편 추가: 「특수 소환 조건 정리」(통상 소환할 수 없는 몬스터·소생 제한, 코나미 공식 해설 기준), 「싼 덱 추천: 대회 덱 가격 순위」(대회 상위 테마 17종 표준 덱 가격과 비싼 범용 카드). 「카드 상태 등급과 감정 카드」에 S급·A급 표, BGS 4가지 기준·CGC 등급표 보강.'),('2026.12.06','가이드 「유희왕 금제 2027년 1월」 추가: 지난 1월 금제 공개 일정(12월 하순, 열흘 전 예고), 2026년 네 번의 금지·제한·준제한 장수 변화, 새로 금지된 카드와 1년 사이 두 번 이상 바뀐 카드 16장 정리. 카드 페이지 해외 시세 흐름 그래프가 매일 자동으로 쌓이도록 수정(3일째부터 표시).'),('2026.12.05 (저녁 가이드)','가이드 2편 추가: 「현람한 덱 레시피」(대회 상위 현람한 덱 9개 채용 카드·핵심 카드 역할), 「블리츠크리크 덱 레시피」(볼로냐 WCQ 우승 등 상위 덱 6개, 몬스터별 효과 비교표). 「카드 번호 읽는 법」에 한글판 번호 24,631개 통계·재수록이 많은 카드·확인 체크리스트 보강.'),('2026.12.05 (밤)','덱 빌더에 「대회 덱과 비교」(가장 비슷한 레시피·일치율·빠진 핵심 카드)와 패트랩 첫 패 확률, 내 덱 보관함. 내 컬렉션 목록 붙여넣기·백업, 덱 레시피에 내 보유율·자주 묻는 질문, 효과 문장 검색과 별명 검색(증G·무포), 카드 검색 안내 페이지, 2026년 신규 카드 총정리, 대회 채용률에 티어 정리, 금제 리스트 위에 10월 변경 카드, 라이프 계산기 전적, 팩 시뮬레이터 결과 공유, 카드 시세 기록 시작(그래프는 3일 쌓이면 표시).'),('2026.12.05 (저녁)','「라이프 계산기」(실물 듀얼용 LP 계산, 되돌리기·턴·동전·주사위·타이머·마주 보기), 「팩 개봉 시뮬레이터」(최신 정규 부스터 6종), 「유희왕 용어 정리」 41개 추가. 덱 레시피 31종에 첫 패 뽑아보기와 패트랩 첫 패 확률, 가이드 28편에 목차, 첫 화면에 듀얼리스트 도구 모음. 휴대폰 화면에서 시세 목록·가이드 표가 넘치던 문제 수정.'),('2026.12.05 (오후)','「덱 추천」(대회 성적·덱 가격·한글판 발매 여부로 31종 비교), 「스트럭처 덱 목록」(60종, 지금 대회에서 쓰는 카드), 도구 페이지 4개(덱 빌더, 첫 패 확률 계산기, .ydk 변환, 덱 가격 계산), 규칙 가이드 3편(소환 방법·턴 진행·카드 종류) 추가. 첫 화면에 오늘의 카드 문제(매일 새 문제·연속 정답 기록)와 오늘 시세 변동, 카드 페이지 첫 화면에 시세·대회 채용률 요약, 카드·레시피 공유하기 버튼.'),('2026.12.05','가이드 「유희왕 일본판 신상품 발매일 정리」 추가: 2026년 12월~2027년 3월 OCG 발매 일정 표와 2027년 1월 23일 기본 팩 PRIDE AND SOUL(80종, 새 테마 「끝없는 어둠」, 블루아이즈 신규 에이스) 상세, 금제 발표 시기 안내.'),('2026.12.04 (밤)','많이 보는 글 위주로 보강: 가이드 「TG 테크지너스 카드 정리」 추가(TG 튜너·싱크로·마법·함정의 한글판 효과와 수록 번호). 「삼환마 덱 레시피」에 핵심 카드 10장의 역할·CORI 수록 번호·해외 시세 표, 「시세 보는 법」에 대회 카드 해외 시세 순위 표 추가.'),('2026.12.04 (저녁)','가이드 2편 추가: 「데미지 스텝 규칙 정리」(데미지 계산 전·시·후 다섯 구간, 코나미 공식 표 기준), 「낙인 덱 레시피」(대회 상위 낙인 덱 9개 채용 카드와 장수). 「레어도 종류 총정리」에 한글판 레어도별 수록 통계 표와 관련 링크 보강.'),('2026.12.04','가이드 「언체인드 덱 레시피」 추가: 2026년 11월 대회 상위 언체인드 덱 5개(리지랜드 WCQ 우승 포함)의 메인·엑스트라·사이드 채용 카드와 평균 장수, RV01 한글판 수록 카드 정리.'),('2026.12.03 (저녁)','가이드 2편 추가: 「툰 덱 레시피」(대회 상위 툰 덱 17개 채용 카드), 「체인 규칙 정리」(스펠 스피드와 처리 순서, 공식 룰북 기준). 「금제 읽는 법」에 종류별 금제 장수와 대회 덱이 쓰는 금제 카드 표, 「첫 패 확률」·「중고 거래 안전 수칙」·「카드 상태 등급」에 표와 관련 링크 보강.'),('2026.12.03 (3차)','테마별 덱 레시피 31종(대회 상위권 덱으로 계산한 표준 덱·채용률·덱 가격, 덱 빌더로 가져오기), 랭킹(대회에서 쓰는 비싼 카드·오늘의 시세 변동), 한글판 발매 목록, 카드 효과 퀴즈 추가. 대회 카드 1,000여 장에 자주 묻는 질문, 카드 7,800여 장에 같은 카드군 카드 연결. 기본 가이드 8편 보강. 네이버·빙에 새 페이지 자동 알림.'),('2026.12.03 (4차)','가이드 11편 추가: 2026년 12월 티어덱 정리, 패트랩 총정리, 덱 장수 통계, 사이드 덱 추천, 해피 아마조네스·삼환마·빛과 어둠의 의식·아르토메기아·앤젤레키 덱 레시피, 범용 마법·함정, 엑스트라 덱 범용 카드. 모두 대회 상위 덱 190개 실제 데이터로 계산.'),('2026.12.03 (3차)','YCSJ 도쿄 2026(11/22, 5,000명 이상) 결과를 「최근 대회 우승」에 추가: 감옥신＋엘펜노츠가 우승·준우승·3위. 가이드 「감옥신 엘펜노츠 덱 레시피」 추가(OCG 대회 상위 덱 19개 채용률).'),('2026.12.03 (2차)','모든 카드 페이지에 한글판 공식 카드 효과 추가(13,881장). 최근 대회 상위 덱 190개(YCSJ 도쿄 등 OCG 89개 · 해외 TCG 101개)를 분석한 「대회 채용률」 페이지와 카드별 채용률·같이 쓰는 카드 추가. 카드 페이지에 게시판 실제 거래 글과 판매 희망가 표시. 내 글에 새 댓글이 달리면 알림.'),('2026.12.03','정식 오픈. 덱 공유·카드 거래·토론 게시판을 모든 방문자가 함께 쓰도록 연결. 홈과 시세 화면에 카드 그림이 들어간 「지금 비싼 카드」 랭킹 추가.'),('2026.12.02 (4차)','전체 디자인을 데이터 포털 톤으로 정리. 덱 공유에 덱 이름·한 줄 소개·핵심 전개·운영·상성·사이드 전략·대회 성적 항목, 추천순·조회순 정렬, 목록에서 바로 추천, 덱 구성 통계(몬스터·마법·함정, 레벨, 엑스트라) 추가.'),('2026.12.02 (3차)','한글판 이름이 아직 없는 최신 일본판 카드 등 231장을 추가해 전체 14,403장. 이 카드들은 일본어 이름과 「한글명 미정」 표시로 보여줘요.'),('2026.12.02 (2차)','덱 공유 게시판 추가: 덱 올리기, 추천·인기순, 내 덱 빌더로 가져오기, 덱 가격 자동 계산, 금제 위반 표시, 카드 그림이 들어간 덱 이미지 저장, 카톡·SNS 공유.'),('2026.12.02','카드 거래 게시판(팝니다·삽니다·교환, 시세 비교·사기 주의 표시)과 토론·질문 게시판 추가. 필수 정보(환경·공식 대회·공인점·룰·거래 안전) 추가. 유튜버 모음은 내림.'),('2026.12.01','카드 그림 밑에 국내·해외 시세를 보여주는 그림 보기 추가. 모든 카드에 해외 시세(영문판, 원화 환산)를 매일 자동 갱신. 내 컬렉션(총 가치·어제 대비 변동) 추가.'),('2026.11.26 (2차)','카드군(테마) 539개와 테마별 카드 목록 추가. 종족·레벨·랭크·링크·공격력·수비력 조건 검색 추가. 카드마다 판정 Q&A, 네이버쇼핑, 중고나라 바로가기 추가. 금제 리스트와 덱을 이미지 한 장으로 저장하는 기능 추가.'),('2026.11.26','시세 조사 카드 16장으로 확대(하루 우라라, 무덤의 지명자, 해피의 깃털, 원시생명체 니비루, 궁극의 푸른 눈의 백룡, 스타더스트 드래곤 추가). 한판 미발매 카드 목록, 초성 검색, 덱 공유 링크, 최근 본 카드 추가. 12월 일본 발매 일정 반영.'),
       ('2026.11.25','카드 데이터 14,172장, 한글판 상품 483개, 최신 OCG 금제 반영. 카드별 페이지, 팩별 페이지, 가이드 8편 공개.')]
write('/updates/', page('업데이트 기록 | 유희왕 정보포털', '유희왕 정보포털 업데이트 기록: 카드 데이터·금제·시세 갱신, 새 페이지와 기능 추가 내역을 날짜순으로 정리했어요.', '/updates/',
 '<article class="prose"><h1>업데이트 기록</h1><p>카드 데이터, 금제, 시세 조사, 새 기능을 언제 바꿨는지 기록해요. 새 팩이 발매되거나 금제가 바뀌면 이곳에 먼저 적어요.</p>' + ''.join(f'<h2>{d}</h2><p>{e(t)}</p>' for d,t in UPD) + '</article>', crumbs=[('홈','/'),('업데이트 기록','/updates/')]))


# ---------- /meta/ 대회 채용률 ----------
try: TDECKS = json.load(open(os.path.join(BUILD,'tdecks.json')))
except Exception: TDECKS = []
if TDECKS and META.get('cards'):
    import collections as _co
    N = META['n']
    def _bar(n, mx): return f'<span class="mbar" style="width:{max(3,round(n/mx*140))}px"></span>'
    def _arch_tbl(f):
        L=[d for d in TDECKS if d['f']==f]; ac=_co.Counter(d['arch'][0] for d in L)
        win=_co.Counter(d['arch'][0] for d in L if d['place'].startswith('Winner'))
        mx=max(ac.values()) if ac else 1
        return '<table class="tb mtb"><thead><tr><th>#</th><th>덱</th><th>상위권 진출</th><th>우승</th></tr></thead><tbody>'+''.join(f'<tr><td>{i+1}</td><td>{e(k)}</td><td>{_bar(n,mx)}{n}덱 <small>({n/len(L)*100:.0f}%)</small></td><td>{win.get(k,0) or "-"}</td></tr>' for i,(k,n) in enumerate(ac.most_common(15)))+'</tbody></table>'
    def _tier_html():
        L=[d for d in TDECKS if d['f']=='O']
        if not L: return ''
        ac=_co.Counter(d['arch'][0] for d in L); win=_co.Counter(d['arch'][0] for d in L if d['place'].startswith('Winner'))
        rows=[(k, n, win.get(k,0), n/len(L)*100 + win.get(k,0)*4) for k, n in ac.most_common(15) if n >= 2]
        tiers=[('티어 1', [r for r in rows if r[3] >= 12]), ('티어 2', [r for r in rows if 6 <= r[3] < 12]), ('티어 3', [r for r in rows if r[3] < 6])]
        def _nm(k): return f'<a href="/recipe/{REC_AVAIL[k]}/">{e(k)}</a>' if k in REC_AVAIL else e(k)
        body=''.join(f'<tr><th>{t}</th><td>' + ' · '.join(f'{_nm(k)} <small>{n/len(L)*100:.0f}%{f", 우승 {w}" if w else ""}</small>' for k, n, w, _ in R) + '</td></tr>' for t, R in tiers if R)
        return (f'<section class="sec"><h2>2026년 12월 OCG 티어 정리</h2><table class="tb tier"><tbody>{body}</tbody></table>'
                f'<p class="mute">이 사이트 계산 기준: OCG 상위권 덱 {len(L)}개 중 점유율(%) + 우승 1번당 4점. 12점 이상 티어 1, 6점 이상 티어 2, 나머지(2덱 이상 입상)는 티어 3이에요. 대회 수가 적은 덱은 순위가 크게 바뀔 수 있어요. 자세한 해설은 <a href="/guide/meta-2026-12/">티어덱 정리 글</a>에 있어요.</p></section>')
    def _card_tbl(k, n):
        rows=sorted(((v[k][0],int(c)) for c,v in META['cards'].items() if k in v and v[k][0]),reverse=True)[:n]
        mx=rows[0][0] if rows else 1
        return '<table class="tb mtb"><thead><tr><th>#</th><th>카드</th><th>채용률</th><th>평균</th></tr></thead><tbody>'+''.join(f'<tr><td>{i+1}</td><td><a href="/card/{c}/">{e(BYID[c]["k"])}</a></td><td>{_bar(u,mx)}{u/N[k]*100:.0f}% <small>({u}/{N[k]})</small></td><td>{META["cards"][str(c)][k][1]:.1f}장</td></tr>' for i,(u,c) in enumerate(rows) if c in BYID)+'</tbody></table>'
    PL={'Winner':'우승','Runner-Up':'준우승','Top 4':'4강','Top 8':'8강','Top 16':'16강','Top 32':'32강','Top 64':'64강','3rd Place':'3위'}
    def _place(p):
        for k2,v2 in PL.items():
            if k2 in p: return v2
        return p[:12]
    def _rank(p):
        for i,k2 in enumerate(['Winner','Runner-Up','3rd','Top 4','Top 8','Top 16','Top 32','Top 64']):
            if k2 in p: return i
        return 9
    def _deck_tbl(f, lim):
        L=sorted([d for d in TDECKS if d['f']==f], key=lambda d:(-int(re.sub(r'[^0-9]','',d['pl']) or 0), _rank(d['place'])))
        return '<table class="tb"><thead><tr><th>대회</th><th>순위</th><th>덱</th><th>플레이어</th><th>리스트</th></tr></thead><tbody>'+''.join(f'<tr><td>{e(d["tn"])} <small>{e(d["date"])} · {e(d["pl"])}명</small></td><td>{_place(d["place"])}</td><td>{e(" ".join(d["arch"][:3]))}</td><td>{e(d["player"])}</td><td><a href="https://ygoprodeck.com/deck/{e(d["slug"])}" rel="noopener nofollow" target="_blank">보기 ↗</a></td></tr>' for d in L[:lim])+'</tbody></table>'
    write('/meta/', page('유희왕 티어덱·대회 우승 덱·카드 채용률 순위 (2026년 12월 환경) | 유희왕 정보포털',
      f'최근 대회 상위 덱 {META["total"]}개를 분석한 유희왕 환경 덱 분포와 카드 채용률 순위. YCSJ 도쿄 등 OCG 대회와 해외 TCG 대회 입상 덱.','/meta/',
      f"""<header class="phead"><h1>대회 덱 분포 · 카드 채용률</h1><p class="lead2">{e(META["range"])} 열린 대회 상위권 덱 <b>{META["total"]}개</b>(OCG {N["o"]}개 · TCG {N["t"]}개)의 카드 리스트를 직접 집계했어요. 한국은 OCG 금제를 따르니 <b>OCG 표</b>를 먼저 보세요.</p>
<div class="acts"><a class="btn" href="/recipe/">테마별 덱 레시피</a><a class="btn ghost" href="/#decks">대회 덱 바로 가져오기</a><a class="btn ghost" href="/ban/">현재 금제</a></div></header>
{_tier_html()}<section class="sec"><h2>OCG 대회 (일본·아시아) 상위권 덱</h2><p class="mute">YCSJ 도쿄(약 5,033명) 등 {len(set(d["tn"] for d in TDECKS if d["f"]=="O"))}개 대회</p>{_arch_tbl('O')}</section>
<section class="sec"><h2>OCG 카드 채용률 TOP 40</h2><p class="mute">상위권 덱 중 메인·엑스트라에 넣은 덱의 비율이에요. 카드를 누르면 덱 테마별 채용 정보와 같이 쓰는 카드가 나와요.</p>{_card_tbl('o',40)}</section>
<section class="sec"><h2>OCG 입상 덱 목록</h2>{_deck_tbl('O',60)}</section>
<section class="sec"><h2>TCG 대회 (미국·유럽) 상위권 덱</h2><p class="mute">YCS·WCQ 지역 예선 {len(set(d["tn"] for d in TDECKS if d["f"]=="T"))}개 대회. TCG는 금제와 카드 발매 순서가 달라 참고용이에요.</p>{_arch_tbl('T')}</section>
<section class="sec"><h2>TCG 카드 채용률 TOP 20</h2>{_card_tbl('t',20)}</section>
<section class="sec"><h2>TCG 입상 덱 목록</h2>{_deck_tbl('T',40)}</section>
<p class="mute">대회 결과·덱 리스트 출처: <a href="https://ygoprodeck.com/tournaments/" rel="noopener nofollow" target="_blank">YGOPRODeck 대회 기록</a>. 덱 분류와 채용률은 이 사이트가 직접 계산했어요.</p>""",
      crumbs=[('홈','/'),('대회 채용률','/meta/')]))


# ---------- /recipe/ 테마별 덱 레시피 (대회 데이터로 직접 계산) ----------
RECIPE_SLUG = {'앤젤레키':'angelechy','삼환마':'sacred-beasts','빛과 어둠의 의식':'light-and-darkness-ritual','참악':'fiendsmith','라이젤':'ryzeal','레이즈 문':'raise-moon','블랙 매지션':'dark-magician','스네이크아이':'snake-eye','낙인':'branded','M∀LICE':'maliss','현람한':'radiant-typhoon','천배룡':'tenpai-dragon','감옥신':'power-patron','엘펜노츠':'elfnote','하피':'harpie','아마조네스':'amazoness','아르스＝마그나':'ars-magna','미츠루기':'mitsurugi','툰':'toon','언체인드':'unchained','섬도희':'sky-striker','블리츠클리크':'blitzclique','아자미나':'azamina'}
_TH_SLUG = {t[0]: t[2] for t in THEMES}
GUIDE_FOR = {'하피':'harpie-amazoness','아마조네스':'harpie-amazoness','삼환마':'sacred-beasts','빛과 어둠의 의식':'light-and-darkness-ritual','아르스＝마그나':'ars-magna-power-patron-artmage','감옥신':'elfnote-power-patron','엘펜노츠':'elfnote-power-patron','앤젤레키':'angelechy'}
def _rslug(ko):
    if ko in RECIPE_SLUG: return RECIPE_SLUG[ko]
    if ko in _TH_SLUG: return _TH_SLUG[ko]
    sl = re.sub(r'[^a-z0-9]+', '-', ko.lower()).strip('-')
    return sl if sl and re.search(r'[a-z]', sl) and sl != 'not-found' else None
_PLK = {'Winner':'우승','Runner-Up':'준우승','3rd Place':'3위','Top 4':'4강','Top 8':'8강','Top 16':'16강','Top 32':'32강','Top 64':'64강'}
def _plk(x):
    for k2, v2 in _PLK.items():
        if k2 in x: return v2
    return '입상'
def _rkk(x):
    for n2, k2 in enumerate(_PLK):
        if k2 in x: return n2
    return 9
RECIPE_TH_JS = """(function(){function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
var P=[];THD.forEach(function(x){for(var i=0;i<x[1];i++)P.push(x)});while(P.length<40)P.push(null);
function draw(n){var a=P.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}
document.getElementById('thg').innerHTML=a.slice(0,n).map(function(x){return x?'<a class="thc" href="/card/'+x[0]+'/"><img src="/img/'+x[0]+'.jpg" alt="'+esc(x[2])+'" loading="lazy" onerror="this.parentNode.classList.add(\\'noimg\\')"><span>'+esc(x[2])+'</span></a>':'<span class="thc empty"><i>선택 카드 자리</i></span>'}).join('');
document.getElementById('thi').textContent=(n===5?'선공':'후공')+' '+n+'장을 뽑았어요. 다시 누르면 새로 섞어요.'}
document.querySelectorAll('[data-th]').forEach(function(b){b.addEventListener('click',function(){draw(+b.dataset.th)})})})();"""
RECIPE_OWN_JS = """(function(){var C;try{C=JSON.parse(localStorage.getItem('yp-col'))||{}}catch(e){C={}}var ks=Object.keys(C).filter(function(k){return C[k]>0});var box=document.getElementById('thown');if(!box)return;
if(!ks.length){box.innerHTML='<p class="mute">💡 <a href="/#mycol">내 컬렉션</a>에 가진 카드를 담아 두면, 이 덱을 만들려면 몇 장이 더 필요하고 얼마가 드는지 여기서 바로 계산해 줘요.</p>';return}
var need=0,have=0,cost=0,miss=[];THD.concat(THE).forEach(function(x){var h=Math.min(x[1],C[x[0]]||0);need+=x[1];have+=h;if(h<x[1]){cost+=(x[1]-h)*x[3];miss.push([x[2],x[1]-h,x[3]])}});
miss.sort(function(a,b){return b[1]*b[2]-a[1]*a[2]});
box.innerHTML='<div class="thown"><b>내 컬렉션 기준</b> 표준 덱 '+need+'장 중 <b>'+have+'장</b> 보유 ('+Math.round(have/need*100)+'%) · 모자란 카드 약 <b>'+cost.toLocaleString('ko-KR')+'원</b>'+(miss.length?'<br><small>비싼 순: '+miss.slice(0,4).map(function(m){return m[0]+' '+m[1]+'장'}).join(', ')+'</small>':'')+'</div>'})();"""
RECIPE_IDX_JS = """<script>(function(){var C;try{C=JSON.parse(localStorage.getItem('yp-col'))||{}}catch(e){C={}}if(!Object.keys(C).length){document.querySelectorAll('#rtb td.own').forEach(function(t){t.innerHTML='<a href="/#mycol">담기</a>'});return}fetch('/recipes.json').then(function(r){return r.json()}).then(function(R){R.forEach(function(x){var need=0,have=0;x.m.concat(x.e).forEach(function(v){need+=v[1];have+=Math.min(v[1],C[v[0]]||0)});var tr=document.querySelector('#rtb tr[data-sl="'+x.sl+'"] td.own');if(tr)tr.textContent=(need?Math.round(have/need*100):0)+'%'})}).catch(function(){})})();</script>"""
RECIPES = []
REC_X = {}
RJSON = []
if TDECKS:
    _groups = __import__('collections').defaultdict(list)
    for d in TDECKS:
        for t in d['arch'][:2]: _groups[t].append(d)
    _pp = PRICES.get('p') or {}
    for ko, L in sorted(_groups.items(), key=lambda x: -len(x[1])):
        sl = _rslug(ko)
        if len(L) < 2 or not sl: continue
        n = len(L); no = sum(1 for d in L if d['f'] == 'O'); wins = [d for d in L if d['place'].startswith('Winner')]
        def _adopt(z):
            cnt, cp = __import__('collections').Counter(), __import__('collections').Counter()
            for d in L:
                for k, v in d[z].items(): cnt[int(k)] += 1; cp[int(k)] += v
            return sorted(((cnt[k]/n, cp[k]/cnt[k], k) for k in cnt if k in BYID), key=lambda x: (-x[0], -x[1]))
        mA, eA = _adopt('m'), _adopt('e')
        sides = [d for d in L if d['s']]
        sA = []
        if sides:
            sc = __import__('collections').Counter()
            for d in sides:
                for k in d['s']: sc[int(k)] += 1
            sA = [(v/len(sides), k) for k, v in sc.most_common(12) if k in BYID]
        core_m = [(r, max(1, min(3, round(a))), k) for r, a, k in mA if r >= 0.5]
        core_e = [(r, max(1, min(3, round(a))), k) for r, a, k in eA if r >= 0.5][:15]
        flex = [(r, a, k) for r, a, k in mA if 0.2 <= r < 0.5][:15]
        tot_m = sum(q for _, q, _ in core_m); tot_e = sum(q for _, q, _ in core_e)
        price = sum(q * (_pp.get(str(k)) or [0])[0] for _, q, k in core_m + core_e)
        def _f36(x):
            a2 = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
            while True:
                x, r2 = divmod(x, 36); o = a2[r2] + o
                if x == 0: return o
        dcode = '_'.join(_f36(k) + (f'.{q}' if q > 1 else '') for _, q, k in core_m) + '~' + '_'.join(_f36(k) + (f'.{q}' if q > 1 else '') for _, q, k in core_e) + '~'
        TY = {'M': '몬스터', 'S': '마법', 'T': '함정'}
        def _row(r, q, k, show_q=True):
            c = BYID[k]; pv = (_pp.get(str(k)) or [0])[0]
            return f'<tr><td><a href="/card/{k}/">{e(c["k"])}</a></td><td>{TY.get(c.get("t"), "")}</td><td>{"<b>" + str(q) + "장</b>" if show_q else f"평균 {q:.1f}장"}</td><td><span class="mbar" style="width:{max(3, round(r*90))}px"></span>{r*100:.0f}%</td><td>{f"{int(pv):,}원" if pv else "-"}</td></tr>'
        TH = '<table class="tb mtb"><thead><tr><th>카드</th><th>종류</th><th>매수</th><th>채용률</th><th>해외 시세(1장)</th></tr></thead><tbody>'
        core_tbl = TH + ''.join(_row(r, q, k) for r, q, k in sorted(core_m, key=lambda x: ('MST'.find(BYID[x[2]].get('t', 'M')), -x[0]))) + '</tbody></table>'
        ext_tbl = (TH + ''.join(_row(r, q, k) for r, q, k in core_e) + '</tbody></table>') if core_e else '<p class="mute">공통으로 쓰는 엑스트라 덱 카드가 없어요(덱마다 달라요).</p>'
        flex_tbl = (TH + ''.join(_row(r, a, k, False) for r, a, k in flex) + '</tbody></table>') if flex else ''
        side_tbl = ('<ul class="grid2">' + ''.join(f'<li><a href="/card/{k}/">{e(BYID[k]["k"])}</a> <small>{r*100:.0f}%</small></li>' for r, k in sA) + '</ul>') if sA else ''
        stp = set(META.get('staple', []))
        keyc = [k for r, a, k in mA if k not in stp and str(k) in TEXTS][:6]
        key_html = eff_list([BYID[k] for k in keyc], lim=6, n=220)
        Ls = sorted(L, key=lambda d: (d['f'] != 'O', _rkk(d['place']), -int(re.sub(r'[^0-9]', '', d['pl']) or 0)))
        res_tbl = '<table class="tb"><thead><tr><th>대회</th><th>순위</th><th>구성</th><th>플레이어</th><th>리스트</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(d["tn"])} <small>{e(d["date"])} · {"OCG" if d["f"]=="O" else "TCG"}</small></td><td>{_plk(d["place"])}</td><td>{e(" ".join(d["arch"][:3]))}</td><td>{e(d["player"])}</td><td><a href="https://ygoprodeck.com/deck/{e(d["slug"])}" target="_blank" rel="noopener nofollow">보기 ↗</a></td></tr>' for d in Ls[:20]) + '</tbody></table>'
        best = _plk(Ls[0]['place']) if Ls else ''
        links = ''.join(x for x in [f'<a class="btn ghost" href="/theme/{_TH_SLUG[ko]}/">{e(ko)} 카드 전체</a>' if ko in _TH_SLUG else '', f'<a class="btn ghost" href="/guide/{GUIDE_FOR[ko]}/">{e(ko)} 운영 가이드</a>' if ko in GUIDE_FOR else ''])
        _HTS = {12950, 9455, 8933, 11708, 13587, 9279, 14741, 13631, 20500, 20206}
        _ht = [(k, q) for _, q, k in core_m if k in _HTS]
        _htn = sum(q for _, q in _ht); _N40 = max(40, tot_m)
        _pp5 = (1 - math.comb(_N40 - _htn, 5) / math.comb(_N40, 5)) * 100 if _htn else 0
        _pp6 = (1 - math.comb(_N40 - _htn, 6) / math.comb(_N40, 6)) * 100 if _htn else 0
        _htp = (f'<p>이 레시피의 패트랩은 ' + ', '.join(f'<a href="/card/{k}/">{e(BYID[k]["k"])}</a> {q}장' for k, q in _ht) + f'으로 모두 <b>{_htn}장</b>이에요. {_N40}장 덱 기준으로 첫 패에 패트랩이 1장 이상 올 확률은 선공 <b>{_pp5:.0f}%</b>, 후공 <b>{_pp6:.0f}%</b>예요. <a href="/hand-calculator/">확률 계산기로 직접 계산 →</a></p>') if _ht else ''
        _thj = json.dumps([[k, q, BYID[k]['k'], int((_pp.get(str(k)) or [0])[0])] for _, q, k in core_m], ensure_ascii=False).replace('</', '<\\/')
        _thje = json.dumps([[k, q, BYID[k]['k'], int((_pp.get(str(k)) or [0])[0])] for _, q, k in core_e], ensure_ascii=False).replace('</', '<\\/')
        th_html = (f'<section class="sec" id="th"><h2>{e(ko)} 첫 패 뽑아보기</h2><p>표준 메인 덱 {tot_m}장' + (f'(40장에 모자란 {40 - tot_m}장은 「선택 카드 자리」로 두고)' if tot_m < 40 else '') + '에서 무작위로 뽑아요. 몇 번 눌러 보면 이 덱이 첫 패에 무엇을 잘 잡는지 감이 와요.</p>'
                   '<div class="acts"><button type="button" class="btn" data-th="5">선공 5장 뽑기</button><button type="button" class="btn ghost" data-th="6">후공 6장 뽑기</button></div><div class="thg" id="thg"></div><p class="mute" id="thi"></p>'
                   + _htp + '<div id="thown"></div></section><script>var THD=' + _thj + ',THE=' + _thje + ';' + RECIPE_TH_JS + RECIPE_OWN_JS + '</script>')
        title = f'유희왕 {ko} 덱 레시피·덱 가격 2026년 12월 · 대회 덱 {n}개로 본 핵심 카드 | 유희왕 정보포털'
        desc = f'유희왕 {ko} 덱 레시피: 최근 대회 상위권 {ko} 덱 {n}개(OCG {no}개{f", 우승 {len(wins)}번" if wins else ""})를 분석한 표준 덱 리스트, 카드별 채용률·매수, 선택 카드, 사이드, 덱 가격.'[:160]
        body = f"""<header class="phead"><p class="kick">덱 레시피 · 대회 데이터</p><h1>{e(ko)} 덱 레시피</h1><p class="lead2">{e(META.get("range",""))} 대회 상위권에 오른 「{e(ko)}」 덱 <b>{n}개</b>(일본·아시아 OCG {no}개 · 해외 TCG {n-no}개)의 카드 리스트를 모아 계산한 레시피예요. 최고 성적 <b>{best}</b>{f", 우승 {len(wins)}번" if wins else ""}.</p>
<div class="acts"><a class="btn" href="/#d-{dcode}">이 레시피 덱 빌더로 가져오기</a>{links}<button type="button" class="btn ghost" data-share>공유하기</button></div></header>
<section class="sec"><h2>한눈에 보기</h2><table class="tb"><tbody><tr><th>분석한 덱</th><td>{n}개 (OCG {no} · TCG {n-no})</td></tr><tr><th>표준 메인 덱</th><td>{tot_m}장 (채용률 50% 이상 카드)</td></tr><tr><th>표준 엑스트라 덱</th><td>{tot_e}장</td></tr><tr><th>표준 덱 가격</th><td>{f"약 {int(price):,}원 (해외 시세 원화 환산, 메인+엑스트라)" if price else "-"}</td></tr></tbody></table>
<p class="mute">채용률 = 이 테마 덱 중 그 카드를 넣은 덱의 비율. 매수는 넣은 덱들의 평균을 반올림했어요. 해외 대회 덱은 한국(OCG)과 금제가 다를 수 있으니 <a href="/ban/">현재 금제</a>를 확인하세요.</p></section>
<section class="sec"><h2>표준 메인 덱 ({tot_m}장)</h2>{"<p class='mute'>40장이 안 되는 부분은 아래 선택 카드나 패 트랩으로 채워요.</p>" if tot_m < 40 else ""}{core_tbl}</section>
{th_html}
<section class="sec"><h2>엑스트라 덱</h2>{ext_tbl}</section>
{f'<section class="sec"><h2>선택 카드 (덱마다 다르게 쓰는 카드)</h2>{flex_tbl}</section>' if flex_tbl else ''}
{f'<section class="sec"><h2>자주 쓰는 사이드 덱 카드</h2><p class="mute">사이드 덱이 공개된 {len(sides)}개 덱 기준</p>{side_tbl}</section>' if side_tbl else ''}
{f'<section class="sec"><h2>{e(ko)} 핵심 카드 효과</h2>{key_html}</section>' if key_html else ''}
<section class="sec"><h2>입상 덱 목록</h2>{res_tbl}</section>
<p class="mute">대회 결과·덱 리스트 출처: YGOPRODeck 대회 기록. 레시피와 채용률은 이 사이트가 직접 계산했어요. <a href="/recipe/">다른 덱 레시피 보기</a> · <a href="/meta/">전체 대회 채용률</a></p>"""
        _nokr2 = [BYID[k]['k'] for _, _, k in core_m + core_e if not BYID[k].get('ks')]
        _rfaq = [(f'{ko} 덱 가격은 얼마인가요?', (f'대회 상위 덱 절반 이상이 넣은 핵심 카드(메인 {tot_m}장·엑스트라 {tot_e}장)만 더하면 해외 시세 기준 약 {int(price):,}원이에요. 레어도와 한판·일판에 따라 달라지고, 가진 카드가 있으면 <a href="/#mycol">내 컬렉션</a>에 담아 모자란 값만 계산할 수 있어요.' if price else '시세 정보가 부족해서 계산하지 못했어요.')),
                 (f'{ko} 덱의 핵심 카드는 무엇인가요?', '대회 덱에서 가장 많이 쓰인 카드는 ' + ', '.join(f'<a href="/card/{k}/">{e(BYID[k]["k"])}</a>' for k in keyc[:4]) + '예요. 전체 채용률과 장수는 위 표에 있어요.' if keyc else '위 「표준 메인 덱」 표에서 채용률이 높은 카드부터 보세요.'),
                 (f'{ko} 덱은 한글판 카드로 만들 수 있나요?', ('네. 표준 레시피의 핵심 카드가 모두 한글판으로 나와 있어요.' if not _nokr2 else f'핵심 카드 중 {len(_nokr2)}장({e(", ".join(_nokr2[:3]))}{" 외" if len(_nokr2) > 3 else ""})은 아직 한글판이 없어요. 한국 공식 대회에서는 한글판만 쓸 수 있으니 <a href="/release/">발매 일정</a>을 확인하세요.')),
                 (f'{ko} 덱은 대회에서 얼마나 이기나요?', f'최근 대회 상위권에 {n}번 올랐고(일본·아시아 OCG {no}번){f", 그중 우승은 {len(wins)}번" if wins else ""}이에요. 전체 환경은 <a href="/meta/">티어·채용률</a>에서 비교할 수 있어요.')]
        body = body + '<section class="sec"><h2>자주 묻는 질문</h2>' + ''.join(f'<h3 class="eh">{e(q)}</h3><p>{a2}</p>' for q, a2 in _rfaq) + '</section>'
        _rjl = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a2)}} for q, a2 in _rfaq]}
        write(f'/recipe/{sl}/', page(title, desc, f'/recipe/{sl}/', body, crumbs=[('홈','/'),('덱 레시피','/recipe/'),(ko, f'/recipe/{sl}/')], og_image=(f'{SITE}/img/{keyc[0]}.jpg' if keyc else ''), jsonld=_rjl))
        _core = [k for _, _, k in core_m + core_e]
        _nokr = [k for k in _core if not BYID[k].get('ks')]
        REC_X[sl] = {'kr': 1 - len(_nokr)/max(1, len(_core)), 'nokr': [BYID[k]['k'] for k in _nokr], 'key': [BYID[k]['k'] for k in keyc[:3]], 'wo': sum(1 for d in wins if d['f']=='O'), 'tot': tot_m}
        RECIPES.append((ko, sl, n, no, len(wins), best, int(price)))
        RJSON.append({'ko': ko, 'sl': sl, 'n': n, 'm': [[k, q] for _, q, k in core_m], 'e': [[k, q] for _, q, k in core_e]})
    json.dump({k: ' '.join(v) for k, v in TEXTS.items() if int(k) in BYID}, open(os.path.join(OUT, 'ctext.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    if RJSON: json.dump(RJSON, open(os.path.join(OUT, 'recipes.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    if RECIPES:
        li = ''.join(f'<tr data-sl="{sl}"><td><a href="/recipe/{sl}/"><b>{e(ko)}</b> 덱 레시피</a></td><td>{n}개 <small>(OCG {no})</small></td><td>{best}{f" · 우승 {w}" if w else ""}</td><td>{f"약 {pr:,}원" if pr else "-"}</td><td>{round(REC_X[sl]["kr"] * 100)}%</td><td class="own">-</td></tr>' for ko, sl, n, no, w, best, pr in RECIPES)
        write('/recipe/', page('유희왕 덱 레시피 모음 2026년 12월 · 대회 상위권 덱 테마별 정리 | 유희왕 정보포털', f'유희왕 덱 레시피 {len(RECIPES)}종: 최근 대회 상위권 덱 {META.get("total",0)}개를 테마별로 묶어 표준 덱 리스트·채용률·덱 가격을 정리했어요.', '/recipe/',
          f'<header class="phead"><h1>유희왕 덱 레시피 모음</h1><p class="lead2">최근 대회 상위권 덱 {META.get("total",0)}개를 테마별로 묶어, 실제로 많이 쓰인 카드와 매수로 표준 레시피를 만들었어요. 덱 빌더로 바로 가져갈 수 있어요.</p></header><div class="acts"><a class="btn ghost" href="/deck-recommend/">덱 추천 보기</a><a class="btn ghost" href="/#mycol">내 컬렉션 담기</a></div><table class="tb" id="rtb"><thead><tr><th>덱</th><th>분석한 덱</th><th>최고 성적</th><th>표준 덱 가격</th><th>한판으로 구하기</th><th>내 보유율</th></tr></thead><tbody>{li}</tbody></table><p class="mute">「한판으로 구하기」는 표준 레시피 핵심 카드 중 한글판이 나온 비율, 「내 보유율」은 <a href="/#mycol">내 컬렉션</a>에 담은 카드 기준이에요. 제목을 누르면 정렬돼요. <a href="/meta/">대회 덱 분포·카드 채용률 순위 →</a></p>' + RECIPE_IDX_JS,
          crumbs=[('홈','/'),('덱 레시피','/recipe/')]))


# ---------- /release/ 한글판 발매 목록 (앱의 공식 발매 목록에서) ----------
_APP_TXT = open(os.path.join(A.data, 'index.html'), encoding='utf-8').read()
_pm = re.search(r'const PACKS=\[(.*?)\n\];', _APP_TXT, re.S)
KPACKS = re.findall(r"\['(\d{4}/\d\d/\d\d)','([^']*)','([^']*)'\]", _pm.group(1)) if _pm else []
if KPACKS:
    _ko2code = {}
    for _c, _nm in PCODE_KO.items(): _ko2code.setdefault(_nm, _c)
    _yrs = __import__('collections').OrderedDict()
    for d, cat, nm in KPACKS: _yrs.setdefault(d[:4], []).append((d, cat, nm))
    _cnt = __import__('collections').Counter(cat for _, cat, _ in KPACKS)
    def _rl(L):
        return '<table class="tb"><thead><tr><th>발매일</th><th>종류</th><th>상품</th></tr></thead><tbody>' + ''.join(
            f'<tr><td>{d.replace("/", ".")}</td><td>{e(cat)}</td><td>' + (f'<a href="/pack/{_ko2code[nm]}/">{e(nm)}</a>' if nm in _ko2code and _ko2code[nm] in packs else e(nm)) + '</td></tr>' for d, cat, nm in L) + '</tbody></table>'
    _latest = [x for x in KPACKS if x[1] in ('정규 부스터 팩', '기타 부스터 팩', '스트럭처 덱', '덱')][:6]
    _body = f"""<header class="phead"><p class="kick">발매 정보</p><h1>유희왕 한글판 발매 목록</h1><p><a href="/new-cards-2026/"><b>2026년 신규 카드·신규 테마 총정리 →</b></a></p><p class="lead2">한국에서 나온 유희왕 OCG 상품 <b>{len(KPACKS)}개</b>를 발매일 순으로 정리했어요(최근 {KPACKS[0][0].replace("/", ".")}). 정규 부스터 {_cnt.get("정규 부스터 팩", 0)}개, 기타 부스터 {_cnt.get("기타 부스터 팩", 0)}개, 대회·프로모션 상품까지 포함해요. 상품을 누르면 수록 카드와 레어도가 나와요.</p></header>
<section class="sec"><h2>최근 나온 부스터·덱</h2><ul class="alist">{''.join(f'<li><a href="' + (f'/pack/{_ko2code[nm]}/' if nm in _ko2code and _ko2code[nm] in packs else '/packs/') + f'"><b>{e(nm)}</b><span>{d.replace("/", ".")} · {e(cat)}</span></a></li>' for d, cat, nm in _latest)}</ul></section>
<section class="sec"><h2>상품 종류 안내</h2><ul><li><b>정규 부스터 팩</b>: 3개월마다 나오는 기본 팩. 새 테마와 카드가 가장 많이 들어 있어요.</li><li><b>기타 부스터 팩</b>: 특정 테마를 모은 팩, 재록 팩, 디럭스 팩 등.</li><li><b>대회·프로모션</b>: 공인 대회 참가 상품이나 이벤트 배포 카드라 일반 판매가 아니에요.</li><li><b>동봉</b>: 다른 상품·잡지·게임에 들어 있는 카드예요.</li></ul></section>
""" + ''.join(f'<section class="sec"><h2>{y}년 발매 ({len(L)}개)</h2>{_rl(L)}</section>' for y, L in _yrs.items()) + '<p class="mute">발매 정보는 유희왕 공식 카드 데이터베이스의 한국 상품 목록을 기준으로 해요. <a href="/packs/">팩별 수록 카드 전체 보기</a></p>'
    write('/release/', page(f'유희왕 한글판 발매 일정·신상품 목록 ({KPACKS[0][0][:4]}년 최신) | 유희왕 정보포털',
      f'유희왕 한글판 신상품 발매 목록 {len(KPACKS)}개: 최근 부스터 {_latest[0][2] if _latest else KPACKS[0][2]}({(_latest[0][0] if _latest else KPACKS[0][0]).replace("/", ".")}). 정규 부스터·기타 부스터·스트럭처 덱·대회 상품을 연도별로 정리하고 수록 카드로 연결.', '/release/', _body,
      crumbs=[('홈','/'),('발매 목록','/release/')]))

# ---------- /quiz/ 카드 효과 퀴즈 ----------
_qc = []
for k, v in sorted(META.get('cards', {}).items(), key=lambda x: -((x[1].get('o') or [0])[0] + (x[1].get('t') or [0])[0])):
    c = BYID.get(int(k)); t = (TEXTS.get(k) or [''])[0]
    if not c or not t or len(t) < 40 or c.get('nk'): continue
    masked = t.replace(c['k'], '이 카드')
    _qc.append([c['i'], c['k'], c.get('t', 'M'), masked[:260]])
    if len(_qc) >= 300: break
if len(_qc) >= 40:
    json.dump(_qc, open(os.path.join(OUT, 'quiz.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    _sample = ''.join(f'<li><a href="/card/{i}/">{e(k)}</a></li>' for i, k, _, _ in _qc[:30])
    write('/quiz/', page('유희왕 카드 퀴즈 · 효과 보고 카드 이름 맞히기 | 유희왕 정보포털',
      f'유희왕 카드 효과만 보고 카드 이름을 맞히는 퀴즈. 최근 대회에서 많이 쓰이는 카드 {len(_qc)}장으로 출제, 10문제 점수와 최고 기록 저장. 하루 우라라·증식의 G 같은 패 트랩부터 테마 핵심 카드까지.', '/quiz/',
      f"""<header class="phead"><p class="kick">퀴즈</p><h1>효과 보고 카드 맞히기</h1><p class="lead2">한글판 공식 효과 문장에서 카드 이름만 가렸어요. 최근 대회에서 많이 쓰이는 카드 {len(_qc)}장 중 10문제가 나와요. 대회에서 상대 카드를 바로 알아보는 연습이 돼요.</p></header>
<section class="sec quiz" id="qz"><div class="qtop"><span id="qn">1 / 10</span><span id="qs">점수 0</span><span id="qb"></span></div><p class="qtxt" id="qt">불러오는 중…</p><div class="qopts" id="qo"></div><p id="qr" class="qres"></p><div class="acts"><button class="btn" id="qnext" type="button" hidden>다음 문제</button><button class="btn ghost" id="qre" type="button" hidden>다시 하기</button></div></section>
<section class="sec"><h2>출제되는 카드 (대회 채용률 순)</h2><p class="mute">최근 대회 상위권 덱에서 많이 쓰인 카드부터 출제돼요. 카드를 누르면 전체 효과와 시세를 볼 수 있어요.</p><ul class="grid2">{_sample}</ul><p><a href="/meta/">대회 채용률 전체 순위 →</a></p></section>
<script>
(function(){{var Q=[],L=[],i=0,sc=0,cur=null,best=0;try{{best=+localStorage.getItem('yp-quiz-best')||0}}catch(e){{}}
var $=function(x){{return document.getElementById(x)}};function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]}})}}
function sh(a){{for(var k=a.length-1;k>0;k--){{var j=Math.floor(Math.random()*(k+1)),t=a[k];a[k]=a[j];a[j]=t}}return a}}
function start(){{L=sh(Q.slice()).slice(0,10);i=0;sc=0;$('qre').hidden=true;show()}}
function show(){{cur=L[i];$('qn').textContent=(i+1)+' / 10';$('qs').textContent='점수 '+sc;$('qb').textContent=best?'최고 '+best:'';$('qt').textContent=cur[3];$('qr').innerHTML='';$('qnext').hidden=true;
 var same=Q.filter(function(x){{return x[2]===cur[2]&&x[0]!==cur[0]}});var opts=sh(sh(same).slice(0,3).concat([cur]));
 $('qo').innerHTML=opts.map(function(o){{return '<button type="button" data-id="'+o[0]+'">'+esc(o[1])+'</button>'}}).join('')}}
$('qo').addEventListener('click',function(e){{var b=e.target.closest('button');if(!b||$('qnext').hidden===false)return;var ok=+b.dataset.id===cur[0];if(ok)sc++;
 [].forEach.call($('qo').children,function(x){{x.disabled=true;if(+x.dataset.id===cur[0])x.className='ok';else if(x===b)x.className='no'}});
 $('qr').innerHTML=(ok?'정답! ':'아쉬워요. 정답은 ')+'<a href="/card/'+cur[0]+'/">'+esc(cur[1])+'</a>'+(ok?' — 효과·시세 보기':'');$('qs').textContent='점수 '+sc;
 if(i<9){{$('qnext').hidden=false}}else{{if(sc>best){{best=sc;try{{localStorage.setItem('yp-quiz-best',best)}}catch(e){{}}}}$('qt').textContent='끝! 10문제 중 '+sc+'개 맞혔어요.'+(sc>=8?' 대회 고수네요.':sc>=5?' 꽤 잘 아시네요.':' 카드 페이지에서 효과를 한 번 훑어보세요.');$('qre').hidden=false;$('qb').textContent='최고 '+best}}}});
$('qnext').addEventListener('click',function(){{i++;show()}});$('qre').addEventListener('click',start);
fetch('/quiz.json').then(function(r){{return r.json()}}).then(function(d){{Q=d;start()}}).catch(function(){{$('qt').textContent='퀴즈를 불러오지 못했어요. 새로고침해 주세요.'}});}})();
</script>""", crumbs=[('홈','/'),('카드 퀴즈','/quiz/')]))

# ---------- /deck-recommend/ 덱 추천 ----------
if RECIPES:
    def _sc(r): ko, sl, n, no, w, best, pr = r; return no * 2 + (n - no) + REC_X[sl]['wo'] * 4 + (w - REC_X[sl]['wo']) * 2
    _R = sorted(RECIPES, key=lambda r: -_sc(r))
    _top = [r for r in _R if r[3] >= 2][:8]
    def _krt(sl):
        x = REC_X[sl]; v = x['kr']
        return ('<b>전부 한판 있음</b>' if v >= 0.999 else f'{v*100:.0f}% <small>(한판 미발매: {e(", ".join(x["nokr"][:3]))}{" 외" if len(x["nokr"]) > 3 else ""})</small>')
    def _rrow(r):
        ko, sl, n, no, w, best, pr = r
        return f'<tr><td><a href="/recipe/{sl}/"><b>{e(ko)}</b></a></td><td>{no}개 <small>/ 전체 {n}</small></td><td>{e(best)}{f" · 우승 {w}" if w else ""}</td><td>{f"약 {pr:,}원" if pr else "-"}</td><td>{_krt(sl)}</td></tr>'
    _TH = '<table class="tb"><thead><tr><th>덱</th><th>OCG 입상</th><th>최고 성적</th><th>핵심 카드 값</th><th>한판으로 구하기</th></tr></thead><tbody>'
    _cheap = sorted([r for r in _R if r[6] and r[3] >= 1 and REC_X[r[1]]['kr'] >= 0.8], key=lambda r: r[6])[:6]
    _krok = [r for r in _R if REC_X[r[1]]['kr'] >= 0.999 and r[3] >= 1][:6]
    def _pick(r, why):
        ko, sl, n, no, w, best, pr = r; x = REC_X[sl]
        return f'<li><a href="/recipe/{sl}/"><b>{e(ko)}</b></a> — {why} 핵심 카드는 {e(", ".join(x["key"]) or "-")}. 표준 메인 {x["tot"]}장 기준 핵심 카드 값 {f"약 {pr:,}원" if pr else "정보 없음"}.</li>'
    def _dd(L, skip=()):
        out, seen = [], set(tuple(REC_X[r[1]]['key']) for r in skip)
        for r in L:
            kk = tuple(REC_X[r[1]]['key'])
            if kk in seen or r in skip: continue
            seen.add(kk); out.append(r)
        return out
    _top = _dd(_top); _cheap = _dd(_cheap, _top[:3]); _krok = _dd(_krok, _top[:3] + _cheap[:3])
    _b1 = ''.join(_pick(r, f'OCG 대회 입상 {r[3]}번{f", 우승 {REC_X[r[1]]["wo"]}번" if REC_X[r[1]]["wo"] else ""}.') for r in _top[:3])
    _b2 = ''.join(_pick(r, f'OCG 입상 {r[3]}번인데 핵심 카드 값이 상대적으로 낮아요.') for r in _cheap[:3])
    _b3 = ''.join(_pick(r, '핵심 카드가 전부 한글판으로 나와 있어서 한판으로 바로 맞출 수 있어요.') for r in _krok[:3])
    _faqs = [('입문자는 어떤 덱으로 시작하면 좋나요?', '대회에서 실제로 입상한 덱 중 핵심 카드 값이 낮고 한글판으로 다 구할 수 있는 덱이 좋아요. 위 「적은 돈으로 시작」과 「한판으로 바로 만들기」 목록을 먼저 보세요. 규칙이 처음이면 <a href="/guide/beginner/">입문 가이드</a>와 <a href="/guide/summon/">소환 방법 정리</a>를 같이 보세요.'),
             ('덱 가격은 어떻게 계산했나요?', '대회 상위 덱에서 절반 이상이 넣은 카드(표준 메인·엑스트라)만 모아, 카드마다 해외 시세(TCGplayer·Cardmarket 중 낮은 값, 원화 환산)에 매수를 곱해 더했어요. 한판 가격은 레어도와 매물 상태에 따라 더 비싸거나 쌀 수 있어요.'),
             ('「한판으로 구하기」가 100%가 아니면 못 쓰나요?', '한글판으로 아직 안 나온 카드가 있다는 뜻이에요. 한국 공식 대회에서는 한글판 카드만 쓸 수 있으니, 그 카드를 빼고 짜거나 한글판 발매를 기다려야 해요. 발매 예정은 <a href="/release/">발매 목록</a>과 <a href="/unreleased/">한판 미발매 카드</a>에서 확인하세요.'),
             ('가진 카드로 만들 수 있는 덱을 알 수 있나요?', '<a href="/#mycol">내 컬렉션</a>에 가진 카드를 담으면, 덱 레시피마다 이미 가진 비율과 모자란 카드 값을 계산해 줘요. 가입 없이 내 브라우저에만 저장돼요.')]
    _body = f"""<header class="phead"><p class="kick">덱 추천 · 대회 데이터</p><h1>유희왕 덱 추천 2026년 12월</h1><p class="lead2">「무슨 덱 하지?」를 감 대신 숫자로 골라 보세요. 최근 대회 상위권 덱 {META.get("total",0)}개({e(META.get("range",""))})로 만든 덱 레시피 {len(RECIPES)}종을 <b>대회 성적</b>, <b>핵심 카드 값</b>, <b>한글판으로 구할 수 있는지</b> 세 가지로 비교했어요.</p>
<div class="acts"><a class="btn" href="/#mycol">내 카드로 만들 수 있는 덱 보기</a><a class="btn ghost" href="/recipe/">덱 레시피 전체</a></div></header>
<section class="sec"><h2>대회에서 이기고 싶다면</h2><p>한국과 같은 금제를 쓰는 일본·아시아 OCG 대회 입상 횟수와 우승 횟수가 많은 순서예요.</p><ul>{_b1}</ul></section>
<section class="sec"><h2>적은 돈으로 시작하고 싶다면</h2><p>OCG 대회 입상 기록이 있고 핵심 카드 80% 이상이 한글판으로 나온 덱 중 핵심 카드 값이 낮은 순서예요.</p><ul>{_b2}</ul></section>
{f'<section class="sec"><h2>한판으로 바로 만들고 싶다면</h2><p>표준 레시피의 핵심 카드가 모두 한글판으로 나와 있는 덱이에요.</p><ul>{_b3}</ul></section>' if _b3 else ''}
<section class="sec"><h2>덱 {len(RECIPES)}종 한눈에 비교</h2><p class="mute">대회 성적 점수(OCG 입상·우승에 가중치) 순서. 덱 이름을 누르면 카드 리스트·매수·채용률이 나오고, 덱 빌더로 바로 가져갈 수 있어요.</p>{_TH}{''.join(_rrow(r) for r in _R)}</tbody></table></section>
<section class="sec"><h2>덱 고를 때 확인할 것</h2><ul><li><b>금제</b>: 1·4·7·10월에 바뀌어요. 핵심 카드가 제한되면 덱 힘이 크게 바뀌니 <a href="/ban/">현재 금제</a>를 먼저 보세요.</li><li><b>패트랩 값</b>: 하루 우라라·증식의 G 같은 패트랩은 어느 덱이든 들어가요. 한 번 사 두면 다른 덱으로 바꿔도 계속 써요. <a href="/guide/hand-traps/">패트랩 총정리</a></li><li><b>해외 대회 덱</b>: TCG는 금제와 카드풀이 달라서 OCG 입상 수를 더 믿는 게 좋아요.</li><li><b>첫 패 연습</b>: 덱을 사기 전에 <a href="/#deck">덱 빌더</a>에서 레시피를 가져와 「첫 패 뽑아보기」로 굴려 보세요.</li></ul></section>
<section class="sec"><h2>자주 묻는 질문</h2>{''.join(f'<h3 class="eh">{e(q)}</h3><p>{a}</p>' for q, a in _faqs)}</section>
<p class="mute">덱 리스트 출처: YGOPRODeck 대회 기록. 점수·덱 가격·한판 발매 여부는 이 사이트가 공식 카드 데이터와 매일 갱신되는 시세로 직접 계산했어요. 시세 {e(PRICES.get("d",""))} 기준.</p>"""
    _jl = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in _faqs]}
    write('/deck-recommend/', page('유희왕 덱 추천 2026년 12월 · 입문·가성비·대회용 덱 비교 (한판 발매 여부까지) | 유희왕 정보포털',
      f'유희왕 덱 추천: 최근 대회 상위 덱 {META.get("total",0)}개로 만든 레시피 {len(RECIPES)}종을 대회 성적·덱 가격·한글판 발매 여부로 비교. 입문자 가성비 덱, 대회용 티어덱, 한판으로 바로 만드는 덱.',
      '/deck-recommend/', _body, jsonld=_jl, crumbs=[('홈','/'),('덱 추천','/deck-recommend/')]))

# ---------- /structure-deck/ 스트럭처 덱 목록 ----------
_SDC = sorted([p2 for p2 in packs if re.match(r'^(SD\d+|SR\d+)$', p2)], key=lambda x: (x[:2] != 'SD', -int(re.sub(r'\D', '', x))))
if _SDC:
    _pp2 = PRICES.get('p') or {}; _mc = META.get('cards', {}); _No = (META.get('n') or {}).get('o') or 1
    _rows = []; _best = []
    for code in _SDC:
        ids = list(dict.fromkeys(x[1] for x in packs[code] if x[1] in BYID))
        if not ids: continue
        thc = __import__('collections').Counter(ko for i2 in ids for ko, _ in THC.get(i2, []))
        th = thc.most_common(1)[0][0] if thc else ''
        thsl = next((sl2 for i2 in ids for ko, sl2 in THC.get(i2, []) if ko == th), '')
        used = sorted([(((_mc.get(str(i2)) or {}).get('o') or [0])[0], i2) for i2 in ids if (_mc.get(str(i2)) or {}).get('o')], reverse=True)
        val = sum((_pp2.get(str(i2)) or [0])[0] for i2 in ids)
        _rows.append((code, th, thsl, len(ids), used, val))
        if used: _best.append((sum(u for u, _ in used[:3]), code))
    def _srow(x):
        code, th, thsl, n2, used, val = x
        u = ', '.join(f'<a href="/card/{i2}/">{e(BYID[i2]["k"])}</a> <small>{u2/_No*100:.0f}%</small>' for u2, i2 in used[:3])
        return f'<tr><td><a href="/pack/{e(code)}/"><b>{e(code)}</b></a><br><small>{e(pname(code))}</small></td><td>{f"<a href=\"/theme/{thsl}/\">{e(th)}</a>" if thsl else e(th or "-")}</td><td>{n2}종</td><td>{u or "<span class=mute>-</span>"}</td><td>{f"약 {val:,}원" if val else "-"}</td></tr>'
    _bt = [c2 for _, c2 in sorted(_best, reverse=True)[:5]]
    _bodys = f"""<header class="phead"><p class="kick">상품 정보</p><h1>유희왕 스트럭처 덱 목록</h1><p class="lead2">한글판으로 나온 스트럭처 덱(SD)과 스트럭처 덱 R(SR) <b>{len(_rows)}종</b>을 한 표로 정리했어요. 덱마다 중심 카드군, 들어 있는 카드 수, <b>지금 대회에서도 쓰이는 카드</b>와 대회 채용률, 수록 카드의 해외 시세 합계를 같이 보여줘요.</p></header>
<section class="sec"><h2>스트럭처 덱이란</h2><p>스트럭처 덱은 한 카드군으로 바로 듀얼할 수 있게 40장 안팎을 묶은 완성 덱이에요. 부스터 팩처럼 랜덤이 아니라 들어 있는 카드가 정해져 있어서, 처음 시작하거나 특정 카드를 싸게 구할 때 좋아요. 같은 스트럭처 덱을 2~3개 사서 핵심 카드를 3장씩 맞추는 경우가 많아요.</p></section>
{f'<section class="sec"><h2>지금 대회 카드가 많이 든 스트럭처 덱</h2><p>수록 카드 중 최근 OCG 대회 상위 덱 채용률이 높은 카드가 많은 순서예요. 재판매 여부와 가격은 매장마다 달라요.</p><ol>' + ''.join(f'<li><a href="/pack/{c2}/">{e(c2)} {e(pname(c2))}</a></li>' for c2 in _bt) + '</ol></section>' if _bt else ''}
<section class="sec"><h2>스트럭처 덱 전체 ({len(_rows)}종)</h2><p class="mute">대회 카드 옆 숫자 = 최근 OCG 대회 상위 덱 중 그 카드를 넣은 비율. 시세 합계 = 수록 카드 1장씩의 해외 시세 합(원화 환산, {e(PRICES.get("d",""))}).</p><div class="tbw"><table class="tb"><thead><tr><th>상품</th><th>중심 카드군</th><th>카드 수</th><th>지금 대회에서 쓰는 카드</th><th>시세 합계</th></tr></thead><tbody>{''.join(_srow(x) for x in _rows)}</tbody></table></div></section>
<section class="sec"><h2>살 때 알아둘 것</h2><ul><li>상품 이름 옆 코드(예: SD48)는 카드 번호 앞자리와 같아요. 카드 번호 읽는 법은 <a href="/guide/card-number/">여기</a>.</li><li>오래된 스트럭처 덱은 재판매가 없으면 중고 가격이 올라가요. 핵심 카드만 필요하면 싱글 카드로 사는 게 더 쌀 때가 많아요. <a href="/guide/price/">시세 보는 법</a></li><li>스트럭처 덱만으로는 대회에서 이기기 어려워요. 같은 카드군의 <a href="/recipe/">대회 덱 레시피</a>를 보고 부족한 카드를 더하세요.</li></ul></section>
<p class="mute">수록 카드는 유희왕 공식 카드 데이터베이스의 한글판 카드 번호 기준이에요. 상품 이름은 공식 한글 이름이 확인되지 않은 경우 영문판 이름으로 적었어요.</p>"""
    write('/structure-deck/', page(f'유희왕 스트럭처 덱 목록·추천 (한글판 SD·SR {len(_rows)}종) · 대회에서 쓰는 카드와 가격 | 유희왕 정보포털',
      f'유희왕 한글판 스트럭처 덱(SD)·스트럭처 덱 R(SR) {len(_rows)}종 목록. 덱마다 중심 카드군, 수록 카드 수, 지금 대회에서도 쓰이는 카드와 채용률, 수록 카드 시세 합계를 한 표로 정리.',
      '/structure-deck/', _bodys, crumbs=[('홈','/'),('스트럭처 덱','/structure-deck/')]))

# ---------- 도구 안내 페이지 (검색용 랜딩) ----------
import math as _m
def _hp(N, k, h): return (1 - _m.comb(N - k, h) / _m.comb(N, h)) * 100
def _tool(path, title, desc, h1, kick, lead, cta, secs, faqs, extra=''):
    b = f'<header class="phead"><p class="kick">{e(kick)}</p><h1>{e(h1)}</h1><p class="lead2">{lead}</p><div class="acts">{cta}</div></header>{extra}'
    b += ''.join(f'<section class="sec"><h2>{e(t)}</h2>{x}</section>' for t, x in secs)
    b += '<section class="sec"><h2>자주 묻는 질문</h2>' + ''.join(f'<h3 class="eh">{e(q)}</h3><p>{a}</p>' for q, a in faqs) + '</section>'
    jl = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in faqs]}
    write(path, page(title, desc, path, b, jsonld=jl, crumbs=[('홈', '/'), (h1, path)]))
_NC = len(cards)
_tool('/deck-builder/', '유희왕 덱 빌더 · 덱 시뮬레이터 (가입 없이 무료, 금제 자동 확인·첫 패 뽑기) | 유희왕 정보포털',
  f'유희왕 덱 빌더: 카드 {_NC:,}장 한글판 이름·초성으로 검색해 덱을 짜고, 금제 위반 자동 확인, 첫 패 뽑아보기, 덱 가격 계산, 덱 리스트 붙여넣기·.ydk 가져오기/내보내기까지. 가입 없이 무료.',
  '유희왕 덱 빌더', '도구 · 무료', f'한글판 카드 {_NC:,}장으로 덱을 짜고 바로 굴려 보는 웹 덱 빌더예요. 설치나 가입 없이 휴대폰·PC 브라우저에서 쓸 수 있고, 만든 덱은 내 브라우저에 자동 저장돼요.',
  '<a class="btn" href="/#deck">덱 빌더 열기</a><a class="btn ghost" href="/recipe/">대회 덱 레시피 불러오기</a>',
  [('할 수 있는 것', '<ul><li><b>카드 찾기</b>: 한글 이름, 초성(「ㅎㄹㅇㄹㄹ」), 일본어·영어 이름, 카드 번호로 검색</li><li><b>금제 자동 확인</b>: 금지·제한·준제한 장수를 넘기면 바로 표시(OCG 최신 금제)</li><li><b>첫 패 뽑아보기</b>: 선공 5장·후공 6장을 실제로 섞어서 뽑고, 1장씩 더 뽑기</li><li><b>덱 가격</b>: 매일 갱신되는 시세로 덱 전체 가격 계산</li><li><b>가져오기·내보내기</b>: 다른 곳에서 복사한 덱 리스트 붙여넣기, .ydk 파일 가져오기·내보내기 (<a href="/ydk/">방법</a>)</li><li><b>덱 공유</b>: 덱 게시판에 올리거나 링크·이미지로 공유</li></ul>'),
   ('대회 덱으로 시작하기', f'<p>빈 덱에서 시작하기 어렵다면 <a href="/recipe/">덱 레시피 {len(RECIPES)}종</a> 중 하나를 열고 「이 레시피 덱 빌더로 가져오기」를 누르세요. 대회 상위 덱의 표준 리스트가 그대로 들어와요. 어떤 덱을 할지 모르겠다면 <a href="/deck-recommend/">덱 추천</a>을 먼저 보세요.</p>'),
   ('덱 짜는 순서', '<ol><li>메인 카드군의 핵심 카드를 3장씩 넣어요.</li><li>패트랩(하루 우라라·증식의 G 등)과 범용 마법·함정을 넣어요. <a href="/guide/hand-traps/">패트랩 총정리</a></li><li>40장에 맞추고 「첫 패 뽑아보기」를 10번쯤 눌러 손에 잘 잡히는지 봐요. <a href="/hand-calculator/">확률 계산기</a></li><li>엑스트라 덱 15장과 사이드 덱 15장을 채워요. <a href="/guide/side-deck/">사이드 덱 추천</a></li></ol>')],
  [('저장은 어디에 되나요?', '내 브라우저(로컬 저장소)에 자동으로 저장돼요. 다른 기기로 옮기려면 「.ydk 내보내기」나 덱 리스트 복사를 쓰세요.'),
   ('휴대폰에서도 되나요?', '네. 휴대폰 브라우저에서 그대로 쓸 수 있고, 「앱 설치」를 누르면 홈 화면에 아이콘으로 추가돼요.'),
   ('마스터 듀얼 금제도 확인되나요?', '아니요. 이 덱 빌더는 한국·일본 실물 카드(OCG) 금제 기준이에요.')])
_HCX = '''<section class="sec calc"><h2>계산하기</h2><div class="cform"><label>덱 장수 <input id="hc-n" type="number" min="20" max="60" value="40"></label><label>넣은 장수 <input id="hc-k" type="number" min="1" max="60" value="3"></label><label>뽑는 장수 <select id="hc-h"><option value="5">선공 5장</option><option value="6">후공 6장</option></select></label><label>최소 몇 장 <input id="hc-m" type="number" min="1" max="6" value="1"></label></div><p class="cres" id="hc-r"></p></section>
<script>(function(){function C(n,k){if(k<0||k>n)return 0;var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return r}
function go(){var n=+document.getElementById('hc-n').value,k=+document.getElementById('hc-k').value,h=+document.getElementById('hc-h').value,m=+document.getElementById('hc-m').value,o=document.getElementById('hc-r');
if(!(n>=h&&k>=0&&k<=n&&m>=1)){o.textContent='값을 확인해 주세요.';return}var p=0;for(var x=m;x<=Math.min(k,h);x++)p+=C(k,x)*C(n-k,h-x)/C(n,h);
o.innerHTML='첫 패 '+h+'장에 <b>'+m+'장 이상</b> 올 확률: <b class="big">'+(p*100).toFixed(1)+'%</b> <small>(한 장도 안 올 확률 '+((C(n-k,h)/C(n,h))*100).toFixed(1)+'%)</small>'}
['hc-n','hc-k','hc-h','hc-m'].forEach(function(i){document.getElementById(i).addEventListener('input',go)});go()})();</script>'''
_tool('/hand-calculator/', '유희왕 첫 패 확률 계산기 · 패트랩·핵심 카드가 첫 패에 올 확률 | 유희왕 정보포털',
  '유희왕 확률 계산기: 덱 장수, 넣은 장수, 선공 5장·후공 6장을 넣으면 첫 패에 1장 이상(또는 원하는 장수 이상) 올 확률을 바로 계산. 패트랩 몇 장 넣을지, 40장과 41장 차이 비교.',
  '유희왕 첫 패 확률 계산기', '도구 · 계산기', '덱에 넣은 카드가 첫 패에 올 확률을 바로 계산해요. 패트랩을 몇 장 넣을지, 핵심 카드를 3장 넣으면 얼마나 잡히는지 숫자로 확인하세요.',
  '<a class="btn ghost" href="/#deck">덱 빌더에서 직접 뽑아보기</a><a class="btn ghost" href="/guide/probability/">확률 계산 원리</a>',
  [('표로 보기: 40장 덱, 1장 이상 올 확률', '<table class="tb"><thead><tr><th>넣은 장수</th><th>선공 5장</th><th>후공 6장</th></tr></thead><tbody>' + ''.join(f'<tr><td>{k}장</td><td>{_hp(40,k,5):.1f}%</td><td>{_hp(40,k,6):.1f}%</td></tr>' for k in (1, 2, 3, 6, 9, 12, 15)) + '</tbody></table><p class="mute">6·9·12·15장은 같은 역할 카드(예: 여러 종류의 패트랩)를 합친 경우예요.</p>'),
   ('계산 방법', '<p>덱에서 카드를 뽑는 건 되돌려 넣지 않는 뽑기라서 <b>초기하분포</b>로 계산해요. 「1장 이상 올 확률」은 1에서 「한 장도 안 올 확률」을 빼면 돼요. 자세한 설명은 <a href="/guide/probability/">첫 패 확률로 덱 장수 정하기</a>에 있어요.</p>')],
  [('패트랩은 몇 장 넣어야 하나요?', f'40장 덱에서 패트랩을 9장 넣으면 선공 첫 패에 1장 이상 올 확률이 약 {_hp(40,9,5):.0f}%, 12장이면 약 {_hp(40,12,5):.0f}%예요. 대회 덱이 실제로 넣는 장수는 <a href="/guide/hand-traps/">패트랩 총정리</a>에서 볼 수 있어요.'),
   ('40장과 41장은 얼마나 차이 나나요?', f'3장 넣은 카드 기준으로 선공 5장에 올 확률이 40장 {_hp(40,3,5):.1f}%, 41장 {_hp(41,3,5):.1f}%예요. 그래서 대회 덱 절반 이상이 40장이에요(<a href="/guide/deck-size/">덱 장수 통계</a>).')],
  extra=_HCX)
_tool('/ydk/', '유희왕 ydk 파일 만들기·변환 · 덱 리스트 ↔ .ydk 가져오기/내보내기 (무료) | 유희왕 정보포털',
  '유희왕 .ydk 파일 변환: 한글 덱 리스트(「3 하루 우라라」)를 .ydk 파일로 내보내거나, .ydk 파일·카드 번호 목록을 한글 카드 이름 덱으로 불러오기. 가입 없이 브라우저에서 무료.',
  '유희왕 .ydk 변환', '도구 · 무료', '.ydk는 덱을 카드 번호(패스워드)로 저장하는 덱 파일 형식이에요. 이 사이트 덱 빌더에서 한글 덱 리스트와 .ydk를 서로 바꿀 수 있어요.',
  '<a class="btn" href="/#deck">덱 빌더에서 변환하기</a>',
  [('한글 덱 리스트 → .ydk', '<ol><li><a href="/#deck">덱 빌더</a>를 열어요.</li><li>「덱 가져오기」 칸에 덱 리스트를 붙여넣어요. 「3 하루 우라라」, 「증식의 G x3」, 「니비루 2장」처럼 장수가 앞이나 뒤에 있어도 되고, 「메인 덱 / 엑스트라 덱 / 사이드 덱」 줄로 나눠도 돼요.</li><li>「가져오기」를 누른 뒤 「.ydk 내보내기」를 누르면 파일이 저장돼요.</li></ol>'),
   ('.ydk → 한글 덱', '<ol><li>덱 빌더의 「.ydk 파일 열기」로 파일을 고르거나, 파일 내용(#main, #extra, !side와 숫자 줄)을 그대로 붙여넣어요.</li><li>카드 번호가 한글 카드 이름으로 바뀌어 덱에 들어가요. 다른 일러스트 버전 번호도 같은 카드로 알아봐요.</li><li>「덱 리스트 복사」로 한글 리스트를 카톡·카페에 붙여넣을 수 있어요.</li></ol>'),
   ('.ydk 파일 생김새', '<pre>#main\n14558127\n14558127\n23434538\n#extra\n!side\n</pre><p>한 줄에 카드 1장이고, 같은 카드를 3장 넣으면 같은 번호가 3줄이에요. 숫자는 카드 왼쪽 아래에 인쇄된 8자리 패스워드예요.</p>')],
  [('이름을 못 찾는 카드가 있어요.', '줄임말이나 오타가 있으면 못 찾을 수 있어요. 결과 칸에 못 찾은 이름이 표시되니, 카드 검색에서 정확한 한글판 이름을 확인해 고쳐 주세요. 한글판에 아직 없는 카드는 일본어 이름으로 찾을 수 있어요.'),
   ('가져오면 지금 덱이 지워지나요?', '가져오기 전 덱은 자동으로 백업되고, 「되돌리기」로 바로 돌아갈 수 있어요.')])
_tool('/deck-price/', '유희왕 덱 가격 계산 · 내 덱 시세 합계와 대회 덱 가격 비교 | 유희왕 정보포털',
  '유희왕 덱 가격 계산: 덱 빌더에 카드를 담으면 매일 갱신되는 시세로 덱 전체 가격을 자동 계산. 대회 덱 레시피 가격 비교, 가진 카드로 모자란 카드 값 계산.',
  '유희왕 덱 가격 계산', '도구 · 시세', '덱을 사기 전에 얼마가 드는지 먼저 계산해 보세요. 카드마다 매일 갱신되는 시세로 덱 전체 가격을 더해 줘요.',
  '<a class="btn" href="/#deck">덱 빌더에서 계산하기</a><a class="btn ghost" href="/#mycol">내 카드로 모자란 값 계산</a>',
  [('대회 덱 가격 (핵심 카드 기준)', '<table class="tb"><thead><tr><th>덱</th><th>핵심 카드 값</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="/recipe/{r[1]}/">{e(r[0])}</a></td><td>{f"약 {r[6]:,}원" if r[6] else "-"}</td></tr>' for r in sorted(RECIPES, key=lambda r: r[6] or 9e9)) + '</tbody></table><p class="mute">대회 상위 덱 절반 이상이 넣은 카드만 더한 값이에요. 해외 시세 원화 환산, ' + e(PRICES.get('d', '')) + ' 기준.</p>'),
   ('가격 계산 기준', '<ul><li><b>국내 시세</b>가 조사된 카드는 국내(한판) 시세로, 없는 카드는 <b>해외 시세</b>(TCGplayer·Cardmarket 중 낮은 값, 원화 환산)로 계산해요.</li><li>레어도에 따라 같은 카드도 가격 차이가 커요. <a href="/guide/rarity/">레어도 정리</a></li><li>실제 거래가는 <a href="/#trade">카드 거래</a> 게시판과 번개장터에서 확인하세요. <a href="/guide/price/">시세 보는 법</a></li></ul>')],
  [('가진 카드는 빼고 계산할 수 있나요?', '<a href="/#mycol">내 컬렉션</a>에 가진 카드를 담으면, 덱 레시피마다 이미 가진 비율과 더 사야 하는 카드 값만 따로 보여줘요.'),
   ('시세는 얼마나 자주 바뀌나요?', '해외 시세는 매일 새벽 자동으로 갱신돼요. 카드 페이지에서 어제 대비 변동도 볼 수 있어요.')])

# ---------- /life-calculator/ 듀얼 라이프 계산기 ----------
_LPX = '''<section class="lpc" id="lpc" aria-label="라이프 포인트 계산기">
<div class="lpw" id="lpwin" hidden></div>
<div class="lpps">
<div class="lpp sel" id="lpp0" data-p="0"><input class="lpn" maxlength="10" aria-label="위쪽 플레이어 이름"><div class="lpv" id="lpv0">8000</div><div class="lpd" id="lpd0"></div></div>
<div class="lpp" id="lpp1" data-p="1"><input class="lpn" maxlength="10" aria-label="아래쪽 플레이어 이름"><div class="lpv" id="lpv1">8000</div><div class="lpd" id="lpd1"></div></div>
</div>
<div class="lpbar"><span class="lpt">턴 <button type="button" id="lptm" aria-label="턴 하나 줄이기">−</button><b id="lpturn">1</b><button type="button" id="lptp" aria-label="다음 턴">＋</button></span><button type="button" id="lpcoin">🪙 동전</button><button type="button" id="lpdice">🎲 주사위</button><button type="button" id="lptimer">⏱ <span id="lptime">40:00</span></button></div>
<p class="lpmsg" id="lpmsg" aria-live="polite"></p>
<div class="lpk">
<div class="lpin"><span id="lptgt">위쪽에게</span><b id="lpamt">0</b></div>
<div class="lpkeys">''' + ''.join(f'<button type="button" data-k="{k}">{k}</button>' for k in ['7','8','9','4','5','6','1','2','3','0','00','000']) + '''<button type="button" data-k="C">C</button><button type="button" data-k="B" aria-label="한 글자 지우기">⌫</button></div>
<div class="lpacts"><button type="button" class="lpminus" data-op="-">− 데미지</button><button type="button" class="lpplus" data-op="+">＋ 회복</button><button type="button" data-op="half">½ 절반</button><button type="button" id="lpundo">↶ 되돌리기</button><button type="button" id="lpnew">새 듀얼</button></div>
</div>
<div class="lpopt"><label><input type="checkbox" id="lpflip"> 마주 보고 쓰기 (위쪽 숫자 뒤집기)</label><label>시작 LP <select id="lpstart"><option>8000</option><option>4000</option><option>16000</option></select></label><label>타이머 <select id="lptmin"><option value="40">40분</option><option value="45">45분</option><option value="50">50분</option><option value="30">30분</option></select></label></div>
<p class="lprec" id="lprec"></p><details class="lplogw"><summary>기록 보기</summary><ol id="lplog"></ol></details>
</section>
<script>(function(){var K='yp-lp',S;try{S=JSON.parse(localStorage.getItem(K))}catch(e){}
if(!S||!S.lp)S={lp:[8000,8000],nm:['플레이어 1','플레이어 2'],st:8000,turn:1,log:[],hist:[],flip:false,tmin:40,tend:0,tleft:2400};
var tgt=1,amt='',newArm=0,anim=[0,0];function g(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function save(){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}}
function msg(t){g('lpmsg').textContent=t}
function setLP(i,v,from){var el=g('lpv'+i);if(from==null||from===v){el.textContent=v;return}var t0=performance.now(),id=++anim[i];(function f(t){if(id!==anim[i])return;var k=Math.min(1,(t-t0)/420);el.textContent=Math.round(from+(v-from)*k);if(k<1)requestAnimationFrame(f)})(t0)}
function render(skip){[0,1].forEach(function(i){var p=g('lpp'+i);if(skip!==i)setLP(i,S.lp[i]);p.classList.toggle('dead',S.lp[i]<=0);p.classList.toggle('sel',tgt===i);p.querySelector('.lpn').value=S.nm[i]});
g('lpp0').classList.toggle('flip',!!S.flip);g('lpc').classList.toggle('fl',!!S.flip);g('lpflip').checked=!!S.flip;g('lpstart').value=String(S.st);g('lptmin').value=String(S.tmin||40);
g('lptgt').textContent=S.nm[tgt]+'에게';g('lpamt').textContent=amt?Number(amt).toLocaleString('ko-KR'):'0';g('lpturn').textContent=S.turn;
g('lplog').innerHTML=S.log.slice(-60).reverse().map(function(x){return '<li>'+esc(x)+'</li>'}).join('');
var rk=S.nm[0]+' vs '+S.nm[1],rr=(S.rec||{})[rk];g('lprec').textContent=rr?('전적 · '+S.nm[0]+' '+rr[0]+'승 : '+rr[1]+'승 '+S.nm[1]+' (이 기기, 이름 기준)'):'';var w=S.lp[0]<=0?1:(S.lp[1]<=0?0:-1);g('lpwin').hidden=w<0;if(w>=0)g('lpwin').textContent='🏆 '+S.nm[w]+' 승리! (턴 '+S.turn+')'}
function push(){S.hist.push(JSON.stringify({lp:S.lp,turn:S.turn,log:S.log}));if(S.hist.length>80)S.hist.shift()}
function delta(i,d){var el=g('lpd'+i);el.textContent=(d>0?'+':'')+d.toLocaleString('ko-KR');el.className='lpd on '+(d<0?'dn':'up');clearTimeout(el._t);el._t=setTimeout(function(){el.className='lpd'},1600)}
function act(op){var v=parseInt(amt||'0',10),old=S.lp[tgt],nv=old;
if(op==='half')nv=Math.ceil(old/2);else{if(!v){msg('먼저 숫자를 눌러 주세요.');return}nv=op==='-'?Math.max(0,old-v):old+v}
if(nv===old){amt='';render();return}push();S.lp=S.lp.slice();S.lp[tgt]=nv;
S.log=S.log.concat(['턴'+S.turn+' · '+S.nm[tgt]+' '+(op==='half'?'절반':(op==='-'?'−':'+')+v.toLocaleString('ko-KR'))+' → '+nv.toLocaleString('ko-KR')]);
amt='';delta(tgt,nv-old);render(tgt);setLP(tgt,nv,old);save();msg('');if(navigator.vibrate)navigator.vibrate(op==='-'?30:15)}
document.querySelectorAll('.lpp').forEach(function(p){p.addEventListener('click',function(e){if(e.target.classList.contains('lpn'))return;tgt=+p.dataset.p;render()});
p.querySelector('.lpn').addEventListener('input',function(e){S.nm[+p.dataset.p]=e.target.value||('플레이어 '+(+p.dataset.p+1));save();g('lptgt').textContent=S.nm[tgt]+'에게'})});
document.querySelector('.lpkeys').addEventListener('click',function(e){var b=e.target.closest('[data-k]');if(!b)return;var k=b.dataset.k;
if(k==='C')amt='';else if(k==='B')amt=amt.slice(0,-1);else if((amt+k).length<=6)amt=(amt+k).replace(/^0+/,'');render()});
document.querySelector('.lpacts').addEventListener('click',function(e){var b=e.target.closest('[data-op]');if(b)act(b.dataset.op)});
g('lpundo').addEventListener('click',function(){var h=S.hist.pop();if(!h){msg('되돌릴 기록이 없어요.');return}var o=JSON.parse(h);S.lp=o.lp;S.turn=o.turn;S.log=o.log;save();render();msg('한 단계 되돌렸어요.')});
g('lpnew').addEventListener('click',function(){var b=this;if(Date.now()-newArm>3000){newArm=Date.now();b.textContent='한 번 더 누르면 시작';setTimeout(function(){b.textContent='새 듀얼'},3000);return}
var w0=S.lp[0]<=0?1:(S.lp[1]<=0?0:-1);if(w0>=0){S.rec=S.rec||{};var kk=S.nm[0]+' vs '+S.nm[1];var r=S.rec[kk]||[0,0];r[w0]++;S.rec[kk]=r}push();S.lp=[S.st,S.st];S.turn=1;S.log=S.log.concat(['── 새 듀얼 (LP '+S.st+') ──']);S.tend=0;S.tleft=(S.tmin||40)*60;amt='';b.textContent='새 듀얼';newArm=0;save();render();tick();msg('새 듀얼을 시작했어요. 행운을 빌어요!')});
g('lptp').addEventListener('click',function(){push();S.turn++;S.log=S.log.concat(['── 턴 '+S.turn+' ──']);save();render()});
g('lptm').addEventListener('click',function(){if(S.turn>1){push();S.turn--;save();render()}});
g('lpcoin').addEventListener('click',function(){var r=Math.random()<.5?'앞면':'뒷면';S.log=S.log.concat(['동전: '+r]);save();render();msg('🪙 동전 결과: '+r)});
g('lpdice').addEventListener('click',function(){var r=1+Math.floor(Math.random()*6);S.log=S.log.concat(['주사위: '+r]);save();render();msg('🎲 주사위 결과: '+r)});
g('lpflip').addEventListener('change',function(e){S.flip=e.target.checked;save();render()});
g('lpstart').addEventListener('change',function(e){S.st=+e.target.value;save();msg('다음 「새 듀얼」부터 시작 LP '+S.st+'로 해요.')});
g('lptmin').addEventListener('change',function(e){S.tmin=+e.target.value;if(!S.tend){S.tleft=S.tmin*60}save();tick()});
function fmt(s){s=Math.max(0,Math.round(s));return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')}
function tick(){var left=S.tend?(S.tend-Date.now())/1000:S.tleft;if(left==null||isNaN(left))left=(S.tmin||40)*60;g('lptime').textContent=fmt(left);g('lptimer').classList.toggle('run',!!S.tend);g('lptimer').classList.toggle('over',left<=0);
if(S.tend&&left<=0){S.tleft=0;S.tend=0;save();msg('⏱ 시간이 다 됐어요!');if(navigator.vibrate)navigator.vibrate([200,100,200])}}
g('lptimer').addEventListener('click',function(){if(S.tend){S.tleft=(S.tend-Date.now())/1000;S.tend=0;msg('타이머를 멈췄어요.')}else{if(!(S.tleft>0))S.tleft=(S.tmin||40)*60;S.tend=Date.now()+S.tleft*1000;msg('타이머 시작! 멈추려면 한 번 더 누르세요.')}save();tick()});
setInterval(tick,500);
document.addEventListener('keydown',function(e){if(e.target.tagName==='INPUT'||e.target.tagName==='SELECT')return;if(/^[0-9]$/.test(e.key)){if((amt+e.key).length<=6)amt=(amt+e.key).replace(/^0+/,'');render()}else if(e.key==='Backspace'){amt=amt.slice(0,-1);render()}else if(e.key==='Enter'||e.key==='-'){act('-')}else if(e.key==='+'){act('+')}else if(e.key==='Tab'){e.preventDefault();tgt=1-tgt;render()}});
var wl=null;function lock(){try{if('wakeLock' in navigator&&document.visibilityState==='visible')navigator.wakeLock.request('screen').then(function(l){wl=l}).catch(function(){})}catch(e){}}
document.addEventListener('click',function once(){lock();document.removeEventListener('click',once)});document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')lock()});
render();tick()})();</script>'''
_tool('/life-calculator/', '유희왕 라이프 계산기 · LP 계산기 (설치 없이 무료, 마주 보기·타이머·동전·주사위) | 유희왕 정보포털',
  '유희왕 라이프 포인트(LP) 계산기: 8000에서 시작해 데미지·회복·절반을 버튼으로 계산하고, 되돌리기·턴 기록·동전·주사위·대회 타이머까지. 휴대폰 하나로 마주 보고 쓰는 모드, 화면 꺼짐 방지. 앱 설치 없이 무료.',
  '유희왕 라이프 계산기', '도구 · 실물 듀얼용', '실물 카드로 듀얼할 때 쓰는 LP 계산기예요. 플레이어를 누르고 숫자를 넣은 뒤 「− 데미지」나 「＋ 회복」을 누르면 돼요. 기록은 이 기기에 자동 저장돼서 새로고침해도 이어져요.',
  '',
  [('쓰는 법', '<ol><li>LP를 바꿀 플레이어 칸을 눌러요(빨간 테두리가 선택된 쪽).</li><li>숫자를 눌러요. 1800이면 <b>1 → 8 → 00</b>처럼 「00」「000」 버튼으로 빨리 넣을 수 있어요.</li><li><b>− 데미지</b>, <b>＋ 회복</b>, <b>½ 절반</b> 중 하나를 눌러요. 절반은 홀수일 때 올림으로 계산해요.</li><li>잘못 눌렀으면 <b>↶ 되돌리기</b>. 듀얼이 끝나면 <b>새 듀얼</b>을 두 번 눌러요.</li></ol><p>PC에서는 키보드도 돼요: 숫자 입력, Enter = 데미지, + = 회복, Tab = 플레이어 바꾸기.</p>'),
   ('휴대폰 하나로 둘이 쓰기', '<p>「마주 보고 쓰기」를 켜면 위쪽 플레이어 숫자가 180도 뒤집혀서, 휴대폰을 책상 가운데 두고 양쪽에서 읽을 수 있어요. 계산기를 쓰는 동안에는 화면이 꺼지지 않게 해 둬요(지원하는 브라우저).</p>'),
   ('홈 화면에 추가하면 앱처럼', '<p>휴대폰 브라우저 메뉴에서 「홈 화면에 추가」를 누르면 앱처럼 바로 열 수 있어요. 안드로이드 크롬은 사이트 아래의 「앱 설치」 버튼으로도 돼요.</p>'),
   ('듀얼할 때 같이 쓰면 좋은 것', '<ul><li><a href="/guide/turn-phase/">턴 진행 순서</a>: 어느 페이즈에 무엇을 할 수 있는지</li><li><a href="/guide/damage-step/">데미지 스텝 규칙</a>: 전투 데미지 계산 타이밍</li><li><a href="/guide/chain-rule/">체인 규칙</a>: 효과가 겹칠 때 처리 순서</li><li><a href="/#cards">카드 검색</a>: 상대 카드 효과를 바로 찾아보기</li></ul>')],
  [('유희왕 시작 LP는 얼마인가요?', '공식 규칙에서 서로 8000으로 시작해요. 이 계산기도 8000이 기본이고, 연습용으로 4000·16000도 고를 수 있어요.'),
   ('기록이 사라지지 않나요?', 'LP, 턴, 기록이 이 기기 브라우저에 자동 저장돼요. 새로고침하거나 다른 페이지에 갔다 와도 이어져요. 다른 기기와는 공유되지 않아요.'),
   ('대회 타이머는 몇 분인가요?', '대회마다 달라요. 40·45·50·30분 중 골라 쓰고, 정확한 시간은 대회 운영 안내를 따르세요.')],
  extra=_LPX)
# ---------- /new-cards-2026/ 2026년 한글판 신규 카드 ----------
_kcode_date = {}
for _d, _cat, _nm in (KPACKS or []):
    _cc = next((c2 for c2, n2 in PCODE_KO.items() if n2 == _nm), None)
    if _cc: _kcode_date.setdefault(_cc, (_d.replace('/', '.'), _cat, _nm))
_NC_ROWS = []
for _code, (_d, _cat, _nm) in sorted(_kcode_date.items(), key=lambda x: x[1][0], reverse=True):
    if not _d.startswith('2026') or _code not in packs: continue
    _ids = list(dict.fromkeys(x[1] for x in packs[_code] if x[1] in BYID))
    _new = []
    for _cid in _ids:
        _codes = {(k[0] if isinstance(k, (list, tuple)) else k).split('-')[0] for k in BYID[_cid].get('ks', [])}
        if all((cc in _kcode_date and _kcode_date[cc][0] >= _d) for cc in _codes): _new.append(_cid)
    if not _new: continue
    _thc = __import__('collections').Counter(ko for _cid in _new for ko, _ in THC.get(_cid, []))
    _ths = [(ko, n2, next((sl2 for _cid in _new for k3, sl2 in THC.get(_cid, []) if k3 == ko), '')) for ko, n2 in _thc.most_common(5) if n2 >= 3]
    _use = sorted([((META['cards'].get(str(_cid)) or {}).get('o') or [0])[0] for _cid in [0]] and [(((META['cards'].get(str(_cid)) or {}).get('o') or [0])[0], _cid) for _cid in _new], reverse=True)
    _use = [(u, c3) for u, c3 in _use if u / ((META.get('n') or {}).get('o') or 1) >= 0.03][:6]
    _pr = sorted([(int(((PRICES.get('p') or {}).get(str(_cid)) or [0])[0]), _cid) for _cid in _new], reverse=True)[:5]
    _NC_ROWS.append((_code, _d, _cat, _nm, len(_ids), _new, _ths, _use, _pr))
if _NC_ROWS:
    _No2 = (META.get('n') or {}).get('o') or 1
    def _ncsec(r):
        code, d, cat, nm, tot, new, ths, use, pr = r
        th = ', '.join((f'<a href="/theme/{sl}/">{e(ko)}</a>' if sl else e(ko)) + f' {n2}장' for ko, n2, sl in ths) or '여러 카드군'
        us = ''.join(f'<li><a href="/card/{c3}/">{e(BYID[c3]["k"])}</a> <small>OCG 대회 덱 {u / _No2 * 100:.0f}%</small></li>' for u, c3 in use)
        ps = ''.join(f'<li><a href="/card/{c3}/">{e(BYID[c3]["k"])}</a> <small>해외 약 {v:,}원</small></li>' for v, c3 in pr if v)
        return (f'<section class="sec" id="p{code}"><h2>{e(nm)} <small>{e(code)} · {d} · {e(cat)}</small></h2>'
                f'<p>수록 카드 {tot}종 중 <b>한글판으로 처음 나온 카드 {len(new)}종</b>. 많이 들어간 카드군: {th}. <a href="/pack/{code}/">전체 수록 카드 보기 →</a>'
                + (f' · <a href="/pack-sim/?p={code}">이 팩 까보기</a>' if code in PSIM_CODES else '') + '</p>'
                + (f'<h3 class="eh">대회에서 쓰이는 새 카드</h3><ul class="grid2">{us}</ul>' if us else '')
                + (f'<h3 class="eh">비싼 새 카드</h3><ul class="grid2">{ps}</ul>' if ps else '') + '</section>')
    _tot_new = sum(len(r[5]) for r in _NC_ROWS)
    _sum = '<table class="tb"><thead><tr><th>발매일</th><th>상품</th><th>새 카드</th><th>주요 카드군</th></tr></thead><tbody>' + ''.join(f'<tr><td>{r[1]}</td><td><a href="#p{r[0]}">{e(r[3])}</a></td><td>{len(r[5])}종</td><td>{e(", ".join(ko for ko, _, _ in r[6][:3]) or "-")}</td></tr>' for r in _NC_ROWS) + '</tbody></table>'
    _bnc = (f'<header class="phead"><p class="kick">발매 정보 · 2026년</p><h1>2026년 유희왕 한글판 신규 카드 총정리</h1><p class="lead2">2026년에 한국에서 나온 상품 {len(_NC_ROWS)}개에서 <b>한글판으로 처음 나온 카드 {_tot_new:,}종</b>을 상품별로 정리했어요. 어떤 카드군이 새로 들어왔는지, 그중 지금 대회에서 쓰이는 카드와 비싼 카드는 무엇인지 한 번에 볼 수 있어요.</p><div class="acts"><a class="btn" href="/release/">한글판 발매 목록</a><a class="btn ghost" href="/unreleased/">아직 한판에 없는 카드</a></div></header>'
            f'<section class="sec"><h2>상품별 요약</h2>{_sum}<p class="mute">「처음 나온 카드」는 그 상품보다 먼저 나온 한글판 상품에 수록 기록이 없는 카드예요. 같은 해에 다른 상품에도 들어간 카드는 먼저 나온 상품 쪽으로 셌어요.</p></section>'
            + ''.join(_ncsec(r) for r in _NC_ROWS)
            + f'<p class="mute">수록 정보는 유희왕 공식 카드 데이터베이스의 한글판 카드 번호 기준, 대회 채용률은 최근 대회 상위 덱 {META.get("total", 0)}개 기준, 시세는 {e(PRICES.get("d", ""))} 해외 시세(원화 환산)예요.</p>')
    write('/new-cards-2026/', page(f'유희왕 2026년 신규 카드·신규 테마 총정리 (한글판 {len(_NC_ROWS)}개 상품, 새 카드 {_tot_new:,}종) | 유희왕 정보포털',
      f'2026년 유희왕 한글판 신규 카드 총정리: {", ".join(r[3] for r in _NC_ROWS[:3])} 등 {len(_NC_ROWS)}개 상품에서 처음 나온 카드 {_tot_new:,}종. 상품별 새 카드군, 대회에서 쓰는 새 카드, 비싼 새 카드.',
      '/new-cards-2026/', _bnc, crumbs=[('홈', '/'), ('발매 목록', '/release/'), ('2026년 신규 카드', '/new-cards-2026/')]))

# ---------- /pack-sim/ 팩 개봉 시뮬레이터 ----------
_PSC = list(PSIM_CODES)
_PSD = []
_pxx = PRICES.get('p') or {}; _mcc = META.get('cards', {}); _Noo = (META.get('n') or {}).get('o') or 1
_kpd = {}
for _d, _cat, _nm in (KPACKS or []):
    _cc = next((c2 for c2, n2 in PCODE_KO.items() if n2 == _nm), None)
    if _cc: _kpd.setdefault(_cc, _d.replace('/', '.'))
for code in _PSC:
    L = packs.get(code) or []
    if not L: continue
    seen = set(); cl = []
    for num, cid, nm, rar in L:
        if cid in seen or cid not in BYID: continue
        seen.add(cid); segs = [x.strip() for x in (rar or '').split('/')]
        base = segs[0] if segs and segs[0] in ('노멀', '레어', '슈퍼', '울트라', '얼티미트') else '노멀'
        fl = ('s' if '시크릿' in segs else '') + ('p' if '프리즈매틱 시크릿' in segs else '')
        u = (_mcc.get(str(cid)) or {}).get('o')
        cl.append([cid, BYID[cid]['k'], base, fl, int((_pxx.get(str(cid)) or [0])[0]), round(u[0] / _Noo * 100) if u else 0])
    if sum(1 for x in cl if x[2] == '노멀') >= 20:
        _PSD.append({'c': code, 'n': pname(code), 'd': _kpd.get(code, ''), 'cards': cl})
if _PSD:
    json.dump({'d': PRICES.get('d', ''), 'packs': _PSD}, open(os.path.join(OUT, 'packsim.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    PACKSIM = {p['c'] for p in _PSD}
    _opts = ''.join(f'<option value="{p["c"]}">{e(p["n"])} ({p["c"]}{" · " + p["d"] if p["d"] else ""})</option>' for p in _PSD)
    _PSX = '''<section class="psim" id="psim"><div class="psctl"><select id="pssel" aria-label="팩 고르기">''' + _opts + '''</select><div class="row2"><button type="button" class="btn" data-open="1">1팩 까기</button><button type="button" class="btn ghost" data-open="10">10팩</button><button type="button" class="btn ghost" data-open="30">30팩</button></div></div>
<div class="pssum" id="pssum"></div><p class="pssh" id="pssh" hidden><button type="button" class="btn ghost" id="psshare">결과 자랑하기 (카톡·공유)</button></p><div class="psgrid" id="psgrid"><p class="mute">팩을 고르고 「1팩 까기」를 눌러 보세요.</p></div><p class="mute" id="pslife"></p></section>
<script>(function(){var D=null,cur=null,life={};try{life=JSON.parse(localStorage.getItem('yp-psim'))||{}}catch(e){}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function pick(a){return a[Math.floor(Math.random()*a.length)]}
var RC={'노멀':'r0','레어':'r1','슈퍼':'r2','울트라':'r3','얼티미트':'r4','시크릿':'r5','프리즈매틱 시크릿':'r6'};
function one(P){var N=P.cards.filter(function(c){return c[2]==='노멀'}),out=[];for(var i=0;i<4;i++)out.push([pick(N),'노멀']);
var S=P.cards.filter(function(c){return c[3].indexOf('s')>=0}),Q=P.cards.filter(function(c){return c[3].indexOf('p')>=0}),x=Math.random();
if(Q.length&&x<0.02)out.push([pick(Q),'프리즈매틱 시크릿']);else if(S.length&&x<0.09)out.push([pick(S),'시크릿']);
else{var W=[['레어',.60],['슈퍼',.22],['울트라',.14],['얼티미트',.04]].filter(function(w){return P.cards.some(function(c){return c[2]===w[0]})}),tot=W.reduce(function(a,w){return a+w[1]},0),y=Math.random()*tot,t=W[0][0];
for(var j=0;j<W.length;j++){if(y<W[j][1]){t=W[j][0];break}y-=W[j][1]}out.push([pick(P.cards.filter(function(c){return c[2]===t})),t])}return out}
function run(n){if(!D)return;var P=D.packs.find(function(p){return p.c===document.getElementById('pssel').value});if(!P)return;var all=[];for(var i=0;i<n;i++)all=all.concat(one(P));
var hits=all.filter(function(x){return x[1]!=='노멀'}),show=n===1?all:hits.slice().sort(function(a,b){return Object.keys(RC).indexOf(b[1])-Object.keys(RC).indexOf(a[1])||b[0][4]-a[0][4]});
var cnt={};all.forEach(function(x){cnt[x[1]]=(cnt[x[1]]||0)+1});var val=all.reduce(function(a,x){return a+x[0][4]},0),meta=all.filter(function(x){return x[0][5]>=10});
var best=all.slice().sort(function(a,b){return b[0][4]-a[0][4]})[0];
document.getElementById('pssum').innerHTML='<b>'+n+'팩 '+all.length+'장</b> · '+Object.keys(RC).filter(function(k){return cnt[k]}).map(function(k){return '<span class="rb '+RC[k]+'">'+k+' '+cnt[k]+'</span>'}).join(' ')+'<br>뽑은 카드 해외 시세 합계 약 <b>'+val.toLocaleString('ko-KR')+'원</b>'+(meta.length?' · 대회에서 쓰는 카드 <b>'+meta.length+'장</b>':'')+(best&&best[0][4]?' · 가장 비싼 카드 <a href="/card/'+best[0][0]+'/">'+esc(best[0][1])+'</a>':'');
document.getElementById('psgrid').innerHTML=(n>1?'<p class="mute">레어 이상만 모아서 보여줘요 ('+hits.length+'장).</p>':'')+'<div class="psc">'+show.map(function(x,i){var c=x[0];return '<a class="pcard '+RC[x[1]]+'" href="/card/'+c[0]+'/" style="animation-delay:'+Math.min(i,20)*60+'ms"><img src="/img/'+c[0]+'.jpg" alt="'+esc(c[1])+'" loading="lazy" onerror="this.style.visibility=\\'hidden\\'"><span class="rb '+RC[x[1]]+'">'+x[1]+'</span><b>'+esc(c[1])+'</b><small>'+(c[4]?'약 '+c[4].toLocaleString('ko-KR')+'원':'시세 없음')+(c[5]>=10?' · 대회 '+c[5]+'%':'')+'</small></a>'}).join('')+'</div>';
window.__psLast=n+'팩 깠더니 '+(best&&best[0][4]?'「'+best[0][1]+'」(약 '+best[0][4].toLocaleString('ko-KR')+'원)':'')+(hits.length?' 포함 레어 이상 '+hits.length+'장':'')+'! 뽑은 카드 합계 약 '+val.toLocaleString('ko-KR')+'원 · '+P.n;document.getElementById('pssh').hidden=false;
life.n=(life.n||0)+n;if(best&&(!life.b||best[0][4]>life.b[2]))life.b=[best[0][0],best[0][1],best[0][4]];try{localStorage.setItem('yp-psim',JSON.stringify(life))}catch(e){}lifeShow()}
function lifeShow(){document.getElementById('pslife').innerHTML=life.n?'지금까지 이 기기에서 깐 팩 '+life.n.toLocaleString('ko-KR')+'개'+(life.b?' · 최고 기록 <a href="/card/'+life.b[0]+'/">'+esc(life.b[1])+'</a> (약 '+Number(life.b[2]).toLocaleString('ko-KR')+'원)':''):''}
document.getElementById('psshare').addEventListener('click',function(){var t=(window.__psLast||'')+' — 유희왕 정보포털 팩 시뮬레이터',u=location.origin+'/pack-sim/?p='+document.getElementById('pssel').value;if(navigator.share){navigator.share({title:'유희왕 팩 개봉 결과',text:t,url:u}).catch(function(){})}else{(navigator.clipboard?navigator.clipboard.writeText(t+' '+u):Promise.reject()).then(function(){document.getElementById('psshare').textContent='복사했어요 ✓'}).catch(function(){prompt('복사해서 붙여 넣으세요',t+' '+u)})}});
document.querySelectorAll('[data-open]').forEach(function(b){b.addEventListener('click',function(){var n=+b.dataset.open;if(D)run(n);else fetch('/packsim.json').then(function(r){return r.json()}).then(function(j){D=j;run(n)})})});
try{var q=new URLSearchParams(location.search).get('p');if(q)document.getElementById('pssel').value=q}catch(e){}lifeShow()})();</script>'''
    _tool('/pack-sim/', '유희왕 팩 개봉 시뮬레이터 · 한글판 부스터 팩 까기 (비욘드 더 브레이브·카오스 오리진즈 등) | 유희왕 정보포털',
      f'유희왕 한글판 부스터 팩 개봉 시뮬레이터: {", ".join(p["n"] for p in _PSD[:3])} 등 {len(_PSD)}개 팩을 1팩·10팩·30팩씩 까 보고, 뽑은 카드의 레어도와 시세, 대회에서 쓰는 카드인지 확인. 무료, 가입 없이.',
      '유희왕 팩 개봉 시뮬레이터', '도구 · 재미용', f'한글판 정규 부스터 {len(_PSD)}종의 실제 수록 카드와 레어도로 팩을 까 봐요. 진짜 팩을 사기 전에 어떤 카드가 들어 있는지, 대회에서 쓰는 카드가 몇 장인지 감을 잡아 보세요.',
      '',
      [('이 시뮬레이터의 규칙', '<ul><li>1팩은 5장(노멀 4장 + 레어 이상 1장)으로 가정해요.</li><li>레어 이상 칸은 레어 60% · 슈퍼 22% · 울트라 14% · 얼티미트 4% 비율로 고르고, 시크릿 버전이 있는 카드는 7%, 프리즈매틱 시크릿 버전이 있는 카드는 2% 확률로 그 레어도가 나와요.</li><li><b>공식 봉입률은 공개되지 않아서 이 사이트가 정한 대략적인 값이에요.</b> 실제 팩 구성과 확률은 다를 수 있으니 재미로만 봐 주세요.</li><li>시세는 그 카드의 가장 싼 버전 해외 시세(원화 환산)예요. 레어도가 높은 버전은 실제로 훨씬 비쌀 수 있어요.</li></ul>'),
       ('수록 팩', '<ul>' + ''.join(f'<li><a href="/pack/{p["c"]}/">{e(p["n"])}</a> ({p["c"]}{", " + p["d"] + " 발매" if p["d"] else ""}) · 카드 {len(p["cards"])}종 · 대회에서 쓰는 카드 {sum(1 for x in p["cards"] if x[5] >= 10)}종</li>' for p in _PSD) + '</ul>'),
       ('팩을 살까, 싱글을 살까', '<p>원하는 카드가 정해져 있다면 보통 <b>싱글(한 장씩)</b>로 사는 게 싸요. 팩은 어떤 카드가 나올지 모르기 때문이에요. 필요한 카드 값은 <a href="/deck-price/">덱 가격 계산</a>과 카드 페이지 시세로 먼저 확인하세요. 팩은 즐기려고 까는 거라고 생각하면 마음이 편해요.</p>')],
      [('실제 팩 확률과 같나요?', '아니요. 코나미가 봉입률을 공개하지 않아서 대략적인 값으로 만들었어요. 실제 구매 판단에는 쓰지 마세요.'),
       ('기록이 남나요?', '이 기기에서 깐 팩 수와 가장 비싼 카드 기록이 브라우저에 저장돼요.')],
      extra=_PSX)
else:
    PACKSIM = set()

_CSX = """<section class="sec"><form class="csf" onsubmit="var v=this.q.value.trim();if(!v)return false;location.href='/#'+(this.fx.checked?'se-':'s-')+encodeURIComponent(v);return false"><input name="q" type="search" placeholder="카드 이름·초성·카드 번호·효과 문장" aria-label="유희왕 카드 검색" autocomplete="off"><button class="btn" type="submit">검색</button><label class="csx"><input type="checkbox" name="fx"> 효과 문장에서 찾기</label></form><p class="mute">예: <a href="/#s-%E3%85%8E%E3%84%B9%E3%85%87%E3%84%B9%E3%84%B9">ㅎㄹㅇㄹㄹ</a> · <a href="/#s-%EC%A6%9DG">증G</a> · <a href="/#s-CORI-KR">CORI-KR</a> · <a href="/#se-%EB%AC%98%EC%A7%80%EC%97%90%EC%84%9C%20%ED%8A%B9%EC%88%98%20%EC%86%8C%ED%99%98">「묘지에서 특수 소환」 효과</a></p></section>"""
_tool('/card-search/', f'유희왕 카드 검색 · 이름·초성·카드 번호·효과 문장으로 찾기 (한글판 {len(cards):,}장) | 유희왕 정보포털',
  f'유희왕 카드 검색: 한글판 카드 {len(cards):,}장을 한글 이름, 초성(ㅎㄹㅇㄹㄹ), 별명(증G·무포), 일본어·영어 이름, 카드 번호(CORI-KR007), 효과 문장으로 찾기. 카드마다 효과·금제·한판·일판·해외 시세.',
  '유희왕 카드 검색', '도구 · 무료', f'한글판 카드 {len(cards):,}장을 여러 방법으로 찾을 수 있어요. 찾은 카드를 누르면 한글판 효과, 금제, 수록 상품, 한판·일판·해외 시세가 한 번에 나와요.',
  '',
  [('이렇게 찾을 수 있어요', '<ul><li><b>한글 이름</b>: 띄어쓰기·기호는 신경 쓰지 않아도 돼요(「하루우라라」도 OK).</li><li><b>초성</b>: 「ㅎㄹㅇㄹㄹ」처럼 첫 글자 자음만.</li><li><b>별명</b>: 「증G」, 「무포」, 「드롤」처럼 흔히 부르는 이름.</li><li><b>일본어·영어 이름</b>: 「灰流うらら」, 「Ash Blossom」.</li><li><b>카드 번호·팩 코드</b>: 「CORI-KR007」, 「BETB-KR」.</li><li><b>효과 문장</b>: 「효과 문장에서 찾기」를 켜면 「패에서 버리고」, 「묘지에서 특수 소환」처럼 효과에 들어간 말로도 찾아요. 여러 단어를 띄어 쓰면 모두 들어간 카드만 보여줘요.</li></ul>'),
   ('조건으로 거르기', '<p>검색 화면에서 몬스터·마법·함정, 효과·융합·싱크로·엑시즈·링크·펜듈럼, 속성, 종족, 레벨·랭크, 공격력·수비력, 금제, 카드군(테마), 한판 미발매로 거를 수 있어요. 모든 카드군 목록은 <a href="/theme/">카드군 539개</a>에 있어요.</p>'),
   ('찾은 다음에 할 수 있는 것', '<ul><li>☆ 눌러 <b>관심 카드</b>로 담으면 첫 화면에서 시세 변동을 알려줘요.</li><li>「＋ 컬렉션」으로 가진 카드를 담으면 <a href="/#mycol">내 카드 가치</a>와 만들 수 있는 덱을 계산해요.</li><li>덱 빌더에 바로 담아 <a href="/deck-builder/">덱을 짜고</a> 첫 패를 뽑아 볼 수 있어요.</li></ul>')],
  [('한글판에 아직 없는 카드도 찾을 수 있나요?', '네. 일본판으로만 나온 카드도 일본어 이름으로 찾을 수 있고, 「한판 미발매」 표시로 구분돼요. 목록은 <a href="/unreleased/">한판 미발매 카드</a>에 있어요.'),
   ('카드 효과는 공식 문장인가요?', '한글판 공식 카드 텍스트 기준이에요. 실제 처리 방법(판정)은 각 카드 페이지의 공식 판정 Q&A 링크에서 확인하세요.')],
  extra=_CSX)
# ---------- /ban/history/ 금제 변경 이력 (공식 리미트 레귤레이션) ----------
_BH = json.load(open(os.path.join(BUILD, 'ban_history.json'))) if os.path.exists(os.path.join(BUILD, 'ban_history.json')) else None
if _BH:
    import unicodedata as _ud
    _nkj = lambda x: re.sub(r'[\s・･\-－―‐=＝]', '', _ud.normalize('NFKC', x or '')).lower()
    _JB = {}
    for c in cards:
        if c.get('j'): _JB.setdefault(_nkj(c['j']), c)
    _KO = {'準制限': '준제한', '禁止': '금지', '制限': '제한', '解除': '해제', '新規': '새로'}
    def _tr(t):
        t = t.replace('新規・', '새로 ').replace('⇒', ' → ')
        for a2, b2 in _KO.items(): t = t.replace(a2, b2)
        return t.replace('제한 → 해제', '제한 → 무제한').replace('준제한 → 해제', '준제한 → 무제한')
    def _cl(n):
        c = _JB.get(_nkj(n))
        return f'<a href="/card/{c["i"]}/">{e(c["k"])}</a>' if c else e(n)
    _hist = {}
    for L in reversed(_BH['lists']):
        for sec, n, t in L['ch']: _hist.setdefault(n, []).append((L['date'], _tr(t)))
    _multi = [(n, v) for n, v in _hist.items() if len(v) >= 2]
    def _md(d): return f'{int(d[:4])}년 {int(d[5:7])}월'
    _secs = ''
    for L in _BH['lists']:
        grp = {}
        for sec, n, t in L['ch']: grp.setdefault(_KO.get(sec, sec), []).append((n, t))
        rows = ''.join(f'<tr><th>{k}</th><td>' + '<br>'.join(f'{_cl(n)} <small>{e(_tr(t))}</small>' for n, t in grp[k]) + '</td></tr>' for k in ['금지', '제한', '준제한', '해제'] if k in grp)
        _secs += f'<section class="sec" id="l{L["id"]}"><h2>{_md(L["date"])} 1일 적용 금제 <small>금지 {L["cnt"][0]} · 제한 {L["cnt"][1]} · 준제한 {L["cnt"][2]}</small></h2><p>이번에 바뀐 카드 {len(L["ch"])}장이에요. <a href="{_BH["src"]}{L["id"]}" target="_blank" rel="noopener">공식 리스트 원문 ↗</a></p><table class="tb"><tbody>{rows}</tbody></table></section>'
    _cnt = '<table class="tb"><thead><tr><th>적용일</th><th>금지</th><th>제한</th><th>준제한</th><th>바뀐 카드</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="#l{L["id"]}">{L["date"].replace("-", ".")}</a></td><td>{L["cnt"][0]}장</td><td>{L["cnt"][1]}장</td><td>{L["cnt"][2]}장</td><td>{len(L["ch"])}장</td></tr>' for L in _BH['lists']) + '</tbody></table>'
    _mt = '<table class="tb"><thead><tr><th>카드</th><th>2026년 변화</th></tr></thead><tbody>' + ''.join(f'<tr><td>{_cl(n)}</td><td>' + ' ⟶ '.join(f'<small>{_md(d)}</small> {e(t)}' for d, t in v) + '</td></tr>' for n, v in _multi) + '</tbody></table>'
    _faqb = [('유희왕 금제는 언제 바뀌나요?', '유희왕 OCG 금제(리미트 레귤레이션)는 보통 1월·4월·7월·10월 1일에 바뀌어요. 새 리스트는 적용 몇 주 전에 코나미가 발표해요. 예를 들어 2023년 1월 1일 적용 리스트는 2022년 12월 12일에 발표됐어요.'),
             ('다음 금제는 언제인가요?', '2026년 10월 리스트 다음은 2027년 1월 1일 적용 리스트예요. 발표되면 이 페이지와 <a href="/ban/">금제 리스트</a>, 카드 페이지의 금제 표시를 바로 바꿀게요.'),
             ('한국 대회도 같은 금제를 쓰나요?', '한국은 일본과 같은 OCG 카드풀을 쓰고, 공식 대회는 OCG 리미트 레귤레이션을 따라요. 해외 TCG(영문판) 금제와는 달라요.'),
             ('지금 내 덱이 금제에 걸리는지 확인하려면?', '<a href="/#deck">덱 빌더</a>에 덱을 담으면 현재 금제 기준으로 장수를 넘긴 카드를 바로 표시해 줘요. 다른 곳의 덱 리스트도 붙여넣어 확인할 수 있어요.')]
    _jlb = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in _faqb]}
    _bb = f"""<header class="phead"><p class="kick">금제 · 공식 리스트 기준</p><h1>유희왕 금제 변경 이력 2026</h1><p class="lead2">2026년에 적용된 OCG 금제(리미트 레귤레이션) {len(_BH['lists'])}번의 변경 내용을 한 페이지에 모았어요. 어떤 카드가 새로 금지·제한됐고 어떤 카드가 풀렸는지, 1년 동안 오르내린 카드까지 한눈에 볼 수 있어요.</p><div class="acts"><a class="btn" href="/ban/">현재 금제 리스트</a><a class="btn ghost" href="/#deck">내 덱 금제 확인</a></div></header>
<section class="sec"><h2>2026년 금제 한눈에</h2>{_cnt}<p class="mute">금지 카드는 해마다 조금씩 늘어나는 흐름이에요. 장수는 공식 리스트 기준이에요.</p></section>
{f'<section class="sec"><h2>1년 동안 여러 번 바뀐 카드</h2><p>같은 해에 두 번 이상 금제가 바뀐 카드예요. 환경에서 계속 주목받은 카드라는 뜻이에요.</p>{_mt}</section>' if _multi else ''}
{_secs}
<section class="sec"><h2>자주 묻는 질문</h2>{''.join(f'<h3 class="eh">{e(q)}</h3><p>{a}</p>' for q, a in _faqb)}</section>
<p class="mute">출처: 코나미 유희왕 OCG 공식 리미트 레귤레이션(각 적용일 리스트의 「今回追加」 표시 카드). 카드 이름은 한글판 공식 이름으로 바꿨어요. 금제 읽는 법은 <a href="/guide/banlist/">여기</a>.</p>"""
    write('/ban/history/', page('유희왕 금제 변경 이력 2026 · 1월·4월·7월·10월 금지·제한 바뀐 카드 총정리 | 유희왕 정보포털',
      f'유희왕 OCG 금제 변경 이력 2026: 1월·4월·7월·10월 리미트 레귤레이션에서 새로 금지·제한·준제한된 카드와 풀린 카드 {sum(len(L["ch"]) for L in _BH["lists"])}장을 한글 이름으로 정리. 다음 금제는 2027년 1월.',
      '/ban/history/', _bb, jsonld=_jlb, crumbs=[('홈', '/'), ('금제 리스트', '/ban/'), ('변경 이력', '/ban/history/')]))

# ---------- /rank/ 랭킹 (매일 시세로 다시 만들어짐) ----------
RANKS = []
if PRICES.get('p') and META.get('cards'):
    _pp = PRICES['p']; _N = META['n']
    def _use(c):
        m = META['cards'].get(str(c['i'])) or {}
        o = (m.get('o') or [0])[0] / _N['o'] if _N.get('o') else 0
        t = (m.get('t') or [0])[0] / _N['t'] if _N.get('t') else 0
        return o, t
    # 1) 대회에서 쓰이는 카드 중 비싼 카드
    L = []
    for k, v in META['cards'].items():
        c = BYID.get(int(k)); pv = (_pp.get(k) or [0])[0]
        if not c or not pv: continue
        o, t = _use(c)
        if max(o, t) >= 0.05: L.append((pv, c, o, t))
    L.sort(key=lambda x: -x[0]); L = L[:60]
    if L:
        rows = ''.join(f'<tr><td>{n+1}</td><td><a href="/card/{c["i"]}/">{e(c["k"])}</a>{" <small>(한판 미발매)</small>" if c.get("nk") or not c.get("ks") else ""}</td><td><b>{int(pv):,}원</b></td><td>{o*100:.0f}%</td><td>{t*100:.0f}%</td><td>{e(c.get("l") or "제한 없음")}</td></tr>' for n, (pv, c, o, t) in enumerate(L))
        avg_top = sum(x[0] for x in L[:10]) / min(10, len(L))
        write('/rank/meta-price/', page(f'유희왕 비싼 카드 순위 · 대회에서 쓰는 카드 시세 TOP {len(L)} ({PRICES.get("d","")}) | 유희왕 정보포털',
          f'유희왕 대회 덱에 실제로 쓰이는 카드 중 비싼 카드 순위 TOP {len(L)}. 1위 {L[0][1]["k"]} 약 {int(L[0][0]):,}원. 해외 시세 원화 환산, 대회 채용률·금제 함께 표시, 매일 갱신.', '/rank/meta-price/',
          f"""<header class="phead"><p class="kick">랭킹 · 매일 갱신</p><h1>대회에서 쓰는 비싼 카드 순위</h1><p class="lead2">최근 대회 상위권 덱에서 5% 이상 쓰인 카드만 골라, 해외 시세(TCGplayer·Cardmarket 중 낮은 값, 원화 환산) 순으로 줄 세웠어요. 덱을 짤 때 어디에 돈이 드는지 바로 보여요. 상위 10장 평균 약 <b>{int(avg_top):,}원</b>.</p></header>
<table class="tb mtb"><thead><tr><th>#</th><th>카드</th><th>해외 시세(1장)</th><th>OCG 채용률</th><th>TCG 채용률</th><th>OCG 금제</th></tr></thead><tbody>{rows}</tbody></table>
<section class="sec"><h2>이 표 보는 법</h2><ul><li>가격은 영문판 최저 판매가를 {PRICES.get("d","")} 환율로 바꾼 값이라, 한글판 실제 가격과 다를 수 있어요. 카드를 누르면 한판·일판 시세 바로가기가 있어요.</li><li>채용률은 상위권 덱 중 그 카드를 넣은 덱의 비율이에요(OCG {_N.get("o",0)}덱 · TCG {_N.get("t",0)}덱).</li><li>비싸면서 채용률이 높은 카드는 여러 덱에서 쓰여서 오래 값이 유지되는 편이에요.</li></ul></section>
<p class="mute"><a href="/rank/">다른 랭킹</a> · <a href="/recipe/">덱 레시피</a> · <a href="/meta/">전체 채용률</a></p>""", crumbs=[('홈','/'),('랭킹','/rank/'),('비싼 카드','/rank/meta-price/')]))
        RANKS.append(('/rank/meta-price/', '대회에서 쓰는 비싼 카드 순위', f'1위 {L[0][1]["k"]}'))
    # 2) 어제보다 오른·내린 카드
    ch = []
    for k, v in _pp.items():
        c = BYID.get(int(k))
        if not c or not v[1] or v[0] < 1000 or v[0] == v[1] or c.get('nk') or not c.get('ks'): continue
        ch.append(((v[0]-v[1])/v[1], v[0], v[1], c))
    up = sorted([x for x in ch if x[0] > 0], key=lambda x: -x[0])[:30]; dn = sorted([x for x in ch if x[0] < 0], key=lambda x: x[0])[:30]
    def _ct(L2):
        return '<table class="tb mtb"><thead><tr><th>카드</th><th>오늘</th><th>어제</th><th>변동</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="/card/{c["i"]}/">{e(c["k"])}</a></td><td><b>{int(a):,}원</b></td><td>{int(b):,}원</td><td class="{"up" if r>0 else "dn"}">{"▲" if r>0 else "▼"}{abs(r)*100:.1f}%</td></tr>' for r, a, b, c in L2) + '</tbody></table>'
    if up or dn:
        write('/rank/price-change/', page(f'유희왕 카드 시세 변동 · 오늘 오른 카드·내린 카드 ({PRICES.get("d","")}) | 유희왕 정보포털',
          f'유희왕 카드 시세 변동 {PRICES.get("d","")}: 어제보다 오른 카드 {len(up)}장, 내린 카드 {len(dn)}장. 한글판 발매 카드 중 1,000원 이상, 해외 시세 원화 환산, 매일 아침 갱신.', '/rank/price-change/',
          f'<header class="phead"><p class="kick">랭킹 · 매일 갱신</p><h1>오늘의 시세 변동</h1><p class="lead2">한글판이 나온 카드 중 1,000원 이상인 카드의 해외 시세를 어제와 비교했어요({PRICES.get("d","")} 기준).</p></header><section class="sec"><h2>오른 카드 {len(up)}장</h2>{_ct(up) if up else "<p>오른 카드가 없어요.</p>"}</section><section class="sec"><h2>내린 카드 {len(dn)}장</h2>{_ct(dn) if dn else "<p>내린 카드가 없어요.</p>"}</section><p class="mute">시세는 영문판 기준이라 한글판 실거래가와 다를 수 있어요. <a href="/rank/">다른 랭킹</a></p>',
          crumbs=[('홈','/'),('랭킹','/rank/'),('시세 변동','/rank/price-change/')]))
        RANKS.append(('/rank/price-change/', '오늘 오른 카드·내린 카드', f'오른 {len(up)} · 내린 {len(dn)}'))
    RANKS.append(('/meta/', '대회 카드 채용률 순위', f'상위권 덱 {META.get("total",0)}개'))
    RANKS.append(('/recipe/', '테마별 덱 레시피', f'{len(RECIPES)}종'))
    write('/rank/', page('유희왕 랭킹 · 비싼 카드·시세 변동·채용률 순위 | 유희왕 정보포털', '유희왕 랭킹 모음: 대회에서 쓰는 비싼 카드 순위, 오늘 오른 카드·내린 카드, 대회 카드 채용률 순위, 테마별 덱 레시피. 매일 갱신.', '/rank/',
      '<header class="phead"><h1>유희왕 랭킹</h1><p class="lead2">매일 아침 새 시세와 대회 데이터로 다시 매기는 순위예요.</p></header><ul class="alist">' + ''.join(f'<li><a href="{u}"><b>{e(t)}</b><span>{e(x)}</span></a></li>' for u, t, x in RANKS) + '</ul>' + (('<section class="sec"><h2>대회에서 쓰는 비싼 카드 TOP 10</h2><ol class="rk10">' + ''.join(f'<li><a href="/card/{c["i"]}/">{e(c["k"])}</a> <b>{int(pv):,}원</b></li>' for pv, c, o, t in L[:10]) + '</ol><p><a href="/rank/meta-price/">TOP ' + str(len(L)) + ' 전체 보기 →</a></p></section>') if L else '') + ('<section class="sec"><h2>대회 채용률 TOP 10 (OCG)</h2><ol class="rk10">' + ''.join(f'<li><a href="/card/{x}/">{e(BYID[x]["k"])}</a> <b>{n/_N["o"]*100:.0f}%</b></li>' for n, x in sorted(((v['o'][0], int(k2)) for k2, v in META['cards'].items() if v.get('o')), reverse=True)[:10] if x in BYID) + '</ol><p><a href="/meta/">전체 채용률 순위 →</a></p></section>' if _N.get('o') else '') + ('<section class="sec"><h2>덱 레시피 많이 쓰인 순</h2><ol class="rk10">' + ''.join(f'<li><a href="/recipe/{sl}/">{e(ko)} 덱 레시피</a> <b>{n}덱</b></li>' for ko, sl, n, *_ in RECIPES[:10]) + '</ol></section>' if RECIPES else ''), crumbs=[('홈','/'),('랭킹','/rank/')]))

# 가이드 글 페이지 (레시피·랭킹 데이터를 쓰므로 그 뒤에 만든다)
def _toc(h):
    hs = []
    def _sub(m):
        attrs, txt = m.group(1) or '', m.group(2)
        mid = re.search(r'id="([^"]+)"', attrs)
        hid = mid.group(1) if mid else f's{len(hs) + 1}'
        hs.append((hid, re.sub(r'<[^>]+>', '', txt)))
        return m.group(0) if mid else f'<h2 id="{hid}"{attrs}>{txt}</h2>'
    h2 = re.sub(r'<h2([^>]*)>(.*?)</h2>', _sub, h)
    if len(hs) < 4: return h, ''
    return h2, '<nav class="toc" aria-label="목차"><b>목차</b><ol>' + ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in hs) + '</ol></nav>'
for idx, a in enumerate(ARTICLES):
    _abody, _atoc = _toc(a["body"])
    _amin = max(1, round(len(re.sub(r'<[^>]+>', '', a["body"])) / 600))
    others = ''.join(f'<li><a href="/guide/{b["slug"]}/">{e(b["title"])}</a></li>' for b in ARTICLES if b is not a)[:4000]
    ld = {"@context":"https://schema.org","@type":"Article","headline":a['title'],"description":a['desc'],"datePublished":a.get('date',DATE),"dateModified":a.get('date',DATE),"inLanguage":"ko","author":{"@type":"Organization","name":"유희왕 정보포털 편집부"},"publisher":{"@type":"Organization","name":"유희왕 정보포털"},"mainEntityOfPage":SITE+f'/guide/{a["slug"]}/'}
    _GT = {'beginner': [('/life-calculator/', '라이프 계산기'), ('/guide/glossary/', '용어 정리'), ('/deck-recommend/', '덱 추천')],
           'probability': [('/hand-calculator/', '첫 패 확률 계산기'), ('/#deck', '덱 빌더 첫 패 뽑기')],
           'deck-size': [('/hand-calculator/', '첫 패 확률 계산기'), ('/deck-builder/', '덱 빌더')],
           'hand-traps': [('/hand-calculator/', '첫 패 확률 계산기'), ('/recipe/', '덱 레시피(패트랩 확률 포함)')],
           'price': [('/deck-price/', '덱 가격 계산'), ('/#mycol', '내 컬렉션 가치'), ('/rank/', '시세 랭킹')],
           'rarity': [('/pack-sim/', '팩 개봉 시뮬레이터'), ('/structure-deck/', '스트럭처 덱 목록')],
           'banlist': [('/ban/', '현재 금제'), ('/ban/history/', '금제 변경 이력')],
           'summon': [('/guide/glossary/', '용어 정리'), ('/life-calculator/', '라이프 계산기')],
           'turn-phase': [('/life-calculator/', '라이프 계산기'), ('/guide/glossary/', '용어 정리')],
           'card-types': [('/guide/glossary/', '용어 정리'), ('/#cards', '효과 문장 검색')],
           'safe-trade': [('/guide/fake-card/', '가품 구별법'), ('/#trade', '카드 거래 게시판')],
           'condition': [('/guide/sleeve/', '슬리브·보관법'), ('/#mycol', '내 컬렉션')],
           'meta-2026-12': [('/meta/', '티어 정리·채용률'), ('/deck-recommend/', '덱 추천')]}
    _gtl = _GT.get(a['slug']) or ([('/recipe/', '덱 레시피 31종'), ('/deck-recommend/', '덱 추천')] if '덱 레시피' in a['title'] else [])
    _gtool = ('<aside class="gtools"><b>같이 쓰면 좋은 도구</b> ' + ' · '.join(f'<a href="{u}">{t}</a>' for u, t in _gtl) + '</aside>') if _gtl else ''
    body = f'<article class="prose"><p class="kick">가이드 · {a.get('date',DATE).replace('-','.')} · 유희왕 정보포털 편집부</p><h1>{e(a["title"])}</h1><p class="rmeta">읽는 데 약 {_amin}분</p>{_atoc}{_abody}{guide_extra(a["slug"])}{_gtool}<aside class="sec"><h2>다른 가이드</h2><ul>{others}</ul></aside></article>'
    write(f'/guide/{a["slug"]}/', page(a['title'] + ' | 유희왕 정보포털', a['desc'], f'/guide/{a["slug"]}/', body, active='guide', jsonld=ld, og_type='article', crumbs=[('홈','/'),('가이드','/guide/'),(a['title'], f'/guide/{a["slug"]}/')]))

main_urls = ['/', '/meta/', '/deck-recommend/', '/structure-deck/', '/deck-builder/', '/hand-calculator/', '/ydk/', '/deck-price/', '/life-calculator/', '/pack-sim/', '/card-search/', '/new-cards-2026/', '/ban/history/', '/release/', '/quiz/', '/rank/'] + [u for u, _, _ in RANKS if u.startswith('/rank/')] + ['/recipe/'] + [f'/recipe/{r[1]}/' for r in RECIPES] + [ '/ban/', '/packs/', '/unreleased/', '/theme/', '/community/', '/updates/', '/guide/'] + [f'/theme/{x[2]}/' for x in THEMES] + [f'/guide/{a["slug"]}/' for a in ARTICLES] + ['/about/', '/contact/', '/privacy/', '/terms/']
open(os.path.join(OUT,'sitemap-main.xml'),'w').write(urlset(main_urls))
open(os.path.join(OUT,'sitemap-packs.xml'),'w').write(urlset([f'/pack/{p}/' for p in sorted(packs) if len({r[1] for r in packs[p]}) >= 3]))
card_urls = [f'/card/{c["i"]}/' for c in cards if c.get('i') and not is_thin(c)]
open(os.path.join(OUT,'sitemap-cards.xml'),'w').write(urlset(card_urls))
open(os.path.join(OUT,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<sitemap><loc>{SITE}/{n}</loc><lastmod>{DATE}</lastmod></sitemap>\n' for n in ['sitemap-main.xml','sitemap-packs.xml','sitemap-cards.xml']) + '</sitemapindex>\n')
open(os.path.join(OUT,'robots.txt'),'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
items = ''.join(f'<item><title>{e(a["title"])}</title><link>{SITE}/guide/{a["slug"]}/</link><guid>{SITE}/guide/{a["slug"]}/</guid><description>{e(a["desc"])}</description><pubDate>{__import__('datetime').datetime.strptime(a.get('date',DATE),'%Y-%m-%d').strftime('%a, %d %b %Y 12:00:00 +0900')}</pubDate></item>' for a in ARTICLES)
items += ''.join(f'<item><title>{e(pname(p))} ({p}) 수록 카드 목록</title><link>{SITE}/pack/{p}/</link><guid>{SITE}/pack/{p}/</guid><description>{e(pname(p))} 한글판 수록 카드 목록</description></item>' for p in recent[:10])
open(os.path.join(OUT,'rss.xml'),'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>유희왕 정보포털</title><link>{SITE}/</link><description>유희왕 카드 검색·시세·금제·덱 빌더·가이드</description><language>ko</language>{items}</channel></rss>\n')
pub = A.adsense.replace('ca-', '') if A.adsense else ''
open(os.path.join(OUT,'ads.txt'),'w').write(f'google.com, {pub}, DIRECT, f08c47fec0942fa0\n' if pub else '# 애드센스 승인 후 아래 줄의 pub-ID를 바꿔 주석(#)을 지우세요\n# google.com, pub-0000000000000000, DIRECT, f08c47fec0942fa0\n')
open(os.path.join(OUT,'_headers'),'w').write('/assets/*\n  Cache-Control: public, max-age=604800\n/cards.json\n  Cache-Control: public, max-age=86400\n')

total = sum(len(fs) for _,_,fs in os.walk(OUT))
print(f'cards={n_cards} packs={len(packs)} articles={len(ARTICLES)} files={total}')

_nf = os.path.join(BUILD, 'naver_file.txt')   # 네이버 소유확인 HTML 파일 이름 (예: naver1234abcd.html)
if os.path.exists(_nf):
    _fn = open(_nf).read().strip()
    if re.fullmatch(r'naver[0-9a-f]{10,64}\.html', _fn): open(os.path.join(OUT, _fn), 'w').write(f'naver-site-verification: {_fn}')
_pm = os.path.join(BUILD, 'passmap.json')
if os.path.exists(_pm):
    json.dump([[k, int(p)] for p, k in json.load(open(_pm)).items()], open(os.path.join(OUT, 'pass.json'), 'w'), separators=(',', ':'))
_ik = os.path.join(BUILD, 'indexnow_key.txt')
if os.path.exists(_ik):
    _k = open(_ik).read().strip(); open(os.path.join(OUT, _k + '.txt'), 'w').write(_k)
json.dump(sorted(CP_QUERIES), open(os.path.join(BUILD, 'coupang_queries.json'), 'w'), ensure_ascii=False, indent=0)
print('coupang queries', len(CP_QUERIES), 'links', len(CP_LINKS))

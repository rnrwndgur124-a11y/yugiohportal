"""애드센스 심사 대비 점검: python3 adsense_check.py <빌드 폴더>
- 필수 페이지(소개·문의·개인정보처리방침·이용약관) 존재와 분량
- 깨진 내부 링크
- 검색에 내보내는 페이지 중 본문이 너무 짧은 페이지
- 제목·설명 누락, 제목 중복
- '준비 중', 'lorem', 'TODO' 같은 미완성 문구
- 개인정보처리방침의 광고 쿠키 안내
문제가 있으면 종료 코드 1."""
import os, re, sys, html, collections

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
MIN_TEXT = 350          # 검색에 내보내는 페이지의 최소 본문 글자 수
SKIP_DIRS = {'.git', '_src', 'img', 'assets', '.github', 'tools'}

def text_of(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>|<header.*?</header>|<footer.*?</footer>|<nav.*?</nav>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()

pages = {}
for root, dirs, files in os.walk(OUT):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            rel = '/' + os.path.relpath(p, OUT).replace(os.sep, '/')
            url = rel[:-len('index.html')] if rel.endswith('/index.html') else rel
            pages[url] = open(p, encoding='utf-8', errors='replace').read()

problems = collections.defaultdict(list)
for need in ['/about/', '/contact/', '/privacy/', '/terms/']:
    if need not in pages: problems['필수 페이지 없음'].append(need)
    elif len(text_of(pages[need])) < 400: problems['필수 페이지 내용 부족'].append(need)
pv = pages.get('/privacy/', '')
for kw in ['쿠키', 'Google', '광고']:
    if kw not in pv: problems['개인정보처리방침 광고 안내 누락'].append(kw)

titles = collections.defaultdict(list); thin = []
for url, s in pages.items():
    if url.endswith('404.html'): continue
    noindex = 'name="robots" content="noindex"' in s
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    d = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not t or not t.group(1).strip(): problems['제목 없음'].append(url)
    elif not noindex: titles[t.group(1).strip()].append(url)
    if not d or len(d.group(1)) < 30: problems['설명 없음·짧음'].append(url)
    body = text_of(s)
    if not noindex and url != '/' and len(body) < MIN_TEXT: thin.append((len(body), url))
    if re.search(r'준비 ?중입니다|lorem ipsum|TODO|FIXME|미리보기 모드', body, re.I): problems['미완성 문구'].append(url)
    for h in re.findall(r'href="(/[^"#?]*)', s):
        if h.startswith('//') or "'" in h or '+' in h: continue
        target = h if h.endswith('/') or '.' in h.rsplit('/', 1)[-1] else h + '/'
        if target.endswith('.html') or target.endswith('/'):
            if target not in pages and not os.path.exists(os.path.join(OUT, target.lstrip('/'))):
                problems['깨진 내부 링크'].append(f'{url} → {h}')
        elif not os.path.exists(os.path.join(OUT, target.lstrip('/'))):
            problems['깨진 내부 링크'].append(f'{url} → {h}')
dup = {t: u for t, u in titles.items() if len(u) > 1}
if dup: problems['제목 중복'] = [f'{t} ({len(u)}곳: {", ".join(u[:3])})' for t, u in list(dup.items())[:20]]
if thin: problems['본문 짧은 페이지(검색 노출 중)'] = [f'{n}자 {u}' for n, u in sorted(thin)[:30]] + ([f'… 외 {len(thin)-30}곳'] if len(thin) > 30 else [])

indexed = sum(1 for s in pages.values() if 'content="noindex"' not in s)
print(f'페이지 {len(pages)}개 (검색 노출 {indexed}개, 제외 {len(pages)-indexed}개)')
if not problems:
    print('애드센스 점검 통과'); sys.exit(0)
for k, v in problems.items():
    print(f'[{k}] {len(v)}건')
    for x in v[:15]: print('  -', x)
sys.exit(1)

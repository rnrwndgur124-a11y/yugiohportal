"""IndexNow 알림 (네이버·빙·얀덱스 등 참여 검색엔진에 새/바뀐 주소 알리기)
python3 _src/indexnow.py <사이트 폴더>
- 처음 한 번은 사이트맵 전체를, 그다음부터는 주요 페이지 + 가이드 + 덱 레시피 + 랭킹만 보낸다."""
import os, sys, json, re, urllib.request
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
SRC = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.join(SRC, 'indexnow_key.txt')).read().strip()
HOST = 'tuzaworld.com'
def locs(f):
    p = os.path.join(OUT, f)
    return re.findall(r'<loc>([^<]+)</loc>', open(p).read()) if os.path.exists(p) else []
flag = os.path.join(SRC, 'indexnow_full_done')
if not os.path.exists(flag):
    urls = locs('sitemap-main.xml') + locs('sitemap-packs.xml') + locs('sitemap-cards.xml')
else:
    urls = [u for u in locs('sitemap-main.xml')]
urls = list(dict.fromkeys(urls))
ok = 0
for i in range(0, len(urls), 9000):
    body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': f'https://{HOST}/{KEY}.txt', 'urlList': urls[i:i+9000]}).encode()
    for ep in ['https://api.indexnow.org/indexnow', 'https://searchadvisor.naver.com/indexnow']:
        try:
            r = urllib.request.urlopen(urllib.request.Request(ep, data=body, method='POST', headers={'Content-Type': 'application/json; charset=utf-8'}), timeout=60)
            print(ep, r.status, len(urls[i:i+9000])); ok += 1
        except Exception as ex:
            print(ep, '오류', getattr(ex, 'code', ex))
if ok and not os.path.exists(flag): open(flag, 'w').write('1')
print('IndexNow 보낸 주소', len(urls))

"""쿠팡 파트너스 링크 만들기 (공식 Open API · 딥링크)

준비물: 쿠팡 파트너스 가입 후 [추가 기능 > 파트너스 API]에서 받은 키 두 개를
GitHub 저장소 Settings > Secrets and variables > Actions 에
COUPANG_ACCESS_KEY, COUPANG_SECRET_KEY 이름으로 넣으면 매일 아침 자동 빌드가 이 스크립트를 실행한다.

동작: build.py 가 쓰는 검색어 목록(_src/coupang_queries.json)을 쿠팡 검색 주소로 바꾸고,
딥링크 API로 파트너스 링크(link.coupang.com/...)로 바꿔 _src/coupang_links.json 에 저장한다.
이미 바꾼 검색어는 다시 요청하지 않는다(하루 호출 한도 보호). 키가 없으면 아무것도 하지 않는다.
"""
import os, sys, json, hmac, hashlib, time, urllib.parse, urllib.request
from datetime import datetime, timezone

SRC = os.path.dirname(os.path.abspath(__file__))
AK, SK = os.environ.get('COUPANG_ACCESS_KEY', ''), os.environ.get('COUPANG_SECRET_KEY', '')
HOST = 'https://api-gateway.coupang.com'
PATH = '/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink'

def auth(method, path, query=''):
    dt = datetime.now(timezone.utc).strftime('%y%m%dT%H%M%SZ')
    sig = hmac.new(SK.encode(), (dt + method + path + query).encode(), hashlib.sha256).hexdigest()
    return f'CEA algorithm=HmacSHA256, access-key={AK}, signed-date={dt}, signature={sig}'

def search_url(q):
    return 'https://www.coupang.com/np/search?q=' + urllib.parse.quote(q)

def main():
    if not (AK and SK):
        print('쿠팡 파트너스 키 없음: 건너뜀'); return
    qp = os.path.join(SRC, 'coupang_queries.json'); lp = os.path.join(SRC, 'coupang_links.json')
    queries = json.load(open(qp)) if os.path.exists(qp) else []
    links = json.load(open(lp)) if os.path.exists(lp) else {}
    todo = [q for q in queries if q not in links][:300]   # 하루 최대 300개씩
    done = 0
    for i in range(0, len(todo), 20):                      # API 한 번에 20개
        batch = todo[i:i+20]
        body = json.dumps({'coupangUrls': [search_url(q) for q in batch]}).encode()
        req = urllib.request.Request(HOST + PATH, data=body, method='POST',
            headers={'Authorization': auth('POST', PATH), 'Content-Type': 'application/json;charset=UTF-8'})
        try:
            res = json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as ex:
            print('API 오류:', ex); break
        for q, d in zip(batch, res.get('data') or []):
            u = d.get('shortenUrl') or d.get('landingUrl')
            if u: links[q] = u; done += 1
        time.sleep(1.2)
    json.dump(links, open(lp, 'w'), ensure_ascii=False, indent=0)
    print(f'파트너스 링크 {done}개 새로 만듦 (전체 {len(links)}개)')

if __name__ == '__main__':
    main()

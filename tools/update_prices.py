"""매일 해외 시세(YGOPRODeck)와 카드 그림을 받아 사이트에 넣는다.
- prices.json: {"d": 날짜, "usd": 환율, "p": {konami_id: [오늘 원, 어제 원]}}
- img/{konami_id}.jpg: 없는 그림만 한 번씩 받는다 (YGOPRODeck 규칙: 계속 링크하지 말고 한 번 받아 직접 올리기)
"""
import json, os, time, urllib.request, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'yugioh-portal-daily/1.0 (fan site; contact via site)'}

def get(url, binary=False, tries=3):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read()
                return b if binary else json.loads(b)
        except Exception as ex:
            if t == tries - 1: raise
            time.sleep(5 * (t + 1))


# 시세 기록(price_hist/0~15.json, 카드 번호 % 16): {"d": [날짜...], "p": {konami_id: [날짜별 원 또는 null]}}
# 기록 대상은 이미 기록 중인 카드. 같은 날 다시 돌면 그날 값만 바꾼다. 최근 400일만 보관.
def append_hist(prices, day):
    hd = os.path.join(ROOT, 'price_hist')
    if not os.path.isdir(hd): return
    for b in range(16):
        fp = os.path.join(hd, f'{b}.json')
        if not os.path.exists(fp): continue
        H = json.load(open(fp))
        if H['d'] and H['d'][-1] == day:
            for k, a in H['p'].items():
                v = prices.get(k)
                a[-1] = v[0] if v else a[-1]
        else:
            H['d'].append(day)
            for k, a in H['p'].items():
                v = prices.get(k)
                a.append(v[0] if v else None)
        if len(H['d']) > 400:
            cut = len(H['d']) - 400
            H['d'] = H['d'][cut:]
            for k in H['p']: H['p'][k] = H['p'][k][cut:]
        json.dump(H, open(fp, 'w'), separators=(',', ':'))
    print('price_hist', day)

if __name__ == '__main__' and os.environ.get('HIST_ONLY'):
    P = json.load(open(os.path.join(ROOT, 'prices.json')))
    append_hist(P['p'], P['d']); raise SystemExit

today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
fx = get('https://open.er-api.com/v6/latest/USD')['rates']
krw, eur = fx['KRW'], fx['EUR']
data = get('https://db.ygoprodeck.com/api/v7/cardinfo.php?misc=yes')['data']

path = os.path.join(ROOT, 'prices.json')
old = json.load(open(path)) if os.path.exists(path) else {'d': '', 'p': {}}
newp, imgs = {}, []
for c in data:
    mi = (c.get('misc_info') or [{}])[0]
    kid = mi.get('konami_id')
    if not kid: continue
    pr = (c.get('card_prices') or [{}])[0]
    tcg = float(pr.get('tcgplayer_price') or 0)
    cm = float(pr.get('cardmarket_price') or 0)
    cands = [x for x in (tcg, cm / eur if cm > 0 else 0) if x > 0]
    usd = min(cands) if cands else 0   # 두 시장 중 싼 쪽: 한쪽 시장의 이상한 고가 매물 걸러내기
    if usd > 0:
        now = int(round(usd * krw / 10.0) * 10)
        o = old['p'].get(str(kid))
        if o:
            prev = o[1] if old.get('d') == today else o[0]
        else:
            prev = now
        newp[str(kid)] = [now, prev]
    if c.get('card_images'):
        imgs.append((kid, c['card_images'][0]['id']))

json.dump({'d': today, 'usd': round(krw, 2), 'src': 'YGOPRODeck (TCGplayer, Cardmarket)', 'p': newp},
          open(path, 'w'), separators=(',', ':'))
print('prices', len(newp))
append_hist(newp, today)

os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
got = 0
limit = int(os.environ.get('IMG_LIMIT', '20000'))
for kid, yid in imgs:
    dst = os.path.join(ROOT, 'img', f'{kid}.jpg')
    if os.path.exists(dst): continue
    if got >= limit: break
    try:
        b = get(f'https://images.ygoprodeck.com/images/cards_small/{yid}.jpg', binary=True)
        open(dst, 'wb').write(b); got += 1
    except Exception as ex:
        print('img fail', kid, ex)
    time.sleep(0.12)  # 초당 20회 한도보다 훨씬 느리게
print('images downloaded', got)

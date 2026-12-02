# themes.py 결과(dict)를 사이트 형식 [한글, 영문, 주소, 카드id들]로 바꾸고, 기존 목록의 이름·주소·수동 추가 항목은 그대로 지킨다
import json,re,sys
new=json.load(open(sys.argv[1])); old=json.load(open(sys.argv[2])); out_p=sys.argv[3]
def slug(en): return re.sub(r'[^a-z0-9]+','-',en.lower()).strip('-')
O={x[1]:x for x in old}; used={x[2] for x in old}; L=[]
for en,v in new.items():
    if en in O: ko,sl=O[en][0],O[en][2]
    else:
        ko,sl=v['ko'],slug(en) or 'theme'
        base,n=sl,2
        while sl in used: sl=f'{base}-{n}';n+=1
        used.add(sl)
    L.append([ko,en,sl,v['ids']])
for x in old:
    if x[1] not in new: L.append(x)
IDX={x[1]:i for i,x in enumerate(old)}
L.sort(key=lambda x:(-len(x[3]),IDX.get(x[1],10**6)))
json.dump(L,open(out_p,'w'),ensure_ascii=False);print('themes',len(L))

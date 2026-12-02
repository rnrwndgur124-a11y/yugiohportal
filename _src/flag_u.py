import json,sys
p=sys.argv[1];u=set(json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'unreleased_ids.json'))))
d=json.load(open(p));n=0
for c in d:
    if c.get('i') in u and not c.get('ks'): c['u']=1;n+=1
json.dump(d,open(p,'w'),ensure_ascii=False,separators=(',',':'));print('flagged',n)

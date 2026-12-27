import json,urllib.request as u
def g(q):
    with u.urlopen(u.Request(q,headers={'User-Agent':'Mozilla/5.0 hakuba-app'}),timeout=40) as x:return x.read()
B='https://www.jma.go.jp/bosai/amedas/data/'
l=g(B+'latest_time.txt').decode().strip();print('@@ latest',l)
d=l[:10].replace('-','');h=int(l[11:13])
for k in ('48141','48097'):
    for b in range(0,h//3*3+1,3):
        try:P=json.loads(g(B+f'point/{k}/{d}_{b:02d}.json'))
        except Exception as e:print('@@',k,b,e);continue
        for t,v in P.items():
            if t[10:12]=='00':print('@@',k,t[8:12],{a:c for a,c in v.items() if 'snow' in a.lower() or a in('temp','wind','precipitation1h')})

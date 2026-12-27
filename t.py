import json,urllib.request as u,urllib.error
def g(q):
    r=u.Request(q,headers={'Origin':'https://chriskramers100-gif.github.io','User-Agent':'Mozilla/5.0 hakuba-app'})
    with u.urlopen(r,timeout=40) as x:return x.headers.get('access-control-allow-origin'),x.read()
B='https://www.jma.go.jp/bosai/amedas/'
c,T=g(B+'const/amedastable.json');T=json.loads(T)
near=sorted((abs(v['lat'][0]+v['lat'][1]/60-36.7)+abs(v['lon'][0]+v['lon'][1]/60-137.86),k,v) for k,v in T.items())[:7]
for d,k,v in near:print('@@',k,v)
c,l=g(B+'data/latest_time.txt');l=l.decode().strip();print('@@ latest',l,c)
s=l[:19].replace('-','').replace('T','').replace(':','')
c,m=g(B+f'data/map/{s}.json');M=json.loads(m);print('@@ size',len(m),c)
for d,k,v in near:print('@@ map',k,v['kjName'],M.get(k))
h=s[8:10];h3='%02d'%(int(h)//3*3)
for d,k,v in near[:2]:
    c,p=g(B+f'data/point/{k}/{s[:8]}_{h3}.json');P=json.loads(p);print('@@ point',k,c,len(p),len(P),list(P.items())[-1])
for q in ['https://www.jma.go.jp/bosai/warning/data/warning/200000.json','https://www.jma.go.jp/bosai/forecast/data/forecast/200000.json','https://www.jma.go.jp/bosai/forecast/data/overview_forecast/200000.json']:
    try:
        c,b=g(q);print('@@',q,c,len(b),b.decode()[:700].replace('\n',' '))
    except Exception as e:print('@@',q,e)

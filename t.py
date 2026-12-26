import json,math,urllib.request as u,urllib.error
def g(q,o=True):
    r=u.Request(q,headers={'Origin':'https://chriskramers100-gif.github.io','User-Agent':'Mozilla/5.0 hakuba-app-test'})
    try:
        with u.urlopen(r,timeout=30) as x: b=x.read();return x.status,x.headers.get('access-control-allow-origin'),x.headers.get('content-type'),x.headers.get('cross-origin-resource-policy'),b
    except urllib.error.HTTPError as e: return e.code,None,None,None,b''
def p(*a): print('@@',*a)
B='https://www.jma.go.jp/bosai/jmatile/data/'
T={}
for n in ('nowc/targetTimes_N1.json','nowc/targetTimes_N2.json','nowc/targetTimes_N3.json','rasrf/targetTimes.json','snow/targetTimes.json'):
    s=g(B+n);p(n,s[:4],len(s[4]))
    if s[0]==200:
        T[n]=json.loads(s[4]);L=T[n];p(len(L),L[0],L[-1])
def t(z): 
    la,lo=36.70,137.84;n=2**z;return int((lo+180)/360*n),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
f=T['nowc/targetTimes_N1.json'][0];h=T['nowc/targetTimes_N2.json'][0]
for z in range(5,13):
    x,y=t(z)
    for w in (f,h):
        s=g(f"{B}nowc/{w['basetime']}/none/{w['validtime']}/surf/hrpns/{z}/{x}/{y}.png");p('hrpns',z,s[:4],len(s[4]))
    s=g(f"https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png");p('gsi',z,s[:4],len(s[4]))
seen=[]
for w in T.get('rasrf/targetTimes.json',[])[:3]: p('rasrf',w)
s=g('https://api.rainviewer.com/public/weather-maps.json');p('rv',s[:4],s[4][:300])
s=g('https://www.jma.go.jp/robots.txt');p('robots',s[0],s[4][:400])

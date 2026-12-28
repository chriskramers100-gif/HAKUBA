import urllib.request as u,urllib.error,re,time
S=u.urlopen('https://chriskramers100-gif.github.io/HAKUBA/').read().decode()
q=re.search(r'&hourly=[^`]+',S)[0]
for la,lo,el in((36.703,137.838,1400),(36.785,137.885,1200)):
    l=f'https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&elevation={el}'+q
    try:
        with u.urlopen(l,timeout=30) as r:b=r.read();print('@@',r.status,len(b),r.headers.get('access-control-allow-origin'))
    except urllib.error.HTTPError as e:print('@@',e.code,e.read()[:300])
    except Exception as e:print('@@',e)

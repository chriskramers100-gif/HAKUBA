import json,re,urllib.request as u,urllib.error
def g(q,n=3000000):
    try:
        with u.urlopen(u.Request(q,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) hakuba-app','Accept-Language':'en'}),timeout=30) as r:return r.status,r.read(n).decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,''
    except Exception as e:return 0,str(e)[:80]
p=lambda *a:print('@@',*a)

for v in ['OCg2s_pgl0Q','p7wHPjWmDSc','4F0Y_9SO3-0','XY9csaIZJsc']:
    s,b=g(f'https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={v}');p(v,s,b[:400])
s,h=g('https://www.happo-one.jp/gelande/livecamera')
for m in re.finditer(r'<iframe[^>]*>|youtu[^"\'\s<]{0,120}|<img[^>]*(?:cam|live)[^>]*>|src="[^"]*(?:live|cam)[^"]*"',h):p('happo',m[0][:230])
s,h=g('http://www.jiigatake.com/')
for m in re.finditer(r'live_stream[^"\'\s<]{0,120}',h):p('jii',m[0],'<<',re.sub(r'\s+',' ',re.sub(r'<[^>]*>?',' ',h[max(0,m.start()-900):m.start()]))[-90:])
s,h=g('https://www.hakunori.com/')
for m in re.finditer(r'[^"\']*(?:livecam|live|camera)[^"\']*',h):p('nori',m[0][:160].replace('\n',' '))
s,h=g('https://www.hgp.co.jp/cortina/ski/live/')
for m in re.finditer(r'<(?:iframe|img|video|source|script)[^>]*>',h):p('cor',m[0][:200])
s,h=g('https://www.vill.hakuba.nagano.jp/livecam/list.php?id=5')
for m in re.finditer(r'youtube[^"\'\s<]{0,80}',h):p('vill',m[0])

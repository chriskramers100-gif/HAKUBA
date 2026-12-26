import json,re,urllib.request as u,urllib.error
def g(q,n=3000000):
    try:
        with u.urlopen(u.Request(q,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) hakuba-app','Accept-Language':'en'}),timeout=30) as r:return r.status,r.read(n).decode('utf-8','replace')
    except urllib.error.HTTPError as e:return e.code,''
    except Exception as e:return 0,str(e)[:80]
p=lambda *a:print('@@',*a)
V='SOUN3HgDiSU A9Ppm0hZ9js Bvd_ywu_GXo 9ej1bDX8Kd8 hMY3VnL4Pyk 21HCv58C99o BHo4tHKIDow e3EliJKC6z8 nzJj0EZxMqg YeaSn08yzdA XuxdWTzEn8s XY9csaIZJsc 4F0Y_9SO3-0 2yuXHxRIBBY'.split()
for v in V:
    s,b=g(f'https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={v}');j=json.loads(b) if s==200 else {}
    s2,h=g(f'https://www.youtube.com/watch?v={v}')
    p(v,s,j.get('title'),'|',j.get('author_name'),j.get('author_url'),'| live',re.findall(r'"isLiveNow":(\w+)',h)[:1],'embed',re.findall(r'"playableInEmbed":(\w+)',h)[:1],'status',re.findall(r'"playabilityStatus":\{"status":"(\w+)"',h)[:1])
for q in ['https://www.happo-one.jp/gelande/livecamera','https://www.hakubaescal.com/winter/live/','https://www.hakubagoryu.jp/live-camera/','https://www.vill.hakuba.nagano.jp/livecam/list.php?id=5','https://www.vill.hakuba.nagano.jp/livecam/list.php?id=7','https://www.tsugaike.gr.jp/livecamera','https://www.hgp.co.jp/cortina/ski/live/','https://www.kashimayari.net/snow/fields/','https://sanosaka.jp/','http://www.jiigatake.com/','https://www.hakunori.com/en/','https://www.hakunori.com/','https://www.hakuba47.co.jp/winter/en/']:
    s,h=g(q);p(q,s,len(h))
    for m in re.finditer(r'(?:embed/|watch\?v=|youtu\.be/|/vi/|live/)([\w-]{11})(?![\w-])',h):p('   yt',m[1],'<<',re.sub(r'\s+',' ',re.sub(r'<[^>]*>?',' ',h[max(0,m.start()-500):m.start()]))[-70:])
    for m in re.findall(r'https?://livecam[^"\'\s>]+',h)[:6]:p('   img',m)
s,h=g('https://livecam-web.vill.otari.nagano.jp/');p('otari',s,re.sub(r'<[^>]+>',' ',h)[:300].replace('\n',' '))
s,h=g('https://www.youtube.com/robots.txt');p('yt robots',h[:300].replace('\n',' '))

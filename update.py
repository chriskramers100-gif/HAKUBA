"""Leest sneeuwhoogte en liftstatus van hakubavalley.com en schrijft site/data.json."""
import datetime as dt, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
BASE = os.environ.get("HV_BASE", "https://www.hakubavalley.com/en/weather_en/")
IDS = "happo goryu hakuba47 tsugaike iwatake cortina norikura sanosaka kashimayari jiigatake".split()
DATE = re.compile(r"(20\d\d)/(\d\d)/(\d\d)\s+(\d\d:\d\d)")
JST = dt.timezone(dt.timedelta(hours=9))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "hakuba-sneeuw-app/1.0 (persoonlijk gebruik, 1x per uur)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def num(s, lo, hi):
    m = re.search(r"-?\d+(?:\.\d+)?", s.replace("−", "-"))
    v = float(m[0]) if m else None
    return round(v) if v is not None and lo <= v <= hi else None

def tables(page):
    page = re.sub(r"(?s)<!--.*?-->|<script.*?</script>", "", page)
    for m in re.finditer(r"(?s)<table.*?</table>", page):
        rows = [[text(c) for c in re.findall(r"(?s)<t[hd]\b[^>]*>(.*?)</t[hd]>", r)]
                for r in re.findall(r"(?s)<tr\b.*?</tr>", m[0])]
        d = DATE.findall(page[:m.start()])
        yield [r for r in rows if r], ("%s-%s-%s %s" % d[-1] if d else None)

def biggest(v):
    v = [x for x in v if x is not None]
    return max(v) if v else None

def parse(page):
    out = {}
    for rows, when in tables(page):
        if not rows:
            continue
        head = " ".join(rows[0]).lower()
        if "snow depth" in head and "depth" not in out:
            col = {k: next((i for i, h in enumerate(rows[0]) if k in h.lower()), None)
                   for k in ("temperature", "snow depth", "today", "condition")}
            body = [r for r in rows[1:] if len(r) == len(rows[0])]
            def vals(k, lo, hi):
                return [num(r[col[k]], lo, hi) for r in body] if col[k] is not None else []
            out.update(depth=biggest(vals("snow depth", 0, 900)), fresh=biggest(vals("today", 0, 300)),
                       temp=next((x for x in vals("temperature", -40, 35) if x is not None), None),
                       cond=next((r[col["condition"]] for r in body if col["condition"] is not None and r[col["condition"]]), None), t=when)
        elif "lift name" in head and "lifts" not in out:
            out["lifts"] = [{"n": r[0], "s": r[1].upper()} for r in rows[1:]
                            if len(r) >= 2 and r[0] and r[1] and not re.search(r"(Night|Sunrise) Ski", r[0])]
            out["lt"] = when
    if "depth" not in out and not out.get("lifts"):
        raise ValueError("geen tabellen herkend")
    return out

def statuses(page):
    words = {"most courses open": "Grotendeels open", "partially open": "Deels open", "temporarily closed": "Tijdelijk dicht",
             "before opening": "Seizoen nog niet gestart", "all courses open": "Alles open", "closed": "Dicht"}
    res = {}
    for m in re.finditer(r'(?s)<a\b[^>]*detail_(\w+?)_en[^>]*>(.*?)</a>', page):
        part = text(m[2]).lower()
        hit = [nl for w, nl in words.items() if w in part]   # langste omschrijvingen staan vooraan
        if hit and m[1] in IDS and "snow depth" in part:
            res.setdefault(m[1], hit[0])
    return res

# Webcams: gebied, naam, bekend YouTube-adres, officiële pagina en de tekst die daar vlak voor de speler staat.
G, K = "https://www.hakubagoryu.jp/live-camera/", "https://www.kashimayari.net/snow/fields/"
H = "https://www.happo-one.jp/gelande/livecamera"
CAMS = [
    ("happo", "Usagidaira, halverwege de berg", "9ej1bDX8Kd8", H, None),
    ("happo", "Gondelstation", "hMY3VnL4Pyk", H, None),
    ("happo", "Uitzicht op Happo-One", "21HCv58C99o", H, None),
    ("happo", "Parkeerplaats 3", "BHo4tHKIDow", H, None),
    ("goryu", "Gondelstation Toomi", "Bvd_ywu_GXo", G, "ゴンドラとおみ駅"),
    ("goryu", "Iimori", "OCg2s_pgl0Q", G, "いいもりベースセンター"),
    ("goryu", "Ingang Escal Plaza", "A9Ppm0hZ9js", G, "エスカルプラザ玄関"),
    ("goryu", "Parkeerplaats 2", "SOUN3HgDiSU", G, "第2駐車場"),
    ("hakuba47", "Pistes Hakuba47", "nzJj0EZxMqg", None, None),
    ("iwatake", "Pistes Iwatake", "e3EliJKC6z8", None, None),
    ("tsugaike", "Centrale parkeerplaats", "2yuXHxRIBBY", "https://www.tsugaike.gr.jp/livecamera", "中央駐車場"),
    ("sanosaka", "Pistes Sanosaka", "XuxdWTzEn8s", "https://sanosaka.jp/", None),
    ("kashimayari", "Top van de berg", "p7wHPjWmDSc", K, "ライブカメラ：山頂"),
    ("kashimayari", "Centrale piste", "4F0Y_9SO3-0", K, "ライブカメラ：中央ゲレンデ"),
]

def video(vid):
    """Geeft de titel als de video bestaat en buiten YouTube afgespeeld mag worden."""
    d = json.loads(get("https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=" + vid))
    return d.get("title") if d.get("author_name") else None

def webcams(old):
    pages, out = {}, {}
    prev = {(i, c["n"]): c["v"] for i, cs in old.items() for c in cs}
    for area, name, vid, page, mark in CAMS:
        tries = [prev.get((area, name)), vid]
        if page and mark:
            try:
                if page not in pages:
                    pages[page] = ""   # bij een storing niet voor elke camera opnieuw wachten
                    pages[page] = get(page)
                p = pages[page]
                at = p.rfind(mark)
                m = re.search(r"(?:embed/|watch\?v=|youtu\.be/)([\w-]{11})(?![\w-])", p[at:at + 3000]) if at >= 0 else None
                if m:
                    tries.insert(0, m[1])
            except Exception as e:
                print("Camerapagina mislukt:", page, e)
        for v in dict.fromkeys(t for t in tries if t):
            try:
                if video(v):
                    out.setdefault(area, []).append({"n": name, "v": v}); break
            except urllib.error.HTTPError as e:
                if e.code not in (400, 401, 403, 404):   # storing bij YouTube: camera laten staan
                    out.setdefault(area, []).append({"n": name, "v": v}); break
            except Exception:
                out.setdefault(area, []).append({"n": name, "v": v}); break
        else:
            print("Camera niet beschikbaar:", area, name)
        time.sleep(float(os.environ.get("PAUSE", "2")) / 4)
    return out

# Reserve voor de app: als de telefoon Open-Meteo niet kan bereiken, leest hij site/weer.json.
UUR = "temperature_2m,snowfall,snow_depth,wind_gusts_10m,wind_speed_10m,weather_code,cloud_cover_low"
DAG = "weather_code,rain_sum,snowfall_sum,temperature_2m_max,temperature_2m_min,wind_gusts_10m_max,wind_speed_10m_max"

def weather():
    """Haalt het weer voor alle gebieden in een keer op; lukt dat niet, dan blijft de vorige reserve staan."""
    try:
        # dezelfde plekken als de app zelf gebruikt
        plek = {m[0]: m[1:] for m in re.findall(r"\['(\w+)','[^']+',([\d.]+),([\d.]+),(\d+)\]", open("site/index.html", encoding="utf-8").read())}
        la, lo, el = (",".join(plek[i][k] for i in IDS) for k in range(3))
        q = (f"https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&elevation={el}&hourly={UUR}&daily={DAG}"
             "&timezone=Asia%2FTokyo&past_days=2&forecast_days=8")
        try:
            js = json.loads(get(q))
        except Exception as e:
            print("Weer, tweede poging:", e); time.sleep(20); js = json.loads(get(q))
        if len(js) != len(IDS) or not all(len(j["hourly"]["time"]) > 100 for j in js):
            raise ValueError("onvolledig antwoord")
        out = {"at": int(time.time() * 1000), "w": {i: {"hourly": j["hourly"], "daily": j["daily"]} for i, j in zip(IDS, js)}}
        print("Weer opgehaald")
    except Exception as e:
        print("Weer mislukt:", e)
        try:
            out = json.loads(get(os.environ["OLD_DATA"].replace("data.json", "weer.json")))
        except Exception as e2:
            print("Geen vorige reserve:", e2); return
    json.dump(out, open("site/weer.json", "w"), separators=(",", ":"))

def main():
    old = {}; cams = {}
    try:
        d = json.loads(get(os.environ["OLD_DATA"])); old = d["resorts"]; cams = d.get("cams", {})
    except Exception as e:
        print("Geen vorige gegevens:", e)
    try:
        st = statuses(get(BASE))
    except Exception as e:
        st = {}; print("Overzicht mislukt:", e)
    now = dt.datetime.now(JST).strftime("%Y-%m-%d %H:%M"); res = {}; good = 0
    for i in IDS:
        prev = old.get(i, {})
        try:
            page = get(f"{BASE}detail_{i}_en/"); r = parse(page); r["checked"] = now; r["status"] = st.get(i)
            n = sum(l["s"] in ("OPEN", "OPERATION SLOWED") for l in r.get("lifts", []))
            same = prev.get("peakDay") == now[:10]
            m = re.search(r'(?s)<a\b[^>]*href="([^"]+)"[^>]*>(?:(?!</a>).)*?SLOPE MAP', page)
            if m:
                r["map"] = urllib.parse.quote(html.unescape(m[1]), safe=":/?&=%#+")
            # laatste skidag met open liften, voor het advies in de vroege ochtend
            if not same and prev.get("peak"):
                r.update(lastPeak=prev["peak"], lastPeakDay=prev.get("peakDay"))
            elif prev.get("lastPeak"):
                r.update(lastPeak=prev["lastPeak"], lastPeakDay=prev.get("lastPeakDay"))
            r.update(open=n, total=len(r.get("lifts", [])), peakDay=now[:10], since=prev.get("since", now) if same else now, peak=max(n, prev.get("peak", 0) if same else 0))
            res[i] = r; good += 1
        except Exception as e:
            print(i, "mislukt:", e)
            if prev: res[i] = prev
        time.sleep(float(os.environ.get("PAUSE", "2")))
    if not good:
        sys.exit("Niets kunnen uitlezen; de vorige versie blijft online staan.")
    try:
        cams = webcams(cams)
    except Exception as e:
        print("Webcams mislukt:", e)
    print(sum(map(len, cams.values())), "webcams")
    json.dump({"checked": now, "resorts": res, "cams": cams}, open("site/data.json", "w"), ensure_ascii=False)
    print(good, "van", len(IDS), "gebieden bijgewerkt")

if __name__ == "__main__":
    weather()
    main()

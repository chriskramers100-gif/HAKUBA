"""Leest sneeuwhoogte en liftstatus van hakubavalley.com en schrijft site/data.json."""
import datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request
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
                            if len(r) >= 2 and r[1] and not re.search(r"(Night|Sunrise) Ski", r[0])]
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

def main():
    old = {}
    try:
        old = json.loads(get(os.environ["OLD_DATA"]))["resorts"]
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
    json.dump({"checked": now, "resorts": res}, open("site/data.json", "w"), ensure_ascii=False)
    print(good, "van", len(IDS), "gebieden bijgewerkt")

if __name__ == "__main__":
    main()

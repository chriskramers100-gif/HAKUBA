import json,re,time,urllib.request as u,urllib.error
R=re.findall(r"\['(\w+)','[^']+',([\d.]+),([\d.]+),(\d+)\]",open('site/index.html').read())
la,lo,el=[",".join(r[i] for r in R) for i in (1,2,3)]
for m in "best_match jma_seamless jma_msm ecmwf_ifs ecmwf_ifs025 icon_seamless gfs_seamless ukmo_seamless meteofrance_seamless".split():
    q=f"https://api.open-meteo.com/v1/forecast?latitude={la}&longitude={lo}&elevation={el}&daily=weather_code,snowfall_sum,temperature_2m_max,wind_gusts_10m_max,rain_sum&hourly=snowfall,snow_depth&timezone=Asia%2FTokyo&forecast_days=8&models={m}"
    try: J=json.load(u.urlopen(q,timeout=40))
    except urllib.error.HTTPError as e: print("@@",m,"ERR",e.read()[:200]);continue
    print("@@",m)
    for r,j in zip(R,J):
        d=j['daily'];print("@@  ",r[0],j['latitude'],j['longitude'],d['snowfall_sum'],'wc',d['weather_code'][:7],'g',d['wind_gusts_10m_max'][:2],'sd',j['hourly']['snow_depth'][9])
    time.sleep(2)

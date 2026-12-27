import json,urllib.request as u,urllib.error,time
def g(m,v):
    q=f"https://api.open-meteo.com/v1/forecast?latitude=36.703,36.76,36.637&longitude=137.838,137.872,137.845&elevation=1400,1400,1000&hourly={v}&timezone=Asia%2FTokyo&forecast_days=3"+(f"&models={m}" if m else "")
    try:return json.load(u.urlopen(q,timeout=40))
    except urllib.error.HTTPError as e:return e.read()[:200]
V="visibility,cloud_cover,cloud_cover_low,cloud_cover_mid,relative_humidity_2m,snowfall,weather_code,wind_speed_10m,is_day,freezing_level_height"
for m in ["","jma_seamless","gfs_seamless","ecmwf_ifs","icon_seamless"]:
    J=g(m,V);print("@@",m or "best")
    if isinstance(J,bytes):print("@@",J);continue
    for j in J[:2]:
        h=j["hourly"]
        for k in V.split(","):print("@@  ",k,[h[k][i] for i in range(6,42,3)])
    time.sleep(2)

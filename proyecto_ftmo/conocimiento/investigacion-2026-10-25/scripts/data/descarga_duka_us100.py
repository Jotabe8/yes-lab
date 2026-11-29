"""Descarga US100 (USATECHIDXUSD) M1 bid+ask de Dukascopy, 2018-01-01 -> 2022-12-31,
y lo guarda en hora de servidor FTMO (America/New_York + 7h) con spread en centesimas.
Uso (Anaconda Prompt):  python descarga_duka_us100.py
Salida: US100_M1_DUKA_2018_2022.csv en esta carpeta. Tarda ~20-40 min. Si se corta, relanzalo: continua donde lo dejo (cache en duka_cache)."""
import urllib.request, lzma, struct, datetime as dt, concurrent.futures as cf, sys, os
import pandas as pd, numpy as np
INST="USATECHIDXUSD"; START=dt.date(2018,1,1); END=dt.date(2022,12,31)
URL="https://datafeed.dukascopy.com/datafeed/{i}/{y:04d}/{m:02d}/{d:02d}/{side}_candles_min_1.bi5"
try:
    import requests
except ImportError:
    requests=None
SES=requests.Session() if requests else None
HDR={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)","Referer":"https://www.dukascopy.com/"}
def fetch(u):
    if SES:
        r=SES.get(u,headers=HDR,timeout=30); return r.status_code,r.content
    try:
        return 200,urllib.request.urlopen(urllib.request.Request(u,headers=HDR),timeout=30).read()
    except urllib.error.HTTPError as e:
        return e.code,b""
import time as _time
CACHE="duka_cache"; os.makedirs(CACHE,exist_ok=True)
def get(day,side):
    cf_=os.path.join(CACHE,f"{day:%Y%m%d}_{side}.npy")
    if os.path.exists(cf_):
        a=np.load(cf_); return a if a.size else None
    u=URL.format(i=INST,y=day.year,m=day.month-1,d=day.day,side=side)
    err=""; wait=2
    for k in range(10):
        try:
            code,raw=fetch(u)
            if code==404:
                np.save(cf_,np.empty(0)); return None
            if code in (429,503,502,500):
                err=f"HTTP {code}"; _time.sleep(wait); wait=min(wait*2,60); continue
            if code!=200: err=f"HTTP {code}"; continue
            if not raw:
                np.save(cf_,np.empty(0)); return None
            b=lzma.decompress(raw); n=len(b)//24
            a=np.array(struct.unpack(">"+"iiiiif"*n,b[:n*24])).reshape(n,6)
            np.save(cf_,a); _time.sleep(0.15); return a
        except Exception as e:
            err=f"{type(e).__name__}: {str(e)[:150]}"; _time.sleep(wait); wait=min(wait*2,60)
    print("FALLO",u,"->",err,flush=True); return None
def day_job(day):
    if day.weekday()==5: return None
    b=get(day,"BID"); a=get(day,"ASK")
    if b is None or a is None or len(b)==0: return None
    base=pd.Timestamp(day,tz="UTC")
    t=base+pd.to_timedelta(b[:,0],unit="s")
    df=pd.DataFrame({"t":t,"o":b[:,1],"c":b[:,2],"l":b[:,3],"h":b[:,4],"v":b[:,5],"ac":a[:len(b),2]})
    return df[df.v>0]
print("Prueba de conexion (3 jun 2019)...",flush=True)
_t=get(dt.date(2019,6,3),"BID")
if _t is None:
    print("No se puede descargar. Copia el error de arriba y pasaselo a Claude."); sys.exit(1)
print("Conexion OK:",len(_t),"velas",flush=True)
days=[START+dt.timedelta(i) for i in range((END-START).days+1)]
parts=[]
with cf.ThreadPoolExecutor(1) as ex:
    for i,r in enumerate(ex.map(day_job,days)):
        if r is not None: parts.append(r)
        if i%25==0: print(days[i],len(parts),"dias con datos",flush=True)
df=pd.concat(parts).sort_values("t")
med=df.c.median(); div=1000.0 if med>1e6 else (100.0 if med>1e5 else 1.0)
for k in ["o","h","l","c","ac"]: df[k]=df[k]/div
srv=df.t.dt.tz_convert("America/New_York").dt.tz_localize(None)+pd.Timedelta(hours=7)
out=pd.DataFrame({"time":srv,"open":df.o,"high":df.h,"low":df.l,"close":df.c,
                  "tick_volume":df.v.round().astype(int),"spread":((df.ac-df.c).clip(lower=0)*100).round().astype(int)})
out.to_csv("US100_M1_DUKA_2018_2022.csv",index=False)
print("OK",len(out),"filas",out.time.min(),"->",out.time.max(),"divisor",div,"precio mediano",round(out.close.median(),1))

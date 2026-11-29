"""Descarga M1 bid+ask de Dukascopy: Nikkei 225 (JPNIDXJPY) , Hang Seng (HKGIDXHKD) y ASX 200 (AUSIDXAUD), 2018-01-01 -> ayer.
Uso (Anaconda Prompt):  python descarga_duka_indices.py
Reanudable: si se corta, relanzalo y sigue donde lo dejo (cache en duka_cache_<INSTR>).
Salida por instrumento: <INSTR>_M1_DUKA.csv  (hora servidor FTMO = Nueva York + 7h; spread en precio)."""
import urllib.request, lzma, struct, datetime as dt, concurrent.futures as cf, sys, os, time
import pandas as pd, numpy as np
try:
    import requests; SES=requests.Session()
except ImportError:
    SES=None
INSTRS={"USA500IDXUSD":1000.0,"USA30IDXUSD":1000.0,"USSC2000IDXUSD":1000.0,"GBRIDXGBP":1000.0,"EUSIDXEUR":1000.0,"FRAIDXEUR":1000.0,"ESPIDXEUR":1000.0,"NLDIDXEUR":1000.0}
START=dt.date(2018,1,1); END=dt.date.today()-dt.timedelta(days=1)
URL="https://datafeed.dukascopy.com/datafeed/{i}/{y:04d}/{m:02d}/{d:02d}/{side}_candles_min_1.bi5"
HDR={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)","Referer":"https://www.dukascopy.com/"}
def fetch(u):
    if SES:
        r=SES.get(u,headers=HDR,timeout=30); return r.status_code,r.content
    try: return 200,urllib.request.urlopen(urllib.request.Request(u,headers=HDR),timeout=30).read()
    except urllib.error.HTTPError as e: return e.code,b""
def get(inst,day,side):
    cache=f"duka_cache_{inst}"; os.makedirs(cache,exist_ok=True)
    cf_=os.path.join(cache,f"{day:%Y%m%d}_{side}.npy")
    if os.path.exists(cf_):
        a=np.load(cf_); return a if a.size else None
    u=URL.format(i=inst,y=day.year,m=day.month-1,d=day.day,side=side); err=""; wait=2
    for k in range(10):
        try:
            code,raw=fetch(u)
            if code==404 or (code==200 and not raw): np.save(cf_,np.empty(0)); return None
            if code!=200: err=f"HTTP {code}"; time.sleep(wait); wait=min(wait*2,60); continue
            b=lzma.decompress(raw); n=len(b)//24
            a=np.array(struct.unpack(">"+"iiiiif"*n,b[:n*24])).reshape(n,6)
            np.save(cf_,a); time.sleep(0.05); return a
        except Exception as e:
            err=f"{type(e).__name__}: {str(e)[:120]}"; time.sleep(wait); wait=min(wait*2,60)
    print("FALLO",inst,day,side,"->",err,flush=True); return None
def day_job(args):
    inst,day=args
    if day.weekday()==5: return None
    b=get(inst,day,"BID"); a=get(inst,day,"ASK")
    if b is None or a is None or len(b)==0: return None
    n=min(len(a),len(b)); b=b[:n]; a=a[:n]
    t=pd.Timestamp(day,tz="UTC")+pd.to_timedelta(b[:,0],unit="s")
    df=pd.DataFrame({"t":t,"o":b[:,1],"c":b[:,2],"l":b[:,3],"h":b[:,4],"v":b[:,5],"ac":a[:,2]})
    return df[df.v>0]
for inst,div in INSTRS.items():
    out=f"{inst}_M1_DUKA.csv"
    if os.path.exists(out): print(inst,"ya existe, salto"); continue
    print("=====",inst,flush=True)
    days=[START+dt.timedelta(i) for i in range((END-START).days+1)]
    parts=[]
    with cf.ThreadPoolExecutor(2) as ex:
        for i,r in enumerate(ex.map(day_job,[(inst,d) for d in days])):
            if r is not None: parts.append(r)
            if i%50==0: print(inst,days[i],len(parts),"dias",flush=True)
    df=pd.concat(parts).sort_values("t")
    for k in ["o","h","l","c","ac"]: df[k]=df[k]/div
    srv=df.t.dt.tz_convert("America/New_York").dt.tz_localize(None)+pd.Timedelta(hours=7)
    o=pd.DataFrame({"time":srv,"open":df.o,"high":df.h,"low":df.l,"close":df.c,"spread":(df.ac-df.c).clip(lower=0)})
    o.to_csv(out,index=False)
    print("OK",inst,len(o),"filas",o.time.min(),"->",o.time.max(),"precio mediano",round(o.close.median(),4),flush=True)
print("TODO TERMINADO")

"""Velas DIARIAS de Dukascopy (BID) 2010 -> hoy para el universo de trend following.
Uso (Anaconda Prompt): python descarga_duka_d1.py      (unos minutos; reanudable)
Salida: carpeta D1\<INSTR>.csv (fecha UTC, open, high, low, close). Los que Dukascopy no tenga se saltan."""
import lzma, struct, datetime as dt, os, time, numpy as np, pandas as pd
try:
    import requests; SES=requests.Session()
except ImportError:
    SES=None; import urllib.request
INSTR=["LIGHTCMDUSD","BRENTCMDUSD","GASCMDUSD","XAGUSD","XAUUSD","COPPERCMDUSD",
       "DEUIDXEUR","JPNIDXJPY","EUSIDXEUR","FRAIDXEUR","GBRIDXGBP","AUSIDXAUD","HKGIDXHKD",
       "USA500IDXUSD","USA30IDXUSD","USATECHIDXUSD","USSC2000IDXUSD",
       "BTCUSD","ETHUSD","SOYBEANCMDUSX","WHEATCMDUSX","SUGARCMDUSD","COCOACMDUSD","COFFEECMDUSX","COTTONCMDUSX",
       "EURUSD","GBPUSD","USDJPY","AUDUSD","USDCAD","USDCHF","NZDUSD"]
HDR={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64)","Referer":"https://www.dukascopy.com/"}
def fetch(u):
    if SES: r=SES.get(u,headers=HDR,timeout=30); return r.status_code,r.content
    try: return 200,urllib.request.urlopen(urllib.request.Request(u,headers=HDR),timeout=30).read()
    except Exception as e: return getattr(e,"code",0),b""
os.makedirs("D1",exist_ok=True); os.makedirs("D1/cache",exist_ok=True)
for inst in INSTR:
    out=f"D1/{inst}.csv"
    if os.path.exists(out): print(inst,"ya existe"); continue
    rows=[]
    for y in range(2010,dt.date.today().year+1):
        cf=f"D1/cache/{inst}_{y}.npy"
        if os.path.exists(cf): a=np.load(cf)
        else:
            u=f"https://datafeed.dukascopy.com/datafeed/{inst}/{y}/BID_candles_day_1.bi5"; a=np.empty(0); wait=2
            for k in range(8):
                try:
                    code,raw=fetch(u)
                    if code==404 or (code==200 and not raw): break
                    if code!=200: time.sleep(wait); wait=min(wait*2,60); continue
                    b=lzma.decompress(raw); n=len(b)//24
                    a=np.array(struct.unpack(">"+"iiiiif"*n,b[:n*24])).reshape(n,6); break
                except Exception as e:
                    time.sleep(wait); wait=min(wait*2,60)
            np.save(cf,a); time.sleep(0.1)
        if a.size:
            t=pd.Timestamp(f"{y}-01-01")+pd.to_timedelta(a[:,0],unit="s")
            rows.append(pd.DataFrame({"date":t,"open":a[:,1],"close":a[:,2],"low":a[:,3],"high":a[:,4],"vol":a[:,5]}))
    if rows:
        d=pd.concat(rows); d=d[d.vol>0]; d.to_csv(out,index=False)
        print("OK",inst,len(d),"dias",d.date.min().date(),"->",d.date.max().date(),flush=True)
    else:
        print("SIN DATOS",inst,flush=True)
print("TODO TERMINADO")

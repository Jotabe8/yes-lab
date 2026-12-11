# Bateria de logicas no-ORB. Datos M1 en hora servidor FTMO (NY+7). Todo en R.
import numpy as np, pandas as pd, pickle, os, itertools
HC=0.05
SESS={"GER40":("Europe/Berlin",9*60,17*60+25),"XAUUSD":("Europe/London",8*60,17*60),
      "EURUSD":("Europe/London",8*60,17*60),"GBPUSD":("Europe/London",8*60,17*60),"USDJPY":("Europe/London",8*60,17*60),
      "JPNIDXJPY":("Asia/Tokyo",9*60,15*60),"HKGIDXHKD":("Asia/Hong_Kong",9*60+30,15*60+55),"AUSIDXAUD":("Australia/Sydney",10*60,15*60+55),
      "USA500IDXUSD":("America/New_York",9*60+30,15*60+30),"USA30IDXUSD":("America/New_York",9*60+30,15*60+30),"USSC2000IDXUSD":("America/New_York",9*60+30,15*60+30),
      "GBRIDXGBP":("Europe/London",8*60,16*60+25),"EUSIDXEUR":("Europe/Berlin",9*60,17*60+25),"FRAIDXEUR":("Europe/Berlin",9*60,17*60+25),
      "ESPIDXEUR":("Europe/Berlin",9*60,17*60+25),"NLDIDXEUR":("Europe/Berlin",9*60,17*60+25)}
def load_m1(inst):
    if inst=="GER40":
        m=pd.read_pickle(os.path.expandvars("$HOME/work/ger/GER40_M1.pkl")); m["spread"]=m.spread*0.01
    else:
        m=pd.read_csv(f"../data/{inst}_M1_DUKA.csv",parse_dates=["time"]).set_index("time")
    return m[["open","high","low","close","spread"]]
def build_days(inst):
    cache=os.path.expandvars(f"$HOME/work/days_{inst}.pkl")
    if os.path.exists(cache): return pickle.load(open(cache,"rb"))
    tz,s,e=SESS[inst]; m=load_m1(inst)
    m["d"]=m.index.normalize()
    g=m.groupby("d").agg(o=("open","first"),h=("high","max"),l=("low","min"),c=("close","last"),n=("open","size")); g=g[g.n>300]
    pc=g.c.shift(1); tr=np.maximum(g.h-g.l,np.maximum((g.h-pc).abs(),(g.l-pc).abs())); atr=tr.rolling(14).mean().shift(1)
    ny=(m.index-pd.Timedelta(hours=7)).tz_localize("America/New_York",ambiguous="NaT",nonexistent="NaT")
    loc=ny.tz_convert(tz); m["lm"]=loc.hour*60+loc.minute; m["ld"]=loc.normalize().tz_localize(None)
    sess=m[(m.lm>=s)&(m.lm<e)]
    days={}; prevc=None
    for d,sub in sess.groupby("ld"):
        sd=sub.d.iloc[0]
        if prevc is not None and sd in atr.index and not np.isnan(atr[sd]) and sub.lm.iloc[0]<=s+2 and len(sub)>(e-s)*0.8:
            days[d]=dict(m=sub.lm.values-s,o=sub.open.values,h=sub.high.values,l=sub.low.values,c=sub.close.values,sp=sub.spread.values,atr=atr[sd],pc=prevc)
        prevc=sub.close.values[-1]
    pickle.dump(days,open(cache,"wb")); return days
def exit_sim(D,k,dr,ent,stop,tgt):
    """desde la barra k (entrada a la apertura de k): stop/objetivo intrabarra (stop primero), si no cierre de sesion"""
    h,l,o,c,sp=D["h"][k:],D["l"][k:],D["o"][k:],D["c"][k:],D["sp"][k:]
    if dr==1:
        hs=l<=stop; ht=(h>=tgt) if tgt is not None else np.zeros(len(h),bool)
    else:
        hs=(h+sp)>=stop; ht=((l+sp)<=tgt) if tgt is not None else np.zeros(len(h),bool)
    js=np.argmax(hs) if hs.any() else 10**9; jt=np.argmax(ht) if ht.any() else 10**9
    if js<=jt and js<10**9:
        px=stop if js==0 else (min(o[js],stop) if dr==1 else max(o[js]+sp[js],stop))
    elif jt<10**9: px=tgt if jt>0 else tgt
    else: px=c[-1] if dr==1 else c[-1]+sp[-1]
    return px
def fam_A(D,k=0.5,s=0.3,delay=60,tail=60):
    """reversion a la media de sesion (TWAP de precio tipico)"""
    m,h,l,c,o,sp=D["m"],D["h"],D["l"],D["c"],D["o"],D["sp"]; A=D["atr"]
    tw=np.cumsum((h+l+c)/3)/np.arange(1,len(c)+1)
    end=m[-1]-tail
    idx=np.where((m>=delay)&(m<=end))[0]
    dev=(c[idx]-tw[idx])/A
    hit=np.where(np.abs(dev)>=k)[0]
    if len(hit)==0: return None
    i=idx[hit[0]]; k1=i+1
    if k1>=len(c): return None
    dr=-1 if dev[hit[0]]>0 else 1
    ent=o[k1]+(sp[k1] if dr==1 else 0); R=s*A; stop=ent-dr*R; tgt=tw[i]
    if (tgt-ent)*dr<=0: return None
    px=exit_sim(D,k1,dr,ent,stop,tgt); return dr*(px-ent)/R
def fam_B(D,g=0.35,s=0.4,wait=0,tp=1.0):
    """fade del gap: apertura vs cierre de la sesion anterior; objetivo = cerrar tp*gap"""
    o,sp=D["o"],D["sp"]; A=D["atr"]; gap=(o[0]-D["pc"])/A
    if abs(gap)<g: return None
    k=np.searchsorted(D["m"],wait)
    if k>=len(o): return None
    dr=-1 if gap>0 else 1
    ent=o[k]+(sp[k] if dr==1 else 0); R=s*A; stop=ent-dr*R
    tgt=o[0]-tp*(o[0]-D["pc"])
    if (tgt-ent)*dr<=0: return None
    px=exit_sim(D,k,dr,ent,stop,tgt); return dr*(px-ent)/R
GRIDS={"A":[dict(k=k,s=s,delay=d) for k,s,d in itertools.product([0.3,0.5,0.7],[0.25,0.4],[30,90])],
       "B":[dict(g=g,s=s,wait=w) for g,s,w in itertools.product([0.2,0.35,0.5],[0.3,0.5],[0,15])]}
FAMS={"A":fam_A,"B":fam_B}
def run(days,fam,p): return [(d,x-HC) for d in sorted(days) for x in [FAMS[fam](days[d],**p)] if x is not None]
def stt(r):
    r=np.asarray(r); 
    if len(r)==0: return dict(n=0,pf=0,avg=0,dd=0)
    g=r[r>0].sum(); l=-r[r<0].sum(); eq=np.cumsum(r)
    return dict(n=len(r),pf=round(g/l,2) if l else 9,avg=round(r.mean(),3),dd=round((np.maximum.accumulate(eq)-eq).max(),1))
def battery(inst,split):
    days=build_days(inst); out=[]
    for fam,grid in GRIDS.items():
        for p in grid:
            t=pd.DataFrame(run(days,fam,p),columns=["d","R"])
            i=t[t.d<split].R; o=t[t.d>=split].R
            out.append(dict(inst=inst,fam=fam,**{k:v for k,v in p.items()},isn=len(i),isR=round(i.mean(),3) if len(i) else 0,oosn=len(o),oosR=round(o.mean(),3) if len(o) else 0,oosPF=stt(o)["pf"]))
    return pd.DataFrame(out),days
def fam_C(D,T=120,x=0.3,s=0.4):
    """momentum de media sesion: a T minutos, si el precio se ha movido > x*ATR desde la apertura, seguirlo hasta el cierre"""
    m,o,c,sp=D["m"],D["o"],D["c"],D["sp"]; A=D["atr"]
    k=np.searchsorted(m,T)
    if k>=len(o)-1: return None
    mv=(c[k-1]-o[0])/A
    if abs(mv)<x: return None
    dr=1 if mv>0 else -1
    ent=o[k]+(sp[k] if dr==1 else 0); R=s*A
    px=exit_sim(D,k,dr,ent,ent-dr*R,None); return dr*(px-ent)/R
FAMS["C"]=fam_C
GRIDS_C=[dict(T=T,x=x,s=s) for T,x,s in itertools.product([60,120,180],[0.15,0.3],[0.3,0.5])]

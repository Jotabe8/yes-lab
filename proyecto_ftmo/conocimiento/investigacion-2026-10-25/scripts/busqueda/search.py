# Buscador sistematico de reglas intradia. Retornos en unidades de ATR diario, netos de spread + 0,01 ATR de deslizamiento.
import pandas as pd, numpy as np, sys, itertools, pickle
SPLIT={"default":("2023-01-01","2024-01-01"),"GER40":("2023-07-01","2024-01-01")}   # IS < a, VAL [a,b), HOLDOUT >= b
def prep(inst):
    b=pd.read_pickle(f"bars30/{inst}.pkl"); b["d"]=b.index.normalize(); b["s"]=b.index.hour*2+b.index.minute//30
    days=sorted(b.d.unique()); di={d:i for i,d in enumerate(days)}; nd=len(days)
    O=np.full((nd,48),np.nan); C=O.copy(); SP=O.copy(); H=O.copy(); L=O.copy()
    ii=b.d.map(di).values; ss=b.s.values
    O[ii,ss]=b.open.values; C[ii,ss]=b.close.values; SP[ii,ss]=b.spread.values; H[ii,ss]=b.high.values; L[ii,ss]=b.low.values
    dh=np.nanmax(H,1); dl=np.nanmin(L,1)
    last=np.array([np.where(~np.isnan(C[i]))[0].max() if (~np.isnan(C[i])).any() else -1 for i in range(nd)])
    dc=np.array([C[i,last[i]] if last[i]>=0 else np.nan for i in range(nd)])
    pc=np.r_[np.nan,dc[:-1]]; ppc=np.r_[np.nan,np.nan,dc[:-2]]
    tr=np.fmax(dh-dl,np.fmax(np.abs(dh-pc),np.abs(dl-pc)))
    atr=pd.Series(tr).rolling(14).mean().shift(1).values
    return dict(days=pd.DatetimeIndex(days),O=O,C=C,SP=SP,last=last,pc=pc,ppc=ppc,atr=atr)
def run(inst):
    P=prep(inst); O,C,SP,atr,last=P["O"],P["C"],P["SP"],P["atr"],P["last"]; nd=len(atr)
    a,b=SPLIT.get(inst,SPLIT["default"]); yrs=P["days"]
    seg=np.where(yrs<a,0,np.where(yrs<b,1,2))
    A=atr[:,None]
    W={"b1":(C-O)/A,
       "b2":(C-np.c_[np.full(nd,np.nan),O[:,:-1]])/A,
       "b4":(C-np.c_[np.full((nd,3),np.nan),O[:,:-3]])/A,
       "day":(C-P["pc"][:,None])/A,
       "pd":np.repeat(((P["pc"]-P["ppc"])/atr)[:,None],48,1)}
    K={"b1":[0,0.05,0.1],"b2":[0,0.1,0.2],"b4":[0,0.15,0.3],"day":[0,0.25,0.5],"pd":[0,0.25,0.5]}
    Onext=np.c_[O[:,1:],np.full(nd,np.nan)]; SPn=np.c_[SP[:,1:],np.full(nd,np.nan)]
    rows=[]; store={}
    for h in [1,2,4,"eod"]:
        if h=="eod":
            Cexit=np.array([[C[i,last[i]] if last[i]>t+1 else np.nan for t in range(48)] for i in range(nd)])
        else:
            Cexit=np.c_[C[:,h:],np.full((nd,h),np.nan)]
            # salida en el mismo dia: ya garantizado por la matriz diaria
        move=(Cexit-Onext)/A
        cost=SPn/A+0.01
        for w,S in W.items():
            for k in K[w]:
                sig=np.where(np.abs(S)>k,np.sign(S),0)
                for dr in [1,-1]:
                    R=dr*sig*move-cost
                    R=np.where((sig!=0)&np.isfinite(R),R,np.nan)
                    for t in range(48):
                        x=R[:,t]
                        for sg in [0,1,2]:
                            pass
                        xi=x[seg==0]; xi=xi[np.isfinite(xi)]
                        if len(xi)<150: continue
                        mi=xi.mean(); ti=mi/xi.std()*np.sqrt(len(xi)) if xi.std()>0 else 0
                        xv=x[seg==1]; xv=xv[np.isfinite(xv)]
                        key=(inst,t,w,k,dr,h)
                        rows.append(key+(len(xi),mi,ti,len(xv),xv.mean() if len(xv) else np.nan))
                        store[key]=x
    df=pd.DataFrame(rows,columns=["inst","slot","win","k","dir","hold","n_is","m_is","t_is","n_val","m_val"])
    pickle.dump((df,store,seg,P["days"]),open(f"res_{inst}.pkl","wb"))
    return df
if __name__=="__main__":
    for inst in sys.argv[1:]:
        df=run(inst); print(inst,"reglas evaluadas:",len(df),"| t_is>3:",(df.t_is>3).sum(),"| t_is>4:",(df.t_is>4).sum(),flush=True)

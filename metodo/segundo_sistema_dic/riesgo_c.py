"""Riesgo de Centinela en la cuenta C (FTMO 2-Step 10K): fase 1 y fases 1+2 al 0,5/0,75/1/1,5 %, y suspensos a la vez con A (ORB v024 al 2 %).
Serie: Centinela Python 2012-26 con 0,5 pb por lado extra; bloques de 20 días; mezcla de ventaja 100/60/40/0 % (pesos 20/35/30/15)."""
import numpy as np, pandas as pd, sys
S=sys.argv[1] if len(sys.argv)>1 else "/mnt/user-data/uploads/Prop Firm Challenges/sentry"
o=pd.read_csv(f"{S}/01-ruido-limpio/ops_US100_trail.csv",parse_dates=["fecha"]); n=o.r-o.c-2*0.005/o["stop"]
v=pd.read_csv(f"{S}/10-comparacion-v024/v024_ops.csv",sep=";"); v["f"]=pd.to_datetime(v.Fecha,format="%Y.%m.%d")
W={1.0:.20,.6:.35,.4:.30,0.:.15}; BL=20; L=756; N=6000
def caminos(x,rng,I): return x[I]
def bloques(n,rng): k=rng.integers(0,n-BL,(N,L//BL+1)); return (k[:,:,None]+np.arange(BL)).reshape(N,-1)[:,:L]
def fase(z,act,obj):
    """z: N×L % diario; act: días con operación. Devuelve resultado (1 pasa, -1 suspende, 0 nada) y día."""
    s=np.cumsum(z,1); td=np.cumsum(act,1); ok=(s>=obj)&(td>=4); ko=(s<=-10)|(z<=-5)
    ia=np.where(ok.any(1),ok.argmax(1),10**6); ib=np.where(ko.any(1),ko.argmax(1),10**6)
    return np.where(ia<ib,1,np.where(ib<10**6,-1,0)),np.minimum(ia,ib)
def sim(dias,c,a=None,riesgos=(.5,.75,1.,1.5)):
    rng=np.random.default_rng(5); I=bloques(len(dias),rng); act=np.isfinite(c)[I]; out={}
    for r in riesgos:
        R=[]
        for k,w in W.items():
            x=np.where(np.isfinite(c),c-(1-k)*np.nanmean(c),0.)[I]*r
            res,d=fase(x,act,10)
            # fase 2 justo después (mismo camino)
            r2=np.zeros(N); d2=np.zeros(N)
            for i in np.flatnonzero(res==1):
                y=x[i,d[i]+1:]; ac=act[i,d[i]+1:]
                if len(y)<5: continue
                q,t=fase(y[None],ac[None],5); r2[i]=q[0]; d2[i]=d[i]+1+t[0]
            fa=None
            if a is not None:
                xa=np.where(np.isfinite(a),a-(1-k)*np.nanmean(a),0.)[I]*2.0; ra,_=fase(xa,np.isfinite(a)[I],10); fa=ra
            R.append((w,res,d,r2,d2,fa))
        g=lambda f: sum(w*f(res,d,r2,d2,fa) for w,res,d,r2,d2,fa in R)
        out[r]=dict(pasa_f1=g(lambda res,d,r2,d2,fa:(res==1).mean()),suspende_f1=g(lambda res,d,r2,d2,fa:(res==-1).mean()),
            meses_f1=g(lambda res,d,r2,d2,fa:np.median(d[res==1])/21),pasa_ambas=g(lambda res,d,r2,d2,fa:(r2==1).mean()),
            meses_ambas=g(lambda res,d,r2,d2,fa:np.median(d2[r2==1])/21 if (r2==1).any() else np.nan),
            pasa_f1_3meses=g(lambda res,d,r2,d2,fa:((res==1)&(d<63)).mean()),
            C_y_A_suspenden=g(lambda res,d,r2,d2,fa:((res==-1)&(fa==-1)).mean() if fa is not None else np.nan),
            A_suspende=g(lambda res,d,r2,d2,fa:(fa==-1).mean() if fa is not None else np.nan))
    return pd.DataFrame(out).T
pd.set_option("display.width",200); pd.set_option("display.float_format",lambda v:f"{v:,.2f}")
d1=pd.bdate_range("2012-02-01","2026-11-05"); c1=n.groupby(o.fecha).sum().reindex(d1).values
print("== Centinela 2012-26 (3 años máximo por camino) =="); print(sim(d1,c1).to_string())
d2=pd.bdate_range("2022-01-12","2026-11-05"); c2=n.groupby(o.fecha).sum().reindex(d2).values; a2=v.R.groupby(v.f).sum().reindex(d2).values
print("\n== 2022-26, con A (ORB v024 al 2 %) en las mismas fechas =="); print(sim(d2,c2,a2).to_string())
print("\npeor día de Centinela (R):",round(np.nanmin(c1),2),"| peor racha 2012-26 (R):",round(float((np.maximum.accumulate(np.r_[0,np.nancumsum(c1)])[1:]-np.nancumsum(c1)).max()),1))

import pandas as pd,numpy as np
T=pd.read_pickle("orb_feat.pkl"); T["R"]=T.R-0.05
V={"Base (actual)":T.R,
 "Vol: saltar ATR > p90":T.R.where(~(T.atrp_pct>0.90),np.nan),
 "Vol: saltar ATR > p95":T.R.where(~(T.atrp_pct>0.95),np.nan),
 "Vol: medio riesgo ATR > p90":T.R.where(~(T.atrp_pct>0.90),T.R*0.5),
 "Gap: saltar |gap| > 1 ATR":T.R.where(~(T.gap.abs()>1.0),np.nan),
 "Gap: saltar |gap| > 0,5 ATR":T.R.where(~(T.gap.abs()>0.5),np.nan),
 "Tendencia: solo a favor SMA50":T.R.where(T.dir==T.trend,np.nan),
 "Tendencia: solo largos":T.R.where(T.dir==1,np.nan),
 "Rango: saltar > 0,5 ATR":T.R.where(~(T.orr>0.5),np.nan),
 "Rango: saltar > 0,35 ATR":T.R.where(~(T.orr>0.35),np.nan)}
yrs_is=5; yrs_oos=(T.index.max()-pd.Timestamp("2023-01-01")).days/365.25
rows=[]
for k,x in V.items():
    x=x.dropna(); eq=x.cumsum(); dd=(eq.cummax()-eq).max()
    i=x[x.index<"2023"]; o=x[x.index>="2023"]
    rows.append((k,len(x),x.mean(),x[x>0].sum()/-x[x<0].sum(),dd,x[x.index.year==2020].sum(),i.sum()/yrs_is,o.sum()/yrs_oos,i.mean(),o.mean()))
D=pd.DataFrame(rows,columns=["variante","ops","R/op","PF","maxDD_R","R_2020","R/año 18-22","R/año 23-26","R/op 18-22","R/op 23-26"])
pd.set_option("display.width",220); print(D.round(3).to_string(index=False)); D.to_csv("filtros_resultados.csv",index=False)

import engine,pandas as pd,sys
inst=sys.argv[1]
R,days=engine.battery(inst,pd.Timestamp("2024-01-01"))
print(inst,"dias",len(days))
for f,g in R.groupby("fam"):
    b=g.sort_values("isR").iloc[-1]
    print(f" {f}: OOS>0 {(g.oosR>0).sum()}/{len(g)} | mediana IS {g.isR.median():+.3f} | mediana OOS {g.oosR.median():+.3f} | elegida IS {b.isR:+.3f}({b.isn}) -> OOS {b.oosR:+.3f}({b.oosn}) PF {b.oosPF}")
R.to_csv(f"bateria_{inst}.csv",index=False)

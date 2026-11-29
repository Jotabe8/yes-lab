import engine,pandas as pd,sys
engine.GRIDS={"C":engine.GRIDS_C}
for inst in sys.argv[1:]:
    R,days=engine.battery(inst,pd.Timestamp("2024-01-01"))
    g=R; b=g.sort_values("isR").iloc[-1]
    print(f"{inst} C: OOS>0 {(g.oosR>0).sum()}/{len(g)} | IS>0 {(g.isR>0).sum()}/{len(g)} | mediana IS {g.isR.median():+.3f} | mediana OOS {g.oosR.median():+.3f} | elegida IS {b.isR:+.3f}({b.isn}) -> OOS {b.oosR:+.3f}({b.oosn}) PF {b.oosPF} T{b['T']} x{b.x} s{b.s}",flush=True)
    R.to_csv(f"bateriaC_{inst}.csv",index=False)

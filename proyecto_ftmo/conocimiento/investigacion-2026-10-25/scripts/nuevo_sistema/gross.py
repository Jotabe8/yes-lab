import engine,numpy as np,sys
exec(open("orb_multi.py").read().split("def st(r):")[0])
for inst in sys.argv[1:]:
    days=engine.build_days(inst); rn=[];rg=[];spR=[]
    for d in sorted(days):
        D=days[d]; x=sim_day(D)
        if x is None: continue
        D0=dict(D); D0["sp"]=np.zeros_like(D["sp"]); y=sim_day(D0)
        rn.append(x); rg.append(y); k=np.searchsorted(D["m"],10); spR.append(D["sp"][min(k,len(D["sp"])-1)]/(D["atr"]*0.15))
    rn,rg=np.array(rn),np.array(rg)
    print(f"{inst:15s} neto {rn.mean():+.3f} | sin spread {rg.mean():+.3f} (PF {rg[rg>0].sum()/-rg[rg<0].sum():.2f}) | spread {np.median(spR):.3f} R",flush=True)

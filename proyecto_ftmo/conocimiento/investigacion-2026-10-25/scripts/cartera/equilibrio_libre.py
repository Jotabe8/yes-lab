# Equilibrio SIN restricciones: recompras ilimitadas. Pago en % de cuenta -> escala a cada tamano.
import equilibrio as E, numpy as np, pandas as pd, sys
prod=int(sys.argv[1]); rows=[]
FEE=E.FEE1 if prod==1 else E.FEE2
for rc in [0.5,0.75,1.0,1.25,1.5,2.0,2.5]:
    for rf in [0.5,0.75,1.0,1.5,2.0,2.5]:
        pay,fees=E.sim(prod,10,rc,rf,1e12,N=4000,raw=True)    # pay en $ para 10K
        payp=pay/10000                                          # fraccion de la cuenta
        for size,fee in FEE.items():
            net=payp*size*1000/1.12-fees*fee
            rows.append(dict(rc=rc,rf=rf,size=size,mean=net.mean(),med=np.median(net),p10=np.percentile(net,10),ppos=(net>0).mean()*100,
                             fees=fees.mean(),fees90=np.percentile(fees,90),spent=(fees*fee).mean(),roi=net.mean()/(fees*fee).mean()))
D=pd.DataFrame(rows); D.to_csv(f"equilibrio_libre_p{prod}.csv",index=False)
print("PRODUCTO",prod)
for s,g in D.groupby("size"):
    b=g.sort_values("mean").iloc[-1]
    print(f"{s:>3}K | optimo reto {b.rc}% fondeada {b.rf}% | neto medio {b['mean']:+8.0f}€ ({b['mean']/(s*10):+.0f}% de la cuenta) mediana {b.med:+8.0f}€ P10 {b.p10:+7.0f}€ | P>0 {b.ppos:.0f}% | cuotas {b.fees:.1f} (P90 {b.fees90:.0f}) gasto {b.spent:.0f}€ | ROI {b.roi:.1f}x")

import sys, numpy as np, pandas as pd
sys.path.insert(0,"/opt/lab")
from criba.motor import cargar_hipotesis
h=cargar_hipotesis("/opt/lab/criba/muestreos/cierre_obligado.py")
D=h.apuestas_spy()
print(D.columns.tolist())
bp=(D.direccion*D.r_ult*1e4)
print("n",len(bp),"media bp",bp.mean(),"sd bp",bp.std())
print("percentiles 1,5,50,95,99",bp.quantile([.01,.05,.5,.95,.99]).round(1).tolist())
print("peor",bp.nsmallest(5).round(1).to_dict())
for cap in (150000,):
    e=bp*cap/1e4
    print("euros/dia media",e.mean(),"neto 0.5bp",(bp-0.5).mean()*cap/1e4,"sd",e.std(),"p1",e.quantile(.01),"peor",e.min(),"dias<-1000",(e<-1000).mean(),"dias<-2000",(e<-2000).sum())
print("sharpe anual bruto",bp.mean()/bp.std()*np.sqrt(252),"neto",(bp-0.5).mean()/bp.std()*np.sqrt(252))
y=pd.DatetimeIndex(D.index).year if not 'fecha' in D else pd.DatetimeIndex(D.fecha).year
print(bp.groupby(y).agg(['mean','std','count']).round(2))
# sin 2020 y 2022
m=~pd.Series(y,index=bp.index).isin([2020,2022])
print("sin 2020 y 2022 bp",bp[m.values].mean(), (bp[m.values].mean()/bp[m.values].std()*np.sqrt(len(bp[m.values]))))

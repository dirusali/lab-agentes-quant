import numpy as np, pandas as pd
from scipy.stats import norm, t as tdist
T0=pd.read_parquet("/opt/lab/bitacora/ideas/013_anexo_dispersion.parquet"); print("nan:",T0.d.isna().sum(), T0[T0.d.isna()].index.min(), T0[T0.d.isna()].index.max()); T=T0.dropna()
print(T.sort_values("d").tail(12).round(4))
def ev(d,k,lim):
    sd=15000*d*k
    p=norm.cdf(-lim/sd)
    return p.sum()
for nombre,col in [("crudo","d"),("PCA5","dn")]:
    for siz in [False,True]:
        d=T[col]
        if siz:
            e=T[col].ewm(halflife=10).mean().shift(1).bfill(); k=1/e; k=k/k.mean()
        else: k=pd.Series(1.0,index=T.index)
        n2=ev(d,k,2000); n1=ev(d,k,1000)
        print(f"{nombre:6s} tam_disp={siz!s:5s}  dias<-1000: {n1/len(d)*100:.2f}%   dias<-2000 esperados/sorteo {n2:.3f}  P(>=1)={1-np.exp(-n2):.2f}  maxk={k.max():.2f} k_nov9={k.loc['2020-11-09']:.2f}")
# limite de apalancamiento k<=1.0 (nunca mas de 150k): solo reducir
for col in ["d","dn"]:
    e=T[col].ewm(halflife=10).mean().shift(1).bfill()
    for cap in [1.0,1.25]:
        k=(T[col].median()/e).clip(upper=cap)
        n2=ev(T[col],k,2000); print(f"{col} tope k<={cap}: capital medio {k.mean()*150:.0f}k  dias<-1000 {ev(T[col],k,1000)/len(T)*100:.2f}%  P(>=1 dia<-2000)={1-np.exp(-n2):.2f}")
    # contribucion por episodio
    sd=15000*T[col]; p=pd.Series(norm.cdf(-2000/sd),index=T.index)
    print(col,"esperados mar-abr2020:",round(p["2020-02-20":"2020-04-30"].sum(),3)," nov9:",round(p["2020-11-09"],3)," resto:",round(p.sum()-p["2020-02-20":"2020-04-30"].sum()-p["2020-11-09"],3))
print("--- tamano aplicado solo a la cohorte nueva (sin ordenes extra)")
for col in ["d","dn"]:
    e=T[col].ewm(halflife=10).mean().shift(1).bfill()
    k0=(T[col].median()/e).clip(upper=1.25)
    for H in [5,20]:
        k=k0.rolling(H,min_periods=1).mean()
        n2=ev(T[col],k,2000)
        print(f"{col} H={H}: capital medio {k.mean()*150:.0f}k  dias<-1000 {ev(T[col],k,1000)/len(T)*100:.2f}%  P(>=1 dia<-2000)={1-np.exp(-n2):.3f}  esperados en 40 = {40*(1-np.exp(-n2)):.1f}")

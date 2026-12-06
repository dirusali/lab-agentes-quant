import glob, numpy as np, pandas as pd
R="/opt/lopez_prado/src/machine_learning/data/raw_stocks"
H=pd.Timestamp("2024-05-31")
def leer(p):
    d=pd.read_parquet(p); d=d[~d.index.duplicated(keep="last")].sort_index()
    i=pd.DatetimeIndex(d.index); d.index=(i.tz_localize(None) if i.tz is not None else i).normalize()
    return d[d.index<=H][["Close","Volume"]].astype(float)
spy=leer(R+"/SPY/daily.parquet"); D=spy.index[spy.index>="2015-01-01"]
C={};V={}
for p in sorted(glob.glob(R+"/*/daily.parquet")):
    t=p.split("/")[-2]
    if t in("SPY","TIE","BMC"):continue
    d=leer(p)
    if len(d)<300:continue
    if t=="AAPL":
        m=d.index<"2020-08-31"; d.loc[m,"Close"]/=4; d.loc[m,"Volume"]*=4
    if t=="KDP":
        m=d.index<"2018-07-10"; d.loc[m,"Close"]*=(1-103.75/123.66)
    d=d.reindex(D); C[t]=d.Close; V[t]=d.Close*d.Volume
C=pd.DataFrame(C); V=pd.DataFrame(V)
R1=C.pct_change(); rs=spy.Close.reindex(D).pct_change()
LIQ=V.rolling(20).median().shift(1)
beta=(R1.rolling(60).cov(rs).div(rs.rolling(60).var(),axis=0)).shift(1).clip(-1,4)
RES=R1-beta.mul(rs,axis=0)
MOM=(C.shift(21)/C.shift(252)-1)   # 12-1, conocido al cierre de D-1 (usa hasta D-21)
VOL=R1.rolling(60).std().shift(1)
def dia(fe):
    i=D.get_loc(pd.Timestamp(fe))
    el=(LIQ.iloc[i].rank(ascending=False)<=400)&RES.iloc[i].notna()&MOM.iloc[i].notna()
    tk=el[el].index
    y=RES.iloc[i][tk].values
    # PCA-5 sobre residuos 250 sesiones hasta D-1
    W=RES.iloc[i-250:i][tk]; W=W.loc[:,W.notna().sum()>200].fillna(0); tk2=W.columns
    Z=(W-W.mean()).values; U,S,Vt=np.linalg.svd(Z,full_matrices=False); Lk=Vt[:5].T
    y2=RES.iloc[i][tk2].values
    def r2(X,y):
        X=np.column_stack([np.ones(len(y)),X]); b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b
        return 1-e.var()/y.var()
    m=MOM.iloc[i][tk2].rank(pct=True).values; v=VOL.iloc[i][tk2].rank(pct=True).values
    print(f"{fe}  n={len(tk2)} disp={y2.std()*100:.2f}%  R2 PCA5={r2(Lk,y2):.2f}  R2 mom={r2(m,y2):.2f}  R2 mom+vol={r2(np.column_stack([m,v]),y2):.2f}  R2 PCA5+mom+vol={r2(np.column_stack([Lk,m,v]),y2):.2f}  corr(mom)={np.corrcoef(m,y2)[0,1]:+.2f}")
for fe in ["2020-11-09","2020-11-10","2020-03-09","2020-03-12","2020-03-16","2020-03-24","2020-04-06","2019-09-09","2021-01-27","2022-01-05","2020-06-08","2023-03-13","2018-02-05","2017-06-01"]:
    try: dia(fe)
    except Exception as e: print(fe,e)

print("---- todos los dias")
from scipy.stats import norm
rows=[]
i0=D.get_loc(D[D>="2016-06-01"][0])
for i in range(i0,len(D)):
    el=(LIQ.iloc[i].rank(ascending=False)<=400)&RES.iloc[i].notna()
    W=RES.iloc[i-250:i][el[el].index]; W=W.loc[:,W.notna().sum()>200]
    tk2=W.columns; y=RES.iloc[i][tk2]; ok=y.notna().values; y=y.values[ok]
    Z=(W-W.mean()).fillna(0).values; U,S,Vt=np.linalg.svd(Z,full_matrices=False); Lk=Vt[:5].T[ok]
    X=np.column_stack([np.ones(len(y)),Lk]); b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b
    rows.append((D[i],(y-y.mean()).std(),e.std()))
T=pd.DataFrame(rows,columns=["f","d","dn"]).set_index("f")
T.to_parquet("/opt/lab/bitacora/ideas/013_anexo_dispersion.parquet")
print(T.describe())

# Autopsia de la idea 007 (creativo): los movimientos grandes, ¿qué rastro dejaron ANTES? Solo mira hacia atras: no usa ningun retorno posterior a D. No es prueba del registro.
import os, numpy as np, pandas as pd
R='/opt/lopez_prado/src/machine_learning/data/raw_stocks/'
def load(tk):
    d=pd.read_parquet(R+tk+'/daily.parquet'); d=d[~d.index.duplicated(keep='last')].sort_index()
    d.index=pd.DatetimeIndex(d.index).normalize(); return d
spy=load('SPY'); rs=np.log(spy.Close).diff(); gs=np.log(spy.Open/spy.Close.shift()); ds=np.log(spy.Close/spy.Open)
tks=sorted(x for x in os.listdir(R) if os.path.isdir(R+x)); tks=[t for t in tks[::2] if t!='SPY'][:390]
out=[]
for tk in tks:
    try: d=load(tk)
    except Exception: continue
    if len(d)<400: continue
    c=d.Close.astype(float); o=d.Open.astype(float); v=d.Volume.astype(float)
    r=np.log(c).diff(); g=np.log(o/c.shift()); di=np.log(c/o)
    # fuera splits: |r|>0.4 se descarta
    bad=(r.abs()>0.4)|(g.abs()>0.4)
    b=(r.rolling(60).cov(rs.reindex(r.index))/rs.reindex(r.index).rolling(60).var()).clip(0,3).shift(1)
    e=r-b*rs.reindex(r.index); eg=g-b*gs.reindex(r.index); ed=di-b*ds.reindex(r.index)
    s=e.rolling(60,min_periods=40).std().shift(1)
    z=e/s
    e5=e.rolling(5).sum()  # residuo de D-4..D
    vr=(v/v.rolling(20).median().shift(1))
    f=pd.DataFrame({'z':z,'zg':eg/s,'zd':ed/s,'zprev1':z.shift(1),'zprev5':(e5.shift(1)/(s*np.sqrt(5))),
                    'vr':vr,'vrprev1':vr.shift(1),'vrprev5':vr.shift(1).rolling(5).mean(),
                    'mkt':rs.reindex(r.index)/rs.rolling(60).std().shift(1).reindex(r.index),
                    'bad':bad|bad.shift(1).fillna(False)})
    f=f[(f.index>='2016-09-01')&(f.index<='2024-05-31')&~f.bad].dropna()
    f['tk']=tk; out.append(f)
F=pd.concat(out)
print('filas',len(F),'acciones',F.tk.nunique())
for th in (3,4,6):
    big=F[F.z.abs()>th]; sg=np.sign(big.z)
    print(f'\n|z|>{th}: {len(big)} ({len(big)/len(F):.2%} de los dias)')
    print('  parte del residuo que llega en el hueco (mediana de zg/z):', round(float((big.zg/big.z).median()),2),
          '| % con hueco del mismo signo >=50% del movimiento:', round(float(((big.zg/big.z)>=0.5).mean()*100),1))
    print('  volumen ese dia / mediana 20d (mediana):', round(float(big.vr.median()),2))
    print('  volumen D-1 / mediana (mediana):', round(float(big.vrprev1.median()),2),' resto de dias:', round(float(F.vrprev1.median()),2))
    print('  volumen medio D-5..D-1 (mediana):', round(float(big.vrprev5.median()),2),' resto:', round(float(F.vrprev5.median()),2))
    print('  % con vol D-1 > 2x mediana:', round(float((big.vrprev1>2).mean()*100),1),' resto:', round(float((F.vrprev1>2).mean()*100),1))
    print('  residuo D-5..D-1 en el sentido del movimiento (media, sigmas):', round(float((sg*big.zprev5).mean()),3),
          ' t', round(float((sg*big.zprev5).mean()/(sg*big.zprev5).std()*np.sqrt(len(big))),2))
    print('  residuo D-1 en el sentido (media):', round(float((sg*big.zprev1).mean()),3))
    print('  |z| D-1 medio:', round(float(big.zprev1.abs().mean()),2),' resto:', round(float(F.zprev1.abs().mean()),2))
    print('  dias de mercado |mkt|>2:', round(float((big.mkt.abs()>2).mean()*100),1),'%  resto:', round(float((F.mkt.abs()>2).mean()*100),1))
F.to_parquet('/tmp/autopsia007_F.parquet')

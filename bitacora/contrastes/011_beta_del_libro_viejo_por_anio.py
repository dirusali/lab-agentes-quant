"""Contraste 011 (creativo, autopsia de la idea 008). Parte la volatilidad anual del sistema viejo
(outputs/walk_forward_v17.csv, fila pct=0, solo 2019-2024) en mercado (|beta|*vol SPY) y resto.
No es prueba del registro. No lee nada del tramo reservado: filtra anio<=2024."""
import numpy as np, pandas as pd
R='/opt/lopez_prado/src/machine_learning/'
wf=pd.read_csv(R+'outputs/walk_forward_v17.csv'); wf=wf[(wf.pct==0)&(wf.anio<=2024)]
spy=pd.read_parquet(R+'data/raw_stocks/SPY/daily.parquet')['Close'].astype(float)
spy.index=pd.DatetimeIndex(spy.index).tz_localize(None) if spy.index.tz is not None else pd.DatetimeIndex(spy.index)
r=np.log(spy).diff()
print('anio ret beta spy  b*spy  alfa  vol  volspy  vol_merc vol_res  frac_var_merc  sd_dia_res_eur')
tm=tt=0
for _,w in wf.iterrows():
    y=int(w.anio); vs=r[str(y)].std()*np.sqrt(252)
    vm=abs(w.beta)*vs; vr=np.sqrt(max(w.vol**2-vm**2,0)); tm+=vm**2; tt+=w.vol**2
    print(y, round(w.ret,3), round(w.beta,2), round(w.spy,3), round(w.beta*w.spy,3), round(w.ret-w.beta*w.spy,3), round(w.vol,3), round(vs,3), round(vm,3), round(vr,3), round(vm**2/w.vol**2,2), round(vr/np.sqrt(252)*150000))
print('frac var mercado agregada 2019-2024', round(tm/tt,2))

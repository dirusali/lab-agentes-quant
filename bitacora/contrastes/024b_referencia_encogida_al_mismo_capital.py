"""024b: la referencia de 024 (=023b) escalada al capital medio de cada variante. Cuanto de la mejora
es solo llevar menos dinero. Escalar todo el libro por c escala su P&L por c (todo es lineal).
    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/024b_referencia_encogida_al_mismo_capital.py
"""
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location("c24", "/opt/lab/bitacora/contrastes/024_libro_neutral_a_factores_y_tamano_por_dispersion.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for h, ref_cap, objetivos in [(5, 145747, {"(a*)": 137044, "(b)": 127718, "(a*)+(b)": 124724}),
                              (20, 146864, {"(a*)": 136754, "(b)": 128592, "(a*)+(b)": 124434})]:
    M = np.array([m.simular((s, h, None, None))[0] for s in m.SEMILLAS])
    for nom, cap in objetivos.items():
        c = cap / ref_cap
        X = M * c
        print(f"H={h}: referencia encogida a {cap:,.0f} EUR (x{c:.3f}) como {nom}: sorteos con dia < -2.000 "
              f"{int((X.min(1) < -2000).sum())} de 40; % dias < -1.000 {(X < -1000).mean()*100:.3f}%; peor dia {X.min():.0f}")

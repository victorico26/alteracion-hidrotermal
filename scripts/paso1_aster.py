"""Paso 1. ASTER L1T (13-dic-2000): reflectancia TOA, máscara de roca expuesta y clases argílica, fílica y propilítica."""
import json
from comun import *

# Coeficientes de conversión: ganancia alta en B1 y B2, normal en B3N a B9.
# El archivo no dice la ganancia; se dedujo comparando la roca expuesta con Sentinel-2.
UCC = [0.676, 0.708, 0.862, 0.2174, 0.0696, 0.0625, 0.0597, 0.0417, 0.0318]
ESUN = [1845.99, 1555.74, 1119.47, 231.25, 79.81, 74.99, 68.66, 59.74, 56.92]
D_UA, COS_TS = 0.9844, 0.8193
BANDAS = ['VNIR_B01', 'VNIR_B02', 'VNIR_B03N'] + [f'SWIR_B0{i}' for i in range(4, 10)]
NDVI_S2_MAX, NDVI_ASTER_MAX, SOMBRA_B3N = 0.4, 0.582, 0.0815

win, tr, (h, w), aoi = grilla_30m()
con_dato = np.ones((h, w), bool)
rho = np.zeros((9, h, w), np.float32)
for i, b in enumerate(BANDAS):
    with rasterio.open(ASTER_PREF + b + '.tif') as s:
        if b.startswith('VNIR'):  # 15 m: promedio de 4 píxeles
            v15 = Window(win.col_off * 2, win.row_off * 2, w * 2, h * 2)
            blk = s.read(1, window=v15, boundless=True, fill_value=0).astype(np.float64).reshape(h, 2, w, 2)
            val = (blk > 0).all(axis=(1, 3))
            L = ((blk - 1) * UCC[i]).mean(axis=(1, 3))
        else:
            dn = s.read(1, window=win, boundless=True, fill_value=0).astype(np.float64)
            val = dn > 0
            L = (dn - 1) * UCC[i]
    con_dato &= val
    rho[i] = np.pi * L * D_UA ** 2 / (ESUN[i] * COS_TS)
rho[:, ~con_dato] = np.nan
b1, b2, b3, b4, b5, b6, b7, b8, b9 = rho

rojo, nir = leer_s2('B04'), leer_s2('B8A')
with np.errstate(invalid='ignore', divide='ignore'):
    ndvi_s2 = a_grilla((nir - rojo) / (nir + rojo), tr, (h, w))
    ndvi_a = (b3 - b2) / (b3 + b2)
    nube = (b1 > 0.25) & (b4 > 0.50)
    expuesto = aoi & con_dato & ~nube & (ndvi_s2 < NDVI_S2_MAX) & (ndvi_a < NDVI_ASTER_MAX) & (b3 > SOMBRA_B3N)
    ARG, FIL, PRO = (b4 + b6) / b5, (b5 + b7) / b6, (b7 + b9) / b8
    r56 = b5 / b6
    # umbrales originales de Mars y Rowan (2006), como los reproducen Abrams y Yamaguchi (2019)
    base = expuesto & (b3 / b2 <= 1.35) & (b4 > 0.26) & (b7 / b6 >= 1.03)
    arg0, fil0 = base & (b4 / b5 > 1.25) & (r56 <= 1.05), base & (b4 / b6 > 1.25) & (r56 > 1.05)


def umbral(x):
    v = x[expuesto].astype(np.float64)
    return float(v.mean() + 2 * v.std())


T = {'argilica': umbral(ARG), 'filica': umbral(FIL), 'propilitica': umbral(PRO)}
med56 = float(np.median(r56[expuesto]))
with np.errstate(invalid='ignore'):
    clases = {'argilica': expuesto & (ARG > T['argilica']) & (r56 <= med56),
              'filica': expuesto & (FIL > T['filica']) & (r56 > med56),
              'propilitica': expuesto & (PRO > T['propilitica'])}
for n, m in clases.items():
    guardar(f'{SALIDAS}/aster/aster_{n}_variante.tif', m, tr, 'uint8', 255)
guardar(f'{SALIDAS}/aster/aster_mascara_EA.tif', expuesto, tr, 'uint8', 255)
res = {'celdas_area': int(aoi.sum()), 'expuestas': int(expuesto.sum()), 'umbrales': {k: round(v, 4) for k, v in T.items()},
       'mediana_B5/B6': round(med56, 4), 'clases': {k: int(m.sum()) for k, m in clases.items()},
       'umbrales_originales': {'argilica': int(arg0.sum()), 'filica': int(fil0.sum())}}
json.dump(res, open(f'{SALIDAS}/datos/paso1.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

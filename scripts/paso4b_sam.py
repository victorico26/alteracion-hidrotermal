"""Paso 4b. SAM (Kruse et al., 1993) sobre la profundidad de banda, 2100-2300 nm, en los píxeles desnudos de PRISMA."""
import json
from comun import *

LIB = ['caolinita', 'alunita', 'pirofilita', 'dickita', 'illita_moscovita', 'montmorillonita', 'clorita', 'epidota', 'calcita',
       'jarosita', 'goethita']
# Clorita, epidota y calcita absorben cerca de 2330 nm, donde quedan restos de la corrección atmosférica;
# la goethita no tiene rasgos en esta zona.
USADOS = ['caolinita', 'alunita', 'pirofilita', 'dickita', 'illita_moscovita', 'montmorillonita', 'jarosita']
UMBRAL = 0.30  # radianes

wl = np.load(f'{SALIDAS}/datos/prisma_wl.npy')
x0 = wl[(wl >= 2000) & (wl <= 2450)]
v = (x0 >= 2100) & (x0 <= 2300)
x = x0[v]
L = np.load(f'{SALIDAS}/datos/splib07_PRISMA_swir2.npy')
X = np.load(f'{SALIDAS}/datos/prisma_swir2_mnf.npy')
M = np.load(f'{SALIDAS}/datos/prisma_mascaras.npz')
desnudo, veg = M['desnudo'], M['limpio'] & M['valido'] & (M['ndvi'] > 0.7)  # vegetación densa: control negativo
tr = Affine(*json.load(open(f'{SALIDAS}/datos/paso2.json'))['transform'])


def profundidad(y):
    """D = 1 - R / Rc, con Rc = envolvente convexa superior (continuo)."""
    pts = []
    for xi, yi in zip(x, y):
        while len(pts) >= 2:
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            if (x2 - x1) * (yi - y1) - (y2 - y1) * (xi - x1) < 0:
                break
            pts.pop()
        pts.append((xi, yi))
    px, py = zip(*pts)
    return 1 - y / np.interp(x, px, py)


def angulo(T, R):
    den = np.linalg.norm(T, axis=1)[:, None] * np.linalg.norm(R, axis=1)[None, :] + 1e-12
    return np.arccos(np.clip(T @ R.T / den, -1, 1))


DL = np.array([profundidad(L[LIB.index(k)][v]) for k in USADOS])
A = angulo(np.array([profundidad(t) for t in X[:, desnudo].T[:, v]]), DL)
Av = angulo(np.array([profundidad(t) for t in X[:, veg].T[:, v]]), DL)
clase = np.where(A.min(axis=1) <= UMBRAL, A.argmin(axis=1) + 1, 0)
img = np.zeros(desnudo.shape, np.uint8)
img[desnudo] = clase
guardar(f'{SALIDAS}/prisma/prisma_SAM_clases.tif', img, tr, 'uint8', 0)
res = {'clases': {k: int((clase == i + 1).sum()) for i, k in enumerate(USADOS)}, 'sin_clasificar': int((clase == 0).sum()),
       'bandas': int(v.sum()), 'umbral_rad': UMBRAL, 'celdas_vegetacion': int(veg.sum()),
       'vegetacion_que_pasa_%': round(float((Av.min(axis=1) <= UMBRAL).mean() * 100), 2)}
json.dump(res, open(f'{SALIDAS}/datos/paso4.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

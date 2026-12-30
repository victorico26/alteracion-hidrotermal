"""Paso 3. MNF (Green et al., 1988) en PRISMA, 2000-2450 nm: reduce el ruido y conserva las componentes con lambda > 2."""
import json
from scipy.linalg import eigh
from comun import *

X = np.load(f'{SALIDAS}/datos/prisma_swir2.npy').astype(np.float64)
p, h, w = X.shape
limpio = np.load(f'{SALIDAS}/datos/prisma_mascaras.npz')['limpio'] & (X > 0).all(axis=0)

# Ruido: diferencia entre vecinos de la misma fila, ambos limpios
par = limpio[:, :-1] & limpio[:, 1:]
SN = np.cov((X[:, :, 1:] - X[:, :, :-1])[:, par]) / 2.0
Z = X[:, limpio]
mu = Z.mean(axis=1, keepdims=True)
lam, V = eigh(np.cov(Z), SN)
o = np.argsort(lam)[::-1]
lam, V = lam[o], V[:, o]
k = int((lam > 2.0).sum())

C = V.T @ (X.reshape(p, -1) - mu)
C[k:] = 0
np.save(f'{SALIDAS}/datos/prisma_swir2_mnf.npy', (np.linalg.inv(V.T) @ C + mu).reshape(p, h, w).astype(np.float32))
res = {'bandas': p, 'componentes_conservadas': k, 'lambda': [round(float(x), 3) for x in lam]}
json.dump(res, open(f'{SALIDAS}/datos/paso3.json', 'w'), indent=1)
print('bandas', p, 'componentes conservadas', k)

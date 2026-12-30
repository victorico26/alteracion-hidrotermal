"""Paso 2. PRISMA L2D (13-dic-2019): lectura, corregistro con Sentinel-2 y máscara de roca desnuda."""
import json
import h5py
from scipy import ndimage
from skimage.registration import phase_cross_correlation
from comun import *

f = h5py.File(PRISMA_HE5, 'r')
A = f.attrs
g = f['HDFEOS/SWATHS/PRS_L2D_HCO/Data Fields']
X0, Y0 = float(A['Product_ULcorner_easting']), float(A['Product_ULcorner_northing'])

# Solo la parte que cubre el área, para no cargar el archivo completo
aoi = aoi_utm()
xmin, ymin, xmax, ymax = aoi.total_bounds
nf, _, nc = g['VNIR_Cube'].shape
c0, r1 = max(0, int((xmin - X0) // 30) - 5), min(nf, int((Y0 - ymin) // 30) + 6)
tr = Affine(30, 0, X0, 0, -30, Y0) * Affine.translation(c0, 0)


def cubo(s):
    ok = np.asarray(A[f'List_Cw_{s}_Flags']) == 1  # descarta las bandas marcadas como malas
    dn = g[f'{s.upper()}_Cube'][:r1, :, c0:nc][:, ok, :]
    lo, hi = A[f'L2Scale{s}Min'], A[f'L2Scale{s}Max']
    return (lo + dn.astype(np.float32) * (hi - lo) / 65535.0, np.asarray(A[f'List_Cw_{s}'])[ok],
            np.asarray(A[f'List_Fwhm_{s}'])[ok], (dn > 0).any(axis=1))


rv, wv, fv, vv = cubo('Vnir')
rs, ws, fs, vs = cubo('Swir')
wl, fw = np.concatenate([wv, ws]), np.concatenate([fv, fs])
o = np.argsort(wl)
rho = np.concatenate([rv, rs], axis=1)[:, o, :].transpose(1, 0, 2)  # banda, fila, columna
wl, fw = wl[o], fw[o]
con_dato = vv | vs
del rv, rs
nb, h, w = rho.shape

R470, R660, R860, R1380 = (rho[int(np.argmin(np.abs(wl - x)))] for x in (470, 660, 860, 1380))
nube, sombra = (R470 > 0.12) | (R1380 > 0.02), R860 < 0.06
# franja de 4 píxeles (120 m) alrededor de nubes y sombras
franja = ndimage.binary_dilation((nube | sombra) & con_dato, structure=ndimage.generate_binary_structure(2, 1), iterations=4)
with np.errstate(invalid='ignore', divide='ignore'):
    ndvi = (R860 - R660) / (R860 + R660)

# Corregistro: correlación de fase por recuadros de 48 x 48 píxeles contra la banda B8A
s2n = a_grilla(leer_s2('B8A'), tr, (h, w))
limpio = con_dato & ~franja
util = limpio & np.isfinite(s2n) & (R860 > 0)
grad = lambda a: ndimage.sobel(a, 0) ** 2 + ndimage.sobel(a, 1) ** 2
LADO, desp = 48, []
for i in range(0, h - LADO + 1, LADO // 2):
    for j in range(0, w - LADO + 1, LADO // 2):
        mk = util[i:i + LADO, j:j + LADO]
        if mk.mean() < 0.80:
            continue
        a, b = R860[i:i + LADO, j:j + LADO].copy(), s2n[i:i + LADO, j:j + LADO].copy()
        a[~mk], b[~mk] = np.nanmean(a[mk]), np.nanmean(b[mk])
        desp.append(phase_cross_correlation(grad(b), grad(a), upsample_factor=20)[0])
desp = np.array(desp)  # (fila, columna) en píxeles
md = np.median(desp, axis=0)
mad = np.median(np.abs(desp - md), axis=0) * 1.4826 + 1e-6
sel = (np.abs(desp - md) < 3 * mad).all(axis=1)
dy, dx = (float(q) for q in np.median(desp[sel], axis=0))
rmse = lambda d: float(np.sqrt((d ** 2).sum(axis=1).mean()) * 30)
tr_c = tr * Affine.translation(dx, dy)

# Roca desnuda: los dos sensores deben verla sin vegetación
m_aoi = rasterize([(p, 1) for p in aoi.geometry], out_shape=(h, w), transform=tr_c, fill=0, dtype='uint8').astype(bool)
valido = con_dato & m_aoi
rojo, nir = a_grilla(leer_s2('B04'), tr_c, (h, w)), a_grilla(leer_s2('B8A'), tr_c, (h, w))
with np.errstate(invalid='ignore', divide='ignore'):
    ndvi_s2 = (nir - rojo) / (nir + rojo)
    desnudo = valido & ~franja & (ndvi < 0.4) & (ndvi_s2 < 0.4)

np.save(f'{SALIDAS}/datos/prisma_wl.npy', wl)
np.save(f'{SALIDAS}/datos/prisma_fwhm.npy', fw)
np.save(f'{SALIDAS}/datos/prisma_swir2.npy', rho[(wl >= 2000) & (wl <= 2450)])
np.savez(f'{SALIDAS}/datos/prisma_mascaras.npz', limpio=limpio, valido=valido, desnudo=desnudo, ndvi=ndvi)
guardar(f'{SALIDAS}/prisma/prisma_desnudo.tif', desnudo, tr_c, 'uint8', 255)
res = {'bandas': nb, 'validos': int(valido.sum()), 'nube': int((valido & nube).sum()), 'sombra': int((valido & sombra & ~nube).sum()),
       'nube_sombra_y_franja': int((valido & franja).sum()), 'desnudo': int(desnudo.sum()),
       'recuadros': len(desp), 'puntos_usados': int(sel.sum()), 'desplazamiento_m': {'este': round(dx * 30, 1), 'norte': round(-dy * 30, 1)},
       'error_antes_m': round(rmse(desp[sel]), 1), 'error_despues_m': round(rmse(desp[sel] - [dy, dx]), 1), 'transform': list(tr_c)[:6]}
json.dump(res, open(f'{SALIDAS}/datos/paso2.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

"""Paso 5. Arcillas en Sentinel-2, control geológico, concentración junto a la falla y blancos."""
import json
import shapely.geometry as sg
from rasterio.features import shapes
from scipy import ndimage
from comun import *

_, TR, (H, W), aoi = grilla_30m()


def leer(n):
    with rasterio.open(f'{SALIDAS}/aster/{n}.tif') as s:
        return s.read(1) == 1


expuesto, arg, fil = leer('aster_mascara_EA'), leer('aster_argilica_variante'), leer('aster_filica_variante')

# Sentinel-2: B11/B12 > media + 2 desviaciones en NDVI < 0,3 (20 m); una celda de 30 m cuenta si toca una anomalía
B4, B8A, B11, B12 = (leer_s2(b) for b in ('B04', 'B8A', 'B11', 'B12'))
with np.errstate(invalid='ignore', divide='ignore'):
    ndvi, coc = (B8A - B4) / (B8A + B4), B11 / B12
aoi20 = rasterize([(p, 1) for p in aoi_utm().geometry], out_shape=B4.shape, transform=S2_TR).astype(bool)
exp20 = aoi20 & (ndvi < 0.3) & np.isfinite(coc)
T = float(coc[exp20].mean() + 2 * coc[exp20].std())
s2 = np.zeros((H, W), np.float32)
reproject((exp20 & (coc > T)).astype(np.float32), s2, src_transform=S2_TR, src_crs=CRS, dst_transform=TR, dst_crs=CRS,
          resampling=Resampling.max)
s2 = s2 > 0.5

# PRISMA: clases del SAM (1 a 6 son minerales de alteración; 7 es jarosita)
with rasterio.open(f'{SALIDAS}/prisma/prisma_SAM_clases.tif') as s:
    sam = np.zeros((H, W), np.uint8)
    reproject(s.read(1), sam, src_transform=s.transform, src_crs=CRS, dst_transform=TR, dst_crs=CRS,
              resampling=Resampling.nearest, src_nodata=0, dst_nodata=0)
aster, prisma = arg | fil, (sam >= 1) & (sam <= 6)

# Control geológico: 1 km a la falla La Baja-Angostura y 500 m a los pórfidos miocenos (Mapa Geológico de Colombia 2015)
uc, fallas = gpd.read_file(f'{SGC}/sgc_mgc2015_ucs.geojson').to_crs(CRS), gpd.read_file(f'{SGC}/sgc_mgc2015_fallas.geojson').to_crs(CRS)
falla = fallas.loc[[15]]  # la traza no tiene nombre en la capa: es el objeto 15 de la consulta por el área
falla.to_file(f'{SALIDAS}/geologia/falla_LaBaja_Angostura_MGC2015.gpkg', driver='GPKG')
zona = lambda gs, d: rasterize([(q.buffer(d), 1) for q in gs], out_shape=(H, W), transform=TR).astype(bool)
z_falla, z_porf = zona(falla.geometry, 1000), zona(uc[uc.SIMBOLOUC == 'n4n6-Hi'].geometry, 500)
E = {n: float((m & z_falla).sum() / m.sum() / ((expuesto & z_falla).sum() / expuesto.sum())) for n, m in (('filica', fil), ('argilica', arg))}

# Blanco: anomalía en al menos 2 sensores (tolerancia de 1 celda) y dentro del control geológico
v8 = ndimage.generate_binary_structure(2, 2)
n_sens = sum(ndimage.binary_dilation(m, structure=v8).astype(int) for m in (aster, prisma, s2))
blanco = (n_sens >= 2) & (aster | prisma | s2) & (z_falla | z_porf) & aoi
grupos, _ = ndimage.label(ndimage.binary_dilation(blanco, structure=v8, iterations=2), structure=v8)  # une celdas a 60 m o menos
ids = {k: i + 1 for i, k in enumerate(np.unique(grupos[blanco]))}
lab = np.zeros((H, W), np.int32)
for k, i in ids.items():
    lab[blanco & (grupos == k)] = i

tabla = []
for i in ids.values():
    m = lab == i
    f_, c_ = np.where(m)
    este, norte = TR * (c_.mean() + 0.5, f_.mean() + 0.5)
    tabla.append({'blanco': f'B{i}', 'celdas': int(m.sum()), 'este': round(este), 'norte': round(norte),
                  'sensores': [n for n, a in (('ASTER', aster), ('PRISMA', prisma), ('Sentinel-2', s2)) if (a & m).any()],
                  'control': 'falla' if (m & z_falla).any() else 'pórfido'})
gpd.GeoDataFrame([{'geometry': sg.shape(q), 'id': int(v)} for q, v in shapes(lab, mask=lab > 0, transform=TR)], crs=CRS).dissolve(
    'id').reset_index().to_file(f'{SALIDAS}/blancos/blancos.gpkg', driver='GPKG')
guardar(f'{SALIDAS}/blancos/blancos_id.tif', lab.astype(np.uint16), TR, 'uint16', 0)
guardar(f'{SALIDAS}/datos/s2_B11B12_anomalia_30m.tif', s2, TR, 'uint8', 255)
res = {'s2_expuestos_20m': int(exp20.sum()), 's2_umbral': round(T, 4), 's2_celdas_30m': int((s2 & aoi).sum()),
       'celdas_franja_falla': int((z_falla & aoi).sum()), 'E': {k: round(x, 1) for k, x in E.items()},
       'celdas_blancos': int(blanco.sum()), 'km2': round(blanco.sum() * PIX_KM2, 4), 'blancos': tabla}
json.dump(res, open(f'{SALIDAS}/datos/paso5.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))

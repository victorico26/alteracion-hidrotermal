"""Rutas, grilla de 30 m del área de estudio y escritura de GeoTIFF.
Las carpetas se cambian con las variables de entorno DATOS y SALIDAS."""
import math
import os
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.warp import reproject, Resampling
from rasterio.windows import Window, from_bounds

DATOS = os.environ.get('DATOS', 'datos')
SALIDAS = os.environ.get('SALIDAS', 'salidas')
ASTER_PREF = f'{DATOS}/aster/AST_L1T_00412132000153543_20250201032153_'
PRISMA_HE5 = f'{DATOS}/prisma/PRS_L2D_STD_20191213152852_20191213152857_0001.he5'
S2_PREF = f'{DATOS}/sentinel2/T18NYP_20240118T152641_'
SGC = f'{DATOS}/sgc'
CRS = 'EPSG:32618'
PIX_KM2 = 30 * 30 / 1e6  # 0,0009 km² por celda de 30 m
S2_TR = Affine(20, 0, 699960, 0, -20, 900000)

for sub in ('aster', 'prisma', 'geologia', 'blancos', 'figuras', 'datos'):
    os.makedirs(f'{SALIDAS}/{sub}', exist_ok=True)


def aoi_utm():
    return gpd.read_file(f'{DATOS}/Area_4326.shp').to_crs(CRS)


def grilla_30m():
    """Ventana de la grilla SWIR de ASTER que cubre el área, su transformación, su tamaño y la máscara del polígono."""
    aoi = aoi_utm()
    with rasterio.open(ASTER_PREF + 'SWIR_B04.tif') as s:
        w0 = from_bounds(*aoi.total_bounds, transform=s.transform)
        c0, r0 = math.floor(w0.col_off), math.floor(w0.row_off)
        win = Window(c0, r0, math.ceil(w0.col_off + w0.width) - c0, math.ceil(w0.row_off + w0.height) - r0)
        tr = s.window_transform(win)
    h, w = int(win.height), int(win.width)
    m = rasterize([(g, 1) for g in aoi.geometry], out_shape=(h, w), transform=tr, fill=0, dtype='uint8').astype(bool)
    return win, tr, (h, w), m


def leer_s2(banda):
    """Sentinel-2 L2A (línea base 05.10): reflectancia = (DN - 1000) / 10000, a 20 m."""
    with rasterio.open(f'{S2_PREF}{banda}_20m.jp2') as s:
        a = s.read(1).astype(np.float32)
    return np.where(a == 0, np.nan, (a - 1000) / 10000).astype(np.float32)


def a_grilla(a, tr, forma):
    """Promedia un arreglo de Sentinel-2 (20 m) en otra grilla."""
    out = np.full(forma, np.nan, np.float32)
    reproject(a.astype(np.float32), out, src_transform=S2_TR, src_crs=CRS, dst_transform=tr, dst_crs=CRS,
              resampling=Resampling.average, src_nodata=np.nan, dst_nodata=np.nan)
    return out


def guardar(path, arr, tr, dtype=None, nodata=None):
    arr = np.asarray(arr)
    if arr.ndim == 2:
        arr = arr[None]
    dtype = dtype or arr.dtype
    with rasterio.open(path, 'w', driver='GTiff', height=arr.shape[1], width=arr.shape[2], count=arr.shape[0],
                       dtype=dtype, crs=CRS, transform=tr, nodata=nodata, compress='deflate') as d:
        d.write(arr.astype(dtype))

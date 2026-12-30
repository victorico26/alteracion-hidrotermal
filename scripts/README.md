# Scripts

Reproducen las cifras del proyecto a partir de las imágenes originales, que cada quien debe descargar.

| Orden | Script | Qué hace | Resultado esperado |
|---|---|---|---|
| 1 | `paso1_aster.py` | Reflectancia, máscara y clases de ASTER | 13.522 expuestas; 358, 274 y 458 celdas |
| 2 | `paso2_prisma_lectura.py` | Lee PRISMA, corrige su posición y aplica la máscara | 512 celdas desnudas; error de 335,1 a 32,0 m |
| 3 | `paso3_mnf.py` | Reduce el ruido con MNF | 13 componentes de 59 |
| 4a | `paso4a_libreria_usgs.py` | Adapta los espectros del USGS a las bandas de PRISMA | 11 espectros |
| 4b | `paso4b_sam.py` | Compara cada píxel con los minerales (SAM) | caolinita 213, dickita 3, sin clasificar 296 |
| 5 | `paso5_blancos.py` | Sentinel-2, geología y blancos | 541 celdas de arcillas; 8 blancos, 130 celdas |
| 6 | `mapa_geologico.py`, `mapa_8_blancos_sin_tabla.py`, `mapa_8_blancos.py` | Mapas finales | figuras en `salidas/figuras/` |

`comun.py` tiene las rutas y las funciones compartidas.

## Cómo correrlos

```
pip install -r scripts/requirements.txt
python scripts/paso1_aster.py
python scripts/paso2_prisma_lectura.py
...
```

Se ejecutan desde la raíz del repositorio, en el orden de la tabla. Las carpetas `datos/` y `salidas/` se pueden cambiar con las variables de entorno `DATOS` y `SALIDAS`.

## Archivos que van en `datos/`

| Ruta | Qué es |
|---|---|
| `Area_4326.shp` | Polígono del área de estudio, en WGS 84 |
| `aster/` | Bandas `AST_L1T_00412132000153543_20250201032153_*.tif` |
| `prisma/` | `PRS_L2D_STD_20191213152852_20191213152857_0001.he5` |
| `sentinel2/` | `T18NYP_20240118T152641_*_20m.jp2`: B02, B03, B04, B8A, B11 y B12 |
| `sgc/` | `sgc_mgc2015_ucs.geojson` y `sgc_mgc2015_fallas.geojson`: unidades y fallas del Mapa Geológico de Colombia 2015 consultadas por el área |
| `splib07/` | `usgs_splib07.zip` |

La falla La Baja-Angostura no tiene nombre en la capa del SGC. El script la toma por su posición en la consulta (objeto 15), así que con otra descarga hay que verificar ese número.

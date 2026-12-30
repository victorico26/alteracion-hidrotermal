# Alteración hidrotermal en California-Vetas con ASTER, PRISMA y Sentinel-2

Búsqueda de minerales de alteración hidrotermal en 585 km² del distrito California-Vetas (Santander, Colombia) con tres satélites y la geología del Servicio Geológico Colombiano (SGC).

**Autor:** Víctor Julián Rico Arévalo · Proyecto final de Sensores Remotos, Especialización en Análisis Espacial, Universidad Nacional de Colombia, 2026.

> *In English: I looked for hydrothermal alteration in 585 km² of the Colombian Andes using ASTER, PRISMA and Sentinel-2. Vegetation, clouds, shadows and gaps in scene coverage left about 12 km² of exposed ground to analyze with ASTER. Eight spots show anomalies in at least two sensors near a fault or a porphyry. The results have not been checked in the field.*

![Mapa de alteración con los 8 blancos](figuras/mapa_8_blancos.png)

## Resultados

| Qué | Resultado |
|---|---|
| Área de estudio | 584,6 km² |
| Roca o suelo expuesto en ASTER | 13.522 celdas de 30 m (12,2 km²) |
| Clases ASTER | argílica 358, fílica 274, propilítica 458 celdas |
| Arcillas en Sentinel-2 | 541 celdas |
| PRISMA | 512 celdas analizables: 213 de caolinita (0,19 km²), 3 de dickita, 296 sin clasificar |
| Concentración junto a la falla La Baja-Angostura (≤ 1 km) | fílica 16,5 veces y argílica 7,4 veces lo esperado |
| Blancos (al menos 2 sensores y control geológico) | 8 blancos, 130 celdas, 0,117 km² |

El detalle de cada blanco está en [resultados/blancos.csv](resultados/blancos.csv). Los tres sensores coinciden en B4, B7 y B8.

PRISMA reconoció la caolinita por su doble absorción en 2165 y 2205 nm:

![Doblete de la caolinita](figuras/prisma_doblete_caolinita.png)

## Cómo se hizo

1. **Reflectancia y alineación.** Las tres imágenes se llevaron a la misma grilla de 30 m. PRISMA estaba corrida 335 m; después del corregistro el error quedó en 32 m.
2. **Máscaras.** Se dejó solo roca o suelo expuesto, sin nubes, sombras ni vegetación.
3. **Cocientes de bandas** en ASTER y Sentinel-2, con umbral de media más dos desviaciones estándar.
4. **PRISMA.** Reducción de ruido con MNF y comparación con la librería espectral del USGS mediante SAM, con ángulo máximo de 0,30 rad.
5. **Integración.** Un blanco exige anomalía en al menos dos sensores, a menos de 1 km de la falla o de 500 m de un pórfido.

Las 14 ecuaciones, los umbrales y las referencias están en la [memoria de cálculo](documentos/memoria_de_calculo.pdf). El [póster](documentos/poster_version_web.pdf) resume todo en una página.

## Datos usados

Este repositorio **no contiene las imágenes de satélite ni la geología original**. Cada quien debe pedirlas a su proveedor.

| Dato | Escena o versión | Fecha | Dónde se consigue |
|---|---|---|---|
| PRISMA L2D | `PRS_L2D_STD_20191213152852_20191213152857_0001` | 13-dic-2019 | [Portal PRISMA de la ASI](https://prisma.asi.it), con registro |
| ASTER L1T | `AST_L1T_00412132000153543` | 13-dic-2000 | [NASA Earthdata](https://search.earthdata.nasa.gov) |
| Sentinel-2 L2A | tile `T18NYP`, toma `20240118T152641` | 18-ene-2024 | [Copernicus Data Space](https://dataspace.copernicus.eu) |
| Geología | Mapa Geológico de Colombia 2015, 1:1.000.000 | 2015 | [SGC](https://www2.sgc.gov.co/MGC/Paginas/mgc_1M2015.aspx) |
| Espectros de minerales | USGS Spectral Library, versión 7 (splib07) | 2017 | USGS, Data Series 1035 |

## Limitaciones

- **No hay validación de campo.** Son zonas para verificar, no depósitos descubiertos, y no evalúan la viabilidad de ningún proyecto minero.
- **Casi todo está cubierto.** Los resultados describen parches de roca expuesta, no el sistema completo.
- **La caolinita puede ser supergénica.** 180 de las 213 celdas están al sur, lejos de la falla y de los pórfidos.
- **La señal junto a la falla depende de un parche.** 47 de las 66 celdas fílicas cercanas a la falla forman uno solo.
- **PRISMA pesa poco en B4 y B8.** Aporta una sola celda de dickita en cada uno. En B1, B2, B3, B5 y B6 no tuvo celdas analizables.
- **ASTER está en reflectancia TOA**, sin corrección atmosférica, y su ganancia se dedujo comparando con Sentinel-2.
- **Las escenas distan hasta 24 años** entre sí.

## Contenido

| Carpeta | Qué tiene |
|---|---|
| `documentos/` | Memoria de cálculo, póster en versión web y mapa completo en PDF |
| `figuras/` | Mapas y gráficas |
| `resultados/` | Tabla de los 8 blancos |
| `scripts/` | Código Python, desde las imágenes originales hasta los mapas |

Las instrucciones para correr el código y los archivos que necesita están en [scripts/README.md](scripts/README.md).

## Créditos y uso

PRISMA Product - © Italian Space Agency (ASI) (2019). All rights reserved. Project carried out using ORIGINAL PRISMA Products - © Italian Space Agency (ASI); the Products have been delivered under an ASI License to Use.

Contiene datos Copernicus Sentinel modificados (2024). ASTER: NASA/METI. Geología: Servicio Geológico Colombiano. Colores de edad: carta cronoestratigráfica v2026/06, © International Commission on Stratigraphy (CC BY 4.0).

Los datos y productos de terceros conservan las condiciones de su proveedor.

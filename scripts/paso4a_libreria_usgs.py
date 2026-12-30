"""Paso 4a. Adapta 11 espectros de la librería USGS splib07a a las bandas de PRISMA con una respuesta gaussiana."""
import zipfile
from comun import *

ARCHIVOS = {
    'caolinita': 'Kaolinite_CM9_BECKb', 'alunita': 'Alunite_GDS84_Na03_BECKa', 'pirofilita': 'Pyrophyllite_PYS1A_fine_gr_BECKa',
    'dickita': 'Dickite_NMNH106242_BECKb', 'illita_moscovita': 'Illite_IMt-1.a_BECKb', 'montmorillonita': 'Montmorillonite_SWy-1_BECKb',
    'clorita': 'Chlorite_SMR-13.e_lt30um_BECKb', 'epidota': 'Epidote_GDS26.b_lt75um_BECKb', 'calcita': 'Calcite_WS272_BECKa',
    'jarosita': 'Jarosite_GDS99_K_200C_Syn_BECKa', 'goethita': 'Goethite_WS222_Coarse_Gr._BECKa'}
RAIZ = 'ASCIIdata/ASCIIdata_splib07a/'
Z = zipfile.ZipFile(f'{DATOS}/splib07/usgs_splib07.zip')


def leer(n):
    return np.array([float(x) for x in Z.read(RAIZ + n).decode('latin-1').splitlines()[1:] if x.strip()])


wl, fw = np.load(f'{SALIDAS}/datos/prisma_wl.npy'), np.load(f'{SALIDAS}/datos/prisma_fwhm.npy')
sel = np.where((wl >= 2000) & (wl <= 2450))[0]
onda = leer('splib07a_Wavelengths_BECK_Beckman_0.2-3.0_microns.txt') * 1000.0  # µm a nm
lib = []
for n in ARCHIVOS.values():
    r = leer(f'ChapterM_Minerals/splib07a_{n}_AREF.txt')
    ok = (r > -1) & np.isfinite(r) & (onda > 0)
    s = fw[sel] / (2 * np.sqrt(2 * np.log(2)))
    G = np.exp(-0.5 * ((onda[ok][None] - wl[sel][:, None]) / s[:, None]) ** 2)
    lib.append((G * r[ok]).sum(axis=1) / G.sum(axis=1))
np.save(f'{SALIDAS}/datos/splib07_PRISMA_swir2.npy', np.array(lib))
print(len(lib), 'espectros en', len(sel), 'bandas')

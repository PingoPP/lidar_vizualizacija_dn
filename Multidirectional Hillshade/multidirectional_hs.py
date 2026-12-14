'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 14.12.2026
Testirano / tested: 11.11.2026

Ta algoritem je uporabljen za uporabo vizualizacijske tehnike - večsmerno senčenje oz. Multidirect Hillshade (v nadaljevanju bom uporabil besedo 'multidirectional hillshade')
That algorithm was made for visualisation tecnique - Multidirectional hillshade (in continute, I will use word 'multidirectional hillshade')


Algoritem je bil ustvarjen v sklopu diplomske naloge 
Algorithm was made as part of bachelor thesis
'''

import numpy as np
import rasterio as rio 
#import matplotlib.pyplot as plt
from pathlib import Path 
import glob
from datetime import datetime
import matplotlib.pyplot as plt


#-----------------------------------------------------------------------------------------------------------------------------------
#INPUT in OUTPUT
#-----------------------------------------------------------------------------------------------------------------------------------
#vhod pot podatka, za katero imaš namen uporabiti za multidirectional hillshade. Datoteka mora biti nujno shranjena pod .tiff ali .tif
input_dir = Path(r'C:\Users\jakad\OneDrive\Desktop\diplomska naloga') 

#izhod podatkov, kjer se bo shranila v prostoru, kjer je definiran pot. Datoteka, naj se shrani pod .tiff (bolj priročno) ali .tif
output_dir = Path(r'C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Multidirectional_Hillshade\output_data') 
output_dir.mkdir(parents=True, exist_ok=True)

files = glob.glob('*tiff' or '*.tif',
                  root_dir=input_dir,
                  recursive=True)
files=[f for f in files if '.tiff_checkpoitns' not in f]
print(f'File: {files}')

#-----------------------------------------------------------------------------------------------------------------------------------
#HILLSHADE
#-----------------------------------------------------------------------------------------------------------------------------------
def hillshade(dtm, 
              azimuth=215, 
              altitude=35, 
              cellsize_x=0.5, 
              cellsize_y=0.5, 
              zfactor: float= 1.0
            ):

    
    p = np.pad(dtm, 1, mode="edge")
    a, b, c = p[:-2, :-2], p[:-2, 1:-1], p[:-2, 2:]
    d,    f = p[1:-1, :-2],              p[1:-1, 2:]
    g, h, i = p[2:, :-2],  p[2:, 1:-1],  p[2:, 2:]

    dz_dx = ((c + 2 * f + i) - (a + 2 * d + g)) * zfactor / (8 * cellsize_x)
    dz_dy = ((g + 2 * h + i) - (a + 2 * b + c)) * zfactor / (8 * cellsize_y)

    azimuth_rad = np.radians(360.0 - azimuth + 90.0)
    zenith_rad = np.radians(90.0 - altitude)

    slope = np.arctan(np.hypot(dz_dx, dz_dy))
    aspect = np.arctan2(dz_dy, -dz_dx)

    shaded = (
        np.cos(zenith_rad) * 
        np.cos(slope) +
        np.sin(zenith_rad) * 
        np.sin(slope) * 
        np.cos(azimuth_rad - aspect)
    )

    hs = (255 * np.clip(shaded, 0, 1)).astype(np.float64)
    return hs

#-----------------------------------------------------------------------------------------------------------------------------------
#MUTLIDIRECT HILLSHADE 
#-----------------------------------------------------------------------------------------------------------------------------------
#dodajanje barve, večsmerne svetlobe
def multidirectional_hillshade(
                            dtm,  
                            resolution: float = 0.5,
                            #n:int = 16, 
                            zfactor: float = 2.0) -> np.ndarray:


    #azimuths = np.linspace(0, 360, n, endpoint=False)
    #az = azimuths


#na splošno pa koda deluje tako, da je sestavljena iz dveh osnovnih funckij in sicer : azimut (prva številka) in RGB (zadnji tri številke). Na podlagi teh lahko narediš neomejeno različnih kombinacij, ki ti jo lahko prinese sama koda
#'ime': (azimut, Red, Green, Blue).
#pri tem n in az nimata nobene povezave, saj sta povsem ločena
    lights = {
    'nw_gold':   {'azimuth': 315, 'altitude': 50, 'r': 255, 'g': 230, 'b': 180}, # Glavna svetloba
    'w_amber':   {'azimuth': 255, 'altitude': 30, 'r': 235, 'g': 155, 'b': 75},  # Topli zahod
    'sw_violet': {'azimuth': 195, 'altitude': 15, 'r': 130, 'g': 100, 'b': 150}, # Mehke sence JZ
    'se_indigo': {'azimuth': 135, 'altitude': 25, 'r': 65,  'g': 95,  'b': 175}, # Glavna nasprotna senca
    'e_cyan':    {'azimuth': 75,  'altitude': 35, 'r': 95,  'g': 165, 'b': 215}, # Svež vzhod
    'n_slate':   {'azimuth': 15,  'altitude': 20, 'r': 115, 'g': 135, 'b': 160}, # Nevtralni sever
}

#vključevanje weight z RGB, ki normalizira vsak kanal, da ostanejo v vrednosti med 0 in 1
    rgb = np.zeros(dtm.shape + (3,), dtype=float)
    weight = np.zeros(3, dtype=np.float32)
    for cfg in lights.values():
        hs = hillshade(dtm,
                    azimuth=cfg['azimuth'],
                    altitude=cfg['altitude'],
                    cellsize_x=resolution,
                    cellsize_y=resolution,
                    zfactor=zfactor) / 255.0
        color = np.array([cfg['r'], cfg['g'], cfg['b']], dtype=float)
        rgb += hs[..., None] * color
        weight += color

    return rgb / weight


raster_paths = [
    path for path in input_dir.glob('*')
    if path.is_file()
    and path.suffix.lower() in {'.tiff'}
    and output_dir.resolve() not in path.resolve().parents
]

if raster_paths:
    tif = raster_paths[0]
    with rio.open(tif) as src:
        profile = src.profile.copy()
        if profile is None:
            print(f'{ValueError} Profile ni definiran')
        dtm = src.read(1, masked=True).astype('float64') 
        resolution = abs(float(src.res[0]))
        if src.nodata is not None:
            dtm = np.where(dtm == src.nodata, np.nan, dtm)
    ext = (
        float(src.bounds.left),
        float(src.bounds.right),
        float(src.bounds.bottom),
        float(src.bounds.top)
    )
else: 
    raise FileNotFoundError('Not .tiff data in input_dir')

#izračun naklona oz. slope in glede temnosti senčenja. 
#večji naklon pomeni nižjo slope_term
dzdx, dzdy = np.gradient(dtm, resolution)
slope_deg = np.degrees(np.arctan(np.hypot(dzdx, dzdy)))
slope_term = 1 - np.clip(slope_deg / 45.0, 0, 1) * 0.5
hs = multidirectional_hillshade(dtm, resolution=resolution)
out = (np.nan_to_num(hs * slope_term[..., None]) * 255).astype("float64")

#-----------------------------------------------------------------------------------------------------------------------------------
#SHRANJEVANJE 
#-----------------------------------------------------------------------------------------------------------------------------------

def make_output_path(tif):
    out_path = output_dir / f'{tif.stem}_mhs.tiff'
    if out_path.exists():
        stamp = datetime.now().strftime('%Y%m%d_%H%M')
        out_path = out_path.with_name(f'{out_path.stem}_{stamp}{out_path.suffix}')
    return out_path

def rasterio_process(tif):
    with rio.open(tif) as src:
        dtm = src.read(1, masked=True).astype(np.float64).filled(np.nan)
        profile=src.profile.copy()


    mhs= multidirectional_hillshade(
        dtm, 
        resolution=0.5,
        zfactor=2.0
    )

    def linear_cutoff(raster, low=2, high=98):
        raster = np.asarray(raster, dtype=np.float32)
        min_val, max_val = np.nanpercentile(raster, [low, high])
        return np.clip((raster - min_val) / (max_val - min_val), 0, 1)

    mhs_stretch = np.stack([linear_cutoff(band) for band in mhs]) #mhs ima cut-off 2%!! prilagodi algoritem k temu!

    def histogram(image): 
        histo = np.zeros(shape=(256,1))
        s = image.shape
        for i in range(s[0]):
            for j in range(s[1]):
                k=image[i,j]
                histo[k,0]=histo[k,0]+1
        return histo

    valid_mhs = mhs_stretch[np.isfinite(mhs_stretch)]
    #valid_mhss = mhs[np.isfinite(mhs)]


    mhs_hist, bin_edges = np.histogram(valid_mhs, bins=256, range=(0, 1))

    #mhs_hist, bin_edges2 = np.histogram(valid_mhss)
    
    histogm = mhs_hist.reshape(-1, 1)
    plt.figure()
    plt.title('MHS s histogram stretch')
    plt.plot(bin_edges[:-1], histogm)
    plt.legend(['MHS'])
    plt.show()

    mhs = np.asarray(mhs_stretch, dtype=np.float64)
    if mhs.ndim == 2:
        mhs = mhs[np.newaxis, ...]
    elif mhs.ndim == 3 and mhs.shape[-1] < mhs.shape[0]:
        mhs = np.moveaxis(mhs, -1, 0)

    profile.update(driver='GTiff', dtype='float64', count=mhs.shape[0], weight=mhs.shape[1], width=mhs.shape[2],  compress='lzw', nodata=np.nan)


    out = make_output_path(tif)
    with rio.open(out, 'w', **profile) as dst:
        dst.write(mhs)
        print(mhs)


    return out


if not raster_paths:
    print(f'{ValueError}, sorry we do not find a data')

for tif in raster_paths:
    print(f'Shranjeno{rasterio_process(tif)}')
    break
#-----------------------------------------------------------------------------------------------------------------------------------
#HITER PRIKAZ MULTIDIRECTIONAL HILLSHADE-ja z MATPLOTLIB-om 
#-----------------------------------------------------------------------------------------------------------------------------------

#fig, ax = plt.subplots(figsize = (5, 5))

#showing = out / np.max(out)

#im = ax.imshow(showing, extent=ext)
#ax.set_title("Multidirectional hillshade")
#ax.axis("on")
#plt.show()

'''
Avtor / Author: Jaka Dacar
Nazadnje spremenjeno / Last changed: 12.12.2026
Testirano / tested: NAN

Ta algoritem je uporabljen za uporabo vizualizacijske tehnike - Openness (v nadaljevanju bom uporabil besedo 'OPNS')
That algorithm was made for visualisation tecnique - Openness (in continute, I will use word 'OPNS')


Algoritem je bil ustvarjen v sklopu diplomske naloge
Algorithm was made as part of bachelor thesis
'''

from pathlib import Path
from datetime import datetime
import rasterio as rio
import numpy as np
import glob

#-----------------------------------------------------------------------------------------------------------------------------------
#INPUT in OUTPUT
#-----------------------------------------------------------------------------------------------------------------------------------

input_dir = Path(r'C:\Users\jakad\OneDrive\Desktop\diplomska naloga')
output_dir = Path(r'C:\Users\jakad\OneDrive\Desktop\diplomska naloga\OPNS\output')
output_dir.mkdir(parents=True, exist_ok=True)

#-----------------------------------------------------------------------------------------------------------------------------------
#OPNS - computing and making dream true!
#-----------------------------------------------------------------------------------------------------------------------------------

def opns_comp(
        dem,
        cell_size: float = 0.5,       
        radius_max: int = 10,
        radius_min: int = 1,
        directions: int = 8,
        degress: bool = True

        ):

    pad = int(np.ceil(radius_max))
    #hb
    height = np.pad(dem, pad, mode='reflect')   # če rob da nezaželen rezultat, probaj 'edge'
    rows, columns = dem.shape
    #ha
    center = height[pad : pad + rows, 
                    pad :  pad + columns
                ]
    

    def elevation ( 
                    radius_max: int = 10,                #L_max [v dnevniku]
                    radius_min: int = 1,                 #L_min [v dnevniku]
                    directions: int = 8,
                    
                    #{                       #D [v dnevniku]  
                    #            'N': {'azimuths': 0},
                    #            'NE': {'azimuths': 45},
                    #            'E': {'azimuths': 90},
                    #            'SE': {'azimuths': 135},
                    #            'S': {'azimuths': 180},
                    #            'SW': {'azimuths': 225},
                    #            'W': {'azimuths': 270},
                    #            'NW': {'azimuths': 315},
                    #        }                  
    ):

            
        azimuths_deg = np.linspace(0, 360, directions, endpoint=False, dtype=np.float32)
        azimuths_rad = np.radians(azimuths_deg)
        radi = np.arange(radius_min, radius_max + 1)

        return azimuths_rad, radi


    azimuths_rad, radi = elevation(
        radius_max=radius_max,
        radius_min=radius_min,
        #n_directions=n_directions
    )



    nadir = np.zeros(dem.shape, dtype=np.float32)  #Positive [alpha]
    zenith = np.zeros(dem.shape, dtype=np.float32) #Negative [beta]
    #count = np.zeros(dem.shape, dtype=np.int32)

    for az_rad in azimuths_rad:
        dx = np.sin(az_rad)
        dy = -np.cos(az_rad)

        slope_max = np.full(dem.shape, -10 , dtype=np.float32)   
        #slope_min = np.full(dem.shape, np.inf, dtype=np.float32)

    for r in radi:
        x = int(np.round(r * dx))
        y = int(np.round(r * dy))
        if x == 0 and y == 0:
            continue

        neighbour = height [
            pad + y : pad + y + rows,
            pad + x : pad + x + columns
        ]

        # hor_dist = np.sqrt(((ia-ib)**2 + (ja-jb)**2))
        dist = np.hypot(x, y) * cell_size
        slope = (neighbour - center) / dist

        slope_max = np.fmax(slope_max, slope)
        #slope_min = np.fmin(slope_min, slope)

        #count = np.zeros(dem.shape, dtype=np.float32)
    valid = (slope_max > -10)  #& np.isfinite(slope_min)
        
    max_angle=np.arctan(slope_max)
    #min_angle=np.arctan(slope_min)

    zenith += np.where(valid, (np.pi / 2) - max_angle, 0)
    nadir += np.where(valid, (np.pi / 2) + max_angle, 0) 
        #zenith, nadir = np.array(n_directions)
        #count += valid.astype(np.int32)


    #positive_angle = []

    #for alpha in zenith:
    #    if alpha > np.pi / 2:
    #        positive_angle.append(alpha)

    #negative_angle = []

    #for betha in nadir:
    #    if betha < np.pi / 2:
    #        negative_angle.append(betha)

    #pos_opns = np.mean(positive_angle)
    #neg_opns = np.mean(negative_angle)

    pos = np.full(dem.shape, np.nan, dtype=np.float32)
    neg = np.full(dem.shape, np.nan, dtype=np.float32)

    pos = zenith / directions
    neg = nadir / directions

    if degress:
        pos = np.degrees(pos)
        neg = np.degrees(neg)


    #for az in np.radians(directions):
    #    print(int(np.round(np.sin(az))), int(np.round(-np.cos(az))))


    return pos, neg
    
def opns(
        dem,
        resolution=0.5,
        #radius_min=1,
        radius_max=10,
        n_directions = 8,
        ve_factor=1,
        no_data=None,
        degress=True
        ):

    if np.ndim(dem) == 3:
        if dem.shape[0] == 1:
            dem = dem[0]
        elif dem.shape[-1] == 1:
            dem = dem[:, :, 0]
        else:
            dem = dem[0]

    dem = np.asarray(dem, dtype=np.float32)

    if dem.ndim != 2:
        raise ValueError("Input DEM must be a 2D array.")

    if no_data is not None:
        dem = dem.copy()
        dem[dem == no_data] = np.nan
    no_data = np.isnan(dem)

    dem = dem * ve_factor
    #rad_min = max(int(np.round(radius_min)), 1)
    rad_max = min(int(np.round(radius_max)), 10)

    pos_opns, neg_opns = opns_comp(
        dem=dem,
        radius_max=rad_max,
        cell_size=resolution,
        directions=n_directions,
        degress=degress
    )

    mask = np.isnan(dem)
    pos_opns[mask] = np.nan
    neg_opns[mask] = np.nan

    return pos_opns, neg_opns

#-----------------------------------------------------------------------------------------------------------------------------------
# LINEAR STRETCH (histogram stretch) 
#-----------------------------------------------------------------------------------------------------------------------------------

def linear_stretch(raster, min_val, max_val):
    raster = np.asarray(raster, dtype=np.float32)
    
    return np.clip((raster - min_val) / (max_val - min_val), 0, 1)

pos_opns, neg_opns = opns(
                            dem,
                            resolution=0.5,
                            radius_max=10,
                        )
pos_stretch = linear_stretch(pos_opns, 65, 95)
pos_stretch = linear_stretch(neg_opns, 60, 95)

    #return pos_stretch_opns, neg_stretch_opns

    #return pos_opns, neg_opns

def relief(pos_opns, neg_opns):
    ground = 1.0

    relief = np.zeros(pos_opns.shape, dtype=np.float32)
    relief[pos_opns > 90 + ground] = 1
    relief[pos_opns < 90 + ground] = 2
    relief[np.isnan(pos_opns)] = 0

    relief[neg_opns < 90 + ground] = 2
    relief[neg_opns > 90 + ground] = 1
    relief[np.isnan(neg_opns)] = 0

    return pos_opns, neg_opns


#-----------------------------------------------------------------------------------------------------------------------------------
# SHRANJEVANJE
#-----------------------------------------------------------------------------------------------------------------------------------

def rasterio_save(dem, profile, output_path, no_data=None):
    profile = profile.copy()
    count = 1 
    profile.update(count=count, dtype=dem.dtype, nodata=no_data)

    with rio.open(output_path, "w", **profile) as dst:
        if dem.ndim == 2:
            dst.write(dem, 1)
        else:
            dst.write(dem)

for tif in sorted(input_dir.glob("*.tiff")):
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out_pos = output_dir / f"{tif.stem}_pos_opns_{stamp}.tiff"
    out_neg = output_dir / f"{tif.stem}_neg_opns_{stamp}.tiff"

    with rio.open(tif) as src:
        dem = src.read(1).astype(np.float32)
        no_data = src.nodata
        profile = src.profile.copy()

    dem[dem == -9999] = np.nan
    if no_data is not None and not np.isnan(no_data):
        dem[dem == no_data] = np.nan


    pos_opnss, neg_opnss = opns(
        dem=dem,
        resolution=0.5,
        radius_max=10,
        n_directions=16,
        no_data=no_data
    )

    rasterio_save(pos_opnss, profile, out_pos, no_data=np.nan)
    rasterio_save(neg_opnss, profile, out_neg, no_data=np.nan)

    print('Dimesion of pos_opnss: ', pos_opnss.ndim)
    print('Dimesion of pos_opnss: ', neg_opnss.ndim)
    print('Type: ', pos_opnss.itemsize, 'bytes', neg_opnss.itemsize, 'bytes')

    print("shranjeno", out_pos, out_neg)
    break  

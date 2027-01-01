'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 1.1.2026
Testirano / tested: 11.11.2026

Ta algoritem je uporabljen za uporabo vizualizacijske tehnike - odprtost oz. Openness s pomočjo metode RVT (v nadaljevanju bom uporabil besedo 'opns')
    - v tej kodi bosta definirani positive in negative opns
That algorithm was made for visualisation tecnique - Openness by a method RVT (in continute, I will use word 'opns')
    - in this code will be defined positive and negative opns

Algoritem je bil ustvarjen v sklopu diplomske naloge 
Algorithm was made as part of bachelor thesis
'''

import rvt.vis
import rvt.default
import numpy as np
from pathlib import Path
import glob 
from datetime import datetime
import matplotlib.pyplot as plt

#-----------------------------------------------------------------------------------------------------------------------------------
#INPUT in OUTPUT
#-----------------------------------------------------------------------------------------------------------------------------------

def get_path(input_dir, output_dir):

    if input_dir is None:
        input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga")
    if output_dir is None:
        output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Openness-RVT\output_data")
    output_dir.mkdir(parents=True, exist_ok=True)

    files = glob.glob('*.tiff' or '*.tif',
                    root_dir=input_dir,
                    recursive=True)

    files = [f for f in files if '.tiff_checkpoint' not in f]
    print(f'Files: {files}')

    return input_dir, output_dir

#-----------------------------------------------------------------------------------------------------------------------------------
#OPENNESS 
#-----------------------------------------------------------------------------------------------------------------------------------

def openness(tif, out):
    data_dict = rvt.default.get_raster_arr(str(tif))
    arr = np.asanyarray(data_dict['array'], dtype=np.float64)

    if arr.ndim == 3:
        if arr.shape[0] == 1:
            arr = arr[0]
        elif arr.shape[-1] == 1:
            arr = arr[:,:, 0]
        else: 
            arr=arr[0]

    dem = arr.astype(np.float64)
        
    resolution = data_dict['resolution']
    resolution_x = resolution[0]
    no_data=np.nan

    print(f'arr{dem}')
    print(f'arr.ndim= {dem.ndim}')

    if dem.ndim != 2:
        raise ValueError(f'Input must be 2D, but got {dem.ndim}')


#-----------------------------------------------------------------------------------------------------------------------------------
#OPENNESS - Positive
#-----------------------------------------------------------------------------------------------------------------------------------

    
    

    opns_arr = rvt.vis.sky_view_factor(
        dem=dem,  
        resolution=resolution_x,
        compute_svf=False,
        compute_opns=True,
        compute_asvf=False,
        svf_noise=0,
        svf_n_dir=16,
        svf_r_max=10,
        ve_factor=1,
        no_data=no_data
    )

    opns = opns_arr['opns'].astype(np.float64)

    
    output=out
    if out.exists():
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = out.with_stem(f'{out.stem}_{stamp}') 

    rvt.default.save_raster(
        src_raster_path=str(tif),
        out_raster_path=str(output),
        out_raster_arr=opns, 
        no_data=np.nan
        )
    
    return out

#-----------------------------------------------------------------------------------------------------------------------------------
#SHRANJEVANJE 
#-----------------------------------------------------------------------------------------------------------------------------------

input_dir, output_dir = get_path(input_dir = None, output_dir = None)

for tif in input_dir.rglob('*.tiff'):
    out = output_dir / f'{tif.stem}_opns.tiff' 
    
    print(f'Processing: {openness(tif, out)}')
    break
    

#-----------------------------------------------------------------------------------------------------------------------------------
#HISTOGRAM
#-----------------------------------------------------------------------------------------------------------------------------------


data = rvt.default.get_raster_arr(str(out))
stretched = np.asarray(data['array'], dtype=np.float64)
valid = np.isfinite(stretched)
histogram, edges_bin = np.histogram(stretched[valid], bins=256)

print('Minimum', np.nanmin(stretched))
print('Maximum', np.nanmax(stretched))

plt.figure()
plt.title('Histogram of visualisation POS-OPNS (without stretched)')
plt.plot(edges_bin[:-1], histogram)
plt.xlabel('pixel values')
plt.ylabel('frecquency')
plt.show()






    

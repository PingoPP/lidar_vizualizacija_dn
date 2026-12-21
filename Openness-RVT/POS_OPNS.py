'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 21.12.2026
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


input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga")
output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Openness-RVT\output_data")
output_dir.mkdir(parents=True, exist_ok=True)

files = glob.glob('*.tiff' or '*.tif',
                  root_dir=input_dir,
                  recursive=True)

files = [f for f in files if '.tiff_checkpoint' not in f]
print(f'Files: {files}')

#-----------------------------------------------------------------------------------------------------------------------------------
#OPENNESS 
#-----------------------------------------------------------------------------------------------------------------------------------

def openness(tif,
             out):
    data_dict = rvt.default.get_raster_arr(str(tif))
    arr = np.asanyarray(data_dict['array'], dtype=np.float32)

    if arr.ndim == 3:
        if arr.shape[0] == 1:
            arr = arr[0]
        elif arr.shape[-1] == 1:
            arr = arr[:,:, 0]
        else: 
            arr=arr[0]

    dem = arr.astype(np.float32)
        
    resolution = data_dict['resolution']
    resolution_x = resolution[0]
    no_data=np.nan

    print(f'arr{dem}')
    print(f'arr.ndim= {dem.ndim}')

    if dem.ndim != 2:
        raise ValueError(f'Input must be 2D, but got {dem.ndim}')


#-----------------------------------------------------------------------------------------------------------------------------------
#OPENNESS - Positive in Negative
#-----------------------------------------------------------------------------------------------------------------------------------

    
    #neg_arr = -arr

    opns_arr = rvt.vis.sky_view_factor(
        dem=dem,  #če želiš dati negativni opns jo spremeni v neg_arr // if you want negative opns, change into neg_arr 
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

    opns = opns_arr['opns'].astype(np.float32)

#NEG OPNS 
    #Če želiš definiriati oz. uporabiti Negative OPNS moraš positivie zbrisati in ohraniti samo ta del postopka
    #If you want define or use Negative OPNS, you must positive OPNS delete and saving just that part
    #if no_data is not None and not np.isnan(no_data):
        #neg_arr[arr == no_data] = no_data

    #neg_opns = opns_arr['opns'].astype(np.float32)
    
    output=out
    if out.exists():
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = out.with_stem(f'{out.stem}_{stamp}') 

    rvt.default.save_raster(
        src_raster_path=str(tif),
        out_raster_path=str(output),
        out_raster_arr=opns,  # za negative opns moraš spremeniti v neg_opns! // for negative opns you need change to neg_opns!
        no_data=np.nan
        )
    
    return out

#-----------------------------------------------------------------------------------------------------------------------------------
#SHRANJEVANJE 
#-----------------------------------------------------------------------------------------------------------------------------------


for tif in input_dir.rglob('*.tiff'):
    out = output_dir / f'{tif.stem}_opns.tiff' 
    # priporočam, da če želiš delati v negativni OPNS, spremeni ime v nekaj, da se boš lahko znašel // I recommend that if you want to work in 
    # a negative OPNS, you change the name to something that will help you keep track.
    print(f'Processing: {openness(tif, out)}')
    break
    

#-----------------------------------------------------------------------------------------------------------------------------------
#HISTOGRAM
#-----------------------------------------------------------------------------------------------------------------------------------


data = rvt.default.get_raster_arr(str(out))
stretched = np.asarray(data['array'], dtype=np.float32)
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






    





    

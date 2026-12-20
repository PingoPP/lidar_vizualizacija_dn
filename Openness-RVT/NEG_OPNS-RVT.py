'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 20.12.2026
Testirano / Tested: 11.11.2026

Ta algoritem je uporabljen za vizualizacijsko tehniko – odprtost oz. Openness s pomočjo metode RVT (v nadaljevanju bom uporabil kratico 'opns').
    - V tej kodi sta definirana pozitivni (positive) in negativni (negative) opns.
This algorithm was made for the visualization technique – Openness using the RVT method (hereinafter referred to as 'opns').
    - In this code, positive and negative opns are defined.

Algoritem je bil ustvarjen v sklopu diplomske naloge.
This algorithm was created as part of a bachelor's thesis.
'''

import rvt.vis
import rvt.default
import numpy as np
from pathlib import Path
import glob 
from datetime import datetime
import matplotlib.pyplot as plt

#-----------------------------------------------------------------------------------------------------------------------------------
# INPUT in OUTPUT
#-----------------------------------------------------------------------------------------------------------------------------------


input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga")
output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Openness-RVT\output_data")
output_dir.mkdir(parents=True, exist_ok=True)

files = glob.glob('*.tiff',
                  root_dir=input_dir,
                  recursive=True)

files = [f for f in files if '.tiff_checkpoint' not in f]
print(f'Files: {files}')

#-----------------------------------------------------------------------------------------------------------------------------------
# OPENNESS 
#-----------------------------------------------------------------------------------------------------------------------------------

def openness(tif=Path,
             out_dir=Path):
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
# OPENNESS - Positive in Negative
#-----------------------------------------------------------------------------------------------------------------------------------

    neg_arr = -arr
    if no_data is not None and not np.isnan(no_data):
        neg_arr[arr == no_data] = no_data

    opns_arr = rvt.vis.sky_view_factor(
        dem=neg_arr,  # če želiš negativni opns, spremeni v neg_arr // if you want negative opns, change it to neg_arr 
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

    #opns = opns_arr['opns'].astype(np.float32)

# NEG OPNS 
    # Če želiš definirati oz. uporabiti Negative OPNS, moraš pozitivnega izbrisati in ohraniti samo ta del postopka.
    # If you want to define or use Negative OPNS, you must delete the positive OPNS and keep only this part of the process.
   

    neg_opns = opns_arr['opns'].astype(np.float32)
    
    output = out_dir / f'{tif.stem}_opns.tiff'
    if output.exists():
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = output.with_stem(f'{output.stem}_{stamp}') 

    rvt.default.save_raster(
        src_raster_path=str(tif),
        out_raster_path=str(output),
        out_raster_arr=neg_opns,  # za negative opns moraš spremeniti v neg_opns! // for negative opns, you need to change this to neg_opns!
        no_data=np.nan
        )
    
    return output

#-----------------------------------------------------------------------------------------------------------------------------------
# SHRANJEVANJE 
#-----------------------------------------------------------------------------------------------------------------------------------


saved_files = []
for tif in files:
    saved_path = openness(tif, output_dir)
    saved_files.append(saved_path)
    print(f'Obdelano in shranjeno: {saved_path}')
    break 
    

#-----------------------------------------------------------------------------------------------------------------------------------
# HISTOGRAM
#-----------------------------------------------------------------------------------------------------------------------------------


data = rvt.default.get_raster_arr(str(out))
stretched = np.asarray(data['array'], dtype=np.float32)
valid = np.isfinite(stretched)
histogram, edges_bin = np.histogram(stretched[valid], bins=256, range=(0, 1))

plt.figure()
plt.title('Histogram of visualization POS-OPNS (unstretched)')
plt.plot(edges_bin[:-1], histogram)
plt.xlabel('Pixel values')
plt.ylabel('Frequency')
plt.show()



ERROR : AttributeError: 'NoneType' object has no attribute 'GetGeoTransform'

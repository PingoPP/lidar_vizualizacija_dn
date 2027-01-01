
'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 1.1.2026
Testirano / Tested: 11.11.2026

Ta algoritem je uporabljen za vizualizacijsko tehniko - odprtost oz. Openness s pomočjo metode RVT (v nadaljevanju bom uporabil kratico 'opns').
    - V tej kodi sta definirana pozitivni (positive) in negativni (negative) opns.
This algorithm was made for the visualization technique - Openness using the RVT method (hereinafter referred to as 'opns').
    - In this code, positive and negative opns are defined.

Algoritem je bil ustvarjen v sklopu diplomske naloge.
This algorithm was created as part of a bachelor's thesis.
'''

import rvt.vis
#import colorsys
import rvt.default
import numpy as np
from pathlib import Path
import glob 
from datetime import datetime
import matplotlib.pyplot as plt

#-----------------------------------------------------------------------------------------------------------------------------------
# INPUT in OUTPUT
#-----------------------------------------------------------------------------------------------------------------------------------

def get_path(input_dir, output_dir):

    if input_dir is None:
        input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga")

    if output_dir is None:
        output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Openness-RVT\output_data")
    output_dir.mkdir(parents=True, exist_ok=True)

    files = glob.glob('*.tiff',
                    root_dir=input_dir,
                    recursive=True)

    files = [f for f in input_dir.rglob('*.tiff') if '.tiff_checkpoint' not in f.name]
    print(f'Files: {files}')

    return(input_dir, output_dir, files)
#-----------------------------------------------------------------------------------------------------------------------------------
# OPENNESS 
#-----------------------------------------------------------------------------------------------------------------------------------

def openness(tif=Path,
             out_dir=Path):

    data_dict = rvt.default.get_raster_arr(str(tif))
    arr = np.asarray(data_dict['array'], dtype=np.float32)

    if arr.ndim == 3:
        if arr.shape[0] == 1:
            arr = arr[0]
        elif arr.shape[-1] == 1:
            arr = arr[:, :, 0]
        else: 
            arr = arr[0]

    dem = arr.astype(np.float32).copy()
        
    resolution = data_dict['resolution']
    resolution_x = resolution[0]
    no_data = data_dict['no_data']

    #print(f'arr{dem}')
    #print(f'arr.ndim= {dem.ndim}')

    if dem.ndim != 2:
        raise ValueError(f'Input must be 2D, but got {dem.ndim}')


    #-----------------------------------------------------------------------------------------------------------------------------------
    # OPENNESS - Negative
    #-----------------------------------------------------------------------------------------------------------------------------------

    #neg_arr = -dem
    if no_data is not None and not np.isnan(no_data):
        dem[arr == no_data] = np.nan

    neg_dem = -dem

    #rvt.vis.byte_scale(
    #    data=neg_dem, 
    #    c_min=2,
    #    c_max=2,
    #    high=255,
    #    low=0,
    #    no_data=np.nan
    #   )

    neg_arr = rvt.vis.sky_view_factor( 
        dem=neg_dem, # če želiš negativni opns, spremeni v neg_arr // if you want negative opns, change it to neg_arr 
        resolution=resolution_x,
        compute_asvf=False,
        compute_opns=True,
        compute_svf=False,
        svf_noise=0,
        svf_n_dir=16,
        svf_r_max=10,
        ve_factor=1,
        no_data=np.nan
    )

    #neg_opns = neg_opns.astype(np.float32)
    neg_opns = neg_arr['opns'].astype(np.float32)

    #-----------------------------------------------------------------------------------------------------------------------------------
    # NEG OPNS 
    #-----------------------------------------------------------------------------------------------------------------------------------

    # Če želiš definirati oz. uporabiti Negative OPNS, moraš pozitivnega izbrisati in ohraniti samo ta del postopka.
    # If you want to define or use Negative OPNS, you must delete the positive OPNS and keep only this part of the process.

    #neg_opns = opns_arr['opns'].astype(np.float32)

    #-----------------------------------------------------------------------------------------------------------------------------------
    # COLOR GRADIENT  
    #-----------------------------------------------------------------------------------------------------------------------------------
    #obrniti sivinsko lestvico white to black
    #c_gradient = []
    #for i in range (255, -1, -1)
    #   c_gradient.append(i, i, i)
    #neg_arr = c_gradient

    
    neg_opns = (np.nanmax(neg_opns) + np.nanmin(neg_opns)) - neg_opns

    #-----------------------------------------------------------------------------------------------------------------------------------
    # SHRANJEVANJE NEG OPNS
    #-----------------------------------------------------------------------------------------------------------------------------------

    output = out_dir / f'{tif.stem}_neg_opns.tiff'
    #output = out

    if output.exists():
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = output.with_stem(f'{output.stem}_{stamp}') 

    rvt.default.save_raster(
        src_raster_path=str(tif),
        out_raster_path=str(output),
        out_raster_arr=neg_opns,  # za negative opns moraš spremeniti v neg_opns! // for negative opns, you need to change this to neg_opns!
        no_data=np.nan
    )

    #-----------------------------------------------------------------------------------------------------------------------------------
    # VISUALIZATION - NEGATIVE OPENNESS
    #-----------------------------------------------------------------------------------------------------------------------------------

    #fig, ax = plt.subplots(figsize=(10, 8))

    #im = ax.imshow(neg_opns, cmap='gray_r')
    #ax.set_title('Negative Openness')
    #ax.axis('off')

    #plt.tight_layout()

    #visualization_path = out_dir / f'{tif.stem}_neg_opns_gray.png'

    #if visualization_path.exists():
    #    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    #    visualization_path = visualization_path.with_stem(
    #        f'{visualization_path.stem}_{stamp}'
    #    )


    return output


#-----------------------------------------------------------------------------------------------------------------------------------
# SHRANJEVANJE 
#-----------------------------------------------------------------------------------------------------------------------------------

input_dir, output_dir, files = get_path(input_dir=None, output_dir=None)

saved_files = []

for tif in files:
    saved_path = openness(tif, output_dir)
    saved_files.append(saved_path)
    break
    

#-----------------------------------------------------------------------------------------------------------------------------------
# HISTOGRAM
#-----------------------------------------------------------------------------------------------------------------------------------

data = rvt.default.get_raster_arr(str(saved_files[0]))
stretched = np.asarray(data['array'], dtype=np.float32)
valid = np.isfinite(stretched)
histogram, edges_bin = np.histogram(stretched[valid], bins=256)

print('Maximum:', np.nanmax(stretched))
print('Minimum:', np.nanmin(stretched))

plt.figure()
plt.title('Histogram of visualization NEG-OPNS (unstretched)')
plt.plot(edges_bin[:-1], histogram)
plt.xlabel('Pixel values')
plt.ylabel('Frequency')
plt.show()

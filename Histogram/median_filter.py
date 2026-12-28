"""

Median filter

"""

from scipy.ndimage import median_filter
import rasterio as rio 
from pathlib import Path
import glob
from datetime import datetime
import numpy as np
import matplotlib.pyplot as plt 



input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\SVF - RVT\output")
output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\SVF - RVT\output\histogram")
output_dir.mkdir(parents=True, exist_ok=True)
files = glob.glob('*.tiff',
                  root_dir=input_dir,
                  recursive=True)
files = [f for f in files if 'tiff.checkpoints' not in f]
print(files)


#def median_filter(input_dir, 
#                  size=None, 
#                  footprint=None, 
#                  output=output_dir,
#                  mode='reflect',
#                  cval=0.0,
#                  origin=0,
#                  axes=None,
#                ):

def median(input_path, output_dir):

    input_path = Path(input_path)

    with rio.open(input_path) as src:
        nodata=src.nodata
        profile=src.profile
        arr=src.read(1).astype(np.float32)

    kernel_size = 2 #add random odd number


    mask_nodata = (arr == nodata) if nodata is not None else np.zeros_like(arr, dtype=np.bool)
    arr_filtered = median_filter(arr, kernel_size)
    arr_filtered[mask_nodata] = nodata if nodata is not None else arr_filtered[mask_nodata]

    output = output_dir / f'{input_path.stem}_output_raster_Mediana.tiff'

    if output.exists():
        stamp=datetime.now().strftime('%Y%m%d_%H%M')
        output=output_dir / f'{input_path.stem}_{stamp}.tiff'


    profile.update(dtype=np.float32)

    with rio.open(output, 'w', **profile) as dst:
        dst.write(arr_filtered, 1)

    return output

for tiff in input_dir.glob('*.tiff'):
    output = median(tiff, output_dir)
    print(f'Saved: {output}')

#HISTOGRAM

with rio.open(output) as src: 
    arr = src.read(1)
    nodata = src.nodata

#valid = np.isfinite(stretched)
valid = np.isfinite(arr)
values = arr[valid]

if values.size == 0:
    raise ValueError("Raster does not contain valid pixel values")

histogram, bin_edges = np.histogram(values, bins=256, range=(0, 1))

plt.figure()
plt.title(f'Histogram of linear stretching with saturation of Median_filter [add visualization]') 
plt.plot(bin_edges[:-1], histogram)
plt.xlabel('pixel value')
plt.ylabel('frecquency')
plt.show()




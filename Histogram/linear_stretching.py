import numpy as np
import rvt.default
from datetime import datetime
from pathlib import Path 
import matplotlib.pyplot as plt
import glob


input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Multidirectional Hillshade - RVT\output_data")
output_dir = Path(r"c:\Users\jakad\OneDrive\Desktop\diplomska naloga\Multidirectional Hillshade - RVT\output_data\histogram")
output_dir.mkdir(parents=True, exist_ok=True)

files = glob.glob('*.tiff',
                  root_dir=input_dir,
                  recursive=True
                  )
files = [f for f in files if '.tiff.checkpoints' not in f]
print('Files : ', files)


def histogram_linear_stretching(
        input_dir,
        output,
        mode='percent', #ali valule
        low_c=2.0,
        high_c=98.0,
        save_8bit=False
    ):

    data_dict = rvt.default.get_raster_arr(str(input_dir))
    dem = np.asarray(data_dict['array'], dtype=np.float32)
    no_data = data_dict['no_data']

    valid_mask = np.isfinite(dem)
    #print(valid_mask)

    if mode == 'percent': 
        v_min, v_max = np.percentile(dem[valid_mask], [low_c, high_c])
    elif mode == 'value':
        v_min, v_max = low_c, high_c
    else: 
        raise ValueError('izbrani mode mora biti ali "PERCENT" ali  "VALUE" ')

    stretch = np.full(dem.shape, np.nan, dtype=np.float32)
    stretch[valid_mask] = np.clip((dem[valid_mask] - v_min) / (v_max - v_min), 0.0, 1.0)

    if save_8bit:
        out_arr=np.full(dem.shape, np.nan, dtype=np.uint8)
        out_arr[valid_mask]=np.round(stretch[valid_mask] * 255)
    else: 
        out_arr=stretch
        out_nodata=no_data

    output = output_dir / f'{tif.stem}_output_raster.tiff'
    if output.exists():
        stamp=datetime.now().strftime('%Y%m%d_%H%M')
        output=output_dir / f'{tif.stem}_output_raster_{stamp}.tiff'
        
    else:
        print('Datoteka že obstaja')
    #print(output_raster)

    
    rvt.default.save_raster(
        src_raster_path=str(input_dir),
        out_raster_path=str(output),
        out_raster_arr=out_arr,
        no_data=out_nodata
    )
    
    return output, v_min, v_max

for tif in input_dir.glob('*.tiff'):
    out ='{output_dir} / {tif.stem}_linear_stretched'
    saved_path, v_min, v_max = histogram_linear_stretching(tif, out)
    print(f'Shranjeno: {saved_path}')

data = rvt.default.get_raster_arr(str(saved_path))
stretched = np.asarray(data["array"], dtype=np.float32)
valid = np.isfinite(stretched)

histogram, bin_edges = np.histogram(stretched[valid], bins=256, range=(0, 1))

plt.figure()
plt.title('Histogram of linear stretching with saturation of [X]') #X = izbrana vizualizacija za katero je bil uporabljen histogram
plt.plot(bin_edges[:-1], histogram)
plt.show()

import numpy as np
import rvt.default
from datetime import datetime
from pathlib import Path 
import glob


input_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Multidirectional Hillshade - RVT\output_data")
output_dir = Path(r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\Multidirectional Hillshade - RVT\output_data\histogram")
output_dir.mkdir(parents=True, exist_ok=True)

files = glob.glob('*.tiff',
                  root_dir=input_dir,
                  recursive=True
                  )
files = [f for f in files if '.tiff.checkpoints' not in f]
print('Files : ', files)


def linear_stretching(
        input_dir,
        output,
        mode='percent',
        low_c=2.0,
        high_c=98.0,
        save_8bit=False
):

    data_dict = rvt.default.get_raster_arr(str(input_dir))
    dem = np.asarray(data_dict['array'], dtype=np.float64)
    no_data = data_dict['no_data']

    valid_mask = np.isfinite(dem)

    if mode == 'percent': 
        v_min, v_max = np.percentile(dem[valid_mask], [low_c, high_c])
    elif mode == 'value':
        v_min, v_max = low_c, high_c
    else: 
        raise ValueError('izbrani mode mora biti ali "PERCENT" ali  "VALUE" ')

    #DODAJ ŠE LINEAR STRETCHING 
    #PA 8-BITNI ČE ŽELIŠ 
    #RVT
    #SAVING - datetime!

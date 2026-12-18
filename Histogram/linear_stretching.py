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

stretch_parameter = {
    
    'hillshade':{
        'mode': 'percent',
        'low': 2,
        'high': 98
    #2% odrez!
    },
    'multidirectional_hillshade':{
        'mode': 'percent',
        'low': 2,
        'high': 98
    #2% odrez!
    },
    'slrm_def':{
    #SLRM, ki se uproablja na splošno
        'mode': 'value',
        'low': -1.0,
        'high': 1.0
    },
    'slrm_flat':{
    #SLRM, ki se uporablja za zelo raven teren
        'mode': 'value',
        'low': -0.5,
        'high': 0.5
    },
    'slrm_steep':{
    #SLRM, ki se uporablja za strm / razgiban teren
        'mode': 'value',
        'low': -2.0,
        'high': 2.0
    },
    'opns_pos_def':{
    #OPNS-POSITIVE, ki se uporablja na splošno
        'mode': 'value',
        'low': 65,
        'high': 95,
    },
    'opns_pos_flat':{
    #OPNS-POSITIVE, ki se uporablja za zelo raven teren
        'mode': 'value',
        'low': 85,
        'high': 91,
    },
    'opns_pos_steep':{
    #OPNS-POSITIVE, ki se uporablja za strm / razgiban teren
        'mode': 'value',
        'low': 55,
        'high': 95,
    },
    'opns_neg_def':{
    #OPNS-NEGATIVE, ki se uporablja na splošno
        'mode': 'value',
        'low': 60,
        'high': 95
    },
    'opns_neg_flat':{
    #OPNS-NEGATIVE, ki se uporablja za zelo raven teren
        'mode': 'value',
        'low': 75,
        'high': 95
    },
    'opns_neg_steep':{
    #OPNS-NEGATIVE, ki se uporablja za strm / razgiban teren
        'mode': 'value',
        'low': 45,
        'high': 95
    },
    'svf_def':{
    #SVF_def, ki se uporablja na splošno
        'mode': 'value',
        'low': 0.65,
        'high': 1.0
    },
    'svf_flat':{
    #SVF_flat, ki se uporablja za zelo raven teren
        'mode': 'value',
        'low': 0.9,
        'high': 1.0
    },
    'svf_steep':{
    #SVF_steep, ki se uporablja za strm / razgiban teren
        'mode': 'value',
        'low': 0.55,
        'high': 1.0
    }
}

visualization = 'multidirectional_hillshade' 

"""
    #'hillshade',
    #'multidirectional_hillshade',
    #'slrm_def',
    #'slrm_flat',
    #'slrm_steep',
    #'opns_pos_def',
    #'opns_pos_flat',
    #'opns_pos_steep',
    #'opns_neg_def',
    #'opns_neg_flat',
    #'opns_neg_steep',
    #'svf_def',
    #'svf_flat',
    #'svf_steep'
"""

params = stretch_parameter[visualization] 


def histogram_linear_stretching(
        input_dir,
        output,
        stretch_parameter,
        #mode='percent', #ali value
        #low_c=2.0,
        #high_c=98.0,
        save_8bit=False
    ):

    data_dict = rvt.default.get_raster_arr(str(input_dir))
    dem = np.asarray(data_dict['array'], dtype=np.float32)
    no_data = data_dict['no_data']

    valid_mask = np.isfinite(dem)
    #print(valid_mask)

    mode = stretch_parameter['mode']
    low_c = stretch_parameter['low']
    high_c = stretch_parameter['high']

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
    out =f'{output_dir} / {tif.stem}_linear_stretched'
    saved_path, v_min, v_max = histogram_linear_stretching(tif, out, params)
    print(f'Shranjeno: {saved_path}')

data = rvt.default.get_raster_arr(str(saved_path))
stretched = np.asarray(data["array"], dtype=np.float32)
valid = np.isfinite(stretched)

histogram, bin_edges = np.histogram(stretched[valid], bins=256, range=(0, 1))

plt.figure()
plt.title(f'Histogram of linear stretching with saturation of {visualization}') 
plt.plot(bin_edges[:-1], histogram)
plt.xlabel('pixel value')
plt.ylabel('frecquency')
plt.show()

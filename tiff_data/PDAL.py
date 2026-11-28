'''
Koda je začasna, saj gre za eksperiment in preverjanje številk za izhodne datoteke v oblik .tiff date
Zaenkrat je največji problem, da je precej no fill. Pri stalnem eksprementiranju moramo najti idealno razmerje med njima, saj ne želim uporabiti 
orodja v QGIS-u - Fill No Data.

28.11.2026

     - 9min 36 sek - 9784705 points
     - 13min 29 sek - isto število točk - 'window_size':6,'radius':3
     - 19min 34 sek - resolution=0.5, window_size=3, radius=5
     - 18min 12 sek - resolution=0.5, window_size=6, radius=5
     - 47min 21 sek - resolution=0.25, window_size=6, radius=5

'''

import json 
import pdal 

pipeline_json = {
    'pipeline': [
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_464_88.laz",
        },
        {
            'type': 'filters.elm',
            'cell': 10.0,
            'threshold': 0.5
        },
        {
            'type': 'filters.outlier',
            'method': 'radius',
            'radius': 1.0,
            'min_k': 2,
        },
        {
            'type': 'filters.smrf',
            'window': 10,
            'scalar': 1.25,
            'slope': 0.3,
            'threshold': 0.45,
            'returns': 'last',
            'cell': 0.5,
        },
        {
            'type': 'filters.range', 
            'limits': 'Classification[2:2], Classification[6:6]',
        },
        {
            'type':'writers.las',
            'filename': r'C:\Users\jakad\Downloads\jakadacar_4.laz',
            'forward': 'all',
            'minor_version': '4',
            'dataformat_id': '8'
        },
        {
            'type':'writers.gdal',
            'filename': r'C:\Users\jakad\Downloads\jakadacar_4.tiff', 
            'resolution': 0.25, #0.5
            'output_type': 'idw',
            'gdaldriver': 'GTiff',
            'nodata': -9999,
            #Vedno upoštevaj formulo resolution * window_size = window
            #V tem primeru je velikost okna 3
            #Funkcija pa je, da zapolni čim večje praznine, ki jih je pustil filter SMRF
            'window_size': 3,#prej sem imel 6  
            #Iskalni radius je 5 metrov
            'radius': 7 #prej sem imel 3 
        }

    ]
}

pipeline = pdal.Pipeline(json.dumps(pipeline_json))

try: 
    count = pipeline.execute()
    print(f"{count} število točk ")
except Exception as e:
    print(f"ERROR: {e}")

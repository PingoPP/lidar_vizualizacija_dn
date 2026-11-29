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

30.11.2026

     - 59min 17 sek - resolution=0.25, window_size=3, radius=7
     - 11min 22 sek - resolution=0.5, window_size=3, radius=1.5, power=2
     - 10min 39 sek - -II- [samo območje zamenjal - len(las.points) = 9844089]
     - 11min 2 sek - -II- [dodal 'ignore'[7:7] in output_type='idw']
     - 11min 48 sek - -II- [zbrisal filters.elm]
     - 11min 48 sek- -II- window_size=5, radius=2.5

'''

import json 
import pdal 

pipeline_json = {
    'pipeline': [
        {
            'type': 'readers.las',
            'filename': r".laz",
        },
        #{
        #    'type': 'filters.elm',
        #    'cell': 10.0,
        #    'threshold': 0.5
        #},
        {
            'type': 'filters.outlier',
            'method': 'radius',
            'radius': 1.0,
            'min_k': 2,
        },
        {
            'type': 'filters.range', 
            'limits': 'Classification[2:2], Classification[6:6]',
        },
        {
            'type': 'filters.smrf',
            'window': 10,
            'scalar': 1.25,
            'slope': 0.3,
            'threshold': 0.45,
            'returns': 'last, only',
            'cell': 0.5,
            'ignore': 'Classification[7:7]',
        },
        {
            'type':'writers.las',
            'filename': r'.laz',
            'forward': 'all',
            'minor_version': '4',
            'dataformat_id': '8'
        },
        {
            #IDW - Inverse Distance Weigthes - to ja napgostoejša raba pri izdelavi DEM
            #za uravnoteženje oblakov med sabo v rasterski datoteki. 
            'type':'writers.gdal',
            'filename': r'.tiff', 
            'resolution': 0.5, #0.5
            'output_type': 'idw',
            'gdaldriver': 'GTiff',
            'nodata': -9999,
            #Funkcija pa je, da zapolni čim večje praznine, ki jih je pustil filter SMRF
            'window_size': 5,#prej sem imel 6  
            #Iskalni radius je 5 metrov
            'power': 2, #Eksponentna razdalja, ko izračuna med IDW. Bližje točki imajo višjo pomembnost kot tiste, ki so nekoliko oddaljene 
            'radius': 2.5, #prej sem imel 3 
            'output_type': 'idw'
        }

    ]
}

pipeline = pdal.Pipeline(json.dumps(pipeline_json))

try: 
    count = pipeline.execute()
    print(f"{count} število točk ")
except Exception as e:
    print(f"ERROR: {e}")


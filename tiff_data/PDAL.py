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
     - 12min 24 sek - -II- output_type='all'
     - 12min 51 sek - filters.smrf --> slope = 0.15; threshold = 0.25 ; -II-
     - 10min 28 sek - filters.smrf --> scalar = 1.5, slope = 0.4, threshold = 0.25; -II-

31.11.2026
     - 12min 40 sek - filters.assign, assignment=classification[:]=0
     - 3min 33 sek - samo readers.las, filters.range, writers.las, writers.gdal

2.12.2026

Spremenil teksturo kode, ter poenostavil, za čim bolj kvalitetno vizualizacijo
Uporaba matematičnega filtera delaunay

'''



import json 
import pdal 

pipeline_json = {
    'pipeline': [
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_463_90.laz",
        },
        #{
        #    'type': 'filters.elm',
        #    'cell': 10.0,
        #    'threshold': 0.5
        #},
        #{
        #    'type': 'filters.outlier',
        #    'method': 'radius',
        #    'radius': 1.0,
        #    'min_k': 2,
        #},
        #{
        #    'type': 'filters.assign',
        #    'assignment': 'Classification[:]=0', #ponastavi vrednost atributa Classification na 0 (več informacij glej filters.range)
        #},
        #{
        #    'type': 'filters.smrf',
        #    'window': 10,
        #    'scalar': 1.5, #1.25
        #    'slope': 0.4, #0.3 #0.15
        #    'threshold': 0.25, #0.45 
        #    'returns': 'last, only',
        #    'cell': 0.5,
        #    'ignore': 'Classification[7:7]',
        #},
        {
            'type': 'filters.range',                     
            'limits': 'Classification[2:2], Classification[6:6]',
        },
        {
            'type':'writers.las',
            'filename': r'C:\Users\jakad\Downloads\jakadacar14.laz',
            'forward': 'all',
            'minor_version': '4',
            'dataformat_id': '8'
        },
        {
            #IDW - Inverse Distance Weigthes - to ja napgostoejša raba pri izdelavi DEM
            #za uravnoteženje oblakov med sabo v rasterski datoteki. 
            'type':'writers.gdal',
            'filename': r'C:\Users\jakad\Downloads\jakadacar14.tiff', 
            'resolution': 0.5, #0.5 [resolution] * sqrt(2)
            'output_type': 'idw',
            'gdaldriver': 'GTiff',
            'nodata': -9999,
            #Funkcija pa je, da zapolni čim večje praznine, ki jih je pustil filter SMRF
            'window_size': 5,#prej sem imel 6  
            #Iskalni radius je 5 metrov
            'power': 2, #Eksponentna razdalja, ko izračuna med IDW. Bližje točki imajo višjo pomembnost kot tiste, ki so nekoliko oddaljene 
            'radius': 2.5, #prej sem imel 3 
        }

    ]
}

pipeline = pdal.Pipeline(json.dumps(pipeline_json))

try: 
    count = pipeline.execute()
    print(f"{count} število točk ")
except Exception as e:
    print(f"ERROR: {e}")

---------------------------------------------------------------------------------------------------------------------------
---------------------------------------------------------------------------------------------------------------------------
'''
82874324 število točk [velikost datoteke: 
                                        tiff = 183 MB
                                        laz = 781 MB 
                                             504_69 = 258 MB
                                             503_68 = 242 MB
                                             503_67 = 235 MB
                                             503_69 = 231 MB
                                             504_67 = 204 MB
                                             504_68 = 183 MB
                                        ]
---------------------
[t] = 16min 13.9s
---------------------

'''
import json 
import pdal 

pipeline_json = {
    'pipeline': [
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_504_69.laz",
            'tag': 'merge1'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_503_68.laz",
            'tag': 'merge2'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_503_67.laz",
            'tag': 'merge3'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_503_69.laz",
            'tag': 'merge4'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_504_67.laz",
            'tag': 'merge5'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\Downloads\GKOT_504_68.laz",
            'tag': 'merge6'
        },
        {
            'type': 'filters.merge',
            'inputs': ['merge1', 'merge2', 'merge3', 'merge4', 'merge5', 'merge6'],
            'tag': 'merged'
        },
        {
            'type': 'filters.range',
            'limits': 'Classification[2:2], Classification[6:6]',
            'inputs': ['merged'],
            'tag': 'filtered'
        },
       # {
       #     'type': 'writers.las',
       #     'inputs': ['filtered'],
       #     'filename': r'C:\Users\jakad\Downloads\CivngerHOT.laz',
       #     'forward': 'all',
       #     'minor_version': '4',
       #     'dataformat_id': '8',
       # },
        #{
        #    'type': 'writers.gdal',
        #    'inputs': ['filtered'],
        #    'filename': r'C:\Users\jakad\Downloads\CivngerNotSoHot.tiff',
        #    'resolution': 0.5,
        #    'output_type': 'idw',
        #    'gdaldriver': 'GTiff', 
        #    'nodata': -9999,
        #    'radius': 2.0, 
        #    'window_size': 3,
        #    'power': 2,
            
        #}
        {
            'type': 'filters.delaunay',
            'inputs': ['filtered'],
            'tag': 'delaunay'
        },
        {
            'type': 'filters.faceraster',
            'inputs': ['delaunay'],
            'resolution': 0.5,
            'tag': 'rasterized'
        },
        {
            'type': 'writers.raster',
            'inputs': ['rasterized'],
            'filename': r'C:\Users\jakad\Downloads\CivngerSOOO_HOOT.tiff',
            'nodata': -9999,
        }
    ]
}

pipeline = pdal.Pipeline(json.dumps(pipeline_json))

try: 
    count = pipeline.execute()
    print(f"{count} število točk ")
except Exception as e:
    print(f"ERROR: {e}")

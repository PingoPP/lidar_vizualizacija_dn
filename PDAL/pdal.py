'''
Avtor / Author: Jaka Dacar 
Nazadnje spremenjeno / Last changed: 11.12.2026
Testirano / tested: 11.12.2026

Namen:
Algoritem omogoča združevanje več vhodnih datotek v formatu .laz, filtiranje izbranih klasifikacijskih točk, 
inteprolacijo Dealunayjeve triangluacije in izvoz rezultatov v rasterski format .tiff. 

Purpose:
Algorithm enables merging multiple input files in .laz format, filtering selected classification points,
interpolation Delaunay triangulation and exporting results to raster format .tiff.

Algoritem je bil ustvarjen v sklopu diplomske naloge 
Algorithm was made as part of bachelor thesis
'''


import json 
import pdal 

pipeline_json = {
    'pipeline': [

        #input datoteke, ki jih želiš združiti.

        {
            'type': 'readers.las',
            'filename': r"xxx.laz",
            'tag': 'merge1'
        },
        {
            'type': 'readers.las',
            'filename': r"xxx.laz",
            'tag': 'merge2'
        },
        
        #lahko dodaš še več datotek, ki jih želiš združiti. 
        #POZOR: pazi, da so vse datoteke v istem koordinatnem sistemu in da so ustrezno označnene pod 'tag'!
        
        {
            'type': 'filters.merge',
            'inputs': ['merge1', 'merge2'],
            'tag': 'merged'
        },

        #Klasificiranje točk, v tem primeru so izbrane točke 2:2 oz. 2, ki predstavlja tla (ang. ground) in
        #6:6 oz. 6, ki predstavlja zgradbo (ang. building).
        #Pri tem lahko izbereš tudi druge točke, ki so jasno identificirane v atributu Classification. 
        #Več informacij o tem, kako so točke klasificirane, lahko najdeš na spletni strani https://desktop.arcgis.com/en/arcmap/latest/manage-data/las-dataset/lidar-point-classification.html

        {
            'type': 'filters.range',
            'limits': 'Classification[2:2], Classification[6:6]',
            'inputs': ['merged'],
            'tag': 'filtered'
        },

        #Interpolacija z uporabo metode Delaunayjeve triangulacije (ang. Delaunay triangulation).
        #Gre za matematični algoritem, ki povezuje točke v mrežo trikotnikov (TIN) na podlagi X in Y koordinat v prostoru. 
        #Medtem višina (Z) pa se nato interpolira znotraj ploskve posameznega trikotnika.

        #Primer: 
        '''
                                            ●  [x1, y1]
                                            /   \
                                           /     \
                                          /   ˙   \
                                         /         \
                               [x2, y2] ●-----------● [x3, y3]
                                        \         / \
                                         \       /   \
                                          \     /     \
                                           \   /       \
                                            \ /         \
                                             ●-----------●  

                                        [x4, y4]         [x5, y5]

        
        LEGENDA:
        ● = točka v prostoru (X, Y)
        ˙ = interpolacija višine (Z) znotraj ploskve trikotnika
        / \ - = povezava med točkami v mrežo trikotnikov oz. TIN

        '''

        {
            'type': 'filters.delaunay',
            'inputs': ['filtered'],
            'tag': 'delaunay'
        },

        #Po inteprolaciji z metodo Delaunayjeve triangulacije, se izvede rasterizacijo, kjer se spremeni v raster.
        #V tem primeru je uporabljena prostorska resolucija 0,5 m, ki je primerna za obravnavano območje in namen raziskave prepoznavanje arheoloških struktur.

        {
            'type': 'filters.faceraster',
            'inputs': ['delaunay'],
            'resolution': 0.5,
            'tag': 'rasterized'
        },

        #Zadnja pomembna faza je zapisovanje v datoteko, ki je v tem primeru .tiff
        #Pri tem sem še dodal 'nodata': -9999, da bodo vse prazne celice tudi prepoznane in vključene.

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



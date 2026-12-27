'''
Avtor / Author: Jaka Dacar
Nazadnje spremenjeno / Last changed: 26.12.2026

Namen:
Algoritem omogoča združevanje več vhodnih datotek v formatu .laz, ponastavitev izbranih klasifikacij, filtriranje šumnih točk, 
klasifikacijo talnih točk z metodo SMRF ter interpolacijo izbranih točk z metodo IDW. Rezultat se izvozi v rastrski format GeoTIFF (.tif).

Purpose:
The algorithm enables merging multiple input files in .laz format, resetting selected classifications, filtering noise points, 
classifying ground points using the SMRF method, and interpolating selected points using IDW. The result is exported to GeoTIFF (.tif).

Algoritem je bil razvit v okviru diplomske naloge. / The algorithm was developed as part of a bachelor's thesis.

Literatura / References:

[1] Štular, B., E. Lozić in S. Eichert 2023, Interpolation of airborne LiDAR data for archaeology. - Journal of Archaeological Science: Reports 48, str. 1-16.

[2] Pingel, J. T., K. Clarke in W. A. McBride 2013, An Improved Simple Morphological Filter for the Terrain Classification of Airborne LiDAR Data. - ISPRS Journal of Photogrammetry and Remote Sensing, str. 21-30.
'''


import json
import pdal

pipeline_json = {
    'pipeline': [

        # input datoteke, ki jih želiš združiti 

        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_503_68.laz",
            'tag': 'merge1'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_503_67.laz",
            'tag': 'merge2'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_503_69.laz",
            'tag': 'merge3'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_504_67.laz",
            'tag': 'merge4'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_504_68.laz",
            'tag': 'merge5'
        },
        {
            'type': 'readers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\GKOT_504_69.laz",
            'tag': 'merge6'
        },


        #lahko dodaš še več datotek, ki jih želiš združiti.
        #POZOR! Pazi, da bodo vse datoteke v istem koordinatnem sistemu in, da so uszrezno označene pod 'tag'
        
        {
            'type': 'filters.merge',
            'inputs': ['merge1', 'merge2', 'merge3', 'merge4', 'merge5', 'merge6'],
            'tag': 'merged'
        },

        #gre za filter, kjer so določene točke dodeljnje, kjer nato nastavi neko vrednost dimenzije.
        #v tem primeru smo dali vrednost klasifikaciji 6, ki je predstavljen po ASPRS buidling oz. zgradba
        
        {
            'type': 'filters.assign',
            'inputs': ['merged'],
            'value': 'Classification = 0 WHERE Classification != 6'
        },

        # ELM (Extended Local Minimum)
        # Filter prepoznava nizke osamelce na podlagi lokalnih
        # višinskih razlik v oblaku točk.
        #
        # prepoznanim točkam dodeli klasifikacijo 7 (low noise).
        # točke se s tem še ne izbrišejo iz oblaka, temveč se
        # označijo kot šum za nadaljnjo obdelavo. 
        
        {
            'type': 'filters.elm'
        },

        #filters.outlier, je filter, kjer je sta uporabljnei dve metodi ['method']:
                                                                        #statistical
                                                                        #radius
        #Obe dve metodi filtriranja dodelita klasifikaciji vrednost za popolno odstranitev točk, pri čemer odstrani le točke, ki je izstopajoč
        #največkrat se to pojavlja kot low_noise [7] 
        #uporabili smo metodo statistical:
        #mena_k = 8 --> število najbližjih sosedov
        #multiplier = 3.0 --> množitelj standardnega odklona
        #Filter je uporabljen samo na točkah, katerih klasifikacija
        # ni 6 (zgradbe). Prepoznanim osamelcem dodeli klasifikacijo 7

        {
            'type': 'filters.outlier',
            'method': 'statistical',
            'mean_k': 8,
            'multiplier': 3.0,
            'where': 'Classification != 6'
        },

        #smrf = The Simple Morphological Filter [priporočam, da preberete članek [2]]
        # Metoda temelji na morfološki analizi površine in omogoča
        # razvrščanje točk na talne in netalne točke.
        #
        # Uporabljeni parametri so izbrani na podlagi literature [1].
        #
        # cell      - velikost celice
        # scalar    - faktor skaliranja
        # slope     - naklonski prag
        # threshold - višinski prag
        # window    - velikost analiznega okna
        #
        # Parametra ignore preprečujeta vključevanje izbranih
        # klasifikacij v postopek klasifikacije talnih točk.


        {
            'type': 'filters.smrf',

            # Številke so bile izbrane po članku [1]

            'cell': 1.0,
            'scalar': 1.5,
            'slope': 0.2,
            'threshold': 0.5,
            'window': 18.0,
            'ignore': 'Classification[6:7]'
        },

        #izbrano območje za ohranjanje točk, medtem ostalo se odstrni
        #V tem primeru se ohranita samo TLA in ZGRADBE 
        
        {
            'type': 'filters.range',
            'limits': 'Classification[2:2],Classification[6:6]'
        },


        #shranjevanje datoteke v laz za pregled 
        
        {
            'type': 'writers.las',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\zdruzeno_tla_stavbe.laz"
        },


        #shranjevanje datoteke v tiff za vizualizacijo
        #uporabljena je ločljivost 0.5
        #uporabljena je tudi interpolacija IDW - inverse distance weighted
        
        
        #metoda IDW temelji na predpostavki, da so si prostorsko bližje točke bolj podobne kot oddaljene. 
        #prii interpolaciji se vrednost neznane lokacije izračuna na podlagi okoliških merjenih točk, 
        #pri čemer imajo bližje točke večji vpliv na rezultat kot bolj oddaljene.
        """
        
                          ●
                           \
                            \
                    ●-------○-------●
                            /
                           /
                          ●

            ○ = Lokacija napovedi
            ● = Merjene točke

        """
        
        
        {
            'type': 'writers.gdal',
            'filename': r"C:\Users\jakad\OneDrive\Desktop\diplomska naloga\laz data\arheo_DMR_stavbe_05m.tif",
            'resolution': 0.5,
            'output_type': 'idw',
            'power': 2.0,
            'radius': 1.5,
            'gdaldriver': 'GTiff'
        }
    ]
}

pipeline = pdal.Pipeline(json.dumps(pipeline_json))

try: 
    count = pipeline.execute()
    print(f"{count} število točk ")
except Exception as e:
    print(f"ERROR: {e}")

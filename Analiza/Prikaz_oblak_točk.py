import open3d as o3d
#import matplotlib.pyplot as plt
import laspy 
import numpy as np

las = laspy.read(r"xxx.laz")

#stiskanje oblaka točk v matriko, da bo nekoliko lažje za obdelavo in prikazovanje
points = np.vstack((las.x, las.y, las.z)).transpose()

#prikaz oblaka točk in priprava za nadaljno obdelavo 
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(points)

#izbrane točke za barvanje glede na klasifikacijo
color = np.zeros((len(points), 3))

color[las.classification == 2] =  [0.549, 0.337, 0.294] #rjava
color[las.classification == 3] =  [0.596, 0.875, 0.541] #svetla zelena
color[las.classification == 4] = [0.173, 0.627, 0.173] #zelena
color[las.classification == 5] =  [0.000, 0.392, 0.000] #temna zelena
color[las.classification == 6] = [0.839, 0.153, 0.157] #rdeča
color[las.classification == 7] = [0.498, 0.498, 0.49] #siva
#ostale klasifikacije bodo imeli črno barvo

pcd.colors = o3d.utility.Vector3dVector(color)
o3d.visualization.draw_geometries([pcd], window_name="PointClouds visualization")




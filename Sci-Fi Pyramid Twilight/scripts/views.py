"""four more 16:9 cameras, each with its own ink object"""
from lib import *; import ink
VIEWS=[('View_2_Gate',(1.0,7.4,1.9),(-3.35,15.3,2.35),30,{'02':1.3,'05':1.2}),
       ('View_3_Scarab_Low',(.9,8.2,1.0),(3.7,16.3,2.0),30,{'04':1.05,'02':1.2}),
       ('View_4_Pyramid_Drones',(12,41,25),(14.5,112,16.5),32,{'02':1.3,'05':1.3}),
       ('View_5_Aerial',(13,-9,11),(2.5,45,5.2),26,{'02':.95,'03':.95,'04':.85,'01':.9})]
def add():
    s=S(); main_cam=s.camera
    for n,p,t,l,sc in VIEWS:
        d=bpy.data.cameras.new('Camera_'+n); d.lens=l; d.sensor_width=36; d.clip_end=8000; o=bpy.data.objects.new('Camera_'+n,d); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); coll('06_Cosmic_Sky_And_Lighting').objects.link(o)
        s.camera=o; bpy.context.view_layer.update(); print(n); ink.build('_'+n,sc,True)
    s.camera=main_cam

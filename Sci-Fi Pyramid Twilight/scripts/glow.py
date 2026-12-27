"""turquoise energy lights"""
from lib import *
from pyramid import PYC,YAW,NC,CH,half; from sky import lamp
TQ=(.06,1.,.92); BL=(.03,.62,1.)
def build(st):
    P=Matrix.Translation((*PYC,0))@rotz(YAW); zt=NC*CH
    lamp('Light_Reactor_Core','POINT',P@Vector((0,0,zt+2.9)),TQ,1500,shadow_soft_size=.6)
    for nm,F in(('L',rotz(-math.pi/2)),('R',rotz(0))): lamp(f'Light_Generator_Hub_{nm}','POINT',P@F@Vector((0,-half(10.2)-4.6,12.6)),TQ,330,shadow_soft_size=.5,use_shadow=False)
    for k,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): lamp(f'Light_Conduit_{k+1:02d}','POINT',P@Vector((sx*5.4,sy*5.4,zt+2.2)),TQ,90,shadow_soft_size=.3,use_shadow=False)
    if 'g' in st:
        import gate; X=gate.X(); o=lamp('Light_Portal','AREA',X@Vector((0,-.5,-.15)),BL,130,shape='DISK',size=2.6); o.rotation_euler=(X.to_3x3()@Vector((0,-1,-.35))).to_track_quat('-Z','Y').to_euler()
        lamp('Light_Portal_Ring','POINT',X@Vector((0,-.75,0)),BL,22,shadow_soft_size=.4)
        lamp('Light_Portal_Foot','POINT',X@Vector((0,-.9,-1.75)),BL,16,shadow_soft_size=.3,use_shadow=False)
    if 'd' in st:
        import drones
        for nm,p,e in drones.LIGHTS: lamp(nm,'POINT',p,TQ,e,shadow_soft_size=.3,use_shadow=False)

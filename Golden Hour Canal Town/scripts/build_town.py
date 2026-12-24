"""Builds the whole scene from an empty file.  blender -b --python scripts/build_town.py"""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import bpy
import numpy as np
import gt_core as C

T0 = time.time()


def log(*a): print('[%6.1fs]' % (time.time() - T0), *a, flush=True)


def load_textures():
    d = os.path.join(ROOT, 'textures'); im = {}
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'):
            b = bpy.data.images.load(os.path.join(d, f)); b.name = f[:-4]; b.pack(); im[b.name] = b
    return im


def build(save=True, life=True):
    import gt_materials as M, gt_ground as GR, gt_assets as A, gt_buildings as B, gt_nature as N, gt_town as T, gt_look as LK
    C.reset(); GR.decal_empties(); M.build(load_textures()); log('materials', len(C.MATS))
    A.build(); log('assets'); log('trees (leaves, height)', N.build_library())
    T.heroes(); log('hero houses'); n, gardens = T.background(); log('background houses', n)
    T.villas(N.height); B.flush_shared(); log('villas + shopfronts')
    GR.build_ground(B.FOOT); bed = GR.build_canal(); log('ground + canal')
    br = [GR.build_bridge('Bridge_Main', GR.BR1_Y), GR.build_bridge('Bridge_North', GR.BR2_Y, 3.0, 1.15)]; GR.railings(); GR.build_fountain(); log('bridges, rails, fountain')
    N.hills(); log('hill trees', N.hill_trees()); log('town trees', N.town_trees(gardens, B.FOOT)); log('grass', N.curb_grass(B.FOOT))
    boats = []
    if life:
        import gt_props as PR, gt_life as LF, gt_fx as FX
        boats = PR.build(br); log('props'); LF.build(br); log('life'); FX.build(br, B.CHIMS); log('fx')
    GR.build_water(bed, boats); log('water')
    log('instances', C.flush(C.col('INSTANCES')))
    LK.world(); LK.sun(); LK.camera('CAM_01_Hero', (2.3, -52.0, 19.0), None, 35.0, True, pitch=12.26); LK.volumes(); LK.render_settings(); LK.compositor()
    if life: PR.cameras()
    if save:
        p = os.path.join(ROOT, 'golden_hour_canal_town.blend'); bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); log('saved %.1f MB' % (os.path.getsize(p) / 1e6))


if __name__ == '__main__':
    build()

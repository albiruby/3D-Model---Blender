"""Renders the ten saved cameras to renders/.

  blender -b golden_hour_canal_town.blend --python scripts/render_views.py -- [--only 01,04] [--samples 48] [--width 1920] [--skip-existing]

Without a GPU this is a path-traced CPU job: count on several minutes per view.
"""
import argparse
import os
import sys
import time
import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument('--only', default=''); p.add_argument('--samples', type=int, default=48); p.add_argument('--hero-samples', type=int, default=96)
    p.add_argument('--width', type=int, default=1920); p.add_argument('--out', default=os.path.join(ROOT, 'renders')); p.add_argument('--skip-existing', action='store_true')
    a = p.parse_args(argv)
    if not any(o.name.startswith('CAM_01') for o in bpy.data.objects):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'golden_hour_canal_town.blend'))
    sc = bpy.context.scene; os.makedirs(a.out, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = a.width, a.width * 9 // 16
    only = [k for k in a.only.split(',') if k]
    for c in sorted((o for o in bpy.data.objects if o.type == 'CAMERA'), key=lambda o: o.name):
        num = c.name.split('_')[1]; path = os.path.join(a.out, c.name[4:].lower() + '.png')
        if (only and num not in only) or (a.skip_existing and os.path.exists(path)): continue
        sc.camera = c; sc.cycles.samples = a.hero_samples if num == '01' else a.samples
        sc.render.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True)
        print('VIEW', c.name, '%.0fs' % (time.time() - t), path, flush=True)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])

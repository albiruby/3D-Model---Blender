"""Sky, sun, camera, volumetrics, compositor (bloom) and render settings."""
import math
import bpy
import numpy as np
from mathutils import Vector
from gt_core import MB, MATS, col, G, S
from gt_materials import sky_color, SUN, new, out, hexc

def world():
    w = bpy.data.worlds.new('Golden_Hour'); bpy.context.scene.world = w
    if w.node_tree is None: w.use_nodes = True
    w.node_tree.nodes.clear(); g = G(w.node_tree)
    d = g.normalize(g.tc('Generated')); x, y, z = g.sep(d)
    c = sky_color(g, d, True)
    c = g.mix(g.smooth(.0, -.12, z), c, hexc('#b08a62', .55))          # warm ground bounce below the horizon
    cam = g.lp('Is Camera Ray')
    c = g.mix(g.max(cam, g.lp('Is Glossy Ray')), c * (1.10, .98, .80), c)      # warmer fill in the shade, true sky for the eye and reflections
    b = g.node('ShaderNodeBackground', {'Color': c, 'Strength': g.lerp(cam, g.lerp(g.lp('Is Glossy Ray'), .92, 1.12), 1.26)})
    o = g.t.nodes.new('ShaderNodeOutputWorld'); g.t.links.new(b.s, o.inputs['Surface'])
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 1024


def sun():
    l = bpy.data.lights.new('Sun_GoldenHour', 'SUN'); l.energy = 9.5; l.color = (1.0, .74, .47)
    l.angle = math.radians(1.6)           # wide disc: penumbra widens with distance from the caster (PCSS look)
    o = bpy.data.objects.new('Sun_GoldenHour', l); col('LIGHTING').objects.link(o)
    o.rotation_euler = Vector(SUN).to_track_quat('Z', 'Y').to_euler(); o.location = Vector(SUN) * 120
    return o


def look_at(loc, tgt): return (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def camera(name, loc, tgt, lens, active=False, pitch=None, fstop=None, focus=None):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36; c.clip_end = 6000; c.clip_start = .05
    o = bpy.data.objects.new(name, c); col('CAMERAS').objects.link(o); o.location = loc
    o.rotation_euler = (math.radians(90 - pitch), 0, 0) if pitch is not None else look_at(loc, tgt)
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus
    if active: bpy.context.scene.camera = o
    return o


def volumes(density=.0008, beams=.016):
    """Thin warm air over the town plus denser pockets in the arched alleys so sunbeams resolve."""
    def vol(name, d, aniso, c):
        m, g = new(name); o = g.t.nodes.new('ShaderNodeOutputMaterial')
        v = g.node('ShaderNodeVolumeScatter', {'Color': c, 'Density': d, 'Anisotropy': aniso}); g.set(o.inputs['Volume'], v); return m
    vol('GT_Vol_Air', density, .35, (1.0, .80, .56)); vol('GT_Vol_Beam', beams, .45, (1.0, .78, .50))
    mb = MB(); mb.box((8, 28, 7.2), (120, 190, 15.6)); mb.build('Volume_TownAir', [MATS['GT_Vol_Air']], col('ATMOSPHERE'))
    for n, c, s, a in (('Volume_Alley', (2.6, 46, 3.6), (5.6, 24, 7.0), 0), ('Volume_ArchWest', (-20.5, 16.8, 3.2), (13, 7.0, 6.2), .1)):
        mb = MB(); mb.box((0, 0, 0), s); o = mb.build(n, [MATS['GT_Vol_Beam']], col('ATMOSPHERE')); o.location = c; o.rotation_euler = (0, 0, a)


def compositor(strength=.55):
    """AO multiply, bloom, gentle grade. Built as a compositing node group (Blender 5 API)."""
    sc = bpy.context.scene; vl = sc.view_layers[0]; vl.use_pass_ambient_occlusion = True
    nt = bpy.data.node_groups.new('GT_Compositor', 'CompositorNodeTree'); sc.compositing_node_group = nt; sc.render.use_compositing = True
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N, L = nt.nodes, nt.links.new
    rl = N.new('CompositorNodeRLayers')
    ao = next(o for o in rl.outputs if o.name in ('Ambient Occlusion', 'AO'))
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .26
    L(rl.outputs['Image'], mx.inputs[6]); L(ao, mx.inputs[7])
    gl = N.new('CompositorNodeGlare'); gl.inputs['Type'].default_value = 'Bloom'; gl.inputs['Quality'].default_value = 'High'
    for k, v in dict(Threshold=1.9, Smoothness=.35, Strength=strength, Saturation=1.0, Size=.42, Maximum=14.0).items(): gl.inputs[k].default_value = v
    gl.inputs['Clamp'].default_value = True
    L(mx.outputs[2], gl.inputs['Image'])
    out_ = N.new('NodeGroupOutput'); L(gl.outputs['Image'], out_.inputs[0])
    for i, n in enumerate((rl, mx, gl, out_)): n.location = (i * 260, 0)


def render_settings(w=1920, h=1080, spp=192):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 14; c.volume_bounces = 0
    c.sample_clamp_indirect = 6.0; c.sample_clamp_direct = 0.0; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .5
    c.use_light_tree = True; c.dicing_rate = 1.0; c.max_subdivisions = 9; c.offscreen_dicing_scale = 6.0
    r.use_persistent_data = False; r.film_transparent = False; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = 0.45

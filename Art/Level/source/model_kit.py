"""Parts for scenes that are modelled in 3D and turned into pixel art (needs the bpy module: Blender as a Python package)."""
import math, random, os
import bpy, bmesh
import numpy as np
from mathutils import Vector

R = random.Random(5)

def reset(samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.cycles.max_bounces = 5; s.render.filter_size = .6
    _mats.clear(); return s

_mats = {}
def mat(name, col, dark=None, scale=6., rough=.8, metal=0., grain=None, brick=None, glow=0., bump=.35):
    """A material with worn patches: `dark` between them, `grain` stretches them (x, y, z), `brick` lays courses (width, height)"""
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    lin = lambda c: tuple((v/255/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in c)+(1.,); dark = dark or tuple(int(v*.5) for v in col)
    co = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(co.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = grain or (1, 1, 1)
    inf = n.new('ShaderNodeObjectInfo'); add = n.new('ShaderNodeVectorMath'); l.new(mp.outputs[0], add.inputs[0]); mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 3.7; l.new(inf.outputs['Object Index'], mul.inputs[0]); l.new(mul.outputs[0], add.inputs[1])
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 6; no.inputs['Roughness'].default_value = .65; l.new(add.outputs[0], no.inputs['Vector'])
    ra = n.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].position = .36; ra.color_ramp.elements[1].position = .62; ra.color_ramp.elements[0].color = lin(dark); ra.color_ramp.elements[1].color = lin(col); l.new(no.outputs[0], ra.inputs[0]); out = ra.outputs[0]; height = no.outputs[0]
    if brick:
        br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = brick[0]; br.inputs['Row Height'].default_value = brick[1]; br.inputs['Mortar Size'].default_value = .018; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.62, .58, .6, 1); br.inputs['Mortar'].default_value = (.12, .1, .1, 1)
        sw = n.new('ShaderNodeSeparateXYZ'); cb = n.new('ShaderNodeCombineXYZ'); l.new(co.outputs['Object'], sw.inputs[0]); ad = n.new('ShaderNodeMath'); l.new(sw.outputs[0], ad.inputs[0]); l.new(sw.outputs[1], ad.inputs[1]); l.new(ad.outputs[0], cb.inputs[0]); l.new(sw.outputs[2], cb.inputs[1]); l.new(cb.outputs[0], br.inputs['Vector'])
        mx = n.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; l.new(out, mx.inputs[1]); l.new(br.outputs[0], mx.inputs[2]); out = mx.outputs[0]; height = br.outputs[0]
    l.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .04; l.new(height, bu.inputs['Height']); l.new(bu.outputs[0], b.inputs['Normal'])
    if glow: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = glow
    _mats[name] = m; return m

def obj(verts, faces, m, at=(0, 0, 0), smooth=False, bevel=0., turn=0.):
    me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], faces); o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); o.location = at; o.rotation_euler[2] = turn; me.materials.append(m); o.pass_index = R.randrange(1, 900)
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if bevel: d = o.modifiers.new('b', 'BEVEL'); d.width = bevel; d.segments = 2
    return o

def box(x0, x1, y0, y1, z0, z1, m, bevel=.015):
    c = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); a, b, h = (x1-x0)/2, (y1-y0)/2, (z1-z0)/2
    v = [(sx*a, sy*b, sz*h) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return obj(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, c, bevel=min(bevel, a*.4, b*.4, h*.4))

def lathe(profile, m, at, n=20, smooth=True, wob=0.):
    """Turned round a standing axis: profile is (radius, height) from the foot up"""
    v = [(r*math.cos(2*math.pi*k/n)*(1+wob*R.uniform(-1, 1)), r*math.sin(2*math.pi*k/n)*(1+wob*R.uniform(-1, 1)), z+wob*r*R.uniform(-1, 1)) for r, z in profile for k in range(n)]; f = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(profile)-1) for k in range(n)]
    f += [tuple(range(n)), tuple((len(profile)-1)*n+k for k in range(n))]; return obj(v, f, m, at, smooth)

def ball(r, m, at, flat=1., n=10): return lathe([(max(r*math.sin(math.pi*k/n), .001), -r*flat*math.cos(math.pi*k/n)) for k in range(n+1)], m, at, 12)

def sheet(f, nu, nv, m, thick=.02, smooth=True):
    """A surface: f(u, v) gives a point for u and v from 0 to 1"""
    v = [f(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; q = [(i*(nv+1)+j, i*(nv+1)+j+1, (i+1)*(nv+1)+j+1, (i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)]
    o = obj(v, q, m, (0, 0, 0), smooth); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; return o

def tube(points, r, m, n=6):
    v, f = [], []; P = [Vector(p) for p in points]
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); v += [p+a*r*math.cos(2*math.pi*k/n)+b*r*math.sin(2*math.pi*k/n) for k in range(n)]
    for i in range(len(P)-1): f += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
    return obj(v, f, m, (0, 0, 0), True)

def lamp(at, power, col=(1., .55, .2), r=.08):
    d = bpy.data.lights.new('l', 'POINT'); d.energy = power; d.color = col; d.shadow_soft_size = r; o = bpy.data.objects.new('l', d); o.location = at; bpy.context.collection.objects.link(o)
def sun(turn, up, power, col, soft=.05):
    d = bpy.data.lights.new('s', 'SUN'); d.energy = power; d.color = col; d.angle = soft; o = bpy.data.objects.new('s', d); o.rotation_euler = (math.radians(90-up), 0, math.radians(turn)); bpy.context.collection.objects.link(o)
def sky(col, power):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*col, 1); w.node_tree.nodes['Background'].inputs[1].default_value = power

def render(path, x0, x1, z0, z1, unit=50, pitch=12.):
    """Straight on, seen a little from above, without vanishing point, so that the picture can repeat. The point (x, 0, z) lands on row z. unit: pixels to 1.0"""
    s = bpy.context.scene; w, h = round((x1-x0)*unit), round((z1-z0)*unit); s.render.resolution_x, s.render.resolution_y = w, h
    d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.sensor_fit = 'HORIZONTAL'; d.ortho_scale = x1-x0; s.render.pixel_aspect_x = 1/math.cos(math.radians(pitch)); d.clip_end = 200; o = bpy.data.objects.new('c', d); bpy.context.collection.objects.link(o); s.camera = o; p = math.radians(pitch); o.rotation_euler = (math.radians(90)-p, 0, 0)
    c = Vector(((x0+x1)/2, 0, (z0+z1)/2)); o.location = c-Vector((0, math.cos(p), -math.sin(p)))*40
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    # a second picture says how far away everything is, for the outlines
    m = bpy.data.materials.new('depth'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; cam = n.new('ShaderNodeCameraData'); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 36; mr.inputs[2].default_value = 52; l.new(cam.outputs['View Z Depth'], mr.inputs[0]); e = n.new('ShaderNodeEmission'); l.new(mr.outputs[0], e.inputs[0]); l.new(e.outputs[0], n['Material Output'].inputs[0])
    v = s.view_layers[0]; v.material_override = m; old = s.cycles.samples; s.cycles.samples = 1; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Raw'; s.render.image_settings.color_depth = '16'; s.render.filepath = path[:-4]+'_z.png'; bpy.ops.render.render(write_still=True)
    v.material_override = None; s.cycles.samples = old; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_depth = '8'

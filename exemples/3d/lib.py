import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def setup_render(sc, w, h, samples, bg, bgstrength=1.0):
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_adaptive_sampling = True
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 14; sc.cycles.transmission_bounces = 12; sc.cycles.glossy_bounces = 6
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 8
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    b = sc.world.node_tree.nodes['Background']; b.inputs['Color'].default_value = (*bg, 1); b.inputs['Strength'].default_value = bgstrength

def mat(name, color, metallic=0.0, rough=0.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    def s(k, v):
        try: p.inputs[k].default_value = v
        except Exception: pass
    s('Base Color', (*color, 1)); s('Metallic', metallic); s('Roughness', rough)
    for k, v in kw.items(): s(k.replace('_', ' '), v)
    return m

def glass(name, color=(1, 1, 1), ior=1.45, rough=0.0):
    return mat(name, color, 0.0, rough, Transmission_Weight=1.0, IOR=ior, Specular_IOR_Level=0.5)

def emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Emission Color'].default_value = (*color, 1); p.inputs['Emission Strength'].default_value = strength
    return m

def link(o, m=None, smooth=True, shadow=True):
    if o.name not in bpy.context.collection.objects: bpy.context.collection.objects.link(o)
    if m is not None:
        if o.type == 'MESH' or o.type == 'CURVE':
            o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    if not shadow: o.visible_shadow = False
    return o

def chaikin(pts, n=2):
    for _ in range(n):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(0.75*a[0]+0.25*b[0], 0.75*a[1]+0.25*b[1]), (0.25*a[0]+0.75*b[0], 0.25*a[1]+0.75*b[1])]
        out.append(pts[-1]); pts = out
    return pts

def lathe(name, prof, seg=72, smooth_n=2, m=None, smooth=True, solid=0.0, loc=(0, 0, 0)):
    if smooth_n: prof = chaikin(prof, smooth_n)
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))]*seg)
        else: rings.append([bm.verts.new((r*math.cos(2*math.pi*j/seg), r*math.sin(2*math.pi*j/seg), z)) for j in range(seg)])
    for i in range(len(rings)-1):
        for j in range(seg):
            q = [rings[i][j], rings[i][(j+1) % seg], rings[i+1][(j+1) % seg], rings[i+1][j]]
            u = []
            for v in q:
                if not u or u[-1] is not v: u.append(v)
            if len(u) > 1 and u[0] is u[-1]: u.pop()
            if len(u) >= 3:
                try: bm.faces.new(u)
                except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc
    link(o, m, smooth)
    if solid:
        md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = solid; md.offset = -1
    return o

def tube(name, pts, radius, m=None, res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'
    sp = c.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p, v in zip(sp.points, pts): p.co = (*v, 1)
    sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True
    c.bevel_depth = radius; c.bevel_resolution = res; c.use_fill_caps = True
    o = bpy.data.objects.new(name, c); link(o, m, False); return o

def prim(kind, name, m=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), smooth=True, **kw):
    if kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(**kw)
    elif kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, **kw)
    elif kind == 'tor': bpy.ops.mesh.primitive_torus_add(**kw)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(**kw)
    elif kind == 'plane': bpy.ops.mesh.primitive_plane_add(**kw)
    o = bpy.context.active_object; o.name = name; o.location = loc; o.rotation_euler = rot; o.scale = scale
    link(o, m, smooth); return o

def cyclo(m, w=40, a=4.0, y0=7.0, floor_y=-40):
    prof = [(floor_y, 0)]
    cy = y0 - a
    for t in range(0, 19):
        th = math.radians(t*5); prof.append((cy + a*math.sin(th), a - a*math.cos(th)))
    prof.append((y0, 40))
    bm = bmesh.new(); L = []; R = []
    for y, z in prof: L.append(bm.verts.new((-w, y, z))); R.append(bm.verts.new((w, y, z)))
    for i in range(len(prof)-1): bm.faces.new([L[i], R[i], R[i+1], L[i+1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('cyclo'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('cyclo', me); link(o, m, True); return o

def arealight(name, loc, target, w, h, energy, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o)
    t = o.constraints.new('TRACK_TO'); t.target = target; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return o

def pointlight(name, loc, energy, color=(1, 1, 1), radius=0.05):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = color; l.shadow_soft_size = radius
    o = bpy.data.objects.new(name, l); o.location = loc; bpy.context.collection.objects.link(o); return o

def camera(target, dist, az, el, lens=85):
    tgt = bpy.data.objects.new('tgt', None); tgt.location = target; bpy.context.collection.objects.link(tgt)
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.clip_end = 500
    o = bpy.data.objects.new('cam', c)
    a, e = math.radians(az), math.radians(el)
    o.location = (target[0] + dist*math.sin(a)*math.cos(e), target[1] - dist*math.cos(a)*math.cos(e), target[2] + dist*math.sin(e))
    bpy.context.collection.objects.link(o)
    t = o.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    bpy.context.scene.camera = o; return o, tgt

def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

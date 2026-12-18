from lib import *

# ---------------------------------------------------------------- 1. LANTERNE (hôtel)
def lanterne(sc):
    bg = (0.012, 0.03, 0.02)
    brass = mat('laiton', (0.78, 0.55, 0.25), 1.0, 0.28)
    cyclo(mat('fond', (0.035, 0.07, 0.05), 0, 0.55))
    prim('cyl', 'socle', brass, (0, 0, 0.09), scale=(1, 1, 1), vertices=6, radius=0.62, depth=0.18)
    prim('cyl', 'plateau', brass, (0, 0, 0.21), vertices=6, radius=0.55, depth=0.06)
    prim('cyl', 'cire', mat('cire', (0.95, 0.9, 0.78), 0, 0.5, Subsurface_Weight=0.5), (0, 0, 0.5), vertices=40, radius=0.09, depth=0.55)
    prim('sph', 'flamme', emit('flamme', (1.0, 0.62, 0.22), 40), (0, 0, 0.88), scale=(0.04, 0.04, 0.1))
    pointlight('lumiere', (0, 0, 0.9), 70, (1.0, 0.62, 0.3), 0.04)
    prim('cyl', 'verre', glass('verre', (0.97, 0.99, 0.97), 1.05), (0, 0, 0.92), vertices=6, radius=0.5, depth=1.33, smooth=False).visible_shadow = False
    for k in range(6):
        a = math.radians(60*k)
        prim('cyl', 'montant%d' % k, brass, (0.5*math.cos(a), 0.5*math.sin(a), 0.92), vertices=16, radius=0.03, depth=1.4)
    prim('cyl', 'couronne', brass, (0, 0, 1.62), vertices=6, radius=0.56, depth=0.07)
    lathe('toit', [(0.62, 1.64), (0.5, 1.72), (0.3, 2.0), (0.13, 2.17), (0.1, 2.25)], seg=6, smooth_n=0, m=brass, smooth=False)
    lathe('toit2', [(0.1, 2.25), (0.14, 2.27), (0.0, 2.34)], seg=24, smooth_n=1, m=brass)
    prim('tor', 'anse', brass, (0, 0, 2.52), rot=(math.pi/2, 0, 0), major_radius=0.22, minor_radius=0.028, major_segments=64, minor_segments=14)
    arealight('rim', (-4, -2, 3.5), bpy.data.objects.get('flamme'), 2.5, 5, 90, (0.6, 0.8, 0.7))
    arealight('face', (3.5, -6, 2.0), bpy.data.objects.get('flamme'), 4, 4, 55, (1.0, 0.9, 0.8))
    camera((0, 0, 1.3), 8.6, 22, 8)
    return bg

# ---------------------------------------------------------------- 2. PIVOINES (fleuriste)
def petal_mesh(length, width, cup):
    bm = bmesh.new(); nu, nv = 9, 9; g = []
    for j in range(nv):
        v = j/(nv-1); row = []
        for i in range(nu):
            u = -1 + 2*i/(nu-1)
            w = width*(0.30 + 0.70*math.sin(math.pi*min(v*1.08, 1.0))**0.55)
            x = u*w; y = v*length; z = cup*(x*x)*2.2 - 0.12*length*max(0, v-0.72)**1.5*4
            row.append(bm.verts.new((x, y, z)))
        g.append(row)
    for j in range(nv-1):
        for i in range(nu-1): bm.faces.new([g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('petale'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

def pivoine(pos, scale, color, seed):
    rnd = random.Random(seed); me = petal_mesh(1.0, 0.62, 0.55)
    m = mat('petale%d' % seed, color, 0, 0.5, Subsurface_Weight=0.35, Sheen_Weight=0.4)
    rings = [(8, 26, 1.0, 1.0), (8, 40, 0.96, 0.98), (7, 54, 0.86, 0.9), (6, 66, 0.74, 0.85), (6, 78, 0.6, 0.78), (5, 86, 0.46, 0.7), (4, 90, 0.3, 0.6)]
    for ri, (n, el, ln, wd) in enumerate(rings):
        off = rnd.uniform(0, 6.28)
        for k in range(n):
            o = bpy.data.objects.new('p', me); link(o, m, True)
            phi = off + 2*math.pi*k/n + rnd.uniform(-0.12, 0.12)
            e = math.radians(el + rnd.uniform(-5, 5))
            o.rotation_mode = 'XYZ'
            Rm = Matrix.Rotation(phi, 4, 'Z') @ Matrix.Rotation(e, 4, 'X') @ Matrix.Diagonal((wd*scale, ln*scale, ln*scale, 1))
            Tm = Matrix.Translation((pos[0], pos[1], pos[2] + 0.02*ri))
            o.matrix_world = Tm @ Rm
            md = o.modifiers.new('ss', 'SUBSURF'); md.levels = 2; md.render_levels = 2
    return pos

def pivoines(sc):
    bg = (0.93, 0.80, 0.76)
    cyclo(mat('fond', (0.93, 0.80, 0.76), 0, 0.7))
    vase = [(0.0, 0.0), (0.45, 0.0), (0.5, 0.05), (0.62, 0.4), (0.7, 0.8), (0.55, 1.2), (0.38, 1.38), (0.4, 1.5), (0.43, 1.55), (0.36, 1.55)]
    lathe('vase', vase, m=mat('ceramique', (0.96, 0.93, 0.86), 0, 0.28, Coat_Weight=0.5))
    green = mat('tige', (0.14, 0.3, 0.14), 0, 0.5)
    fl = [((-0.35, 0.1, 2.55), 0.7, (0.95, 0.62, 0.62), 1), ((0.6, -0.05, 2.15), 0.62, (0.97, 0.80, 0.76), 2), ((0.05, 0.05, 3.0), 0.55, (0.9, 0.42, 0.42), 3), ((-0.75, -0.1, 1.95), 0.5, (0.98, 0.88, 0.8), 4)]
    for pos, sc_, col, sd in fl:
        pivoine(pos, sc_, col, sd)
        tube('tige%d' % sd, [(0, 0, 1.3), (pos[0]*0.3, pos[1]*0.3, 1.9), (pos[0]*0.8, pos[1]*0.8, pos[2]-0.5), (pos[0], pos[1], pos[2]-0.1)], 0.04, green)
    rnd = random.Random(9)
    for k in range(7):
        a = rnd.uniform(0, 6.28); h = rnd.uniform(1.4, 2.2)
        o = prim('sph', 'feuille', mat('feuille', (0.16, 0.34, 0.16), 0, 0.45), (0.3*math.cos(a), 0.3*math.sin(a), h), rot=(math.radians(rnd.uniform(55, 80)), 0, a + math.pi/2), scale=(0.06, 0.38, 0.012))
    arealight('key', (-5, -6, 7), bpy.data.objects.get('vase'), 6, 6, 520, (1, 0.96, 0.92))
    arealight('fill', (6, -5, 3), bpy.data.objects.get('vase'), 5, 5, 180, (1, 0.9, 0.9))
    arealight('rim', (3, 5, 6), bpy.data.objects.get('vase'), 4, 4, 160, (1, 1, 1))
    camera((0, 0, 2.0), 10.8, 12, 7)
    return bg

# ---------------------------------------------------------------- 3. BAGUE (joaillerie)
def bague(sc):
    bg = (0.012, 0.012, 0.014)
    gold = mat('or', (1.0, 0.74, 0.32), 1.0, 0.1)
    cyclo(mat('fond', (0.02, 0.02, 0.022), 0.0, 0.18))
    prim('tor', 'anneau', gold, (0, 0, 1.12), rot=(math.pi/2, 0, 0), scale=(1, 1, 0.7), major_radius=1.0, minor_radius=0.12, major_segments=128, minor_segments=40)
    lathe('chaton', [(0.0, 2.0), (0.1, 2.0), (0.14, 2.15), (0.3, 2.35), (0.44, 2.52), (0.0, 2.52)], m=gold, smooth_n=1)
    sides = 12; bm = bmesh.new()
    gr, tr, cz, tz, bz = 0.44, 0.27, 0.0, 0.2, -0.4
    gird = [bm.verts.new((gr*math.cos(2*math.pi*i/sides), gr*math.sin(2*math.pi*i/sides), cz)) for i in range(sides)]
    tab = [bm.verts.new((tr*math.cos(2*math.pi*i/sides), tr*math.sin(2*math.pi*i/sides), tz)) for i in range(sides)]
    cul = bm.verts.new((0, 0, bz))
    for i in range(sides):
        j = (i+1) % sides
        bm.faces.new([gird[i], gird[j], tab[j], tab[i]]); bm.faces.new([gird[j], gird[i], cul])
    bm.faces.new(tab[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('gem'); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new('gem', me); g.location = (0, 0, 2.7)
    link(g, glass('diamant', (1, 1, 1), 2.4), False); g.visible_shadow = False
    for k in range(4):
        a = math.radians(45 + 90*k)
        tube('griffe%d' % k, [(0.42*math.cos(a), 0.42*math.sin(a), 2.5), (0.47*math.cos(a), 0.47*math.sin(a), 2.68), (0.45*math.cos(a), 0.45*math.sin(a), 2.84), (0.33*math.cos(a), 0.33*math.sin(a), 2.97)], 0.032, gold, 10)
    tgt = bpy.data.objects.get('gem')
    arealight('softbox_g', (-5, -5, 4), tgt, 4, 5, 380)
    arealight('softbox_d', (6, -3, 3), tgt, 1.5, 6, 260)
    arealight('haut', (0, -1.5, 8), tgt, 1.2, 1.2, 420)
    arealight('rim', (1, 6, 4), tgt, 6, 1.5, 300, (1, 0.95, 0.9))
    wh = emit('carton', (1, 1, 1), 6)
    for loc, rot, sc_ in [((-3, -4, 3.5), (1.2, 0, -0.6), (1.6, 2.2, 1)), ((3.2, -3, 4), (1.1, 0, 0.7), (1.2, 1.8, 1)), ((0, -3, 7), (0.2, 0, 0), (2, 2, 1))]:
        prim('plane', 'carton', wh, loc, rot, sc_, size=2).visible_camera = False
    camera((0, 0, 1.95), 10.2, 28, 14, 90)
    return bg

# ---------------------------------------------------------------- 4. THÉIÈRE (salon de thé)
def theiere(sc):
    bg = (0.95, 0.89, 0.79)
    cyclo(mat('fond', (0.95, 0.89, 0.79), 0, 0.75))
    terra = mat('terracotta', (0.62, 0.17, 0.08), 0, 0.22, Coat_Weight=0.7, Coat_Roughness=0.05)
    crème = mat('creme', (0.97, 0.93, 0.85), 0, 0.2, Coat_Weight=0.6)
    body = [(0.0, 0.0), (0.46, 0.0), (0.5, 0.04), (0.82, 0.25), (1.02, 0.7), (0.9, 1.15), (0.62, 1.38), (0.5, 1.42), (0.46, 1.38), (0.44, 1.3)]
    lathe('corps', body, m=terra)
    lathe('couvercle', [(0.0, 1.62), (0.14, 1.6), (0.2, 1.52), (0.14, 1.46), (0.52, 1.46), (0.5, 1.43), (0.0, 1.43)], m=terra, smooth_n=1) if False else None
    lathe('couvercle', [(0.0, 1.75), (0.1, 1.74), (0.16, 1.66), (0.12, 1.6), (0.3, 1.52), (0.55, 1.43), (0.0, 1.43)], m=terra)
    tube('bec', [(0.85, 0, 0.45), (1.35, 0, 0.7), (1.7, 0, 1.15), (1.95, 0, 1.42)], 0.115, terra, 12)
    tube('anse', [(-0.85, 0, 1.2), (-1.35, 0, 1.25), (-1.6, 0, 0.8), (-0.95, 0, 0.3)], 0.075, terra, 12)
    # tasse + soucoupe
    lathe('soucoupe', [(0.0, 0.0), (0.45, 0.0), (0.62, 0.06), (0.7, 0.1), (0.68, 0.11), (0.45, 0.04), (0.0, 0.04)], m=crème, loc=(0.9, -1.6, 0))
    lathe('tasse', [(0.0, 0.04), (0.22, 0.04), (0.3, 0.1), (0.4, 0.4), (0.42, 0.5), (0.4, 0.5), (0.3, 0.14), (0.0, 0.12)], m=crème, loc=(0.9, -1.6, 0.04))
    prim('cyl', 'the', mat('the', (0.5, 0.18, 0.03), 0, 0.05, Transmission_Weight=0.2), (0.9, -1.6, 0.4), vertices=48, radius=0.37, depth=0.02)
    tube('anse_t', [(1.3, -1.6, 0.44), (1.55, -1.6, 0.42), (1.55, -1.6, 0.22), (1.28, -1.6, 0.16)], 0.035, crème, 10)
    tg = bpy.data.objects.get('corps')
    arealight('key', (-6, -6, 7), tg, 6, 6, 700, (1, 0.97, 0.92))
    arealight('fill', (6, -4, 3), tg, 5, 5, 220, (1, 0.93, 0.85))
    arealight('rim', (2, 5, 6), tg, 5, 3, 200)
    camera((0.5, -0.5, 0.85), 11.8, 20, 17, 85)
    return bg

# ---------------------------------------------------------------- 5. BOUTEILLE (cave)
def bouteille(sc):
    bg = (0.05, 0.015, 0.02)
    cyclo(mat('fond', (0.07, 0.02, 0.03), 0, 0.5))
    vert = glass('verre_vert', (0.06, 0.16, 0.08), 1.5, 0.02)
    prof = [(0.0, 0.0), (0.3, 0.0), (0.38, 0.06), (0.4, 0.25), (0.4, 1.55), (0.36, 1.85), (0.24, 2.1), (0.15, 2.3), (0.14, 2.75), (0.16, 2.78), (0.17, 2.85), (0.15, 2.88), (0.0, 2.88)]
    lathe('bouteille', prof, m=vert, smooth_n=1)
    lathe('vin_b', [(0.0, 0.1), (0.36, 0.1), (0.37, 1.45), (0.33, 1.75), (0.2, 2.0), (0.0, 2.05)], m=mat('vin', (0.3, 0.01, 0.04), 0, 0.05, Transmission_Weight=0.9, IOR=1.36), smooth_n=1)
    lathe('capsule', [(0.14, 2.28), (0.152, 2.3), (0.16, 2.75), (0.18, 2.8), (0.19, 2.88), (0.0, 2.9)], m=mat('capsule', (0.28, 0.03, 0.07), 0.3, 0.4), smooth_n=0)
    # étiquette : portion de cylindre
    bm = bmesh.new(); N = 36; rows = []
    for z in (0.55, 1.3):
        rows.append([bm.verts.new((0.405*math.sin(math.radians(-70 + 140*i/N)), -0.405*math.cos(math.radians(-70 + 140*i/N)), z)) for i in range(N+1)])
    for i in range(N): bm.faces.new([rows[0][i], rows[0][i+1], rows[1][i+1], rows[1][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('etiq'); bm.to_mesh(me); bm.free()
    link(bpy.data.objects.new('etiquette', me), mat('papier', (0.93, 0.88, 0.78), 0, 0.6))
    gold = mat('or', (0.85, 0.62, 0.28), 1.0, 0.25)
    for z in (0.62, 1.23):
        prim('tor', 'filet', gold, (0, 0, z), major_radius=0.409, minor_radius=0.004, major_segments=96, minor_segments=6)
    # verre
    verre = glass('verre_clair', (1, 1, 1), 1.5, 0.0)
    lathe('verre', [(0.0, 0.0), (0.42, 0.0), (0.45, 0.02), (0.05, 0.06), (0.04, 0.2), (0.04, 1.0), (0.08, 1.04), (0.3, 1.3), (0.52, 1.75), (0.55, 2.05), (0.5, 2.3), (0.49, 2.3)], m=verre, smooth_n=2, solid=0.012, loc=(1.6, -1.2, 0))
    lathe('vin_v', [(0.0, 1.38), (0.38, 1.62), (0.5, 1.8), (0.0, 1.8)], m=mat('vin2', (0.3, 0.01, 0.04), 0, 0.05, Transmission_Weight=0.9, IOR=1.36), smooth_n=1, loc=(1.6, -1.2, 0))
    tg = bpy.data.objects.get('bouteille')
    arealight('softbox', (-5, -4, 3), tg, 1.2, 7, 650)
    arealight('rim', (4, 5, 4), tg, 1.5, 7, 500, (1, 0.85, 0.75))
    arealight('haut', (1, -3, 8), tg, 4, 4, 300)
    camera((0.6, -0.2, 1.45), 11.2, 14, 5, 85)
    return bg

SCENES = {'lanterne': lanterne, 'pivoines': pivoines, 'bague': bague, 'theiere': theiere, 'bouteille': bouteille}

if __name__ == '__main__':
    name = sys.argv[sys.argv.index('--')+1]; mode = sys.argv[sys.argv.index('--')+2]
    sc = reset()
    pre = mode == 'prev'
    # le décor est construit d'abord (la scène lit bg), puis le rendu est réglé
    bg = SCENES[name](sc)
    setup_render(sc, 480 if pre else 1000, 600 if pre else 1250, 24 if pre else 64, bg, 0.6 if name in ('pivoines', 'theiere') else 0.05)
    render('/home/claude/3d/out/%s_%s.png' % (name, mode))
    if mode == 'final':
        try:
            bpy.ops.export_scene.gltf(filepath='/home/claude/3d/out/%s.glb' % name, export_format='GLB')
        except Exception as e: print('GLB:', e)

"""Visuels 3D (Blender / Cycles). python render.py <out> <largeur> <échantillons> <vue> [vue…]"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boxes as BX
OUT, RESX, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); U = .01  # 1 unité = 100 mm
TEX = f'{OUT}/_tex'
def srgb(h): 
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in v] + [1]
_m = {}
def nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links
def mat_plain(name, col, rough=.6, metal=0, bump=0, bscale=400, sss=0, sheen=0):
    if name in _m: return _m[name]
    m, n, l = nt(name); b = n['Principled BSDF']; b.inputs['Base Color'].default_value = srgb(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.05, .03, .02)
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .35
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; t.inputs['Detail'].default_value = 6; g = n.new('ShaderNodeBump'); g.inputs['Strength'].default_value = bump; g.inputs['Distance'].default_value = .01
        co = n.new('ShaderNodeTexCoord'); l.new(co.outputs['Object'], t.inputs['Vector']); l.new(t.outputs['Fac'], g.inputs['Height']); l.new(g.outputs['Normal'], b.inputs['Normal'])
    _m[name] = m; return m
def mat_print(key, rough=.6):
    """Carton imprimé mat + dorure à chaud selon le masque."""
    if key in _m: return _m[key]
    m, n, l = nt(key); b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .22
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{TEX}/{key}-rgb.png'); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; l.new(t.outputs['Color'], b.inputs['Base Color'])
    co = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 260; g = n.new('ShaderNodeBump'); g.inputs['Strength'].default_value = .045; g.inputs['Distance'].default_value = .004
    l.new(co.outputs['Object'], no.inputs['Vector']); l.new(no.outputs['Fac'], g.inputs['Height']); l.new(g.outputs['Normal'], b.inputs['Normal'])
    f = n.new('ShaderNodeTexImage'); f.image = bpy.data.images.load(f'{TEX}/{key}-foil.png'); f.image.colorspace_settings.name = 'Non-Color'; f.extension = 'EXTEND'; f.interpolation = 'Cubic'
    gold = n.new('ShaderNodeBsdfPrincipled'); gold.inputs['Base Color'].default_value = (.93, .62, .24, 1); gold.inputs['Metallic'].default_value = 1; gold.inputs['Roughness'].default_value = .24
    gn = n.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 14; gb = n.new('ShaderNodeBump'); gb.inputs['Strength'].default_value = .12; gb.inputs['Distance'].default_value = .02
    l.new(co.outputs['Object'], gn.inputs['Vector']); l.new(gn.outputs['Fac'], gb.inputs['Height']); l.new(gb.outputs['Normal'], gold.inputs['Normal'])
    inv = n.new('ShaderNodeInvert'); l.new(f.outputs['Color'], inv.inputs['Color']); mx = n.new('ShaderNodeMixShader')
    l.new(inv.outputs['Color'], mx.inputs['Fac']); l.new(b.outputs['BSDF'], mx.inputs[1]); l.new(gold.outputs['BSDF'], mx.inputs[2]); l.new(mx.outputs['Shader'], n['Material Output'].inputs['Surface'])
    _m[key] = m; return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
def tray(name, L, W, H, mats, opening, rim, th=1.0, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Coque ouverte. opening='down' (couvercle) ou 'up' (fond). mats : dict face→matière ; origine au centre de la base."""
    a, b, h = L/2*U, W/2*U, H*U
    V = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
    F = [((0, 1, 5, 4), 'avant'), ((2, 3, 7, 6), 'arriere'), ((3, 0, 4, 7), 'gauche'), ((1, 2, 6, 5), 'droite')]
    F.append(((4, 5, 6, 7), 'dessus') if opening == 'down' else ((3, 2, 1, 0), 'dessous'))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], [f for f, _ in F]); uv = me.uv_layers.new()
    inner = mat_plain('interieur', '#fbfaf6', .75, bump=.02); rm = mat_plain('tranche-'+rim, rim, .5)
    for _, k in F: me.materials.append(mats[k])
    for _ in F: me.materials.append(inner)
    for _ in F: me.materials.append(rm)
    for i, p in enumerate(me.polygons):
        p.material_index = i
        # dessous vu d'en bas : la face regarde -z, l'image se lit avec x vers la gauche du monde
        for li, c in zip(p.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = c
    if opening == 'up':
        p = me.polygons[4]  # sommets 3,2,1,0 → vu d'en dessous, avant (y<0) en bas de l'image
        for li, vi in zip(p.loop_indices, (3, 2, 1, 0)):
            x, y, _ = V[vi]; uv.data[li].uv = (0 if x > 0 else 1, 0 if y < 0 else 1)
    o = link(bpy.data.objects.new(name, me))
    s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = th*U; s.offset = -1; s.use_even_offset = True; s.material_offset = 5; s.material_offset_rim = 10
    bv = o.modifiers.new('pli', 'BEVEL'); bv.width = .45*U; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50); bv.harden_normals = True
    o.location = Vector(loc)*U; o.rotation_euler = [math.radians(r) for r in rot]; return o
def box_mats(bid, part, names): return {k: mat_print(f'{bid}-{part}-{k}') for k in names}
SIDES = ('avant', 'arriere', 'gauche', 'droite')
def make_box(i, loc=(0, 0), rz=0, lid='on', lid_loc=None, lid_rot=None, tag=''):
    b = BX.BOXES[i]; d = BX.dims(b); Lb, Wb, Hb = d['base']; Ll, Wl, Hl = d['lid']
    base = tray(f'fond{i}{tag}', Lb, Wb, Hb, box_mats(b['id'], 'fond', SIDES+('dessous',)), 'up', '#f3e4cb', loc=(*loc, 0), rot=(0, 0, rz)); L = None
    if lid == 'on': L = tray(f'couv{i}{tag}', Ll, Wl, Hl, box_mats(b['id'], 'couvercle', SIDES+('dessus',)), 'down', '#4c1212', loc=(*loc, Hb+1.05-Hl), rot=(0, 0, rz))
    elif lid == 'off': L = tray(f'couv{i}{tag}', Ll, Wl, Hl, box_mats(b['id'], 'couvercle', SIDES+('dessus',)), 'down', '#4c1212', loc=lid_loc, rot=lid_rot)
    return base, L
# ── gourmandises
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o
def prim(fn, name, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0), sm=True, **k):
    fn(**k); o = bpy.context.object; o.name = name; o.location = Vector(loc)*U; o.scale = Vector(scale)*U; o.rotation_euler = rot; o.data.materials.append(mat)
    return smooth(o) if sm else o
def sphere(m, loc, scale, seg=32, rot=(0, 0, 0)): return prim(bpy.ops.mesh.primitive_uv_sphere_add, 's', m, loc, scale, rot, segments=seg, ring_count=seg//2, radius=1)
def cup(x, y, z, r=20.5, h=15, n=36):
    me = bpy.data.meshes.new('caissette'); V = []; Fc = []; N = n*4
    for j in range(5):
        t = j/4; rr = r*.78 + (r*1.12-r*.78)*t; am = .25+1.15*t
        for i in range(N): a = 2*math.pi*i/N; q = rr+am*math.cos(n*a); V.append(((x+q*math.cos(a))*U, (y+q*math.sin(a))*U, (z+h*t+(.5*math.cos(n*a) if j == 4 else 0))*U))
    for j in range(4):
        for i in range(N): k = (i+1) % N; Fc.append((j*N+i, j*N+k, (j+1)*N+k, (j+1)*N+i))
    Fc.append(tuple(range(N-1, -1, -1))); me.from_pydata(V, [], Fc); me.materials.append(mat_plain('papier', '#fdfcf8', .7)); return link(bpy.data.objects.new('caissette', me))
def chips(x, y, z, rad, cols, n, size, zmin=-.35):
    rnd = random.Random(int(x*7+y*13)+n)
    for c in cols:
        me = bpy.data.meshes.new('eclats'); bm = bmesh.new()
        for _ in range(n//len(cols)):
            while True:
                v = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
                if v.z > zmin: break
            q = v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Euler((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 6.3))).to_matrix().to_4x4()
            s = size*rnd.uniform(.7, 1.3); M = Matrix.Translation(Vector((x+v.x*rad[0], y+v.y*rad[1], z+v.z*rad[2]))*U) @ q @ Matrix.Diagonal((s*1.35*U, s*.8*U, s*.55*U, 1))
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1, matrix=M)
        bm.to_mesh(me); bm.free(); me.materials.append(c); link(bpy.data.objects.new('eclats', me))
def pist(): return [mat_plain('pist1', '#8a9440', .5, bump=.3, bscale=90), mat_plain('pist2', '#b3a85a', .5, bump=.3, bscale=90), mat_plain('pist3', '#6b7038', .5), mat_plain('pist4', '#c7a765', .55)]
def pastry(kind, x, y, z):
    rnd = random.Random(int(x*3+y*5)); cup(x, y, z); z += 1
    if kind == 0:
        sphere(mat_plain('praline', '#8d6a3a', .6), (x, y, z+15), (15, 15, 14)); chips(x, y, z+15, (15.6, 15.6, 14.6), pist(), 330, 2.5)
    elif kind == 1:
        o = prim(bpy.ops.mesh.primitive_torus_add, 'nid', mat_plain('sable', '#c99c63', .75, bump=.5, bscale=55), (x, y, z+9), (1, 1, 1.05), major_radius=10.5, minor_radius=7.2, major_segments=64, minor_segments=24)
        ch = mat_plain('choco', '#3b1d12', .22)
        for k in range(4): a = k*math.pi/2+.6+rnd.random(); sphere(ch, (x+4.6*math.cos(a), y+4.6*math.sin(a), z+13.5), (4.3,)*3, 24)
        sphere(ch, (x, y, z+17.5), (4.2,)*3, 24)
    elif kind == 2:
        for zz, hh, m in ((4, 5, mat_plain('biscuit', '#7d8a3c', .8, bump=.4, bscale=60)), (13, 5, mat_plain('ganache', '#f6ead0', .32, sss=.15))):
            o = prim(bpy.ops.mesh.primitive_cube_add, 'carre', m, (x, y, z+zz), (14.2, 14.2, hh), (0, 0, .12*(rnd.random()-.5)), size=2); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .07; bv.segments = 4; bv.affect = 'EDGES'
        for k in range(4): a = k*math.pi/2+.785; sphere(pist()[k % 2 + (1 if k == 3 else 0)], (x+4.4*math.cos(a), y+4.4*math.sin(a), z+19), (5, 2.3, 1.7), 20, (0, 0, a))
        sphere(mat_plain('or-feuille', '#e2b04a', .25, 1), (x, y, z+19.6), (1.7, 1.7, 1.4), 12)
    else:
        z2 = mat_plain('zouza', '#a8703a', .55, bump=.55, bscale=38)
        a = .5; sphere(z2, (x, y, z+8), (17, 12.5, 7.5), 40, (0, 0, a)); sphere(mat_plain('creme-noisette', '#dcb98a', .5), (x, y, z+13), (16.4, 11.9, 3.6), 40, (0, 0, a)); sphere(z2, (x, y, z+17.5), (17, 12.5, 7.5), 40, (0, 0, a))
        chips(x, y, z+18, (12, 9, 8), [mat_plain('feuille-or', '#e6b552', .22, 1)], 5, 2.2, .75)
def fill_coffret(n, pitch, z=1.2):
    o = -(n-1)/2*pitch
    for r in range(n):
        for c in range(n): pastry([3, 0, 2, 1][r % 4], o+c*pitch, o+r*pitch, z)
def bento(x=0, y=0, z=1.5):
    vel = mat_plain('velours', '#5a1020', .85, bump=.55, bscale=120, sheen=.7); pearl = mat_plain('perle', '#f6ecdc', .22, sss=.1); n = 11; R0 = 40; r = 12.2
    prim(bpy.ops.mesh.primitive_cylinder_add, 'support', mat_plain('support', '#d8b56c', .3, 1), (x, y, z), (66, 66, 1), vertices=96, radius=1, depth=2)
    prim(bpy.ops.mesh.primitive_cylinder_add, 'coeur', vel, (x, y, z+30), (36, 36, 27), vertices=64, radius=1, depth=2)
    for i in range(n):
        a = 2*math.pi*i/n; px, py = x+R0*math.cos(a), y+R0*math.sin(a)
        prim(bpy.ops.mesh.primitive_cylinder_add, 'lobe', vel, (px, py, z+28), (r, r, 27), vertices=48, radius=1, depth=2); sphere(vel, (px, py, z+55), (r, r, r), 40)
    rnd = random.Random(3)
    for k in range(120):
        a, q = rnd.random()*6.283, 27*math.sqrt(rnd.random()); s = rnd.choice((3.2, 3.2, 4.2, 2.4)); sphere(pearl, (x+q*math.cos(a), y+q*math.sin(a), z+58+(1-(q/27)**2)*3), (s,)*3, 20)
    g = mat_plain('or-couronne', '#d9a441', .2, 1)
    prim(bpy.ops.mesh.primitive_torus_add, 'couronne', g, (x, y, z+64), (1, 1, 1), major_radius=13, minor_radius=1.1, major_segments=64)
    for k in range(8):
        a = 2*math.pi*k/8; prim(bpy.ops.mesh.primitive_cone_add, 'pointe', g, (x+13.6*math.cos(a), y+13.6*math.sin(a), z+72), (2.6, .9, 8), (0, 0, a+math.pi/2), vertices=24, radius1=1, radius2=.15, depth=2); sphere(g, (x+13.8*math.cos(a), y+13.8*math.sin(a), z+80.5), (1.7,)*3, 16)
# ── boîte standard blanche + fourreau, boîte à gâteau + sticker
def white_box(L, W, H, loc=(0, 0, 0), rz=0, name='blanche'):
    m = mat_plain('carton-blanc', '#fcfbf7', .6, bump=.02); o = tray(name, L, W, H, {k: m for k in SIDES+('dessus',)}, 'down', '#f7f5ef', loc=loc, rot=(0, 0, rz)); return o
def sleeve(loc=(0, 0), rz=0):
    S = BX.SL; L, H, D = S['L'], S['H'], S['D']; bid = S['id']; a, d, h = L/2*U, D/2*U, H*U
    me = bpy.data.meshes.new('fourreau'); V = [(-a, -d, 0), (a, -d, 0), (a, d, 0), (-a, d, 0), (-a, -d, h), (a, -d, h), (a, d, h), (-a, d, h)]
    me.from_pydata(V, [], [(4, 5, 6, 7), (3, 0, 4, 7), (1, 2, 6, 5), (3, 2, 1, 0)]); uv = me.uv_layers.new(); ks = ['dessus', 'gauche', 'droite', 'dessous']
    for k in ks: me.materials.append(mat_print(f'{bid}-fourreau-{k}'))
    for _ in ks: me.materials.append(mat_plain('interieur', '#fbfaf6', .75))
    for i, p in enumerate(me.polygons):
        p.material_index = i
        for li, c in zip(p.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = c
    for li, vi in zip(me.polygons[3].loop_indices, (3, 2, 1, 0)): x, y, _ = V[vi]; uv.data[li].uv = (0 if x > 0 else 1, 0 if y < 0 else 1)
    o = link(bpy.data.objects.new('fourreau', me)); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = .6*U; s.offset = -1; s.material_offset = 4
    bv = o.modifiers.new('pli', 'BEVEL'); bv.width = .5*U; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
    o.location = (loc[0]*U, loc[1]*U, 0); o.rotation_euler = (0, 0, math.radians(rz)); return o
def sticker(loc, rot, D=60):
    n = 128; me = bpy.data.meshes.new('sticker'); r = D/2*U; me.from_pydata([(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), 0) for i in range(n)], [], [tuple(range(n))]); uv = me.uv_layers.new()
    for li, i in zip(me.polygons[0].loop_indices, range(n)): uv.data[li].uv = (.5+.5*math.cos(2*math.pi*i/n), .5+.5*math.sin(2*math.pi*i/n))
    me.materials.append(mat_print('sticker', .4)); o = link(bpy.data.objects.new('sticker', me)); s = o.modifiers.new('ep', 'SOLIDIFY'); s.thickness = .15*U; s.offset = 1
    o.location = Vector(loc)*U; o.rotation_euler = [math.radians(a) for a in rot]
# ── studio
def area(loc, target, size, power, col=(1, .965, .92), sy=None):
    l = bpy.data.lights.new('softbox', 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = power; l.color = col; o = link(bpy.data.objects.new('softbox', l))
    o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def studio(bg='#e6d6c2', floor=True):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (.95, .88, .80, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = .55
    if floor:
        V = []; N = 24; R = 5
        prof = [(-30, 0)] + [(9+R*math.sin(t*math.pi/2/N), R-R*math.cos(t*math.pi/2/N)) for t in range(N+1)] + [(9+R, 40)]
        for y, z in prof: V += [(-40, y, z), (40, y, z)]
        me = bpy.data.meshes.new('fond-studio'); me.from_pydata(V, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]); me.materials.append(mat_plain('studio', bg, .7, bump=.03, bscale=30)); smooth(link(bpy.data.objects.new('fond-studio', me)))
    area((-5.5, 1.5, 5.5), (0, 0, .3), 3.6, 330); area((4.5, -5.5, 3.2), (0, 0, .3), 3.4, 175, (1, .97, .93)); area((1.5, 7, 6.5), (0, 0, .3), 4.5, 70, (1, .93, .84), 1.2); area((0, -1, 8), (0, 0, 0), 2.2, 60)
def camera(loc, target, lens=70, ortho=None, dof=None, up=None):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); o.location = loc; d = Vector(target)-Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 200
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    if dof: c.dof.use_dof = True; c.dof.focus_distance = d.length*dof[1]; c.dof.aperture_fstop = dof[0]
    bpy.context.scene.camera = o; return o
def spin(deg):
    """Fait pivoter tout le décor posé (hors studio) autour de l'axe vertical."""
    M = Matrix.Rotation(math.radians(deg), 4, 'Z')
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.matrix_world = M @ o.matrix_basis
def leaning(i):
    """Couvercle posé en appui sur le bord droit du fond."""
    d = BX.dims(BX.BOXES[i]); L = d['lid'][0]; H = d['base'][2]; a = math.asin((H+.5)/L); return dict(lid='off', lid_loc=(d['base'][0]/2 + L/2*math.cos(a) - 1, 14, (H+1)/2), lid_rot=(0, math.degrees(a), 0))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 6
    s.cycles.adaptive_threshold = .03; s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .0; s.render.image_settings.file_format = 'PNG'
def shoot(name, ratio=.75):
    s = bpy.context.scene; s.render.resolution_x = RESX; s.render.resolution_y = int(RESX*ratio); s.render.filepath = f'{OUT}/rendus/{name}.png'; bpy.ops.render.render(write_still=True); print('rendu', name, flush=True)
def faces_view(i, k):
    """Une face droite, vue de face (caméra orthographique)."""
    reset()
    if i < 3:
        make_box(i); b = BX.BOXES[i]; L, W, H = BX.dims(b)['lid']; Hb = b['inn'][2]+2; bid = b['id']
    else: L, W, Hb = BX.SL['L'], BX.SL['D'], BX.SL['H']; bid = BX.SL['id']; sleeve(); white_box(200, 198, 50, (0, 0, 1))
    top = k in ('dessus', 'dessous')
    if k == 'dessous':
        for o in bpy.context.scene.objects: 
            if o.type == 'MESH': o.matrix_world = Matrix.Translation((0, 0, Hb*U)) @ Matrix.Rotation(math.pi, 4, 'Y') @ o.matrix_basis
    studio(); t = (0, 0, Hb/2*U)
    if top: camera((0, -.001, 14), (0, 0, 0), ortho=max(L, W)*1.28*U*(1 if L >= W*.75 else 1)*1.0/.75)
    else:
        d = {'avant': (0, -14, 1.0), 'arriere': (0, 14, 1.0), 'gauche': (-14, 0, 1.0), 'droite': (14, 0, 1.0)}[k]
        if k != 'avant':  # on tourne la boîte plutôt que la caméra : même lumière pour toutes les faces
            a = {'arriere': math.pi, 'gauche': math.pi/2, 'droite': -math.pi/2}[k]
            for o in bpy.context.scene.objects:
                if o.type == 'MESH' and o.name != 'fond-studio': o.matrix_world = Matrix.Rotation(a, 4, 'Z') @ o.matrix_basis
        camera((0, -14, 1.35), t, ortho=max(L, W)*1.28*U)
    shoot(f'face-{bid}-{k}', .75 if top else (.45 if Hb < 80 else .75))
def view(v):
    if v.startswith('face:'): _, i, k = v.split(':'); return faces_view(int(i), k)
    reset()
    if v == 'hero16': make_box(0, rz=-24); studio(); camera((.4, -6.6, 4.3), (0, 0, .15), 85, dof=(5.6, .97)); shoot('1-coffret-16-ferme')
    if v == 'hero9': make_box(1, rz=-24); studio(); camera((.3, -5.6, 3.6), (0, 0, .18), 90, dof=(5.6, .97)); shoot('2-coffret-9-ferme')
    if v == 'herobento': make_box(2, rz=-26); studio(); camera((.4, -7.2, 3.6), (0, 0, .46), 85, dof=(5.6, .97)); shoot('3-box-bento-fermee')
    if v == 'herosleeve': sleeve(rz=-24); white_box(200, 198, 50, (0, 0, .8), -24); studio(); camera((.4, -6.6, 4.3), (0, 0, .15), 85, dof=(5.6, .97)); shoot('4-fourreau')
    if v == 'open16':
        make_box(0, **leaning(0)); fill_coffret(4, 48.5); spin(-14); studio(); camera((.2, -7.6, 6.2), (.88, -.05, .1), 66, dof=(8, .97)); shoot('1-coffret-16-ouvert', .66)
    if v == 'open9':
        make_box(1, **leaning(1)); fill_coffret(3, 48.5); spin(-14); studio(); camera((.15, -6.4, 5.2), (.66, -.02, .1), 70, dof=(8, .97)); shoot('2-coffret-9-ouvert', .66)
    if v == 'openbento':
        make_box(2, lid='off', lid_loc=(196, -18, .6), lid_rot=(0, 0, -20)); bento(); spin(-12); studio(); camera((.1, -7.4, 6.0), (.86, -.05, .32), 66, dof=(8, .97)); shoot('3-box-bento-ouverte', .66)
    if v in ('in16', 'in9', 'inbento'):  # vue du dessus de l'intérieur, cadrée au millimètre (texture de la page 3D)
        i = {'in16': 0, 'in9': 1, 'inbento': 2}[v]; make_box(i, lid=None); fill_coffret(4 if i == 0 else 3, 48.5) if i < 2 else bento(); studio(); camera((0, -.0001, 14), (0, 0, 0), ortho=(BX.dims(BX.BOXES[i])['base'][0]-2)*U); shoot(v, 1)
    if v == 'top16': make_box(0); fill_coffret(4, 48.5); bpy.data.objects.remove(bpy.data.objects['couv0']); studio(); camera((0, -.001, 14), (0, 0, 0), ortho=2.75); shoot('1-coffret-16-interieur')
    if v == 'cake':
        white_box(300, 300, 250); rib = mat_plain('satin', '#c9a25c', .32, .35)
        for loc, sc in (((0, 0, 250.6), (13, 150.8, .5)), ((0, -150.6, 125.3), (13, .5, 125.6)), ((0, 150.6, 125.3), (13, .5, 125.6))): prim(bpy.ops.mesh.primitive_cube_add, 'ruban', rib, loc, sc, sm=False, size=2)
        sticker((0, -151.4, 150), (90, 0, 0), 80); spin(-26); studio(); camera((.5, -12.5, 5.0), (0, 0, 1.12), 80, dof=(9, .95)); shoot('5-sticker-boite-gateau')
    if v == 'gamme':
        make_box(0, (-95, -55), -16); make_box(2, (88, 150), -10, tag='b'); make_box(1, (138, -118), 16, tag='c'); studio(); camera((.2, -10.8, 6.1), (.2, .02, .28), 70, dof=(9, 1)); shoot('0-la-gamme', .66)
os.makedirs(f'{OUT}/rendus', exist_ok=True)
for v in sys.argv[4:]: view(v)

import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import bpy, math, random, sys, time
import numpy as np
from mathutils import Vector

OUT = os.environ.get("PLATE", "plate")
ONIZLEME = os.environ.get("ONIZ") == "1"

def reset(samples=40, look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'; c.samples = samples
    c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2
    c.sample_clamp_indirect = 4.0
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = look
    sc.world = bpy.data.worlds.new('w')
    return sc

def world(color, strength):
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Color'].default_value = (*color, 1); bg.inputs['Strength'].default_value = strength

def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob

def mat(name, color, rough=0.92, var=0.0, bump=(), mottle=0.0, mottle_scale=0.15, metal=0.0, emis=None, spec=0.15):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Base Color'].default_value = (*color, 1)
    geo = N.new('ShaderNodeNewGeometry')
    val = None
    def mul(a, b_):
        n = N.new('ShaderNodeMath'); n.operation = 'MULTIPLY'
        for i, v in enumerate((a, b_)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mrange(src, lo, hi):
        n = N.new('ShaderNodeMapRange'); L.new(src, n.inputs['Value'])
        n.inputs['To Min'].default_value = lo; n.inputs['To Max'].default_value = hi
        return n.outputs['Result']
    if var:
        oi = N.new('ShaderNodeObjectInfo')
        val = mrange(oi.outputs['Random'], 1 - var, 1 + var)
    if mottle:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = mottle_scale; t.inputs['Detail'].default_value = 6
        t.inputs['Roughness'].default_value = 0.65
        L.new(geo.outputs['Position'], t.inputs['Vector'])
        mr = N.new('ShaderNodeMapRange'); L.new(t.outputs['Fac'], mr.inputs['Value'])
        mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Min'].default_value = 1 - mottle; mr.inputs['To Max'].default_value = 1 + mottle
        val = mr.outputs['Result'] if val is None else mul(val, mr.outputs['Result'])
    if val is not None:
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'
        vm.inputs[0].default_value = color
        L.new(val, vm.inputs['Scale']); L.new(vm.outputs[0], b.inputs['Base Color'])
    prev = None
    for scale, strength, dist in bump:
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 5
        L.new(geo.outputs['Position'], t.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
        L.new(t.outputs['Fac'], bp.inputs['Height'])
        if prev: L.new(prev, bp.inputs['Normal'])
        prev = bp.outputs['Normal']
    if prev: L.new(prev, b.inputs['Normal'])
    if emis:
        b.inputs['Emission Color'].default_value = (*emis[0], 1); b.inputs['Emission Strength'].default_value = emis[1]
    return m

def mesh_obj(name, verts, faces, material, smooth=False, loc=(0,0,0)):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me); ob.location = loc
    return link(ob)

# ---- taş blok çeşitleri (kenarları aşınmış) ----
def block_meshes(material, n=8, seed=3, rough=0.035):
    import bmesh
    r = random.Random(seed); out = []
    for k in range(n):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.06, segments=1, affect='EDGES', profile=0.5)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        for v in bm.verts:
            v.co += Vector((r.uniform(-1,1), r.uniform(-1,1), r.uniform(-1,1))) * rough
        me = bpy.data.meshes.new('blk%d' % k); bm.to_mesh(me); bm.free()
        me.materials.append(material); out.append(me)
    return out

def put(me, loc, scale, rz=0.0, rx=0.0, ry=0.0):
    ob = bpy.data.objects.new('b', me); ob.location = loc; ob.scale = scale; ob.rotation_euler = (rx, ry, rz)
    return link(ob)

def pyramid(cx, cy, base, height, blocks, core_mat, course=1.45, faces='SENW', seed=1, upto=1.0, z0=0.0, smooth_cap=0.0):
    r = random.Random(seed)
    n = int(height / course); top = int(n * upto)
    for k in range(top):
        half = base / 2 * (1 - k / n)
        z = z0 + k * course + course / 2
        if smooth_cap and k >= n * (1 - smooth_cap):
            break
        for f in faces:
            a = -half
            while a < half - 0.3:
                w = min(r.uniform(1.7, 3.4), half - a)
                d = 2.6
                off = r.uniform(-0.22, 0.14)
                c = a + w / 2; inn = half - d / 2 + off
                if f == 'S': p = (cx + c, cy - inn, z); rz = 0
                elif f == 'N': p = (cx - c, cy + inn, z); rz = 0
                elif f == 'E': p = (cx + inn, cy + c, z); rz = math.pi / 2
                else: p = (cx - inn, cy - c, z); rz = math.pi / 2
                if r.random() > 0.006:
                    put(r.choice(blocks), p, (w * 0.985, d, course * r.uniform(0.9, 1.02)), rz + r.uniform(-0.012, 0.012))
                a += w
    # iç çekirdek
    h_top = top * course
    hb = base / 2 - 1.6; ht = max(base / 2 * (1 - top / n) - 1.6, 0.05)
    V = [(-hb,-hb,0),(hb,-hb,0),(hb,hb,0),(-hb,hb,0),(-ht,-ht,h_top - 0.6),(ht,-ht,h_top - 0.6),(ht,ht,h_top - 0.6),(-ht,ht,h_top - 0.6)]
    F = [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    mesh_obj('core', V, F, core_mat, loc=(cx, cy, z0))
    if smooth_cap:
        half = base / 2 * smooth_cap + 0.4; zc = z0 + height * (1 - smooth_cap)
        V = [(-half,-half,0),(half,-half,0),(half,half,0),(-half,half,0),(0,0,height * smooth_cap)]
        F = [(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
        mesh_obj('cap', V, F, core_mat, loc=(cx, cy, zc))

# ---- gürültü ve kum tepeleri ----
def vnoise(x, y, seed=0):
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    xf = x - xi; yf = y - yi
    def h(a, b):
        v = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0x7fffffff
        v = ((v ^ (v >> 13)) * 1274126177) & 0x7fffffff
        return (v ^ (v >> 16)) % 100003 / 100003.0
    u = xf * xf * (3 - 2 * xf); w = yf * yf * (3 - 2 * yf)
    a = h(xi, yi); b = h(xi + 1, yi); c = h(xi, yi + 1); d = h(xi + 1, yi + 1)
    return a + (b - a) * u + (c - a) * w + (a - b - c + d) * u * w

def fbm(x, y, oct=4, seed=0):
    s = 0; a = 0.5
    for o in range(oct):
        s = s + a * vnoise(x * 2**o, y * 2**o, seed + o); a *= 0.5
    return s / (1 - a * 1.0) if False else s

def ground(cx, cy, size, res, hfn, material, power=2.0):
    t = np.linspace(-1, 1, res)
    g = np.sign(t) * np.abs(t)**power * size / 2
    X, Y = np.meshgrid(g + cx, g + cy)
    Z = hfn(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    idx = np.arange(res * res).reshape(res, res)
    F = np.stack([idx[:-1,:-1], idx[:-1,1:], idx[1:,1:], idx[1:,:-1]], -1).reshape(-1, 4)
    return mesh_obj('ground', V.tolist(), F.tolist(), material, smooth=True)

def sun(direction, strength, color, angle=0.6):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = color; l.angle = math.radians(angle)
    ob = link(bpy.data.objects.new('sun', l))
    ob.rotation_euler = Vector(direction).normalized().to_track_quat('Z', 'Y').to_euler()
    return ob

def point(loc, power, color, radius=0.15):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = radius
    ob = link(bpy.data.objects.new('p', l)); ob.location = loc; return ob

def camera(pos, target, lens=35, roll=0.0):
    cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
    cam.clip_end = 100000
    ob = link(bpy.data.objects.new('c', cam)); ob.location = pos
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat('-Z', 'Y'); e = q.to_euler(); ob.rotation_euler = e
    bpy.context.scene.camera = ob
    return ob

def depth_map(w=270, h=480, ad='d'):
    # derinlik: aynı kamerayla küçük bir "derinlik boyası" çizimi (ışın atmaktan çok daha hızlı)
    sc = bpy.context.scene
    m = bpy.data.materials.new('derin'); nt = m.node_tree; N = nt.nodes; L = nt.links
    cd = N.new('ShaderNodeCameraData'); em = N.new('ShaderNodeEmission')
    L.new(cd.outputs['View Z Depth'], em.inputs['Strength']); em.inputs['Color'].default_value = (1, 1, 1, 1)
    L.new(em.outputs[0], N['Material Output'].inputs['Surface'])
    bpy.context.view_layer.material_override = m
    c = sc.cycles
    c.samples = 1; c.use_adaptive_sampling = False; c.use_denoising = False; c.max_bounces = 0; c.filter_width = 0.01
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.use_border = False
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
    p = f"/tmp/{ad}_z.exr"; sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p, check_existing=False)
    px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[::-1]
    D = px[..., 0].copy(); D[px[..., 3] < 0.5] = 1e5
    return D

def render(name, w=1080, h=1920, depth=True):
    sc = bpy.context.scene
    if ONIZLEME:
        w, h = w // 3, h // 3; sc.cycles.samples = min(sc.cycles.samples, 16)
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.compression = 15
    d = OUT
    sc.render.filepath = f"{d}/{name}.png"
    t = time.time()
    if not (os.environ.get('DERINLIK') == '1' and os.path.exists(sc.render.filepath)):
        bpy.ops.render.render(write_still=True)
    t1 = time.time() - t
    if depth:
        np.save(f"{d}/{name}.npy", depth_map(ad=name))
    cam = sc.camera
    print(f"SURE {name}: render {t1:.1f} sn, toplam {time.time()-t:.1f} sn", flush=True)

def world_grad(horizon, zenith, strength, ground_col=(0.25, 0.15, 0.08)):
    nt = bpy.context.scene.world.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L.new(sep.outputs['Z'], mr.inputs['Value']); L.new(mr.outputs['Result'], rp.inputs['Fac'])
    e = rp.color_ramp.elements; e[0].position = 0.45; e[0].color = (*ground_col, 1); e[1].position = 0.52; e[1].color = (*horizon, 1)
    n = e.new(0.75); n.color = (*zenith, 1)
    bg = N['Background']; L.new(rp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength

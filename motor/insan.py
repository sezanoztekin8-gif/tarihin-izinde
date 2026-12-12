# Eski Mısırlı işçiler, kızak, halat
from lib import *
import bmesh

def mats():
    return dict(
        ten=mat('ten', (0.23, 0.10, 0.045), rough=0.62, mottle=0.12, mottle_scale=9, spec=0.3),
        keten=mat('keten', (0.55, 0.47, 0.33), rough=0.95, mottle=0.15, mottle_scale=6, bump=[(30, 0.4, 0.02)]),
        sac=mat('sac', (0.015, 0.010, 0.008), rough=0.6),
        ahsap=mat('ahsap', (0.16, 0.085, 0.035), rough=0.75, mottle=0.35, mottle_scale=2.5, bump=[(9, 0.6, 0.03)]),
        halat=mat('halat', (0.17, 0.11, 0.055), rough=0.95, bump=[(40, 0.8, 0.02)]),
        testi=mat('testi', (0.30, 0.11, 0.045), rough=0.8, mottle=0.2, mottle_scale=4))

def _capsule(bm, a, b, ra, rb, seg=10):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    q = d.to_track_quat('Z', 'Y') if L > 1e-6 else None
    rings = []
    prof = []
    for i in range(4):
        t = i / 4 * math.pi / 2
        prof.append((-math.cos(t) * ra, math.sin(t) * ra))
    prof.append((0, ra)); prof.append((L * 0.5, (ra + rb) * 0.53)); prof.append((L, rb))
    for i in range(1, 5):
        t = i / 4 * math.pi / 2
        prof.append((L + math.sin(t) * rb, math.cos(t) * rb))
    for z, r in prof:
        r = max(r, 0.002)
        rings.append([bm.verts.new(a + q @ Vector((math.cos(k / seg * 6.2832) * r, math.sin(k / seg * 6.2832) * r, z))) for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])

def body_obj(parts, material, voxel=0.022, name='govde'):
    bm = bmesh.new()
    for p in parts: _capsule(bm, *p)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material)
    ob = link(bpy.data.objects.new(name, me))
    md = ob.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.use_smooth_shade = True
    sm_ = ob.modifiers.new('s', 'SMOOTH'); sm_.factor = 0.6; sm_.iterations = 3
    return ob

def ik(a, b, l1, l2, bend):
    a = Vector(a); b = Vector(b); d = b - a; L = min(d.length, (l1 + l2) * 0.999); d.normalize()
    b2 = a + d * L
    x = (l1*l1 - l2*l2 + L*L) / (2*L); h = math.sqrt(max(l1*l1 - x*x, 0))
    n = Vector(bend) - d * d.dot(Vector(bend)); n.normalize()
    return a + d * x + n * h, b2

def figure(M, pos, yaw, phase=0.0, mode='cek', s=1.0, head='bez', stride=0.55, seed=0):
    """ileri yön +X (yaw ile döner). mode: cek (halat çeker) | dur | su (su döker) | tasi"""
    r = random.Random(seed)
    lean = {'cek': 0.62, 'dur': 0.04, 'su': 0.75, 'tasi': 0.12}[mode]
    pelvis = Vector((0, 0, 0.90 if mode != 'su' else 0.80))
    if mode == 'cek': pelvis.z = 0.84 + 0.025 * math.cos(4 * math.pi * phase)
    up = Vector((math.sin(lean), 0, math.cos(lean)))
    chest = pelvis + up * 0.42; neck = pelvis + up * 0.56; headc = pelvis + up * 0.74 + Vector((0.03, 0, 0.01))
    feet = []
    for i, sy in enumerate((-0.11, 0.11)):
        ph = (phase + i * 0.5) % 1.0
        if mode == 'cek' or mode == 'tasi':
            if ph < 0.6: fx = stride * (0.5 - ph / 0.6); fz = 0.0
            else:
                k = (ph - 0.6) / 0.4; k2 = k*k*(3-2*k); fx = stride * (-0.5 + k2); fz = 0.14 * math.sin(math.pi * k)
            fx += -0.14 if mode == 'cek' else 0
        else:
            fx = (0.14 if i == 0 else -0.14); fz = 0
        feet.append(Vector((fx, sy, fz + 0.06)))
    parts_t = []
    hips = []; knees = []
    for i, sy in enumerate((-0.10, 0.10)):
        hip = pelvis + Vector((0, sy, -0.02)); knee, foot = ik(hip, feet[i], 0.43, 0.43, (1, 0, 0.1))
        hips.append(hip); knees.append(knee)
        parts_t += [(hip, knee, 0.082, 0.052), (knee, foot, 0.055, 0.034), (foot + Vector((-0.03, 0, -0.02)), foot + Vector((0.17, 0, -0.035)), 0.040, 0.030)]
    parts_t += [(pelvis + Vector((0, -0.05, 0)), chest + Vector((0, -0.07, 0)), 0.105, 0.125), (pelvis + Vector((0, 0.05, 0)), chest + Vector((0, 0.07, 0)), 0.105, 0.125),
                (chest + Vector((0, -0.17, 0.05)), chest + Vector((0, 0.17, 0.05)), 0.085, 0.085), (chest, neck, 0.075, 0.052),
                (neck, headc, 0.050, 0.060), (headc + Vector((0, 0, -0.015)), headc + Vector((0.012, 0, 0.03)), 0.098, 0.102),
                (headc + Vector((0.08, 0, -0.02)), headc + Vector((0.11, 0, -0.035)), 0.026, 0.016)]
    hands = []
    for i, sy in enumerate((-0.21, 0.21)):
        sh = chest + Vector((0, sy, 0.08))
        if mode == 'cek': tgt = sh + Vector((-0.02 + i * 0.07, -sy * 0.55, -0.02 - i * 0.10)); bend = (-0.3, sy, -1)
        elif mode == 'su': tgt = pelvis + Vector((0.72, sy * 0.35, 0.02)); bend = (0, sy, -1)
        elif mode == 'tasi': tgt = headc + Vector((0.02, sy * 0.8, 0.14)); bend = (0.2, sy * 2, -0.3)
        else: tgt = sh + Vector((0.05 + 0.03 * r.random(), sy * 0.25, -0.55)); bend = (-1, sy, 0)
        elb, hand = ik(sh, tgt, 0.29, 0.27, bend)
        parts_t += [(sh, elb, 0.060, 0.040), (elb, hand, 0.042, 0.028), (hand, hand + (hand - elb).normalized() * 0.07, 0.036, 0.026)]
        hands.append(hand)
    root = link(bpy.data.objects.new('isci', None))
    obs = [body_obj(parts_t, M['ten'])]
    # peştamal
    kp = [(pelvis + Vector((0, 0, 0.07)), pelvis + Vector((0, 0, -0.06)), 0.155, 0.185)]
    for i in (0, 1): kp.append((hips[i] + Vector((0, 0, -0.03)), hips[i].lerp(knees[i], 0.66), 0.125, 0.092))
    obs.append(body_obj(kp, M['keten'], 0.02, 'pestamal'))
    if head == 'bez':
        obs.append(body_obj([(headc + Vector((-0.012, 0, 0.045)), headc + Vector((-0.025, 0, 0.040)), 0.112, 0.115),
                             (headc + Vector((-0.07, -0.05, 0.0)), headc + Vector((-0.09, -0.08, -0.17)), 0.055, 0.035),
                             (headc + Vector((-0.07, 0.05, 0.0)), headc + Vector((-0.09, 0.08, -0.17)), 0.055, 0.035)], M['keten'], 0.018, 'bas'))
    elif head == 'sac':
        obs.append(body_obj([(headc + Vector((-0.02, 0, 0.035)), headc + Vector((-0.035, 0, -0.04)), 0.108, 0.095)], M['sac'], 0.02, 'sac'))
    for o in obs: o.parent = root
    root.location = pos; root.rotation_euler = (0, 0, yaw); root.scale = (s, s, s)
    mw = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4)
    return dict(root=root, objs=obs, hands=[mw @ h for h in hands], shoulder=mw @ (chest + Vector((0, 0, 0.17))), head=mw @ headc)

from mathutils import Matrix

def rope(M, pts, radius=0.022, name='halat'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    cu.materials.append(M['halat']); return link(bpy.data.objects.new(name, cu))

def box(material, loc, size, bevel=0.03, rz=0.0, ry=0.0, jitter=0.0, seed=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=0.6)
    if jitter:
        r = random.Random(seed)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
        for v in bm.verts: v.co += Vector((r.uniform(-1,1), r.uniform(-1,1), r.uniform(-1,1))) * jitter
    me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); me.materials.append(material)
    ob = link(bpy.data.objects.new('k', me)); ob.location = loc; ob.rotation_euler = (0, ry, rz); return ob

def sledge(M, stone, x, y, z=0.0, L=3.6, W=2.0, H=1.55, jit=0.042):
    obs = []
    for sy in (-W/2 + 0.18, W/2 - 0.18):
        obs.append(box(M['ahsap'], (x, y + sy, z + 0.14), (L, 0.24, 0.26), 0.05))
        obs.append(box(M['ahsap'], (x + L/2 + 0.18, y + sy, z + 0.27), (0.62, 0.22, 0.2), 0.06, ry=-0.55))
    for i in range(5):
        obs.append(box(M['ahsap'], (x - L/2 + 0.3 + i * (L - 0.6) / 4, y, z + 0.33), (0.2, W + 0.15, 0.14), 0.03))
    obs.append(box(stone, (x - 0.05, y, z + 0.40 + H/2), (L * 0.84, W * 0.9, H), 0.13, jitter=jit, seed=4))
    for dx in (-0.85, 0.75):
        a = W * 0.45 + 0.02; top = z + 0.42 + H + 0.03
        obs.append(rope(M, [(x+dx, y-W/2, z+0.3), (x+dx, y-a, z+0.45), (x+dx, y-a, top), (x+dx, y+a, top), (x+dx, y+a, z+0.45), (x+dx, y+W/2, z+0.3)], 0.035))
    return obs

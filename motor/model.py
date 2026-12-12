# Ortak 3B modeller: hançer, mumya/lahit, insan, T biçimli dikme, kabartmalar
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from lib import *
import insan


def bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


def malzeme():
    M = dict(
        altin=mat('altin', (1.0, 0.64, 0.22), rough=0.26, metal=1.0, mottle=0.10, mottle_scale=6, bump=[(40, 0.25, 0.006)]),
        altin2=mat('altin2', (0.85, 0.52, 0.16), rough=0.36, metal=1.0, mottle=0.18, mottle_scale=9),
        demir=mat('demir', (0.30, 0.29, 0.28), rough=0.30, metal=1.0, mottle=0.35, mottle_scale=11, bump=[(60, 0.35, 0.004), (14, 0.2, 0.006)]),
        kristal=mat('kristal', (0.90, 0.95, 1.0), rough=0.06, spec=0.5),
        lacivert=mat('lacivert', (0.015, 0.045, 0.22), rough=0.35, spec=0.4),
        turkuaz=mat('turkuaz', (0.02, 0.30, 0.34), rough=0.35, spec=0.4),
        kizil=mat('kizil', (0.28, 0.03, 0.02), rough=0.7, mottle=0.15, mottle_scale=3),
        kumas=mat('kumas', (0.075, 0.008, 0.008), rough=0.95, mottle=0.25, mottle_scale=2.0, bump=[(90, 0.5, 0.01), (6, 0.4, 0.05)]),
        siyah=mat('siyah', (0.012, 0.012, 0.014), rough=0.75),
        tas=mat('tas', (0.42, 0.29, 0.16), rough=0.88, var=0.14, mottle=0.30, mottle_scale=1.6, bump=[(5, 0.55, 0.07), (28, 0.45, 0.012)]),
        kirec=mat('kirec', (0.55, 0.43, 0.27), rough=0.85, mottle=0.28, mottle_scale=1.4, bump=[(4, 0.5, 0.06), (25, 0.5, 0.012)]),
        kabart=mat('kabart', (0.66, 0.52, 0.33), rough=0.82, mottle=0.18, mottle_scale=5, bump=[(25, 0.4, 0.01)]),
        toprak=mat('toprak', (0.30, 0.17, 0.08), rough=0.97, mottle=0.35, mottle_scale=0.6, bump=[(2.5, 0.5, 0.10), (14, 0.4, 0.02)]),
        saman=mat('saman', (0.40, 0.27, 0.08), rough=0.95, mottle=0.4, mottle_scale=7, bump=[(22, 0.8, 0.05)]),
        post=mat('post', (0.16, 0.09, 0.045), rough=0.95, mottle=0.4, mottle_scale=9, bump=[(30, 0.6, 0.02)]),
        su=mat('su', (0.015, 0.07, 0.09), rough=0.06, spec=0.5),
    )
    k = bsdf(M['kristal'])
    k.inputs['Transmission Weight'].default_value = 0.92
    k.inputs['IOR'].default_value = 1.52
    M['linen'] = [mat('linen%d' % i, c, rough=0.96, mottle=0.22, mottle_scale=5 + i, bump=[(70, 0.5, 0.008), (12, 0.35, 0.02)])
                  for i, c in enumerate(((0.52, 0.42, 0.26), (0.43, 0.33, 0.19), (0.60, 0.50, 0.33), (0.36, 0.27, 0.15)))]
    M.update(insan.mats())
    return M


def emit(name, color, strength, alpha=1.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1); e.inputs['Strength'].default_value = strength
    out = N['Material Output']
    if alpha < 1:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    else:
        L.new(e.outputs[0], out.inputs['Surface'])
    return m


def yeni(name, bm, material, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material)
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = link(bpy.data.objects.new(name, me))
    if parent:
        ob.parent = parent
    return ob


def bos_ob(name, loc=(0, 0, 0), rot=(0, 0, 0), olcek=1.0):
    e = link(bpy.data.objects.new(name, None))
    e.location = loc; e.rotation_euler = rot; e.scale = (olcek, olcek, olcek)
    return e


def kutu(material, loc, size, bevel=0.03, rot=(0, 0, 0), jitter=0.0, seed=0, parent=None):
    o = insan.box(material, loc, size, bevel, jitter=jitter, seed=seed)
    o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def kure(material, loc, scale, sub=4, parent=None, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    o = yeni('k', bm, material, smooth, parent)
    o.location = loc
    o.scale = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
    return o


def silindir(material, loc, r, h, r2=None, seg=40, rot=(0, 0, 0), parent=None, smooth=True, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = yeni('s', bm, material, False, parent)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    o.location = loc; o.rotation_euler = rot
    return o


def boru(material, pts, r, radii=None, parent=None, kapali=False, pur=3):
    cu = bpy.data.curves.new('b', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = pur; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        if radii:
            sp.points[i].radius = radii[i]
    sp.use_cyclic_u = kapali
    cu.materials.append(material)
    o = link(bpy.data.objects.new('b', cu))
    if parent:
        o.parent = parent
    return o


def halka(material, loc, R, r, rot=(0, 0, 0), parent=None, seg=64):
    pts = [(math.cos(i / seg * 6.2832) * R, math.sin(i / seg * 6.2832) * R, 0) for i in range(seg)]
    o = boru(material, pts, r, kapali=True, parent=parent)
    o.location = loc; o.rotation_euler = rot
    return o


def levha(material, pts, y0, y1, bevel=0.012, parent=None):
    """pts: XZ düzleminde kapalı çokgen; y0..y1 arası kalınlık"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y0, z)) for x, z in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y = y1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = yeni('l', bm, material, False, parent)
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    return o


def alan(loc, hedef, guc, renk, boyut=2.0):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = guc; l.color = renk; l.size = boyut
    o = link(bpy.data.objects.new('a', l)); o.location = loc
    o.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


# ---------------- hançer (yerel: namlu -Z, kabza +Z, ön yüz -Y) ----------------
def hancer(M, loc=(0, 0, 0), rot=(0, 0, 0), olcek=1.0):
    kok = bos_ob('hancer', loc, rot, olcek)
    # namlu
    n = 48; boy = 2.15
    bm = bmesh.new(); halkalar = []
    for i in range(n):
        t = i / (n - 1)
        w = 0.19 * (1 - 0.22 * t) if t < 0.68 else 0.19 * (1 - 0.22 * 0.68) * max(1 - ((t - 0.68) / 0.32) ** 1.7, 0.015)
        k = 0.048 * (1 - t) ** 0.45 + 0.005
        z = -0.05 - boy * t
        halkalar.append([bm.verts.new(p) for p in ((-w, 0, z), (-w * 0.16, -k, z), (w * 0.16, -k, z), (w, 0, z), (w * 0.16, k, z), (-w * 0.16, k, z))])
    for i in range(n - 1):
        for j in range(6):
            bm.faces.new((halkalar[i][j], halkalar[i + 1][j], halkalar[i + 1][(j + 1) % 6], halkalar[i][(j + 1) % 6]))
    bm.faces.new(halkalar[-1]); bm.faces.new(halkalar[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    yeni('namlu', bm, M['demir'], False, kok)
    # balçak
    levha(M['altin'], [(-0.30, 0.02), (-0.25, 0.10), (-0.13, 0.13), (0.13, 0.13), (0.25, 0.10), (0.30, 0.02), (0.20, -0.07), (0.09, -0.16),
                       (0.0, -0.09), (-0.09, -0.16), (-0.20, -0.07)], -0.085, 0.085, 0.025, kok)
    # kabza
    silindir(M['altin2'], (0, 0, 0.60), 0.115, 0.94, parent=kok)
    for i, z in enumerate((0.17, 0.25, 0.52, 0.60, 0.68, 0.95, 1.03)):
        halka(M['altin'], (0, 0, z), 0.122, 0.026, parent=kok, seg=40)
    renkler = (M['lacivert'], M['kizil'], M['turkuaz'])
    for j, z0 in enumerate((0.385, 0.815)):
        for i in range(14):
            a = i / 14 * 6.2832
            kure(renkler[(i + j) % 3], (0.116 * math.cos(a), 0.116 * math.sin(a), z0), (0.028, 0.028, 0.075), 2, kok)
        for dz in (-0.093, 0.093):
            for i in range(30):
                a = i / 30 * 6.2832
                kure(M['altin'], (0.122 * math.cos(a), 0.122 * math.sin(a), z0 + dz), 0.015, 1, kok)
    # topuz
    silindir(M['altin'], (0, 0, 1.12), 0.135, 0.09, r2=0.19, parent=kok, bevel=0.012)
    kure(M['kristal'], (0, 0, 1.33), (0.235, 0.235, 0.19), 5, kok)
    halka(M['altin'], (0, 0, 1.19), 0.19, 0.022, parent=kok)
    return kok


# ---------------- mumya / lahit (boy ekseni Y: ayak -3.1, baş +2.55) ----------------
_Y = np.array([-3.14, -3.02, -2.80, -2.45, -1.60, -0.90, -0.20, 0.30, 0.85, 1.35, 1.62, 1.80, 1.95, 2.20, 2.42, 2.55])
_A = np.array([0.02, 0.27, 0.25, 0.21, 0.34, 0.46, 0.55, 0.47, 0.62, 0.68, 0.45, 0.24, 0.31, 0.37, 0.28, 0.03])
_B = np.array([0.02, 0.33, 0.36, 0.17, 0.24, 0.30, 0.34, 0.30, 0.38, 0.36, 0.28, 0.21, 0.32, 0.36, 0.27, 0.03])


def profil(y):
    return float(np.interp(y, _Y, _A)), float(np.interp(y, _Y, _B))


def yuzey(y, aci, ek=0.0, taban=0.36):
    a, b = profil(y)
    c, s = math.cos(aci), math.sin(aci)
    p = 2 / 2.5
    return (math.copysign(abs(c) ** p, c) * (a + ek), y, taban + math.copysign(abs(s) ** p, s) * (b + ek))


def govde_loft(material, parent=None, ek=0.0, y0=-3.14, y1=2.55, n=150, seg=56):
    bm = bmesh.new(); hs = []
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1)
        hs.append([bm.verts.new(yuzey(y, k / seg * 6.2832, ek)) for k in range(seg)])
    for i in range(n - 1):
        for k in range(seg):
            bm.faces.new((hs[i][k], hs[i][(k + 1) % seg], hs[i + 1][(k + 1) % seg], hs[i + 1][k]))
    bm.faces.new(hs[0][::-1]); bm.faces.new(hs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return yeni('govde', bm, material, True, parent)


def serit(material, yk, egim, gen, ek, parent=None, seg=72):
    bm = bmesh.new(); alt = []; ust = []
    for k in range(seg):
        aci = k / seg * 6.2832
        a, _ = profil(yk)
        dy = egim * math.cos(aci) * a
        for liste, dd, e in ((alt, -gen / 2, ek), (ust, gen / 2, ek + 0.012)):
            y = min(max(yk + dy + dd, -3.12), 2.53)
            liste.append(bm.verts.new(yuzey(y, aci, e)))
    for k in range(seg):
        bm.faces.new((alt[k], alt[(k + 1) % seg], ust[(k + 1) % seg], ust[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return yeni('serit', bm, material, True, parent)


def mumya(M, loc=(0, 0, 0), rz=0.0, olcek=1.0, seed=3):
    kok = bos_ob('mumya', loc, (0, 0, rz), olcek)
    govde_loft(M['linen'][1], kok)
    r = random.Random(seed)
    y = -3.0
    i = 0
    while y < 2.45:
        serit(M['linen'][r.randrange(4)], y, r.uniform(0.18, 0.55) * (1 if i % 2 else -1), r.uniform(0.10, 0.19), 0.004 + r.random() * 0.012, kok)
        y += r.uniform(0.045, 0.085)
        i += 1
    return kok


def lahit(M, loc=(0, 0, 0), rz=0.0, olcek=1.0):
    kok = bos_ob('lahit', loc, (0, 0, rz), olcek)
    govde_loft(M['altin2'], kok)
    # nemes: baş üstünde lacivert-altın çizgiler
    for i in range(9):
        serit(M['lacivert'] if i % 2 == 0 else M['altin'], 1.86 + i * 0.075, 0.0, 0.055, 0.035, kok)
    for sx in (-1, 1):
        boru(M['lacivert'], [(sx * 0.33, 2.05, 0.50), (sx * 0.40, 1.60, 0.62), (sx * 0.27, 1.15, 0.72)], 0.085, parent=kok)
        for k in range(5):
            y = 1.95 - k * 0.17
            boru(M['altin'], [(sx * 0.29, y, 0.60), (sx * 0.47, y - 0.02, 0.62)], 0.022, parent=kok)
    # yüz
    kure(M['altin'], (0, 2.06, 0.66), (0.22, 0.28, 0.14), 4, kok)
    boru(M['altin'], [(0, 2.15, 0.79), (0, 2.02, 0.83)], 0.025, parent=kok)
    for sx in (-0.085, 0.085):
        kure(M['siyah'], (sx, 2.13, 0.785), (0.045, 0.02, 0.018), 2, kok)
        boru(M['lacivert'], [(sx - 0.07, 2.17, 0.775), (sx, 2.185, 0.795), (sx + 0.07, 2.17, 0.775)], 0.011, parent=kok)
    boru(M['altin'], [(0, 1.84, 0.73), (0, 1.62, 0.70)], 0.045, parent=kok)
    # çapraz kollar, asa ve kırbaç
    for sx in (-1, 1):
        boru(M['altin'], [(sx * 0.62, 1.20, 0.62), (sx * 0.45, 0.62, 0.74), (-sx * 0.16, 1.02, 0.80)], 0.085, parent=kok)
        boru(M['lacivert'], [(-sx * 0.10, 0.90, 0.86), (-sx * 0.34, 1.52, 0.80)], 0.035, parent=kok)
    # yaka ve kuşaklar
    for i, m_ in enumerate((M['lacivert'], M['altin'], M['turkuaz'], M['altin'], M['kizil'])):
        serit(m_, 1.50 - i * 0.075, 0.0, 0.06, 0.018, kok)
    for y in (0.15, -0.75, -1.65, -2.45):
        serit(M['lacivert'], y, 0.0, 0.05, 0.014, kok)
        serit(M['turkuaz'], y - 0.09, 0.0, 0.07, 0.012, kok)
        serit(M['lacivert'], y - 0.18, 0.0, 0.05, 0.014, kok)
    return kok


# ---------------- giyimli insan (kapsüllerden) ----------------
def kisi(M, pos, yaw, mats_, poz='dur', sapka=False, basortu=None, s=1.0):
    """+X ileri. mats_: dict(ten, ust, alt). poz: dur | fener | otur | diz"""
    kok = bos_ob('kisi', pos, (0, 0, yaw), s)
    otur = poz == 'otur'
    diz = poz == 'diz'
    pz = 0.92 if not (otur or diz) else (0.62 if otur else 0.55)
    pelvis = Vector((0, 0, pz))
    egim = 0.16 if poz in ('fener', 'diz') else 0.02
    up = Vector((math.sin(egim), 0, math.cos(egim)))
    gogus = pelvis + up * 0.44; boyun = pelvis + up * 0.60; bas = pelvis + up * 0.79 + Vector((0.025, 0, 0))
    ust = []; alt = []; ten = []
    for i, sy in enumerate((-0.11, 0.11)):
        kalca = pelvis + Vector((0, sy, -0.02))
        if otur:
            dizp = kalca + Vector((0.42, 0, 0.0)); ayak = Vector((0.46, sy, 0.08))
        elif diz:
            if i == 0:
                dizp = Vector((0.06, sy, 0.08)); ayak = Vector((-0.36, sy, 0.07))
            else:
                dizp = Vector((0.40, sy, 0.50)); ayak = Vector((0.40, sy, 0.07))
        else:
            dizp, ayak = insan.ik(kalca, Vector((0.02 if i else -0.04, sy, 0.07)), 0.43, 0.43, (1, 0, 0.1))
        alt += [(kalca, dizp, 0.10, 0.072), (dizp, ayak, 0.072, 0.052)]
        ten += [(ayak + Vector((-0.03, 0, -0.02)), ayak + Vector((0.16, 0, -0.035)), 0.045, 0.034)]
    ust += [(pelvis, gogus + Vector((0, -0.06, 0)), 0.135, 0.15), (pelvis, gogus + Vector((0, 0.06, 0)), 0.135, 0.15),
            (gogus + Vector((0, -0.17, 0.06)), gogus + Vector((0, 0.17, 0.06)), 0.095, 0.095)]
    ten += [(gogus + up * 0.08, boyun + up * 0.03, 0.06, 0.055), (bas + Vector((0, 0, -0.02)), bas + Vector((0.01, 0, 0.035)), 0.105, 0.108),
            (bas + Vector((0.09, 0, -0.02)), bas + Vector((0.12, 0, -0.04)), 0.028, 0.017)]
    eller = []
    for i, sy in enumerate((-0.22, 0.22)):
        omuz = gogus + Vector((0, sy, 0.09))
        if poz == 'fener' and i == 0:
            hedef = omuz + Vector((0.42, 0.02, -0.10)); bukum = (0, -1, -1)
        elif poz == 'diz':
            hedef = gogus + Vector((0.52, sy * 0.35, 0.02)); bukum = (0, sy * 3, -1)
        elif poz == 'otur':
            hedef = pelvis + Vector((0.34, sy * 0.9, 0.14)); bukum = (-1, sy, 0)
        else:
            hedef = omuz + Vector((0.06, sy * 0.22, -0.56)); bukum = (-1, sy, 0)
        dirsek, el = insan.ik(omuz, hedef, 0.30, 0.28, bukum)
        ust.append((omuz, dirsek, 0.068, 0.05))
        ust.append((dirsek, el, 0.05, 0.036))
        ten.append((el, el + (el - dirsek).normalized() * 0.075, 0.038, 0.028))
        eller.append(el)
    for parts, m_ in ((ten, mats_['ten']), (ust, mats_['ust']), (alt, mats_['alt'])):
        insan.body_obj(parts, m_, 0.02).parent = kok
    if sapka:
        silindir(mats_['sapka'], bas + Vector((0, 0, 0.085)), 0.185, 0.022, parent=kok, bevel=0.006)
        silindir(mats_['sapka'], bas + Vector((0, 0, 0.15)), 0.115, 0.12, r2=0.10, parent=kok, bevel=0.02)
        halka(M['siyah'], bas + Vector((0, 0, 0.108)), 0.114, 0.014, parent=kok)
    if basortu:
        insan.body_obj([(bas + Vector((-0.015, 0, 0.05)), bas + Vector((-0.03, 0, 0.045)), 0.12, 0.122),
                        (bas + Vector((-0.07, -0.08, 0.0)), bas + Vector((-0.03, -0.17, -0.30)), 0.055, 0.045),
                        (bas + Vector((-0.07, 0.08, 0.0)), bas + Vector((-0.03, 0.17, -0.30)), 0.055, 0.045)], basortu, 0.018).parent = kok
        halka(M['altin'], bas + Vector((0.0, 0, 0.065)), 0.118, 0.012, parent=kok)
    mw = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(s, 4)
    return dict(kok=kok, eller=[mw @ e for e in eller], bas=mw @ bas)


# ---------------- Göbeklitepe dikmeleri ----------------
TILKI = [(-0.66, -0.12), (-0.56, 0.02), (-0.40, 0.12), (-0.22, 0.11), (0.10, 0.14), (0.23, 0.21), (0.27, 0.34), (0.33, 0.24), (0.39, 0.32), (0.41, 0.20),
         (0.55, 0.11), (0.42, 0.08), (0.30, 0.07), (0.25, 0.00), (0.29, -0.18), (0.36, -0.21), (0.20, -0.21), (0.15, -0.03), (0.00, -0.01),
         (-0.12, -0.03), (-0.10, -0.18), (-0.04, -0.21), (-0.20, -0.21), (-0.22, -0.03), (-0.36, 0.01), (-0.50, -0.07), (-0.62, -0.18)]
DOMUZ = [(-0.46, 0.04), (-0.40, 0.20), (-0.21, 0.30), (0.04, 0.34), (0.19, 0.30), (0.29, 0.38), (0.33, 0.27), (0.45, 0.19), (0.59, 0.06), (0.61, -0.03),
         (0.48, -0.04), (0.38, -0.03), (0.30, -0.09), (0.28, -0.25), (0.17, -0.25), (0.15, -0.11), (-0.05, -0.13), (-0.21, -0.11),
         (-0.24, -0.25), (-0.35, -0.25), (-0.35, -0.09), (-0.44, -0.04), (-0.53, -0.12), (-0.50, 0.03)]


def kabartma(M, kok, sekil, x, y, z, olcek, ayna=False):
    pts = [((-px if ayna else px) * olcek + x, pz * olcek + z) for px, pz in sekil]
    if ayna:
        pts = pts[::-1]
    levha(M['kabart'], pts, y - 0.05, y + 0.02, 0.014, kok)


def yilan(M, kok, x, y, z0, z1, gen):
    n = 60
    pts = [(x + math.sin(i / n * 6.2832 * 2.6) * gen, y - 0.025, z1 + (z0 - z1) * i / n) for i in range(n + 1)]
    rad = [min(1.0, 0.25 + i / n * 1.6) for i in range(n + 1)]
    boru(M['kabart'], pts, 0.038, rad, parent=kok)
    bx, by, bz = pts[-1]
    levha(M['kabart'], [(bx - 0.075, bz + 0.02), (bx, bz - 0.14), (bx + 0.075, bz + 0.02), (bx, bz + 0.07)], y - 0.075, y, 0.015, kok)


def dikme(M, pos, yaw=0.0, h=3.0, gen=0.78, kalin=0.30, seed=1, kol=False, susler=()):
    """T biçimli dikme: geniş yüz -Y yönünde"""
    kok = bos_ob('dikme', pos, (0, 0, yaw))
    govde_h = h * 0.79
    kutu(M['kirec'], (0, 0, govde_h / 2), (gen, kalin, govde_h), 0.045, jitter=0.008, seed=seed, parent=kok)
    kutu(M['kirec'], (gen * 0.14, 0, govde_h + h * 0.105), (gen * 1.72, kalin * 1.08, h * 0.21), 0.06, jitter=0.009, seed=seed + 3, parent=kok)
    y = -kalin / 2
    for tur, x, z, o in susler:
        if tur == 'tilki':
            kabartma(M, kok, TILKI, x, y, z, o)
        elif tur == 'domuz':
            kabartma(M, kok, DOMUZ, x, y, z, o)
            boru(M['kabart'], [(x + 0.48 * o, y - 0.07, z - 0.02 * o), (x + 0.56 * o, y - 0.07, z + 0.02 * o), (x + 0.57 * o, y - 0.07, z + 0.10 * o)], 0.016, parent=kok)
        elif tur == 'yilan':
            yilan(M, kok, x, y, z, z + o, 0.11)
    if kol:
        # kol: omuzdan dirseğe iner, öne uzanır; parmaklar gövdenin ön yüzünde
        boru(M['kabart'], [(-gen * 0.34, y - 0.01, govde_h * 0.93), (-gen * 0.27, y - 0.02, govde_h * 0.50), (gen * 0.20, y - 0.02, govde_h * 0.44)], 0.052, parent=kok)
        for i in range(5):
            z = govde_h * 0.44 + 0.085 - i * 0.042
            boru(M['kabart'], [(gen * 0.20, y - 0.02, z), (gen * 0.46, y - 0.02, z - 0.012)], 0.016, parent=kok)
        for dz in (0.0, 0.17):
            kutu(M['kabart'], (0, y - 0.005, govde_h * 0.29 + dz), (gen + 0.03, 0.04, 0.035), 0.008, parent=kok)
        for i in range(6):
            kutu(M['kabart'], (-gen * 0.42 + i * gen * 0.168, y - 0.008, govde_h * 0.29 + 0.085), (0.055, 0.03, 0.085), 0.012, parent=kok)
        levha(M['kabart'], [(-0.13, govde_h * 0.28), (0.13, govde_h * 0.28), (0.19, govde_h * 0.08), (0.05, govde_h * 0.12), (0.0, govde_h * 0.03),
                            (-0.05, govde_h * 0.12), (-0.19, govde_h * 0.08)], y - 0.045, y + 0.01, 0.014, kok)
    return kok


def cember(M, merkez, R=3.0, n=10, h=2.3, duvar=1.0, on_acik=True, seed=1, merkez_dikme=True, mh=3.9):
    """taş duvarlı yuvarlak yapı: çevrede n dikme, ortada iki büyük dikme"""
    cx, cy = merkez
    r = random.Random(seed)
    bl = block_meshes(M['tas'], 6, seed=seed + 2, rough=0.07)
    kat = int(duvar / 0.22)
    for k in range(kat):
        a = r.random() * 0.2
        while a < 6.2832:
            L_ = r.uniform(0.28, 0.55)
            aci = a + L_ / 2 / R
            if not (on_acik and math.sin(aci) < -0.72):
                rr = R + 0.18 + r.uniform(-0.05, 0.05)
                put(r.choice(bl), (cx + math.cos(aci) * rr, cy + math.sin(aci) * rr, 0.11 + k * 0.22), (L_ * 0.96, 0.42, 0.215), aci + math.pi / 2 + r.uniform(-0.06, 0.06))
            a += L_ / R
    for i in range(n):
        aci = (i + 0.5) / n * 6.2832
        if on_acik and math.sin(aci) < -0.72:
            continue
        sus = [(('tilki', 'domuz', 'yilan')[i % 3], 0.0, h * 0.42, 0.55 if i % 3 != 2 else h * 0.25)] if i % 2 == 0 else []
        dikme(M, (cx + math.cos(aci) * R, cy + math.sin(aci) * R, 0), aci - math.pi / 2, h * r.uniform(0.9, 1.08), 0.62, 0.26, seed + i, susler=sus)
    if merkez_dikme:
        for sx in (-1, 1):
            dikme(M, (cx + sx * 0.95, cy + 0.1 * sx, 0), sx * 0.12, mh, 0.82, 0.32, seed + 20 + sx, kol=True,
                  susler=[('tilki', 0.05, mh * 0.60, 0.42)])


def ates(M, pos, boy=1.0, guc=120, seed=1):
    r = random.Random(seed)
    x, y, z = pos
    for i in range(5):
        a = i / 5 * 6.2832
        boru(M['ahsap'], [(x + math.cos(a) * 0.34 * boy, y + math.sin(a) * 0.34 * boy, z + 0.04), (x - math.cos(a) * 0.05, y - math.sin(a) * 0.05, z + 0.2 * boy)], 0.045 * boy)
    for i in range(11):
        a = i / 11 * 6.2832
        kure(M['tas'], (x + math.cos(a) * 0.45 * boy, y + math.sin(a) * 0.45 * boy, z + 0.06), (0.11 * boy, 0.11 * boy, 0.08 * boy), 2, smooth=False)
    dis = emit('adis', (1.0, 0.20, 0.015), 4.0, 0.80); ic_ = emit('aic', (1.0, 0.52, 0.07), 6.5)
    for i in range(9):
        ox, oy = r.uniform(-0.17, 0.17) * boy, r.uniform(-0.17, 0.17) * boy
        h = r.uniform(0.28, 0.72) * boy
        m_ = ic_ if i < 3 else dis
        k = silindir(m_, (x + ox, y + oy, z + 0.12 + h / 2), 0.075 * boy, h, r2=0.004, seg=10, rot=(r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0))
        k.visible_shadow = False
    point((x, y, z + 0.55 * boy), guc, (1.0, 0.45, 0.12), 0.18)


def zemin(M, mat_=None, boyut=400, res=300, amp=0.06, tepeler=(), seed=4, z0=0.0, power=2.6):
    def h(X, Y):
        z = amp * (fbm(X / 3.0, Y / 3.0, 4, seed) - 0.5) * 2 + z0
        d = np.hypot(X, Y)
        z = z + np.clip((d - 40) / 60, 0, 1) * 7.0 * fbm(X / 45, Y / 45, 4, seed + 7)
        for (tx, ty, yar, yuk) in tepeler:
            z = z + yuk * np.exp(-((X - tx) ** 2 + (Y - ty) ** 2) / yar ** 2)
        return z
    return ground(0, 0, boyut, res, h, mat_ or M['toprak'], power=power)

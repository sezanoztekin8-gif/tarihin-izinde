# 19.12 Pompeii ekmeği plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
import os, sys, math, random
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'motor'))
from lib import *
from model import *
from mathutils import Vector, noise
import bmesh

PI = math.pi
SAHNE = {}
W_, H_ = 1188, 2112
V = Vector


def sahne(f):
    SAHNE[f.__name__] = f
    return f


def kur(samples=30, ufuk=(0.05, 0.03, 0.02), tepe=(0.015, 0.012, 0.016), guc=1.0, yer=(0.04, 0.025, 0.015)):
    reset(samples=samples, look='AgX - Medium High Contrast')
    world_grad(ufuk, tepe, guc, yer)
    return malzeme()


def lathe(material, profil, seg=72, loc=(0, 0, 0)):
    verts, faces = [], []
    for r, z in profil:
        verts += [(math.cos(i / seg * 2 * PI) * r, math.sin(i / seg * 2 * PI) * r, z) for i in range(seg)]
    for k in range(len(profil) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    return mesh_obj('lathe', verts, faces, material, True, loc)


# ================= Roma ekmeği (8 dilimli) =================
def ekmek_mesh(tur, seed=3):
    """tur: 'taze' ya da 'komur'"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1.0)
    renkler = []
    r = random.Random(seed)
    ofs = V((r.uniform(0, 9), r.uniform(0, 9), r.uniform(0, 9)))
    for v in bm.verts:
        d = v.co.normalized()
        th = math.atan2(d.y, d.x)
        yatay = math.hypot(d.x, d.y)
        ust = max(d.z, 0.0)
        x, y = d.x, d.y
        z = d.z * (0.46 if d.z > 0 else 0.26)
        # 8 ışınsal yarık
        k = ((th / (2 * PI) * 8) + 0.5) % 1.0 - 0.5
        aci_uzak = abs(k) * (2 * PI / 8) * yatay
        yarik = math.exp(-(aci_uzak / 0.040) ** 2) * min(yatay / 0.22, 1.0) * (1.0 if d.z > -0.05 else 0.0)
        orta = math.exp(-(yatay / 0.11) ** 2) * (1.0 if d.z > 0 else 0.0)
        kusak = math.exp(-((d.z - 0.06) / 0.055) ** 2)
        kabar = (1 - abs(k) * 2) if False else (0.25 - k * k) * 0.22 * ust
        n1 = noise.noise(d * 3.0 + ofs); n2 = noise.noise(d * 9.0 + ofs)
        z += kabar * min(yatay * 2.2, 1.0) - yarik * 0.085 - orta * 0.07
        s = 1.0 + 0.035 * n1 + 0.012 * n2 - 0.055 * kusak + 0.03 * math.cos(th * 8) * yatay ** 2
        v.co = V((x * s, y * s, z * (1 + 0.05 * n1) + 0.012 * n2))
        n3 = noise.noise(d * 5.0 - ofs)
        if tur == 'taze':
            t = max(0.0, min(1.0, 0.45 + 0.55 * ust + 0.55 * n1 + 0.30 * n3))
            a, b_ = V((0.62, 0.34, 0.085)), V((0.30, 0.105, 0.020))
            c = a.lerp(b_, t)
            c = c.lerp(V((0.80, 0.58, 0.25)), min(yarik * 1.2 + kusak * 0.5, 1.0))
        else:
            t = max(0.0, min(1.0, 0.5 + 0.9 * n1 + 0.5 * n3))
            c = V((0.090, 0.048, 0.026)).lerp(V((0.022, 0.015, 0.012)), t)
            c = c.lerp(V((0.006, 0.004, 0.003)), min(yarik * 1.3 + kusak * 0.6, 1.0))
            c = c.lerp(V((0.16, 0.12, 0.085)), max(n2 - 0.25, 0) * 1.6)
        renkler.append(c)
    me = bpy.data.meshes.new(tur); bm.to_mesh(me); bm.free()
    col = me.color_attributes.new('renk', 'FLOAT_COLOR', 'POINT')
    col.data.foreach_set('color', [k for c in renkler for k in (c.x, c.y, c.z, 1.0)])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    m = bpy.data.materials.new('kabuk_' + tur)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'renk'
    L.new(at.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.62 if tur == 'taze' else 0.55
    b.inputs['Specular IOR Level'].default_value = 0.3 if tur == 'taze' else 0.35
    geo = N.new('ShaderNodeNewGeometry')
    prev = None
    for scale, strength, dist in ((14, 0.7, 0.035), (55, 0.6, 0.010)) if tur == 'taze' else ((7, 1.0, 0.07), (26, 0.9, 0.025)):
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 6
        L.new(geo.outputs['Position'], t.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
        L.new(t.outputs['Fac'], bp.inputs['Height'])
        if prev:
            L.new(prev, bp.inputs['Normal'])
        prev = bp.outputs['Normal']
    L.new(prev, b.inputs['Normal'])
    me.materials.append(m)
    return me


def ekmek_render(ad, tur, pos, hedef, lens, w, h, guc=1.0):
    M = kur(48, ufuk=(0.20, 0.14, 0.09), tepe=(0.07, 0.07, 0.09), guc=1.0)
    put(ekmek_mesh(tur), (0, 0, 0), (1, 1, 1), 0.0)
    camera(pos, hedef, lens=lens)
    alan((-2.8, -1.6, 3.0), (0, 0, 0), 210 * guc, (1.0, 0.86, 0.64), 1.2)
    alan((3.0, -1.5, 1.4), (0, 0, 0), 70 * guc, (0.70, 0.80, 1.0), 2.0)
    alan((1.0, 2.8, 1.6), (0, 0, 0), 180 * guc, (1.0, 0.70, 0.40), 0.8)
    render(ad, w, h, depth=False)


@sahne
def ekmek_t():
    ekmek_render('ekmek_t', 'taze', (0, -7.0, 4.2), (0, 0, 0.0), 122, 1200, 900)


@sahne
def ekmek_k():
    ekmek_render('ekmek_k', 'komur', (0, -7.0, 4.2), (0, 0, 0.0), 122, 1200, 900, 1.5)


@sahne
def ekmek_u():
    ekmek_render('ekmek_u', 'komur', (0, -0.02, 9.0), (0, 0, 0.0), 122, 1200, 1200, 1.5)


# ================= fırın =================
@sahne
def firin():
    M = kur(28, ufuk=(0.06, 0.03, 0.015), tepe=(0.02, 0.012, 0.01), guc=1.0, yer=(0.03, 0.018, 0.01))
    tugla = mat('tugla', (0.33, 0.12, 0.05), rough=0.92, var=0.25, mottle=0.3, mottle_scale=3, bump=[(9, 0.6, 0.03)])
    tas_ = mat('tas_', (0.22, 0.17, 0.12), rough=0.85, mottle=0.3, mottle_scale=2, bump=[(8, 0.5, 0.04)])
    harc = mat('harc', (0.09, 0.065, 0.045), rough=1.0, mottle=0.3, mottle_scale=4, bump=[(12, 0.6, 0.03)])
    r = random.Random(8)
    cx, cz = 0.0, 1.25
    # ön yüz: tuğla duvar, kemerli ağız
    for k in range(17):
        z = 0.11 + k * 0.22
        for i in range(-9, 10):
            x = i * 0.44 + (k % 2) * 0.22
            dx, dz = x - cx, z - cz
            if (abs(dx) < 0.98 and -0.16 < dz < 0.05) or (dz >= 0.0 and math.hypot(dx, dz * 1.1) < 1.12):
                continue
            if abs(x) > 2.6 - max(z - 2.2, 0) * 0.9:
                continue
            kutu(tugla, (x, 2.0 + r.uniform(-.02, .02), z), (0.42, 0.35, 0.20), 0.025, jitter=0.008, seed=k * 100 + i)
    for i in range(15):
        a = PI * i / 14
        kutu(tugla, (cx + math.cos(a) * 1.04, 1.90, cz + math.sin(a) * 0.95), (0.17, 0.42, 0.34), 0.02, rot=(0, -a + PI / 2, 0), jitter=0.006, seed=i)
    kutu(harc, (0, 2.62, 1.0), (5.0, 0.3, 2.0), 0.02)
    # içi
    koyu = mat('is', (0.020, 0.012, 0.008), rough=1.0)
    kutu(koyu, (0, 3.25, 1.7), (2.6, 0.1, 1.6), 0.01)
    for sx in (-1, 1):
        kutu(koyu, (sx * 1.12, 2.7, 1.7), (0.1, 1.2, 1.6), 0.01)
    kutu(koyu, (0, 2.7, 2.45), (2.4, 1.2, 0.1), 0.01)
    kor = emit('kor', (1.0, 0.27, 0.025), 9.0); kor2 = emit('kor2', (1.0, 0.55, 0.08), 16.0)
    for i in range(130):
        x = r.uniform(-0.9, 0.9); y = r.uniform(2.75, 3.15)
        kure(kor if r.random() < 0.8 else kor2, (x, y, 1.14 + r.uniform(0, 0.08) + 0.15 * (abs(x) > 0.55)), (r.uniform(.04, .09),) * 3, 2)
    ates(M, (-0.55, 3.0, 1.18), boy=0.55, guc=40, seed=2)
    ates(M, (0.58, 3.05, 1.18), boy=0.70, guc=50, seed=5)
    point((0, 2.35, 1.75), 90, (1.0, 0.45, 0.12), 0.35)
    # tezgâh taşı
    kutu(tas_, (0, 1.55, 1.02), (2.5, 1.2, 0.14), 0.03, jitter=0.01, seed=4)
    for sx in (-1.0, 1.0):
        kutu(tugla, (sx, 1.6, 0.48), (0.35, 0.8, 0.95), 0.03)
    # değirmen taşları (kum saati biçimli)
    lav = mat('lav', (0.13, 0.115, 0.10), rough=0.95, mottle=0.35, mottle_scale=6, bump=[(18, 0.8, 0.03)])
    for x, y in ((-2.75, 1.1), (2.95, 2.2)):
        lathe(lav, [(0.02, 0.0), (0.62, 0.02), (0.62, 0.30), (0.46, 0.34), (0.24, 0.92), (0.52, 1.55), (0.50, 1.62), (0.34, 1.58), (0.10, 1.15)], 40, loc=(x, y, 0))
        boru(M['ahsap'], [(x - 0.75, y, 1.0), (x + 0.75, y, 1.0)], 0.05)
    # raftaki hamurlar, çuvallar
    hamur = mat('hamur', (0.66, 0.48, 0.24), rough=0.8, mottle=0.2, mottle_scale=6, bump=[(25, 0.3, 0.01)])
    kutu(M['ahsap'], (-2.0, 2.0, 2.45), (1.25, 0.6, 0.07), 0.01)
    kutu(M['ahsap'], (2.0, 2.0, 2.45), (1.25, 0.6, 0.07), 0.01)
    for sx in (-2.3, -1.85, -1.45, 1.55, 1.95, 2.4):
        kure(hamur, (sx, 1.85, 2.57), (0.20, 0.20, 0.10), 3)
    cuval = mat('cuval', (0.36, 0.25, 0.12), rough=0.98, mottle=0.25, mottle_scale=4, bump=[(45, 0.8, 0.015)])
    for x, y, s in ((2.0, 0.8, 1.0), (2.45, 0.35, 0.8)):
        lathe(cuval, [(0.02, 0.0), (0.34 * s, 0.03), (0.40 * s, 0.30 * s), (0.28 * s, 0.62 * s), (0.10 * s, 0.72 * s), (0.17 * s, 0.86 * s), (0.02, 0.82 * s)], 24, loc=(x, y, 0))
    # zemin
    tpr = mat('zem', (0.17, 0.10, 0.055), rough=0.95, mottle=0.4, mottle_scale=1.2, bump=[(5, 0.6, 0.04)])
    ground(0, 0, 20, 80, lambda X, Y: 0.015 * (fbm(X * 2, Y * 2, 3, 2) - 0.5), tpr, 1.2)
    camera((0.0, -4.3, 2.45), (0.0, 2.0, 1.45), lens=46)
    alan((-3.5, -1.5, 3.8), (0, 2, 1.2), 90, (0.62, 0.74, 1.0), 2.0)
    alan((3.0, -1.0, 2.5), (0, 1.8, 1.2), 70, (1.0, 0.66, 0.34), 1.2)
    render('firin', W_, H_, depth=True)


# ================= Pompeii sokağı + Vezüv =================
@sahne
def sokak():
    M = kur(24, ufuk=(0.75, 0.66, 0.50), tepe=(0.25, 0.40, 0.72), guc=0.9, yer=(0.14, 0.10, 0.06))
    r = random.Random(21)
    bazalt = mat('bazalt', (0.095, 0.085, 0.080), rough=0.7, var=0.3, mottle=0.3, mottle_scale=3, bump=[(10, 0.5, 0.02)])
    kirec = mat('sivab', (0.62, 0.48, 0.30), rough=0.95, mottle=0.22, mottle_scale=1.3, bump=[(6, 0.4, 0.03)])
    sari = mat('sivas', (0.60, 0.34, 0.10), rough=0.95, mottle=0.22, mottle_scale=1.3, bump=[(6, 0.4, 0.03)])
    krem = mat('sivak', (0.72, 0.62, 0.44), rough=0.95, mottle=0.18, mottle_scale=1.3, bump=[(6, 0.4, 0.03)])
    kirmizi = mat('pompeii', (0.30, 0.035, 0.018), rough=0.85, mottle=0.3, mottle_scale=1.6)
    kiremit = mat('kiremit', (0.38, 0.12, 0.045), rough=0.85, var=0.2, mottle=0.3, mottle_scale=3)
    koyu = mat('oyuk', (0.025, 0.018, 0.012), rough=0.9)
    # parke taşları
    j = -4.0
    while j < 30:
        x = -1.75
        while x < 1.75:
            g = r.uniform(0.34, 0.62)
            kutu(bazalt, (x + g / 2, j + r.uniform(-.03, .03), -0.05 + r.uniform(-.008, .008)), (g - 0.03, r.uniform(0.42, 0.50), 0.14), 0.05, rot=(0, 0, r.uniform(-.06, .06)), jitter=0.018, seed=int(j * 70 + x * 9))
            x += g
        j += 0.48
    for x in (-0.95, 0.0, 0.95):
        kutu(mat('atlama%d' % int(x * 10 + 20), (0.20, 0.17, 0.14), rough=0.8, mottle=0.3, mottle_scale=3), (x, 5.2, 0.12), (0.55, 1.0, 0.24), 0.09)
    for sx in (-1, 1):
        kutu(mat('kaldirim%d' % (sx + 1), (0.30, 0.22, 0.14), rough=0.95, mottle=0.4, mottle_scale=2, bump=[(7, 0.6, 0.04)]), (sx * 2.35, 13, 0.11), (1.15, 36, 0.22), 0.04)
    # evler
    for sx in (-1, 1):
        y = -1.0
        i = 0
        while y < 26:
            g = r.uniform(3.0, 4.4); h = r.uniform(2.7, 4.2)
            if y > 17:
                h *= 0.85
            renk = r.choice((kirec, sari, krem))
            kutu(renk, (sx * 3.9, y + g / 2, h / 2), (1.9, g - 0.08, h), 0.02)
            kutu(kirmizi, (sx * 2.92, y + g / 2, 0.62), (0.08, g - 0.10, 1.05), 0.008)
            kutu(koyu, (sx * 2.91, y + g * 0.32, 0.95), (0.07, 0.85, 1.75), 0.01)
            boru(M['ahsap'], [(sx * 2.86, y + g * 0.32 - 0.50, 1.88), (sx * 2.86, y + g * 0.32 + 0.50, 1.88)], 0.07)
            for k in (0.62, 0.84):
                kutu(koyu, (sx * 2.93, y + g * k, h - 0.75), (0.06, 0.42, 0.55), 0.01)
            # kiremit saçak
            n = int(g / 0.22)
            for t_ in range(n):
                yy = y + 0.11 + t_ * (g - 0.1) / n
                boru(kiremit, [(sx * 2.55, yy, h - 0.02), (sx * 3.9, yy, h + 0.55)], 0.085)
            if i % 2 == 1:
                kutu(mat('tente%d_%d' % (sx + 1, i), r.choice(((0.45, 0.10, 0.04), (0.10, 0.20, 0.30), (0.50, 0.36, 0.10))), rough=0.95), (sx * 2.55, y + g * 0.32, 2.18), (0.85, 1.25, 0.035), 0.01, rot=(0, sx * 0.28, 0))
            # amforalar
            for t_ in range(r.randint(0, 2)):
                px, py = sx * r.uniform(2.45, 2.75), y + r.uniform(0.3, g - 0.3)
                lathe(mat('am%d_%d_%d' % (sx + 1, i, t_), (0.42, 0.18, 0.07), rough=0.8, mottle=0.25, mottle_scale=6), [(0.03, 0.0), (0.14, 0.18), (0.19, 0.42), (0.11, 0.62), (0.055, 0.78), (0.085, 0.84)], 20, loc=(px, py, 0.22))
            y += g; i += 1
    # insanlar
    renk = [(0.45, 0.33, 0.18), (0.30, 0.07, 0.04), (0.08, 0.14, 0.25), (0.55, 0.50, 0.40), (0.14, 0.22, 0.10)]
    for i, (x, y, yaw, sepet) in enumerate(((-2.1, 4.0, 2.8, True), (2.2, 6.5, -0.3, False), (-0.45, 9.5, 0.1, True), (0.7, 13.0, 3.2, False), (-2.3, 12.0, 0.6, False), (2.15, 3.2, 3.6, True))):
        k = kisi(M, (x, y, 0.20 if abs(x) > 1.7 else 0.0), yaw, dict(ten=M['ten'], ust=mat('tn%d' % i, renk[i % 5], rough=0.95, mottle=0.2, mottle_scale=6), alt=mat('al%d' % i, renk[(i + 2) % 5], rough=0.95)), s=1.05)
        if sepet:
            b = k['bas']
            lathe(mat('sepet%d' % i, (0.35, 0.22, 0.08), rough=0.95, bump=[(30, 0.8, 0.02)]), [(0.12, 0.0), (0.24, 0.10), (0.27, 0.16)], 24, loc=(b.x, b.y, b.z + 0.15))
            for t_ in range(3):
                kure(mat('sk%d_%d' % (i, t_), (0.55, 0.30, 0.08), rough=0.7), (b.x + (t_ - 1) * 0.12, b.y, b.z + 0.33), (0.10, 0.10, 0.055), 2)
    # zemin ve dağ
    ova = mat('ova', (0.16, 0.14, 0.055), rough=1.0, mottle=0.4, mottle_scale=0.2)
    ground(0, 60, 240, 100, lambda X, Y: -0.16 + 0 * X, ova, 1.6)

    def dag(X, Y):
        d = np.hypot(X / 1.0, (Y - 120) / 1.3)
        h = 33.0 * np.clip(1 - d / 66.0, 0, 1) ** 1.35
        krater = np.clip(1 - d / 7.0, 0, 1)
        return -0.4 + h - 3.2 * krater + 1.8 * (fbm(X * 0.09, Y * 0.09, 5, 9) - 0.5) * (h > 0.3)
    ground(0, 120, 180, 240, dag, mat('vezuv', (0.075, 0.110, 0.085), rough=1.0, mottle=0.45, mottle_scale=0.10, bump=[(0.5, 0.8, 0.9)]), 1.3)
    agac = mat('selvi', (0.020, 0.055, 0.022), rough=1.0, bump=[(4, 0.9, 0.2)])
    for i in range(60):
        x = r.uniform(-24, 24); y = r.uniform(30, 55)
        if abs(x) < 3:
            continue
        kure(agac, (x, y, 1.4), (r.uniform(.35, .6), 0.5, r.uniform(1.4, 2.6)), 3)
    camera((0.0, -6.0, 2.6), (0.0, 12.0, 3.9), lens=40)
    sun((-0.62, -0.35, 0.60), 3.6, (1.0, 0.88, 0.68), 1.5)
    render('sokak', W_, H_, depth=True)


# ================= kül bulutu =================
@sahne
def bulut():
    M = kur(24, ufuk=(0.10, 0.08, 0.075), tepe=(0.14, 0.13, 0.14), guc=1.0)
    r = random.Random(13)
    a = mat('kul1', (0.20, 0.17, 0.155), rough=1.0, mottle=0.35, mottle_scale=1.3, bump=[(2.2, 1.0, 0.35), (7, 0.8, 0.1)])
    b = mat('kul2', (0.11, 0.095, 0.092), rough=1.0, mottle=0.35, mottle_scale=1.3, bump=[(2.2, 1.0, 0.35), (7, 0.8, 0.1)])
    toplar = []
    for i in range(170):                     # sütun
        z = r.uniform(0, 6.2)
        g = 0.35 + z * 0.14
        toplar.append((r.uniform(-g, g) + 0.15 * math.sin(z * 1.7), r.uniform(-g, g), z, r.uniform(0.22, 0.34) + z * 0.045))
    for i in range(420):                     # şemsiye
        ang = r.uniform(0, 2 * PI); d = 3.5 * r.random() ** 0.6
        toplar.append((math.cos(ang) * d, math.sin(ang) * d * 0.6, 7.0 + r.uniform(-0.9, 0.9) * (1 - d / 5.0) + 0.3, r.uniform(0.32, 0.80) * (1.1 - d / 8)))
    meshler = []
    for k in range(4):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for v in bm.verts:
            v.co *= 1 + 0.30 * noise.noise(v.co * 2.2 + V((k * 7, 0, 0))) + 0.14 * noise.noise(v.co * 5.0 + V((0, k * 5, 0)))
        me = bpy.data.meshes.new('t%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(a if k < 2 else b)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        meshler.append(me)
    for x, y, z, s in toplar:
        put(r.choice(meshler), (x, y, z), (s, s, s), r.uniform(0, 6))
    camera((0, -30.0, 4.3), (0, 0, 4.3), lens=108)
    sun((-0.55, -0.45, 0.30), 2.4, (1.0, 0.85, 0.66), 3)
    point((0.0, -1.2, 0.0), 1500, (1.0, 0.28, 0.04), 0.6)
    alan((0, -2.0, -1.0), (0, 0, 2.0), 250, (1.0, 0.30, 0.05), 2.0)
    render('bulut', 1000, 1300, depth=False)


for ad in sys.argv[1:]:
    SAHNE[ad]()

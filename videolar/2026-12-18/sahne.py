# 18.12 Likurgos kadehi plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
import os, sys, math, random
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'motor'))
from lib import *
from model import *
from mathutils import Vector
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


def lathe(material, profil, seg=96, parent=None, loc=(0, 0, 0)):
    """profil: [(r, z), ...] alttan üste; Z ekseni çevresinde döndürülür"""
    verts, faces = [], []
    for r, z in profil:
        verts += [(math.cos(i / seg * 2 * PI) * r, math.sin(i / seg * 2 * PI) * r, z) for i in range(seg)]
    for k in range(len(profil) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    ob = mesh_obj('lathe', verts, faces, material, True, loc)
    if parent:
        ob.parent = parent
    return ob


# ================= kadeh =================
PROF = [(0.02, 0.02), (0.36, 0.03), (0.50, 0.12), (0.60, 0.34), (0.655, 0.66), (0.685, 1.00), (0.72, 1.32), (0.775, 1.60), (0.83, 1.80)]


def yari(z):
    for (r0, z0), (r1, z1) in zip(PROF[:-1], PROF[1:]):
        if z0 <= z <= z1:
            return lerp_(r0, r1, (z - z0) / max(z1 - z0, 1e-6))
    return PROF[-1][0]


def lerp_(a, b, t):
    return a + (b - a) * t


def yz(th, z, off=0.0):
    r = yari(z) + off
    return V((math.sin(th) * r, -math.cos(th) * r, z))


def cam_isik(ad, ic, dis_, guc, noise=0.35, puruz=0.08):
    """arkadan aydınlanmış yakut cam: bakış açısına göre renk + doku + parlak yüzey"""
    m = bpy.data.materials.new(ad)
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.05, 0.002, 0.002, 1)
    b.inputs['Roughness'].default_value = puruz
    b.inputs['Specular IOR Level'].default_value = 0.5
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    rp = N.new('ShaderNodeValToRGB')
    e = rp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*ic, 1); e[1].position = 0.75; e[1].color = (*dis_, 1)
    L.new(lw.outputs['Facing'], rp.inputs['Fac'])
    geo = N.new('ShaderNodeNewGeometry')
    t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3.2; t.inputs['Detail'].default_value = 6
    L.new(geo.outputs['Position'], t.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); L.new(t.outputs['Fac'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = guc * (1 - noise); mr.inputs['To Max'].default_value = guc * (1 + noise)
    L.new(rp.outputs['Color'], b.inputs['Emission Color'])
    L.new(mr.outputs['Result'], b.inputs['Emission Strength'])
    return m


def kadeh(cam, figur, asma, metal, metal2, loc=(0, 0, 0)):
    kok = bos_ob('kadeh', loc)
    lathe(cam, PROF, 120, kok)
    lathe(cam, [(r - 0.045, z + 0.02) for r, z in PROF[1:]], 120, kok)
    halka(cam, (0, 0, 1.80), 0.812, 0.030, parent=kok, seg=96)
    # yaldızlı ağız ve ayak
    lathe(metal, [(yari(1.66) + 0.012, 1.66), (yari(1.72) + 0.030, 1.70), (yari(1.80) + 0.020, 1.80), (yari(1.80) + 0.028, 1.84), (yari(1.80) - 0.05, 1.845)], 120, kok)
    lathe(metal, [(0.02, -0.50), (0.56, -0.50), (0.57, -0.45), (0.44, -0.40), (0.24, -0.30), (0.19, -0.20), (0.27, -0.12), (0.40, -0.02), (0.53, 0.08), (0.50, 0.11)], 96, kok)
    for i in range(16):
        th = i / 16 * 2 * PI
        boru(metal2, [yz(th, 0.10, 0.045), yz(th, 0.22, 0.040), yz(th, 0.34, 0.012)], 0.040, radii=[1.0, 0.8, 0.1], parent=kok)
        kure(metal2, (math.sin(th) * 0.565, -math.cos(th) * 0.565, -0.475), 0.035, 2, kok)
    for i in range(40):
        th = i / 40 * 2 * PI
        kure(metal2, yz(th, 1.755, 0.030), 0.024, 2, kok)
    for z, R in ((-0.20, 0.21), (-0.02, 0.41)):
        halka(metal2, (0, 0, z), R, 0.020, parent=kok)

    def cz(pts, kal, mat_, radii=None):
        out = []
        for a, b in zip(pts[:-1], pts[1:]):
            for k in range(6):
                u = k / 6
                out.append(yz(lerp_(a[0], b[0], u), lerp_(a[1], b[1], u), 0.035))
        out.append(yz(pts[-1][0], pts[-1][1], 0.035))
        rr = None
        if radii:
            n = len(out)
            rr = [np.interp(i / (n - 1), np.linspace(0, 1, len(radii)), radii) for i in range(n)]
        return boru(mat_, out, kal, radii=rr, parent=kok)

    def yuv(mat_, th, z, sx, sy, sz, off=0.035):
        o = kure(mat_, yz(th, z, off), (sx, sy, sz), 3, kok)
        o.rotation_euler = (0, 0, th)
        return o

    # Kral Likurgos (ön yüz)
    yuv(figur, 0.0, 1.37, 0.090, 0.060, 0.115, 0.05)          # baş
    yuv(figur, 0.0, 1.29, 0.070, 0.045, 0.070, 0.06)          # sakal
    for k in range(-3, 4):
        yuv(figur, k * 0.035, 1.47 - abs(k) * 0.012, 0.030, 0.030, 0.032, 0.06)  # saç lüleleri
    yuv(asma, -0.045, 1.385, 0.014, 0.010, 0.010, 0.108)
    yuv(asma, 0.045, 1.385, 0.014, 0.010, 0.010, 0.108)
    cz([(0, 1.22), (0.02, 1.00), (0, 0.82)], 0.135, figur, [1.1, 0.95, 0.85])        # gövde
    cz([(-0.14, 1.20), (-0.42, 1.24), (-0.55, 1.50)], 0.062, figur, [1.2, 0.9, 0.7])  # sol kol
    cz([(0.14, 1.20), (0.46, 1.10), (0.64, 1.30)], 0.062, figur, [1.2, 0.9, 0.7])     # sağ kol
    cz([(-0.06, 0.82), (-0.26, 0.58), (-0.30, 0.22)], 0.080, figur, [1.3, 0.9, 0.6])  # bacaklar
    cz([(0.06, 0.82), (0.34, 0.66), (0.26, 0.24)], 0.080, figur, [1.3, 0.9, 0.6])
    for th, z in ((-0.56, 1.53), (0.66, 1.33)):
        for k in range(-2, 3):
            cz([(th, z), (th + k * 0.035, z + 0.085)], 0.018, figur)
    yuv(figur, 0.0, 0.84, 0.15, 0.055, 0.085)                 # kuşak
    # yan figürler
    for th, ters in ((-1.35, 1), (1.40, -1)):
        yuv(figur, th, 1.22, 0.075, 0.05, 0.095)
        cz([(th, 1.10), (th + ters * 0.05, 0.72)], 0.095, figur, [1.0, 0.75])
        cz([(th, 1.05), (th + ters * 0.30, 0.95), (th + ters * 0.42, 1.15)], 0.045, figur)
        cz([(th + ters * 0.05, 0.72), (th - ters * 0.12, 0.45), (th - ters * 0.10, 0.20)], 0.058, figur)
        cz([(th + ters * 0.05, 0.72), (th + ters * 0.24, 0.48), (th + ters * 0.20, 0.20)], 0.058, figur)
    # asmalar
    r = random.Random(4)
    dallar = [[(-0.95, 0.16), (-0.70, 0.55), (-0.30, 0.62), (0.02, 0.72), (0.30, 0.98), (0.52, 1.30), (0.82, 1.45), (1.10, 1.62)],
              [(0.95, 0.18), (0.55, 0.40), (0.25, 0.42), (-0.12, 0.55), (-0.40, 0.90), (-0.60, 1.20), (-0.90, 1.30), (-1.15, 1.58)],
              [(-0.55, 0.20), (-0.70, 0.85), (-0.85, 1.05)], [(0.70, 0.20), (0.80, 0.70), (1.05, 0.95)],
              [(-0.55, 1.50), (-0.30, 1.60), (0.0, 1.58), (0.30, 1.62), (0.62, 1.55)]]
    for th0 in (1.9, 2.6, 3.3, 4.0, 4.6):
        dallar.append([(th0, 0.18), (th0 + 0.3, 0.7), (th0 - 0.1, 1.1), (th0 + 0.25, 1.58)])
    for d in dallar:
        cz(d, 0.030, asma, [1.2, 1.0, 0.6])
        for a, b in zip(d[:-1], d[1:]):
            for k in range(2):
                u = r.random(); th = lerp_(a[0], b[0], u) + r.choice((-1, 1)) * r.uniform(0.08, 0.17); z = lerp_(a[1], b[1], u) + r.uniform(-0.10, 0.10)
                z = min(max(z, 0.22), 1.58)
                if abs(th) < 0.16 and 0.85 < z < 1.55:
                    continue
                if r.random() < 0.72:  # yaprak (üç dilimli)
                    s = r.uniform(0.75, 1.15)
                    for dth, dz, ss in ((0, 0.03, 1.0), (-0.055, -0.015, 0.8), (0.055, -0.015, 0.8)):
                        yuv(asma, th + dth * s, z + dz * s, 0.052 * s * ss, 0.018, 0.058 * s * ss, 0.022)
                else:                  # üzüm salkımı
                    for satir, n in enumerate((3, 2, 1)):
                        for i in range(n):
                            yuv(asma, th + (i - (n - 1) / 2) * 0.052, z - satir * 0.042, 0.027, 0.027, 0.027, 0.035)
    return kok


def kadeh_render(ad, mats_, isiklar, ufuk, tepe, guc):
    M = kur(40, ufuk=ufuk, tepe=tepe, guc=guc, yer=(0.02, 0.015, 0.012))
    cam, figur, asma = mats_()
    altin = mat('yaldiz', (0.70, 0.46, 0.17), rough=0.30, metal=1.0, mottle=0.22, mottle_scale=9, bump=[(40, 0.2, 0.004)])
    altin2 = mat('yaldiz2', (0.85, 0.58, 0.22), rough=0.25, metal=1.0, mottle=0.15, mottle_scale=9)
    kadeh(cam, figur, asma, altin, altin2)
    camera((0, -9.0, 2.35), (0, 0, 0.64), lens=124)
    for loc, hedef, g, renk, boyut in isiklar:
        alan(loc, hedef, g, renk, boyut)
    render(ad, 1200, 1600, depth=False)


@sahne
def kadeh_y():
    def m():
        return (mat('yesil', (0.135, 0.255, 0.045), rough=0.16, spec=0.55, mottle=0.30, mottle_scale=2.6, bump=[(12, 0.25, 0.01)]),
                mat('yesilf', (0.235, 0.350, 0.075), rough=0.22, spec=0.5, mottle=0.22, mottle_scale=4),
                mat('yesila', (0.075, 0.165, 0.030), rough=0.24, spec=0.5, mottle=0.2, mottle_scale=5))
    kadeh_render('kadeh_y', m, [((-3.0, -4.0, 3.2), (0, 0, 0.8), 230, (1.0, 0.96, 0.86), 2.0), ((3.5, -2.0, 1.0), (0, 0, 0.6), 80, (0.75, 0.86, 1.0), 2.5),
                                 ((2.0, 2.5, 2.8), (0, 0, 1.2), 200, (0.85, 0.95, 1.0), 1.0)], (0.20, 0.22, 0.20), (0.10, 0.12, 0.14), 1.0)


@sahne
def kadeh_k():
    def m():
        return (cam_isik('yakut', (1.0, 0.085, 0.012), (0.34, 0.004, 0.004), 1.25),
                cam_isik('mor', (0.36, 0.004, 0.075), (0.11, 0.0, 0.035), 1.0, 0.45, 0.12),
                cam_isik('koyu', (0.55, 0.018, 0.006), (0.16, 0.002, 0.002), 1.0, 0.3, 0.12))
    kadeh_render('kadeh_k', m, [((-3.0, -4.0, 3.2), (0, 0, 0.8), 45, (1.0, 0.90, 0.80), 1.2), ((3.0, 1.5, 2.0), (0, 0, 0.8), 180, (1.0, 0.55, 0.25), 1.0),
                                 ((-2.6, 2.0, 1.2), (0, 0, 0.6), 120, (1.0, 0.30, 0.12), 1.0)], (0.035, 0.012, 0.008), (0.015, 0.008, 0.008), 1.0)


# ================= Roma revağı =================
def sutun(mm, x, y, h=5.0, r=0.36):
    silindir(mm, (x, y, h / 2), r, h, r2=r * 0.86, seg=36, bevel=0.01)
    for i in range(18):
        a = i / 18 * 2 * PI
        if math.sin(a) < 0.35:
            boru(mm, [(x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, 0.3), (x + math.cos(a) * r * 0.87, y + math.sin(a) * r * 0.87, h - 0.25)], 0.028)
    for z, s in ((0.08, 1.45), (0.24, 1.25)):
        silindir(mm, (x, y, z), r * s, 0.16, seg=36, bevel=0.03)
    silindir(mm, (x, y, h + 0.10), r * 1.15, 0.20, r2=r * 1.35, seg=36)
    kutu(mm, (x, y, h + 0.30), (r * 2.9, r * 2.9, 0.20), 0.03)


@sahne
def roma():
    M = kur(24, ufuk=(0.85, 0.45, 0.20), tepe=(0.18, 0.20, 0.40), guc=0.8, yer=(0.12, 0.07, 0.04))
    mm = mat('mermer', (0.60, 0.50, 0.37), rough=0.55, mottle=0.22, mottle_scale=1.8, bump=[(3, 0.3, 0.05)])
    koyu = mat('mermerk', (0.20, 0.07, 0.045), rough=0.35, mottle=0.45, mottle_scale=3.0, spec=0.4)
    for x in range(-8, 9):
        for y in range(-3, 14):
            kutu(mm if (x + y) % 2 else koyu, (x * 0.95, y * 0.95, -0.05), (0.945, 0.945, 0.1), 0.008)
    for y in (6.0, 9.0, 12.0):
        for sx in (-2.7, 2.7):
            sutun(mm, sx, y)
    for x in (-5.4, -2.7, 0, 2.7, 5.4):
        sutun(mm, x, 15.5)
    kutu(mm, (0, 15.5, 5.75), (13.0, 1.1, 0.7), 0.04)
    for sx in (-2.7, 2.7):
        kutu(mm, (sx, 9.0, 5.65), (1.0, 7.2, 0.6), 0.04)
    # mermer masa (kadeh için)
    silindir(mm, (0, 2.2, 0.12), 0.75, 0.24, bevel=0.04)
    silindir(mm, (0, 2.2, 0.65), 0.22, 0.90, r2=0.30, seg=28, bevel=0.01)
    silindir(koyu, (0, 2.2, 1.17), 0.92, 0.14, bevel=0.035)
    kizil = mat('perde', (0.20, 0.022, 0.018), rough=0.95, mottle=0.2, mottle_scale=3, bump=[(60, 0.4, 0.01)])
    for sx in (-1, 1):
        for i in range(7):
            x = sx * (2.35 + i * 0.22)
            boru(kizil, [(x, 6.6 + 0.12 * (i % 2), 5.5), (x + sx * 0.10 * math.sin(i), 6.6, 3.0), (x + sx * 0.35, 6.55 + 0.12 * (i % 2), 0.1)], 0.15, radii=[1.0, 0.75 if i < 3 else 1.0, 1.1])
    camera((0, -4.6, 2.45), (0, 4.0, 1.95), lens=42)
    sun((-0.70, -0.20, 0.45), 3.4, (1.0, 0.70, 0.42), 1.5)
    alan((2.5, -1.0, 4.0), (0, 2.2, 1.2), 130, (0.80, 0.86, 1.0), 2.0)
    render('roma', W_, H_, depth=True)


# ================= müze vitrini =================
@sahne
def salon():
    M = kur(28, ufuk=(0.016, 0.018, 0.028), tepe=(0.006, 0.008, 0.016), guc=1.0, yer=(0.012, 0.010, 0.010))
    parke = mat('parke', (0.10, 0.055, 0.028), rough=0.28, mottle=0.35, mottle_scale=2.5, spec=0.4)
    for x in range(-14, 15):
        kutu(parke, (x * 0.42, 5, -0.05), (0.41, 22, 0.1), 0.006)
    duvar = mat('duvar', (0.035, 0.048, 0.070), rough=0.9, mottle=0.12, mottle_scale=1.0)
    kutu(duvar, (0, 7.5, 3.5), (16, 0.3, 7.2), 0.01)
    cerceve = mat('cerceve', (0.42, 0.28, 0.09), rough=0.35, metal=1.0)
    for x in (-3.0, 0, 3.0):
        for z0, z1 in ((0.9, 5.4),):
            boru(cerceve, [(x - 1.05, 7.32, z0), (x + 1.05, 7.32, z0), (x + 1.05, 7.32, z1), (x - 1.05, 7.32, z1)], 0.035, kapali=True)
        alan((x, 6.0, 6.4), (x, 7.4, 3.0), 45, (1.0, 0.82, 0.55), 0.3)
    kaide = mat('kaide', (0.030, 0.030, 0.034), rough=0.45, spec=0.4)
    kutu(kaide, (0, 1.6, 0.60), (1.25, 1.25, 1.20), 0.025)
    kutu(M['altin2'], (0, 1.6, 1.215), (1.32, 1.32, 0.035), 0.008)
    kutu(mat('levha', (0.55, 0.42, 0.18), rough=0.3, metal=1.0), (0, 0.968, 0.82), (0.52, 0.015, 0.20), 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            boru(M['demir'], [(sx * 0.62, 1.6 + sy * 0.62, 1.22), (sx * 0.62, 1.6 + sy * 0.62, 3.05)], 0.007)
    boru(M['demir'], [(-0.62, 0.98, 3.05), (0.62, 0.98, 3.05), (0.62, 2.22, 3.05), (-0.62, 2.22, 3.05)], 0.007, kapali=True)
    alan((0, 1.0, 4.6), (0, 1.6, 1.2), 120, (1.0, 0.93, 0.80), 0.5)
    alan((-2.8, -1.5, 2.8), (0, 1.6, 1.0), 45, (0.60, 0.72, 1.0), 2.0)
    camera((0, -4.8, 2.55), (0, 1.6, 1.62), lens=48)
    render('salon', W_, H_, depth=True)


# ================= British Museum cephesi =================
@sahne
def muze():
    M = kur(24, ufuk=(0.55, 0.62, 0.72), tepe=(0.22, 0.32, 0.55), guc=0.85, yer=(0.12, 0.11, 0.10))
    tas_ = mat('portland', (0.55, 0.50, 0.40), rough=0.85, mottle=0.20, mottle_scale=1.2, bump=[(6, 0.3, 0.04)])
    golge = mat('ic', (0.13, 0.11, 0.085), rough=0.95)
    for i in range(8):
        x = -5.25 + i * 1.5
        sutun(tas_, x, 12.0, 5.2, 0.34)
        for sx in (-1, 1):
            halka(tas_, (x + sx * 0.34, 11.72, 5.32), 0.12, 0.045, rot=(PI / 2, 0, 0), seg=28)
    kutu(golge, (0, 13.9, 3.2), (12.4, 0.4, 6.4), 0.02)
    for x in (-3.0, 0, 3.0):
        kutu(mat('kapi', (0.02, 0.016, 0.012), rough=0.6), (x, 13.66, 1.55), (1.15, 0.1, 3.1), 0.02)
    kutu(tas_, (0, 12.4, 5.98), (11.9, 2.0, 0.45), 0.03)
    kutu(tas_, (0, 12.3, 6.45), (12.3, 2.2, 0.50), 0.05)
    for i in range(60):
        kutu(tas_, (-5.9 + i * 0.2, 11.22, 6.25), (0.11, 0.12, 0.16), 0.01)
    levha(tas_, [(-6.2, 6.70), (6.2, 6.70), (0, 9.0)], 11.5, 13.0, 0.04)
    levha(golge, [(-5.0, 6.92), (5.0, 6.92), (0, 8.62)], 11.46, 11.52, 0.0)
    r = random.Random(3)
    for i in range(15):
        x = -3.9 + i * 0.56
        h = 1.35 - abs(x) * 0.25
        silindir(tas_, (x, 11.40, 6.94 + h * 0.38), 0.13, h * 0.75, r2=0.08, seg=12)
        kure(tas_, (x + r.uniform(-.04, .04), 11.38, 6.94 + h * 0.86), 0.11, 2)
    for sx in (-1, 1):
        kutu(tas_, (sx * 8.3, 13.2, 3.5), (4.0, 2.0, 7.0), 0.05)
        for k in range(3):
            for j in range(2):
                kutu(golge, (sx * 8.3 - 0.9 + j * 1.8, 12.18, 1.6 + k * 2.0), (0.8, 0.05, 1.2), 0.01)
    for k in range(6):
        kutu(tas_, (0, 11.0 - k * 0.42, -0.10 - k * 0.20), (13.0 + k * 0.2, 0.5, 0.22), 0.02)
    ground(0, 0, 80, 80, lambda X, Y: np.zeros_like(X) - 1.32, mat('avlu', (0.16, 0.15, 0.13), rough=0.6, mottle=0.3, mottle_scale=0.8, spec=0.4), 1.0)
    demir = mat('parmaklik', (0.015, 0.015, 0.018), rough=0.4, metal=1.0)
    for i in range(-26, 27):
        x = i * 0.22
        if abs(x) < 1.0:
            continue
        boru(demir, [(x, 3.0, -1.32), (x, 3.0, -0.35)], 0.016)
        kure(M['altin2'], (x, 3.0, -0.31), 0.035, 2)
    for sx in (-1, 1):
        boru(demir, [(sx * 1.05, 3.0, -0.5), (sx * 5.8, 3.0, -0.5)], 0.022)
        boru(demir, [(sx * 2.6, 6.0, -1.3), (sx * 2.6, 6.0, 1.3)], 0.05)
        kure(emit('fener%d' % sx, (1.0, 0.72, 0.35), 7.0), (sx * 2.6, 6.0, 1.48), 0.17, 3)
    camera((0, -7.0, 1.3), (0, 12.0, 4.1), lens=44)
    sun((-0.45, -0.60, 0.55), 2.8, (1.0, 0.90, 0.76), 3)
    render('muze', W_, H_, depth=True)


# ================= laboratuvar =================
@sahne
def lab():
    M = kur(28, ufuk=(0.05, 0.09, 0.13), tepe=(0.015, 0.025, 0.05), guc=1.0, yer=(0.02, 0.022, 0.028))
    masa = mat('masa', (0.09, 0.10, 0.11), rough=0.3, spec=0.45, mottle=0.2, mottle_scale=3)
    kutu(masa, (0, 1.5, 0.90), (7.0, 3.2, 0.14), 0.02)
    govde = mat('govde', (0.62, 0.60, 0.53), rough=0.35, spec=0.4)
    siyah = M['siyah']; cel = M['demir']
    # mikroskop
    kutu(govde, (0.15, 1.25, 1.06), (0.85, 1.0, 0.18), 0.07)
    boru(govde, [(0.15, 1.62, 1.10), (0.15, 1.75, 1.75), (0.15, 1.55, 2.30), (0.15, 1.20, 2.45)], 0.14)
    silindir(govde, (0.15, 1.12, 2.45), 0.17, 0.42, rot=(0.35, 0, 0), bevel=0.02)
    silindir(siyah, (0.15, 0.99, 2.78), 0.10, 0.34, rot=(0.35, 0, 0), bevel=0.02)
    silindir(cel, (0.15, 0.93, 2.96), 0.125, 0.07, rot=(0.35, 0, 0))
    silindir(cel, (0.15, 1.19, 2.18), 0.15, 0.09, rot=(0.35, 0, 0))
    for sx, L_ in ((-0.09, 0.30), (0.03, 0.40), (0.11, 0.24)):
        silindir(cel, (0.15 + sx, 1.19 + sx * 0.3, 2.14 - L_ / 2), 0.045, L_, r2=0.06, rot=(0.12, -sx, 0))
    kutu(siyah, (0.15, 1.12, 1.66), (0.72, 0.66, 0.07), 0.01)
    kutu(M['kristal'], (0.15, 1.10, 1.71), (0.46, 0.20, 0.015), 0.004)
    kure(emit('isik', (0.75, 0.9, 1.0), 9.0), (0.15, 1.12, 1.19), (0.13, 0.13, 0.03), 3)
    for sx in (-1, 1):
        silindir(cel, (0.15 + sx * 0.20, 1.70, 1.55), 0.13, 0.09, rot=(0, PI / 2, 0), bevel=0.02)
    # cam kaplar
    r = random.Random(7)

    def sivi(ad, renk):
        return emit(ad, renk, 0.9)
    for x, y, R, h, renk in ((-1.55, 2.0, 0.36, 0.45, (0.9, 0.08, 0.02)), (-2.25, 1.3, 0.26, 0.30, (0.10, 0.55, 0.08)), (1.75, 2.1, 0.30, 0.55, (0.95, 0.55, 0.05))):
        lathe(M['kristal'], [(0.01, 0.0), (R, 0.02), (R * 1.02, 0.12), (R * 0.36, h), (R * 0.30, h + 0.42), (R * 0.36, h + 0.45)], 48, loc=(x, y, 0.97))
        lathe(sivi('s%d' % int(x * 10), renk), [(0.01, 0.03), (R * 0.9, 0.05), (R * 0.9, 0.12), (R * 0.62, h * 0.55), (0.01, h * 0.55)], 40, loc=(x, y, 0.97))
    for i in range(6):
        x = 1.35 + i * 0.20
        silindir(M['kristal'], (x, 1.05, 1.33), 0.065, 0.60, seg=20)
        silindir(sivi('t%d' % i, (r.uniform(.2, 1), r.uniform(.1, .7), r.uniform(.05, .9))), (x, 1.05, 1.18 + 0.03 * (i % 3)), 0.048, 0.28, seg=16)
    kutu(M['ahsap'], (1.85, 1.05, 1.10), (1.35, 0.30, 0.08), 0.01)
    # raflar
    for z in (2.3, 3.4, 4.5):
        kutu(M['ahsap'], (0, 4.2, z), (7.5, 0.5, 0.07), 0.01)
        for i in range(-12, 13):
            if r.random() < 0.3:
                continue
            h = r.uniform(0.3, 0.7); R = r.uniform(0.07, 0.12)
            silindir(mat('s%d_%d' % (int(z * 10), i + 12), (r.uniform(.03, .35), r.uniform(.05, .30), r.uniform(.06, .40)), rough=0.15, spec=0.5), (i * 0.29, 4.2, z + h / 2 + 0.04), R, h, seg=18, bevel=0.03)
    camera((0.0, -4.0, 3.0), (0.05, 1.6, 1.95), lens=52)
    alan((-2.5, -0.5, 3.8), (0, 1.3, 1.6), 130, (0.60, 0.80, 1.0), 1.5)
    alan((2.6, 0.8, 3.0), (0.3, 1.3, 1.7), 90, (1.0, 0.72, 0.42), 1.0)
    alan((0, 3.4, 5.4), (0, 4.4, 3.0), 60, (0.55, 0.75, 1.0), 2.0)
    render('lab', W_, H_, depth=True)


# ================= tuz kristalleri =================
@sahne
def tuz():
    M = kur(36, ufuk=(0.10, 0.13, 0.20), tepe=(0.04, 0.05, 0.10), guc=1.2, yer=(0.02, 0.02, 0.03))
    z = mat('yuzey', (0.012, 0.014, 0.022), rough=0.35, spec=0.4, bump=[(25, 0.3, 0.01)])
    ground(0, 0, 40, 60, lambda X, Y: np.zeros_like(X), z, 1.0)
    t = mat('tuzk', (0.86, 0.89, 0.95), rough=0.12, spec=0.6, mottle=0.10, mottle_scale=3, bump=[(9, 0.35, 0.03)])
    b = bsdf(t); b.inputs['Transmission Weight'].default_value = 0.72; b.inputs['IOR'].default_value = 1.54
    b.inputs['Emission Color'].default_value = (0.5, 0.6, 0.8, 1); b.inputs['Emission Strength'].default_value = 0.06
    kutu(t, (0.0, 0.0, 0.80), (1.60, 1.60, 1.60), 0.09, rot=(0, 0, 0.62), jitter=0.015, seed=3)
    r = random.Random(2)
    for i in range(46):
        a = r.uniform(0, 2 * PI); d = r.uniform(1.6, 6.5); s = r.uniform(0.08, 0.34)
        x, y = math.cos(a) * d, math.sin(a) * d * 1.3 + 0.6
        if y < -1.6:
            continue
        kutu(t, (x, y, s / 2), (s, s, s), s * 0.07, rot=(0, 0, r.uniform(0, 3)), jitter=0.004, seed=i)
    camera((0, -7.6, 4.6), (0, 0, 0.75), lens=62)
    alan((-3.0, 1.5, 3.5), (0, 0, 0.8), 320, (0.75, 0.85, 1.0), 1.5)
    alan((3.0, -1.0, 2.0), (0, 0, 0.8), 90, (1.0, 0.75, 0.45), 1.0)
    alan((0, -3.0, 5.0), (0, 0, 0), 70, (1.0, 0.97, 0.92), 2.0)
    render('tuz', W_, H_, depth=True)


# ================= cam ocağı =================
@sahne
def ocak():
    M = kur(28, ufuk=(0.035, 0.016, 0.008), tepe=(0.012, 0.008, 0.008), guc=1.0, yer=(0.03, 0.016, 0.008))
    tugla = mat('tugla', (0.30, 0.10, 0.045), rough=0.92, var=0.22, mottle=0.3, mottle_scale=3, bump=[(9, 0.6, 0.03)])
    harc = mat('harc', (0.07, 0.05, 0.035), rough=1.0)
    r = random.Random(8)
    # kubbeli fırın
    for k in range(13):
        z = 0.14 + k * 0.235
        R = 1.75 * math.cos(min(k / 13.6, 1) * PI / 2 * 0.97)
        n = max(int(2 * PI * R / 0.42), 4)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * 2 * PI
            x, y = 0.95 + math.cos(a) * R, 3.6 + math.sin(a) * R
            if abs(x - 0.55) < 0.50 and y < 2.6 and 0.75 < z < 1.75:
                continue
            kutu(tugla, (x, y, z), (0.40, 0.30, 0.22), 0.035, rot=(0, 0, a + PI / 2), jitter=0.012, seed=k * 100 + i)
    silindir(harc, (0.95, 3.6, 0.5), 1.55, 1.0, seg=40)
    kure(emit('kor', (1.0, 0.30, 0.04), 13.0), (0.58, 2.55, 1.20), (0.42, 0.25, 0.36), 3)
    halka(tugla, (0.55, 1.98, 1.22), 0.56, 0.09, rot=(PI / 2, 0, 0), seg=40)
    point((0.55, 1.75, 1.25), 140, (1.0, 0.45, 0.12), 0.25)
    # usta: üfleme borusu ve kızgın cam
    ten = M['ten']
    ust = mat('tunik', (0.42, 0.30, 0.17), rough=0.95, mottle=0.2, mottle_scale=6)
    alt = mat('kusak', (0.20, 0.07, 0.03), rough=0.95)
    k = kisi(M, (-1.25, 1.6, 0.0), PI / 2 - 0.15, dict(ten=ten, ust=ust, alt=alt), s=1.38)
    b = k['bas']
    cel = M['demir']
    agiz = (b.x + 0.20, b.y - 0.02, b.z - 0.07)
    uc = (0.45, 1.25, 1.35)
    boru(cel, [agiz, uc], 0.028)
    kure(emit('cam', (1.0, 0.42, 0.06), 7.0), (uc[0] + 0.10, uc[1] - 0.02, uc[2] - 0.07), (0.20, 0.19, 0.23), 4)
    point((uc[0] + 0.15, uc[1] - 0.4, uc[2]), 45, (1.0, 0.55, 0.18), 0.1)
    # masa, kaplar, zemin, duvar
    kutu(M['ahsap'], (-1.9, 3.3, 0.82), (1.6, 0.8, 0.10), 0.02)
    for sx in (-0.7, 0.7):
        kutu(M['ahsap'], (-1.9 + sx, 3.3, 0.40), (0.10, 0.6, 0.80), 0.01)
    for i, (renk, x) in enumerate((((0.05, 0.25, 0.10), -2.4), ((0.30, 0.10, 0.02), -1.9), ((0.04, 0.12, 0.28), -1.42))):
        g = mat('kap%d' % i, renk, rough=0.08, spec=0.6)
        lathe(g, [(0.01, 0), (0.12, 0.01), (0.20, 0.14), (0.16, 0.28), (0.07, 0.36), (0.07, 0.46), (0.11, 0.50)], 40, loc=(x, 3.2, 0.87))
    duvar = mat('dv', (0.16, 0.085, 0.045), rough=0.95, var=0.18, mottle=0.3, mottle_scale=1.5, bump=[(6, 0.6, 0.05)])
    for k_ in range(12):
        for i in range(-7, 8):
            kutu(duvar, (i * 0.74 + (k_ % 2) * 0.37, 6.3, 0.22 + k_ * 0.45), (0.72, 0.3, 0.43), 0.05, jitter=0.02, seed=k_ * 31 + i)
    ground(0, 3, 24, 60, lambda X, Y: np.zeros_like(X), M['toprak'], 1.2)
    camera((-0.2, -5.6, 2.55), (-0.10, 2.0, 1.55), lens=45)
    alan((-3.0, -1.0, 3.8), (-0.5, 2.0, 1.4), 70, (0.55, 0.68, 1.0), 2.0)
    alan((2.6, -0.5, 2.6), (-0.6, 1.8, 1.6), 55, (1.0, 0.62, 0.30), 1.0)
    render('ocak', W_, H_, depth=True)


for ad in sys.argv[1:]:
    SAHNE[ad]()

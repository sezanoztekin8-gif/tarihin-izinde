# 16.12 Antikythera düzeneği plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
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


def sahne(f):
    SAHNE[f.__name__] = f
    return f


def kur(samples=30, ufuk=(0.05, 0.03, 0.02), tepe=(0.015, 0.012, 0.016), guc=1.0, yer=(0.04, 0.025, 0.015)):
    reset(samples=samples, look='AgX - Medium High Contrast')
    world_grad(ufuk, tepe, guc, yer)
    return malzeme()


def tunc(ad='tunc', renk=(0.62, 0.36, 0.14), rough=0.34, mottle=0.22):
    return mat(ad, renk, rough=rough, metal=1.0, mottle=mottle, mottle_scale=5, bump=[(35, 0.3, 0.008)])


def cark(material, R, n, ic, kalin, y=0.0, dis=None, parent=None):
    """XZ düzleminde dişli halka: R dış yarıçap, n diş, ic iç yarıçap"""
    dis = dis or R * 0.085
    bm = bmesh.new()
    N = n * 4
    dos = []
    for i in range(N):
        a = i / N * 2 * PI
        r = (R - dis, R - dis * 0.35, R, R - dis * 0.35)[i % 4]
        c, s = math.cos(a), math.sin(a)
        dos.append([bm.verts.new((c * r, y - kalin / 2, s * r)), bm.verts.new((c * ic, y - kalin / 2, s * ic)),
                    bm.verts.new((c * r, y + kalin / 2, s * r)), bm.verts.new((c * ic, y + kalin / 2, s * ic))])
    for i in range(N):
        a, b = dos[i], dos[(i + 1) % N]
        bm.faces.new((a[0], b[0], b[1], a[1])); bm.faces.new((a[2], a[3], b[3], b[2]))
        bm.faces.new((a[0], a[2], b[2], b[0])); bm.faces.new((a[1], b[1], b[3], a[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = yeni('cark', bm, material, False, parent)
    md = o.modifiers.new('b', 'BEVEL'); md.width = kalin * 0.12; md.segments = 2; md.limit_method = 'ANGLE'
    return o


def disli(mm, koyu, R=1.0, n=48, kol=4):
    """kollu tunç dişli (merkez 0, yüz -Y)"""
    cark(mm, R, n, R * 0.76, 0.14)
    halka(mm, (0, -0.075, 0), R * 0.80, R * 0.018, rot=(PI / 2, 0, 0))
    for k in range(kol):
        a = k / kol * 2 * PI + PI / kol
        kutu(mm, (math.cos(a) * R * 0.46, 0, math.sin(a) * R * 0.46), (R * 0.68, 0.11, R * 0.13), 0.012, rot=(0, -a, 0))
    silindir(mm, (0, 0, 0), R * 0.20, 0.18, rot=(PI / 2, 0, 0), bevel=0.02)
    silindir(koyu, (0, -0.10, 0), R * 0.075, 0.06, rot=(PI / 2, 0, 0), bevel=0.01)
    kutu(koyu, (0, -0.14, 0), (R * 0.075, 0.03, R * 0.075), 0.004, rot=(0, PI / 4, 0))


def sprite_kam(M, R=1.0):
    camera((0, -R * 2.2 * 120 / 36, 0), (0, 0, 0), lens=120)
    alan((-3.5, -4.0, 3.5), (0, 0, 0), 260, (1.0, 0.86, 0.62), 2.0)
    alan((4.0, -3.0, -1.0), (0, 0, 0), 90, (0.55, 0.72, 1.0), 1.5)
    alan((0.0, -5.0, 0.0), (0, 0, 0), 60, (1.0, 0.95, 0.85), 4.0)


@sahne
def disli_a():
    M = kur(40, guc=1.2)
    disli(tunc(), mat('koyu', (0.07, 0.04, 0.02), rough=0.5, metal=1.0), 1.0, 60, 4)
    sprite_kam(M)
    render('disli_a', 900, 900, depth=False)


@sahne
def disli_b():
    M = kur(40, guc=1.2)
    disli(tunc('tb', (0.55, 0.30, 0.11)), mat('koyu', (0.07, 0.04, 0.02), rough=0.5, metal=1.0), 1.0, 40, 3)
    sprite_kam(M)
    render('disli_b', 700, 700, depth=False)


@sahne
def disli_c():
    M = kur(40, guc=1.2)
    disli(tunc('tc', (0.70, 0.45, 0.18)), mat('koyu', (0.07, 0.04, 0.02), rough=0.5, metal=1.0), 1.0, 30, 5)
    sprite_kam(M)
    render('disli_c', 600, 600, depth=False)


# ---------- paslanmış kütle ----------
def topak(material, loc, olcek, seed, sub=6, sert=0.32):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    ofs = Vector((seed * 3.1, seed * 1.7, seed * 0.9))
    for v in bm.verts:
        p = v.co.copy()
        k = 1 + sert * noise.fractal(p * 1.3 + ofs, 0.8, 2.0, 4) + 0.06 * noise.noise(p * 9 + ofs)
        v.co = p * k
    o = yeni('topak', bm, material, False)
    o.location = loc; o.scale = olcek
    return o


def kutle_malzeme():
    return (mat('pas', (0.055, 0.13, 0.085), rough=0.82, metal=0.35, mottle=0.75, mottle_scale=2.6, bump=[(5, 0.8, 0.09), (22, 0.6, 0.02)]),
            mat('pas2', (0.20, 0.10, 0.04), rough=0.8, metal=0.4, mottle=0.6, mottle_scale=3.5, bump=[(7, 0.7, 0.05), (30, 0.5, 0.012)]),
            mat('pastunc', (0.20, 0.23, 0.11), rough=0.55, metal=0.8, mottle=0.6, mottle_scale=6, bump=[(30, 0.5, 0.01)]))


def kutle_kur():
    pas, pas2, pt = kutle_malzeme()
    topak(pas, (0, 0.15, 0), (1.05, 0.55, 0.92), 3)
    topak(pas2, (-0.55, 0.0, -0.45), (0.50, 0.38, 0.42), 7)
    topak(pas, (0.62, 0.05, 0.42), (0.42, 0.34, 0.40), 11)
    # kütleye gömülü dişli parçaları
    for (x, z, R, n, y, mm) in ((-0.12, 0.10, 0.66, 44, -0.50, pt), (0.45, -0.38, 0.36, 28, -0.53, pt), (-0.48, 0.55, 0.24, 20, -0.40, pt)):
        cerceve = bos_ob('g', (x, y, z), (0, 0, 0))
        cark(mm, R, n, R * 0.72, 0.07, parent=cerceve)
        for k in range(4):
            a = k / 4 * 2 * PI + 0.5
            kutu(mm, (math.cos(a) * R * 0.38, 0, math.sin(a) * R * 0.38), (R * 0.70, 0.05, R * 0.10), 0.008, rot=(0, -a, 0), parent=cerceve)
        silindir(mm, (0, -0.02, 0), R * 0.14, 0.09, rot=(PI / 2, 0, 0), parent=cerceve)
    topak(pas, (0.20, -0.42, 0.62), (0.34, 0.20, 0.22), 5, 5)
    topak(pas2, (-0.62, -0.40, -0.05), (0.22, 0.18, 0.30), 9, 5)
    topak(pas, (0.05, -0.45, -0.62), (0.42, 0.20, 0.20), 13, 5)


@sahne
def kutle():
    M = kur(40, ufuk=(0.02, 0.07, 0.09), tepe=(0.04, 0.14, 0.18), guc=1.0)
    kutle_kur()
    camera((0, -9.0, 0.0), (0, 0, 0), lens=120)
    alan((-3.0, -4.0, 3.6), (0, 0, 0), 300, (0.80, 0.93, 1.0), 1.6)
    alan((4.0, -2.0, 0.5), (0, 0, 0), 120, (1.0, 0.62, 0.28), 1.0)
    alan((0.0, -4.0, -3.0), (0, 0, 0), 40, (0.2, 0.7, 0.8), 2.0)
    render('kutle', 1000, 1000, depth=False)


# ---------- deniz dibi ----------
@sahne
def deniz():
    M = kur(28, ufuk=(0.010, 0.085, 0.12), tepe=(0.03, 0.20, 0.27), guc=0.9, yer=(0.008, 0.03, 0.035))
    kum = mat('kum', (0.30, 0.22, 0.11), rough=0.96, mottle=0.3, mottle_scale=1.1, bump=[(1.6, 0.7, 0.20), (14, 0.5, 0.03)])

    def yukseklik(X, Y):
        return 0.45 * (fbm(X * 0.35, Y * 0.35, 4, 2) - 0.5) + 0.05 * np.sin(Y * 5.0 + 3 * fbm(X * 0.6, Y * 0.6, 3, 5))
    ground(0, 8, 60, 260, yukseklik, kum, 1.6)
    tahta = mat('batik', (0.075, 0.050, 0.030), rough=0.9, mottle=0.5, mottle_scale=2.2, bump=[(6, 0.8, 0.05), (30, 0.5, 0.01)])
    r = random.Random(4)
    # gemi kaburgaları
    for i in range(7):
        y = 4.4 + i * 0.95
        for sx in (-1, 1):
            tepe = r.uniform(0.9, 2.3) if i > 1 else r.uniform(0.6, 1.3)
            pts = []
            for k in range(9):
                t = k / 8
                pts.append((sx * (1.1 + 1.9 * math.sin(t * 1.35)), y + r.uniform(-0.05, 0.05), -0.15 + tepe * t ** 1.5))
            boru(tahta, pts, 0.13, radii=[1.1 - 0.5 * k / 8 for k in range(9)])
    boru(tahta, [(0.2, 3.6, 0.05), (0.0, 7.0, 0.12), (-0.3, 11.5, 0.3)], 0.20)
    boru(tahta, [(-2.6, 5.5, 0.1), (0.4, 7.4, 0.55), (2.4, 8.6, 1.6)], 0.11)
    # amforalar
    kil = mat('amfora', (0.33, 0.13, 0.05), rough=0.85, mottle=0.45, mottle_scale=3.5, bump=[(20, 0.6, 0.012), (4, 0.4, 0.03)])

    def amfora(x, y, z, rx, ry, rz, s):
        k = bos_ob('am', (x, y, z), (rx, ry, rz), s)
        kure(kil, (0, 0, 0), (0.34, 0.34, 0.52), 4, parent=k)
        silindir(kil, (0, 0, -0.60), 0.055, 0.30, r2=0.16, parent=k)
        silindir(kil, (0, 0, 0.62), 0.11, 0.36, parent=k)
        halka(kil, (0, 0, 0.82), 0.14, 0.035, parent=k)
        for sx in (-1, 1):
            boru(kil, [(sx * 0.11, 0, 0.74), (sx * 0.28, 0, 0.66), (sx * 0.30, 0, 0.42), (sx * 0.25, 0, 0.30)], 0.040, parent=k)
    amfora(-1.45, 2.4, 0.22, 1.35, 0.1, -0.7, 0.95)
    amfora(-1.95, 3.5, 0.45, 0.35, 0.25, 0.3, 1.0)
    amfora(1.55, 3.1, 0.18, 1.55, -0.2, 0.9, 0.9)
    amfora(2.2, 4.8, 0.5, 0.15, -0.3, 0.2, 1.1)
    amfora(-2.4, 6.6, 0.4, 1.2, 0.3, 0.5, 0.9)
    amfora(0.9, 9.4, 0.4, 1.45, 0.2, -0.3, 1.0)
    tas = mat('yosunlu', (0.045, 0.075, 0.05), rough=0.95, mottle=0.5, mottle_scale=2.5, bump=[(5, 0.8, 0.10), (20, 0.5, 0.02)])
    for i in range(34):
        x = r.uniform(-6, 6); y = r.uniform(2.0, 15.0)
        if abs(x) < 1.3 and y < 5.5:
            continue
        s = r.uniform(0.12, 0.55) * (1.0 if abs(x) < 3 else 1.9)
        topak(tas, (x, y, 0.0), (s, s * r.uniform(0.7, 1.3), s * r.uniform(0.4, 0.8)), i + 20, 4)
    # yosunlar
    yosun = mat('yosun', (0.015, 0.11, 0.045), rough=0.8)
    for i in range(46):
        x = r.choice((-1, 1)) * r.uniform(2.0, 5.5); y = r.uniform(3.0, 13.0); h = r.uniform(0.5, 1.7); f = r.uniform(0, 6)
        boru(yosun, [(x + 0.16 * math.sin(f + k * 0.9) * k / 6, y, h * k / 6) for k in range(7)], 0.035, radii=[1.0 - 0.13 * k for k in range(7)])
    # ortadaki bulgu (küçük kütle) kurguda ayrıca konur: burada düz bir taş kaide
    topak(tas, (0, 3.15, -0.08), (0.85, 0.65, 0.20), 61, 5)
    camera((0, -2.6, 2.55), (0, 4.4, 0.55), lens=40)
    sun((-0.25, -0.35, 1.0), 2.6, (0.55, 0.85, 1.0), 6)
    alan((-2.5, 0.5, 3.6), (0, 3.2, 0.3), 120, (0.62, 0.90, 1.0), 1.2)
    point((0.3, 2.2, 1.3), 35, (1.0, 0.70, 0.35), 0.3)
    render('deniz', W_, H_, depth=True)


# ---------- sünger dalgıcı ----------
@sahne
def dalgic():
    M = kur(32, ufuk=(0.02, 0.09, 0.12), tepe=(0.06, 0.22, 0.28), guc=1.0)
    bez = mat('tulum', (0.20, 0.16, 0.09), rough=0.92, mottle=0.3, mottle_scale=5, bump=[(14, 0.8, 0.035), (60, 0.5, 0.006)])
    bakir = mat('bakir', (0.62, 0.26, 0.11), rough=0.30, metal=1.0, mottle=0.3, mottle_scale=7, bump=[(30, 0.25, 0.006)])
    pirinc = mat('pirinc', (0.72, 0.48, 0.16), rough=0.28, metal=1.0, mottle=0.2, mottle_scale=8)
    cam = mat('camk', (0.01, 0.02, 0.025), rough=0.05, spec=0.8)
    kursun = mat('kursun', (0.10, 0.11, 0.12), rough=0.45, metal=1.0, mottle=0.3, mottle_scale=6)
    V = Vector
    parcalar = []
    pelvis = V((0, 0, 1.02)); gogus = V((0, 0, 1.55))
    for sx in (-1, 1):
        kalca = V((sx * 0.15, 0, 1.0)); diz = V((sx * 0.23, -0.04 if sx < 0 else 0.04, 0.55)); ayak = V((sx * 0.28, 0, 0.14))
        parcalar += [(kalca, diz, 0.17, 0.13), (diz, ayak, 0.13, 0.095)]
        omuz = V((sx * 0.33, 0, 1.66))
        dirsek = V((sx * 0.62, -0.06, 1.34)); el = V((sx * 0.72, -0.30, 1.10))
        parcalar += [(omuz, dirsek, 0.13, 0.095), (dirsek, el, 0.095, 0.065)]
        kure(bez if False else M['ten'], (el.x + sx * 0.015, el.y - 0.03, el.z - 0.07), (0.065, 0.055, 0.085), 3)
        kutu(kursun, (sx * 0.29, -0.09, 0.07), (0.22, 0.42, 0.15), 0.05)
        halka(pirinc, (el.x, el.y + 0.01, el.z + 0.02), 0.075, 0.018, rot=(0.6, sx * 0.5, 0))
    parcalar += [(pelvis, gogus, 0.25, 0.31), (V((-0.22, 0, 1.64)), V((0.22, 0, 1.64)), 0.18, 0.18)]
    insan.body_obj(parcalar, bez, 0.018)
    # göğüslük + başlık
    silindir(bakir, (0, 0, 1.80), 0.40, 0.14, r2=0.27, bevel=0.03)
    for k in range(12):
        a = k / 12 * 2 * PI
        kure(pirinc, (math.cos(a) * 0.36, math.sin(a) * 0.36, 1.80), 0.030, 2)
    halka(pirinc, (0, 0, 1.89), 0.25, 0.035)
    kure(bakir, (0, 0, 2.17), 0.33, 5)
    for (x, y, z, r, rz) in ((0, -0.33, 2.17, 0.155, 0.0), (-0.30, -0.13, 2.19, 0.085, -1.2), (0.30, -0.13, 2.19, 0.085, 1.2)):
        k = bos_ob('lomboz', (x, y, z), (0, 0, rz))
        silindir(pirinc, (0, 0.02, 0), r * 1.1, 0.07, rot=(PI / 2, 0, 0), parent=k, bevel=0.012)
        silindir(cam, (0, -0.02, 0), r * 0.84, 0.03, rot=(PI / 2, 0, 0), parent=k)
        halka(pirinc, (0, -0.03, 0), r, r * 0.16, rot=(PI / 2, 0, 0), parent=k)
        if r > 0.1:
            for dx in (-0.05, 0.05):
                kutu(pirinc, (dx, -0.05, 0), (0.018, 0.02, r * 1.7), 0.004, parent=k)
    silindir(pirinc, (0, 0, 2.52), 0.07, 0.07, bevel=0.012)
    # hava hortumu, kemer
    boru(M['siyah'], [(0.10, 0.22, 2.42), (0.45, 0.40, 2.75), (0.95, 0.35, 2.80), (1.25, 0.3, 3.30), (1.35, 0.3, 4.2)], 0.045)
    halka(M['ahsap'], (0, 0, 1.08), 0.27, 0.05)
    for k in (-1, 0, 1):
        kutu(kursun, (k * 0.17, -0.27, 1.08), (0.13, 0.07, 0.16), 0.02)
    # elde ağ torba
    halat = M['halat']
    for k in range(7):
        a = k / 7 * 2 * PI
        boru(halat, [(0.74, -0.33, 1.02), (0.74 + 0.20 * math.cos(a), -0.33 + 0.14 * math.sin(a), 0.72), (0.74, -0.33, 0.48)], 0.008)
    kure(M['testi'], (0.74, -0.33, 0.66), (0.14, 0.11, 0.13), 3, smooth=False)
    camera((0, -11.0, 1.75), (0, 0, 1.68), lens=120)
    alan((-3.0, -3.5, 4.5), (0, 0, 1.6), 330, (0.70, 0.92, 1.0), 1.5)
    alan((3.5, -1.0, 2.0), (0, 0, 1.6), 170, (1.0, 0.66, 0.30), 0.8)
    alan((0.0, 3.0, 3.5), (0, 0, 1.8), 220, (0.45, 0.85, 1.0), 1.5)
    render('dalgic', 900, 1500, depth=False)


# ---------- ustanın atölyesi ----------
@sahne
def usta():
    M = kur(30, ufuk=(0.012, 0.008, 0.012), tepe=(0.006, 0.006, 0.012), guc=1.0)
    sivi = mat('siva', (0.23, 0.13, 0.07), rough=0.96, mottle=0.35, mottle_scale=1.2, bump=[(3, 0.6, 0.08), (30, 0.4, 0.01)])
    kutu(sivi, (0, 3.4, 2.5), (9, 0.3, 6.0), 0.02)
    kutu(mat('doseme', (0.09, 0.055, 0.03), rough=0.9, mottle=0.3, mottle_scale=2), (0, 0, -0.1), (9, 8, 0.2), 0.01)
    ah = M['ahsap']
    kutu(ah, (0.45, 0.6, 0.92), (2.1, 1.1, 0.09), 0.02)
    for dx in (-0.9, 0.9):
        for dy in (-0.42, 0.42):
            kutu(ah, (0.45 + dx, 0.6 + dy, 0.45), (0.11, 0.11, 0.90), 0.015)
    kutu(ah, (-0.97, 0.75, 0.55), (0.55, 0.55, 0.08), 0.02)
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2):
            kutu(ah, (-0.97 + dx, 0.75 + dy, 0.26), (0.07, 0.07, 0.52), 0.01)
    kisi(M, (-0.92, 0.75, 0.0), -0.10, dict(ten=M['ten'], ust=mat('kiton', (0.42, 0.33, 0.20), rough=0.95, mottle=0.2, mottle_scale=6, bump=[(25, 0.5, 0.02)]),
                                           alt=mat('kiton2', (0.16, 0.06, 0.035), rough=0.95)), poz='otur', s=1.12)
    kure(mat('sacsakal', (0.035, 0.025, 0.018), rough=0.85, bump=[(30, 0.8, 0.02)]), (-0.905, 0.75, 1.635), (0.137, 0.135, 0.105), 4)
    kure(mat('sakal', (0.05, 0.033, 0.022), rough=0.9, bump=[(40, 0.8, 0.02)]), (-0.775, 0.735, 1.49), (0.065, 0.085, 0.095), 4)
    tc = tunc('tu', (0.70, 0.43, 0.16))
    # masadaki dişliler
    for (x, y, R, n, yat) in ((0.05, 0.45, 0.34, 36, True), (0.62, 0.75, 0.22, 26, True), (0.95, 0.35, 0.15, 20, True)):
        k = bos_ob('c', (x, y, 0.995), (PI / 2, 0, 0.3))
        cark(tc, R, n, R * 0.74, 0.04, parent=k)
        for j in range(4):
            a = j / 4 * 2 * PI
            kutu(tc, (math.cos(a) * R * 0.4, 0, math.sin(a) * R * 0.4), (R * 0.7, 0.03, R * 0.1), 0.004, rot=(0, -a, 0), parent=k)
        silindir(tc, (0, 0, 0), R * 0.16, 0.08, rot=(PI / 2, 0, 0), parent=k)
    # duvara dayalı büyük çark
    k = bos_ob('buyuk', (0.90, 1.05, 1.52), (-0.12, 0, 0))
    cark(tc, 0.55, 54, 0.43, 0.06, parent=k)
    for j in range(4):
        a = j / 4 * 2 * PI + PI / 4
        kutu(tc, (math.cos(a) * 0.23, 0, math.sin(a) * 0.23), (0.42, 0.045, 0.06), 0.006, rot=(0, -a, 0), parent=k)
    silindir(tc, (0, 0, 0), 0.09, 0.10, rot=(PI / 2, 0, 0), parent=k)
    # kandil
    silindir(M['testi'], (-0.45, 0.35, 1.02), 0.13, 0.09, r2=0.09, bevel=0.02)
    silindir(emit('alev', (1.0, 0.55, 0.14), 18.0), (-0.45, 0.35, 1.15), 0.035, 0.15, r2=0.004).visible_shadow = False
    point((-0.45, 0.25, 1.35), 95, (1.0, 0.55, 0.18), 0.08)
    # parşömen ve raf
    par = mat('parsomen', (0.55, 0.42, 0.22), rough=0.9, mottle=0.2, mottle_scale=4)
    silindir(par, (1.28, 0.62, 1.03), 0.055, 0.55, rot=(PI / 2, 0, 0.7))
    kutu(par, (0.35, 0.20, 0.972), (0.55, 0.36, 0.006), 0.001, rot=(0, 0, -0.2))
    for z in (2.55, 3.35):
        kutu(ah, (-1.0, 3.1, z), (2.6, 0.45, 0.08), 0.015)
        r = random.Random(int(z * 10))
        x = -2.1
        while x < 0.1:
            s = r.uniform(0.7, 1.1)
            kure(M['testi'], (x, 3.05, z + 0.22 * s), (0.15 * s, 0.15 * s, 0.19 * s), 3)
            silindir(M['testi'], (x, 3.05, z + 0.45 * s), 0.06 * s, 0.11 * s)
            x += r.uniform(0.38, 0.6)
    camera((0.05, -5.6, 2.10), (0.0, 0.8, 1.55), lens=43)
    alan((-3.5, -2.5, 3.8), (-0.5, 0.8, 1.4), 90, (1.0, 0.70, 0.42), 1.2)
    alan((3.2, -0.5, 3.4), (0.4, 1.0, 1.4), 80, (0.40, 0.55, 1.0), 1.0)
    render('usta', W_, H_, depth=True)


for ad in sys.argv[1:]:
    SAHNE[ad]()

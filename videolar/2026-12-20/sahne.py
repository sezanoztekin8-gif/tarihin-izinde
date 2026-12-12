# 20.12 Piri Reis haritası plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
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


def lathe(material, profil, seg=72, loc=(0, 0, 0)):
    verts, faces = [], []
    for r, z in profil:
        verts += [(math.cos(i / seg * 2 * PI) * r, math.sin(i / seg * 2 * PI) * r, z) for i in range(seg)]
    for k in range(len(profil) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    return mesh_obj('lathe', verts, faces, material, True, loc)


# ================= çalışma masası =================
@sahne
def masa():
    M = kur(30, ufuk=(0.03, 0.018, 0.012), tepe=(0.012, 0.010, 0.014), guc=1.0)
    r = random.Random(3)
    ah = mat('masa', (0.085, 0.040, 0.018), rough=0.45, mottle=0.45, mottle_scale=3.5, bump=[(30, 0.35, 0.004), (3, 0.4, 0.02)], spec=0.35)
    for i in range(-8, 9):
        kutu(ah, (i * 0.62, 0, -0.08), (0.605, 14, 0.16), 0.012)
    piring = mat('piring', (0.62, 0.42, 0.14), rough=0.28, metal=1.0, mottle=0.2, mottle_scale=8)
    # mum ve şamdan
    for cx, cy, h in ((-1.95, 2.55, 0.95),):
        lathe(piring, [(0.02, 0.0), (0.36, 0.02), (0.38, 0.07), (0.12, 0.12), (0.08, 0.30), (0.18, 0.36), (0.19, 0.40), (0.02, 0.40)], 40, loc=(cx, cy, 0))
        silindir(mat('mum', (0.80, 0.68, 0.45), rough=0.6, mottle=0.1, mottle_scale=4), (cx, cy, 0.40 + h / 2), 0.11, h, seg=24, bevel=0.02)
        kure(emit('alev', (1.0, 0.50, 0.10), 28.0), (cx, cy, 0.40 + h + 0.14), (0.055, 0.055, 0.13), 3)
        point((cx, cy - 0.05, 0.40 + h + 0.22), 120, (1.0, 0.55, 0.20), 0.08)
    # pusula
    cx, cy = 1.85, -2.05
    silindir(piring, (cx, cy, 0.07), 0.52, 0.14, bevel=0.03)
    silindir(mat('kadran', (0.70, 0.62, 0.45), rough=0.5), (cx, cy, 0.145), 0.44, 0.012)
    halka(piring, (cx, cy, 0.17), 0.47, 0.035)
    for i in range(16):
        a = i / 16 * 2 * PI
        boru(M['siyah'], [(cx + math.cos(a) * 0.33, cy + math.sin(a) * 0.33, 0.158), (cx + math.cos(a) * (0.42 if i % 4 else 0.43), cy + math.sin(a) * 0.42, 0.158)], 0.007 if i % 4 else 0.014)
    levha_ = mesh_obj('ibre', [(cx, cy + 0.34, 0.19), (cx - 0.055, cy, 0.19), (cx + 0.055, cy, 0.19)], [(0, 1, 2)], M['kizil'])
    mesh_obj('ibre2', [(cx, cy - 0.34, 0.19), (cx + 0.055, cy, 0.19), (cx - 0.055, cy, 0.19)], [(0, 1, 2)], M['demir'])
    kure(piring, (cx, cy, 0.20), 0.04, 2)
    # mürekkep hokkası ve tüy kalem
    lathe(mat('hokka', (0.02, 0.05, 0.12), rough=0.15, spec=0.6), [(0.02, 0.0), (0.26, 0.02), (0.30, 0.18), (0.20, 0.34), (0.11, 0.38), (0.11, 0.46), (0.14, 0.48), (0.02, 0.45)], 32, loc=(2.0, 1.7, 0))
    tuy = mat('tuy', (0.75, 0.70, 0.58), rough=0.8)
    boru(tuy, [(2.0, 1.7, 0.45), (2.25, 2.1, 1.15), (2.42, 2.45, 1.75)], 0.014)
    for i in range(22):
        u = i / 22
        p = (2.0 + 0.42 * u + 0.02, 1.7 + 0.75 * u, 0.62 + 1.13 * u)
        g = 0.23 * math.sin(PI * min(u * 1.1 + 0.05, 1))
        for sx in (-1, 1):
            boru(tuy, [p, (p[0] + sx * g, p[1] + 0.08, p[2] + 0.12)], 0.016, radii=[1.0, 0.1])
    # rulolar ve kitaplar
    kagit = mat('kagit', (0.52, 0.38, 0.18), rough=0.9, mottle=0.35, mottle_scale=3, bump=[(20, 0.4, 0.008)])
    for x, y, a, L_ in ((-2.15, -1.3, 1.25, 1.7), (-2.45, -0.2, 1.45, 1.5), (0.4, 3.6, 0.12, 2.0)):
        silindir(kagit, (x, y, 0.17), 0.17, L_, rot=(PI / 2, 0, a - PI / 2), seg=28, bevel=0.03)
        halka(M['kizil'], (x, y, 0.17), 0.175, 0.022, rot=(PI / 2, 0, a - PI / 2))
    for i, (renk, h) in enumerate((((0.18, 0.03, 0.02), 0.20), ((0.03, 0.09, 0.07), 0.16), ((0.20, 0.10, 0.03), 0.14))):
        kutu(mat('kitap%d' % i, renk, rough=0.65, mottle=0.2, mottle_scale=5), (-1.0 + i * 0.05, 4.2, 0.10 + i * 0.18), (1.5 - i * 0.15, 0.95, h), 0.025, rot=(0, 0, 0.12 * i - 0.08))
    for i in range(14):
        silindir(piring, (r.uniform(1.6, 2.5), r.uniform(-0.8, 0.6), 0.02 + 0.001 * i), 0.13, 0.035, seg=24, bevel=0.008)
    camera((0.0, -7.6, 8.6), (0.0, 0.25, 0.0), lens=62)
    alan((-3.0, 0.5, 4.0), (0, 0, 0), 190, (1.0, 0.76, 0.46), 1.5)
    alan((3.5, -2.0, 4.0), (0, 0, 0), 60, (0.60, 0.72, 1.0), 2.5)
    render('masa', W_, H_, depth=True)


# ================= Osmanlı gemisi =================
def tekne(ahsap, ahsap2, altin, loc):
    n, m = 40, 14
    verts, faces = [], []
    for i in range(n + 1):
        u = i / n
        x = -3.6 + 7.2 * u
        gen = 0.95 * math.sin(PI * min(max(u * 0.92 + 0.04, 0), 1)) ** 0.6
        ust = 1.15 + 0.75 * (2 * u - 1) ** 4 + (0.55 if u < 0.2 else 0)
        for j in range(m + 1):
            a = -PI / 2 + PI * j / m
            y = math.sin(a) * gen
            z = ust - math.cos(a) * ust * 1.0 * (0.75 + 0.25 * math.sin(PI * u))
            verts.append((x, y, z))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            faces.append((a, a + m + 1, a + m + 2, a + 1))
    mesh_obj('govde', verts, faces, ahsap, True, loc)
    lx, ly, lz = loc
    for sy in (-1, 1):
        for dz, mm, rr in ((0.02, altin, 0.055), (-0.28, ahsap2, 0.045), (-0.55, ahsap2, 0.04)):
            pts = []
            for i in range(1, n):
                u = i / n
                gen = 0.95 * math.sin(PI * (u * 0.92 + 0.04)) ** 0.6
                ust = 1.15 + 0.75 * (2 * u - 1) ** 4 + (0.55 if u < 0.2 else 0)
                k = max(-dz / ust, 0)
                pts.append((lx - 3.6 + 7.2 * u, ly + sy * gen * (1 - k * k * 0.5) * 1.02, lz + ust + dz))
            boru(mm, pts, rr)
    deck = mat('guverte', (0.20, 0.11, 0.05), rough=0.8, mottle=0.3, mottle_scale=4)
    kutu(deck, (lx, ly, lz + 1.02), (6.0, 1.5, 0.08), 0.01)


def yelken(material, direk, tepe_, seren_a, seren_b, kose, sisme):
    n = 18
    verts, faces = [], []
    A, B, C = V(seren_a), V(seren_b), V(kose)
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u, v = i / n, j / n
            p = A + (B - A) * u + (C - A) * v
            p.y += sisme * 4 * (u * (1 - u - v) + v * (1 - u - v) + u * v)
            verts.append(tuple(p))
    idx = lambda i, j: sum(n + 1 - k for k in range(i)) + j
    for i in range(n):
        for j in range(n - i):
            faces.append((idx(i, j), idx(i + 1, j), idx(i, j + 1)))
            if j < n - i - 1:
                faces.append((idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
    mesh_obj('yelken', verts, faces, material, True)


@sahne
def gemi():
    M = kur(26, ufuk=(0.95, 0.45, 0.18), tepe=(0.16, 0.16, 0.38), guc=0.8, yer=(0.05, 0.05, 0.07))
    ahsap = mat('gov', (0.11, 0.045, 0.018), rough=0.55, mottle=0.4, mottle_scale=4, bump=[(14, 0.4, 0.02)], spec=0.35)
    ahsap2 = mat('gov2', (0.05, 0.022, 0.010), rough=0.6)
    altin = M['altin2']
    tekne(ahsap, ahsap2, altin, (0.0, 0.0, -0.18))
    bez = mat('yelkenbezi', (0.78, 0.66, 0.46), rough=0.95, mottle=0.18, mottle_scale=1.4, bump=[(40, 0.3, 0.01)])
    b = bsdf(bez); b.inputs['Emission Color'].default_value = (0.8, 0.45, 0.2, 1); b.inputs['Emission Strength'].default_value = 0.05
    cizgi = mat('yelkencizgi', (0.40, 0.045, 0.03), rough=0.95)
    for dx, h, g in ((-1.55, 4.3, 1.9), (0.55, 5.6, 2.55), (2.35, 3.7, 1.5)):
        boru(M['ahsap'], [(dx, 0, 0.8), (dx, 0, h)], 0.075)
        a = (dx - g * 0.62, -0.10, h * 0.50); b_ = (dx + g * 0.75, -0.10, h + 0.35); c = (dx + g * 0.60, -0.10, 1.55)
        yelken(bez, dx, h, a, b_, c, -0.55)
        boru(M['ahsap'], [a, b_], 0.05)
        for t_ in (0.30, 0.52, 0.74):
            p0 = V(a) + (V(b_) - V(a)) * t_; p1 = V(a) + (V(c) - V(a)) * t_
            orta = (p0 + p1) / 2
            boru(cizgi, [(p0.x, p0.y - 0.05, p0.z), (orta.x, orta.y - 0.62 * (1 - (2 * t_ - 1) ** 2 * 0.6), orta.z), (p1.x, p1.y - 0.05, p1.z)], 0.035)
        boru(M['halat'], [(dx, 0, h), (dx - g, 0, 1.3)], 0.012)
        boru(M['halat'], [(dx, 0, h), (dx + g * 0.9, 0, 1.3)], 0.012)
        # kızıl sancak
        verts = [(dx, 0, h + 0.55), (dx + 0.75, 0, h + 0.47), (dx + 0.62, 0, h + 0.30), (dx + 0.75, 0, h + 0.12), (dx, 0, h + 0.05)]
        mesh_obj('sancak', verts, [(0, 1, 2), (0, 2, 4), (2, 3, 4)], mat('sanc%d' % int(dx * 10 + 50), (0.55, 0.02, 0.015), rough=0.9))
        boru(M['ahsap'], [(dx, 0, h), (dx, 0, h + 0.62)], 0.03)
    for i in range(-11, 12):
        x = i * 0.27
        boru(M['ahsap'], [(x, -0.85, 0.55), (x - 0.55, -1.95, -0.12)], 0.028)
        boru(M['ahsap'], [(x - 0.53, -1.93, -0.11), (x - 0.70, -2.25, -0.30)], 0.06, radii=[0.7, 1.2])
    kure(emit('fener', (1.0, 0.65, 0.20), 14.0), (-3.55, -0.15, 2.45), 0.14, 3)
    su = mat('deniz', (0.012, 0.045, 0.075), rough=0.12, spec=0.6)

    def dalga(X, Y):
        return (0.10 * np.sin(X * 1.35 + Y * 0.8) + 0.07 * np.sin(X * 2.9 - Y * 1.9 + 1.3) + 0.18 * (fbm(X * 0.55, Y * 0.55, 4, 2) - 0.5)) * np.clip(1.2 - np.hypot(X, Y) / 70, 0, 1)
    ground(0, 0, 220, 560, dalga, su, 2.6)
    ada = mat('ada', (0.06, 0.05, 0.08), rough=1.0)
    for cx, s in ((-22, 1.0), (27, 0.7)):
        ground(cx, 75, 30, 80, lambda X, Y, cx=cx, s=s: -0.6 + s * 8 * np.clip(1 - np.hypot(X - cx, (Y - 75) * 2) / 14, 0, 1) ** 1.2 + 1.2 * (fbm(X * 0.2, Y * 0.2, 4, 8) - 0.5), ada, 1.0)
    camera((1.0, -17.5, 3.4), (0.2, 0.0, 3.0), lens=56)
    sun((0.55, 0.45, 0.22), 3.0, (1.0, 0.55, 0.22), 2)
    sun((-0.45, -0.75, 0.45), 1.3, (0.80, 0.82, 1.0), 6)
    render('gemi', W_, H_, depth=True)


# ================= huzura çıkış =================
def kavuk(mm, mm2, loc, s=1.0):
    x, y, z = loc
    kure(mm, (x, y, z + 0.17 * s), (0.30 * s, 0.28 * s, 0.26 * s), 4)
    for k, (dz, R) in enumerate(((0.02, 0.27), (0.11, 0.29), (0.20, 0.285), (0.29, 0.24))):
        halka(mm, (x, y, z + dz * s), R * s, 0.045 * s, rot=(0.10 * ((-1) ** k), 0.06 * (k - 1.5), 0))
    kure(mm2, (x, y - 0.29 * s, z + 0.19 * s), 0.055 * s, 2)
    boru(mm, [(x, y - 0.27 * s, z + 0.24 * s), (x, y - 0.25 * s, z + 0.52 * s), (x + 0.06 * s, y - 0.20 * s, z + 0.66 * s)], 0.022 * s, radii=[1.4, 0.9, 0.2])


@sahne
def saray():
    M = kur(28, ufuk=(0.07, 0.035, 0.02), tepe=(0.025, 0.014, 0.018), guc=1.0, yer=(0.03, 0.016, 0.01))
    cini = mat('cini', (0.015, 0.09, 0.16), rough=0.3, var=0.3, spec=0.45, mottle=0.3, mottle_scale=5)
    cini2 = mat('cini2', (0.02, 0.20, 0.22), rough=0.3, var=0.3, spec=0.45)
    beyaz = mat('cinib', (0.62, 0.60, 0.52), rough=0.35, var=0.2)
    altin = M['altin2']
    mermer = mat('mermer', (0.50, 0.40, 0.28), rough=0.5, mottle=0.25, mottle_scale=2)
    for i in range(-14, 15):
        for k in range(0, 20):
            x, z = i * 0.36, k * 0.36 + 0.18
            kutu(cini if (i + k) % 2 else cini2, (x, 5.0, z), (0.35, 0.1, 0.35), 0.01)
            if (i + k) % 4 == 0:
                silindir(beyaz, (x, 4.93, z), 0.09, 0.03, rot=(PI / 2, 0, 0), seg=8)
                silindir(M['kizil'], (x, 4.91, z), 0.04, 0.03, rot=(PI / 2, 0, 0), seg=8)
    # sivri kemer
    kem = []
    for i in range(31):
        u = i / 30
        x = -2.1 + 4.2 * u
        z = 3.3 + 2.0 * (1 - abs(2 * u - 1) ** 1.8)
        kem.append((x, 4.75, z))
    boru(altin, [(-2.1, 4.75, 0.0)] + kem + [(2.1, 4.75, 0.0)], 0.10)
    boru(mermer, [(-2.35, 4.75, 0.0), (-2.35, 4.75, 3.4), (-1.3, 4.75, 5.05), (0, 4.75, 5.75), (1.3, 4.75, 5.05), (2.35, 4.75, 3.4), (2.35, 4.75, 0.0)], 0.14)
    # taht
    for k, (g, d, z) in enumerate(((3.6, 2.2, 0.12), (3.0, 1.7, 0.36))):
        kutu(mermer, (0, 3.6, z), (g, d, 0.24), 0.04)
    kirmizi = mat('kadife', (0.30, 0.018, 0.018), rough=0.95, mottle=0.2, mottle_scale=3, bump=[(60, 0.3, 0.008)])
    kutu(altin, (0, 3.7, 0.72), (1.75, 1.05, 0.48), 0.06)
    kutu(kirmizi, (0, 3.65, 1.00), (1.55, 0.95, 0.16), 0.07)
    levha(altin, [(-0.95, 0.9), (0.95, 0.9), (0.95, 2.6), (0.45, 3.05), (0, 3.4), (-0.45, 3.05), (-0.95, 2.6)], 4.15, 4.30, 0.04)
    levha(kirmizi, [(-0.75, 1.0), (0.75, 1.0), (0.75, 2.5), (0, 3.05), (-0.75, 2.5)], 4.11, 4.16, 0.02)
    for sx in (-1, 1):
        kutu(altin, (sx * 0.90, 3.7, 1.22), (0.14, 1.0, 0.34), 0.05)
        kure(altin, (sx * 0.90, 3.22, 1.44), 0.11, 3)
        kure(kirmizi, (sx * 0.55, 3.75, 1.28), (0.26, 0.30, 0.22), 3)
    # padişah (oturan)
    kaftan = mat('kaftan', (0.33, 0.03, 0.02), rough=0.7, mottle=0.2, mottle_scale=5)
    ic = mat('ickaftan', (0.60, 0.42, 0.10), rough=0.5, metal=0.3, mottle=0.2, mottle_scale=8)
    ten = M['ten']
    insan.body_obj([(V((0, 3.55, 1.20)), V((0, 3.55, 2.00)), 0.42, 0.30), (V((-0.30, 3.55, 1.90)), V((0.30, 3.55, 1.90)), 0.19, 0.19),
                    (V((-0.42, 3.52, 1.85)), V((-0.66, 3.25, 1.40)), 0.14, 0.13), (V((0.42, 3.52, 1.85)), V((0.66, 3.25, 1.40)), 0.14, 0.13),
                    (V((-0.66, 3.25, 1.40)), V((-0.28, 3.02, 1.42)), 0.12, 0.08), (V((0.66, 3.25, 1.40)), V((0.28, 3.02, 1.42)), 0.12, 0.08),
                    (V((-0.25, 3.45, 1.20)), V((-0.55, 2.95, 1.18)), 0.22, 0.17), (V((0.25, 3.45, 1.20)), V((0.55, 2.95, 1.18)), 0.22, 0.17),
                    (V((-0.48, 2.95, 1.10)), V((-0.40, 2.85, 0.68)), 0.17, 0.13), (V((0.48, 2.95, 1.10)), V((0.40, 2.85, 0.68)), 0.17, 0.13)], kaftan, 0.022)
    kutu(ic, (0, 3.22, 1.66), (0.20, 0.05, 0.82), 0.02, rot=(-0.06, 0, 0))
    halka(altin, (0, 3.45, 1.35), 0.40, 0.035)
    for k in range(5):
        kure(altin, (0, 3.18 + k * 0.004, 1.42 + k * 0.14), 0.028, 2)
    for sx in (-1, 1):
        kure(ten, (sx * 0.22, 2.98, 1.43), 0.075, 3)
        kure(M['siyah'], (sx * 0.38, 2.80, 0.55), (0.13, 0.22, 0.09), 3)
    insan.body_obj([(V((0, 3.50, 2.10)), V((0, 3.48, 2.30)), 0.09, 0.09), (V((0, 3.45, 2.40)), V((0, 3.45, 2.48)), 0.19, 0.19), (V((0, 3.26, 2.45)), V((0, 3.23, 2.38)), 0.022, 0.035)], ten, 0.012)
    insan.body_obj([(V((0, 3.30, 2.28)), V((0, 3.28, 2.12)), 0.11, 0.035)], M['siyah'], 0.010)
    for sx in (-1, 1):
        boru(M['siyah'], [(sx * 0.01, 3.24, 2.345), (sx * 0.12, 3.25, 2.33), (sx * 0.19, 3.30, 2.26)], 0.020, radii=[1.2, 1.0, 0.3])
        kure(M['siyah'], (sx * 0.07, 3.265, 2.455), 0.016, 2)
    kavuk(mat('tulbent', (0.78, 0.74, 0.66), rough=0.9, bump=[(30, 0.4, 0.01)]), M['kizil'], (0, 3.45, 2.54), 1.05)
    # Piri: diz çökmüş, ruloyu sunuyor (yandan)
    k = kisi(M, (-0.98, 1.55, 0.0), -0.75, dict(ten=ten, ust=mat('c_ust', (0.02, 0.07, 0.14), rough=0.9, mottle=0.2, mottle_scale=6), alt=mat('c_alt', (0.035, 0.028, 0.025), rough=0.9)), poz='diz', s=1.25)
    b = k['bas']
    kavuk(mat('tulbent2', (0.62, 0.55, 0.42), rough=0.9), M['turkuaz'], (b.x, b.y, b.z + 0.05), 0.72)
    silindir(mat('rulo', (0.60, 0.46, 0.22), rough=0.9, mottle=0.3, mottle_scale=6), (-0.15, 1.80, 1.22), 0.085, 0.80, rot=(PI / 2, 0, 0.95), bevel=0.02)
    halka(M['kizil'], (-0.15, 1.80, 1.22), 0.09, 0.016, rot=(PI / 2, 0, 0.95))
    # halı, sütunlar, fenerler
    hali = mat('hali', (0.20, 0.016, 0.018), rough=1.0, mottle=0.35, mottle_scale=5, bump=[(70, 0.5, 0.008)])
    kutu(hali, (0, 0.3, 0.01), (2.6, 5.0, 0.03), 0.005)
    for sx in (-1.22, 1.22):
        kutu(ic, (sx, 0.3, 0.03), (0.10, 5.0, 0.012), 0.002)
    for j in range(7):
        silindir(ic, (0, -1.6 + j * 0.7, 0.028), 0.22, 0.012, seg=4)
    ground(0, 0, 24, 40, lambda X, Y: np.zeros_like(X) - 0.02, mat('zem', (0.16, 0.11, 0.07), rough=0.35, mottle=0.35, mottle_scale=2, spec=0.4), 1.2)
    for sx in (-1, 1):
        for y in (1.0, 3.9):
            silindir(mermer, (sx * 2.95, y, 2.6), 0.20, 5.2, seg=24)
            silindir(altin, (sx * 2.95, y, 0.12), 0.30, 0.24, bevel=0.03)
            silindir(altin, (sx * 2.95, y, 5.2), 0.30, 0.24, bevel=0.03)
        kure(emit('kandil%d' % (sx + 1), (1.0, 0.55, 0.15), 10.0), (sx * 1.75, 3.2, 3.35), (0.12, 0.12, 0.18), 3)
        boru(altin, [(sx * 1.75, 3.2, 3.5), (sx * 1.75, 3.2, 6.0)], 0.012)
        point((sx * 1.75, 3.0, 3.35), 45, (1.0, 0.62, 0.28), 0.15)
    camera((0.0, -5.6, 2.55), (0.0, 3.0, 1.95), lens=48)
    alan((-2.8, -1.0, 4.5), (0, 3, 1.6), 130, (1.0, 0.80, 0.55), 2.0)
    alan((3.0, 0.5, 3.0), (0, 3, 1.6), 60, (0.60, 0.72, 1.0), 2.0)
    render('saray', W_, H_, depth=True)


# ================= Topkapı =================
def kubbe(kur_, tas_, x, y, z, R, altin):
    silindir(tas_, (x, y, z - 0.15), R * 1.02, 0.30, seg=32)
    lathe(kur_, [(R * math.cos(a), R * 0.82 * math.sin(a)) for a in [i / 10 * PI / 2 * 0.98 for i in range(11)]], 40, loc=(x, y, z))
    boru(altin, [(x, y, z + R * 0.80), (x, y, z + R * 0.82 + 0.45)], 0.035)
    kure(altin, (x, y, z + R * 0.82 + 0.50), 0.08, 2)


def mazgal(tas_, x0, x1, y, z):
    n = int((x1 - x0) / 0.45)
    for i in range(n + 1):
        kutu(tas_, (x0 + i * (x1 - x0) / max(n, 1), y, z), (0.24, 0.35, 0.34), 0.02)


@sahne
def topkapi():
    M = kur(24, ufuk=(0.95, 0.55, 0.30), tepe=(0.20, 0.30, 0.60), guc=0.85, yer=(0.10, 0.08, 0.06))
    tas_ = mat('kesme', (0.55, 0.45, 0.31), rough=0.9, mottle=0.25, mottle_scale=1.1, bump=[(5, 0.5, 0.05)])
    tas2 = mat('kesme2', (0.40, 0.31, 0.21), rough=0.9, mottle=0.3, mottle_scale=1.3, bump=[(5, 0.5, 0.05)])
    kursun = mat('kursun', (0.11, 0.16, 0.19), rough=0.5, metal=0.5, mottle=0.2, mottle_scale=2)
    koyu = mat('bosluk', (0.02, 0.014, 0.010), rough=0.9)
    altin = M['altin2']
    # Babüsselam benzeri kapı: iki sekizgen kule, sivri külahlar
    kutu(tas_, (0, 14, 2.2), (6.0, 1.6, 4.4), 0.05)
    mazgal(tas_, -2.9, 2.9, 13.35, 4.55)
    levha(koyu, [(-0.95, 0), (0.95, 0), (0.95, 2.0), (0.55, 2.65), (0, 2.95), (-0.55, 2.65), (-0.95, 2.0)], 13.14, 13.25, 0.0)
    boru(tas2, [(-1.10, 13.14, 0), (-1.10, 13.14, 2.1), (-0.60, 13.14, 2.8), (0, 13.14, 3.15), (0.60, 13.14, 2.8), (1.10, 13.14, 2.1), (1.10, 13.14, 0)], 0.11)
    kutu(mat('kitabe', (0.02, 0.08, 0.05), rough=0.5), (0, 13.17, 3.72), (1.9, 0.08, 0.55), 0.02)
    for i in range(7):
        boru(altin, [(-0.8 + i * 0.26, 13.10, 3.62), (-0.68 + i * 0.26, 13.10, 3.84)], 0.02)
    for sx in (-1, 1):
        silindir(tas_, (sx * 3.8, 14.0, 2.9), 1.15, 5.8, seg=8, smooth=False, bevel=0.04)
        silindir(tas2, (sx * 3.8, 14.0, 5.95), 1.32, 0.35, seg=8, smooth=False, bevel=0.03)
        silindir(kursun, (sx * 3.8, 14.0, 7.45), 1.25, 2.7, r2=0.02, seg=32)
        boru(altin, [(sx * 3.8, 14.0, 8.7), (sx * 3.8, 14.0, 9.35)], 0.04)
        kure(altin, (sx * 3.8, 14.0, 9.40), 0.09, 2)
        for z in (2.6, 4.4):
            kutu(koyu, (sx * 3.8, 12.90, z), (0.22, 0.1, 0.60), 0.02)
        kutu(tas_, (sx * 7.8, 15.0, 1.6), (5.8, 1.2, 3.2), 0.05)
        mazgal(tas_, sx * 7.8 - 2.8, sx * 7.8 + 2.8, 14.5, 3.35)
    # arkada Adalet Kulesi ve kubbeler
    silindir(tas_, (-1.7, 21, 5.5), 1.25, 11.0, seg=8, smooth=False, bevel=0.05)
    silindir(tas2, (-1.7, 21, 11.2), 1.55, 0.35, seg=8, smooth=False)
    for i in range(8):
        a = (i + 0.5) / 8 * 2 * PI
        boru(tas_, [(-1.7 + math.cos(a) * 1.25, 21 + math.sin(a) * 1.25, 11.3), (-1.7 + math.cos(a) * 1.25, 21 + math.sin(a) * 1.25, 13.0)], 0.13)
    silindir(koyu, (-1.7, 21, 12.1), 0.95, 1.6, seg=8, smooth=False)
    silindir(tas2, (-1.7, 21, 13.15), 1.55, 0.35, seg=8, smooth=False)
    silindir(kursun, (-1.7, 21, 14.9), 1.35, 3.2, r2=0.03, seg=32)
    boru(altin, [(-1.7, 21, 16.4), (-1.7, 21, 17.3)], 0.05)
    for x, y, z, R in ((2.6, 19, 5.2, 1.25), (5.4, 20, 4.8, 1.0), (7.9, 19, 4.3, 0.85), (-5.8, 20, 4.9, 1.1), (-8.4, 19, 4.2, 0.85), (0.8, 23, 6.4, 1.5)):
        kutu(tas_, (x, y, z / 2), (R * 2.3, R * 2.0, z - 0.3), 0.04)
        kubbe(kursun, tas_, x, y, z, R, altin)
    r = random.Random(4)
    selvi = mat('selvi', (0.018, 0.050, 0.028), rough=1.0, bump=[(4, 0.9, 0.2)])
    govde = mat('govde', (0.09, 0.055, 0.03), rough=1.0)
    for x, y, h in ((-5.9, 10.5, 4.6), (-7.2, 12.2, 3.8), (5.9, 10.8, 4.3), (7.4, 12.4, 3.6), (-4.6, 6.0, 3.0), (4.7, 5.6, 3.3), (10.0, 17, 6), (-10.5, 18, 6.5)):
        silindir(govde, (x, y, 0.4), 0.12, 0.8, seg=10)
        kure(selvi, (x, y, 0.5 + h / 2), (h * 0.13, h * 0.13, h / 2), 4)
    # avlu yolu
    tas3 = mat('yol', (0.30, 0.24, 0.17), rough=0.75, var=0.25, mottle=0.3, mottle_scale=2, bump=[(8, 0.5, 0.03)])
    for j in range(34):
        for i in range(-4, 5):
            kutu(tas3, (i * 0.56 + (j % 2) * 0.28, -3 + j * 0.50, -0.06), (0.54, 0.48, 0.12), 0.03)
    cimen = mat('cimen', (0.055, 0.095, 0.025), rough=1.0, mottle=0.45, mottle_scale=1.5, bump=[(25, 0.8, 0.04)])
    ground(0, 20, 120, 100, lambda X, Y: np.zeros_like(X) - 0.05, cimen, 1.5)
    camera((0.0, -8.0, 2.4), (0.0, 14.0, 6.0), lens=40)
    sun((-0.70, -0.35, 0.38), 3.6, (1.0, 0.70, 0.40), 1.5)
    render('topkapi', W_, H_, depth=True)


for ad in sys.argv[1:]:
    SAHNE[ad]()

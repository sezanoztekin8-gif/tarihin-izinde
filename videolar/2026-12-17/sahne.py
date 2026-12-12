# 17.12 Toprak askerler plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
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


def kil_mat(ad='kil', renk=(0.42, 0.20, 0.095), mottle=0.38):
    return mat(ad, renk, rough=0.9, mottle=mottle, mottle_scale=4.5, bump=[(16, 0.55, 0.018), (70, 0.4, 0.004)])


def toprak_mat(ad='tpr', renk=(0.34, 0.18, 0.08)):
    return mat(ad, renk, rough=0.98, mottle=0.45, mottle_scale=1.4, bump=[(3, 0.7, 0.14), (16, 0.6, 0.03)])


# ================= kil baş (yüz -Y'ye bakar) =================
def bas(tip, loc=(0, 0, 0)):
    """tip 0: bıyıklı genç, 1: sakallı subay (başlıklı), 2: geniş yüzlü"""
    kok = bos_ob('bas', loc)
    kil = kil_mat('kil%d' % tip, ((0.44, 0.21, 0.10), (0.38, 0.19, 0.095), (0.47, 0.24, 0.115))[tip])
    sac = kil_mat('sac%d' % tip, (0.20, 0.095, 0.045), 0.3)
    goz = mat('goz%d' % tip, (0.16, 0.075, 0.035), rough=0.6)
    gen = (1.0, 0.94, 1.14)[tip]
    boy = (1.0, 1.06, 0.94)[tip]
    p = [(V((0, 0.02, 0.02)), V((0, 0.02, 0.14 * boy)), 0.40 * gen, 0.38 * gen),
         (V((0, -0.05, -0.04)), V((0, -0.12, -0.30 * boy)), 0.34 * gen, (0.17, 0.14, 0.22)[tip]),
         (V((0, 0.04, -0.25)), V((0, 0.08, -0.78)), 0.22, 0.24),
         (V((0, -0.385, 0.07)), V((0, -0.475, -0.12)), 0.038, (0.075, 0.062, 0.092)[tip])]
    for sx in (-1, 1):
        p.append((V((sx * 0.19 * gen, -0.24, -0.10)), V((sx * 0.20 * gen, -0.24, -0.12)), 0.14, 0.14))
    govde = insan.body_obj(p, kil, 0.014)
    govde.parent = kok
    for sx in (-1, 1):
        ex = sx * 0.155 * gen
        kure(goz, (ex, -0.362, 0.055), (0.062, 0.028, 0.030 if tip != 2 else 0.036), 3, kok)
        boru(kil, [(ex - 0.085, -0.355, 0.052), (ex - 0.042, -0.392, 0.095), (ex + 0.015, -0.400, 0.100), (ex + 0.08, -0.365, 0.062)], 0.020, parent=kok)
        boru(kil, [(ex - 0.075, -0.360, 0.045), (ex, -0.388, 0.015), (ex + 0.075, -0.358, 0.042)], 0.014, parent=kok)
        kas_y = (0.155, 0.17, 0.145)[tip]
        boru(sac, [(ex - sx * 0.09, -0.385, kas_y - (0.02 if tip == 1 else 0)), (ex, -0.405, kas_y + 0.03), (ex + sx * 0.10, -0.35, kas_y + (0.035 if tip == 1 else 0))], 0.017, radii=[0.8, 1.2, 0.5], parent=kok)
        halka(kil, (sx * 0.40 * gen, 0.03, -0.04), 0.075, 0.030, rot=(0, PI / 2, sx * 0.25), parent=kok)
        # bıyık
        uc = (-0.265, -0.195, -0.31)[tip]
        boru(sac, [(sx * 0.008, -0.445, -0.185), (sx * 0.09, -0.425, -0.20), (sx * 0.17 * gen, -0.375, uc), (sx * 0.22 * gen, -0.34, uc + (0.03 if tip == 1 else -0.01))],
             (0.028, 0.026, 0.036)[tip], radii=[1.1, 1.0, 0.7, 0.25], parent=kok)
    boru(goz, [(-0.11, -0.385, -0.262), (-0.04, -0.405, -0.252), (0, -0.400, -0.258), (0.04, -0.405, -0.252), (0.11, -0.385, -0.262 + (0.015 if tip == 2 else 0))], 0.010, parent=kok)
    boru(kil, [(-0.085, -0.365, -0.295), (0, -0.392, -0.302), (0.085, -0.365, -0.295)], 0.026, radii=[0.5, 1.1, 0.5], parent=kok)
    if tip == 1:
        insan.body_obj([(V((0, -0.33, -0.36)), V((0, -0.35, -0.50)), 0.075, 0.03)], sac, 0.010).parent = kok
    # saç / başlık
    insan.body_obj([(V((0, 0.07, 0.20 * boy)), V((0, 0.12, 0.24 * boy)), 0.405 * gen, 0.37 * gen), (V((0, 0.16, 0.10)), V((0, 0.17, -0.12)), 0.34, 0.26)], sac, 0.016).parent = kok
    for k in range(-5, 6):
        a = k * 0.17
        boru(sac, [(math.sin(a) * 0.34 * gen, -math.cos(a) * 0.30, 0.33 * boy), (math.sin(a) * 0.30, -math.cos(a) * 0.20, 0.50 * boy), (math.sin(a) * 0.10, 0.06, 0.615 * boy)], 0.008, parent=kok)
    if tip == 0:
        silindir(sac, (-0.19, 0.04, 0.66), 0.105, 0.20, r2=0.085, rot=(0, -0.45, 0), parent=kok, bevel=0.03)
        for z in (0.62, 0.69):
            halka(kil, (-0.19 - (z - 0.66) * 0.48, 0.04, z), 0.10, 0.014, rot=(0, -0.45, 0), parent=kok)
    elif tip == 1:
        kutu(sac, (0, -0.03, 0.66), (0.46, 0.55, 0.09), 0.035, rot=(-0.12, 0, 0), parent=kok)
        boru(sac, [(-0.35, -0.12, 0.28), (-0.33, -0.19, -0.12), (-0.11, -0.31, -0.45)], 0.010, parent=kok)
        boru(sac, [(0.35, -0.12, 0.28), (0.33, -0.19, -0.12), (0.11, -0.31, -0.45)], 0.010, parent=kok)
    else:
        silindir(sac, (0.14, 0.02, 0.62), 0.14, 0.14, r2=0.11, rot=(0, 0.3, 0), parent=kok, bevel=0.04)
    # yaka
    for z, r in ((-0.66, 0.30), (-0.75, 0.36)):
        halka(kil, (0, 0.07, z), r, 0.06, parent=kok)
    silindir(sac, (0, 0.09, -0.92), 0.55, 0.30, r2=0.34, parent=kok, bevel=0.06)
    return kok


def bas_render(ad, tip):
    M = kur(36, ufuk=(0.10, 0.06, 0.04), tepe=(0.05, 0.035, 0.03), guc=1.0)
    bas(tip)
    camera((0, -11.0, -0.10), (0, 0, -0.10), lens=190)
    alan((-2.8, -3.0, 2.4), (0, 0, 0), 190, (1.0, 0.86, 0.66), 1.2)
    alan((3.2, -1.0, 0.4), (0, 0, 0), 90, (1.0, 0.55, 0.25), 0.8)
    alan((0.5, 2.5, 2.0), (0, 0, 0.3), 120, (0.55, 0.70, 1.0), 1.0)
    render(ad, 900, 1100, depth=False)


@sahne
def kafa1():
    bas_render('kafa1', 0)


@sahne
def kafa2():
    bas_render('kafa2', 1)


@sahne
def kafa3():
    bas_render('kafa3', 2)


# ================= kazı çukuru =================
def kesekler(material, n=6, seed=9):
    """yuvarlak toprak topakları"""
    r = random.Random(seed)
    out = []
    for k in range(n):
        bm = bmesh.new(); o = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        faz = [r.uniform(0, 6) for _ in range(6)]
        for v in o['verts']:
            c = v.co.copy()
            c *= 1 + 0.16 * math.sin(c.x * 3 + faz[0]) * math.sin(c.y * 3 + faz[1]) + 0.12 * math.sin(c.z * 4 + faz[2]) + 0.05 * math.sin(c.x * 9 + faz[3]) * math.sin(c.z * 9 + faz[4])
            v.co = V((c.x, c.y, c.z * 0.72))
        me = bpy.data.meshes.new('kesek%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(material)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        out.append(me)
    return out


@sahne
def cukur():
    M = kur(28, ufuk=(0.45, 0.36, 0.24), tepe=(0.20, 0.28, 0.42), guc=0.75, yer=(0.10, 0.06, 0.03))
    tpr = toprak_mat()
    ic = toprak_mat('icp', (0.13, 0.065, 0.028))

    def yuk(X, Y):
        r = np.hypot(X / 1.15, (Y - 0.0) / 1.0)
        kenar = np.clip((r - 0.75) / 0.45, 0, 1)
        kenar = kenar * kenar * (3 - 2 * kenar)
        yigin = 0.38 * np.exp(-((r - 1.45) / 0.33) ** 2) * np.clip(0.4 + 1.2 * fbm(X * 2.0, Y * 2.0, 3, 4), 0, 1.4)
        return -1.35 * (1 - kenar) + yigin + 0.16 * (fbm(X * 1.6, Y * 1.6, 4, 1) - 0.5)
    ground(0, 1.5, 18, 340, yuk, tpr, 1.5)
    silindir(ic, (0, 0, -1.33), 0.90, 0.06, smooth=False)
    r = random.Random(5)
    bloklar = kesekler(tpr, 6, 9)
    for i in range(330):
        a = r.uniform(0, 2 * PI); d = r.choice((r.uniform(1.05, 1.9), r.uniform(0.9, 4.0)))
        x, y = math.cos(a) * d * 1.15, math.sin(a) * d
        s = r.uniform(0.04, 0.17) * (1.0 if d > 1.2 else 0.6)
        put(r.choice(bloklar), (x, y, float(yuk(np.array([x]), np.array([y]))[0]) + s * 0.25), (s, s, s * 0.8), r.uniform(0, 6), r.uniform(0, 1))
    # kova, kazma, ot kümeleri
    ah = M['ahsap']
    silindir(ah, (-1.75, 0.55, 0.62), 0.30, 0.55, r2=0.36, bevel=0.02)
    for z in (0.45, 0.80):
        halka(M['demir'], (-1.75, 0.55, z), 0.34, 0.018)
    boru(M['halat'], [(-2.08, 0.55, 0.88), (-1.75, 0.55, 1.30), (-1.42, 0.55, 0.88)], 0.022)
    boru(ah, [(1.35, 0.9, 0.35), (2.35, 1.9, 1.35)], 0.055)
    boru(M['demir'], [(1.05, 1.15, 0.30), (1.32, 0.90, 0.46), (1.62, 0.62, 0.30)], 0.06, radii=[0.3, 1.2, 0.3])
    ot = mat('ot', (0.12, 0.17, 0.035), rough=0.9)
    for i in range(130):
        x, y = r.uniform(-7, 7), r.uniform(2.6, 9)
        for k in range(5):
            boru(ot, [(x, y, 0.0), (x + r.uniform(-.14, .14), y + r.uniform(-.1, .1), r.uniform(0.18, 0.42))], 0.012, radii=[1.0, 0.1])
    camera((0, -5.2, 3.7), (0, 0.35, -0.10), lens=47)
    sun((-0.5, -0.3, 0.75), 3.4, (1.0, 0.82, 0.58), 2)
    alan((3.0, -2.0, 2.5), (0, 0, 0), 60, (0.65, 0.78, 1.0), 2.0)
    render('cukur', W_, H_, depth=True)


# ================= 1974: tarla =================
@sahne
def tarla():
    M = kur(24, ufuk=(0.62, 0.50, 0.36), tepe=(0.25, 0.38, 0.62), guc=0.9, yer=(0.14, 0.09, 0.04))
    tpr = toprak_mat('tarla', (0.38, 0.23, 0.11))

    def yuk(X, Y):
        return 0.10 * (fbm(X * 0.5, Y * 0.5, 4, 3) - 0.5) + 0.05 * np.sin(X * 4.2) * np.clip((Y - 9) / 4, 0, 1)
    ground(0, 20, 110, 300, yuk, tpr, 1.6)

    def dag(X, Y):
        sirt = np.clip((Y - 62) / 22, 0, 1)
        return -0.3 + sirt * (4.0 + 12.0 * fbm(X * 0.055, Y * 0.04, 5, 7) ** 1.6)
    ground(0, 100, 200, 220, dag, mat('dag', (0.11, 0.15, 0.17), rough=1.0, mottle=0.3, mottle_scale=0.08, bump=[(0.4, 0.6, 1.2)]), 1.0)
    r = random.Random(12)
    ot = mat('ekin', (0.17, 0.22, 0.04), rough=0.9, var=0.2)
    demet = []
    for k in range(3):
        bm = bmesh.new()
        for i in range(11):
            a = i / 11 * 2 * PI
            p0 = V((math.cos(a) * 0.04, math.sin(a) * 0.04, 0)); p1 = V((math.cos(a) * r.uniform(.08, .2), math.sin(a) * r.uniform(.08, .2), r.uniform(.22, .42)))
            v = [bm.verts.new(p0 + V((0.018, 0, 0))), bm.verts.new(p0 - V((0.018, 0, 0))), bm.verts.new(p1)]
            bm.faces.new(v)
        me = bpy.data.meshes.new('d%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(ot); demet.append(me)
    for i in range(-22, 23):
        for j in range(0, 70):
            x = i * 0.55 + r.uniform(-.08, .08); y = 8.5 + j * 0.42
            if abs(x) < 1.2 and y < 10:
                continue
            put(r.choice(demet), (x, y, 0.0), (1, 1, r.uniform(0.8, 1.25)), r.uniform(0, 6))
    # kuyu
    tas = mat('kuyutasi', (0.30, 0.24, 0.17), rough=0.95, mottle=0.4, mottle_scale=3, bump=[(8, 0.6, 0.05)])
    for k in range(3):
        for i in range(14):
            a = (i + 0.5 * k) / 14 * 2 * PI
            kutu(tas, (0.45 + math.cos(a) * 0.72, 5.6 + math.sin(a) * 0.72, 0.13 + k * 0.23), (0.30, 0.24, 0.21), 0.04, rot=(0, 0, a + PI / 2), jitter=0.02, seed=i + k * 20)
    silindir(mat('karanlik', (0.004, 0.003, 0.002), rough=1.0), (0.45, 5.6, 0.3), 0.62, 0.05)
    ah = M['ahsap']
    for sx in (-0.85, 0.85):
        boru(ah, [(0.45 + sx, 5.6, 0), (0.45 + sx, 5.6, 1.9)], 0.07)
    boru(ah, [(-0.45, 5.6, 1.82), (1.35, 5.6, 1.82)], 0.08)
    boru(M['halat'], [(0.45, 5.6, 1.82), (0.45, 5.6, 0.7)], 0.018)
    silindir(ah, (0.45, 5.6, 0.88), 0.17, 0.28, r2=0.21)
    # çiftçiler
    gomlek = [mat('g%d' % i, c, rough=0.95, mottle=0.2, mottle_scale=6) for i, c in enumerate(((0.05, 0.09, 0.17), (0.10, 0.11, 0.12), (0.30, 0.27, 0.20)))]
    pant = mat('pant', (0.035, 0.04, 0.055), rough=0.95)
    hasir = mat('hasir', (0.62, 0.46, 0.17), rough=0.9, bump=[(40, 0.8, 0.01)])
    for i, (x, y, yaw, poz) in enumerate(((-1.25, 5.1, 0.25, 'dur'), (1.80, 4.8, 2.7, 'diz'), (-0.55, 7.0, -0.9, 'dur'))):
        k = kisi(M, (x, y, 0.0), yaw, dict(ten=M['ten'], ust=gomlek[i], alt=pant), poz=poz, s=1.12)
        b = k['bas']
        silindir(hasir, (b.x, b.y, b.z + 0.13), 0.36, 0.17, r2=0.02, smooth=False)
    boru(ah, [(-1.05, 4.9, 0.05), (-1.20, 4.9, 1.30)], 0.028)
    levha(M['demir'], [(-1.14, 0.05), (-0.96, 0.05), (-0.99, 0.30), (-1.11, 0.30)], 4.86, 4.90, 0.005)
    camera((0, -3.0, 2.35), (0, 7.0, 1.55), lens=40)
    sun((-0.65, -0.45, 0.55), 3.6, (1.0, 0.80, 0.55), 1.5)
    render('tarla', W_, H_, depth=True)


# ================= asker =================
def asker_mesh(ad, material, seed):
    r = random.Random(seed)
    bm = bmesh.new()
    cap = insan._capsule

    def kureek(c, sx, sy, sz, sub=2):
        o = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        for v in o['verts']:
            v.co = V((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + V(c)

    def kutuek(c, s):
        o = bmesh.ops.create_cube(bm, size=1.0)
        for v in o['verts']:
            v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + V(c)
    for sx in (-1, 1):
        cap(bm, (sx * 0.10, 0, 0.55), (sx * 0.12, 0.0, 0.10), 0.085, 0.060, 8)
        kutuek((sx * 0.12, -0.045, 0.04), (0.12, 0.22, 0.08))
        cap(bm, (sx * 0.25, 0, 1.30), (sx * 0.31, -0.02, 1.00), 0.085, 0.060, 8)
        el = V((sx * 0.29, -0.05, 0.76)) if r.random() < 0.55 else V((sx * 0.17, -0.27, 1.04))
        cap(bm, (sx * 0.31, -0.02, 1.00), tuple(el), 0.062, 0.042, 8)
        kureek(el + V((0, -0.01, -0.03)), 0.042, 0.042, 0.05, 1)
    cap(bm, (0, 0, 0.62), (0, 0, 1.30), 0.19, 0.215, 12)          # gövde
    cap(bm, (0, 0, 0.78), (0, 0, 0.52), 0.195, 0.255, 12)          # etek
    for k in range(4):                                              # zırh plakaları
        z = 0.90 + k * 0.105
        for i in range(-2, 3):
            kutuek((i * 0.080, -0.205 - 0.008 * (2 - abs(i)), z), (0.072, 0.030, 0.094))
    cap(bm, (0, 0, 1.38), (0, 0, 1.47), 0.075, 0.065, 8)           # boyun
    kureek((0, -0.005, 1.585), 0.125, 0.135, 0.155, 3)
    kureek((0, -0.135, 1.575), 0.022, 0.028, 0.042, 1)              # burun
    for sx in (-1, 1):
        kureek((sx * 0.047, -0.122, 1.612), 0.024, 0.012, 0.011, 1)
    kureek((0, 0.022, 1.665), 0.133, 0.140, 0.100, 2)               # saç
    kureek((r.choice((-0.055, 0.055)), 0.02, 1.775), 0.055, 0.055, 0.058, 2)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(material)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return me


@sahne
def ordu():
    M = kur(24, ufuk=(0.20, 0.13, 0.08), tepe=(0.10, 0.09, 0.10), guc=1.0, yer=(0.05, 0.03, 0.015))
    renkler = ((0.40, 0.20, 0.10), (0.34, 0.19, 0.11), (0.45, 0.22, 0.10), (0.30, 0.17, 0.11))
    meshler = [asker_mesh('a%d' % i, kil_mat('k%d' % i, renkler[i % 4]), i * 7 + 1) for i in range(6)]
    tpr = toprak_mat('zemin', (0.25, 0.135, 0.06))
    duvar = toprak_mat('duvar', (0.40, 0.23, 0.11))
    ground(0, 14, 70, 200, lambda X, Y: 0.04 * (fbm(X, Y, 3, 2) - 0.5), tpr, 1.6)
    r = random.Random(6)
    for serit in range(-3, 4):
        x0 = serit * 2.45
        for j in range(34):
            y = -1.0 + j * 0.80
            for k in range(3):
                if r.random() < 0.015:
                    continue
                o = put(r.choice(meshler), (x0 + (k - 1) * 0.58 + r.uniform(-.04, .04), y + r.uniform(-.05, .05), 0), (1, 1, 1), r.uniform(-.09, .09))
                o.scale = (1.0, 1.0, r.uniform(0.96, 1.05))
    for serit in range(-4, 4):
        x = serit * 2.45 + 1.225
        for j in range(30):
            y = -2.0 + j * 1.0
            kutu(duvar, (x, y, 0.45), (0.62, 1.0, 0.90), 0.09, jitter=0.006, seed=(serit + 5) * 100 + j)
    camera((0.0, -5.4, 4.5), (0, 3.6, 0.55), lens=40)
    sun((-0.55, -0.35, 0.62), 3.6, (1.0, 0.80, 0.55), 2.5)
    alan((5, 2, 5), (0, 5, 0.5), 160, (0.60, 0.74, 1.0), 4.0)
    render('ordu', W_, H_, depth=True)


# ================= atlar ve savaş arabası =================
@sahne
def atlar():
    M = kur(28, ufuk=(0.22, 0.14, 0.085), tepe=(0.09, 0.08, 0.10), guc=1.0, yer=(0.05, 0.03, 0.015))
    kil = kil_mat('atkil', (0.38, 0.19, 0.095))
    koyu = kil_mat('atyele', (0.20, 0.10, 0.05), 0.3)
    parcalar = [(V((0, -0.35, 1.02)), V((0, 0.62, 1.04)), 0.31, 0.29),
                (V((0, -0.30, 1.14)), V((0, -0.72, 1.62)), 0.22, 0.14),
                (V((0, -0.72, 1.70)), V((0, -1.02, 1.43)), 0.135, 0.078)]
    for sx in (-1, 1):
        parcalar += [(V((sx * 0.19, -0.32, 0.95)), V((sx * 0.20, -0.38, 0.52)), 0.11, 0.065), (V((sx * 0.20, -0.38, 0.52)), V((sx * 0.20, -0.36, 0.08)), 0.062, 0.052),
                     (V((sx * 0.20, 0.58, 0.98)), V((sx * 0.21, 0.72, 0.55)), 0.14, 0.07), (V((sx * 0.21, 0.72, 0.55)), V((sx * 0.21, 0.62, 0.08)), 0.065, 0.052)]
        parcalar += [(V((sx * 0.075, -0.70, 1.80)), V((sx * 0.11, -0.68, 2.00)), 0.045, 0.012)]
    parcalar.append((V((0, 0.86, 1.15)), V((0, 1.06, 0.62)), 0.075, 0.05))
    at = insan.body_obj(parcalar, kil, 0.020, 'at')
    at.location = (-1.11, 0, 0)
    for x in (-0.37, 0.37, 1.11):
        o = link(bpy.data.objects.new('at2', at.data)); o.location = (x, 0, 0)
        for md in at.modifiers:
            m2 = o.modifiers.new(md.name, md.type)
            if md.type == 'REMESH':
                m2.mode = 'VOXEL'; m2.voxel_size = md.voxel_size; m2.use_smooth_shade = True
            else:
                m2.factor = md.factor; m2.iterations = md.iterations
    for x in (-1.11, -0.37, 0.37, 1.11):
        boru(koyu, [(x, -0.74, 1.92), (x, -0.60, 1.68), (x, -0.38, 1.40), (x, -0.20, 1.34)], 0.045, radii=[0.5, 1.0, 1.0, 0.5])
        for sx in (-1, 1):
            kure(koyu, (x + sx * 0.105, -0.83, 1.70), 0.028, 2)
        halka(koyu, (x, -0.90, 1.54), 0.105, 0.016, rot=(0.9, 0, 0))
    # araba
    ah = mat('boyali', (0.14, 0.045, 0.025), rough=0.7, mottle=0.35, mottle_scale=5)
    tunc = mat('arabatunc', (0.45, 0.28, 0.10), rough=0.4, metal=1.0, mottle=0.35, mottle_scale=8)
    boru(ah, [(0, 2.3, 0.72), (0, 0.9, 0.72), (0, -0.55, 1.40)], 0.06)
    boru(tunc, [(-1.30, -0.50, 1.40), (1.30, -0.50, 1.40)], 0.045)
    kutu(ah, (0, 2.35, 0.75), (1.75, 1.05, 0.12), 0.03)
    for x in (-0.84, -0.42, 0, 0.42, 0.84):
        boru(ah, [(x, 2.85, 0.80), (x, 2.85, 1.30)], 0.028)
    boru(tunc, [(-0.86, 1.90, 1.30), (-0.86, 2.85, 1.30), (0.86, 2.85, 1.30), (0.86, 1.90, 1.30)], 0.035)
    for sx in (-1, 1):
        c = (sx * 1.08, 2.35, 0.66)
        halka(ah, c, 0.64, 0.055, rot=(0, PI / 2, 0))
        silindir(tunc, c, 0.11, 0.16, rot=(0, PI / 2, 0))
        for k in range(12):
            a = k / 12 * 2 * PI
            boru(ah, [c, (c[0], c[1] + math.cos(a) * 0.63, c[2] + math.sin(a) * 0.63)], 0.022)
    # sürücü ve şemsiye
    me = asker_mesh('surucu', kil_mat('sk', (0.34, 0.18, 0.10)), 3)
    put(me, (0, 2.35, 0.82), (1.05, 1.05, 1.05), 0)
    boru(tunc, [(0.45, 2.5, 0.8), (0.45, 2.5, 3.05)], 0.028)
    silindir(mat('semsiye', (0.20, 0.06, 0.03), rough=0.75, mottle=0.25, mottle_scale=4), (0.45, 2.5, 3.12), 1.05, 0.24, r2=0.08, seg=28, smooth=False)
    # arka sıra askerler, zemin, duvar
    meshler = [asker_mesh('b%d' % i, kil_mat('bk%d' % i, (0.33, 0.17, 0.09)), 40 + i) for i in range(3)]
    r = random.Random(9)
    for j in range(5):
        for i in range(-7, 8):
            put(r.choice(meshler), (i * 0.58 + r.uniform(-.05, .05) + (0.29 if j % 2 else 0), 4.3 + j * 0.75, 0), (1, 1, 1), r.uniform(-.1, .1))
    tpr = toprak_mat('z2', (0.26, 0.14, 0.065))
    ground(0, 6, 40, 160, lambda X, Y: 0.035 * (fbm(X * 1.4, Y * 1.4, 3, 8) - 0.5), tpr, 1.5)
    duvar = toprak_mat('dv', (0.40, 0.23, 0.11))
    for i in range(-10, 11):
        for k in range(4):
            kutu(duvar, (i * 0.95 + (k % 2) * 0.45, 8.6, 0.4 + k * 0.72), (0.93, 0.7, 0.70), 0.09, jitter=0.008, seed=i * 9 + k)
    for sx in (-1, 1):
        for j in range(12):
            kutu(duvar, (sx * 4.9, -2 + j, 0.9), (0.8, 0.99, 1.8), 0.1, jitter=0.008, seed=j * 3 + sx)
    camera((-2.1, -7.6, 3.3), (0.05, 1.0, 1.20), lens=56)
    sun((-0.60, -0.45, 0.55), 3.6, (1.0, 0.80, 0.55), 2.5)
    alan((5, -1, 4), (0, 1, 1), 130, (0.60, 0.74, 1.0), 3.0)
    render('atlar', W_, H_, depth=True)


# ================= mezar höyüğü =================
@sahne
def tepe():
    M = kur(24, ufuk=(0.55, 0.30, 0.16), tepe=(0.08, 0.09, 0.22), guc=0.7, yer=(0.06, 0.04, 0.02))
    orman = mat('yamac', (0.055, 0.085, 0.028), rough=1.0, mottle=0.5, mottle_scale=0.35, bump=[(1.2, 0.9, 0.5), (6, 0.7, 0.1)])

    def hoyuk(X, Y):
        d = np.maximum(np.abs(X) / 17.0, np.abs(Y - 40) / 17.0) * 0.45 + np.hypot(X / 17.0, (Y - 40) / 17.0) * 0.55
        k = np.clip((1.0 - d) / 0.82, 0, 1)
        return 11.5 * k ** 1.15 + 0.35 * (fbm(X * 0.4, Y * 0.4, 4, 3) - 0.5) * (k > 0.02)
    ground(0, 40, 90, 300, hoyuk, orman, 1.2)
    tpr = toprak_mat('ova', (0.20, 0.13, 0.06))
    ground(0, 30, 260, 120, lambda X, Y: -0.15 + 0.1 * (fbm(X * 0.2, Y * 0.2, 3, 5) - 0.5), tpr, 1.8)
    dag = mat('uzakdag', (0.07, 0.08, 0.13), rough=1.0)
    ground(0, 135, 260, 200, lambda X, Y: -0.5 + np.clip((Y - 96) / 26, 0, 1) * (5 + 16 * fbm(X * 0.05, Y * 0.035, 5, 17) ** 1.7), dag, 1.0)
    r = random.Random(14)
    yaprak = mat('agac', (0.025, 0.055, 0.022), rough=1.0, var=0.35, bump=[(3, 1.0, 0.3)])
    govde = []
    for k in range(3):
        bm = bmesh.new(); o = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in o['verts']:
            v.co *= 1 + r.uniform(-.28, .28)
        me = bpy.data.meshes.new('ag%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(yaprak); govde.append(me)
    n = 0
    while n < 900:
        x = r.uniform(-18, 18); y = r.uniform(22, 56)
        h = float(hoyuk(np.array([x]), np.array([y]))[0])
        if h < 0.4 or (abs(x) < 1.0 and y < 40):
            continue
        s = r.uniform(0.28, 0.55)
        put(r.choice(govde), (x, y, h + s * 0.45), (s, s, s * r.uniform(0.9, 1.3)), r.uniform(0, 6)); n += 1
    # basamaklı yol ve kapı taşı
    tas = mat('yoltasi', (0.40, 0.30, 0.19), rough=0.95, mottle=0.35, mottle_scale=1.5, bump=[(5, 0.6, 0.06)])
    for i in range(60):
        y = 6 + i * 0.56
        h = float(hoyuk(np.array([0.0]), np.array([y]))[0])
        kutu(tas, (0, y, max(h, 0) + 0.02), (1.7, 0.55, 0.14), 0.03, jitter=0.01, seed=i)
    for i in range(34):
        y = 3 + i * 0.62
        for sx in (-1, 1):
            if i % 3 == 0:
                s = r.uniform(0.5, 0.9)
                put(r.choice(govde), (sx * r.uniform(2.6, 4.2), y + 4, s * 0.9), (s * 0.55, s * 0.55, s * 1.7), 0)
    camera((0, -8.0, 4.2), (0, 30, 5.2), lens=42)
    sun((-0.75, -0.25, 0.28), 3.4, (1.0, 0.62, 0.34), 1.5)
    render('tepe', W_, H_, depth=True)


# ================= imparator silueti =================
@sahne
def imparator():
    M = kur(32, ufuk=(0.04, 0.008, 0.005), tepe=(0.015, 0.004, 0.004), guc=1.0)
    ipek = mat('ipek', (0.025, 0.012, 0.012), rough=0.55, mottle=0.2, mottle_scale=6, bump=[(35, 0.4, 0.008)])
    altin = M['altin']
    insan.body_obj([(V((0, 0, 0.2)), V((0, 0, 1.45)), 0.75, 0.40), (V((-0.45, 0, 1.40)), V((0.45, 0, 1.40)), 0.27, 0.27),
                    (V((-0.62, 0, 1.30)), V((-0.80, -0.15, 0.55)), 0.24, 0.34), (V((0.62, 0, 1.30)), V((0.80, -0.15, 0.55)), 0.24, 0.34)], ipek, 0.022)
    yuz = mat('yuz', (0.20, 0.09, 0.045), rough=0.6, mottle=0.12, mottle_scale=7)
    insan.body_obj([(V((0, 0, 1.55)), V((0, 0, 1.80)), 0.13, 0.12), (V((0, -0.02, 1.98)), V((0, -0.02, 2.10)), 0.24, 0.25), (V((0, -0.245, 2.05)), V((0, -0.285, 1.96)), 0.02, 0.04)], yuz, 0.012)
    insan.body_obj([(V((0, -0.19, 1.86)), V((0, -0.25, 1.50)), 0.11, 0.015)], M['siyah'], 0.008)
    for sx in (-1, 1):
        boru(M['siyah'], [(sx * 0.01, -0.27, 1.935), (sx * 0.12, -0.25, 1.90), (sx * 0.17, -0.22, 1.78)], 0.020, radii=[1.2, 1.0, 0.3])
        kure(M['siyah'], (sx * 0.085, -0.243, 2.055), (0.04, 0.012, 0.012), 2)
        boru(M['siyah'], [(sx * 0.03, -0.25, 2.10), (sx * 0.17, -0.235, 2.135)], 0.016)
        boru(altin, [(sx * 0.18, -0.36, 1.55), (sx * 0.02, -0.74, 0.55)], 0.055)
    halka(altin, (0, 0, 1.60), 0.19, 0.035)
    for z, R in ((0.62, 0.68), (0.72, 0.65)):
        halka(altin, (0, 0, z), R, 0.028)
    silindir(M['siyah'], (0, 0, 2.29), 0.215, 0.20, bevel=0.02)
    kutu(M['siyah'], (0, -0.02, 2.44), (0.86, 1.00, 0.055), 0.008)
    halka(altin, (0, 0, 2.29), 0.225, 0.020)
    boru(altin, [(-0.34, 0, 2.32), (0.34, 0, 2.32)], 0.018)
    for i in range(12):
        x = -0.40 + i * 0.0727
        for k in range(10):
            kure(altin if k % 3 else M['kizil'], (x, -0.50, 2.39 - k * 0.046), 0.019, 2)
    camera((0, -8.6, 1.45), (0, 0, 1.55), lens=100)
    alan((-2.5, -2.5, 3.2), (0, 0, 1.8), 110, (1.0, 0.70, 0.38), 1.0)
    alan((2.2, 1.0, 2.8), (0, 0, 2.0), 260, (1.0, 0.35, 0.10), 0.7)
    alan((-2.2, 1.0, 1.8), (0, 0, 1.6), 160, (1.0, 0.60, 0.25), 0.7)
    render('imparator', 1000, 1500, depth=False)


for ad in sys.argv[1:]:
    SAHNE[ad]()

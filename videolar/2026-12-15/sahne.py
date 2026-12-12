# 15.12 Derinkuyu plakaları (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
import os, sys, math, random, json
KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, '..', '..', 'motor'))
from lib import *
from model import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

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


def bitir_(ad, pos, hedef, lens, derin=True):
    camera(pos, hedef, lens=lens)
    render(ad, W_, H_, depth=derin)


def tuf(ad='tuf', renk=(0.44, 0.27, 0.15)):
    return mat(ad, renk, rough=0.95, mottle=0.35, mottle_scale=1.3, bump=[(2.2, 0.7, 0.16), (9, 0.5, 0.04), (40, 0.4, 0.008)])


# ================= 1) evin taş duvarı =================
DUVAR_KAM = ((0.0, -6.6, 2.25), (0.0, 2.0, 2.15), 37)


def delik_mi(x, z):
    """kemer biçimli gizli geçit"""
    return abs(x) < 1.08 and (z < 1.75 or math.hypot(x, z - 1.75) < 1.08)


def tas_listesi():
    r = random.Random(11); out = []
    z = 0.0; k = 0
    while z < 6.2:
        h = r.uniform(0.34, 0.50)
        x = -3.6 + r.uniform(-0.3, 0.0)
        while x < 3.6:
            w = r.uniform(0.42, 0.82)
            out.append(dict(x=x + w / 2, z=z + h / 2, w=w - 0.035, h=h - 0.035, y=r.uniform(-0.04, 0.05), s=r.randrange(9999),
                            ry=r.uniform(-0.03, 0.03)))
            x += w
        z += h; k += 1
    return out


def oda(M, delik_acik):
    tas_m = [mat('dt%d' % i, c, rough=0.92, mottle=0.30, mottle_scale=2.4, bump=[(5, 0.6, 0.06), (30, 0.5, 0.01)])
             for i, c in enumerate(((0.47, 0.34, 0.21), (0.38, 0.26, 0.16), (0.52, 0.40, 0.26), (0.33, 0.23, 0.15)))]
    taslar = tas_listesi()
    r = random.Random(3)
    for t in taslar:
        m = tas_m[r.randrange(4)]
        if delik_acik and delik_mi(t['x'], t['z']):
            continue
        kutu(m, (t['x'], 2.0 + t['y'], t['z']), (t['w'], 0.40, t['h']), 0.045, rot=(0, t['ry'], 0), jitter=0.018, seed=t['s'])
    harc = mat('harc', (0.10, 0.07, 0.045), rough=1.0, bump=[(8, 0.6, 0.04)])
    # harç: delik kısmı boş
    levha(harc, [(-3.8, 0), (-1.15, 0), (-1.15, 3.0), (1.15, 3.0), (1.15, 0), (3.8, 0), (3.8, 6.4), (-3.8, 6.4)], 2.16, 2.24, 0.0)
    if not delik_acik:
        levha(harc, [(-1.15, 0), (1.15, 0), (1.15, 3.0), (-1.15, 3.0)], 2.16, 2.24, 0.0)
    # zemin, yan duvarlar, kirişler
    zm = tuf('zem', (0.20, 0.12, 0.07))
    for i in range(-5, 6):
        for j in range(-8, 4):
            kutu(zm, (i * 0.85 + (j % 2) * 0.4, j * 0.62 + 0.3, -0.12), (0.83, 0.60, 0.22), 0.03, jitter=0.008, seed=i * 37 + j)
    yan = tuf('yan', (0.34, 0.22, 0.13))
    for sx in (-1, 1):
        kutu(yan, (sx * 3.35, -0.5, 3.0), (0.6, 6.0, 6.4), 0.05)
    for y in (-0.6, 1.3):
        silindir(M['ahsap'], (0, y, 5.35), 0.16, 7.0, rot=(0, PI / 2, 0))
    # küpler, halı, kandil
    kil = mat('kil', (0.32, 0.11, 0.04), rough=0.7, mottle=0.25, mottle_scale=4, bump=[(25, 0.3, 0.006)])
    for (x, y, s) in ((-2.0, 1.2, 1.0), (-1.55, 1.45, 0.7), (2.05, 1.25, 0.85)):
        kure(kil, (x, y, 0.45 * s), (0.34 * s, 0.34 * s, 0.46 * s), 4)
        silindir(kil, (x, y, 0.92 * s), 0.12 * s, 0.18 * s, r2=0.17 * s)
    hali = mat('hali', (0.20, 0.02, 0.015), rough=1.0, mottle=0.4, mottle_scale=3, bump=[(60, 0.5, 0.006)])
    kutu(hali, (0.1, -0.4, 0.02), (2.6, 2.0, 0.03), 0.01)
    lx, ly = 1.75, 0.7
    kutu(M['ahsap'], (lx, ly, 0.55), (0.55, 0.55, 0.06), 0.015)
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2):
            kutu(M['ahsap'], (lx + dx, ly + dy, 0.27), (0.06, 0.06, 0.52), 0.008)
    silindir(M['altin2'], (lx, ly, 0.62), 0.11, 0.06)
    silindir(emit('lamba', (1.0, 0.55, 0.14), 14.0), (lx, ly, 0.78), 0.075, 0.24).visible_shadow = False
    silindir(M['altin2'], (lx, ly, 0.93), 0.11, 0.05)
    point((lx - 0.05, ly - 0.25, 0.95), 90, (1.0, 0.55, 0.18), 0.12)
    alan((-2.6, -3.2, 3.8), (0, 2, 2.0), 210, (1.0, 0.76, 0.50), 1.6)
    alan((2.8, -1.5, 4.6), (0.3, 2, 3.0), 70, (0.55, 0.68, 1.0), 1.0)
    return taslar


@sahne
def duvar():
    M = kur(30)
    taslar = oda(M, False)
    bitir_('duvar', *DUVAR_KAM)
    # kopacak taşların ekran çokgenleri (kurgu için)
    sc = bpy.context.scene; cam = sc.camera
    sc.render.resolution_x, sc.render.resolution_y = W_, H_
    bpy.context.view_layer.update()
    liste = []
    for t in taslar:
        if not delik_mi(t['x'], t['z']):
            continue
        pts = []
        for y in (2.0 + t['y'] - 0.2, 2.0 + t['y'] + 0.2):
            for dx in (-t['w'] / 2 - 0.02, t['w'] / 2 + 0.02):
                for dz in (-t['h'] / 2 - 0.02, t['h'] / 2 + 0.02):
                    c = world_to_camera_view(sc, cam, Vector((t['x'] + dx, y, t['z'] + dz)))
                    pts.append((c.x * W_, (1 - c.y) * H_))
        liste.append(pts)
    json.dump(liste, open(f"{OUT}/taslar.json", 'w'))


@sahne
def delik():
    M = kur(30)
    oda(M, True)
    # geçit: aşağı inen tünel, derinde meşale
    t = tuf('gecit', (0.36, 0.21, 0.11))
    r = random.Random(8)
    for i in range(14):
        y = 2.45 + i * 0.42; dz = -i * 0.13
        for k in range(17):
            a = -0.25 + k / 16 * (PI + 0.5)
            x = math.cos(a) * 1.35; z = max(1.55 + math.sin(a) * 1.55, 0.0) + dz
            kure(t, (x + r.uniform(-.08, .08), y + r.uniform(-.1, .1), z), (r.uniform(.24, .36), 0.34, r.uniform(.24, .36)), 3, smooth=False)
        kutu(t, (0, y, dz - 0.16), (2.6, 0.44, 0.26), 0.05, jitter=0.02, seed=i)
    kutu(M['siyah'], (0, 9.0, 0), (8, 0.2, 9), 0.0)
    point((0.75, 4.9, 0.9), 75, (1.0, 0.45, 0.10), 0.15)
    point((-0.7, 6.8, 0.4), 50, (1.0, 0.40, 0.08), 0.15)
    silindir(emit('mes', (1.0, 0.36, 0.03), 7), (0.98, 4.85, 1.0), 0.07, 0.30, r2=0.004).visible_shadow = False
    silindir(M['ahsap'], (1.0, 4.85, 0.72), 0.035, 0.3)
    bitir_('delik', *DUVAR_KAM)


@sahne
def balyoz():
    M = kur(28, ufuk=(0.25, 0.17, 0.10), tepe=(0.10, 0.10, 0.12), guc=0.8, yer=(0.1, 0.07, 0.04))
    demir = mat('bd', (0.10, 0.095, 0.09), rough=0.42, metal=1.0, mottle=0.3, mottle_scale=8, bump=[(30, 0.4, 0.008)])
    ahsap = mat('bsap', (0.24, 0.11, 0.035), rough=0.6, mottle=0.3, mottle_scale=14)
    silindir(ahsap, (0, 0, 1.35), 0.085, 2.7, r2=0.075)
    kutu(demir, (0, 0, 2.85), (1.15, 0.55, 0.55), 0.09)
    kutu(demir, (0, 0, 2.85), (0.34, 0.60, 0.62), 0.04)
    # sapı tutan iki el
    for z, sx in ((0.35, 1), (0.85, -1)):
        kure(M['deri'] if 'deri' in M else mat('el%d' % sx, (0.42, 0.20, 0.11), rough=0.7), (sx * 0.03, -0.02, z), (0.19, 0.17, 0.16), 4)
        for i in range(4):
            boru(mat('prm%d%d' % (i, sx), (0.42, 0.20, 0.11), rough=0.7), [(-sx * 0.14, -0.14, z - 0.12 + i * 0.08), (sx * 0.02, -0.17, z - 0.12 + i * 0.08), (sx * 0.15, -0.08, z - 0.11 + i * 0.08)], 0.037)
        boru(mat('kol%d' % sx, (0.10, 0.075, 0.05), rough=0.95), [(sx * 0.12, -0.05, z - 0.05), (sx * 0.55, -0.15, z - 0.55), (sx * 1.0, -0.3, z - 1.3)], 0.14)
    alan((-3, -4, 4), (0, 0, 2), 260, (1.0, 0.75, 0.48), 1.8)
    alan((3, -2, 2), (0, 0, 2), 90, (0.5, 0.65, 1.0), 1.0)
    bitir_('balyoz', (0.0, -11.0, 1.65), (0.0, 0, 1.65), 70, derin=False)


# ================= 2) yeraltı salonu =================
def kemer_pts(cx, z0, gen, yuk, n=14):
    r = gen / 2; duz = z0 + max(yuk - r, 0.1)
    p = [(cx - r, z0)]
    for i in range(n + 1):
        a = PI - i / n * PI
        p.append((cx + math.cos(a) * r, duz + math.sin(a) * r))
    p.append((cx + r, z0))
    return p


def oyuk_duvar(malz, x0, x1, z0, z1, y, kal, acikliklar, ad='d'):
    o = levha(malz, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y, y + kal, 0.0)
    for i, (cx, zz, g, h) in enumerate(acikliklar):
        k = levha(malz, kemer_pts(cx, zz, g, h), y - 0.3, y + kal + 0.3, 0.0)
        k.hide_render = True; k.hide_viewport = True
        md = o.modifiers.new('o%d' % i, 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = k; md.solver = 'EXACT'
    rm_ = o.modifiers.new('r', 'REMESH'); rm_.mode = 'VOXEL'; rm_.voxel_size = 0.07; rm_.use_smooth_shade = True
    tx = bpy.data.textures.new('n' + ad, 'CLOUDS'); tx.noise_scale = 0.65; tx.noise_depth = 3
    dm = o.modifiers.new('dp', 'DISPLACE'); dm.texture = tx; dm.strength = 0.22; dm.mid_level = 0.5; dm.texture_coords = 'GLOBAL'
    return o


@sahne
def sehir():
    M = kur(30, ufuk=(0.03, 0.018, 0.01), tepe=(0.008, 0.008, 0.012))
    t = tuf('s', (0.46, 0.27, 0.13)); t2 = tuf('s2', (0.36, 0.21, 0.11))
    acik = [(-2.1, 0.0, 1.5, 2.2), (0.15, 0.0, 1.8, 2.7), (2.35, 0.0, 1.3, 2.0),
            (-2.25, 3.25, 1.05, 1.5), (-0.55, 3.45, 1.2, 1.7), (1.25, 3.3, 1.0, 1.45), (2.7, 3.45, 0.95, 1.35),
            (-1.35, 5.95, 0.85, 1.2), (0.75, 6.1, 0.95, 1.3), (2.35, 5.9, 0.7, 1.0)]
    oyuk_duvar(t, -4.6, 4.6, -0.4, 9.0, 3.0, 0.7, acik, 'a')
    # odaların arka duvarı ve ışıkları
    oyuk_duvar(t2, -4.6, 4.6, -0.4, 9.0, 5.6, 0.5, [(0.3, 0.0, 1.0, 1.7), (-2.2, 0.0, 0.8, 1.4)], 'b')
    for i, (cx, zz, g, h) in enumerate(acik):
        guc = (90, 140, 70, 45, 60, 40, 35, 25, 30, 18)[i]
        point((cx + 0.35, 4.6, zz + h * 0.55), guc, (1.0, 0.47, 0.12), 0.12)
        kutu(t2, (cx, 4.6, zz - 0.12), (g + 0.5, 2.0, 0.24), 0.05, jitter=0.02, seed=i)
    point((0.3, 7.2, 1.2), 160, (1.0, 0.40, 0.08), 0.3); point((-2.2, 7.0, 1.0), 60, (1.0, 0.40, 0.08), 0.3)
    # kat sahanlıkları ve merdiven
    for z, x0, x1 in ((3.1, -4.2, 3.9), (5.8, -2.6, 3.4)):
        for k in range(int((x1 - x0) / 0.7)):
            kutu(t2, (x0 + k * 0.7 + 0.35, 2.75, z), (0.68, 0.75, 0.24), 0.05, jitter=0.03, seed=k + int(z * 10))
    for i in range(13):
        kutu(t2, (-3.55 + i * 0.19, 2.35, 0.12 + i * 0.245), (0.34, 0.6, 0.20), 0.03, jitter=0.012, seed=i + 50)
    zemin(M, tuf('zz', (0.25, 0.14, 0.07)), 30, 160, 0.05)
    kutu(M['siyah'], (0, 6.9, 4.0), (14, 0.2, 14), 0.0)
    # yan duvarlar
    for sx in (-1, 1):
        r = random.Random(sx + 9)
        for i in range(70):
            kure(t2, (sx * r.uniform(4.0, 4.6), r.uniform(-1.5, 3.0), r.uniform(0, 8.5)), (r.uniform(.5, .9), r.uniform(.5, .9), r.uniform(.5, .9)), 3, smooth=False)
    # sarkan tavan
    r = random.Random(4)
    for i in range(60):
        kure(t2, (r.uniform(-4.5, 4.5), r.uniform(-0.5, 3.0), r.uniform(8.6, 9.4)), (r.uniform(.5, 1.0), r.uniform(.5, 1.0), r.uniform(.35, .7)), 3, smooth=False)
    # meşaleler
    for (x, z) in ((-1.05, 2.0), (1.45, 2.0), (-1.45, 4.55), (2.0, 4.6), (-0.3, 7.0)):
        silindir(M['ahsap'], (x, 2.72, z - 0.22), 0.035, 0.36, rot=(0.35, 0, 0))
        silindir(emit('m%d%d' % (int(x * 10), int(z)), (1.0, 0.34, 0.03), 7), (x, 2.62, z + 0.12), 0.08, 0.34, r2=0.004).visible_shadow = False
        point((x, 2.35, z + 0.2), 42, (1.0, 0.48, 0.13), 0.1)
    # insanlar
    elb = [dict(ten=mat('t%d' % i, (0.40, 0.20, 0.11), rough=0.7), ust=mat('u%d' % i, c, rough=0.95), alt=mat('a%d' % i, (0.09, 0.06, 0.04), rough=0.95))
           for i, c in enumerate(((0.35, 0.05, 0.02), (0.12, 0.14, 0.22), (0.45, 0.34, 0.18), (0.18, 0.20, 0.09)))]
    for i, (x, y, z, yaw, poz) in enumerate(((-0.55, 1.2, 0.0, -1.2, 'fener'), (1.25, 1.9, 0.0, -2.3, 'dur'), (2.2, 2.75, 3.22, -1.6, 'dur'),
                                            (-1.5, 2.7, 3.22, -0.4, 'fener'), (0.9, 2.7, 5.92, -1.9, 'dur'), (-2.6, 0.8, 0.0, -0.3, 'otur'))):
        a = kisi(M, (x, y, z), yaw, elb[i % 4], poz, basortu=elb[(i + 1) % 4]['ust'] if i % 2 else None, s=0.92)
        if poz == 'fener':
            el = a['eller'][0]
            kure(emit('f%d' % i, (1.0, 0.6, 0.15), 30), (el.x, el.y, el.z + 0.06), 0.06, 2).visible_shadow = False
            point((el.x, el.y - 0.15, el.z + 0.15), 16, (1.0, 0.55, 0.18), 0.08)
    kil = mat('kil2', (0.32, 0.11, 0.04), rough=0.7, mottle=0.25, mottle_scale=4)
    for (x, y, s) in ((2.9, 1.2, 1.0), (3.25, 1.7, 0.75), (-2.0, 2.2, 0.7)):
        kure(kil, (x, y, 0.45 * s), (0.34 * s, 0.34 * s, 0.46 * s), 4)
        silindir(kil, (x, y, 0.92 * s), 0.12 * s, 0.18 * s, r2=0.17 * s)
    alan((-3.0, -3.0, 6.0), (0, 3, 3), 130, (1.0, 0.72, 0.45), 2.0)
    alan((3.5, -2.0, 8.0), (0, 3, 5), 60, (0.45, 0.6, 1.0), 2.0)
    bitir_('sehir', (0.0, -10.0, 3.6), (0.0, 3.0, 3.55), 40)


# ================= 3) Kapadokya =================
@sahne
def kapadokya():
    M = kur(28, ufuk=(0.60, 0.32, 0.16), tepe=(0.06, 0.09, 0.22), guc=0.75, yer=(0.20, 0.11, 0.05))
    govde = mat('pg', (0.56, 0.36, 0.20), rough=0.95, mottle=0.28, mottle_scale=0.9, bump=[(1.2, 0.7, 0.25), (6, 0.5, 0.05)])
    sapka = mat('ps', (0.20, 0.11, 0.065), rough=0.95, mottle=0.3, mottle_scale=1.5, bump=[(2, 0.7, 0.15), (9, 0.5, 0.03)])
    pencere = mat('pp', (0.012, 0.008, 0.006), rough=1.0)
    isikli = emit('pi', (1.0, 0.46, 0.08), 2.2)
    def baca(x, y, h, rr, s):
        r = random.Random(s)
        silindir(govde, (x, y, h * 0.5), rr, h, r2=rr * 0.42, seg=48)
        silindir(govde, (x, y, h * 0.14), rr * 1.35, h * 0.28, r2=rr * 0.9, seg=48)
        silindir(sapka, (x, y, h + rr * 0.35), rr * 0.78, rr * 1.05, r2=rr * 0.05, seg=36)
        silindir(sapka, (x, y, h - rr * 0.14), rr * 0.50, rr * 0.34, r2=rr * 0.78, seg=36)
        for i in range(r.randrange(2, 6)):
            zz = r.uniform(0.12, 0.62) * h; rad = rr + (rr * 0.42 - rr) * zz / h
            ax = r.uniform(-0.6, 0.6)
            p = (x + math.sin(ax) * rad, y - math.cos(ax) * rad, zz)
            kure(isikli if r.random() < 0.35 else pencere, p, (0.13 * rr, 0.10 * rr, 0.22 * rr), 3)
    for i, (x, y, h, rr) in enumerate(((-4.6, 3, 7.4, 1.5), (-2.5, 9, 6.0, 1.15), (4.3, 1, 6.2, 1.35), (6.3, 8, 8.5, 1.7), (2.4, 17, 7.0, 1.35),
                                     (-7.5, 17, 9.0, 1.9), (-1.4, 27, 7.5, 1.5), (9.5, 24, 9.5, 2.0), (-12, 32, 10, 2.2), (4.5, 36, 8, 1.7),
                                     (-5.5, 45, 9, 2.0), (14, 45, 11, 2.4), (-18, 55, 12, 2.6), (1.0, 60, 9, 2.2))):
        baca(x, y, h, rr, i + 3)
    zemin(M, mat('yr', (0.30, 0.17, 0.08), rough=0.97, mottle=0.4, mottle_scale=0.25, bump=[(1.2, 0.6, 0.2), (8, 0.4, 0.04)]), 300, 260, 0.35,
          tepeler=((-22, 70, 14, 5.0), (25, 80, 18, 6.0), (0, 130, 40, 7.0)))
    # taş ev
    ev = tuf('ev', (0.52, 0.34, 0.19))
    kutu(ev, (0.3, 2.6, 0.85), (2.6, 2.0, 1.7), 0.08, jitter=0.02, seed=2)
    kutu(ev, (-0.3, 2.9, 2.05), (1.4, 1.5, 0.8), 0.07, jitter=0.02, seed=5)
    kutu(pencere, (0.85, 1.58, 0.55), (0.55, 0.1, 1.05), 0.02)
    kutu(isikli, (-0.35, 1.58, 1.0), (0.42, 0.08, 0.48), 0.02)
    kutu(isikli, (-0.3, 2.14, 2.1), (0.3, 0.08, 0.34), 0.02)
    ot = mat('ot', (0.07, 0.09, 0.025), rough=0.95, mottle=0.5, mottle_scale=6, bump=[(12, 0.9, 0.12)])
    r = random.Random(12)
    for i in range(70):
        x = r.uniform(-14, 14); y = r.uniform(-6, 30)
        if abs(x) < 2.3 and 0 < y < 5:
            continue
        kure(ot, (x, y, 0.08), (r.uniform(.15, .45), r.uniform(.15, .45), r.uniform(.08, .2)), 3, smooth=False)
    sun((-0.85, -0.35, 0.28), 4.2, (1.0, 0.62, 0.32), 1.5)
    sun((0.6, -0.6, 0.6), 0.5, (0.45, 0.6, 1.0), 6)
    bitir_('kapadokya', (0.0, -17.0, 4.2), (0.0, 8.0, 4.5), 34)


# ================= 4) taş kapı =================
KAPI_KAM = ((0.0, -6.4, 1.95), (0.0, 1.0, 1.80), 40)


@sahne
def koridor():
    M = kur(30, ufuk=(0.02, 0.012, 0.008), tepe=(0.006, 0.006, 0.01))
    t = tuf('k', (0.40, 0.23, 0.11))
    r = random.Random(21)
    for i in range(12):
        y = 1.35 + i * 0.55
        for k in range(19):
            a = -0.2 + k / 18 * (PI + 0.4)
            x = math.cos(a) * 1.75; z = max(1.15 + math.sin(a) * 1.75, 0.0)
            kure(t, (x + r.uniform(-.08, .08), y + r.uniform(-.1, .1), z), (r.uniform(.3, .45), 0.42, r.uniform(.3, .45)), 3, smooth=False)
    zemin(M, tuf('kz', (0.24, 0.14, 0.07)), 24, 140, 0.04)
    kutu(M['siyah'], (0, 8.4, 2), (8, 0.2, 8), 0.0)
    for (x, y) in ((1.0, 2.6), (-1.0, 4.4), (0.9, 6.4)):
        silindir(M['ahsap'], (x * 1.22, y, 1.45), 0.035, 0.36)
        silindir(emit('km%d' % int(y * 10), (1.0, 0.34, 0.03), 7), (x * 1.18, y, 1.77), 0.075, 0.30, r2=0.004).visible_shadow = False
        point((x * 0.85, y - 0.2, 1.8), 45, (1.0, 0.47, 0.12), 0.12)
    alan((0.0, -2.0, 4.0), (0, 2, 1), 70, (1.0, 0.72, 0.45), 1.5)
    bitir_('koridor', *KAPI_KAM)


@sahne
def cerceve():
    """kapının önündeki söve ve kemer (saydam ortalı plaka)"""
    M = kur(30, ufuk=(0.05, 0.03, 0.018), tepe=(0.012, 0.01, 0.014))
    t = tuf('c', (0.46, 0.28, 0.14))
    oyuk_duvar(t, -4.2, 4.2, -0.3, 6.5, -0.15, 0.5, [(0.0, -0.6, 2.20, 3.35)], 'c')
    alan((-2.8, -3.0, 3.4), (0, 0, 1.4), 120, (1.0, 0.70, 0.42), 1.4)
    alan((2.8, -2.4, 2.2), (0, 0, 1.2), 45, (0.5, 0.62, 1.0), 1.0)
    point((0.0, 0.65, 2.7), 14, (1.0, 0.5, 0.15), 0.1)
    bitir_('cerceve', *KAPI_KAM)


@sahne
def degirmen():
    M = kur(34, ufuk=(0.10, 0.06, 0.035), tepe=(0.03, 0.025, 0.03))
    t = mat('dg', (0.52, 0.36, 0.20), rough=0.9, mottle=0.35, mottle_scale=2.2, bump=[(4, 0.7, 0.07), (24, 0.6, 0.014)])
    R = 1.55
    o = silindir(t, (0, 0.62, 1.40), R, 0.42, seg=96, rot=(PI / 2, 0, 0), bevel=0.07)
    delik_ = silindir(t, (0, 0.62, 1.40), 0.22, 1.2, seg=48, rot=(PI / 2, 0, 0))
    delik_.hide_render = True; delik_.hide_viewport = True
    md = o.modifiers.new('d', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = delik_
    halka(t, (0, 0.41, 1.40), 0.36, 0.055, rot=(PI / 2, 0, 0))
    halka(t, (0, 0.41, 1.40), R - 0.15, 0.04, rot=(PI / 2, 0, 0))
    r = random.Random(2)
    for i in range(10):
        a = i / 10 * 2 * PI
        boru(t, [(math.cos(a) * 0.52, 0.41, 1.40 + math.sin(a) * 0.52), (math.cos(a) * (R - 0.32), 0.41, 1.40 + math.sin(a) * (R - 0.32))], 0.032)
    alan((-1.2, -4.0, 3.0), (0, 0.5, 1.4), 130, (1.0, 0.72, 0.45), 2.6)
    alan((1.8, -3.0, 1.0), (0, 0.5, 1.4), 40, (1.0, 0.6, 0.3), 2.0)
    bitir_('degirmen', *KAPI_KAM)


if __name__ == '__main__':
    for ad in sys.argv[1:]:
        SAHNE[ad]()

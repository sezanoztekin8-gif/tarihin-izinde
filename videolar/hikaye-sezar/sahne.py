# Hikâye: Sezar ve korsanlar. 3B plakalar ve karakter çıkartmaları (Blender, Cycles CPU).
# Kullanım: PLATE=<klasör> python3 sahne.py <ad> ...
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


def kur(samples=24, ufuk=(0.05, 0.03, 0.02), tepe=(0.015, 0.012, 0.016), guc=1.0, yer=(0.04, 0.025, 0.015)):
    reset(samples=samples, look='AgX - Medium High Contrast')
    world_grad(ufuk, tepe, guc, yer)
    return malzeme()


# ====================== karakter ======================
R = 0.27                      # kafa yarıçapı
BAS = V((0, 0, 1.33))


def _izdusum(u, v, kat):
    r = R + 0.0028 * kat
    return (u, -math.sqrt(max(r * r - u * u - v * v, 0.0004)), v)


def _ag(kafa, verts, faces, m):
    ob = mesh_obj('yuz', verts, faces, m, True)
    ob.parent = kafa
    return ob


def yama(kafa, pts, m, kat=1, n=7):
    """(u sağ, v yukarı) çokgenini kafanın ön yüzüne yapıştırır"""
    cu = sum(p[0] for p in pts) / len(pts); cv_ = sum(p[1] for p in pts) / len(pts)
    k = len(pts)
    verts = [_izdusum(cu, cv_, kat)]
    for s in range(1, n + 1):
        for u, v in pts:
            verts.append(_izdusum(cu + (u - cu) * s / n, cv_ + (v - cv_) * s / n, kat))
    faces = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]
    for s in range(n - 1):
        a, b = 1 + s * k, 1 + (s + 1) * k
        faces += [(a + i, b + i, b + (i + 1) % k, a + (i + 1) % k) for i in range(k)]
    return _ag(kafa, verts, faces, m)


def elips(kafa, u, v, rx, ry, m, kat=1):
    return yama(kafa, [(u + rx * math.cos(i / 28 * 2 * PI), v + ry * math.sin(i / 28 * 2 * PI)) for i in range(28)], m, kat)


def cizgi(kafa, pts, kalin, m, kat=2, uc=0.55):
    """yüze yapışık kalın çizgi (uçları incelir)"""
    yol_ = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        for i in range(6):
            t = i / 6
            yol_.append((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t))
    yol_.append(pts[-1])
    n = len(yol_)
    verts = []
    for i, (u, v) in enumerate(yol_):
        a = yol_[max(i - 1, 0)]; b = yol_[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        g = kalin / 2 * (uc + (1 - uc) * math.sin(PI * (i + 0.5) / n) ** 0.5)
        for s in (-1, -0.33, 0.33, 1):
            verts.append(_izdusum(u + nx * g * s, v + ny * g * s, kat))
    faces = [(i * 4 + j, i * 4 + 4 + j, i * 4 + 5 + j, i * 4 + 1 + j) for i in range(n - 1) for j in range(3)]
    return _ag(kafa, verts, faces, m)


def kapak(kafa, kosul, m, sis=0.018):
    """kafanın bir bölümünü saran kabuk (saç, sakal, bandana)"""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    sil = [f for f in bm.faces if not all(kosul(v.co) for v in f.verts)]
    bmesh.ops.delete(bm, geom=sil, context='FACES')
    for v in bm.verts:
        v.co = v.co.normalized() * (R + sis)
    me = bpy.data.meshes.new('kapak'); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new('kapak', me)); ob.parent = kafa
    md = ob.modifiers.new('k', 'SOLIDIFY'); md.thickness = 0.012; md.offset = 1
    return ob


def yuz(kafa, ifade, F):
    ak, koyu, agiz, dil, dis_, yanak, kas, ten = F['ak'], F['koyu'], F['agiz'], F['dil'], F['dis'], F['yanak'], F['kas'], F['ten']
    g = F.get('bakis', (0.0, 0.0))
    kure(ten, (0, -R - 0.006, -0.035), (0.042, 0.040, 0.038), 3, parent=kafa)       # burun
    for sx in (-1, 1):
        kure(ten, (sx * R * 0.99, 0.0, -0.02), (0.035, 0.05, 0.065), 3, parent=kafa)  # kulak
        elips(kafa, sx * 0.165, -0.055, 0.038, 0.024, yanak, 0.4)
    # gözler
    kapali = {'gul': 'mutlu', 'uyku': 'uyku', 'esne': 'uyku'}.get(ifade)
    for sx in (-1, 1):
        u, v = sx * 0.095, 0.030
        if ifade == 'sok' or ifade == 'korku':
            elips(kafa, u, v + 0.005, 0.064, 0.082, koyu, 0.6); elips(kafa, u, v + 0.005, 0.056, 0.074, ak, 1.4)
            elips(kafa, u + g[0], v + g[1], 0.019, 0.022, koyu, 2.2); elips(kafa, u + g[0] + 0.008, v + g[1] + 0.009, 0.006, 0.006, ak, 3.0)
        elif kapali == 'mutlu':
            cizgi(kafa, [(u - 0.055, v - 0.012), (u - 0.028, v + 0.022), (u, v + 0.032), (u + 0.028, v + 0.022), (u + 0.055, v - 0.012)], 0.022, koyu)
        elif kapali == 'uyku':
            cizgi(kafa, [(u - 0.055, v + 0.012), (u - 0.028, v - 0.014), (u, v - 0.022), (u + 0.028, v - 0.014), (u + 0.055, v + 0.012)], 0.018, koyu)
        else:
            ry = 0.040 if ifade == 'sirit' else 0.064
            elips(kafa, u, v, 0.055, ry + 0.007, koyu, 0.6); elips(kafa, u, v, 0.049, ry, ak, 1.4)
            elips(kafa, u + g[0], v + g[1], 0.030, min(0.033, ry), koyu, 2.2)
            elips(kafa, u + g[0] + 0.011, v + g[1] + 0.012, 0.010, 0.010, ak, 3.0)
    # kaşlar
    K = {'sakin': ((0.118, 0.128), (0.135, 0.165)), 'sirit': ((0.078, 0.140), (0.078, 0.140)), 'gul': ((0.150, 0.150), (0.150, 0.150)),
         'sok': ((0.185, 0.172), (0.185, 0.172)), 'esne': ((0.150, 0.135), (0.150, 0.135)), 'kizgin': ((0.072, 0.150), (0.072, 0.150)),
         'konus': ((0.135, 0.140), (0.135, 0.140)), 'uyku': ((0.108, 0.112), (0.108, 0.112)), 'korku': ((0.185, 0.130), (0.185, 0.130)),
         'dusun': ((0.110, 0.108), (0.165, 0.160))}[ifade]
    for sx, (ic_, dis2) in zip((-1, 1), K):
        cizgi(kafa, [(sx * 0.040, ic_), (sx * 0.100, (ic_ + dis2) / 2 + 0.016), (sx * 0.158, dis2)], 0.028, kas, 3.2)
    # ağız
    m0 = -0.112
    if ifade == 'sakin':
        cizgi(kafa, [(-0.075, m0 + 0.002), (-0.025, m0 - 0.024), (0.035, m0 - 0.016), (0.085, m0 + 0.022)], 0.020, agiz)
    elif ifade == 'sirit':
        pts = [(-0.115 + 0.23 * i / 14, m0 + 0.012 + 0.016 * ((i - 7) / 7) ** 2) for i in range(15)]
        pts += [(0.115 * math.cos(-PI * i / 14), m0 + 0.018 + 0.078 * math.sin(-PI * i / 14)) for i in range(1, 14)]
        yama(kafa, pts, agiz, 1.2)
        cizgi(kafa, [(-0.090, m0 - 0.002), (0, m0 - 0.010), (0.090, m0 - 0.002)], 0.024, dis_, 2.6, uc=0.3)
    elif ifade in ('gul', 'sok', 'esne', 'kizgin', 'konus', 'korku', 'uyku', 'dusun'):
        if ifade == 'gul':
            pts = [(-0.105 + 0.21 * i / 14, m0 + 0.030) for i in range(15)]
            pts += [(0.105 * math.cos(-PI * i / 14), m0 + 0.030 + 0.115 * math.sin(-PI * i / 14)) for i in range(1, 14)]
            yama(kafa, pts, agiz, 1.2)
            cizgi(kafa, [(-0.082, m0 + 0.014), (0.082, m0 + 0.014)], 0.026, dis_, 2.6, uc=0.6)
            elips(kafa, 0, m0 - 0.053, 0.050, 0.024, dil, 2.0)
        elif ifade == 'sok':
            elips(kafa, 0, m0 - 0.022, 0.052, 0.066, agiz, 1.2)
        elif ifade == 'esne':
            elips(kafa, 0, m0 - 0.018, 0.060, 0.080, agiz, 1.2); elips(kafa, 0, m0 - 0.062, 0.036, 0.020, dil, 2.0)
        elif ifade == 'kizgin':
            pts = [(-0.085, m0 - 0.045), (-0.055, m0 + 0.006), (0, m0 + 0.022), (0.055, m0 + 0.006), (0.085, m0 - 0.045), (0.04, m0 - 0.034), (0, m0 - 0.028), (-0.04, m0 - 0.034)]
            yama(kafa, pts, agiz, 1.2)
            cizgi(kafa, [(-0.048, m0 - 0.002), (0, m0 + 0.008), (0.048, m0 - 0.002)], 0.018, dis_, 2.6, uc=0.3)
        elif ifade == 'konus':
            elips(kafa, 0.008, m0 - 0.012, 0.055, 0.042, agiz, 1.2); elips(kafa, 0.008, m0 - 0.033, 0.030, 0.014, dil, 2.0)
        elif ifade == 'korku':
            cizgi(kafa, [(-0.085, m0 - 0.030), (-0.045, m0 - 0.002), (0, m0 - 0.028), (0.045, m0 - 0.002), (0.085, m0 - 0.030)], 0.022, agiz)
        elif ifade == 'uyku':
            elips(kafa, 0.02, m0 - 0.008, 0.022, 0.026, agiz, 1.2)
        else:
            cizgi(kafa, [(-0.055, m0 - 0.012), (0.01, m0 - 0.006), (0.065, m0 + 0.008)], 0.020, agiz)


KOL = {'asagi': (0.07, -0.02, -0.46), 'bel': (0.02, -0.04, -0.31), 'uzan': (0.10, -0.40, -0.10), 'parmak': (0.20, -0.12, 0.40),
       'ileri': (0.40, -0.22, 0.06), 'yukari': (0.24, -0.08, 0.34), 'capraz': (-0.27, -0.23, -0.15), 'tomar': (-0.07, -0.34, -0.14),
       'karin': (-0.10, -0.22, -0.33), 'agiz': (-0.12, -0.33, 0.10)}


def adam(ad, tip, ifade, sol, sag, egim=(0, 0, 0), bakis=(0.0, 0.0)):
    reset(samples=22, look='AgX - Medium High Contrast')
    world((0.55, 0.48, 0.48), 0.40)
    M = malzeme()
    ten = mat('cten', {'sezar': (0.55, 0.28, 0.15), 'k1': (0.34, 0.15, 0.075), 'k2': (0.45, 0.21, 0.11), 'vali': (0.55, 0.27, 0.17)}[tip], rough=0.55, mottle=0.05, mottle_scale=8, spec=0.3)
    F = dict(ten=ten, ak=mat('ak', (0.80, 0.80, 0.76), rough=0.35, emis=((1, 1, 1), 0.12)), koyu=mat('koyu', (0.012, 0.007, 0.005), rough=0.3, spec=0.5),
             agiz=mat('agiz', (0.075, 0.006, 0.006), rough=0.6), dil=mat('dil', (0.45, 0.07, 0.07), rough=0.6), dis=mat('dis', (0.78, 0.74, 0.62), rough=0.4, emis=((1, 0.95, 0.85), 0.08)),
             yanak=mat('yanak', (0.55, 0.12, 0.08) if tip != 'k1' else (0.34, 0.09, 0.05), rough=0.7),
             kas=mat('kas', {'sezar': (0.035, 0.015, 0.006), 'k1': (0.006, 0.005, 0.004), 'k2': (0.05, 0.022, 0.008), 'vali': (0.16, 0.15, 0.14)}[tip], rough=0.7), bakis=bakis)

    def bez(n, c, r=0.9):
        return mat(n, c, rough=r, mottle=0.14, mottle_scale=7, bump=[(45, 0.35, 0.006)])
    deri = mat('deri', (0.085, 0.032, 0.012), rough=0.6, mottle=0.2, mottle_scale=10)
    kahraman = tip == 'sezar' and ad.endswith('kahraman')
    if tip == 'sezar':
        giysi, kol, bacak = bez('tunik', (0.72, 0.68, 0.58)), None, ten
        if kahraman:
            giysi = bez('tunik_k', (0.40, 0.015, 0.012))
    elif tip == 'k1':
        giysi, kol, bacak = bez('yelek', (0.070, 0.030, 0.014)), bez('gomlek', (0.42, 0.33, 0.19)), bez('salvar', (0.022, 0.024, 0.040))
    elif tip == 'k2':
        giysi, kol, bacak = bez('gomlek2', (0.012, 0.10, 0.11)), None, bez('salvar2', (0.11, 0.05, 0.020))
    else:
        giysi, kol, bacak = bez('toga', (0.72, 0.69, 0.60)), bez('toga2', (0.72, 0.69, 0.60)), ten
    iri = {'k1': 1.22, 'k2': 0.90, 'vali': 1.25, 'sezar': 1.0}[tip]
    # gövde
    insan.body_obj([(V((0, 0, 0.66)), V((0, 0, 0.92)), 0.170 * iri, 0.165 * iri),
                    (V((-0.14 * iri, 0, 0.94)), V((0.14 * iri, 0, 0.94)), 0.115 * iri, 0.115 * iri)], giysi, 0.014)
    boy_ = 0.26 if tip == 'vali' else (0.34 if tip in ('sezar',) else 0.20)
    silindir(giysi, (0, 0, 0.68 - boy_ / 2), 0.215 * iri, boy_, r2=0.165 * iri, seg=40, bevel=0.015)
    if tip == 'vali':
        silindir(giysi, (0, 0, 0.29), 0.27, 0.36, r2=0.21, seg=40, bevel=0.015)
    halka(deri, (0, 0, 0.70), 0.178 * iri, 0.028)
    kutu(M['altin2'], (0, -0.180 * iri - 0.022, 0.70), (0.075, 0.03, 0.065), 0.01)
    # bacaklar, ayaklar
    for s in (-1, 1):
        kalca = V((s * 0.095 * iri, 0, 0.56)); ayak = V((s * 0.125 * iri, -0.01, 0.075))
        insan.body_obj([(kalca, (kalca + ayak) / 2 + V((0, -0.015, 0)), 0.085 * iri, 0.062 * iri), ((kalca + ayak) / 2 + V((0, -0.015, 0)), ayak, 0.062 * iri, 0.046)], bacak, 0.012)
        kure(deri, (s * 0.128 * iri, -0.045, 0.045), (0.072, 0.125, 0.048), 3)
    # kollar
    eller = []
    for s, poz in ((-1, sol), (1, sag)):
        omuz = V((s * 0.215 * iri, 0, 0.955))
        dx, dy, dz = KOL[poz]
        hedef = omuz + V((s * dx, dy, dz))
        if poz == 'capraz':
            hedef.z += 0.04 * s; hedef.y -= 0.02 * s
        bukum = (s, -0.2, -0.2) if poz in ('bel', 'karin', 'capraz', 'tomar') else (s, 0.6, -0.6)
        dirsek, el = insan.ik(omuz, hedef, 0.245, 0.225, bukum)
        insan.body_obj([(omuz, dirsek, 0.078 * iri, 0.062 * iri)], kol or giysi, 0.012)
        insan.body_obj([(dirsek, el, 0.058 * iri, 0.042)], (kol if tip == 'vali' else ten), 0.011)
        yon = (el - dirsek).normalized()
        insan.body_obj([(el, el + yon * 0.055, 0.055, 0.048), (el, el + V((-s * 0.05, -0.02, 0.035)), 0.030, 0.022)], ten, 0.008)
        if poz == 'parmak':
            insan.body_obj([(el + yon * 0.05, el + V((0, 0, 0.19)), 0.026, 0.022)], ten, 0.007)
        if tip in ('sezar', 'k2'):
            halka(M['altin2'] if tip == 'sezar' else deri, el - yon * 0.045, 0.050, 0.013, rot=(yon.to_track_quat('Z', 'Y').to_euler()))
        eller.append(el)
    # boyun + kafa
    insan.body_obj([(V((0, 0, 1.00)), V((0, 0, 1.12)), 0.075 * iri, 0.070)], ten, 0.010)
    kafa = bos_ob('kafa', BAS, egim)
    kure(ten, (0, 0, 0), R, 5, parent=kafa)
    yuz(kafa, ifade, F)

    if tip == 'sezar':
        sac = mat('sac_s', (0.055, 0.022, 0.008), rough=0.55, mottle=0.3, mottle_scale=20, bump=[(25, 0.7, 0.012)])
        kapak(kafa, lambda d: d.z > -0.42 * d.y + 0.22 or (d.y > 0.35 and d.z > -0.35), sac, 0.020)
        rn = random.Random(5)
        for i in range(15):
            a = -1.15 + 2.3 * i / 14
            z = 0.66 - 0.10 * abs(a) + rn.uniform(-0.03, 0.03)
            y = -math.sqrt(max(1 - z * z, 0)) * math.cos(a * 0.8); x = math.sqrt(max(1 - z * z, 0)) * math.sin(a * 0.8)
            kure(sac, (x * (R + 0.02), y * (R + 0.02), z * (R + 0.02)), (0.046, 0.034, 0.038), 3, parent=kafa)
        insan.body_obj([(V((-0.12, -0.140, 0.93)), V((-0.10, -0.150, 0.55)), 0.022, 0.022)], bez('serit', (0.16, 0.008, 0.10)), 0.008)
        insan.body_obj([(V((0.12, -0.140, 0.93)), V((0.10, -0.150, 0.55)), 0.022, 0.022)], bez('serit2', (0.16, 0.008, 0.10)), 0.008)
        halka(M['altin2'], (0, 0, 1.015), 0.105, 0.015, rot=(0.25, 0, 0))
    elif tip == 'k1':
        sakal = mat('sakal', (0.012, 0.008, 0.006), rough=0.75, mottle=0.3, mottle_scale=18, bump=[(22, 0.9, 0.018)])
        kapak(kafa, lambda d: (d.z < -0.60 and d.y < 0.5) or (abs(d.x) > 0.66 and d.z < -0.12 and d.y < 0.5) or (d.z < -0.45 and abs(d.x) > 0.40 and d.y < 0.3), sakal, 0.022)
        rn = random.Random(8)
        for i in range(26):
            a = rn.uniform(-1.2, 1.2); z = rn.uniform(-0.92, -0.66)
            r_ = math.sqrt(1 - z * z)
            kure(sakal, (math.sin(a) * r_ * (R + 0.02), -math.cos(a) * r_ * (R + 0.02), z * (R + 0.02)), (0.05, 0.045, 0.05), 3, parent=kafa)
        for s in (-1, 1):
            cizgi(kafa, [(0.0, -0.072), (s * 0.075, -0.082), (s * 0.150, -0.125)], 0.042, sakal, 4.5, uc=0.25)
        band = bez('bandana', (0.38, 0.018, 0.008), 0.85)
        kapak(kafa, lambda d: d.z > -0.30 * d.y + 0.40, band, 0.026)
        for s_, p_ in ((1.0, (R * 0.90, 0.10, 0.12)), (0.7, (R * 0.98, 0.13, 0.04))):
            kure(band, p_, (0.05 * s_, 0.05 * s_, 0.075 * s_), 3, parent=kafa)
        kapali_ = mat('bant', (0.008, 0.008, 0.008), rough=0.5)
        elips(kafa, 0.095, 0.030, 0.066, 0.072, kapali_, 4.0)
        cizgi(kafa, [(-0.20, 0.155), (0.0, 0.125), (0.095, 0.075), (0.21, 0.035)], 0.018, kapali_, 4.2, uc=1.0)
        halka(M['altin'], (-R - 0.005, 0.0, -0.11), 0.042, 0.011, rot=(PI / 2, 0, 0), parent=kafa)
    elif tip == 'k2':
        bas_ = bez('sarik', (0.50, 0.25, 0.012))
        kapak(kafa, lambda d: d.z > -0.34 * d.y + 0.36, bas_, 0.030)
        for i, (z, rr) in enumerate(((0.145, 0.262), (0.205, 0.215))):
            halka(bas_, (0, 0.01 * i, z), rr, 0.036, rot=(0.12 - 0.22 * i, 0.06, 0), parent=kafa)
        biyik = mat('biyik', (0.050, 0.022, 0.008), rough=0.6)
        for s in (-1, 1):
            cizgi(kafa, [(0.0, -0.074), (s * 0.070, -0.082), (s * 0.130, -0.066), (s * 0.165, -0.035)], 0.030, biyik, 4.0, uc=0.15)
        cizgi(kafa, [(0.0, -0.215), (0.0, -0.245)], 0.040, biyik, 2.0, uc=0.3)
        insan.body_obj([(V((-0.16, -0.11, 0.98)), V((0.13, -0.155, 0.70)), 0.030, 0.030)], bez('kusak', (0.35, 0.02, 0.01)), 0.009)
    else:
        sac = mat('sac_v', (0.30, 0.29, 0.27), rough=0.7, bump=[(25, 0.7, 0.012)])
        kapak(kafa, lambda d: -0.25 < d.z < 0.42 and (d.y > 0.05 or (abs(d.x) > 0.90 and d.y > -0.25)), sac, 0.022)
        mor = bez('mor', (0.14, 0.006, 0.07))
        insan.body_obj([(V((-0.23, -0.10, 1.00)), V((0.02, -0.215, 0.80)), 0.055, 0.055), (V((0.02, -0.215, 0.80)), V((0.20, -0.16, 0.50)), 0.055, 0.06)], mor, 0.012)

    if ad.endswith('siir'):
        a, b = eller
        orta = (a + b) / 2 + V((0, -0.05, 0.02))
        kagit = mat('papirus', (0.66, 0.52, 0.28), rough=0.8, mottle=0.25, mottle_scale=9)
        kutu(kagit, (orta.x, orta.y, orta.z), (0.34, 0.012, 0.25), 0.003, rot=(-0.15, 0, 0))
        for dz in (0.135, -0.135):
            silindir(kagit, (orta.x, orta.y - 0.005, orta.z + dz), 0.030, 0.40, rot=(0, PI / 2, 0), seg=20)
        for i in range(6):
            kutu(F['koyu'], (orta.x - 0.01 * (i % 2), orta.y - 0.014, orta.z + 0.08 - i * 0.031), (0.23 - 0.03 * (i % 3), 0.003, 0.008), 0.0005, rot=(-0.15, 0, 0))
    if kahraman:
        pel = bez('pelerin', (0.34, 0.006, 0.006))
        n = 14
        verts, faces = [], []
        for j in range(n + 1):
            v = j / n
            for i in range(n + 1):
                u = i / n * 2 - 1
                verts.append((u * (0.25 + 0.30 * v), 0.14 + 0.05 * v + 0.05 * math.cos(u * 7) * v, 1.02 - 0.92 * v))
        for j in range(n):
            for i in range(n):
                a = j * (n + 1) + i
                faces.append((a, a + 1, a + n + 2, a + n + 1))
        mesh_obj('pelerin', verts, faces, pel, True)
        insan.body_obj([(V((0, -0.015, 0.74)), V((0, -0.015, 0.90)), 0.175, 0.172), (V((-0.12, -0.02, 0.93)), V((0.12, -0.02, 0.93)), 0.115, 0.115)], M['altin2'], 0.012)
        for s in (-1, 1):
            kure(M['altin'], (s * 0.20, -0.07, 1.00), 0.060, 3)
        yaprak = mat('defne', (0.42, 0.33, 0.045), rough=0.35, metal=0.75)
        for i in range(30):
            a = -2.5 + 5.0 * i / 29
            z = 0.56 + 0.05 * math.cos(a)
            r_ = math.sqrt(1 - z * z) * (R + 0.045)
            ob = kure(yaprak, (math.sin(a) * r_, -math.cos(a) * r_, z * (R + 0.045)), (0.052, 0.018, 0.022), 2, parent=kafa)
            ob.rotation_euler = (0, (0.6 if i % 2 else -0.6) * (1 if a > 0 else -1), a)
    if tip == 'vali':
        el = eller[0]
        torba = mat('kese', (0.20, 0.11, 0.04), rough=0.85, bump=[(30, 0.6, 0.01)])
        kure(torba, (el.x, el.y - 0.02, el.z - 0.12), (0.11, 0.10, 0.11), 3)
        silindir(torba, (el.x, el.y - 0.02, el.z - 0.01), 0.045, 0.06, r2=0.07, seg=16)
        halka(M['altin'], (el.x, el.y - 0.02, el.z - 0.025), 0.048, 0.012)
        kure(M['altin'], (el.x, el.y - 0.125, el.z - 0.12), 0.030, 2)

    camera((0.0, -6.4, 1.02), (0.0, 0.0, 0.94), lens=100)
    sun((0.55, -0.70, 0.55), 2.7, (1.0, 0.86, 0.66), 12)
    sun((-0.85, -0.45, 0.15), 0.8, (0.62, 0.74, 1.0), 16)
    sun((-0.50, 0.75, 0.45), 2.6, (1.0, 0.58, 0.26), 8)
    render(ad, 720, 960, depth=False)


KARAKTER = {
    'sz_sakin': ('sezar', 'sakin', 'bel', 'bel', (0, 0.05, 0), (-0.012, 0)),
    'sz_gul': ('sezar', 'gul', 'karin', 'bel', (-0.30, 0.12, 0), (0, 0)),
    'sz_konus': ('sezar', 'konus', 'bel', 'parmak', (-0.06, -0.06, 0), (0.008, 0.008)),
    'sz_kizgin': ('sezar', 'kizgin', 'bel', 'ileri', (0.04, 0, 0.18), (0.014, 0)),
    'sz_uyku': ('sezar', 'uyku', 'capraz', 'capraz', (0.05, 0.22, 0), (0, 0)),
    'sz_siir': ('sezar', 'konus', 'tomar', 'tomar', (0.05, -0.05, 0), (0, -0.018)),
    'sz_kahraman': ('sezar', 'sakin', 'bel', 'asagi', (-0.04, 0.03, -0.10), (0, 0)),
    'k1_sirit': ('k1', 'sirit', 'bel', 'uzan', (0, -0.08, -0.22), (0.016, 0)),
    'k1_sok': ('k1', 'sok', 'yukari', 'yukari', (-0.05, 0, 0), (0, 0)),
    'k1_gul': ('k1', 'gul', 'karin', 'karin', (-0.28, -0.14, 0), (0, 0)),
    'k1_esne': ('k1', 'esne', 'asagi', 'agiz', (-0.18, 0.12, 0), (0, 0)),
    'k1_korku': ('k1', 'korku', 'capraz', 'agiz', (0.06, 0.06, 0), (0, 0)),
    'k2_sirit': ('k2', 'sirit', 'bel', 'asagi', (0, 0.10, 0.22), (-0.016, 0)),
    'k2_sok': ('k2', 'sok', 'yukari', 'agiz', (-0.04, 0.08, 0), (0, 0)),
    'k2_gul': ('k2', 'gul', 'karin', 'yukari', (-0.28, 0.14, 0), (0, 0)),
    'k2_korku': ('k2', 'korku', 'agiz', 'agiz', (0.06, -0.08, 0), (0.006, 0)),
    'vali': ('vali', 'dusun', 'uzan', 'agiz', (0.04, -0.10, 0), (-0.020, 0.012)),
    'k2_esne': ('k2', 'esne', 'agiz', 'asagi', (-0.16, -0.14, 0), (0, 0)),
}
for _ad, _k in KARAKTER.items():
    SAHNE[_ad] = (lambda a=_ad, k=_k: adam(a, *k))


# ====================== gemiler ======================
def govde_(ahsap, ahsap2, serit, loc):
    n, m = 40, 14
    verts, faces = [], []

    def kesit(u):
        gen = 0.95 * math.sin(PI * min(max(u * 0.92 + 0.04, 0), 1)) ** 0.6
        ust = 1.10 + 0.95 * (2 * u - 1) ** 4
        return gen, ust
    for i in range(n + 1):
        u = i / n; x = -3.6 + 7.2 * u
        gen, ust = kesit(u)
        for j in range(m + 1):
            a = -PI / 2 + PI * j / m
            verts.append((x, math.sin(a) * gen, ust - math.cos(a) * ust * (0.75 + 0.25 * math.sin(PI * u))))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            faces.append((a, a + m + 1, a + m + 2, a + 1))
    mesh_obj('govde', verts, faces, ahsap, True, loc)
    lx, ly, lz = loc
    for dz, mm, rr in ((0.02, serit, 0.07), (-0.30, ahsap2, 0.05), (-0.56, ahsap2, 0.045)):
        pts = []
        for i in range(1, n):
            u = i / n; gen, ust = kesit(u); k = max(-dz / ust, 0)
            pts.append((lx - 3.6 + 7.2 * u, ly - gen * (1 - k * k * 0.5) * 1.02, lz + ust + dz))
        boru(mm, pts, rr)
    boru(ahsap, [(lx - 3.5, ly, lz + 1.9), (lx - 4.1, ly, lz + 2.7), (lx - 3.9, ly, lz + 3.3), (lx - 3.4, ly, lz + 3.2)], 0.14, radii=[1.4, 1.1, 0.8, 0.4])
    boru(ahsap, [(lx + 3.5, ly, lz + 1.9), (lx + 4.0, ly, lz + 2.5), (lx + 4.05, ly, lz + 3.0)], 0.14, radii=[1.4, 0.9, 0.5])


def kare_yelken(material, cizgi_, x, z0, z1, gen, sisme):
    n = 24
    verts, faces = [], []

    def p(u, v):
        g = gen * (1.0 - 0.08 * v)
        return (x - g / 2 + g * u, -0.18 - sisme * math.sin(PI * u) * math.sin(PI * min(v * 0.85 + 0.08, 1)), z1 - (z1 - z0) * v)
    for j in range(n + 1):
        for i in range(n + 1):
            verts.append(p(i / n, j / n))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    mesh_obj('yelken', verts, faces, material, True)
    for u in (0.18, 0.39, 0.61, 0.82):
        pts = [p(u, j / 12) for j in range(13)]
        boru(cizgi_, [(a, b - 0.03, c) for a, b, c in pts], 0.085 if u in (0.39, 0.61) else 0.05)


def gemi_modeli(M, roma):
    ahsap = mat('gov', (0.20, 0.085, 0.030) if roma else (0.075, 0.035, 0.018), rough=0.55, mottle=0.4, mottle_scale=4, bump=[(14, 0.4, 0.02)], spec=0.35)
    ahsap2 = mat('gov2', (0.045, 0.02, 0.010), rough=0.6)
    serit = M['altin2'] if roma else mat('serit_k', (0.28, 0.02, 0.012), rough=0.6)
    govde_(ahsap, ahsap2, serit, (0.0, 0.0, 0.0))
    bez = mat('yelken_', (0.75, 0.66, 0.46) if roma else (0.085, 0.072, 0.062), rough=0.95, mottle=0.2, mottle_scale=1.4, bump=[(40, 0.3, 0.01)])
    cz = mat('yelken_cz', (0.42, 0.02, 0.012), rough=0.95)
    boru(M['ahsap'], [(0, 0.05, 0.9), (0, 0.05, 5.7)], 0.10)
    boru(M['ahsap'], [(-2.35, -0.14, 5.25), (2.35, -0.14, 5.25)], 0.075)
    kare_yelken(bez, cz, 0.0, 2.15, 5.2, 4.3, 0.75)
    boru(M['halat'], [(0, 0, 5.7), (-3.7, 0, 2.4)], 0.016)
    boru(M['halat'], [(0, 0, 5.7), (3.8, 0, 2.4)], 0.016)
    renk = mat('sancak_', (0.50, 0.015, 0.01) if roma else (0.01, 0.01, 0.012), rough=0.9)
    mesh_obj('sancak', [(0, 0, 6.25), (0.95, 0, 6.13), (0.72, 0, 5.98), (0.95, 0, 5.83), (0, 0, 5.75)], [(0, 1, 2), (0, 2, 4), (2, 3, 4)], renk)
    boru(M['ahsap'], [(0, 0, 5.7), (0, 0, 6.3)], 0.035)
    for i in range(-9, 10):
        x = i * 0.31
        boru(M['ahsap'], [(x, -0.90, 0.55), (x - 0.45, -1.55, -0.45)], 0.032)
        boru(M['ahsap'], [(x - 0.43, -1.52, -0.42), (x - 0.62, -1.80, -0.82)], 0.065, radii=[0.7, 1.3])


def gemi_sprite(ad, roma):
    reset(samples=20, look='AgX - Medium High Contrast')
    world((0.55, 0.50, 0.55), 0.45)
    M = malzeme()
    gemi_modeli(M, roma)
    camera((3.0, -24.0, 5.0), (0.0, 0.0, 2.65), lens=100)
    sun((0.55, -0.65, 0.45), 2.6, (1.0, 0.78, 0.52), 6)
    sun((-0.60, 0.70, 0.40), 2.4, (1.0, 0.55, 0.25), 6)
    render(ad, 1100, 960, depth=False)


@sahne
def gemi_roma():
    gemi_sprite('gemi_roma', True)


@sahne
def gemi_korsan():
    gemi_sprite('gemi_korsan', False)


# ====================== gümüş ======================
def gumus_yigini(seed, sandik=False):
    r = random.Random(seed)
    gum = mat('gumus', (0.72, 0.74, 0.78), rough=0.26, metal=1.0, mottle=0.18, mottle_scale=9, bump=[(30, 0.2, 0.004)])
    gum2 = mat('gumus2', (0.55, 0.57, 0.62), rough=0.38, metal=1.0, mottle=0.25, mottle_scale=12)
    if sandik:
        ahsap = mat('sand', (0.13, 0.055, 0.018), rough=0.6, mottle=0.35, mottle_scale=6, bump=[(20, 0.4, 0.01)])
        demir = mat('sdemir', (0.42, 0.30, 0.10), rough=0.35, metal=1.0, mottle=0.2, mottle_scale=10)
        kutu(ahsap, (0, -0.55, 0.36), (2.1, 0.12, 0.72), 0.03)
        kutu(ahsap, (0, 0.55, 0.36), (2.1, 0.12, 0.72), 0.03)
        for sx in (-1, 1):
            kutu(ahsap, (sx * 1.0, 0, 0.36), (0.12, 1.1, 0.72), 0.03)
            kutu(demir, (sx * 0.62, -0.63, 0.36), (0.14, 0.05, 0.76), 0.012)
        kutu(demir, (0, -0.63, 0.70), (2.16, 0.05, 0.10), 0.012)
        kutu(demir, (0, -0.65, 0.50), (0.24, 0.06, 0.28), 0.04)
        kutu(ahsap, (0, 1.02, 1.12), (2.1, 0.12, 1.05), 0.04, rot=(-0.38, 0, 0))
        for sx in (-0.62, 0.62):
            kutu(demir, (sx, 0.94, 1.12), (0.14, 0.05, 1.08), 0.012, rot=(-0.38, 0, 0))
        ust, gen, der, n = 0.72, 0.88, 0.45, 420
    else:
        ust, gen, der, n = 0.0, 1.45, 0.85, 560
    for i in range(n):
        a = r.uniform(0, 2 * PI); d = r.random() ** 0.6
        x = math.cos(a) * d * gen; y = math.sin(a) * d * der
        z = ust + (0.30 if sandik else 0.85) * max(1 - d * d, 0) * r.uniform(0.55, 1.05) + 0.03
        silindir(gum if i % 3 else gum2, (x, y, z), r.uniform(0.085, 0.115), 0.028, seg=20, rot=(r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0), bevel=0.006)
    if not sandik:
        for k, (x, y, z, a) in enumerate(((-0.95, -0.55, 0.14, 0.4), (0.9, -0.62, 0.14, -0.3), (0.05, -0.80, 0.12, 0.05), (-0.45, -0.35, 0.52, -0.2),
                                        (0.50, -0.30, 0.55, 0.35), (0.0, 0.05, 0.93, -0.1), (-1.25, 0.1, 0.13, 1.2), (1.28, 0.05, 0.13, 1.9))):
            kutu(gum, (x, y, z), (0.62, 0.24, 0.18), 0.055, rot=(r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), a))


def gumus_sprite(ad, sandik):
    reset(samples=24, look='AgX - Medium High Contrast')
    world_grad((0.95, 0.70, 0.50), (0.35, 0.42, 0.70), 0.75, (0.20, 0.12, 0.08))
    gumus_yigini(4, sandik)
    camera((0.0, -7.2, 3.3), (0.0, 0.0, 0.62 if sandik else 0.42), lens=88)
    sun((0.55, -0.45, 0.70), 2.8, (1.0, 0.86, 0.66), 10)
    sun((-0.70, 0.30, 0.40), 1.6, (0.70, 0.82, 1.0), 10)
    render(ad, 1000, 900 if sandik else 800, depth=False)


@sahne
def gumus():
    gumus_sprite('gumus', False)


@sahne
def sandik():
    gumus_sprite('sandik', True)


# ====================== mekânlar ======================
def deniz(M, z=0.0, y0=0.0, renk=(0.012, 0.075, 0.095), boy=240, res=520):
    su = mat('deniz', renk, rough=0.11, spec=0.6)

    def dalga(X, Y):
        d = z + (0.09 * np.sin(X * 1.35 + Y * 0.8) + 0.06 * np.sin(X * 2.9 - Y * 1.9 + 1.3) + 0.16 * (fbm(X * 0.55, Y * 0.55, 4, 2) - 0.5)) * np.clip(1.2 - np.hypot(X, Y) / 75, 0, 1)
        return np.where(Y < y0, -40.0, d)
    ground(0, max(y0, 0), boy, res, dalga, su, 2.4)


def adalar(yerler, z=0.0, renk=(0.055, 0.075, 0.07)):
    ada_ = mat('adam_', renk, rough=1.0, mottle=0.35, mottle_scale=0.25)
    for cx, cy, gen, yuk in yerler:
        ground(cx, cy, gen * 2.4, 80, lambda X, Y, cx=cx, cy=cy, gen=gen, yuk=yuk: z - 0.8 + yuk * np.clip(1 - np.hypot(X - cx, (Y - cy) * 2) / gen, 0, 1) ** 1.1 + 1.4 * (fbm(X * 0.18, Y * 0.18, 4, 8) - 0.5), ada_, 1.0)


@sahne
def guverte():
    M = kur(26, ufuk=(0.90, 0.45, 0.20), tepe=(0.16, 0.20, 0.42), guc=0.65, yer=(0.06, 0.045, 0.04))
    r = random.Random(12)
    tahta = [mat('tahta%d' % i, c, rough=0.62, mottle=0.45, mottle_scale=2.6, bump=[(18, 0.5, 0.008)], spec=0.3) for i, c in enumerate(((0.19, 0.095, 0.036), (0.15, 0.072, 0.028), (0.22, 0.115, 0.045)))]
    koyu = mat('koyuahsap', (0.085, 0.036, 0.014), rough=0.55, mottle=0.4, mottle_scale=4, bump=[(14, 0.4, 0.015)])
    for i in range(-12, 13):
        y = -7.0 + r.uniform(0, 1.5)
        while y < 3.2:
            L = r.uniform(2.0, 3.6)
            kutu(tahta[r.randrange(3)], (i * 0.34, min(y + L / 2, 3.2 - 0.1), -0.06), (0.325, min(L - 0.02, (3.2 - y)), 0.12), 0.008)
            y += L
    # küpeşte
    for i in range(-10, 11):
        x = i * 0.42
        lathe_ = silindir(koyu, (x, 3.2, 0.46), 0.075, 0.92, r2=0.055, seg=16)
        kure(koyu, (x, 3.2, 0.60), (0.11, 0.11, 0.16), 3)
    kutu(koyu, (0, 3.2, 0.98), (9.5, 0.24, 0.13), 0.04)
    kutu(koyu, (0, 3.2, 0.03), (9.5, 0.30, 0.20), 0.04)
    for sx in (-1, 1):
        kutu(koyu, (sx * 4.3, -1.0, 0.45), (0.22, 8.4, 0.95), 0.05)
        kutu(M['altin2'], (sx * 4.3, -1.0, 0.95), (0.27, 8.4, 0.05), 0.012)
    # direk, seren, toplanmış yelken, halatlar
    boru(M['ahsap'], [(-2.35, 2.4, 0.0), (-2.35, 2.4, 8.0)], 0.19)
    for z in (0.5, 2.6):
        halka(M['halat'], (-2.35, 2.4, z), 0.21, 0.035)
    boru(M['ahsap'], [(-4.6, 2.3, 4.55), (0.9, 2.3, 4.85)], 0.10)
    bez = mat('toplu', (0.55, 0.44, 0.28), rough=0.95, mottle=0.25, mottle_scale=3, bump=[(20, 0.6, 0.02)])
    for i in range(14):
        x = -4.4 + i * 0.38
        kure(bez, (x, 2.28, 4.42 + i * 0.021), (0.27, 0.22, 0.20 + 0.04 * (i % 3)), 3)
    for a, b in (((-2.35, 2.4, 7.6), (3.9, 3.1, 1.0)), ((-2.35, 2.4, 6.4), (2.6, 3.1, 1.0)), ((-2.35, 2.4, 7.8), (-4.2, 0.0, 0.9)), ((0.9, 2.3, 4.85), (3.2, 3.1, 1.0))):
        boru(M['halat'], [a, b], 0.022)
    # fıçılar, sandıklar, halat kangalı
    fici = mat('fici', (0.20, 0.095, 0.035), rough=0.6, mottle=0.35, mottle_scale=5)
    cember_ = mat('cember', (0.10, 0.09, 0.085), rough=0.35, metal=1.0)
    for x, y in ((2.55, 2.35), (3.25, 1.75)):
        silindir(fici, (x, y, 0.45), 0.36, 0.90, seg=28, bevel=0.06)
        kure(fici, (x, y, 0.45), (0.40, 0.40, 0.42), 3)
        for z in (0.14, 0.76):
            halka(cember_, (x, y, z), 0.375, 0.022)
    for x, y, s in ((-3.35, 1.3, 0.75), (-3.2, 1.3, 0.0)):
        if s:
            kutu(koyu, (x, y, s / 2), (s, s, s), 0.04, rot=(0, 0, 0.3))
            kutu(tahta[2], (x, y - 0.02, s / 2), (s * 1.03, s * 0.12, s * 1.03), 0.01, rot=(0, 0, 0.3))
    for k in range(4):
        halka(M['halat'], (3.0, 0.1, 0.05 + k * 0.07), 0.36 - k * 0.03, 0.045)
    silindir(cember_, (3.6, 2.9, 1.55), 0.03, 1.0, seg=8)
    kure(emit('fener', (1.0, 0.55, 0.14), 14.0), (3.6, 2.85, 2.15), 0.13, 3)
    point((3.6, 2.6, 2.1), 40, (1.0, 0.6, 0.25), 0.15)
    deniz(M, z=-1.0, y0=3.5)
    adalar(((-34, 85, 18, 9), (30, 100, 22, 11), (8, 130, 16, 6)), z=-1.0, renk=(0.05, 0.05, 0.085))
    camera((0.0, -7.0, 2.2), (0.0, 0.0, 1.5), lens=45)
    sun((0.60, 0.55, 0.26), 3.4, (1.0, 0.58, 0.24), 2)
    sun((-0.45, -0.75, 0.50), 1.5, (0.78, 0.82, 1.0), 8)
    render('guverte', W_, H_, depth=True)


@sahne
def acik_deniz():
    M = kur(24, ufuk=(0.85, 0.50, 0.28), tepe=(0.14, 0.22, 0.48), guc=0.75, yer=(0.04, 0.05, 0.07))
    deniz(M, z=0.0, y0=-60, res=640)
    adalar(((-34, 62, 15, 8), (27, 78, 19, 10), (-6, 115, 20, 7), (55, 105, 16, 8)))
    camera((0.0, -18.0, 7.5), (0.0, 6.0, 2.2), lens=45)
    sun((0.45, 0.60, 0.30), 3.0, (1.0, 0.66, 0.32), 2)
    sun((-0.50, -0.70, 0.50), 1.0, (0.75, 0.82, 1.0), 8)
    render('acik_deniz', W_, H_, depth=True)


def palmiye(M, x, y, h, egim_, seed):
    r = random.Random(seed)
    govde = mat('palm%d' % seed, (0.17, 0.095, 0.040), rough=0.9, mottle=0.3, mottle_scale=5, bump=[(12, 0.8, 0.04)])
    yap = mat('yaprak%d' % seed, (0.035, 0.11, 0.018), rough=0.6, mottle=0.3, mottle_scale=3)
    tepe_ = V((x + egim_, y, h))
    pts = [(x, y, -0.2), (x + egim_ * 0.15, y, h * 0.35), (x + egim_ * 0.5, y, h * 0.70), tuple(tepe_)]
    boru(govde, pts, 0.17, radii=[1.3, 1.0, 0.85, 0.7])
    for i in range(8):
        a = i / 8 * 2 * PI + r.uniform(-0.3, 0.3)
        d = V((math.cos(a), math.sin(a), 0)); L = r.uniform(1.6, 2.2)
        yan = V((-d.y, d.x, 0))
        n = 18
        verts, faces = [], []
        for k in range(n + 1):
            u = k / n
            p = tepe_ + d * (L * u) + V((0, 0, 0.75 * math.sin(PI * u * 0.75) - 0.9 * u * u))
            g = 0.36 * math.sin(PI * min(u * 0.92 + 0.06, 1)) * (1.0 if k % 2 else 0.55)
            verts += [tuple(p + yan * g + V((0, 0, -g * 0.45))), tuple(p), tuple(p - yan * g + V((0, 0, -g * 0.45)))]
        for k in range(n):
            a_ = k * 3
            faces += [(a_, a_ + 1, a_ + 4, a_ + 3), (a_ + 1, a_ + 2, a_ + 5, a_ + 4)]
        mesh_obj('yaprak', verts, faces, yap, True)
    for i in range(3):
        kure(govde, (tepe_.x + 0.16 * math.cos(i * 2.1), tepe_.y - 0.16, tepe_.z - 0.22), 0.13, 3)


def kayalar(M, yerler, seed=3):
    r = random.Random(seed)
    kaya = mat('kaya', (0.17, 0.115, 0.075), rough=0.95, mottle=0.45, mottle_scale=1.6, bump=[(4, 0.9, 0.12), (18, 0.6, 0.03)])
    for x, y, s in yerler:
        for k in range(4):
            ob = kure(kaya, (x + r.uniform(-0.5, 0.5) * s, y + r.uniform(-0.4, 0.4) * s, r.uniform(0.0, 0.35) * s), (s * r.uniform(0.35, 0.65), s * r.uniform(0.3, 0.55), s * r.uniform(0.3, 0.6)), 2, smooth=False)
            ob.rotation_euler = (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 6))


def ada_kur(gece):
    if gece:
        M = kur(30, ufuk=(0.030, 0.055, 0.14), tepe=(0.006, 0.010, 0.035), guc=1.0, yer=(0.006, 0.008, 0.016))
    else:
        M = kur(24, ufuk=(0.85, 0.55, 0.32), tepe=(0.18, 0.28, 0.55), guc=0.8, yer=(0.20, 0.13, 0.07))
    kum = mat('kum', (0.52, 0.33, 0.15), rough=0.95, mottle=0.22, mottle_scale=1.1, bump=[(1.6, 0.6, 0.07), (25, 0.5, 0.008)])

    def kiyi(X, Y):
        d = 0.05 * np.sin(X * 0.9) * np.sin(Y * 0.7) + 0.07 * (fbm(X * 0.7, Y * 0.7, 4, 6) - 0.5)
        return d - np.clip((Y - 5.0 - 0.8 * np.sin(X * 0.45)) * 0.45, 0, 6)
    ground(0, -2, 34, 300, kiyi, kum, 1.3)
    deniz(M, z=-0.45, y0=4.0, renk=(0.010, 0.085, 0.10) if not gece else (0.006, 0.025, 0.055), res=420)
    adalar(((-30, 80, 17, 9), (34, 95, 22, 10)), z=-0.45, renk=(0.05, 0.08, 0.06) if not gece else (0.012, 0.016, 0.03))
    kayalar(M, ((-3.7, 3.6, 1.5), (3.9, 2.6, 1.2), (4.3, 4.6, 1.7), (-4.2, 0.2, 0.9)))
    palmiye(M, -4.0, 4.0, 5.2, 0.9, 1)
    palmiye(M, -5.0, 6.0, 4.2, -0.4, 2)
    palmiye(M, 4.7, 3.8, 4.6, -1.1, 3)
    bez = mat('cadir', (0.42, 0.10, 0.04), rough=0.95, mottle=0.25, mottle_scale=2, bump=[(14, 0.4, 0.02)])
    silindir(bez, (3.0, 3.9, 0.75), 1.15, 1.6, r2=0.03, seg=9)
    boru(M['ahsap'], [(3.0, 3.9, 1.4), (3.0, 3.9, 1.95)], 0.04)
    # koydaki korsan gemisi
    onceki = set(bpy.context.scene.collection.objects)
    gemi_modeli(M, False)
    kok = bos_ob('gemikok', (-3.5, 27.0, -0.55), (0, 0, 0.22), 1.0)
    for ob in set(bpy.context.scene.collection.objects) - onceki - {kok}:
        if ob.parent is None:
            ob.parent = kok
    # ateş
    odun = mat('odun', (0.045, 0.022, 0.012), rough=0.9, bump=[(20, 0.8, 0.02)])
    for i in range(6):
        a = i / 6 * 2 * PI
        boru(odun, [(-2.5 + 0.55 * math.cos(a), 1.6 + 0.55 * math.sin(a), 0.06), (-2.5, 1.6, 0.30)], 0.075)
        kure(M['siyah'] if not gece else odun, (-2.5 + 0.75 * math.cos(a + 0.4), 1.6 + 0.75 * math.sin(a + 0.4), 0.05), (0.16, 0.14, 0.11), 2, smooth=False)
    if gece:
        r = random.Random(2)
        for i in range(9):
            h = r.uniform(0.30, 0.85)
            silindir(emit('alev%d' % i, (1.0, r.uniform(0.22, 0.55), 0.03), r.uniform(5, 11)), (-2.5 + r.uniform(-0.24, 0.24), 1.6 + r.uniform(-0.2, 0.2), 0.15 + h / 2), r.uniform(0.07, 0.15), h, r2=0.004, seg=10)
        point((-2.5, 1.4, 0.95), 260, (1.0, 0.46, 0.12), 0.30)
        sun((-0.45, 0.45, 0.60), 0.9, (0.45, 0.60, 1.0), 1)
        sun((0.40, -0.75, 0.45), 0.22, (0.50, 0.62, 1.0), 6)
    else:
        sun((0.65, 0.20, 0.42), 3.6, (1.0, 0.68, 0.36), 2)
        sun((-0.45, -0.75, 0.50), 1.1, (0.75, 0.82, 1.0), 8)
    camera((0.0, -8.0, 2.3), (0.0, 1.0, 1.45), lens=44)


@sahne
def ada():
    ada_kur(False)
    render('ada', W_, H_, depth=True)


@sahne
def ada_gece():
    ada_kur(True)
    render('ada_gece', W_, H_, depth=True)


def sutun(M, tas, x, y, h, r_=0.30):
    silindir(tas, (x, y, 0.12), r_ * 1.5, 0.24, seg=24, bevel=0.03)
    silindir(tas, (x, y, 0.24 + h / 2), r_, h, r2=r_ * 0.84, seg=28)
    for i in range(14):
        a = i / 14 * 2 * PI
        boru(tas, [(x + math.cos(a) * r_ * 0.98, y + math.sin(a) * r_ * 0.98, 0.30), (x + math.cos(a) * r_ * 0.84, y + math.sin(a) * r_ * 0.84, h + 0.2)], 0.035)
    silindir(tas, (x, y, h + 0.32), r_ * 1.05, 0.16, r2=r_ * 1.35, seg=24)
    kutu(tas, (x, y, h + 0.50), (r_ * 3.0, r_ * 3.0, 0.20), 0.04)


@sahne
def liman():
    M = kur(24, ufuk=(0.80, 0.58, 0.42), tepe=(0.16, 0.30, 0.60), guc=0.85, yer=(0.20, 0.15, 0.10))
    r = random.Random(7)
    mermer = mat('mermer', (0.62, 0.52, 0.38), rough=0.6, mottle=0.22, mottle_scale=2.2, bump=[(12, 0.4, 0.01)])
    tas = mat('rihtim', (0.33, 0.24, 0.15), rough=0.9, var=0.12, mottle=0.35, mottle_scale=1.8, bump=[(6, 0.7, 0.04), (30, 0.4, 0.008)])
    for j in range(-9, 7):
        for i in range(-8, 9):
            kutu(tas, (i * 0.78 + (j % 2) * 0.39, j * 0.62, -0.11), (0.755, 0.60, 0.22), 0.035, rot=(0, 0, r.uniform(-0.015, 0.015)))
    for i in range(-9, 10):
        kutu(mermer, (i * 0.72, 4.15, -0.20), (0.70, 0.45, 0.55), 0.05)
    for x, y in ((-3.6, 2.9), (-4.3, 0.2), (3.6, 2.9), (4.3, 0.2)):
        sutun(M, mermer, x, y, 4.2)
    kutu(mermer, (-4.0, 1.55, 5.05), (1.3, 3.6, 0.45), 0.06)
    kutu(mermer, (4.0, 1.55, 5.05), (1.3, 3.6, 0.45), 0.06)
    for x, y in ((-2.7, 3.5), (2.9, 1.0)):
        silindir(mat('testi_l', (0.32, 0.11, 0.035), rough=0.75, mottle=0.2, mottle_scale=6), (x, y, 0.28), 0.20, 0.56, r2=0.12, seg=24, bevel=0.05)
        kure(M['testi'], (x, y, 0.38), (0.26, 0.26, 0.30), 3)
    for k in range(3):
        kutu(M['ahsap'], (-3.3 + 0.5 * k, -1.2 + 0.1 * k, 0.24 + 0.0 * k), (0.46, 0.46, 0.46), 0.03, rot=(0, 0, 0.4 * k))
    deniz(M, z=-0.65, y0=4.6, res=520)
    adalar(((-26, 60, 17, 10), (30, 75, 22, 11), (0, 120, 30, 12)), z=-0.65, renk=(0.07, 0.10, 0.08))
    camera((0.0, -9.0, 3.2), (0.0, 2.0, 2.0), lens=40)
    sun((0.55, -0.20, 0.55), 3.2, (1.0, 0.76, 0.48), 2)
    sun((-0.55, -0.60, 0.40), 0.9, (0.70, 0.80, 1.0), 8)
    render('liman', W_, H_, depth=True)


@sahne
def zindan():
    M = kur(34, ufuk=(0.012, 0.012, 0.016), tepe=(0.006, 0.006, 0.010), guc=1.0, yer=(0.01, 0.008, 0.006))
    r = random.Random(21)
    tas = mat('ztas', (0.17, 0.135, 0.11), rough=0.92, var=0.18, mottle=0.45, mottle_scale=2.0, bump=[(5, 0.9, 0.08), (26, 0.6, 0.012)])
    for j in range(-1, 17):
        x = -5.0 + (j % 2) * 0.45
        while x < 5.0:
            g = r.uniform(0.7, 1.15)
            kutu(tas, (x + g / 2, 2.4 + r.uniform(-0.06, 0.04), j * 0.46 + 0.23), (g - 0.035, 0.45, 0.43), 0.05)
            x += g
    zem = mat('zzem', (0.10, 0.08, 0.06), rough=0.9, mottle=0.4, mottle_scale=2, bump=[(3, 0.8, 0.08)])
    ground(0, 0, 20, 160, lambda X, Y: 0.05 * (fbm(X * 1.2, Y * 1.2, 4, 3) - 0.5), zem, 1.2)
    saman = M['saman']
    for i in range(420):
        x, y = r.uniform(-3, 3), r.uniform(-1.0, 2.0); a = r.uniform(0, PI)
        boru(saman, [(x, y, 0.03 + r.random() * 0.05), (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 0.03 + r.random() * 0.05)], 0.008)
    for sx in (-1, 1):
        boru(M['demir'], [(sx * 1.85, 2.15, 2.6), (sx * 1.85, 1.9, 3.0)], 0.06)
        for k in range(5):
            h = r.uniform(0.22, 0.48)
            silindir(emit('mesale%d%d' % (sx + 1, k), (1.0, r.uniform(0.25, 0.55), 0.04), 9), (sx * 1.85 + r.uniform(-0.07, 0.07), 1.9, 3.05 + h / 2), r.uniform(0.05, 0.10), h, r2=0.004, seg=10)
        point((sx * 1.85, 1.55, 3.3), 110, (1.0, 0.50, 0.16), 0.2)
    alan((0.0, -3.0, 4.5), (0, 1.5, 1.0), 70, (0.45, 0.60, 1.0), 2.5)
    camera((0.0, -6.0, 1.9), (0.0, 1.0, 1.75), lens=45)
    render('zindan', W_, H_, depth=True)


if __name__ == '__main__':
    for ad in sys.argv[1:]:
        SAHNE[ad]()

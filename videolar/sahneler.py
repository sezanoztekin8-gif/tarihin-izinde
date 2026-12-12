# Plaka sahneleri (Blender, Cycles CPU). Kullanım: PLATE=<klasör> python3 sahneler.py <ad> [<ad> ...]
import os, sys, math, random, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motor'))
from lib import *
from model import *
from mathutils import Vector

PI = math.pi
SAHNE = {}


def sahne(f):
    SAHNE[f.__name__] = f
    return f


def kur(samples=32, ufuk=(0.20, 0.13, 0.09), tepe=(0.015, 0.018, 0.035), guc=1.0, yer=(0.05, 0.03, 0.02), look='AgX - Medium High Contrast'):
    sc = reset(samples=samples, look=look)
    world_grad(ufuk, tepe, guc, yer)
    return sc, malzeme()


def bitir_(ad, pos, hedef, lens, tr=False):
    camera(pos, hedef, lens=lens)
    if tr:
        bpy.context.scene.cycles.max_bounces = 7; bpy.context.scene.cycles.transmission_bounces = 6
    render(ad, 1188, 2112)


# ================= VİDEO 1: Tutankamon'un hançeri =================
@sahne
def hancer_uzay():
    sc, M = kur(40, ufuk=(0.55, 0.30, 0.14), tepe=(0.04, 0.07, 0.20), guc=0.9, yer=(0.18, 0.09, 0.03))
    hancer(M, (0.05, 0, 0.35), (0, math.radians(26), math.radians(-14)), 1.0)
    alan((-4, -5, 3), (0, 0, 0), 420, (1.0, 0.82, 0.55), 2.5)
    alan((4.5, -3, -1), (0, 0, -0.5), 220, (0.45, 0.62, 1.0), 2.0)
    alan((1, 3, 3), (0, 0, 0), 260, (1.0, 0.55, 0.2), 1.0)
    alan((-0.3, -6, -0.5), (0, 0, -0.5), 60, (1, 1, 1), 5.0)
    bitir_('hancer_uzay', (0, -10.2, 0.05), (0, 0, 0.05), 70, tr=True)


@sahne
def hancer_yakin():
    sc, M = kur(36, ufuk=(0.35, 0.18, 0.08), tepe=(0.10, 0.10, 0.14), guc=0.7)
    ground(0, 0, 14, 240, lambda X, Y: 0.20 * (fbm(X * 0.9, Y * 0.55, 4, 3) - 0.5) * 2 + 0.05 * (fbm(X * 4, Y * 3, 3, 9) - 0.5) - 0.12, M['kumas'], power=1.0)
    hancer(M, (0.42, 0.40, 0.33), (-PI / 2, 0, math.radians(-30)), 1.0)
    alan((-4, 1.5, 4), (0, 0, 0), 330, (1.0, 0.75, 0.45), 1.6)
    alan((3.5, -2, 3), (0, 0, 0), 120, (0.55, 0.68, 1.0), 2.0)
    alan((1.5, 3.5, 2.2), (0, 0, 0), 150, (1.0, 0.6, 0.25), 0.8)
    bitir_('hancer_yakin', (0.0, -3.0, 9.2), (0.0, -0.08, 0.1), 74, tr=True)


@sahne
def mezar():
    import numpy as np, cv2
    from PIL import Image, ImageDraw, ImageFont
    sc, M = kur(30, ufuk=(0.02, 0.012, 0.008), tepe=(0.004, 0.004, 0.006), guc=1.0)
    kok_ = os.path.dirname(os.path.abspath(__file__))
    font = ImageFont.truetype(os.path.join(kok_, '..', 'motor', 'fontlar', 'NotoSansEgyptianHieroglyphs-Regular.ttf'), 82)
    r = random.Random(5)
    im = Image.new('RGB', (1600, 1100), (150, 100, 45)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1600, 90], fill=(20, 45, 95)); d.rectangle([0, 90, 1600, 120], fill=(130, 35, 20)); d.rectangle([0, 1000, 1600, 1100], fill=(110, 30, 18))
    for k in range(17):
        x = 12 + k * 94
        d.line([(x - 6, 130), (x - 6, 990)], fill=(45, 25, 12), width=6)
        y = 140
        while y < 900:
            ch = chr(0x13000 + r.randrange(0, 900))
            bb = d.textbbox((0, 0), ch, font=font)
            if bb[2] - bb[0] < 12:
                continue
            d.text((x + 40 - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), ch, font=font, fill=r.choice(((35, 20, 10), (35, 20, 10), (20, 40, 85), (120, 30, 18))))
            y += bb[3] - bb[1] + 20
    yol = '/tmp/duvar.png'; im.save(yol)
    dm = bpy.data.materials.new('duvar'); nt = dm.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85
    tx = N.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(yol); uv = N.new('ShaderNodeUVMap')
    L.new(uv.outputs['UV'], tx.inputs['Vector']); L.new(tx.outputs['Color'], b.inputs['Base Color'])
    o = mesh_obj('arka', [(-5, 3.4, -0.2), (5, 3.4, -0.2), (5, 3.4, 6.7), (-5, 3.4, 6.7)], [(0, 1, 2, 3)], dm)
    u = o.data.uv_layers.new(name='UVMap')
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[i].uv = c
    for sx in (-1, 1):
        for k in range(9):
            kutu(M['tas'], (sx * 3.35, 0.4, 0.35 + k * 0.72), (0.5, 6.0, 0.70), 0.03, jitter=0.006, seed=k * 3 + sx)
    for i in range(-4, 5):
        for j in range(-5, 4):
            kutu(M['tas'], (i * 1.2 + (j % 2) * 0.4, j * 1.0, -0.18), (1.19, 0.99, 0.3), 0.015, jitter=0.003, seed=i * 31 + j)
    # lahit taş kaide üzerinde
    kutu(M['kirec'], (0.0, 0.2, 0.38), (3.3, 1.15, 0.76), 0.05, jitter=0.006, seed=4)
    kutu(M['altin2'], (0.0, 0.2, 0.80), (3.5, 1.3, 0.09), 0.02)
    lahit(M, (-0.03, 0.2, 0.72), PI / 2, 0.56)
    # arkeolog (1925): şapkalı, elinde fener
    giysi = dict(ten=mat('yuz', (0.45, 0.24, 0.14), rough=0.6), ust=mat('gomlek', (0.36, 0.29, 0.17), rough=0.9, mottle=0.1, mottle_scale=7),
                 alt=mat('pantolon', (0.09, 0.065, 0.04), rough=0.9), sapka=mat('sapka', (0.11, 0.07, 0.035), rough=0.85))
    a = kisi(M, (0.95, 1.35, 0), math.radians(-128), giysi, 'fener', sapka=True, s=1.28)
    el = a['eller'][0]
    cam_ = emit('fcam', (1.0, 0.55, 0.15), 18.0)
    silindir(M['altin2'], (el.x, el.y, el.z - 0.10), 0.09, 0.03)
    silindir(cam_, (el.x, el.y, el.z - 0.21), 0.062, 0.17).visible_shadow = False
    silindir(M['altin2'], (el.x, el.y, el.z - 0.31), 0.09, 0.035)
    halka(M['altin2'], (el.x, el.y, el.z - 0.04), 0.06, 0.008, rot=(PI / 2, 0, 0))
    point((el.x - 0.05, el.y - 0.18, el.z - 0.2), 70, (1.0, 0.58, 0.2), 0.1)
    point((-2.6, -0.4, 2.8), 150, (1.0, 0.55, 0.18), 0.15)
    ates_sapi = kutu(M['ahsap'], (-2.75, 1.4, 1.7), (0.09, 0.09, 0.7), 0.02, rot=(0, math.radians(20), 0))
    silindir(emit('mes', (1.0, 0.35, 0.04), 16), (-2.6, 1.4, 2.2), 0.09, 0.34, r2=0.005).visible_shadow = False
    point((-2.6, 1.3, 2.3), 110, (1.0, 0.48, 0.14), 0.12)
    alan((0.4, -2.5, 4.2), (0, 0.4, 1.0), 110, (1.0, 0.8, 0.55), 1.5)
    bitir_('mezar', (0.1, -5.9, 3.5), (0.05, 0.5, 1.72), 36)


@sahne
def sargi():
    sc, M = kur(32, ufuk=(0.05, 0.03, 0.02), tepe=(0.02, 0.022, 0.035), guc=1.0)
    for j in range(-4, 5):
        kutu(M['tas'], (0, j * 1.02, -0.19), (4.6, 1.0, 0.34), 0.03, jitter=0.004, seed=j)
    kutu(M['siyah'], (0, 0, -0.75), (40, 40, 0.3), 0.0)
    mumya(M, (0, 0, 0))
    hancer(M, (-0.20, -0.62, 0.36 + 0.30 + 0.085), (-PI / 2, 0, math.radians(9)), 0.45)
    alan((-3.5, -1.5, 3.5), (0, -0.6, 0.4), 240, (1.0, 0.68, 0.36), 1.2)
    alan((3.5, 1.5, 2.5), (0, 0, 0.4), 90, (0.45, 0.6, 1.0), 2.0)
    point((-1.0, -2.0, 1.6), 30, (1.0, 0.55, 0.2), 0.2)
    bitir_('sargi', (1.7, -4.4, 4.1), (-0.12, -0.55, 0.55), 60, tr=True)


@sahne
def terazi():
    sc, M = kur(32, ufuk=(0.16, 0.08, 0.035), tepe=(0.02, 0.015, 0.02), guc=1.0)
    kutu(M['ahsap'], (0, 0, -0.3), (8, 3.4, 0.55), 0.04)
    mesh_obj('perde', [(-7, 3.0, -1), (7, 3.0, -1), (7, 3.0, 8), (-7, 3.0, 8)], [(0, 1, 2, 3)], mat('perde', (0.05, 0.022, 0.014), rough=0.95, mottle=0.4, mottle_scale=0.8))
    silindir(M['altin'], (0, 0, 0.06), 0.55, 0.14, bevel=0.03)
    silindir(M['altin'], (0, 0, 1.55), 0.075, 3.0)
    for z in (0.35, 2.55, 2.95):
        halka(M['altin'], (0, 0, z), 0.10, 0.035)
    kure(M['altin'], (0, 0, 3.22), 0.15)
    aci = math.radians(13)  # demir tarafı (sağ) aşağıda
    uclar = []
    for sx in (-1, 1):
        x = sx * 0.90 * math.cos(aci); z = 2.92 - sx * 0.90 * math.sin(aci)
        uclar.append((x, z))
    boru(M['altin'], [(uclar[0][0], 0, uclar[0][1]), (0, 0, 2.92), (uclar[1][0], 0, uclar[1][1])], 0.055)
    for (x, z) in uclar:
        kure(M['altin'], (x, 0, z), 0.09)
        pz = z - 1.55
        silindir(M['altin2'], (x, 0, pz), 0.62, 0.07, bevel=0.02)
        halka(M['altin'], (x, 0, pz + 0.045), 0.62, 0.03)
        for k in range(3):
            a = k / 3 * 6.2832 + 0.5
            boru(M['altin2'], [(x, 0, z), (x + math.cos(a) * 0.6, math.sin(a) * 0.6, pz + 0.05)], 0.012)
    r = random.Random(7)
    lx, lz = uclar[0]; lz -= 1.55
    for i in range(44):
        rr = r.random() ** 0.5 * 0.44; a = r.random() * 6.28; yuk = 0.06 + (0.45 - rr) * 0.75 * r.random()
        if i % 3 == 0:
            halka(M['altin'], (lx + math.cos(a) * rr, math.sin(a) * rr, lz + yuk + 0.02), 0.10, 0.032, rot=(r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0))
        else:
            kutu(M['altin'], (lx + math.cos(a) * rr, math.sin(a) * rr, lz + yuk), (0.24, 0.11, 0.065), 0.02, rot=(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.random() * 3))
    rx, rz_ = uclar[1]; rz_ -= 1.55
    k = kure(M['demir'], (rx, 0, rz_ + 0.19), (0.24, 0.20, 0.17), 4, smooth=False)
    for v in k.data.vertices:
        v.co *= 1 + r.uniform(-0.12, 0.12)
    alan((-3.5, -3.5, 4.5), (-0.6, 0, 1.4), 260, (1.0, 0.75, 0.42), 1.6)
    alan((3.5, -2.0, 2.5), (1.0, 0, 1.2), 110, (0.5, 0.65, 1.0), 1.5)
    alan((0, 2.0, 4.0), (0, 0, 2.0), 90, (1.0, 0.55, 0.2), 1.0)
    bitir_('terazi', (0, -10.0, 2.9), (0, 0, 1.8), 66)


@sahne
def lab():
    sc, M = kur(32, ufuk=(0.025, 0.045, 0.075), tepe=(0.008, 0.012, 0.025), guc=1.0)
    kutu(mat('masa', (0.09, 0.10, 0.12), rough=0.35, metal=0.3), (0, 1.0, -0.3), (9, 8, 0.4), 0.03)
    kutu(M['siyah'], (0, 0, -0.03), (2.2, 3.9, 0.14), 0.06)
    hancer(M, (0.05, 0.35, 0.16), (-PI / 2, 0, math.radians(-16)), 1.0)
    gri = mat('cihaz', (0.55, 0.20, 0.03), rough=0.45, spec=0.4)
    koyu = mat('cihazk', (0.03, 0.032, 0.036), rough=0.4)
    kafa = (-0.22, -0.80)
    silindir(koyu, (kafa[0], kafa[1], 1.02), 0.085, 0.24, r2=0.17)
    silindir(gri, (kafa[0], kafa[1], 1.42), 0.22, 0.60, bevel=0.05)
    kutu(gri, (kafa[0] - 0.40, kafa[1], 1.55), (0.72, 0.34, 0.34), 0.08)
    kutu(koyu, (kafa[0] - 0.68, kafa[1], 1.16), (0.24, 0.27, 0.62), 0.08, rot=(0, math.radians(-14), 0))
    kutu(koyu, (kafa[0] - 0.05, kafa[1], 1.80), (0.44, 0.30, 0.17), 0.04)
    kutu(emit('ekran', (0.08, 0.6, 1.0), 2.5), (kafa[0] - 0.05, kafa[1] - 0.16, 1.80), (0.30, 0.02, 0.09), 0.004)
    isin = silindir(emit('isin', (0.15, 0.55, 1.0), 5.0, 0.35), (kafa[0], kafa[1], 0.56), 0.21, 0.66, r2=0.06)
    isin.visible_shadow = False
    point((kafa[0], kafa[1], 0.42), 14, (0.2, 0.55, 1.0), 0.1)
    halka(emit('iz', (0.2, 0.65, 1.0), 6.0), (kafa[0], kafa[1], 0.235), 0.20, 0.008)
    r = random.Random(2)
    for i in range(16):
        renk = r.choice(((0.1, 0.45, 1.0), (0.15, 0.8, 0.9), (1.0, 0.5, 0.15)))
        kure(emit('b%d' % i, renk, r.uniform(2, 6)), (r.uniform(-4, 4), r.uniform(5.5, 9), r.uniform(-0.2, 2.0)), r.uniform(0.04, 0.13), 2)
    alan((-4, -2, 4), (0, 0, 0), 190, (0.85, 0.92, 1.0), 2.0)
    alan((3.5, 1.5, 2.0), (0, 0, 0), 130, (0.2, 0.5, 1.0), 1.2)
    alan((2.0, -3.0, 2.5), (0, 0, 0), 60, (1.0, 0.75, 0.45), 1.5)
    bitir_('lab', (1.6, -6.4, 5.4), (-0.12, -0.18, 0.45), 66, tr=True)


@sahne
def goktasi():
    sc, M = kur(36, ufuk=(0.06, 0.05, 0.10), tepe=(0.01, 0.015, 0.04), guc=1.0)
    m = mat('gtas', (0.075, 0.055, 0.045), rough=0.55, metal=0.55, mottle=0.6, mottle_scale=3.5, bump=[(3, 0.9, 0.12), (13, 0.6, 0.04)])
    k = kure(m, (0, 0, 0), 1.0, 6, smooth=False)
    import numpy as np
    co = np.array([v.co[:] for v in k.data.vertices])
    n = co / np.linalg.norm(co, axis=1)[:, None]
    d = (fbm(n[:, 0] * 2.1 + n[:, 2], n[:, 1] * 2.1 - n[:, 2], 4, 11) - 0.5) * 0.75 + (fbm(n[:, 2] * 4.5 + n[:, 0], n[:, 0] * 4.5 - n[:, 1], 3, 5) - 0.5) * 0.28
    cukur = np.abs(fbm(n[:, 0] * 3.3 + 7, n[:, 1] * 3.3 + n[:, 2] * 3.3, 3, 2) - 0.5)
    d -= np.clip(0.09 - cukur, 0, 1) * 0.9
    yeni_co = n * (1 + d)[:, None] * np.array((1.0, 0.9, 0.82))
    for i, v in enumerate(k.data.vertices):
        v.co = yeni_co[i]
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    geo = N.new('ShaderNodeNewGeometry'); vor = N.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 2.6
    L.new(geo.outputs['Position'], vor.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); L.new(vor.outputs['Distance'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.045; mr.inputs['To Min'].default_value = 9.0; mr.inputs['To Max'].default_value = 0.0
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    on = N.new('ShaderNodeMapRange'); L.new(sep.outputs['X'], on.inputs['Value']); on.inputs['From Min'].default_value = -0.2; on.inputs['From Max'].default_value = 0.9
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mu.inputs[0]); L.new(on.outputs['Result'], mu.inputs[1])
    b.inputs['Emission Color'].default_value = (1.0, 0.28, 0.03, 1); L.new(mu.outputs[0], b.inputs['Emission Strength'])
    alan((3.5, -1.5, -3.0), (0, 0, 0), 700, (1.0, 0.33, 0.05), 1.0)
    alan((2.0, 1.0, -2.0), (0, 0, 0), 350, (1.0, 0.55, 0.12), 0.6)
    alan((-4, -4, 3.5), (0, 0, 0), 190, (0.45, 0.6, 1.0), 2.0)
    bitir_('goktasi', (0, -10.5, 0.0), (0, 0, 0.0), 70)


@sahne
def ors():
    sc, M = kur(32, ufuk=(0.03, 0.012, 0.005), tepe=(0.006, 0.005, 0.007), guc=1.0)
    zemin(M, M['toprak'], 40, 120, 0.02)
    for k in range(10):
        for i in range(-6, 7):
            kutu(M['tas'], (i * 0.62 + (k % 2) * 0.3, 2.6, 0.18 + k * 0.36), (0.60, 0.45, 0.34), 0.03, jitter=0.006, seed=k * 13 + i)
    kutu(emit('agiz', (1.0, 0.22, 0.01), 1.6), (-1.35, 2.34, 0.95), (0.95, 0.06, 0.85), 0.20)
    point((-1.35, 1.9, 1.0), 120, (1.0, 0.4, 0.08), 0.3)
    silindir(M['ahsap'], (0.25, 0, 0.30), 0.36, 0.62, bevel=0.04)
    ors_m = mat('orsm', (0.10, 0.10, 0.11), rough=0.45, metal=1.0, mottle=0.3, mottle_scale=8, bump=[(30, 0.4, 0.008)])
    levha(ors_m, [(-0.18, 0.61), (0.68, 0.61), (0.60, 0.72), (0.46, 0.78), (0.46, 0.90), (0.74, 0.92), (0.74, 1.04), (-0.05, 1.04), (-0.48, 0.99),
                  (-0.05, 0.90), (0.04, 0.90), (0.04, 0.78), (-0.10, 0.72)], -0.24, 0.24, 0.035)
    kor = emit('kor', (1.0, 0.36, 0.03), 11.0)
    levha(kor, [(-0.02, 1.045), (0.20, 1.035), (0.62, 1.085), (0.20, 1.14), (-0.02, 1.125)], -0.09, 0.05, 0.02)
    point((0.3, -0.1, 1.45), 45, (1.0, 0.45, 0.1), 0.1)
    # usta: eğilmiş, çekiç indirmiş
    fM = dict(M); fM['keten'] = M['linen'][1]
    f = insan.figure(fM, (-0.80, 0.02, 0.0), 0.0, mode='su', s=1.12, head='bez')
    h0 = f['hands'][0]; h1 = f['hands'][1]
    ucu = Vector((0.16, -0.02, 1.30))
    boru(M['ahsap'], [tuple(h0.lerp(ucu, -0.05)), tuple(ucu)], 0.035)
    kutu(ors_m, tuple(ucu), (0.17, 0.17, 0.30), 0.03, rot=(0, math.radians(58), 0))
    boru(M['demir'], [tuple(h1), (0.02, -0.06, 1.10)], 0.022)
    alan((-2.5, -3.0, 3.0), (0, 0, 0.9), 90, (1.0, 0.65, 0.35), 1.2)
    alan((3.0, -0.5, 2.2), (0, 0, 1.0), 60, (0.4, 0.55, 1.0), 1.2)
    bitir_('ors', (0.9, -5.4, 2.1), (-0.08, 0, 1.05), 52)


def _tahtta(M, pos, yaw, giysi):
    k = kisi(M, pos, yaw, giysi, 'otur', basortu=M['lacivert'], s=1.18)
    return k


@sahne
def hediye():
    sc, M = kur(30, ufuk=(0.10, 0.055, 0.025), tepe=(0.015, 0.012, 0.02), guc=1.0)
    taban = mat('taban', (0.20, 0.13, 0.07), rough=0.35, spec=0.4, mottle=0.25, mottle_scale=1.2)
    for i in range(-5, 6):
        for j in range(-6, 6):
            kutu(taban, (i * 1.0, j * 1.0, -0.15), (0.985, 0.985, 0.3), 0.012)
    for x, y in ((-2.0, 1.6), (2.0, 1.6), (-2.5, 4.2), (0.0, 4.2), (2.5, 4.2)):
        silindir(M['kirec'], (x, y, 2.6), 0.36, 5.2)
        for z, m_ in ((0.35, M['kizil']), (0.52, M['lacivert']), (3.55, M['turkuaz']), (3.75, M['altin']), (3.95, M['kizil'])):
            silindir(m_, (x, y, z), 0.375, 0.14)
        silindir(M['kirec'], (x, y, 4.55), 0.36, 0.5, r2=0.62)
    mesh_obj('arka', [(-8, 5.0, -1), (8, 5.0, -1), (8, 5.0, 9), (-8, 5.0, 9)], [(0, 1, 2, 3)], mat('arkad', (0.07, 0.035, 0.018), rough=0.9, mottle=0.5, mottle_scale=1.1))
    for i in range(3):
        kutu(M['kirec'], (0.85, 0.1, 0.06 + i * 0.12), (2.0 - i * 0.3, 1.7 - i * 0.25, 0.12), 0.015)
    # taht (sola bakıyor)
    kutu(M['altin2'], (0.98, 0.1, 0.92), (0.72, 0.82, 0.12), 0.03)
    kutu(M['altin2'], (1.34, 0.1, 1.65), (0.13, 0.82, 1.55), 0.04)
    for sy in (-0.36, 0.36):
        kutu(M['altin'], (0.98, 0.1 + sy, 1.22), (0.68, 0.09, 0.08), 0.025)
        kutu(M['altin'], (0.68, 0.1 + sy, 0.62), (0.11, 0.11, 0.55), 0.02)
        kutu(M['altin'], (1.28, 0.1 + sy, 0.62), (0.11, 0.11, 0.55), 0.02)
        kure(M['altin'], (0.66, 0.1 + sy, 1.27), 0.075)
    kure(M['altin'], (1.34, 0.1, 2.52), (0.13, 0.13, 0.13))
    kral = dict(ten=M['ten'], ust=M['linen'][2], alt=M['linen'][0], sapka=M['altin'])
    k = _tahtta(M, (0.95, 0.1, 0.36), PI, kral)
    halka(M['altin'], (k['bas'].x, k['bas'].y, k['bas'].z - 0.29), 0.17, 0.045, rot=(0, math.radians(-12), 0))
    elci = dict(ten=M['ten'], ust=M['kizil'], alt=M['linen'][1], sapka=M['altin'])
    e = kisi(M, (-0.82, -0.15, 0.0), 0.12, elci, 'diz', basortu=M['linen'][3], s=1.18)
    h0, h1 = e['eller']
    orta = (h0 + h1) / 2
    kutu(M['kizil'], (orta.x + 0.08, orta.y, orta.z + 0.07), (0.34, 0.80, 0.12), 0.05)
    # kabzası krala dönük, yassı yüzü kameraya: hediye sunumu
    hancer(M, (orta.x + 0.28, orta.y - 0.42, orta.z + 0.40), (0, math.radians(76), 0), 0.34)
    alan((-3.0, -3.5, 4.5), (0, 0, 1.2), 250, (1.0, 0.74, 0.42), 1.6)
    alan((3.0, -2.0, 3.0), (0.5, 0, 1.4), 80, (0.5, 0.65, 1.0), 1.5)
    point((-2.4, 2.6, 2.2), 120, (1.0, 0.5, 0.15), 0.2); point((2.4, 2.6, 2.2), 120, (1.0, 0.5, 0.15), 0.2)
    alan((0.2, 1.2, 4.2), (0.2, 0, 1.4), 110, (1.0, 0.65, 0.3), 1.0)
    bitir_('hediye', (-0.55, -8.0, 2.5), (0.06, 0, 1.45), 56)


@sahne
def piramit():
    from ortak_col import malzemeler, kumul
    sc = reset(samples=28)
    tas, cekirdek, kum = malzemeler()
    bl = block_meshes(tas)
    world((0.035, 0.05, 0.12), 0.8)
    pyramid(0, 0, 230, 147, bl, cekirdek, faces='SEW', seed=1)
    pyramid(-71, 478, 215, 143, bl, cekirdek, faces='SW', seed=2, smooth_cap=0.17, course=1.8)
    pyramid(440, 330, 130, 80, bl, cekirdek, faces='SW', seed=3, course=1.8)
    ground(0, -300, 7000, 520, kumul([(0, 0, 125), (-71, 478, 120), (440, 330, 75)], amp=9), kum, power=2.2)
    sun((-0.92, -0.30, 0.20), 2.4, (0.45, 0.60, 1.0), angle=0.6)
    sun((0.8, -0.2, 0.08), 2.2, (1.0, 0.45, 0.15), angle=1.0)
    camera((-330, -760, 16), (2, 0, 150), lens=43)
    render('piramit', 1188, 2112)


# ================= VİDEO 2: Göbeklitepe =================
def _gunbatimi(M, guc=4.6, yon=(-0.85, -0.35, 0.22), renk=(1.0, 0.58, 0.27)):
    sun(yon, guc, renk, angle=1.2)
    alan((5, -9, 7), (0, 0, 2), 250, (0.55, 0.65, 1.0), 6.0)


@sahne
def dikili():
    sc, M = kur(32, ufuk=(0.55, 0.28, 0.14), tepe=(0.10, 0.13, 0.28), guc=0.75, yer=(0.16, 0.09, 0.04))
    zemin(M, amp=0.06)
    cember(M, (0, 1.6), R=3.6, n=12, h=2.5, duvar=1.1, on_acik=True, seed=3, mh=4.3)
    hM = dict(M); hM['keten'] = M['post']
    insan.figure(hM, (-1.45, -1.0, 0.0), math.radians(40), mode='dur', s=0.98, head='sac')
    insan.figure(hM, (-1.92, -0.45, 0.0), math.radians(10), mode='tasi', s=0.92, head='sac')
    _gunbatimi(M)
    bitir_('dikili', (0.35, -10.2, 1.15), (0.0, 1.6, 2.95), 40)


@sahne
def genis():
    sc, M = kur(28, ufuk=(0.45, 0.30, 0.22), tepe=(0.12, 0.17, 0.33), guc=0.8, yer=(0.18, 0.11, 0.05))
    zemin(M, boyut=700, res=420, amp=0.10, tepeler=((-60, 130, 40, 9), (80, 170, 55, 13), (10, 260, 90, 17)))
    cember(M, (-0.5, 0.0), R=3.6, n=12, h=2.3, duvar=1.3, on_acik=False, seed=3, mh=3.8)
    cember(M, (7.0, 8.5), R=3.0, n=10, h=2.0, duvar=1.1, on_acik=False, seed=9, mh=3.2)
    cember(M, (-7.6, 10.5), R=2.6, n=8, h=1.8, duvar=1.0, on_acik=False, seed=15, mh=2.9)
    r = random.Random(8)
    for i in range(260):
        x, y = r.uniform(-22, 22), r.uniform(-12, 34)
        if min(math.hypot(x + 0.5, y), math.hypot(x - 7, y - 8.5), math.hypot(x + 7.6, y - 10.5)) < 4.6:
            continue
        s = r.uniform(0.08, 0.42) ** 1.3
        kutu(M['tas'], (x, y, s * 0.3), (s * r.uniform(1, 2), s * r.uniform(0.8, 1.5), s * 0.8), s * 0.15, rot=(0, 0, r.random() * 3), jitter=s * 0.09, seed=i)
    hM = dict(M); hM['keten'] = M['post']
    for x, y, a in ((3.6, -3.0, 2.4), (-4.6, -2.2, 0.6), (2.0, 4.8, 3.9)):
        insan.figure(hM, (x, y, 0.0), a, mode='dur', head='sac')
    _gunbatimi(M, 4.2)
    bitir_('genis', (2.0, -24.0, 13.5), (0.0, 4.0, 0.6), 38)


@sahne
def kamp():
    sc, M = kur(32, ufuk=(0.035, 0.045, 0.10), tepe=(0.008, 0.012, 0.035), guc=1.0)
    zemin(M, amp=0.05)
    ates(M, (0.0, 0.2, 0.0), 1.15, 190, seed=3)
    giysi = dict(ten=M['ten'], ust=M['post'], alt=M['post'], sapka=M['post'])
    for x, y, a in ((-1.35, 0.55, -0.22), (1.35, 0.6, PI + 0.25), (0.35, 1.75, -PI / 2 - 0.2)):
        kisi(M, (x, y, -0.22), a, giysi, 'otur', s=1.0)
        kutu(M['tas'], (x - math.cos(a) * 0.05, y - math.sin(a) * 0.05, 0.14), (0.45, 0.45, 0.30), 0.09, jitter=0.03, seed=int(x * 9 + 20))
    hM = dict(M); hM['keten'] = M['post']
    insan.figure(hM, (-2.1, 2.3, 0.0), math.radians(-50), mode='dur', head='sac')
    r = random.Random(4)
    for x, y, s in ((-3.3, 5.2, 1.0), (2.9, 4.3, 1.2)):
        silindir(M['saman'], (x, y, 0.95 * s), 1.35 * s, 1.9 * s, r2=0.06, seg=26, smooth=False)
        for i in range(9):
            a = i / 9 * 6.28
            boru(M['ahsap'], [(x + math.cos(a) * 1.3 * s, y + math.sin(a) * 1.3 * s, 0), (x, y, 2.05 * s)], 0.035)
    dikme(M, (0.4, 7.5, 0), 0.15, 3.6, 0.85, 0.34, 7)
    dikme(M, (-1.5, 9.0, 0), -0.2, 3.1, 0.75, 0.3, 8)
    alan((-4, -3, 5), (0, 1, 0.5), 110, (0.35, 0.5, 1.0), 3.0)
    alan((3, 9, 5), (0.4, 7.5, 2), 180, (0.4, 0.55, 1.0), 2.0)
    bitir_('kamp', (0.15, -7.4, 2.35), (0.0, 1.0, 1.35), 40)


@sahne
def dikim():
    sc, M = kur(32, ufuk=(0.55, 0.33, 0.18), tepe=(0.11, 0.15, 0.32), guc=0.8, yer=(0.18, 0.10, 0.05))
    zemin(M, amp=0.05)
    aci = math.radians(34)  # dikme doğrulurken
    d = dikme(M, (-1.0, 0.0, 0.05), 0.0, 4.4, 0.92, 0.38, 5, susler=[('tilki', 0.0, 2.2, 0.6)])
    d.rotation_euler = (0, aci, 0)
    ux, uz = -1.0 + math.sin(aci) * 3.9, 0.05 + math.cos(aci) * 3.9
    for i in range(3):
        x = -0.45 + i * 0.42
        kutu(M['tas'], (x, 0.05, 0.14 + i * 0.16), (0.40, 0.8, 0.28 + i * 0.32), 0.07, jitter=0.025, seed=i)
    hM = dict(M); hM['keten'] = M['post']
    r = random.Random(1)
    for i, (x, y) in enumerate(((1.7, -0.55), (2.45, -0.25), (3.2, -0.6), (1.95, 0.75), (2.75, 0.95), (3.5, 0.65))):
        f = insan.figure(hM, (x, y, 0.0), 0.0, phase=r.random(), mode='cek', head='sac', s=0.98, seed=i)
        boru(M['halat'], [(ux, -0.18 if y < 0 else 0.18, uz), tuple(f['shoulder'])] + [tuple(f['hands'][0])], 0.024)
    for sx, sy in ((-2.5, -0.55), (-2.5, 0.55)):
        insan.figure(hM, (sx, sy, 0.0), 0.0, mode='su', head='sac', s=0.98)
        boru(M['ahsap'], [(sx + 0.55, sy * 0.7, 0.55), (-1.0, sy * 0.5, 1.15)], 0.06)
    dikme(M, (-3.6, 4.5, 0), 0.25, 3.4, 0.8, 0.32, 11)
    dikme(M, (3.9, 6.0, 0), -0.2, 3.1, 0.76, 0.3, 12)
    _gunbatimi(M, 4.4, (0.75, -0.55, 0.30))
    bitir_('dikim', (0.55, -15.2, 2.3), (0.35, 0, 2.55), 46)


@sahne
def kabart():
    sc, M = kur(36, ufuk=(0.20, 0.13, 0.09), tepe=(0.04, 0.05, 0.11), guc=0.8)
    zemin(M, amp=0.04)
    dikme(M, (0, 0, 0), math.radians(-6), 4.6, 1.25, 0.42, 9, susler=[('tilki', -0.02, 2.90, 0.82), ('yilan', 0.0, 2.45, -0.85), ('domuz', 0.0, 0.90, 0.92)])
    dikme(M, (-2.6, 3.0, 0), 0.3, 3.3, 0.8, 0.3, 21)
    dikme(M, (2.7, 4.0, 0), -0.4, 3.0, 0.75, 0.3, 22)
    sun((-0.95, -0.28, 0.16), 4.5, (1.0, 0.62, 0.30), angle=1.0)
    alan((3.5, -3, 3), (0, 0, 2), 70, (0.45, 0.6, 1.0), 2.5)
    bitir_('kabart', (0.45, -7.6, 1.95), (0.0, 0, 2.05), 58)


@sahne
def merkez():
    sc, M = kur(34, ufuk=(0.09, 0.075, 0.13), tepe=(0.012, 0.018, 0.055), guc=1.0)
    zemin(M, amp=0.04)
    cember(M, (0, 0.5), R=3.8, n=12, h=2.4, duvar=1.4, on_acik=True, seed=6, merkez_dikme=False)
    dikme(M, (-0.98, 0.0, 0), math.radians(20), 4.4, 0.98, 0.36, 31, kol=True)
    dikme(M, (1.02, 0.35, 0), math.radians(-24), 4.2, 0.94, 0.35, 32, kol=True)
    ates(M, (0.05, -1.5, 0.0), 0.75, 140, seed=5)
    alan((-6, -6, 5), (0, 0, 2.5), 260, (0.45, 0.58, 1.0), 3.0)
    alan((5, -4, 2), (0, 0, 2.0), 140, (1.0, 0.55, 0.22), 1.5)
    bitir_('merkez', (0.0, -9.6, 1.25), (0.0, 0, 2.55), 44)


@sahne
def ust():
    sc, M = kur(30, ufuk=(0.45, 0.30, 0.22), tepe=(0.14, 0.19, 0.36), guc=0.85, yer=(0.18, 0.11, 0.05))
    zemin(M, amp=0.05)
    cember(M, (0, 0), R=3.4, n=12, h=2.3, duvar=1.2, on_acik=False, seed=3, mh=3.8)
    r = random.Random(18)
    for i in range(170):
        x, y = r.uniform(-9, 9), r.uniform(-11, 11)
        if math.hypot(x, y) < 4.5:
            continue
        s = r.uniform(0.07, 0.36)
        kutu(M['tas'], (x, y, s * 0.3), (s * r.uniform(1, 2), s * r.uniform(0.8, 1.5), s * 0.8), s * 0.15, rot=(0, 0, r.random() * 3), jitter=s * 0.09, seed=i)
    sun((-0.75, -0.3, 0.45), 4.0, (1.0, 0.70, 0.40), angle=1.0)
    bitir_('ust', (0.0, -10.5, 20.0), (0.0, -0.3, 0.6), 54)


def _ev(M, x, y, R, bl, seed, cati=True):
    r = random.Random(seed)
    for k in range(5):
        a = r.random() * 0.3
        while a < 6.2832 - 0.1:
            L_ = r.uniform(0.25, 0.45)
            aci = a + L_ / 2 / R
            if not (abs(aci - 3 * PI / 2) < 0.40 and k < 4):
                put(r.choice(bl), (x + math.cos(aci) * R, y + math.sin(aci) * R, 0.11 + k * 0.20), (L_ * 0.95, 0.30, 0.19), aci + PI / 2)
            a += L_ / R
    if cati:
        silindir(M['saman'], (x, y, 1.0 + R * 0.45), R * 1.22, R * 0.9, r2=0.05, seg=30, smooth=False)
        for i in range(10):
            a = i / 10 * 6.28
            boru(M['ahsap'], [(x + math.cos(a) * R * 1.2, y + math.sin(a) * R * 1.2, 1.03), (x, y, 1.0 + R * 0.95)], 0.028)


@sahne
def koy():
    sc, M = kur(30, ufuk=(0.50, 0.32, 0.20), tepe=(0.13, 0.19, 0.38), guc=0.85, yer=(0.18, 0.11, 0.05))
    zemin(M, boyut=500, res=340, amp=0.07, tepeler=((-45, 90, 35, 8), (60, 130, 50, 12)))
    bl = block_meshes(M['tas'], 6, seed=4, rough=0.07)
    _ev(M, -2.3, 1.6, 1.35, bl, 1); _ev(M, 2.4, 3.6, 1.5, bl, 2); _ev(M, -1.4, 6.4, 1.3, bl, 3); _ev(M, 3.6, 8.6, 1.2, bl, 4)
    _ev(M, -4.8, 4.8, 1.2, bl, 5); _ev(M, 2.3, -0.3, 1.05, bl, 6, cati=False)
    # sarnıç: taş ağızlı yuvarlak su çukuru
    sx, sy = -0.55, -1.6
    silindir(M['su'], (sx, sy, 0.05), 1.0, 0.10, seg=48)
    r = random.Random(12)
    for k, R in ((0, 1.12), (1, 1.10)):
        for i in range(20):
            a = (i + k * 0.5) / 20 * 6.2832
            put(r.choice(bl), (sx + math.cos(a) * R, sy + math.sin(a) * R, 0.09 + k * 0.17), (0.34, 0.30, 0.18), a + PI / 2)
    hM = dict(M); hM['keten'] = M['post']
    insan.figure(hM, (-2.0, -2.2, 0.0), math.radians(20), mode='su', head='sac')
    insan.figure(hM, (1.0, -1.5, 0.0), math.radians(160), mode='tasi', head='sac')
    insan.figure(hM, (0.3, 2.3, 0.0), math.radians(-120), mode='dur', head='sac')
    for x, y in ((0.95, -1.95), (1.35, -1.75), (3.1, 1.2)):
        insan.body_obj([((x, y, 0.12), (x, y, 0.30), 0.14, 0.17), ((x, y, 0.36), (x, y, 0.46), 0.08, 0.09)], M['testi'], 0.02)
    ates(M, (0.9, 1.0, 0.0), 0.55, 45, seed=2)
    dikme(M, (-4.0, 11.5, 0), 0.2, 3.4, 0.8, 0.3, 41); dikme(M, (-2.6, 12.2, 0), -0.1, 3.0, 0.75, 0.3, 42)
    _gunbatimi(M, 4.2, (-0.8, -0.45, 0.30))
    bitir_('koy', (0.4, -13.8, 6.4), (0.0, 1.9, 0.75), 46)


if __name__ == '__main__':
    for ad in sys.argv[1:]:
        t0 = time.time()
        SAHNE[ad]()
        print('SAHNE TAMAM', ad, round(time.time() - t0, 1), flush=True)

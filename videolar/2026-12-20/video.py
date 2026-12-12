# 20.12: Piri Reis haritası.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
# Harita temsili olarak bizim çizdiğimizdir; gerçek haritanın kopyası değildir.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
P = IS.yol
TAU = 2 * math.pi

T2, T3, T4, T5 = IS.t('Bu'), IS.t('Hatta'), IS.t('Yıl'), IS.t('Ceylan')
T6, T7, T8 = IS.t('Piri'), IS.t('Yaklaşık'), IS.t('ve')
T9, T10, T11 = IS.t('Dört'), IS.t('Ama'), IS.t('Sence')


def kt(k, n=0):
    return IS.t(k, n, pay=0.0)


# ================= harita (temsili çizim) =================
MW, MH, K = 1400, 1900, 2
GUNEY = [(0, 560), (90, 585), (150, 605), (225, 700), (330, 728), (380, 775), (445, 800), (530, 905), (575, 1005), (545, 1055), (505, 1080), (440, 1150), (385, 1280), (330, 1400), (282, 1498),
         (330, 1555), (420, 1575), (500, 1612), (610, 1622), (705, 1662), (900, 1700), (1020, 1752), (1105, 1760), (1300, 1822), (1420, 1910), (0, 1910)]
AFRIKA = [(1420, 40), (1300, 55), (1232, 92), (1150, 182), (1192, 262), (1128, 302), (1200, 342), (1152, 420), (1080, 522), (1048, 642), (1092, 762), (1180, 822), (1292, 830), (1350, 900), (1420, 920)]
KUZEY = [(-10, -10), (330, -10), (262, 40), (205, 95), (95, 130), (60, 185), (-10, 195)]
ADALAR = [[(82, 252), (150, 205), (215, 200), (262, 282), (242, 380), (160, 425), (100, 362), (118, 300)], [(300, 420), (350, 405), (372, 440), (330, 462)], [(250, 160), (300, 150), (318, 182), (272, 196)],
          [(380, 300), (408, 290), (420, 318), (390, 330)], [(120, 470), (190, 462), (215, 488), (140, 505)], [(820, 260), (850, 250), (862, 275), (835, 285)], [(885, 225), (905, 215), (915, 240), (892, 248)],
          [(960, 470), (990, 455), (1008, 480), (975, 500)], [(930, 520), (950, 512), (960, 532), (940, 540)], [(940, 800), (970, 782), (990, 815), (955, 832)], [(1000, 845), (1025, 838), (1032, 862), (1008, 870)]]
ADAM = (185, 1010)      # başsız adam


def kagit_doku(w, h, seed):
    r = np.random.default_rng(seed)
    g = np.zeros((h, w), np.float32)
    for s, a in ((8, 0.5), (30, 0.3), (120, 0.2)):
        g += a * cv2.resize(r.random((int(s * h / w), s)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    g = (g - g.mean()) / (g.std() + 1e-6)
    taban = np.array((132, 190, 226), np.float32)     # BGR
    out = taban + g[..., None] * np.array((11, 13, 14), np.float32)
    lif = r.random((h, w)).astype(np.float32)
    out -= ((lif > 0.985)[..., None]) * 24
    return np.clip(out, 0, 255).astype(np.uint8)


def yirtik(pts, adim, gurultu, seed):
    r = np.random.default_rng(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(int(math.hypot(x1 - x0, y1 - y0) / adim), 1)
        for i in range(n):
            u = i / n
            out.append((x0 + (x1 - x0) * u + r.uniform(-gurultu, gurultu), y0 + (y1 - y0) * u + r.uniform(-gurultu, gurultu)))
    return out


def pusula_gulu(c, x, y, R, aci=0.0):
    for k, (n, boy, renk) in enumerate(((16, 0.52, (60, 90, 70)), (8, 0.74, (150, 52, 30)), (4, 1.0, (40, 30, 22)))):
        for i in range(n):
            a = i / n * TAU + aci
            yol(c, [(x + math.cos(a) * R * boy, y + math.sin(a) * R * boy), (x + math.cos(a + 0.22) * R * 0.18, y + math.sin(a + 0.22) * R * 0.18), (x, y)])
            rgb(c, renk); c.fill()
            yol(c, [(x + math.cos(a) * R * boy, y + math.sin(a) * R * boy), (x + math.cos(a - 0.22) * R * 0.18, y + math.sin(a - 0.22) * R * 0.18), (x, y)])
            rgb(c, (232, 206, 150)); c.fill_preserve(); rgb(c, renk); c.set_line_width(1.5); c.stroke()
    c.arc(x, y, R * 0.16, 0, TAU); rgb(c, (190, 140, 50)); c.fill_preserve(); rgb(c, (60, 38, 20)); c.set_line_width(2.5); c.stroke()


def gemicik(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-44, 0); c.curve_to(-30, 26, 30, 26, 48, -6); c.line_to(-44, 0); c.close_path(); rgb(c, (96, 52, 26)); c.fill()
    for dx, h in ((-18, 52), (12, 66)):
        c.move_to(dx, 0); c.line_to(dx, -h); rgb(c, (60, 36, 18)); c.set_line_width(3.5); c.stroke()
        c.move_to(dx + 2, -h + 6); c.curve_to(dx + 36, -h + 20, dx + 30, -h * 0.4, dx + 2, -12); c.close_path(); rgb(c, (238, 224, 190)); c.fill_preserve(); rgb(c, (90, 60, 34)); c.set_line_width(2); c.stroke()
        c.move_to(dx, -h); c.line_to(dx - 20, -h - 5); c.line_to(dx, -h - 12); rgb(c, (160, 40, 26)); c.fill()
    for i in range(3):
        c.move_to(-50 + i * 34, 26); c.curve_to(-40 + i * 34, 16, -34 + i * 34, 36, -22 + i * 34, 26); rgb(c, (60, 100, 110)); c.set_line_width(2.5); c.stroke()
    c.restore()


def bassiz(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)

    def uzuv(pts, kal):
        for renk, k in (((70, 36, 18), kal + 7), ((214, 160, 112), kal)):
            yol(c, pts, kapali=False); rgb(c, renk); c.set_line_width(k); c.stroke()
    uzuv([(-34, -30), (-70, -8), (-74, -62)], 17)
    uzuv([(34, -30), (70, -8), (76, -62)], 17)
    uzuv([(-18, 46), (-30, 96), (-48, 102)], 20)
    uzuv([(18, 46), (30, 96), (48, 102)], 20)
    c.move_to(-46, -46); c.curve_to(-30, -74, 30, -74, 46, -46); c.curve_to(42, 0, 34, 34, 24, 56); c.line_to(-24, 56); c.curve_to(-34, 34, -42, 0, -46, -46); c.close_path()
    rgb(c, (214, 160, 112)); c.fill_preserve(); rgb(c, (70, 36, 18)); c.set_line_width(4.5); c.stroke()
    for sx in (-1, 1):   # göğüsteki yüz
        c.save(); c.translate(sx * 20, -30); c.scale(1.0, 0.62); c.arc(0, 0, 12, 0, TAU); c.restore(); rgb(c, (250, 240, 215)); c.fill_preserve(); rgb(c, (60, 30, 14)); c.set_line_width(3); c.stroke()
        c.arc(sx * 20, -30, 4.6, 0, TAU); rgb(c, (30, 18, 10)); c.fill()
        c.move_to(sx * 6, -44); c.curve_to(sx * 16, -54, sx * 30, -52, sx * 36, -42); rgb(c, (60, 30, 14)); c.set_line_width(5); c.stroke()
    c.move_to(0, -24); c.line_to(-6, -6); c.line_to(5, -5); rgb(c, (90, 48, 24)); c.set_line_width(3.5); c.stroke()
    c.move_to(-22, 10); c.curve_to(-10, 26, 10, 26, 22, 10); c.curve_to(8, 16, -8, 16, -22, 10); c.close_path(); rgb(c, (150, 48, 34)); c.fill_preserve(); rgb(c, (60, 30, 14)); c.set_line_width(2.5); c.stroke()
    yol(c, [(-28, 50), (28, 50), (34, 70), (12, 64), (0, 76), (-12, 64), (-34, 70)]); rgb(c, (90, 120, 60)); c.fill()
    c.restore()


def harita_ciz():
    w, h = MW * K, MH * K
    srf, c, buf = tuval(w, h)
    c.scale(K, K)
    dis_ = yirtik([(26, 30), (500, 18), (980, 34), (1180, 70), (1372, 190), (1352, 620), (1384, 1130), (1350, 1500), (1372, 1868), (900, 1832), (420, 1880), (18, 1860), (40, 1300), (20, 760), (36, 320)], 24, 9, 4)
    yol(c, dis_); c.clip()
    c.set_source_rgba(0, 0, 0, 0); c.paint()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for (cx, cy), renk in (((720, 560), (130, 60, 36)), ((700, 1330), (60, 92, 70)), ((1020, 1120), (60, 48, 40))):
        for i in range(32):
            a = i / 32 * TAU
            c.move_to(cx, cy); c.line_to(cx + 2200 * math.cos(a), cy + 2200 * math.sin(a))
        rgb(c, renk, 0.34); c.set_line_width(1.6); c.stroke()
    for j, kara in enumerate([GUNEY, AFRIKA, KUZEY] + ADALAR):
        pts = yirtik(kara, 16, 3.5 if j < 3 else 2.5, 20 + j)
        yol(c, pts); rgb(c, (150, 176, 112) if j < 3 else ((174, 68, 44) if j % 3 == 0 else (96, 140, 96))); c.fill_preserve()
        rgb(c, (110, 140, 150), 0.55); c.set_line_width(14 if j < 3 else 8); c.stroke_preserve()
        rgb(c, (62, 34, 18)); c.set_line_width(4.5 if j < 3 else 3); c.stroke()
    # dağlar, nehirler, ağaçlar, not satırları
    r = np.random.default_rng(6)
    for bx, by, n in ((60, 1250, 7), (110, 1430, 6), (60, 700, 4), (1240, 560, 5)):
        for i in range(n):
            x = bx + r.uniform(-30, 150) * (1 if bx < 700 else 0.5); y = by + r.uniform(-60, 70)
            c.move_to(x - 30, y); c.line_to(x, y - 40); c.line_to(x + 30, y); c.close_path(); rgb(c, (150, 112, 64)); c.fill_preserve(); rgb(c, (62, 34, 18)); c.set_line_width(2.5); c.stroke()
    for pts in ([(0, 830), (130, 870), (200, 830), (300, 880), (440, 860), (520, 910)], [(0, 1360), (90, 1320), (190, 1340), (260, 1300), (370, 1310)], [(1400, 700), (1280, 660), (1200, 690), (1070, 640)]):
        yol(c, pts, kapali=False); rgb(c, (60, 110, 130)); c.set_line_width(9); c.stroke()
    for i in range(70):
        x, y = r.uniform(30, 420), r.uniform(1180, 1840)
        if x > 300 and y < 1500:
            continue
        c.arc(x, y, r.uniform(7, 13), 0, TAU); rgb(c, (70, 110, 60)); c.fill()
    for bx, by, n, g in ((560, 120, 6, 260), (860, 1470, 7, 330), (90, 1700, 4, 240), (640, 1800, 3, 420), (1130, 990, 5, 190)):
        for i in range(n):
            y = by + i * 24; x = bx
            c.move_to(x, y)
            while x < bx + g - r.uniform(0, 50):
                dx = r.uniform(9, 20)
                c.curve_to(x + dx * 0.3, y - r.uniform(2, 11), x + dx * 0.6, y + r.uniform(-2, 6), x + dx, y + r.uniform(-2, 2))
                x += dx
                if r.random() < 0.16:
                    x += 13; c.move_to(x, y)
            rgb(c, (58, 34, 20), 0.85); c.set_line_width(2.6); c.stroke()
    pusula_gulu(c, 720, 560, 135, 0.0)
    pusula_gulu(c, 700, 1330, 112, 0.2)
    pusula_gulu(c, 1020, 1120, 70, 0.1)
    gemicik(c, 560, 420, 1.35); gemicik(c, 880, 900, 1.1); gemicik(c, 640, 1090, 0.9); gemicik(c, 900, 1590, 1.25)
    bassiz(c, ADAM[0], ADAM[1], 1.15)
    c.reset_clip()
    yol(c, dis_); rgb(c, (90, 52, 24), 0.8); c.set_line_width(10); c.stroke()
    srf.flush()
    ust = buf.copy()
    # parşömen + mürekkep
    mask_srf, mc, mb = tuval(w, h); mc.scale(K, K); yol(mc, dis_); rgb(mc, (255, 255, 255)); mc.fill(); mask_srf.flush()
    alfa = mb[..., 3].copy()
    zem = kagit_doku(w, h, 2)
    a3 = cv2.merge([ust[..., 3]] * 3)
    ink = cv2.multiply(ust[..., :3], cv2.merge([cv2.convertScaleAbs(zem[..., 1], alpha=0.35, beta=185)] * 3), scale=1 / 255)
    img = cv2.add(ink, cv2.multiply(zem, 255 - a3, scale=1 / 255))
    # kenarlara doğru yaşlanma
    kenar = cv2.GaussianBlur(cv2.resize(alfa, (w // 8, h // 8)), (0, 0), 14)
    kenar = cv2.resize(kenar, (w, h))
    koyu = cv2.convertScaleAbs(kenar, alpha=0.55, beta=115)
    img = cv2.multiply(img, cv2.merge([cv2.convertScaleAbs(koyu, alpha=0.90), cv2.convertScaleAbs(koyu, alpha=0.97), koyu]), scale=1 / 255)
    img = cv2.multiply(img, cv2.merge([alfa] * 3), scale=1 / 255)
    return img, alfa


HAR, HARa = harita_ciz()
HAR4 = cv2.resize(HAR, (MW // 2, MH // 2), interpolation=cv2.INTER_AREA)
HAR4a = cv2.resize(HARa, (MW // 2, MH // 2), interpolation=cv2.INTER_AREA)


def ahsap_zemin():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.random.default_rng(5)
    lif = cv2.resize(r.random((H // 3, 60)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    lif2 = cv2.resize(r.random((H // 24, 190)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    isik = np.clip(1.25 - np.hypot(x - 380, y - 700) / 1500, 0.25, 1.1)
    d = (0.55 + 0.55 * lif + 0.35 * lif2) * isik * (1 - 0.55 * ((x % 270) < 4))
    return np.clip(np.stack([22 * d, 40 * d, 72 * d], -1), 0, 255).astype(np.uint8)


AHSAP = ahsap_zemin()


def harita_bak(mx, my, olc, aci=0.0, ex=540, ey=960, golge=True, zemin=None):
    """haritanın (mx,my) noktası ekranda (ex,ey) olacak biçimde"""
    img = (AHSAP if zemin is None else zemin).copy()
    if olc < 0.62:
        src, a, s = HAR4, HAR4a, olc * 2
        cx, cy = mx / 2, my / 2
    else:
        src, a, s = HAR, HARa, olc / K
        cx, cy = mx * K, my * K
    M = cv2.getRotationMatrix2D((cx, cy), aci, s)
    M[0, 2] += ex - cx; M[1, 2] += ey - cy
    c = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpAffine(a, M, (W, H))
    if golge:
        g = cv2.resize(m, (W // 4, H // 4))
        g = cv2.resize(cv2.GaussianBlur(np.roll(np.roll(g, 7, 0), 5, 1), (0, 0), 6), (W, H))
        img = cv2.subtract(img, cv2.merge([cv2.convertScaleAbs(g, alpha=0.30)] * 3))
    return ustune(img, c, m), M


def nokta(M, mx, my, olc):
    """harita noktası -> ekran"""
    if olc < 0.62:
        px, py = mx / 2, my / 2
    else:
        px, py = mx * K, my * K
    return M[0, 0] * px + M[0, 1] * py + M[0, 2], M[1, 0] * px + M[1, 1] * py + M[1, 2]


def kiyi_ciz(img, M, olc, ilerle, kalin=11):
    pts = [nokta(M, x, y, olc) for x, y in GUNEY[1:-2]]
    boy = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    hedef = sum(boy) * ilerle
    ciz = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), boy):
        if hedef <= 0:
            break
        u = min(hedef / max(l, 1e-6), 1)
        ciz.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); hedef -= l
    if len(ciz) < 2:
        return
    srf, c, buf = tuval(W, H)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for kal, renk, al in ((kalin * 3.4, (255, 190, 40), 0.30), (kalin * 1.7, (255, 214, 60), 0.7), (kalin * 0.6, (255, 250, 220), 1.0)):
        yol(c, ciz, kapali=False); rgb(c, renk, al); c.set_line_width(kal); c.stroke()
    srf.flush()
    koy_katman(img, buf)
    parlama(img, ciz[-1][0], ciz[-1][1], 90, (90, 200, 255), 0.9)


# ---------------- 1) kanca: açılan deri ----------------
def s_kanca(t0, t1):
    amr = kt('Amerika') - 0.12
    tz = Toz(90, (120, 180, 230), (10, -20), 31, buyuk=0.10, guc=0.6)

    def f(t, u):
        olc = 0.74 * (1 + 0.08 * u)
        mx, my = 700, 950
        ex, ey = 540, 1010
        ac = 0.20 + 0.80 * sm(0.0, 1.35, t)
        tam, M = harita_bak(mx, my, olc, 0, ex, ey)
        x0 = nokta(M, 0, 950, olc)[0]; x1 = nokta(M, MW, 950, olc)[0]
        sinir = int(lerp(x0, x1, ac))
        img = AHSAP.copy()
        img[:, :max(min(sinir, W), 0)] = tam[:, :max(min(sinir, W), 0)]
        if ac < 0.995:  # dürülmüş kısım
            y0 = int(nokta(M, 0, 10, olc)[1]); y1 = int(nokta(M, 0, 1880, olc)[1])
            R = int(lerp(92, 40, ac))
            srf, c, buf = tuval(W, H)
            c.rectangle(sinir + R * 1.7, y0 + 22, 34, y1 - y0); rgb(c, (0, 0, 0), 0.30); c.fill()
            c.rectangle(sinir - R * 0.35, y0 - 10, R * 2.1, y1 - y0 + 20)
            gecis(c, sinir - R * 0.35, 0, sinir + R * 1.75, 0, [(0, (110, 72, 40)), (0.35, (236, 204, 140)), (0.55, (214, 172, 110)), (1, (84, 52, 28))]); c.fill()
            for yy in (y0 - 10, y1 + 10):
                c.save(); c.translate(sinir + R * 0.7, yy); c.scale(1, 0.32); c.arc(0, 0, R * 1.05, 0, TAU); c.restore(); rgb(c, (172, 130, 76)); c.fill_preserve(); rgb(c, (86, 54, 28)); c.set_line_width(5); c.stroke()
            srf.flush()
            koy_katman(img, buf)
        if t >= amr:
            k = sm(amr, amr + 0.5, t)
            puls = 0.75 + 0.25 * math.sin((t - amr) * 9)
            kiyi_ciz(img, M, olc, k, 12)
            gx, gy = nokta(M, 250, 1200, olc)
            parlama(img, gx, gy, 430, (20, 130, 255), 0.55 * k * puls)
        toz_bulutu(img, t, 0.05, 420, 1100, 22, 480, 1.4, (120, 170, 215), 8, 66)
        tz.ciz(img, t)
        sx, sy = sarsinti(t, amr + 0.1, 24)
        z = 1.0 + 0.10 * sm(amr - 0.1, amr + 0.35, t)
        img = cv2.warpAffine(img, np.float32([[z, 0, 420 * (1 - z) + sx], [0, z, 1150 * (1 - z) + sy]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 2) Osmanlı gemisi ----------------
def s_gemi(t0, t1):
    f_ = dis('gemi', ((1.0, -17.5, 3.4), (0.2, 0.0, 3.0), 56),
             dict(ufuk_r=(90, 170, 255), orta_r=(120, 110, 170), ust_r=(90, 52, 44), bulut_koyu=(100, 80, 130), bulut_acik=(150, 185, 255), yogun=0.5, hiz=2.4, gunes=(72, 0.13, (110, 200, 255), 0.85)),
             lambda t, u: dict(z=1.05 + 0.14 * u, py=14 * math.sin(t * 2.0), px=-30 + 60 * u, d=0.22 * u, tx=-0.20 + 0.34 * u), t0, sis=((110, 110, 165), 45.0, 80.0, 0.7), lut_=SICAK, zmin=4.0)
    return f_


# ---------------- 3) başsız adam ----------------
def s_bassiz(t0, t1):
    bas_ = kt('başsız') - 0.15

    def f(t, u):
        v = t - t0
        k = sm(0.05, bas_ - t0 + 0.45, v)
        olc = lerp(0.95, 2.75, k) * (1 + 0.05 * u)
        mx = lerp(520, ADAM[0], k); my = lerp(900, ADAM[1] + 8, k)
        img, M = harita_bak(mx, my, olc, 0, 540, lerp(960, 1000, k), golge=False)
        if t >= bas_ + 0.25:
            a = sm(bas_ + 0.25, bas_ + 0.75, t)
            px, py = nokta(M, ADAM[0], ADAM[1] + 6, olc)
            srf, c, buf = tuval(W, H)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.save(); c.translate(px, py); c.scale(1.0, 1.08); c.arc(0, 0, 135 * olc, -1.9, -1.9 + TAU * 1.04 * a); c.restore()
            rgb(c, (232, 44, 30)); c.set_line_width(20); c.stroke(); srf.flush()
            koy_katman(img, buf)
        sx, sy = sarsinti(t, bas_ + 0.3, 20)
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.03, 0, sx - 16], [0, 1.03, sy - 29]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 4) 1513 ----------------
def s_yil(t0, t1):
    taban, _ = harita_bak(720, 900, 1.25, -6)
    taban = cv2.convertScaleAbs(cv2.GaussianBlur(taban, (0, 0), 6), alpha=0.45)
    srf, c, buf = tuval(820, 820)
    pusula_gulu(c, 410, 410, 390, 0.0)
    c.arc(410, 410, 398, 0, TAU); rgb(c, (232, 196, 110)); c.set_line_width(9); c.stroke(); srf.flush()
    gul = buf[..., :3].copy(); gula = buf[..., 3].copy()
    say = yazi([('1513', ANTON, 360, ALTIN, 16)])
    tz = Toz(60, (120, 190, 240), (8, -14), 33, buyuk=0.08, guc=0.5)

    def f(t, u):
        v = t - t0
        img = taban.copy()
        k = sm(0, 0.4, v)
        sprite(img, gul, gula, 540, 1010, (0.5 + 0.55 * k) + 0.06 * u, 130 * (1 - k) + 14 * v)
        tz.ciz(img, t)
        a = sm(0.1, 0.35, v)
        koy(img, say, 540, 360, 1.7 - 0.7 * a, a)
        return img, ICERI
    return f


# ---------------- 5) ceylan derisi, Güney Amerika ----------------
def s_deri(t0, t1):
    guney = kt('Güney') - 0.15

    def f(t, u):
        k = sm(guney, guney + 0.8, t)
        olc = lerp(0.70 * (1 + 0.05 * sm(t0, guney, t)), 1.20, k) * (1 + 0.04 * u)
        mx = lerp(700, 420, k); my = lerp(950, 1260, k)
        img, M = harita_bak(mx, my, olc, lerp(-4 * (1 - sm(t0, t0 + 0.6, t)), 0, k), 540, 990)
        if t >= guney:
            kiyi_ciz(img, M, olc, sm(guney + 0.1, guney + 1.7, t), 11)
        return img, ICERI
    return f


# ---------------- 6) Kolomb'un kayıp haritası ----------------
def parca_harita(w, h, seed, renk_koy=1.0):
    """küçük eski harita parçası"""
    srf, c, buf = tuval(w, h)
    r = np.random.default_rng(seed)
    pts = yirtik([(14, 12), (w - 16, 18), (w - 12, h - 14), (18, h - 18)], 14, 7, seed)
    yol(c, pts); gecis(c, 0, 0, w, h, [(0, (236, 210, 156)), (1, (176, 134, 82))]); c.fill_preserve()
    c.save(); c.clip_preserve()
    for i in range(16):
        a = i / 16 * TAU
        c.move_to(w * 0.6, h * 0.4); c.line_to(w * 0.6 + w * math.cos(a), h * 0.4 + w * math.sin(a))
    rgb(c, (130, 60, 36), 0.35); c.set_line_width(1.5); c.new_path()
    for i in range(16):
        a = i / 16 * TAU
        c.move_to(w * 0.6, h * 0.4); c.line_to(w * 0.6 + w * math.cos(a), h * 0.4 + w * math.sin(a))
    c.stroke()
    for j in range(3):
        cx, cy = r.uniform(w * 0.15, w * 0.85), r.uniform(h * 0.2, h * 0.85); R = r.uniform(w * 0.09, w * 0.22)
        yol(c, [(cx + math.cos(a) * R * r.uniform(0.5, 1.2), cy + math.sin(a) * R * r.uniform(0.4, 0.9)) for a in np.linspace(0, TAU, 12)[:-1]])
        rgb(c, (140, 164, 104)); c.fill_preserve(); rgb(c, (62, 34, 18)); c.set_line_width(3); c.stroke()
    pusula_gulu(c, w * 0.62, h * 0.38, w * 0.10)
    c.restore()
    yol(c, pts); rgb(c, (84, 48, 22)); c.set_line_width(4); c.stroke()
    srf.flush()
    return buf[..., :3].copy(), buf[..., 3].copy()


def s_kolomb(t0, t1):
    kol = kt("Kolomb'un") - 0.1
    pr, pa = parca_harita(520, 420, 41)
    ad = yazi([('PİRİ REİS', ANTON, 220, ALTIN, 13)])
    y1 = yazi([("KOLOMB'UN", ANTON, 160, BEYAZ, 11)]); y2 = yazi([('KAYIP HARİTASI', ANTON, 130, SARI, 10)])

    def f(t, u):
        olc = 0.78 + 0.05 * u
        img, M = harita_bak(560, 800, olc, 0, 540, 1010)
        hx, hy = nokta(M, 230, 310, olc)
        if t >= kol:
            k = sm(kol, kol + 1.1, t)
            x = lerp(1400, hx, k); y = lerp(560, hy, k)
            sol = 1 - sm(kol + 1.25, kol + 1.75, t)
            parlama(img, x, y, 340, (40, 170, 255), 0.55 * (0.6 + 0.4 * math.sin(t * 8)))
            sprite(img, pr, pa, x, y, lerp(1.05, 0.80, k), 24 * (1 - k), sol)
            kivilcim(img, t, kol + 1.1, int(hx), int(hy), 70, seed=18)
            a = sm(kol, kol + 0.2, t)
            koy(img, y1, 540, 250, 1.4 - 0.4 * a, a); koy(img, y2, 540, 410, 1, a)
        else:
            a = sm(t0, t0 + 0.2, t)
            koy(img, ad, 540, 320, 1.6 - 0.6 * a, a)
        return img, ICERI
    return f


# ---------------- 7) yirmi harita ----------------
def s_yirmi(t0, t1):
    ps = [parca_harita(300, 250, 50 + i) for i in range(5)]
    r = np.random.default_rng(19)
    yer = []
    for i in range(20):
        s_, sut = divmod(i, 4)
        x = 160 + sut * 253 + r.uniform(-14, 14); y = 640 + s_ * 205 + r.uniform(-14, 14)
        a = r.uniform(0, TAU)
        yer.append((x, y, x + 1400 * math.cos(a), y + 1400 * math.sin(a), r.uniform(-11, 11)))
    zm = cv2.convertScaleAbs(AHSAP, alpha=0.9)
    birles = kt('yararlandı') - 0.2
    say = {}
    y2 = yazi([('HARİTA!', ANTON, 130, BEYAZ, 9)])
    tam, taM = harita_bak(700, 950, 0.62, 0, 540, 1010)
    ay = cv2.warpAffine(HARa, cv2.getRotationMatrix2D((0, 0), 0, 1) if False else taM, (W, H))

    def f(t, u):
        v = t - t0
        img = zm.copy()
        n = 0
        b = sm(birles, birles + 0.55, t)
        for i, (x, y, x0, y0, aci) in enumerate(yer):
            k = sm(i * 0.055, i * 0.055 + 0.35, v)
            if k <= 0:
                continue
            n = i + 1
            xx = lerp(lerp(x0, x, k), 540, b); yy = lerp(lerp(y0, y, k), 1010, b)
            rgb_, a = ps[i % 5]
            sprite(img, rgb_, a, xx, yy, 0.86 * (1 - 0.45 * b), aci * (1 - b) + 200 * (1 - k))
        if b > 0.55:
            k2 = sm(birles + 0.35, birles + 0.7, t)
            img = cv2.addWeighted(tam, k2, img, 1 - k2, 0)
            parlama(img, 540, 1010, 560, (60, 180, 255), 0.9 * math.sin(math.pi * min(max((t - birles - 0.3) / 0.7, 0), 1)))
        if n:
            if n not in say:
                say[n] = yazi([(str(n), ANTON, 290, SARI, 14)])
            koy(img, say[n], 540, 270)
            koy(img, y2, 540, 480)
        return img, ICERI
    return f


# ---------------- 8) huzura ----------------
def s_sultan(t0, t1):
    pl = Plaka('saray', 52, zmin=2.0)
    tz = Toz(70, (80, 170, 255), (5, -16), 34, buyuk=0.08, guc=0.5)

    def f(t, u):
        m = pl.harita(z=1.02 + 0.30 * sm(0, 1, u), px=lerp(-40, 0, u), py=-70 * u, d=0.14 * u, tx=-0.10 + 0.14 * u)
        img = ustune(np.zeros((H, W, 3), np.uint8), rm(pl.rgb, m), rm(pl.a, m))
        tz.ciz(img, t)
        return img, SICAK
    return f


# ---------------- 9) Topkapı ----------------
def s_topkapi(t0, t1):
    return dis('topkapi', ((0.0, -8.0, 2.4), (0.0, 14.0, 6.0), 40),
               dict(ufuk_r=(150, 200, 255), orta_r=(190, 170, 185), ust_r=(170, 110, 76), bulut_koyu=(160, 140, 170), bulut_acik=(200, 220, 255), yogun=0.42, hiz=2.0, gunes=(150, 0.17, (130, 205, 255), 0.8)),
               lambda t, u: dict(z=1.03 + 0.16 * u, py=60 - 110 * u, d=0.20 * u, tx=-0.10 + 0.18 * u), t0, sis=((170, 160, 190), 30.0, 60.0, 0.5), lut_=SICAK, zmin=5.0)


# ---------------- 10) kayıp parçalar ----------------
def s_kayip(t0, t1):
    kayip = kt('Kayıp') - 0.1; asya = kt("Asya'nın") - 0.1
    zm = cv2.convertScaleAbs(AHSAP, alpha=0.75)
    KUTULAR = [[(560, 640), (840, 655), (815, 960), (868, 1150), (600, 1120), (572, 900)], [(868, 660), (1052, 640), (1050, 1010), (840, 950)],
               [(600, 1145), (880, 1178), (1052, 1040), (1045, 1390), (590, 1375)]]
    soru = [yazi([('?', ANTON, 170, BEYAZ, 9)]) for _ in range(1)]
    asy = yazi([('ASYA?', ANTON, 170, SARI, 12)])

    def f(t, u):
        v = t - t0
        k = sm(0.0, 0.7, v)
        olc = lerp(0.70, 0.385, k)
        img, M = harita_bak(700, 950, olc, 0, lerp(540, 292, k), lerp(1000, 1012, k), zemin=zm)
        for i, kutu_ in enumerate(KUTULAR):
            a = sm(0.55 + i * 0.3, 0.85 + i * 0.3, v)
            if a <= 0:
                continue
            srf, c, buf = tuval(W, H)
            yol(c, yirtik(kutu_, 24, 6, 70 + i))
            rgb(c, (255, 214, 120), (0.10 + 0.08 * math.sin(t * 5 + i)) * a); c.fill_preserve()
            c.set_dash([22, 16], -t * 34); rgb(c, (255, 232, 160), a); c.set_line_width(7); c.stroke(); c.set_dash([])
            srf.flush()
            koy_katman(img, buf)
        for i, (x, y) in enumerate(((705, 870), (950, 820), (815, 1260))):
            a = sm(0.8 + i * 0.3, 1.05 + i * 0.3, v)
            if i < 2 and t >= asya:
                continue
            koy(img, soru[0], x, y + 8 * math.sin(t * 3 + i), 1.3 - 0.3 * a, a)
        if t >= asya:
            a = sm(asya, asya + 0.2, t)
            parlama(img, 880, 820, 260, (40, 170, 255), 0.7)
            koy(img, asy, 850, 820, 1.7 - 0.7 * a, a)
            sx, sy = sarsinti(t, asya + 0.15, 16)
            if sx or sy:
                img = cv2.warpAffine(img, np.float32([[1.02, 0, sx - 11], [0, 1.02, sy - 19]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 11) sence nerede ----------------
def s_son(t0, t1):
    taban, _ = harita_bak(1150, 950, 0.95, 0)
    taban = cv2.convertScaleAbs(cv2.GaussianBlur(taban, (0, 0), 7), alpha=0.5)
    soru = yazi([('?', ANTON, 520, ALTIN, 16)])
    bas_kare = s_kanca(0.0, T2)(0.0, 0.0)[0]      # açılış karesi (döngü)

    def f(t, u):
        v = t - t0
        img = taban.copy()
        z = 1.0 + 0.10 * u
        img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        k = sm(0, 0.25, v)
        parlama(img, 540, 850, 430, (30, 120, 230), 0.6 + 0.2 * math.sin(t * 6))
        koy(img, soru, 540, 850 + 16 * math.sin(t * 2.6), 1.5 - 0.5 * k + 0.04 * u, k)
        # döngü: başa sar
        k2 = sm(t1 - 0.9, t1 - 0.2, t)
        if k2 > 0:
            ilk = bas_kare
            img = cv2.addWeighted(ilk, k2, img, 1 - k2, 0)
        return img, ICERI
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_gemi), ('03', T3, s_bassiz), ('04', T4, s_yil), ('05', T5, s_deri), ('06', T6, s_kolomb),
         ('07', T7, s_yirmi), ('08', T8, s_sultan), ('09', T9, s_topkapi), ('10', T10, s_kayip), ('11', T11, s_son)]

YAZILAR = [
    etiket(0.0, kt('Amerika') - 0.15, [('UNUTULMUŞ', ANTON, 170, BEYAZ, 12), ('BİR DERİ...', ANTON, 180, SARI, 12)], 300),
    etiket(kt('Amerika') - 0.05, T2 - 0.05, [('AMERİKA!', ANTON, 260, SARI, 15)], 300),
    etiket(T2 + 0.05, T3 - 0.05, [('OSMANLI', ANTON, 180, ALTIN, 12), ('DENİZCİSİ', ANTON, 160, BEYAZ, 11)], 300),
    etiket(kt('başsız') - 0.05, T4 - 0.05, [('BAŞSIZ ADAM?!', ANTON, 170, SARI, 13)], 330),
    etiket(kt('Ceylan'), kt('Güney') - 0.2, [('CEYLAN DERİSİ', ANTON, 150, SARI, 11)], 280),
    etiket(kt('Güney') - 0.1, T6 - 0.05, [('GÜNEY AMERİKA', ANTON, 140, SARI, 11), ('KIYILARI!', ANTON, 150, BEYAZ, 11)], 300),
    etiket(kt('Yavuz') - 0.1, T9 - 0.05, [('YAVUZ SULTAN', ANTON, 140, ALTIN, 11), ('SELİM', ANTON, 180, BEYAZ, 12)], 270),
    etiket(T9 + 0.05, T10 - 0.05, [('1929', ANTON, 260, ALTIN, 13), ('TOPKAPI SARAYI', ANTON, 110, BEYAZ, 9)], 310),
    etiket(T10 + 0.15, kt('Kayıp') - 0.15, [('BÜYÜK KISMI', ANTON, 140, BEYAZ, 11), ('KAYIP!', ANTON, 220, KIRMIZI, 13)], 320),
    etiket(kt('Kayıp') - 0.05, T11 - 0.05, [('KAYIP PARÇA', ANTON, 150, SARI, 11)], 320),
    etiket(T11 + 0.02, IS.sure - 0.5, [('SENCE', ANTON, 150, BEYAZ, 11), ('NEREDE?', ANTON, 200, SARI, 13)], 330),
    cagri(kt('nerede?') + 0.1, IS.sure, y=1215),
    not_(0.0, T2, 'temsili çizim', y=1650),
    not_(T3, T8, 'temsili çizim, haritanın kopyası değildir', y=1650),
    not_(T10, T11, 'temsili çizim', y=1650),
]

ALT = IS.altyazi([('bin beş yüz on üç.', '1513.'), ('Yaklaşık yirmi', 'Yaklaşık 20'), ('Dört yüz yıl', '400 yıl')])

SES = dict(vurgular=[[0.1, 'davul'], [kt('Amerika') - 0.05, 'buum'], [T2, 'davul'], [kt('başsız') + 0.15, 'buum'], [T4, 'davul'], [kt('Güney') - 0.1, 'cin'], [T6, 'davul'],
                     [kt("Kolomb'un") + 1.0, 'cin'], [T7, 'davul'], [kt('yararlandı') + 0.1, 'buum'], [kt('Yavuz') - 0.1, 'davul'], [T9, 'cin'], [T10, 'buum'], [kt("Asya'nın") - 0.1, 'buum'], [T11, 'davul']],
           ortam=[[T2, T3 - T2, 'ruzgar'], [T9, T10 - T9, 'ruzgar']], dizi='hicaz',
           bolumler=[[0.0, 'gizem'], [T2, 'yuce'], [T3, 'gizem'], [T5, 'sakin'], [T6, 'ritim'], [T8, 'yuce'], [T10, 'gizem'], [T11, 'yuce']])

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

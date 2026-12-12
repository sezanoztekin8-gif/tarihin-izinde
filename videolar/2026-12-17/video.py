# 17.12: Toprak askerler.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
P = IS.yol
TAU = 2 * math.pi

T2, T3, T4, T5 = IS.t('Ama'), IS.t('Yıl'), IS.t('Arkeologlar'), IS.t('Altında')
T6, T7, T8 = IS.t('Hiçbirinin'), IS.t('Savaş'), IS.t('Görevleri,')
T9, T10, T11 = IS.t('İmparatorun'), IS.t('Eski'), IS.t('Sence')


def kt(k, n=0):
    return IS.t(k, n, pay=0.0)


def izdusum(p, pos=(0, -5.2, 3.7), hedef=(0, 0.35, -0.10), lens=47):
    """dünya noktası -> plaka pikseli"""
    pos = np.array(pos, float); f = np.array(hedef, float) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.array(p, float) - pos; fp = lens / 36 * PH
    return PW / 2 + fp * d.dot(r) / d.dot(f), PH / 2 - fp * d.dot(u) / d.dot(f)


def kafa_sp(i):
    return kirp(*oku(P, f'kafa{i}'))


def zemin_rgb(merkez, ic, dis_, w=W, h=H):
    srf, c, buf = tuval(w, h)
    g = cairo.RadialGradient(merkez[0], merkez[1], 40, merkez[0], merkez[1], h * 0.66)
    g.add_color_stop_rgb(0, ic[0] / 255, ic[1] / 255, ic[2] / 255); g.add_color_stop_rgb(1, dis_[0] / 255, dis_[1] / 255, dis_[2] / 255)
    c.set_source(g); c.paint(); srf.flush()
    return buf[..., :3].copy()


def kurek():
    """cairo ile kürek (ağız aşağıda)"""
    srf, c, buf = tuval(260, 900)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for kal, renk in ((46, (52, 30, 14)), (34, (150, 98, 50)), (8, (196, 142, 80))):
        c.move_to(130 - (6 if kal < 10 else 0), 60); c.line_to(130 - (6 if kal < 10 else 0), 620); rgb(c, renk); c.set_line_width(kal); c.stroke()
    c.move_to(68, 58); c.line_to(192, 58); rgb(c, (90, 56, 28)); c.set_line_width(36); c.stroke()
    yol(c, [(52, 610), (208, 610), (196, 790), (130, 868), (64, 790)])
    gecis(c, 52, 610, 208, 868, [(0, (190, 196, 200)), (0.5, (120, 124, 130)), (1, (62, 64, 70))]); c.fill_preserve()
    rgb(c, (40, 40, 46)); c.set_line_width(6); c.stroke()
    srf.flush()
    return katman(buf)


# ---------------- 1) kanca: topraktan kafa ----------------
def s_kanca(t0, t1):
    A, Aa = oku(P, 'cukur')
    A = ustune(np.full_like(A, (60, 90, 130)), A, Aa)
    hrgb, ha = kafa_sp(1)
    hrgb = cv2.convertScaleAbs(hrgb, alpha=1.12)
    kr, ka = kurek()
    ex, ey = izdusum((0, 0, 0.02)); ax = abs(izdusum((0.98, 0, 0))[0] - ex); ay = izdusum((0, -0.86, 0.05))[1] - ey
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    lip = ey + ay * np.sqrt(np.clip(1 - ((xx - ex) / ax) ** 2, 0, 1)) - 18
    lip += 9 * np.sin(xx / 37.0) + 6 * np.sin(xx / 13.0)
    maske = (np.clip((lip - yy) / 7.0, 0, 1) * 255).astype(np.uint8)
    golge = (np.clip((lip - yy) / 150.0, 0, 1) * 150 + 105).astype(np.uint8)
    golge = cv2.merge([golge, golge, golge])
    del yy, xx, lip
    cik = kt('topraktan') - 0.25
    son = kt('çıktı!')

    def f(t, u):
        img = A.copy()
        # kafa: çukurdan yükselir
        k = 0.16 * sm(0, 1.1, t) + 0.84 * sm(cik, son + 0.05, t)
        h, w = ha.shape
        olc = 520 / w
        ust = lerp(ey + ay * 0.45, ey - h * olc * 0.63, k)
        cx = ex + 5 * math.sin(t * 31) * (1 if cik < t < son else 0)
        kat = np.zeros_like(img); am = np.zeros((PH, PW), np.uint8)
        M = np.float32([[olc, 0, cx - w * olc / 2], [0, olc, ust]])
        c = cv2.warpAffine(hrgb, M, (PW, PH)); m = cv2.warpAffine(ha, M, (PW, PH))
        m = cv2.multiply(m, maske, scale=1 / 255)
        c = cv2.multiply(c, cv2.merge([maske, maske, maske]), scale=1 / 255)
        img = ustune(img, cv2.multiply(c, golge, scale=1 / 255), m)
        # kürek darbeleri
        for tv, kx in ((0.22, -330), (1.05, 340)):
            if t < tv + 0.55:
                v = t - tv
                if v < 0:
                    yk = lerp(-260, 60, sm(tv - 0.22, tv, t)); aci = -38 * np.sign(kx)
                else:
                    yk = 60 - 640 * sm(0.12, 0.55, v); aci = -38 * np.sign(kx) + 22 * np.sign(kx) * sm(0, 0.3, v)
                if t > tv - 0.22:
                    sprite(img, kr, ka, ex + kx, ey - 270 + yk, 0.92, aci, 1 - sm(tv + 0.4, tv + 0.55, t))
            toz_bulutu(img, t, tv, ex + kx * 0.75, ey + 90, 16, 260, 0.9, (78, 122, 170), int(tv * 10) + 3, 46)
            u_ = t - tv
            if 0 <= u_ < 0.9:
                rr_ = np.random.default_rng(int(tv * 100))
                for i in range(34):
                    vx = rr_.uniform(-420, 420); vy = rr_.uniform(-900, -250)
                    x = ex + kx * 0.75 + vx * u_; y = ey + 90 + vy * u_ + 1500 * u_ * u_
                    cv2.circle(img, (int(x), int(y)), int(rr_.uniform(6, 17)), (34, 62, 98), -1, cv2.LINE_AA)
        toz_bulutu(img, t, cik, ex, ey + 60, 26, 430, 1.5, (90, 135, 182), 9, 62)
        toz_bulutu(img, t, son - 0.1, ex, ey + 40, 18, 520, 1.1, (105, 150, 195), 11, 58)
        z = 1.05 + 0.10 * sm(0, cik, t) + 0.34 * sm(cik, son + 0.2, t) + 0.05 * u
        sx, sy = 0, 0
        for tc, g in ((0.22, 22), (1.05, 22), (cik, 34)):
            a, b = sarsinti(t, tc, g); sx += a; sy += b
        out = kamera(img, z, 0.5, lerp(0.50, (ey - 60) / PH, sm(cik, son, t)), sx, sy)
        isik_patlamasi(out, sm(t1 - 0.16, t1, t), (80, 170, 250))
        return out, SICAK
    return f


# ---------------- 2) kil! ----------------
def s_kil(t0, t1):
    fon = zemin_rgb((540, 850), (120, 70, 38), (14, 8, 5))
    rgb_, a = kafa_sp(1)
    h, w = a.shape
    r = np.random.default_rng(6)
    kir = cv2.resize(r.integers(0, 255, (h // 14, w // 14)).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    kirli = cv2.multiply(rgb_, cv2.merge([cv2.convertScaleAbs(kir, alpha=0.5, beta=70)] * 3), scale=1 / 255)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    capraz = (xx * 0.5 + yy) / (w * 0.5 + h)

    def f(t, u):
        v = t - t0
        img = fon.copy()
        s = sm(0.1, 1.15, v) * 1.2 - 0.1
        m = (np.clip((s - capraz) * 14, 0, 1) * 255).astype(np.uint8)
        m3 = cv2.merge([m, m, m])
        sp = cv2.add(cv2.multiply(rgb_, m3, scale=1 / 255), cv2.multiply(kirli, 255 - m3, scale=1 / 255))
        olc = (760 / w) * (1.0 + 0.14 * u)
        parlama(img, 540, 800, 620, (40, 90, 170), 0.55)
        sprite(img, sp, a, 540, 900, olc, 2.5 * math.sin(v * 2.1))
        if 0 < s < 1.05:
            x = 540 + (s - 0.55) * 500; y = 900 + (s - 0.5) * 800
            toz_bulutu(img, t, t0 + 0.15, x, y, 14, 200, 1.2, (100, 140, 185), 4, 40)
            parlama(img, x, y, 150, (80, 150, 230), 0.8)
        kivilcim(img, t, kt('kildendi.') + 0.1, 540, 700, 40, seed=8)
        return img, SICAK
    return f


# ---------------- 3) 1974, Çin ----------------
def s_tarla(t0, t1):
    f_ = dis('tarla', ((0, -3.0, 2.35), (0, 7.0, 1.55), 40),
             dict(ufuk_r=(170, 205, 240), orta_r=(215, 180, 140), ust_r=(170, 112, 62), bulut_koyu=(190, 190, 200), bulut_acik=(245, 248, 255), yogun=0.42, hiz=2.0, gunes=(250, 0.20, (170, 225, 255), 0.7)),
             lambda t, u: dict(z=1.04 + 0.16 * u, py=40 * u, d=0.16 * u, tx=-0.2 + 0.3 * u), t0, sis=((205, 195, 185), 30.0, 90.0, 0.75), lut_=SICAK, zmin=4.0)
    return f_


# ---------------- 4) kazdıkça ----------------
def ordu_plaka():
    return Plaka('ordu', 40, sis=((48, 70, 105), 14.0, 24.0, 0.8), zmin=3.0)


def fon_ordu():
    return zemin_rgb((540, 0), (130, 92, 62), (22, 14, 10))


def s_kazi(t0, t1):
    pl = ordu_plaka(); fon = fon_ordu()
    r = np.random.default_rng(12)
    g = np.zeros((H // 4, W // 4), np.float32)
    for s, a in ((5, 0.62), (13, 0.30), (32, 0.08)):
        g += a * cv2.resize(r.random((s * 2, s)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
    g = (g - g.min()) / (g.max() - g.min())
    esik = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    esik = 0.6 * esik + 0.4 * np.linspace(1.0, 0.0, H, dtype=np.float32)[:, None]
    esik = np.clip(esik * 255, 0, 255).astype(np.uint8)
    zem, za = oku(P, 'cukur')
    zem = ustune(np.full_like(zem, (60, 90, 130)), zem, za)
    toprak = cv2.resize(zem, (W, H), interpolation=cv2.INTER_AREA)
    kr, ka = kurek()

    def f(t, u):
        v = t - t0
        m_ = pl.harita(z=1.55 - 0.45 * sm(0, t1 - t0, v), py=120 - 120 * u)
        img = ustune(fon.copy(), rm(pl.rgb, m_), rm(pl.a, m_))
        k = int(255 * (0.16 + 0.84 * sm(0.0, 1.7, v)))
        ortu = cv2.threshold(esik, k, 255, cv2.THRESH_BINARY)[1]
        kenar = cv2.subtract(cv2.dilate(ortu, np.ones((25, 25), np.uint8)), ortu)
        cv2.copyTo(toprak, ortu, img)
        img = cv2.subtract(img, cv2.merge([cv2.convertScaleAbs(cv2.blur(kenar, (31, 31)), alpha=0.32)] * 3))
        for i, tc in enumerate((0.15, 0.75, 1.35)):
            toz_bulutu(img, t, t0 + tc, 260 + 290 * i, 1250 - 260 * i, 18, 330, 1.0, (95, 140, 185), i + 30, 55)
        if v < 1.6:  # kazan kürek
            sprite(img, kr, ka, 560 + 330 * math.sin(v * 5.2), 1330 - 560 * sm(0, 1.6, v), 0.9, 30 * math.cos(v * 5.2), 1 - sm(1.2, 1.6, v))
        return img, SICAK
    return f


# ---------------- 5) binlerce asker ----------------
def s_ordu(t0, t1):
    pl = ordu_plaka(); fon = fon_ordu()
    say = sayac(t0 + 0.1, t1, 330, 8000, 1.25, 'ASKER', adim=100, buyuk=300, kucuk=140)
    tz = Toz(90, (120, 170, 225), (22, -8), 14, buyuk=0.08, guc=0.45)

    def f(t, u):
        m = pl.harita(z=1.06 + 0.22 * u, py=-60 * u, d=0.22 * u, tx=-0.10 + 0.20 * u)
        img = ustune(fon.copy(), rm(pl.rgb, m), rm(pl.a, m))
        tz.ciz(img, t)
        say(img, t)
        return img, SICAK
    return f


# ---------------- 6) hiçbirinin yüzü aynı değil ----------------
def s_yuzler(t0, t1):
    fon = zemin_rgb((540, 850), (92, 52, 30), (10, 6, 4))
    sp = [kafa_sp(1), kafa_sp(2), kafa_sp(3)]
    yer = [(285, 640), (795, 850), (320, 1150)]

    def f(t, u):
        v = t - t0
        img = fon.copy()
        secili = int(v / 0.5) % 3
        for i, ((c, a), (x, y)) in enumerate(zip(sp, yer)):
            k = sm(i * 0.12, i * 0.12 + 0.3, v)
            x_ = x + (1 - k) * (700 if x > 540 else -700)
            olc = (400 / a.shape[1]) * (1.10 if i == secili else 0.94) * (1 + 0.04 * u)
            if i == secili:
                parlama(img, x_, y, 330, (40, 120, 220), 0.75)
            sprite(img, c, a, x_, y, olc, 0, 1.0)
        return img, SICAK
    return f


# ---------------- 7) atlar ve arabalar ----------------
def s_atlar(t0, t1):
    pl = Plaka('atlar', 56, sis=((52, 76, 112), 16.0, 22.0, 0.75), zmin=4.0)
    fon = zemin_rgb((540, 0), (140, 100, 66), (22, 14, 10))
    tz = Toz(80, (120, 170, 225), (18, -6), 15, buyuk=0.08, guc=0.4)

    def f(t, u):
        m = pl.harita(z=1.30 - 0.26 * sm(0, 0.75, u), px=lerp(-90, 80, sm(0.1, 0.95, u)), py=20, d=0.10 * u, tx=-0.22 + 0.44 * u)
        img = ustune(fon.copy(), rm(pl.rgb, m), rm(pl.a, m))
        tz.ciz(img, t)
        return img, SICAK
    return f


# ---------------- 8) imparator ----------------
def s_imparator(t0, t1):
    rgb_, a = kirp(*oku(P, 'imparator'))
    fon = zemin_rgb((540, 700), (150, 36, 18), (8, 3, 3))
    pl = ordu_plaka()
    m = pl.harita(z=1.15)
    asker = ustune(np.zeros((H, W, 3), np.uint8), rm(pl.rgb, m), rm(pl.a, m))
    alt_ = np.clip((np.arange(H) - 1000) / 450.0, 0, 1)
    alt_ = (np.repeat(alt_[:, None], W, 1) * 190).astype(np.uint8)
    a3 = cv2.merge([alt_, alt_, alt_])
    fon = cv2.add(cv2.multiply(asker, a3, scale=1 / 255), cv2.multiply(fon, 255 - a3, scale=1 / 255))
    tz = Toz(110, (70, 170, 255), (6, -46), 16, buyuk=0.08, guc=0.6)

    def f(t, u):
        v = t - t0
        img = fon.copy()
        srf, c, buf = tuval(W, H)
        for i in range(22):
            th = i / 22 * TAU + v * 0.12
            yol(c, [(540, 660), (540 + 1500 * math.cos(th), 660 + 1500 * math.sin(th)), (540 + 1500 * math.cos(th + 0.10), 660 + 1500 * math.sin(th + 0.10))])
        rgb(c, (255, 180, 70), 0.09); c.fill()
        c.arc(540, 640, 300, 0, TAU); rgb(c, (255, 200, 90), 0.55); c.set_line_width(8); c.stroke()
        srf.flush()
        koy_katman(img, buf)
        olc = (840 / a.shape[1]) * (0.96 + 0.10 * u)
        sprite(img, rgb_, a, 540, 960 - 26 * u, olc)
        tz.ciz(img, t)
        return img, ICERI
    return f


# ---------------- 9) hâlâ açılmadı ----------------
def tepe_sahne(t0, t1, karanlik=False):
    gk = dict(ufuk_r=(90, 160, 245), orta_r=(130, 110, 170), ust_r=(90, 52, 44), bulut_koyu=(90, 80, 120), bulut_acik=(150, 185, 250), yogun=0.45, hiz=1.6, gunes=(150, 0.09, (100, 190, 255), 0.8))
    if karanlik:
        gk = dict(ufuk_r=(70, 70, 120), orta_r=(70, 44, 40), ust_r=(30, 14, 10), bulut_koyu=(36, 26, 30), bulut_acik=(90, 80, 110), yogun=0.5, hiz=1.6, yildiz=260)
    return dis('tepe', ((0, -8.0, 4.2), (0, 30, 5.2), 42), gk,
               lambda t, u: dict(z=1.03 + 0.20 * u, py=30 - 60 * u, d=0.16 * u), t0, sis=((120, 125, 165), 55.0, 110.0, 0.8), lut_=GECE if karanlik else SICAK, zmin=8.0)


def s_tepe(t0, t1):
    f_ = tepe_sahne(t0, t1)
    damga = yazi([('HÂLÂ KAPALI!', ANTON, 150, KIRMIZI, 10)])
    srf, c, buf = tuval(900, 300)
    yol(c, [(30, 40), (870, 40), (870, 260), (30, 260)]); rgb(c, (235, 60, 40)); c.set_line_width(16); c.stroke(); srf.flush()
    cerceve = buf.copy()
    vur = kt('açılmadı.')

    def f(t, u):
        img, l = f_(t, u)
        if t >= vur:
            k = sm(vur, vur + 0.16, t)
            koy_katman(img, cerceve, 90, 330) if k >= 1 else None
            koy(img, damga, 540, 480, 1.8 - 0.8 * k, k)
            sx, sy = sarsinti(t, vur + 0.14, 22)
            if sx or sy:
                img = cv2.warpAffine(img, np.float32([[1.02, 0, sx - 11], [0, 1.02, sy - 19]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, l
    return f


# ---------------- 10) cıva nehirleri ----------------
def s_civa(t0, t1):
    fon = zemin_rgb((540, 900), (40, 32, 26), (5, 4, 6))
    r = np.random.default_rng(8)
    for i in range(300):
        x, y = int(r.uniform(0, W)), int(r.uniform(0, 560)); g = r.uniform(80, 230)
        cv2.circle(fon, (x, y), int(1 + (r.random() > 0.9)), (g * 0.6, g * 0.85, g), -1, cv2.LINE_AA)
    NEHIR = [[(-60, 760), (220, 700), (330, 930), (560, 900), (760, 1090), (1160, 1010)],
             [(540, 520), (660, 720), (520, 900), (600, 1090), (380, 1260), (420, 1560), (260, 2000)],
             [(1140, 640), (860, 720), (800, 940), (600, 1010)],
             [(-60, 1350), (220, 1220), (380, 1260)],
             [(600, 1090), (820, 1300), (1140, 1400)]]

    def egri(pts):
        out = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            for k in range(14):
                u = k / 14
                out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in (0, 1)))
        out.append(pts[-1])
        return out
    EGRI = [egri(n) for n in NEHIR]
    SARAY = [(170, 1050, 1.0), (860, 830, 0.85), (820, 1540, 1.15), (210, 1500, 0.8), (300, 620, 0.7)]

    def saray(c, x, y, k):
        yol(c, [(x - 90 * k, y + 70 * k), (x + 90 * k, y + 70 * k), (x + 90 * k, y + 52 * k), (x - 90 * k, y + 52 * k)]); rgb(c, (96, 66, 30)); c.fill()
        for kat, (gen, yuk) in enumerate(((110, 0), (78, -62))):
            yy = y + yuk * k
            for dx in (-0.55, -0.18, 0.18, 0.55):
                c.rectangle(x + dx * gen * k - 6 * k, yy, 12 * k, 52 * k); rgb(c, (150, 44, 26)); c.fill()
            c.move_to(x - gen * k - 22 * k, yy + 4 * k)
            c.curve_to(x - gen * 0.6 * k, yy - 6 * k, x - gen * 0.4 * k, yy - 34 * k, x, yy - 38 * k)
            c.curve_to(x + gen * 0.4 * k, yy - 34 * k, x + gen * 0.6 * k, yy - 6 * k, x + gen * k + 22 * k, yy + 4 * k)
            c.close_path()
            gecis(c, x, yy - 38 * k, x, yy + 4 * k, [(0, (255, 214, 120)), (1, (150, 100, 40))]); c.fill()

    def f(t, u):
        v = t - t0
        img = fon.copy()
        srf, c, buf = tuval(W, H)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        ilerle = sm(0.0, 1.9, v)
        for kal, renk, al in ((74, (4, 3, 4), 0.9), (58, (80, 88, 100), 1), (42, (150, 160, 176), 1), (18, (214, 222, 236), 1)):
            for pts in EGRI:
                n = max(int(len(pts) * ilerle), 2)
                yol(c, pts[:n], kapali=False); rgb(c, renk, al); c.set_line_width(kal); c.stroke()
        for j, pts in enumerate(EGRI):
            n = max(int(len(pts) * ilerle), 2)
            yol(c, pts[:n], kapali=False)
            c.set_dash([26, 70, 10, 120], -t * 190 - j * 60); rgb(c, (255, 255, 255), 0.95); c.set_line_width(9); c.stroke()
            c.set_dash([])
        for x, y, k in SARAY:
            saray(c, x, y, k)
        srf.flush()
        koy_katman(img, buf)
        parlama(img, 540, 900, 700, (70, 60, 50), 0.35 + 0.08 * math.sin(t * 5))
        z = 1.20 - 0.16 * u
        img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, GECE
    return f


# ---------------- 11) sence içinde ne var ----------------
def s_son(t0, t1):
    f_ = tepe_sahne(t0, t1, karanlik=True)
    soru = yazi([('?', ANTON, 520, ALTIN, 16)])

    def f(t, u):
        img, l = f_(t, u)
        k = sm(t0, t0 + 0.25, t)
        parlama(img, 540, 800, 420, (30, 110, 210), 0.6 + 0.2 * math.sin(t * 6))
        koy(img, soru, 540, 800 + 16 * math.sin(t * 2.6), 1.5 - 0.5 * k + 0.04 * u, k)
        return img, l
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_kil), ('03', T3, s_tarla), ('04', T4, s_kazi), ('05', T5, s_ordu), ('06', T6, s_yuzler),
         ('07', T7, s_atlar), ('08', T8, s_imparator), ('09', T9, s_tepe), ('10', T10, s_civa), ('11', T11, s_son)]

YAZILAR = [
    etiket(0.0, T2 - 0.05, [('TOPRAKTAN', ANTON, 160, BEYAZ, 11), ('NE ÇIKTI?', ANTON, 200, SARI, 13)], 320),
    etiket(kt('kildendi.'), T3 - 0.05, [('KİLDEN!', ANTON, 220, SARI, 13)], 300),
    etiket(T3 + 0.05, T4 - 0.05, [('1974', ANTON, 240, ALTIN, 12), ('ÇİN', ANTON, 130, BEYAZ, 9)], 340),
    etiket(kt('inanamadı!'), T5 - 0.05, [('GÖZLERİNE', ANTON, 150, BEYAZ, 10), ('İNANAMADI!', ANTON, 160, SARI, 11)], 320),
    etiket(T6 + 0.02, T7 - 0.05, [('HEPSİ FARKLI!', ANTON, 150, SARI, 11)], 280),
    etiket(kt('atlar') - 0.05, kt('arabaları') - 0.05, [('ATLAR', ANTON, 180, ALTIN, 11)], 330),
    etiket(kt('arabaları') - 0.05, T8 - 0.05, [('SAVAŞ', ANTON, 160, BEYAZ, 10), ('ARABALARI', ANTON, 160, ALTIN, 10)], 330),
    etiket(kt('imparatoru'), T9 - 0.05, [('İMPARATOR', ANTON, 160, ALTIN, 11), ('QIN SHI HUANG', ANTON, 90, BEYAZ, 8)], 250),
    etiket(kt('cıvadan') - 0.05, T11 - 0.05, [('CIVA', ANTON, 180, BEYAZ, 11), ('NEHİRLERİ?', ANTON, 150, SARI, 10)], 300),
    etiket(T11 + 0.02, IS.sure, [('SENCE İÇİNDE', ANTON, 120, BEYAZ, 10), ('NE VAR?', ANTON, 190, SARI, 12)], 320),
    cagri(kt('var?') + 0.25, IS.sure, y=1215),
    not_(0.0, T2, 'temsili canlandırma', y=1650),
    not_(T10, T11, 'Tarihçi Sima Qian’ın anlatımı · temsili', y=1650),
]

ALT = IS.altyazi([('bin dokuz yüz yetmiş dört,', '1974,')])

SES = dict(vurgular=[[0.22, 'davul'], [1.05, 'davul'], [kt('topraktan') - 0.25, 'buum'], [kt('kildendi.'), 'cin'], [T4, 'davul'], [T5, 'buum'], [T6, 'cin'], [T7, 'davul'],
                     [kt('imparatoru'), 'buum'], [kt('açılmadı.') + 0.14, 'buum'], [T10, 'davul'], [T11, 'buum']],
           ortam=[[0.0, T3, 'ruzgar'], [T3, T4 - T3, 'ruzgar'], [T9, T10 - T9, 'ruzgar'], [T11, IS.sure - T11, 'ruzgar']], dizi='hicaz',
           bolumler=[[0.0, 'gizem'], [T3, 'sakin'], [T4, 'gizem'], [T5, 'yuce'], [T7, 'ritim'], [T9, 'gizem'], [T11, 'yuce']])

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

# 18.12: Likurgos kadehi.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
P = IS.yol
TAU = 2 * math.pi

T2, T3, T4, T5 = IS.t('Boya'), IS.t('Önden'), IS.t('Üstelik'), IS.t('Üzerinde,')
T6, T7, T8 = IS.t('Bu', 1), IS.t('Bugün'), IS.t('Bilim')
T9, T10, T11 = IS.t('Sırrı,'), IS.t('Her'), IS.t('Romalılar')


def kt(k, n=0):
    return IS.t(k, n, pay=0.0)


def izdusum(p, pos, hedef, lens):
    """dünya noktası -> plaka pikseli"""
    pos = np.array(pos, float); f = np.array(hedef, float) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.array(p, float) - pos; fp = lens / 36 * PH
    return PW / 2 + fp * d.dot(r) / d.dot(f), PH / 2 - fp * d.dot(u) / d.dot(f)


def zemin_rgb(merkez, ic, dis_, w=W, h=H):
    srf, c, buf = tuval(w, h)
    g = cairo.RadialGradient(merkez[0], merkez[1], 40, merkez[0], merkez[1], h * 0.66)
    g.add_color_stop_rgb(0, ic[0] / 255, ic[1] / 255, ic[2] / 255); g.add_color_stop_rgb(1, dis_[0] / 255, dis_[1] / 255, dis_[2] / 255)
    c.set_source(g); c.paint(); srf.flush()
    return buf[..., :3].copy()


# kadeh: iki plaka aynı kameradan, aynı biçim
_y, _ya = oku(P, 'kadeh_y')
_k, _ka = oku(P, 'kadeh_k')
_ys, _xs = np.nonzero(_ya > 8)
_kes = (slice(max(_ys.min() - 6, 0), _ys.max() + 7), slice(max(_xs.min() - 6, 0), _xs.max() + 7))
YE, YEa = _y[_kes].copy(), _ya[_kes].copy()
KI, KIa = _k[_kes].copy(), _ka[_kes].copy()
KH, KW = YEa.shape
_yy, _xx = np.mgrid[0:KH, 0:KW].astype(np.float32)
CAPRAZ = (_xx * 0.55 + _yy) / (KW * 0.55 + KH)
del _yy, _xx
# kırmızı kadehin ışık halesi
_h = cv2.resize(KI, (KW // 4, KH // 4))
HALE = cv2.GaussianBlur(cv2.copyMakeBorder(_h, 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), 16)


def karisim(s):
    """s: 0 yeşil -> 1 kırmızı; çapraz süpürme"""
    if s <= 0:
        return YE, YEa
    if s >= 1:
        return KI, KIa
    s_ = s * 1.3 - 0.15
    m = (np.clip((s_ - CAPRAZ) * 9, 0, 1) * 255).astype(np.uint8)
    m3 = cv2.merge([m, m, m])
    img = cv2.add(cv2.multiply(KI, m3, scale=1 / 255), cv2.multiply(YE, 255 - m3, scale=1 / 255))
    cizgi = (np.clip(1 - np.abs(s_ - CAPRAZ) * 16, 0, 1) * 200).astype(np.uint8)
    cizgi = cv2.multiply(cizgi, KIa, scale=1 / 255)
    img = cv2.add(img, cv2.merge([cv2.convertScaleAbs(cizgi, alpha=0.55), cv2.convertScaleAbs(cizgi, alpha=0.85), cizgi]))
    return img, KIa


def hale_koy(img, cx, cy, olcek, guc):
    if guc <= 0.01:
        return
    h, w = HALE.shape[:2]
    o = olcek * 4
    M = np.float32([[o, 0, cx - w * o / 2], [0, o, cy - h * o / 2]])
    g = cv2.warpAffine(HALE, M, (W, H))
    cv2.add(img, cv2.convertScaleAbs(g, alpha=guc), img)


def kadeh_koy(img, s, cx, cy, olcek, aci=0.0, hale_guc=0.9):
    rgb_, a = karisim(s)
    hale_koy(img, cx, cy, olcek, hale_guc * sm(0.3, 1.0, s))
    sprite(img, rgb_, a, cx, cy, olcek, aci)


FON_Y = zemin_rgb((540, 940), (48, 62, 52), (6, 8, 8))
FON_K = zemin_rgb((540, 940), (96, 24, 14), (10, 3, 3))


def fon(s):
    return cv2.addWeighted(FON_K, s, FON_Y, 1 - s, 0) if 0 < s < 1 else (FON_K if s >= 1 else FON_Y).copy()


# ---------------- 1) kanca: yeşilden kırmızıya ----------------
def s_kanca(t0, t1):
    don = kt('birden') - 0.05

    def f(t, u):
        s = sm(don, don + 0.75, t)
        img = fon(s)
        olc = (900 / KW) * (1.0 + 0.10 * u)
        giris = 1 + 0.16 * (1 - sm(0, 0.45, t))
        cy = 1010
        # masadaki yansıma
        kadeh_koy(img, s, 540, cy, olc * giris, 2.2 * math.sin(t * 1.7) * (1 - s * 0.5))
        parlama(img, lerp(220, 860, sm(don, don + 0.8, t)), lerp(520, 1500, sm(don, don + 0.8, t)), 260, (120, 190, 255), 0.9 * math.sin(math.pi * sm(don, don + 0.8, t)))
        kivilcim(img, t, don + 0.55, 540, 900, 80, seed=4)
        sx, sy = sarsinti(t, don + 0.55, 18)
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.03, 0, sx - 16], [0, 1.03, sy - 29]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 2) boya yok, hile yok ----------------
def s_hile(t0, t1):
    v1 = kt('yok,') - 0.05; v2 = kt('yok!') - 0.05

    def damga(metin):
        srf, c, buf = tuval(720, 230)
        yol(c, [(16, 24), (704, 24), (704, 206), (16, 206)]); rgb(c, (20, 4, 4), 0.62); c.fill_preserve(); rgb(c, (255, 232, 120)); c.set_line_width(12); c.stroke(); srf.flush()
        return buf.copy(), yazi([(metin, ANTON, 140, SARI, 8)])
    D1, D2 = damga('BOYA YOK'), damga('HİLE YOK')

    def f(t, u):
        img = fon(1.0)
        kadeh_koy(img, 1.0, 540, 980, (1180 / KW) * (1.0 + 0.10 * u), 0, 0.6)
        for tv, (cer, yz_), y, aci in ((v1, D1, 640, -5), (v2, D2, 1250, 4)):
            if t >= tv:
                k = sm(tv, tv + 0.16, t)
                olc = 1.8 - 0.8 * k
                M = cv2.getRotationMatrix2D((360, 115), -aci, olc)
                M[0, 2] += 540 - 360; M[1, 2] += y - 115
                lay = cv2.warpAffine(cer, M, (W, H))
                lay = cv2.convertScaleAbs(lay, alpha=k)
                koy_katman(img, lay)
                koy(img, yz_, 540, y, olc, k)
        sx, sy = 0, 0
        for tv in (v1, v2):
            a, b = sarsinti(t, tv + 0.14, 16); sx += a; sy += b
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.03, 0, sx - 16], [0, 1.03, sy - 29]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 3) önden yeşil, arkadan kırmızı ----------------
def fener(aci_):
    srf, c, buf = tuval(300, 300)
    hale(c, 150, 150, 148, (255, 226, 150), 0.9)
    c.arc(150, 150, 52, 0, TAU); rgb(c, (255, 246, 214)); c.fill()
    for i in range(10):
        a = i / 10 * TAU + aci_
        c.move_to(150 + 70 * math.cos(a), 150 + 70 * math.sin(a)); c.line_to(150 + 102 * math.cos(a), 150 + 102 * math.sin(a))
    rgb(c, (255, 220, 120)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    srf.flush()
    return buf.copy()


def s_yon(t0, t1):
    arka = kt('arkadan') - 0.1
    L = fener(0.0)
    y1 = yazi([('IŞIK ÖNDE', ANTON, 100, BEYAZ, 8)]); y2 = yazi([('YEMYEŞİL', ANTON, 170, (130, 240, 90, 255), 11)])
    y3 = yazi([('IŞIK ARKADA', ANTON, 100, BEYAZ, 8)]); y4 = yazi([('KIPKIRMIZI', ANTON, 170, KIRMIZI, 11)])

    def f(t, u):
        s = sm(arka, arka + 0.4, t)
        img = fon(s)
        k = sm(arka - 0.2, arka + 0.5, t)
        # ışık kadehin önünden arkasına döner
        lx = 540 + 390 * math.sin(math.pi * k) + 330 * (1 - k)
        ly = lerp(1350, 800, k)
        if k >= 0.5:
            parlama(img, lerp(lx, 540, k), ly, 620, (40, 110, 230), 0.8 * s)
            koy_katman(img, L, int(lerp(lx, 540, k)) - 150, int(ly) - 150)
        kadeh_koy(img, s, 540, 980, (800 / KW) * (1 + 0.06 * u), 0, 0.8)
        if k < 0.5:
            koy_katman(img, L, int(lx) - 150, int(ly) - 150)
            parlama(img, lx - 150, ly - 160, 300, (150, 200, 255), 0.45)
        if t < arka:
            a = sm(t0 + 0.05, t0 + 0.3, t)
            koy(img, y1, 540, 220, 1, a); koy(img, y2, 540, 380, 1.4 - 0.4 * a, a)
        else:
            a = sm(arka, arka + 0.25, t)
            koy(img, y3, 540, 220, 1, a); koy(img, y4, 540, 380, 1.4 - 0.4 * a, a)
        return img, ICERI
    return f


# ---------------- 4) 1600 yaşında ----------------
def plaka_sahne(ad, kam, gk_sis, hareket, lut_, zmin, kadeh_yer=None, kadeh_boy=1.0, s=1.0, odak=40, fon_=None):
    pl = Plaka(ad, odak, sis=gk_sis, zmin=zmin)
    pos, hedef, lens = kam
    KOY = None
    if kadeh_yer is not None:
        x, y = izdusum(kadeh_yer, pos, hedef, lens)
        x2, y2 = izdusum((kadeh_yer[0], kadeh_yer[1], kadeh_yer[2] + kadeh_boy), pos, hedef, lens)
        KOY = (x, y, abs(y - y2))
    base = pl.rgb.copy()
    if KOY:
        x, y, hp = KOY
        olc = hp / KH
        rgb_, a = karisim(s)
        golge = np.zeros(pl.a.shape, np.uint8)
        cv2.ellipse(golge, (int(x), int(y)), (int(KW * olc * 0.40), int(KW * olc * 0.09)), 0, 0, 360, 200, -1, cv2.LINE_AA)
        golge = cv2.GaussianBlur(golge, (0, 0), 6)
        base = cv2.subtract(base, cv2.merge([cv2.convertScaleAbs(golge, alpha=0.45)] * 3))
        sprite(base, rgb_, a, x, y - KH * olc / 2 + 4, olc)
        ortu = np.zeros_like(base)
        sprite(ortu, cv2.merge([a, a, a]), a, x, y - KH * olc / 2 + 4, olc)
        pl.a = cv2.max(pl.a, ortu[..., 0])
        # kadeh kendi derinliğinde kaysın (arkadaki duvarın değil)
        mk = np.zeros(pl.inv.shape, np.float32)
        kx, ky = pl.inv.shape[1] / PW, pl.inv.shape[0] / PH
        cv2.rectangle(mk, (int((x - KW * olc / 2) * kx), int((y - KH * olc) * ky)), (int((x + KW * olc / 2) * kx), int(y * ky)), 1.0, -1)
        mk = cv2.GaussianBlur(mk, (0, 0), 8)
        yakinlik = 1.0 / float(np.linalg.norm(np.array(kadeh_yer, float) - np.array(pos, float)))
        pl.inv = pl.inv * (1 - mk) + yakinlik * mk
    pl.rgb = base
    return pl, hareket


def s_yas(t0, t1):
    pl, _ = plaka_sahne('roma', ((0, -4.6, 2.45), (0, 4.0, 1.95), 42), ((160, 150, 190), 18.0, 34.0, 0.55), None, SICAK, 3.0,
                        kadeh_yer=(0, 2.2, 1.245), kadeh_boy=0.95, s=1.0, odak=6.8)
    say = sayac(t0 + 0.1, t1, 330, 1600, 0.85, 'YAŞINDA', adim=20, buyuk=300, kucuk=130)
    gokk = zemin_rgb((540, 500), (255, 190, 120), (90, 70, 130))
    tz = Toz(70, (130, 200, 255), (10, -12), 21, buyuk=0.08, guc=0.5)

    def f(t, u):
        m = pl.harita(z=1.04 + 0.20 * u, py=40 * u, d=0.14 * u, tx=-0.14 + 0.22 * u)
        img = ustune(gokk.copy(), rm(pl.rgb, m), rm(pl.a, m))
        tz.ciz(img, t)
        say(img, t)
        return img, SICAK
    return f


# ---------------- 5) kral ve asmalar (yakın çekim) ----------------
def s_yakin(t0, t1):
    asma = kt('asma') - 0.1; kral = kt('Kral') - 0.1

    def f(t, u):
        img = FON_K.copy()
        # aşağıdan yukarı tarama, sonra figüre yaklaş
        a = sm(t0, kral, t); b = sm(kral, kral + 0.7, t)
        olc = (1900 / KW) * (1 + 0.04 * u) * lerp(1.0, 1.12, b)
        px = lerp(0.30, 0.55, a); py = lerp(0.78, 0.60, a)
        px = lerp(px, 0.50, b); py = lerp(py, 0.43, b)
        M = np.float32([[olc, 0, 540 - KW * px * olc], [0, olc, 900 - KH * py * olc]])
        c = cv2.warpAffine(KI, M, (W, H), flags=cv2.INTER_CUBIC); m = cv2.warpAffine(KIa, M, (W, H))
        img = ustune(img, c, m)
        parlama(img, lerp(100, 1000, (t * 0.45) % 1.0), 620, 300, (60, 120, 220), 0.30)
        return img, ICERI
    return f


# ---------------- 6) tek örnek ----------------
def salon_plaka():
    return plaka_sahne('salon', ((0, -4.8, 2.55), (0, 1.6, 1.62), 48), None, None, ICERI, 2.0,
                       kadeh_yer=(0, 1.6, 1.235), kadeh_boy=1.15, s=1.0, odak=6.4)[0]


def s_tek(t0, t1):
    pl = salon_plaka()
    say1 = yazi([('SAĞLAM KALAN', ANTON, 110, BEYAZ, 9)]); say2 = yazi([('TEK ÖRNEK!', ANTON, 180, SARI, 12)])
    vur = kt('tek') - 0.05
    tz = Toz(60, (150, 190, 255), (6, -8), 22, buyuk=0.08, guc=0.35)

    def f(t, u):
        m = pl.harita(z=1.0 + 0.30 * sm(0, 1, u), py=-60 * u, d=0.12 * u)
        img = ustune(np.zeros((H, W, 3), np.uint8), rm(pl.rgb, m), rm(pl.a, m))
        parlama(img, 540, 900, 420, (30, 60, 170), 0.35 + 0.08 * math.sin(t * 4))
        tz.ciz(img, t)
        if t >= vur:
            k = sm(vur, vur + 0.18, t)
            koy(img, say1, 540, 260, 1, k); koy(img, say2, 540, 430, 1.6 - 0.6 * k, k)
        return img, ICERI
    return f


# ---------------- 7) Londra ----------------
def s_londra(t0, t1):
    f_ = dis('muze', ((0, -7.0, 1.3), (0, 12.0, 4.1), 44),
             dict(ufuk_r=(235, 215, 200), orta_r=(215, 180, 150), ust_r=(160, 112, 80), bulut_koyu=(170, 165, 170), bulut_acik=(240, 240, 245), yogun=0.55, hiz=2.2),
             lambda t, u: dict(z=1.02 + 0.14 * u, py=40 - 60 * u, d=0.18 * u, tx=-0.14 + 0.28 * u), t0, sis=((200, 190, 185), 30.0, 60.0, 0.5), lut_=SICAK, zmin=5.0)
    return f_


# ---------------- 8) 1990 ----------------
def s_lab(t0, t1):
    pl, _ = plaka_sahne('lab', ((0.0, -4.0, 3.0), (0.05, 1.6, 1.95), 52), None, None, ICERI, 2.0,
                        kadeh_yer=(-0.55, 0.55, 0.97), kadeh_boy=0.66, s=1.0, odak=5.8)
    dam = yazi([('1990', ANTON, 300, MAVI, 14)])
    vur = kt('bin') - 0.1
    tz = Toz(50, (255, 220, 160), (4, -6), 23, buyuk=0.08, guc=0.35)

    def f(t, u):
        m = pl.harita(z=1.02 + 0.24 * u, px=-30 * u, py=-40 * u, d=0.16 * u, tx=-0.10 + 0.18 * u)
        img = ustune(np.zeros((H, W, 3), np.uint8), rm(pl.rgb, m), rm(pl.a, m))
        tz.ciz(img, t)
        if t >= vur:
            k = sm(vur, vur + 0.18, t)
            koy(img, dam, 540, 360, 1.6 - 0.6 * k, k)
        return img, ICERI
    return f


# ---------------- 9) altın ve gümüş parçacıkları ----------------
def parca_sprite(renk_acik, renk_koyu):
    srf, c, buf = tuval(200, 200)
    hale(c, 100, 100, 99, renk_acik, 0.75)
    g = cairo.RadialGradient(78, 74, 6, 100, 100, 58)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(0.35, *(v / 255 for v in renk_acik)); g.add_color_stop_rgb(1, *(v / 255 for v in renk_koyu))
    c.arc(100, 100, 56, 0, TAU); c.set_source(g); c.fill()
    srf.flush()
    return buf[..., :3].copy(), buf[..., 3].copy()


ALTIN_P = parca_sprite((255, 214, 90), (150, 92, 12))
GUMUS_P = parca_sprite((226, 236, 250), (96, 108, 132))


def s_parca(t0, t1):
    r = np.random.default_rng(31)
    P_ = []
    for i in range(70):
        P_.append((r.uniform(-60, W + 60), r.uniform(380, 1560), r.uniform(0.28, 0.75) * (1.6 if i % 9 == 0 else 1), i % 3 == 0, r.uniform(0, TAU), r.uniform(8, 30)))
    zm = zemin_rgb((540, 900), (150, 40, 18), (26, 5, 5))
    altin_t = kt('altın') - 0.1; gumus_t = kt('gümüş') - 0.05
    y1 = yazi([('ALTIN', ANTON, 180, ALTIN, 12)]); y2 = yazi([('+ GÜMÜŞ', ANTON, 180, (220, 232, 250, 255), 12)])
    bas_ = 0.55

    def f(t, u):
        v = t - t0
        img = fon(1.0)
        if v < bas_:  # camın içine dalış
            k = sm(0, bas_, v)
            kadeh_koy(img, 1.0, 540, lerp(980, 1100, k), (800 / KW) * (1 + 7.0 * k * k), 0, 0.8)
        k2 = sm(bas_ - 0.2, bas_ + 0.1, v)
        if k2 > 0:
            alt_ = zm.copy()
            z = 1.0 + 0.35 * u
            for x, y, b, gumus, faz, gen in P_:
                xx = 540 + (x - 540) * z + gen * math.sin(t * 1.4 + faz); yy = 900 + (y - 900) * z + gen * math.cos(t * 1.1 + faz)
                rgb_, a = GUMUS_P if gumus else ALTIN_P
                sprite(alt_, rgb_, a, xx, yy, b * z)
            img = cv2.addWeighted(alt_, k2, img, 1 - k2, 0) if k2 < 1 else alt_
        if t >= altin_t:
            k = sm(altin_t, altin_t + 0.18, t); koy(img, y1, 540, 240, 1.5 - 0.5 * k, k)
        if t >= gumus_t:
            k = sm(gumus_t, gumus_t + 0.18, t); koy(img, y2, 540, 440, 1.5 - 0.5 * k, k)
        return img, ICERI
    return f


# ---------------- 10) tuz tanesinden bin kat küçük ----------------
def s_tuz(t0, t1):
    pl = Plaka('tuz', 7.6, sis=((40, 24, 16), 10.0, 20.0, 0.9), zmin=3.0)
    zm = zemin_rgb((540, 700), (48, 32, 24), (8, 5, 5))
    say = yazi([('1.000 KAT', ANTON, 210, SARI, 13)]); say2 = yazi([('DAHA KÜÇÜK!', ANTON, 130, BEYAZ, 9)])
    tuzy = yazi([('tuz tanesi', ANTON, 66, BEYAZ, 6)]); pary = yazi([('parçacık', ANTON, 60, ALTIN, 6)])
    vur = kt('bin') - 0.1

    def f(t, u):
        v = t - t0
        m = pl.harita(z=1.02 + 0.14 * u, d=0.08 * u)
        img = ustune(zm.copy(), rm(pl.rgb, m), rm(pl.a, m))
        a = sm(0.2, 0.5, v)
        if a > 0:
            px, py, R = 830, 1210, 165
            srf, c, buf = tuval(W, H)
            c.arc(px, py, R, 0, TAU); rgb(c, (30, 8, 6), 0.92 * a); c.fill_preserve(); rgb(c, (255, 222, 90), a); c.set_line_width(11); c.stroke()
            c.move_to(px + R * 0.70, py + R * 0.70); c.line_to(px + R * 1.22, py + R * 1.22); c.set_line_width(30); c.set_line_cap(cairo.LINE_CAP_ROUND); rgb(c, (255, 222, 90), a); c.stroke()
            c.set_dash([14, 16], -t * 40); c.move_to(520, 1000); c.line_to(px - R * 0.75, py - R * 0.66); c.set_line_width(5); rgb(c, (255, 240, 190), a); c.stroke(); c.set_dash([])
            c.arc(520, 1000, 7, 0, TAU); rgb(c, (255, 214, 90), a); c.fill()
            srf.flush()
            koy_katman(img, buf)
            sprite(img, ALTIN_P[0], ALTIN_P[1], px + 5 * math.sin(t * 5), py + 4 * math.cos(t * 4), 0.55 * a + 0.12 * math.sin(t * 3))
            koy(img, pary, px, py + 95, 1, a)
            koy(img, tuzy, 330, 640, 1, a)
        if t >= vur:
            k = sm(vur, vur + 0.18, t)
            koy(img, say, 540, 250, 1.6 - 0.6 * k, k); koy(img, say2, 540, 430, 1.3 - 0.3 * k, k)
        return img, ICERI
    return f


# ---------------- 11) nasıl yaptılar ----------------
def s_son(t0, t1):
    pl = Plaka('ocak', 7.4, sis=((20, 34, 60), 10.0, 16.0, 0.6), zmin=3.0)
    tz = Toz(80, (50, 150, 255), (8, -60), 24, buyuk=0.10, guc=0.8)
    soru = yazi([('NASIL', ANTON, 230, SARI, 14), ('YAPTILAR?', ANTON, 180, BEYAZ, 12)])
    cta = kt('Yorumlara') - 0.1

    def f(t, u):
        v = t - t0
        m = pl.harita(z=1.04 + 0.16 * u, px=lerp(30, -20, u), d=0.12 * u, tx=-0.10 + 0.18 * u)
        img = ustune(np.zeros((H, W, 3), np.uint8), rm(pl.rgb, m), rm(pl.a, m))
        parlama(img, 640, 1020, 420, (20, 90, 200), 0.30 + 0.12 * math.sin(t * 11) * math.sin(t * 7))
        tz.ciz(img, t)
        k = sm(0.3, 0.55, v)
        koy(img, soru, 540, 380, 1.4 - 0.4 * k, k)
        k2 = sm(t1 - 1.0, t1 - 0.25, t)
        if k2 > 0:  # başa sar: yeşil kadeh
            ilk = fon(0.0)
            kadeh_koy(ilk, 0.0, 540, 1010, (900 / KW) * 1.16, 0.0)
            img = cv2.addWeighted(ilk, k2, img, 1 - k2, 0)
        return img, SICAK
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_hile), ('03', T3, s_yon), ('04', T4, s_yas), ('05', T5, s_yakin), ('06', T6, s_tek),
         ('07', T7, s_londra), ('08', T8, s_lab), ('09', T9, s_parca), ('10', T10, s_tuz), ('11', T11, s_son)]

YAZILAR = [
    etiket(0.0, T2 - 0.05, [('YEŞİL Mİ,', ANTON, 180, (130, 240, 90, 255), 12), ('KIRMIZI MI?', ANTON, 180, KIRMIZI, 12)], 310),
    etiket(kt('Kral') - 0.1, T6 - 0.05, [('KRAL LİKURGOS', ANTON, 140, ALTIN, 10)], 270),
    etiket(T7 + 0.05, T8 - 0.05, [('LONDRA', ANTON, 220, SARI, 13), ('BRITISH MUSEUM', ANTON, 100, BEYAZ, 8)], 330),
    cagri(kt('Yorumlara'), IS.sure, y=1215),
    not_(0.0, T2, 'temsili canlandırma', y=1650),
]

ALT = IS.altyazi([('bin altı yüz yaşında.', '1600 yaşında.'), ('bin dokuz yüz doksanda', "1990'da"), ('bin kat', '1.000 kat')])

SES = dict(vurgular=[[kt('birden') - 0.05, 'buum'], [kt('birden') + 0.5, 'cin'], [kt('yok,') + 0.09, 'davul'], [kt('yok!') + 0.09, 'davul'], [T3, 'davul'], [kt('arkadan') - 0.1, 'buum'],
                     [T4, 'davul'], [kt('tek') - 0.05, 'buum'], [kt('bin', 1) - 0.1, 'cin'], [T9, 'davul'], [kt('altın') - 0.1, 'cin'], [kt('bin', 2) - 0.1, 'buum'], [T11, 'davul']],
           ortam=[[T11, IS.sure - T11, 'ruzgar']], dizi='hicaz',
           bolumler=[[0.0, 'gizem'], [T4, 'yuce'], [T7, 'sakin'], [T8, 'gizem'], [T9, 'yuce'], [T11, 'ritim']])

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

# 19.12: Pompeii ekmeği.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
P = IS.yol
TAU = 2 * math.pi

T2, T3, T4, T5 = IS.t('Bu'), IS.t('O'), IS.t('Yıl'), IS.t('Ekmekler')
T6, T7, T8 = IS.t('Tek'), IS.t('Kolay'), IS.t('Komşu')
T9, T10, T11 = IS.t('Üstelik'), IS.t('Uzmanlar'), IS.t('Sence')


def kt(k, n=0):
    return IS.t(k, n, pay=0.0)


FIRIN_KAM = ((0.0, -4.3, 2.45), (0.0, 2.0, 1.45), 46)


def izdusum(p, kam=FIRIN_KAM):
    """dünya noktası -> (plaka x, plaka y, derinlik, odak pikseli)"""
    pos, hedef, lens = kam
    pos = np.array(pos, float); f = np.array(hedef, float) - pos; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
    d = np.array(p, float) - pos; fp = lens / 36 * PH
    z = d.dot(f)
    return PW / 2 + fp * d.dot(r) / z, PH / 2 - fp * d.dot(u) / z, z, fp


def zemin_rgb(merkez, ic, dis_, w=W, h=H):
    srf, c, buf = tuval(w, h)
    g = cairo.RadialGradient(merkez[0], merkez[1], 40, merkez[0], merkez[1], h * 0.66)
    g.add_color_stop_rgb(0, ic[0] / 255, ic[1] / 255, ic[2] / 255); g.add_color_stop_rgb(1, dis_[0] / 255, dis_[1] / 255, dis_[2] / 255)
    c.set_source(g); c.paint(); srf.flush()
    return buf[..., :3].copy()


TAZE, TAZEa = kirp(*oku(P, 'ekmek_t'))
KOMUR, KOMURa = kirp(*oku(P, 'ekmek_k'))
UST, USTa = kirp(*oku(P, 'ekmek_u'))


def buhar(img, t, cx, cy, gen, guc=0.55, seed=3):
    """yükselen buhar (çeyrek boyutta)"""
    r = np.random.default_rng(seed)
    k = np.zeros((H // 4, W // 4), np.uint8)
    for i in range(9):
        faz = r.random(); x0 = r.uniform(-0.5, 0.5) * gen; v = r.uniform(0.22, 0.40)
        u = (t * v + faz) % 1.0
        x = cx + x0 + 40 * math.sin(u * 7 + i) * u; y = cy - u * 420
        a = int(150 * math.sin(math.pi * u))
        cv2.ellipse(k, (int(x / 4), int(y / 4)), (int((18 + 50 * u) / 4), int((34 + 80 * u) / 4)), 20 * math.sin(i), 0, 360, a, -1, cv2.LINE_AA)
    k = cv2.resize(cv2.GaussianBlur(k, (0, 0), 5), (W, H))
    k3 = cv2.merge([cv2.convertScaleAbs(k, alpha=guc * 0.9), cv2.convertScaleAbs(k, alpha=guc * 0.95), cv2.convertScaleAbs(k, alpha=guc)])
    cv2.add(img, k3, img)


def kurek_tahta(c, merkez_d, yaricap=0.46):
    """3 boyutlu fırın küreği: tahta ağız + sap (kameraya doğru)"""
    x, y, z = merkez_d
    agiz = [(x - 0.30, y - 0.34, z), (x - 0.44, y - 0.10, z), (x - 0.40, y + 0.28, z), (x - 0.20, y + 0.42, z), (x + 0.20, y + 0.42, z), (x + 0.40, y + 0.28, z), (x + 0.44, y - 0.10, z), (x + 0.30, y - 0.34, z)]
    pr = [izdusum(p)[:2] for p in agiz]
    sap = [(x - 0.055, y - 0.30, z), (x + 0.055, y - 0.30, z), (x + 0.45, y - 2.6, z - 0.35), (x + 0.33, y - 2.6, z - 0.35)]
    ps = [izdusum(p)[:2] for p in sap]
    for pts, renk1, renk2 in ((ps, (176, 122, 66), (118, 76, 36)), (pr, (206, 152, 88), (138, 90, 44))):
        yol(c, [(a, b + 16) for a, b in pts]); rgb(c, (50, 28, 12)); c.fill()
        yol(c, pts)
        ys = [b for _, b in pts]
        gecis(c, 0, min(ys), 0, max(ys) + 1, [(0, renk1), (1, renk2)]); c.fill_preserve()
        rgb(c, (70, 42, 18)); c.set_line_width(5); c.stroke()


# ---------------- 1) kanca: fırına giren ekmek ----------------
def firin_plaka():
    return Plaka('firin', 46, sis=None, zmin=2.0)


def s_kanca(t0, t1):
    pl = firin_plaka()
    koydu = kt('koydu...'); alamadi = kt('daha') - 0.1
    tz = Toz(520, (120, 130, 140), (30, 620), 5, y0=-200, y1=H, buyuk=0.22, guc=0.95)
    kor = Toz(90, (40, 140, 255), (10, -160), 6, buyuk=0.10, guc=0.9)

    def f(t, u):
        base = pl.rgb.copy()
        k = sm(0.15, koydu + 0.15, t)
        p = (lerp(0.02, 0.0, k), lerp(-0.55, 1.75, k), lerp(1.22, 1.20, k))
        olcu = 0.74
        x, y, z, fp = izdusum(p)
        gen = fp * olcu / z
        srf, c, buf = tuval(PW, PH)
        kurek_tahta(c, p)
        srf.flush()
        ky = buf[..., 3]
        a3 = cv2.merge([ky, ky, ky])
        base = cv2.add(buf[..., :3], cv2.multiply(base, 255 - a3, scale=1 / 255))
        olc = gen / TAZE.shape[1]
        sprite(base, TAZE, TAZEa, x, y - gen * 0.17, olc, 0, 1.0)
        m = pl.harita(z=1.04 + 0.30 * sm(0, koydu + 0.3, t) + 0.08 * sm(alamadi, t1, t), py=30, d=0.0)
        img = rm(base, m)
        parlama(img, 540, 800, 520, (20, 90, 220), 0.35 + 0.15 * math.sin(t * 13) * math.sin(t * 8.3))
        kor.ciz(img, t)
        # felaket: kül, sarsıntı, kararma
        a = sm(alamadi - 0.15, alamadi + 0.7, t)
        if a > 0:
            gri = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            img = cv2.addWeighted(gri, 0.75 * a, img, 1 - 0.75 * a, 0)
            img = cv2.convertScaleAbs(img, alpha=1 - 0.38 * a)
            for i in range(3):
                toz_bulutu(img, t, alamadi - 0.1 + i * 0.25, 200 + 340 * i, 300 + 200 * (i % 2), 16, 420, 1.6, (105, 110, 118), 40 + i, 90)
            tz.ciz(img, t)
        sx, sy = sarsinti(t, alamadi, 30)
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.05, 0, sx - 27], [0, 1.05, sy - 48]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 2) iki bin yıllık ekmek ----------------
def s_cikti(t0, t1):
    zm = zemin_rgb((540, 900), (96, 66, 40), (8, 5, 4))
    say = sayac(kt('iki') - 0.05, t1, 340, 2000, 0.75, 'YILLIK EKMEK!', adim=50, buyuk=300, kucuk=120)
    tz = Toz(120, (110, 160, 210), (8, -24), 8, buyuk=0.10, guc=0.55)

    def f(t, u):
        v = t - t0
        img = zm.copy()
        th = v * 0.25
        srf, c, buf = tuval(W, H)
        for i in range(18):
            a = i / 18 * TAU + th
            yol(c, [(540, 1010), (540 + 1500 * math.cos(a), 1010 + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + 0.12), 1010 + 1500 * math.sin(a + 0.12))])
        rgb(c, (255, 200, 110), 0.085 * sm(0.1, 0.6, v)); c.fill(); srf.flush()
        koy_katman(img, buf)
        k = sm(0, 0.55, v)
        parlama(img, 540, 1010, 480, (40, 110, 210), 0.7 * k)
        rgb_ = cv2.convertScaleAbs(KOMUR, alpha=0.2 + 1.25 * k)
        sprite(img, rgb_, KOMURa, 540, 1010 + 10 * math.sin(v * 2.4), (900 / KOMUR.shape[1]) * (0.55 + 0.45 * k + 0.08 * u), 3 * math.sin(v * 1.5))
        toz_bulutu(img, t, t0 + 0.05, 540, 1150, 18, 420, 1.3, (80, 105, 140), 12, 70)
        tz.ciz(img, t)
        say(img, t)
        return img, ICERI
    return f


# ---------------- sokak ve yanardağ ----------------
GOK_SAKIN = dict(ufuk_r=(245, 225, 200), orta_r=(232, 190, 150), ust_r=(190, 120, 70), bulut_koyu=(205, 200, 200), bulut_acik=(250, 250, 255), yogun=0.38, hiz=1.6, gunes=(220, 0.16, (190, 230, 255), 0.7))


def s_sokak(t0, t1):
    f_ = dis('sokak', ((0.0, -6.0, 2.6), (0.0, 12.0, 3.9), 40), GOK_SAKIN,
             lambda t, u: dict(z=1.03 + 0.14 * u, py=20, d=0.20 * u, tx=-0.12 + 0.22 * u), t0, sis=((215, 200, 185), 30.0, 90.0, 0.62), lut_=SICAK, zmin=5.0)
    return f_


def s_vezuv(t0, t1):
    pl = Plaka('sokak', 40, sis=((215, 200, 185), 30.0, 90.0, 0.62), zmin=5.0)
    bl, bla = kirp(*oku(P, 'bulut'))
    vez = kt('Vezüv') - 0.05
    krater = izdusum((0, 118, 32), ((0.0, -6.0, 2.6), (0.0, 12.0, 3.9), 40))[:2]
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]

    def gok(ust, alt_):
        g = np.array(ust, np.float32) * (1 - y * 1.7).clip(0, 1) + np.array(alt_, np.float32) * (y * 1.7).clip(0, 1)
        return np.repeat(g[:, None, :], W, 1).astype(np.uint8)
    mavi = gok((190, 130, 80), (240, 215, 190))
    kara = gok((28, 28, 40), (40, 70, 150))
    kul = Toz(700, (150, 160, 170), (-40, 330), 9, y0=-100, y1=H, buyuk=0.14, guc=0.95)
    r = np.random.default_rng(3)
    # kül yığını: yumuşak tepeler, ışık alan sırt, taneli yüzey
    KH = H + 240
    sirt = cv2.resize(r.random((1, 7)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0] * 170 + cv2.resize(r.random((1, 34)).astype(np.float32), (W, 1), interpolation=cv2.INTER_CUBIC)[0] * 34
    d_ = np.arange(KH, dtype=np.float32)[:, None] - 190 - (sirt - 100)[None, :]
    iri = cv2.resize(r.random((KH // 60, W // 60)).astype(np.float32), (W, KH), interpolation=cv2.INTER_CUBIC)
    orta = cv2.resize(r.random((KH // 14, W // 14)).astype(np.float32), (W, KH), interpolation=cv2.INTER_CUBIC)
    ince = r.random((KH, W)).astype(np.float32)
    ton = 74 * np.exp(-np.clip(d_, 0, None) / 120.0) + 44 + 34 * (iri - 0.5) + 22 * (orta - 0.5) + 26 * (ince - 0.5) - 20 * np.clip(d_ / 800.0, 0, 1)
    kulr = np.clip(np.dstack([ton * 0.93, ton * 0.96, ton * 1.06]), 0, 255).astype(np.uint8)
    kmk = (np.clip(d_ / 9.0 + 0.5, 0, 1) * 255).astype(np.uint8)
    del d_, iri, orta, ince, ton

    def f(t, u):
        a = sm(vez, vez + 1.4, t)
        z = 1.08 + 0.10 * u
        m = pl.harita(z=z, py=20 - 80 * sm(vez - 0.3, vez + 1.2, t), d=0.05 * u)
        # krater plaka pikselinde -> ekran
        k_ = pl.h / H
        kx = (krater[0] - pl.w / 2) / k_ * z + W / 2
        ky = (krater[1] - pl.h / 2 - (20 - 80 * sm(vez - 0.3, vez + 1.2, t)) * k_) / k_ * z + H / 2
        img = cv2.addWeighted(kara, a, mavi, 1 - a, 0)
        if t >= vez:
            b = sm(vez, vez + 2.3, t)
            olc = (0.12 + 1.45 * b ** 0.7) * (W / bl.shape[1])
            h_ = bl.shape[0] * olc
            sprite(img, bl, bla, kx, ky - h_ * 0.47 + 20, olc, 1.2 * math.sin(t * 2))
            parlama(img, kx, ky, 160 + 120 * b, (20, 100, 255), 0.9 + 0.3 * math.sin(t * 17))
        on = rm(pl.rgb, m); al = rm(pl.a, m)
        if a > 0:
            on = cv2.multiply(on, np.full_like(on, 1) * np.array((int(255 - 80 * a), int(255 - 90 * a), int(255 - 50 * a)), np.uint8), scale=1 / 255)
        img = ustune(img, on, al)
        parlama(img, kx, ky, 90, (30, 130, 255), 0.8 * a)
        if a > 0:
            kul.ciz(img, t)
            for i in range(4):
                toz_bulutu(img, t, vez + 0.7 + i * 0.35, 120 + 300 * i, 1450 - 90 * (i % 2), 14, 330, 1.7, (110, 115, 125), 60 + i, 90)
        # küller yükseliyor
        s = sm(kt('küllerin') - 0.1, t1, t)
        if s > 0:
            tepe = int(H - s * 900) - 190      # yığının plakasının ekrandaki üst kenarı
            y0_ = max(tepe, 0); n_ = min(H - y0_, KH - (y0_ - tepe))
            if n_ > 0:
                dil = slice(y0_ - tepe, y0_ - tepe + n_)
                mk3 = cv2.merge([kmk[dil]] * 3)
                img[y0_:y0_ + n_] = cv2.add(cv2.multiply(kulr[dil], mk3, scale=1 / 255), cv2.multiply(img[y0_:y0_ + n_], 255 - mk3, scale=1 / 255))
            kul.ciz(img, t)
        sx, sy = sarsinti(t, vez, 34)
        if not (sx or sy):
            sx, sy = sarsinti(t, vez + 0.7, 18)
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.05, 0, sx - 27], [0, 1.05, sy - 48]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, SICAK
    return f


# ---------------- 5) kömürleşti ----------------
def s_komur(t0, t1):
    zm = zemin_rgb((540, 900), (78, 52, 36), (7, 5, 4))
    h, w = TAZEa.shape
    k_ = cv2.resize(KOMUR, (w, h)); ka_ = cv2.resize(KOMURa, (w, h))
    r = np.random.default_rng(14)
    g = cv2.resize(r.random((14, 20)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    alan_ = 0.6 * xx + 0.4 * (g - g.min()) / (g.max() - g.min())

    def f(t, u):
        v = t - t0
        img = zm.copy()
        s = sm(0.25, 1.45, v) * 1.2 - 0.1
        m = (np.clip((s - alan_) * 12, 0, 1) * 255).astype(np.uint8)
        m3 = cv2.merge([m, m, m])
        sp = cv2.add(cv2.multiply(k_, m3, scale=1 / 255), cv2.multiply(TAZE, 255 - m3, scale=1 / 255))
        al = cv2.add(cv2.multiply(ka_, m, scale=1 / 255), cv2.multiply(TAZEa, 255 - m, scale=1 / 255))
        kor_ = (np.clip(1 - np.abs(s - alan_) * 16, 0, 1) * 255).astype(np.uint8)
        kor_ = cv2.multiply(kor_, al, scale=1 / 255)
        sp = cv2.add(sp, cv2.merge([cv2.convertScaleAbs(kor_, alpha=0.08), cv2.convertScaleAbs(kor_, alpha=0.45), kor_]))
        olc = (940 / w) * (1.0 + 0.10 * u)
        parlama(img, 540, 1000, 500, (20, 80, 200), 0.6 * math.sin(math.pi * min(max(s, 0), 1)))
        sprite(img, sp, al, 540, 980, olc)
        if 0 < s < 1:
            kivilcim(img, t, t0 + 0.35, int(190 + 700 * s), 960, 50, seed=16)
        return img, ICERI
    return f


# ---------------- 6) 81 somun ----------------
def s_somun(t0, t1):
    pl = firin_plaka()
    m0 = pl.harita(z=1.35, py=60)
    zm = cv2.convertScaleAbs(cv2.GaussianBlur(rm(pl.rgb, m0), (0, 0), 7), alpha=0.42)
    kucuk = cv2.resize(KOMUR, (112, int(112 * KOMUR.shape[0] / KOMUR.shape[1])), interpolation=cv2.INTER_AREA)
    kucuk = cv2.convertScaleAbs(kucuk, alpha=1.7, beta=8)
    kucuka = cv2.resize(KOMURa, (kucuk.shape[1], kucuk.shape[0]), interpolation=cv2.INTER_AREA)
    bas_ = kt('tam') - 0.35; son = kt('vardı!')
    yz_ = yazi([('SOMUN!', ANTON, 130, BEYAZ, 9)])
    onb = {}
    r = np.random.default_rng(9)
    acilar = r.uniform(-14, 14, 81)

    def f(t, u):
        img = zm.copy()
        n = int(round(81 * sm(bas_, son, t)))
        for i in range(n):
            sat, sut = divmod(i, 9)
            x = 76 + sut * 116 + (6 if sat % 2 else -6); y = 640 + sat * 98
            sprite(img, kucuk, kucuka, x, y, 1.0, float(acilar[i]))
        if n > 0:
            if n not in onb:
                onb[n] = yazi([(str(n), ANTON, 300, SARI, 14)])
            k = 1.0 if n < 81 else 1.0 + 0.25 * (1 - sm(son, son + 0.25, t))
            koy(img, onb[n], 540, 270, k)
            koy(img, yz_, 540, 500)
        z = 1.0 + 0.06 * u
        img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 7) dilimler ----------------
def dilimle(rgb_, a):
    """üstten görünüşü 8 dilime ayırır"""
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ang = (np.arctan2(yy - h / 2, xx - w / 2) + math.pi) / TAU * 8
    out = []
    for i in range(8):
        # yarıklar 0, 45, 90 ... derecede
        m = ((ang.astype(int) % 8) == i)
        al = np.where(m, a, 0).astype(np.uint8)
        orta = (i + 0.5) / 8 * TAU - math.pi
        out.append((cv2.multiply(rgb_, cv2.merge([(m * 255).astype(np.uint8)] * 3), scale=1 / 255), al, orta))
    return out


def s_dilim(t0, t1):
    zm = zemin_rgb((540, 960), (110, 78, 50), (12, 8, 6))
    U = cv2.convertScaleAbs(UST, alpha=1.35, beta=6)
    U = cv2.multiply(U, cv2.merge([USTa] * 3), scale=1 / 255)
    parcalar = dilimle(U, USTa)
    ac = kt('üstü') - 0.15

    def f(t, u):
        v = t - t0
        img = zm.copy()
        k = sm(ac - t0, ac - t0 + 0.45, v) * (1 - 0.45 * sm(t1 - t0 - 0.6, t1 - t0, v))
        olc = (900 / U.shape[1]) * (1.0 + 0.06 * u)
        aci = v * 6
        for rgb_, al, orta in parcalar:
            a_ = orta - math.radians(aci)
            d = 85 * k
            sprite(img, rgb_, al, 540 + d * math.cos(a_), 960 + d * math.sin(a_), olc, aci)
        if v < ac - t0 + 0.2:  # kesme çizgileri
            srf, c, buf = tuval(W, H)
            for i in range(4):
                g = sm(0.25 + i * 0.22, 0.55 + i * 0.22, v)
                a_ = i / 8 * TAU - math.radians(aci)
                if g > 0:
                    R = 450 * olc / (900 / U.shape[1])
                    c.move_to(540 - R * math.cos(a_), 960 - R * math.sin(a_))
                    c.line_to(540 - R * math.cos(a_) + 2 * R * math.cos(a_) * g, 960 - R * math.sin(a_) + 2 * R * math.sin(a_) * g)
                    rgb(c, (255, 232, 140), 0.95); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            srf.flush()
            koy_katman(img, buf)
        return img, ICERI
    return f


# ---------------- 8-9) damga ----------------
def damgali():
    """üstten görünüşe damga levhası basar"""
    U = cv2.convertScaleAbs(UST, alpha=1.35, beta=6)
    h, w = USTa.shape
    fw, fh = int(w * 0.62), int(w * 0.25)
    fnt = '/usr/share/fonts/truetype/google-fonts/ofl/cinzel/Cinzel[wght].ttf'
    if not os.path.exists(fnt):
        fnt = ANTON
    im = Image.new('L', (fw, fh), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 3, fw - 4, fh - 4], 10, outline=255, width=6)
    yer = []
    for i, satir in enumerate(('CELERIS · Q · GRANI', 'VERI · SER')):
        boy = 74
        f = ImageFont.truetype(fnt, boy)
        try:
            f.set_variation_by_name('Black')
        except Exception:
            pass
        while f.getlength(satir) > fw - 36:
            boy -= 2; f = ImageFont.truetype(fnt, boy)
            try:
                f.set_variation_by_name('Black')
            except Exception:
                pass
        tx = (fw - f.getlength(satir)) / 2; ty = fh * (0.29 + 0.44 * i)
        d.text((tx, ty), satir, font=f, fill=255, anchor='lm')
        if i == 0:
            yer.append(d.textbbox((tx, ty), 'CELER', font=f, anchor='lm'))
    harf = np.array(im)
    x0, y0 = (w - fw) // 2, int(h * 0.56)
    roi = U[y0:y0 + fh, x0:x0 + fw]
    zemin_ = cv2.convertScaleAbs(cv2.GaussianBlur(roi, (0, 0), 6), alpha=1.05, beta=16)
    roi[:] = zemin_
    golge = np.roll(np.roll(harf, 4, 0), 3, 1)
    roi[:] = cv2.subtract(roi, cv2.merge([cv2.convertScaleAbs(golge, alpha=0.6)] * 3))
    g3 = cv2.merge([harf] * 3)
    renk = np.full_like(roi, 0); renk[:] = (120, 185, 232)
    roi[:] = cv2.add(cv2.multiply(renk, g3, scale=1 / 255), cv2.multiply(roi, 255 - g3, scale=1 / 255))
    U = cv2.multiply(U, cv2.merge([USTa] * 3), scale=1 / 255)
    return U, (x0, y0, fw, fh), yer[0]


DAMGALI, KUTU, CELER_KUTU = damgali()


def s_damga(t0, t1):
    zm = zemin_rgb((540, 960), (110, 78, 50), (12, 8, 6))
    dam = kt('damga') - 0.05
    y1 = yazi([('DAMGA!', ANTON, 240, SARI, 13)])
    y2 = yazi([('HERCULANEUM', ANTON, 90, BEYAZ, 8)])
    h, w = USTa.shape
    x0, y0, fw, fh = KUTU
    mx, my = x0 + fw / 2, y0 + fh / 2

    def f(t, u):
        v = t - t0
        img = zm.copy()
        k = sm(dam - 0.35, dam + 0.5, t)
        olc = lerp(820 / w, 1180 / w, k) * (1 + 0.04 * u)
        cx = 540 + (w / 2 - mx) * olc * k; cy = 990 + (h / 2 - my) * olc * k
        sprite(img, DAMGALI, USTa, cx, cy, olc)
        if t >= dam:
            a = sm(dam, dam + 0.2, t)
            px = cx + (mx - w / 2) * olc; py = cy + (my - h / 2) * olc
            parlama(img, px, py, fw * olc * 0.6, (60, 150, 230), 0.35 + 0.2 * math.sin(t * 7))
            koy(img, y1, 540, 270, 1.6 - 0.6 * a, a)
        a = sm(t0 + 0.2, t0 + 0.5, t)
        if t < dam:
            koy(img, y2, 540, 300, 1, a)
        return img, ICERI
    return f


def s_celer(t0, t1):
    zm = zemin_rgb((540, 960), (100, 62, 40), (10, 6, 5))
    celer = kt('Celer!') - 0.08
    y1 = yazi([('BİR KÖLENİN', ANTON, 130, BEYAZ, 10), ('ADI!', ANTON, 180, SARI, 12)])
    y2 = yazi([('CELER', ANTON, 300, SARI, 15)])
    h, w = USTa.shape
    x0, y0, fw, fh = KUTU
    mx, my = x0 + fw / 2, y0 + fh / 2

    def f(t, u):
        v = t - t0
        img = zm.copy()
        olc = (1010 / fw) * (1.0 + 0.07 * u)
        px, py = 540, 960
        cx = px + (w / 2 - mx) * olc; cy = py + (h / 2 - my) * olc
        sprite(img, DAMGALI, USTa, cx, cy, olc)
        # "CELER" harflerini vurgula
        a = sm(celer, celer + 0.2, t)
        srf, c, buf = tuval(W, H)
        bx0, by0, bx1, by1 = CELER_KUTU
        sx0 = px + (bx0 - fw / 2 - 7) * olc; sy0 = py + (by0 - fh / 2 - 8) * olc
        gen = (bx1 - bx0 + 14) * olc; yuk = (by1 - by0 + 16) * olc
        if a > 0:
            c.rectangle(sx0, sy0, gen * sm(celer, celer + 0.3, t), yuk)
            rgb(c, (255, 225, 60), 0.38); c.fill_preserve(); rgb(c, (255, 225, 60)); c.set_line_width(8); c.stroke()
        else:
            x = sx0 + (fw * olc * 0.9) * sm(t0 + 0.5, celer, t)
            c.rectangle(x - 6, sy0 - 20, 12, fh * olc * 0.9); rgb(c, (255, 240, 180), 0.7 * sm(t0 + 0.3, t0 + 0.6, t)); c.fill()
        srf.flush()
        koy_katman(img, buf)
        if a <= 0:
            k = sm(t0 + 0.05, t0 + 0.3, t)
            koy(img, y1, 540, 350, 1.4 - 0.4 * k, k)
        else:
            koy(img, y2, 540, 380, 1.8 - 0.8 * a, a)
            sx, sy = sarsinti(t, celer + 0.18, 22)
            if sx or sy:
                img = cv2.warpAffine(img, np.float32([[1.03, 0, sx - 16], [0, 1.03, sy - 29]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, ICERI
    return f


# ---------------- 10) yeniden pişirildi ----------------
def s_yeni(t0, t1):
    pl = firin_plaka()

    def f(t, u):
        v = t - t0
        base = pl.rgb.copy()
        k = sm(0.1, t1 - t0 - 0.5, v)
        p = (lerp(0.0, 0.02, k), lerp(1.75, -0.35, k), 1.21)
        x, y, z, fp = izdusum(p)
        gen = fp * 0.80 / z
        srf, c, buf = tuval(PW, PH)
        kurek_tahta(c, p)
        srf.flush()
        a3 = cv2.merge([buf[..., 3]] * 3)
        base = cv2.add(buf[..., :3], cv2.multiply(base, 255 - a3, scale=1 / 255))
        sprite(base, TAZE, TAZEa, x, y - gen * 0.17, gen / TAZE.shape[1])
        m = pl.harita(z=1.22 + 0.10 * u, py=60)
        img = rm(base, m)
        parlama(img, 540, 760, 520, (20, 100, 230), 0.4 + 0.12 * math.sin(t * 13) * math.sin(t * 8.3))
        z_ = 1.22 + 0.10 * u
        ex = (x - PW / 2) / (PH / H) * z_ + W / 2; ey = (y - gen * 0.3 - PH / 2 - 60 * PH / H) / (PH / H) * z_ + H / 2
        buhar(img, t, ex, ey, gen * 0.9, 0.5 * sm(0.3, 0.9, v))
        return img, SICAK
    return f


# ---------------- 11) tadı nasıldı ----------------
def s_son(t0, t1):
    pl = firin_plaka()
    m0 = pl.harita(z=1.5, py=120)
    zm = cv2.convertScaleAbs(cv2.GaussianBlur(rm(pl.rgb, m0), (0, 0), 9), alpha=0.55)
    soru = yazi([('TADI', ANTON, 250, BEYAZ, 14), ('NASILDI?', ANTON, 210, SARI, 13)])

    def f(t, u):
        v = t - t0
        img = zm.copy()
        k = sm(0, 0.35, v)
        parlama(img, 540, 1000, 520, (30, 110, 220), 0.5)
        sprite(img, TAZE, TAZEa, 540, 1010, (920 / TAZE.shape[1]) * (0.9 + 0.1 * k + 0.08 * u))
        buhar(img, t, 540, 860, 560, 0.55)
        koy(img, soru, 540, 420, 1.5 - 0.5 * k, k)
        return img, SICAK
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_cikti), ('03', T3, s_sokak), ('04', T4, s_vezuv), ('05', T5, s_komur), ('06', T6, s_somun),
         ('07', T7, s_dilim), ('08', T8, s_damga), ('09', T9, s_celer), ('10', T10, s_yeni), ('11', T11, s_son)]

YAZILAR = [
    etiket(0.0, kt('daha') - 0.15, [('BU EKMEK', ANTON, 190, BEYAZ, 12), ('FIRINDAN...', ANTON, 180, SARI, 12)], 320),
    etiket(kt('daha') - 0.05, T2 - 0.05, [('ÇIKAMADI!', ANTON, 220, KIRMIZI, 14)], 330),
    etiket(T3 + 0.05, T4 - 0.05, [('SIRADAN', ANTON, 180, BEYAZ, 12), ('BİR GÜN...', ANTON, 160, SARI, 11)], 300),
    etiket(kt('yetmiş') - 0.05, kt('Vezüv') - 0.1, [('MS 79', ANTON, 240, ALTIN, 13), ('POMPEII', ANTON, 150, BEYAZ, 10)], 310),
    etiket(kt('patlayınca'), T5 - 0.05, [('VEZÜV', ANTON, 240, KIRMIZI, 14), ('PATLADI!', ANTON, 180, BEYAZ, 12)], 300),
    etiket(kt('kömürleşip') - 0.1, T6 - 0.05, [('KÖMÜRLEŞTİ', ANTON, 160, SARI, 12)], 360),
    etiket(kt('üstü') - 0.1, T8 - 0.05, [('8 DİLİM', ANTON, 200, SARI, 12)], 300),
    etiket(kt('yeniden') - 0.1, T11 - 0.05, [('YENİDEN', ANTON, 180, BEYAZ, 12), ('PİŞİRİLDİ!', ANTON, 170, SARI, 12)], 310),
    cagri(kt('nasıldı?') + 0.1, IS.sure, y=1225),
    not_(0.0, T2, 'temsili canlandırma', y=1650),
    not_(T8, T10, 'Herculaneum somunu · temsili çizim', y=1650),
]

ALT = IS.altyazi([('yetmiş dokuz,', '79,'), ('seksen bir', '81'), ('iki bin yıllık', '2000 yıllık')])

SES = dict(vurgular=[[0.15, 'davul'], [kt('daha') - 0.1, 'buum'], [T2, 'cin'], [kt('iki'), 'davul'], [T4, 'davul'], [kt('Vezüv') - 0.05, 'buum'], [kt('Vezüv') + 0.65, 'buum'],
                     [T5 + 0.3, 'davul'], [kt('vardı!'), 'cin'], [kt('üstü') - 0.15, 'davul'], [kt('damga'), 'buum'], [kt('Celer!') + 0.1, 'buum'], [T10, 'cin'], [T11, 'davul']],
           ortam=[[T3, kt('Vezüv') - T3, 'ruzgar'], [kt('Vezüv'), T5 - kt('Vezüv'), 'ruzgar']], dizi='hicaz',
           bolumler=[[0.0, 'gizem'], [T3, 'sakin'], [kt('Vezüv') - 0.05, 'ritim'], [T5, 'gizem'], [T6, 'yuce'], [T8, 'gizem'], [T10, 'yuce']])

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

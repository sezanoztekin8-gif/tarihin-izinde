# VİDEO 2: "Piramitlerden 7.000 yıl önce" (Göbeklitepe)  Kullanım: python3 v2.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motor'))
from kurgu import *

IS = sys.argv[1]
KLASOR['plaka'] = f'{IS}/plate'
KAYDIR = 0.15
SURE = 46.4

ALT = [
    "Piramitlerden:.08 7.000:.96 yıl:1.44 önce,:1.6", "Anadolu'da:2.24 birileri:2.88", "dev:3.4 taşlar:3.64 dikti!:4.08",
    "Burası:4.84 Şanlıurfa'daki:5.4", "Göbeklitepe.:6.24", "Yaklaşık:7.33 11.600:7.92 yıl:9.08", "öncesine:9.24 gidiyoruz.:9.73",
    "Yazı:10.52 yok.:10.84", "Tekerlek:11.39 yok.:11.88", "Metal:12.48 alet:12.72 yok!:13.04", "Ama:13.56 insanlar,:13.88",
    "boyu:14.64 5,5:14.92 metreyi:15.48 bulan,:15.84", "T:16.4 biçiminde:16.56 dev:17.28", "sütunlar:17.6 yükseltiyor.:18.08",
    "Üzerlerine:19.0 tilkiler,:19.72", "yılanlar:20.36 ve:20.88", "yaban:21.04 domuzları:21.36 kazıyorlar.:21.88",
    "Bazı:22.8 sütunların:23.04", "kolları:23.64 ve:24.08 elleri:24.24 bile:24.64 var.:24.92", "Sanki:25.32 taştan:25.76 devler:26.24",
    "toplantı:26.64 yapıyor!:27.2", "Uzun:27.96 süre:28.24 buranın:28.56", "yalnızca:28.96 bir:29.44 tapınak:29.6", "olduğu:30.0 sanıldı.:30.32",
    "Ama:31.01 yeni:31.2 kazılarda:31.44", "ev:32.2 kalıntıları:32.4 ve:32.96", "su:33.12 sarnıçları:33.28 da:33.88", "ortaya:34.04 çıktı.:34.32",
    "Yani:34.92 burada:35.28 yaşayanlar:35.6 vardı!:36.24", "Üstelik:37.04 toprağın:37.44 altında:37.92",
    "hâlâ:38.36 kazılmayı:38.76 bekleyen:39.28", "yapılar:39.64 var.:40.08", "Sence:40.6 bu:40.96 dev:41.12 taşları:41.36",
    "neden:41.84 diktiler?:42.16", "Yorumlara:42.92 yaz!:43.36",
]


def yaklas(z, x, y):
    Px, Py = x * W - W / 2, y * H - H / 2
    return dict(z=z, px=Px * (1 - 1 / z), py=Py * (1 - 1 / z))


BATIM = dict(ufuk_r=(110, 172, 250), orta_r=(128, 122, 190), ust_r=(118, 66, 40), bulut_koyu=(96, 72, 122), bulut_acik=(150, 188, 250), yogun=0.45, hiz=1.0)
GECE_GOK = dict(ufuk_r=(120, 68, 48), orta_r=(68, 32, 24), ust_r=(30, 11, 8), bulut_koyu=(52, 28, 26), bulut_acik=(128, 88, 96), yogun=0.40, hiz=0.9)

C_DIKILI = ((0.35, -10.2, 1.15), (0.0, 1.6, 2.95), 40)
C_GENIS = ((2.0, -24.0, 13.5), (0.0, 4.0, 0.6), 38)
C_DIKIM = ((0.55, -15.2, 2.3), (0.35, 0, 2.55), 46)
C_KABART = ((0.45, -7.6, 1.95), (0.0, 0, 2.05), 58)
C_MERKEZ = ((0.0, -9.6, 1.25), (0.0, 0, 2.55), 44)
C_UST = ((0.0, -10.5, 20.0), (0.0, -0.3, 0.6), 54)
C_KOY = ((0.4, -13.8, 6.4), (0.0, 1.9, 0.75), 46)
C_KAMP = ((0.15, -7.4, 2.35), (0.0, 1.0, 1.35), 40)


def s_hook(t0, t1):
    def h(t, u):
        return dict(yaklas(1.0 + 0.30 * (1 - sm(0, 0.6, t)) + 0.14 * u, 0.5, 0.55), d=1.2 * u, tx=0.25 * (u - 0.5))
    return dis('dikili', C_DIKILI, dict(gunes=(W * 0.17, 0.085, (150, 215, 255), 1.3), **BATIM), h, t0, sis=((120, 160, 225), 14, 90, 0.55), zmin=7,
               toz=((110, (100, 175, 245), (70, -18), 3), dict(y0=1000, guc=0.45)))


def s_genis(t0, t1):
    return dis('genis', C_GENIS, dict(gunes=(W * 0.2, 0.09, (150, 215, 255), 1.0), **BATIM), lambda t, u: dict(yaklas(1.04 + 0.22 * u, 0.48, 0.55), d=3.0 * u, tx=1.2 * (u - 0.5)),
               t0, sis=((125, 160, 215), 40, 260, 0.7), zmin=20, toz=((60, (110, 180, 245), (40, -8), 4), dict(guc=0.35)))


def s_gece(t0, t1):
    return dis('genis', C_GENIS, dict(yildiz=320, **GECE_GOK), lambda t, u: dict(yaklas(1.30 - 0.22 * u, 0.48, 0.52), d=-2.0 * u),
               t0, sis=((70, 45, 35), 40, 260, 0.6), lut_=GECE, zmin=20, toz=((70, (200, 190, 150), (10, -30), 5), dict(guc=0.4)))


def s_kamp(t0, t1):
    def ek(img, t, u):
        r = np.random.default_rng(4)
        for i in range(46):
            faz, hz, sap = r.random(), r.uniform(0.35, 0.8), r.normal(0, 1)
            p = (faz + t * hz) % 1.0
            nokta(img, 545 + sap * 45 + 40 * math.sin(p * 9 + i), 1150 - p * 620, 0 + int(i % 5 == 0), (50, 150, 255), 1 - p)
    return dis('kamp', C_KAMP, dict(yildiz=260, **GECE_GOK), lambda t, u: dict(yaklas(1.0 + 0.14 * u, 0.5, 0.55), d=0.8 * u), t0, lut_=SICAK, zmin=4, ek=ek)


def s_dikim(t0, t1):
    return dis('dikim', C_DIKIM, dict(gunes=(W * 0.82, 0.09, (150, 215, 255), 1.2), **BATIM),
               lambda t, u: dict(yaklas(1.0 + 0.20 * u, 0.55, 0.47), d=1.0 * u, tx=-0.5 * (u - 0.5)), t0, sis=((120, 160, 225), 20, 120, 0.5), zmin=9,
               toz=((120, (100, 175, 245), (90, -15), 6), dict(y0=950, guc=0.45)))


def s_kabart(t0, t1):
    def h(t, u):
        a = sm(20.2, 20.6, t); b = sm(20.95, 21.35, t)
        y = lerp(lerp(0.33, 0.50, a), 0.70, b)
        return dict(yaklas(1.45 + 0.06 * u, 0.49, y), d=0.15 * u)

    def ek(img, t, u):
        pirilti(img, 660, 640, (t - 19.4) / 0.6, 80)
    return dis('kabart', C_KABART, dict(gunes=(W * 0.12, 0.10, (150, 215, 255), 1.0), **BATIM), h, t0, zmin=4, ek=ek,
               toz=((60, (120, 190, 245), (50, -10), 7), dict(guc=0.35)))


def s_merkez(t0, t1):
    def h(t, u):
        if t < 25.45:
            k = yaklas(1.45 + 0.15 * sm(t0, 25.45, t), 0.45, 0.66)
        else:
            k = yaklas(1.30 - 0.28 * sm(25.45, 26.3, t) + 0.05 * u, 0.5, 0.60)
        return dict(k, d=0.5 * u)
    return dis('merkez', C_MERKEZ, dict(yildiz=260, **GECE_GOK), h, t0, lut_=SICAK, zmin=6, toz=((70, (60, 150, 255), (10, -55), 8), dict(y0=900, y1=1800, guc=0.55)))


def s_ust(t0, t1):
    return dis('ust', C_UST, BATIM, lambda t, u: dict(yaklas(1.30 - 0.24 * sm(0, 1, u), 0.5, 0.52), d=3.5 * u), t0, zmin=16,
               toz=((60, (110, 180, 245), (60, 10), 9), dict(guc=0.3)))


def s_koy(t0, t1):
    def h(t, u):
        a = sm(33.0, 33.6, t); b = sm(35.3, 36.0, t)
        z = lerp(lerp(1.30, 1.55, a), 1.08, b)
        x = lerp(lerp(0.50, 0.33, a), 0.50, b)
        y = lerp(lerp(0.58, 0.78, a), 0.62, b)
        return dict(yaklas(z + 0.04 * u, x, y), d=1.5 * u)
    return dis('koy', C_KOY, dict(gunes=(W * 0.2, 0.09, (150, 215, 255), 1.0), **BATIM), h, t0, sis=((125, 165, 220), 30, 200, 0.6), zmin=11,
               toz=((50, (110, 180, 245), (40, -8), 10), dict(guc=0.3)))


def _kesit_katmanlari():
    """yer altı kesiti: taban görüntü + gömülü dikmelerin radar katmanı"""
    r = np.random.default_rng(6)
    yy = np.arange(H)[:, None]; xx = np.arange(W)[None, :]
    yuzey = (820 - 170 * np.exp(-((np.arange(W) - 640) / 430.0) ** 2) + 9 * np.sin(np.arange(W) / 61.0)).astype(np.float32)
    gok = Gok(830, 2200, yildiz=240, **GECE_GOK).kare(3.0)
    doku = cv2.resize(fbm_tex(512, 21), (W, H))
    ince = cv2.resize(r.random((H // 4, W // 4)).astype(np.float32), (W, H))
    der = np.clip((yy - yuzey[None, :]) / 1100.0, 0, 1)
    ust_r = np.array((52, 92, 140), np.float32); alt_r = np.array((20, 34, 60), np.float32)
    toprak = ust_r + (alt_r - ust_r) * der[..., None]
    katman = np.sin((yy - yuzey[None, :] * 0.6) / 43.0 + doku * 6) * 0.10
    toprak = toprak * (0.82 + 0.36 * doku + katman + 0.14 * (ince - 0.5))[..., None]
    zemin_m = (yy >= yuzey[None, :])
    img = np.where(zemin_m[..., None], np.clip(toprak, 0, 255).astype(np.uint8), gok)
    img = np.ascontiguousarray(img)
    for x in range(0, W - 4, 4):
        cv2.line(img, (x, int(yuzey[x])), (x + 4, int(yuzey[x + 4])), (80, 150, 215), 8, cv2.LINE_AA)
    for _ in range(420):
        x = int(r.integers(0, W)); y = int(r.uniform(yuzey[x] + 30, H - 10)); s = int(r.integers(3, 13))
        ton = r.uniform(0.6, 1.5)
        cv2.ellipse(img, (x, y), (s, int(s * 0.7)), float(r.uniform(0, 180)), 0, 360, (int(55 * ton), int(80 * ton), int(105 * ton)), -1, cv2.LINE_AA)

    def t_sekli(x, taban, h):
        g = h * 0.27
        return np.array([(x - g / 2, taban), (x - g / 2, taban - h * 0.78), (x - g * 0.75, taban - h * 0.78), (x - g * 0.75, taban - h),
                         (x + g * 1.25, taban - h), (x + g * 1.25, taban - h * 0.78), (x + g / 2, taban - h * 0.78), (x + g / 2, taban)], np.int32)

    # kazılmış çukur ve görünen dikmeler
    cukur = np.array([(60, int(yuzey[60])), (430, int(yuzey[430])), (400, 1185), (95, 1185)], np.int32)
    cv2.fillPoly(img, [cukur], (30, 52, 84), cv2.LINE_AA)
    for x, h in ((140, 260), (250, 350), (355, 270)):
        p = t_sekli(x, 1180, h)
        cv2.fillPoly(img, [p + (10, 0)], (16, 28, 46), cv2.LINE_AA)
        cv2.fillPoly(img, [p], (150, 190, 222), cv2.LINE_AA)
        cv2.polylines(img, [p], True, (90, 125, 160), 4, cv2.LINE_AA)
    radar = np.zeros_like(img)
    for x, taban, h in ((540, 1190, 300), (665, 1130, 380), (800, 1150, 330), (930, 1230, 290), (600, 1520, 250), (760, 1600, 310), (915, 1570, 230), (300, 1560, 240)):
        p = t_sekli(x, taban, h)
        cv2.fillPoly(img, [p], (26, 40, 62), cv2.LINE_AA)
        cv2.fillPoly(radar, [p], (120, 110, 20), cv2.LINE_AA)
        cv2.polylines(radar, [p], True, (255, 230, 90), 5, cv2.LINE_AA)
    radar = cv2.add(radar, cv2.GaussianBlur(radar, (0, 0), 9))
    return img, radar, yuzey


def s_kesit(t0, t1):
    taban, radar, yuzey = _kesit_katmanlari()
    xs = np.arange(W, dtype=np.float32)

    def f(t, u):
        tara = lerp(150, 1180, sm(t0 + 0.15, t1 - 0.6, t))
        m = (np.clip((tara - xs) / 60.0, 0, 1) * 255).astype(np.uint8)
        m3 = cv2.merge([np.repeat(m[None, :], H, 0)] * 3)
        img = cv2.add(taban, cv2.multiply(radar, m3, scale=(0.82 + 0.18 * math.sin(t * 9)) / 255))
        x = int(min(tara, W - 60)); y = int(yuzey[x])
        for k in range(5):
            p = (t * 1.4 + k / 5) % 1.0
            g = 1 - p
            cv2.ellipse(img, (x, y), (int(40 + 380 * p), int(40 + 380 * p)), 0, 55, 125, (int(255 * g), int(220 * g), int(90 * g)), 4, cv2.LINE_AA)
        cv2.rectangle(img, (x - 38, y - 52), (x + 38, y - 24), (40, 190, 255), -1, cv2.LINE_AA)
        cv2.circle(img, (x - 24, y - 16), 13, (25, 25, 25), -1, cv2.LINE_AA); cv2.circle(img, (x + 24, y - 16), 13, (25, 25, 25), -1, cv2.LINE_AA)
        cv2.line(img, (x - 38, y - 52), (x - 70, y - 100), (200, 200, 200), 6, cv2.LINE_AA)
        z = 1.0 + 0.10 * u + 0.08 * (1 - sm(0, 0.25, t - t0))
        M = cv2.getRotationMatrix2D((W / 2, 1150), 0, z)
        return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT101), SICAK
    return f


def s_son(t0, t1):
    pl_u = lambda t, u: dict(yaklas(1.22 - 0.18 * sm(0, 1, u), 0.5, 0.62), d=-1.0 * u)

    def ark(sky, t, u):
        kuyruklu(sky, (1180, 160), (60, 760), (t - 41.2) / 1.4, (255, 225, 190), 9)

    def ek(img, t, u):
        r = np.random.default_rng(8)
        for i in range(60):
            faz, hz, sap = r.random(), r.uniform(0.2, 0.5), r.uniform(-1, 1)
            p = (faz + t * hz) % 1.0
            nokta(img, 540 + sap * 500 + 30 * math.sin(p * 9 + i), 1750 - p * 900, int(i % 6 == 0), (50, 150, 255), (1 - p) * 0.9)
    return dis('dikili', C_DIKILI, dict(yildiz=340, **GECE_GOK), pl_u, t0, sis=((70, 45, 35), 14, 90, 0.5), lut_=GECE, zmin=7, ark=ark, ek=ek)


SAHNE = [
    ('01', 0.0, s_hook), ('02', 4.95, s_genis), ('03', 7.45, s_gece), ('04', 10.65, s_kamp), ('05', 13.70, s_dikim), ('06', 19.14, s_kabart),
    ('07', 22.94, s_merkez), ('08', 28.10, s_ust), ('09', 31.15, s_koy), ('10', 37.17, s_kesit), ('11', 40.73, s_son),
]


def _ikon(tur, ad):
    im = Image.new('RGBA', (300, 370), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([20, 10, 280, 270], fill=(30, 22, 16, 235), outline=(255, 214, 120, 255), width=9)
    r = (250, 236, 205, 255)
    if tur == 'yazi':
        d.rounded_rectangle([95, 60, 205, 215], 16, fill=r)
        for y in (88, 112, 136, 160, 184):
            d.line([(112, y), (188, y)], fill=(90, 60, 35, 255), width=9)
    elif tur == 'tekerlek':
        d.ellipse([72, 62, 228, 218], outline=r, width=20); d.ellipse([132, 122, 168, 158], fill=r)
        for i in range(8):
            a = i / 8 * 6.2832
            d.line([(150, 140), (150 + 70 * math.cos(a), 140 + 70 * math.sin(a))], fill=r, width=11)
    else:
        d.line([(95, 220), (185, 80)], fill=(190, 140, 85, 255), width=22)
        d.pieslice([120, 40, 250, 170], -55, 85, fill=(200, 210, 222, 255))
    d.line([(52, 45), (248, 238)], fill=(235, 45, 35, 255), width=26)
    d.line([(248, 45), (52, 238)], fill=(235, 45, 35, 255), width=26)
    boy = 62
    while ImageFont.truetype(ANTON, boy).getlength(ad) > 270:
        boy -= 2
    d.text((150, 322), ad, font=ImageFont.truetype(ANTON, boy), fill=(255, 255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(10, 8, 6, 255))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)


def ikon(a, b, lay, x, y):
    def f(img, t):
        if a <= t < b:
            u = t - a
            koy(img, lay, x, y, 1.0 + 0.6 * (1 - sm(0, 0.18, u)), sm(0, 0.07, u))
    return f


def sayac(a, b, y):
    def f(img, t):
        if not a <= t < b:
            return
        n = int(round(11600 * sm(a, a + 1.3, t) / 100.0)) * 100
        if n not in f.o:
            f.o[n] = yazi([(f'{n:,}'.replace(',', '.') + ' YIL', ANTON, 180, ALTIN, 10), ('ÖNCE', ANTON, 120, BEYAZ, 8)], aralik=0)
        koy(img, f.o[n], W / 2, y, 1.0 + 0.25 * (1 - sm(0, 0.2, t - a)))
    f.o = {}
    return f


YAZILAR = [
    etiket(0.0, 4.95, [('PİRAMİTLERDEN', ANTON, 138, BEYAZ, 9), ('7.000 YIL ÖNCE!', ANTON, 156, ALTIN, 10)], 330),
    etiket(5.1, 7.45, [('GÖBEKLİTEPE', ANTON, 150, ALTIN, 10), ('ŞANLIURFA', POP, 56, BEYAZ, 6)], 330),
    sayac(7.55, 10.65, 380),
    ikon(10.70, 13.70, _ikon('yazi', 'YAZI YOK'), 220, 420),
    ikon(11.54, 13.70, _ikon('tekerlek', 'TEKERLEK YOK'), 540, 420),
    ikon(12.63, 13.70, _ikon('metal', 'METAL YOK'), 860, 420),
    etiket(15.05, 17.3, [('5,5 METRE', ANTON, 200, ALTIN, 10)], 320),
    etiket(17.4, 19.14, [('T BİÇİMİNDE', ANTON, 140, BEYAZ, 9), ('DEV SÜTUNLAR', ANTON, 140, ALTIN, 9)], 310),
    etiket(19.85, 20.5, [('TİLKİ', ANTON, 200, ALTIN, 10)], 320),
    etiket(20.5, 21.18, [('YILAN', ANTON, 200, ALTIN, 10)], 320),
    etiket(21.18, 22.94, [('YABAN DOMUZU', ANTON, 140, ALTIN, 9)], 320),
    etiket(23.8, 25.45, [('KOLLARI VE ELLERİ VAR', ANTON, 110, BEYAZ, 8)], 300),
    etiket(25.9, 28.1, [('TAŞTAN DEVLER', ANTON, 130, ALTIN, 9)], 300),
    etiket(29.1, 31.15, [('SADECE', ANTON, 130, BEYAZ, 8), ('TAPINAK MI?', ANTON, 180, ALTIN, 10)], 320),
    etiket(32.35, 33.3, [('EVLER', ANTON, 200, ALTIN, 10)], 320),
    etiket(33.4, 35.6, [('SU SARNICI', ANTON, 170, MAVI, 10)], 320),
    etiket(35.75, 37.17, [('YAŞAM VARDI!', ANTON, 170, ALTIN, 10)], 320),
    etiket(37.3, 40.73, [('HÂLÂ', ANTON, 150, BEYAZ, 9), ('TOPRAK ALTINDA', ANTON, 130, MAVI, 9)], 320),
    etiket(40.8, SURE, [('SENCE NEDEN', ANTON, 160, BEYAZ, 10), ('DİKTİLER?', ANTON, 200, ALTIN, 11)], 340),
    etiket(43.07, SURE, [('YORUMLARA YAZ!', ANTON, 130, BEYAZ, 9)], 1400),
]

altyazi = Altyazi(ALT, 43.0, KAYDIR)

if __name__ == '__main__':
    os.makedirs(f'{IS}/out', exist_ok=True); os.makedirs(f'{IS}/prev', exist_ok=True)
    tek = [a for a in sys.argv[2:] if a.startswith('--t=')]
    calistir(SAHNE, YAZILAR, altyazi, SURE, f'{IS}/prev' if tek else f'{IS}/out', sys.argv[2:])

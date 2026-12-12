# VİDEO 1: "Bu firavunun hançeri uzaydan geldi!"  Kullanım: python3 v1.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'motor'))
from kurgu import *

IS = sys.argv[1]
KLASOR['plaka'] = f'{IS}/plate'
KAYDIR = 0.15
SURE = 49.2

ALT = [
    "Bu:.08 firavunun:.24 hançeri:.72", "uzaydan:1.2 geldi!:1.68", "Yıl:2.64 1925:2.96", "Arkeolog:4.64 Howard:5.28 Carter,:5.68",
    "genç:6.32 firavun:6.64 Tutankamon'un:7.04", "mumyasını:7.81 inceliyor.:8.36", "Sargıların:9.16 arasında,:9.8",
    "tam:10.56 sağ:10.8 uyluğunun:11.12 üstünde:11.64", "bir:12.08 hançer:12.28 buluyor.:12.72", "Sapı:13.4 altın.:13.76",
    "Ama:14.48 asıl:14.72 sır:15.04 bıçağında::15.28", "Demir!:16.36", "Oysa:17.08 o:17.44 çağda:17.52",
    "Mısır'da:18.0 demir:18.48 çok:18.76 nadirdi.:18.96", "Altından:19.8 bile:20.28 değerliydi.:20.52", "Üstelik:21.41 aradan:21.8",
    "3.300:22.24 yıl:22.96 geçmiş,:23.12", "bıçak:23.72 neredeyse:24.16", "hiç:24.76 paslanmamış!:25.08",
    "Bilim:26.03 insanları:26.24 yıllar:26.84", "sonra:27.28 metali:27.6 inceledi.:27.96", "İçinden:28.64 %11:29.2 nikel:29.92",
    "ve:30.36 kobalt:30.56 çıktı.:30.96", "Bu,:31.6 göktaşlarının:32.0 imzası!:32.88", "Yani:33.68 firavunun:33.92 bıçağı,:34.44",
    "gökten:35.04 düşen:35.4 bir:35.76 taştan:35.92", "dövülmüştü.:36.36", "Bir:37.23 teoriye:37.36 göre:37.84",
    "onu:38.24 yabancı:38.48 bir:38.96 kral,:39.12", "Tutankamon'un:39.57 dedesine:40.24", "düğün:40.76 hediyesi:41.04",
    "olarak:41.44 göndermişti.:41.8", "Sence:42.76 eskiler:43.12 o:43.68 taşın:43.84", "gökten:44.12 geldiğini:44.56",
    "biliyor:45.01 muydu?:45.28", "Yorumlara:45.84 yaz!:46.24",
]


def yaklas(z, x, y):
    """(x, y) ekran noktasına (0..1) doğru z kat yaklaş"""
    Px, Py = x * W - W / 2, y * H - H / 2
    return dict(z=z, px=Px * (1 - 1 / z), py=Py * (1 - 1 / z))


GECE_GOK = dict(ufuk_r=(120, 66, 48), orta_r=(66, 32, 24), ust_r=(30, 11, 8), bulut_koyu=(52, 28, 26), bulut_acik=(128, 86, 96), yogun=0.42, hiz=0.9)


def s_hook(t0, t1):
    pl = Plaka('hancer_uzay', 70, zmin=6)
    gk = Gok(1750, 2400, yildiz=260, **GECE_GOK)
    toz = Toz(90, (100, 170, 245), (-30, -40), 2, guc=0.5, buyuk=0.08)
    hale = np.zeros((H // 4, W // 4, 3), np.uint8)
    cv2.circle(hale, (W // 8, H // 8 + 12), 80, (35, 90, 170), -1)
    hale = cv2.resize(cv2.GaussianBlur(hale, (0, 0), 38), (W, H))

    def f(t, u):
        sky = gk.kare(t)
        kuyruklu(sky, (1150, 120), (-150, 1150), (t + 0.25) / 1.15, (130, 200, 255), 16)
        kuyruklu(sky, (900, -80), (-80, 620), (t - 1.35) / 0.9, (255, 220, 180), 7)
        sky = cv2.add(sky, hale)
        sx, sy = sarsinti(t, 0.0, 16)
        z = 0.90 + 0.28 * (1 - sm(0, 0.45, t)) + 0.05 * u
        m = pl.harita(z=z, px=sx, py=sy - 170 + 20 * math.sin(t * 2.0), d=1.5 * u)
        img = ustune(sky, rm0(pl.rgb, m), rm0(pl.a, m))
        img = cv2.add(img, cv2.convertScaleAbs(rm0(pl.isik, m), alpha=0.9))
        toz.ciz(img, t)
        pirilti(img, 505, 1190 + 20 * math.sin(t * 2.0), (t - 1.55) / 0.6, 130)
        return img, SICAK
    return f


def s_mezar(t0, t1):
    return ic('mezar', 36, lambda t, u: dict(yaklas(1.02 + 0.16 * u, 0.55, 0.55), d=0.5 * u, tx=0.12 * (u - 0.5)), t0, zmin=4.0, seed=21)


def s_sargi(t0, t1):
    return ic('sargi', 60, lambda t, u: dict(yaklas(1.0 + 0.42 * sm(0, 1, u), 0.52, 0.46), d=0.25 * u), t0, zmin=3.0, seed=22, toz=90)


def s_demir(t0, t1):
    def h(t, u):
        a = sm(0.0, 0.25, u)
        if t < 16.45:
            k = yaklas(1.05 + 0.40 * sm(t0, 14.6, t), 0.70, 0.30)
        else:
            k = yaklas(1.45 + 0.25 * sm(16.45, 16.8, t) + 0.05 * u, 0.42, 0.60)
        return dict(k, d=0.3 * u)

    def ek(img, t, u):
        flas = max(0, 1 - abs(t - 16.55) / 0.12)
        if flas:
            cv2.convertScaleAbs(img, img, alpha=1 + 0.5 * flas, beta=40 * flas)
        pirilti(img, 800, 560, (t - 13.7) / 0.7, 130)
    return ic('hancer_yakin', 74, h, t0, zmin=6, seed=23, toz=80, ek=ek, sars=((16.5, 22),))


def s_terazi(t0, t1):
    return ic('terazi', 66, lambda t, u: dict(yaklas(1.0 + 0.14 * u, 0.62, 0.55), d=0.6 * u, tx=0.2 * (u - 0.5)), t0, zmin=6, seed=24, toz=110)


def s_pas(t0, t1):
    def h(t, u):
        k = sm(0, 1, u)
        return dict(yaklas(1.85 - 0.40 * k, lerp(0.34, 0.60, k), lerp(0.70, 0.40, k)), d=0.3 * u)

    def ek(img, t, u):
        for a, b, x, y in ((22.5, 23.3, 420, 1120), (24.3, 25.1, 640, 760), (25.35, 26.15, 500, 980)):
            pirilti(img, x, y, (t - a) / (b - a), 140)
    return ic('hancer_yakin', 74, h, t0, zmin=6, seed=25, toz=80, renk=TEAL, ek=ek)


def s_lab(t0, t1):
    return ic('lab', 66, lambda t, u: dict(yaklas(1.0 + 0.14 * u, 0.42, 0.55), d=0.5 * u, tx=-0.2 * (u - 0.5)), t0, zmin=5, renk=SICAK, seed=26, toz=60)


def s_nikel(t0, t1):
    def ek(img, t, u):
        tara = (t * 0.9) % 1.0
        cv2.line(img, (60, int(700 + 560 * tara)), (W - 60, int(700 + 560 * tara)), (255, 190, 90), 2, cv2.LINE_AA)
    return ic('lab', 66, lambda t, u: dict(yaklas(1.42 + 0.22 * u, 0.38, 0.62), d=0.3 * u), t0, zmin=5, renk=TEAL, seed=27, toz=60, ek=ek)


def s_goktasi(t0, t1):
    pl = Plaka('goktasi', 70, zmin=6)
    yer = Plaka('piramit', 43, zmin=300)
    gk = Gok(1500, 2300, yildiz=220, **GECE_GOK)
    r = np.random.default_rng(9)
    N = 340
    faz = r.random(N); yan = r.normal(0, 1, N); boy = r.integers(2, 6, N); hz = r.uniform(1.1, 2.2, N)
    m_yer = yer.harita(z=1.05, py=-360)
    yer_rgb = cv2.convertScaleAbs(rm(yer.rgb, m_yer), alpha=0.9); yer_a = rm(yer.a, m_yer)
    yon = np.array((0.62, 0.78)); dik = np.array((-yon[1], yon[0]))

    def f(t, u):
        k = 0.15 + 0.85 * u
        c = np.array((lerp(250, 680, k), lerp(470, 1010, k)))
        sky = gk.kare(t)
        iz = np.zeros((H // 2, W // 2, 3), np.uint8)
        # ateş kuyruğu: taştan geriye doğru incelen koni, sonra kor parçaları (uzaktakiler önce)
        for k_, uz, gen, renk in ((0, 950, 190, (10, 45, 120)), (1, 720, 150, (20, 85, 210)), (2, 500, 115, (60, 160, 255))):
            q1 = c - yon * uz
            koni = np.array([c + dik * gen, q1 + dik * 12, q1 - dik * 12, c - dik * gen]) / 2
            cv2.fillConvexPoly(iz, koni.astype(np.int32), renk, cv2.LINE_AA)
        iz = cv2.GaussianBlur(iz, (0, 0), 16)
        ps = ((faz + t * hz) % 1.0) ** 1.3
        for i in np.argsort(-ps):
            p = ps[i]
            q = c - yon * (p * 1000 + 60) + dik * yan[i] * (45 + 90 * p)
            g = (1 - p) ** 1.3
            renk = (int(40 + 90 * g * g), int(90 + 150 * g), 255)
            cv2.circle(iz, (int(q[0] / 2), int(q[1] / 2)), int(2 + boy[i] * 1.8 * (1.2 - p)), tuple(int(v * min(g * 1.15, 1)) for v in renk), -1, cv2.LINE_AA)
        iz = cv2.GaussianBlur(iz, (0, 0), 4)
        cv2.add(sky, cv2.resize(iz, (W, H)), sky)
        sx, sy = sarsinti(t, t0, 14)
        img = ustune(sky, yer_rgb, yer_a)
        s = 1.0 + 0.14 * u
        m = pl.harita(z=s, px=-(c[0] - W / 2) / s + sx + 6 * math.sin(t * 47), py=-(c[1] - H / 2) / s + sy + 5 * math.sin(t * 39))
        img = ustune(img, rm0(pl.rgb, m), rm0(pl.a, m))
        img = cv2.add(img, cv2.convertScaleAbs(rm0(pl.isik, m), alpha=1.1))
        for i in range(36):
            p = (faz[i] * 7 + t * hz[i] * 1.7) % 1.0
            q = c + yon * (60 - p * 520) + dik * yan[i] * (60 + 90 * p)
            nokta(img, q[0], q[1], 1 + int(boy[i] > 4), (70, 170, 255), 1 - p)
        return img, SICAK
    return f


def s_ors(t0, t1):
    vurus = (t0 + 0.12, t0 + 0.62, t0 + 1.12)

    def ek(img, t, u):
        for i, v in enumerate(vurus):
            kivilcim(img, t, v, 650, 955, 100, seed=3 + i)
    return ic('ors', 52, lambda t, u: dict(yaklas(1.08 + 0.12 * u, 0.55, 0.50), d=0.3 * u), t0, zmin=3.0, seed=28, toz=90, ek=ek, titre_guc=0.45, sars=tuple((v, 14) for v in vurus[1:]))


def s_hediye(t0, t1):
    def h(t, u):
        if t < 40.85:
            k = yaklas(1.0 + 0.14 * sm(t0, 40.85, t), 0.55, 0.52)
        else:
            k = yaklas(1.36 + 0.10 * sm(40.85, t1, t), 0.52, 0.55)
        return dict(k, d=0.5 * u, tx=0.15 * (u - 0.5))
    return ic('hediye', 56, h, t0, zmin=5, seed=29, toz=90, sars=((40.85, 9),))


def s_son(t0, t1):
    cam = ((-330, -760, 16), (2, 0, 150), 43)
    pl = Plaka('piramit', 43, sis=((105, 62, 48), 600, 3000, 0.5), zmin=420)
    hn = Plaka('hancer_uzay', 70, zmin=6)
    gk = gok_kamera(*cam, yildiz=300, **GECE_GOK)
    toz = Toz(120, (90, 160, 240), (60, -25), 12, guc=0.45)
    hale = np.zeros((H // 4, W // 4, 3), np.uint8)
    cv2.circle(hale, (W // 8, 210), 60, (30, 85, 165), -1)
    hale = cv2.resize(cv2.GaussianBlur(hale, (0, 0), 30), (W, H))

    def f(t, u):
        sky = gk.kare(t)
        kuyruklu(sky, (1180, 200), (-100, 900), (t - t0 - 0.1) / 1.3, (140, 205, 255), 12)
        kuyruklu(sky, (-80, 120), (900, 640), (t - 46.0) / 1.2, (255, 220, 180), 8)
        sky = cv2.add(sky, hale)
        m = pl.harita(z=1.22 - 0.16 * sm(0, 1, u), d=-60 * u, py=-60)
        img = ustune(sky, rm(pl.rgb, m), rm(pl.a, m))
        s = 0.60 + 0.03 * u
        my_ = hn.harita(z=s, py=(960 - (850 + 16 * math.sin(t * 2.1))) / s)
        img = ustune(img, rm0(hn.rgb, my_), rm0(hn.a, my_))
        toz.ciz(img, t)
        pirilti(img, 505, 960, (t - 44.2) / 0.8, 110)
        return img, SICAK
    return f


SAHNE = [
    ('01', 0.0, s_hook), ('02', 2.75, s_mezar), ('03', 9.28, s_sargi), ('04', 13.50, s_demir), ('05', 17.20, s_terazi),
    ('06', 21.52, s_pas), ('07', 26.15, s_lab), ('08', 28.75, s_nikel), ('09', 33.80, s_goktasi), ('10', 36.05, s_ors),
    ('11', 37.36, s_hediye), ('12', 42.88, s_son),
]


def _kutucuk(simge, ad, deger):
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 340, 340], 34, fill=(12, 26, 48, 232), outline=(110, 215, 255, 255), width=8)
    for metin, font, boy, y, renk in ((simge, ANTON, 135, 125, (255, 255, 255, 255)), (ad, POP, 36, 222, (110, 215, 255, 255)), (deger, ANTON, 76, 290, (255, 222, 40, 255))):
        d.text((180, y), metin, font=ImageFont.truetype(font, boy), fill=renk, anchor='mm')
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)


def kutucuk(a, b, lay, x, y):
    def f(img, t):
        if a <= t < b:
            u = t - a
            koy(img, lay, x, y, 1.0 + 0.4 * (1 - sm(0, 0.2, u)), sm(0, 0.08, u))
    return f


def sayac(a, b, y):
    def f(img, t):
        if not a <= t < b:
            return
        n = int(round(3300 * sm(a, a + 0.8, t) / 100.0)) * 100
        key = ('s', n)
        if key not in f.o:
            f.o[key] = yazi([(f'{n:,}'.replace(',', '.') + ' YIL', ANTON, 190, ALTIN, 10)])
        koy(img, f.o[key], W / 2, y, 1.0 + 0.25 * (1 - sm(0, 0.2, t - a)))
    f.o = {}
    return f


YAZILAR = [
    etiket(0.0, 2.75, [('UZAYDAN GELEN', ANTON, 140, BEYAZ, 9), ('HANÇER!', ANTON, 210, ALTIN, 11)], 320),
    etiket(2.9, 4.75, [('1925', ANTON, 240, ALTIN, 11)], 330),
    etiket(4.85, 7.1, [('HOWARD CARTER', ANTON, 118, BEYAZ, 8), ('ARKEOLOG', POP, 52, ALTIN, 6)], 320),
    etiket(10.75, 13.5, [('SAĞ UYLUĞUNDA', ANTON, 124, ALTIN, 8)], 300),
    etiket(13.55, 15.4, [('ALTIN SAP', ANTON, 150, ALTIN, 9)], 330),
    etiket(16.5, 17.2, [('DEMİR!', ANTON, 290, ALTIN, 13)], 420),
    etiket(19.95, 21.52, [('ALTINDAN', ANTON, 150, BEYAZ, 9), ('DEĞERLİ', ANTON, 210, ALTIN, 10)], 340),
    sayac(22.4, 24.9, 330),
    etiket(25.1, 26.15, [('NEREDEYSE', ANTON, 130, BEYAZ, 8), ('PASSIZ!', ANTON, 210, ALTIN, 10)], 340),
    etiket(26.2, 28.75, [('METAL ANALİZİ', ANTON, 120, MAVI, 8)], 300),
    kutucuk(29.35, 32.1, _kutucuk('Ni', 'NİKEL', '%11'), 340, 450),
    kutucuk(30.71, 32.1, _kutucuk('Co', 'KOBALT', '%0,6'), 740, 450),
    etiket(32.15, 33.8, [('GÖKTAŞI', ANTON, 210, ALTIN, 11), ('İMZASI', ANTON, 150, BEYAZ, 9)], 350),
    etiket(37.45, 40.85, [('BİR TEORİ', ANTON, 170, BEYAZ, 9)], 300),
    etiket(40.9, 42.88, [('DÜĞÜN', ANTON, 170, BEYAZ, 9), ('HEDİYESİ', ANTON, 190, ALTIN, 10)], 340),
    etiket(42.95, SURE, [('SENCE', ANTON, 170, BEYAZ, 10), ('BİLİYORLAR MIYDI?', ANTON, 128, ALTIN, 9)], 330),
    etiket(45.96, SURE, [('YORUMLARA YAZ!', ANTON, 130, BEYAZ, 9)], 1400),
]

altyazi = Altyazi(ALT, 45.9, KAYDIR)

if __name__ == '__main__':
    os.makedirs(f'{IS}/out', exist_ok=True); os.makedirs(f'{IS}/prev', exist_ok=True)
    tek = [a for a in sys.argv[2:] if a.startswith('--t=')]
    calistir(SAHNE, YAZILAR, altyazi, SURE, f'{IS}/prev' if tek else f'{IS}/out', sys.argv[2:])

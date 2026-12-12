# 15.12: Derinkuyu yeraltı şehri.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from kurgu import *

IS = sys.argv[1]
KLASOR['plaka'] = f'{IS}/plate'
KAYDIR = 0.15
SURE = 19.4
PW, PH = 1188, 2112

ALT = [
    "Bir:0.08 adam:0.24 evinin:0.56", "duvarını:0.96 yıktı...:1.40", "arkasından:2.20 koca:2.88", "bir:3.28 şehir:3.52 çıktı!:3.76",
    "Yıl:4.60 1963,:4.88", "Derinkuyu.:6.32", "Tüneller:7.16 85:7.68 metre:8.40", "derine:8.72 iniyor!:9.12",
    "20.000:9.80 kişi:10.32", "sığabiliyordu.:10.64", "Dev:11.88 taş:12.12 kapılar:12.32", "sadece:12.72 içeriden:13.24",
    "kapanıyordu.:13.76", "Peki:14.75 kimden:15.04", "saklanıyorlardı?:15.40",
]

CARPMA = (0.35, 0.95)      # balyoz darbeleri
YIKILIS = 1.45


def oku(ad):
    """premultiplied BGR + alfa"""
    im = cv2.imread(f'{IS}/plate/{ad}.png', cv2.IMREAD_UNCHANGED)
    assert im is not None, ad
    if im.shape[0] < 1000:
        im = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_CUBIC)
    a = im[..., 3].copy()
    return cv2.multiply(im[..., :3], cv2.merge([a, a, a]), scale=1 / 255), a


def yapistir(img, rgb, a, M, alfa=1.0):
    """rgb/a (premultiplied) M dönüşümüyle img üstüne"""
    h, w = a.shape
    pts = cv2.transform(np.array([[[0, 0], [w, 0], [w, h], [0, h]]], np.float32), M)[0]
    x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    c = cv2.warpAffine(rgb, M2, (x1 - x0, y1 - y0)); m = cv2.warpAffine(a, M2, (x1 - x0, y1 - y0))
    if alfa < 0.99:
        c = cv2.convertScaleAbs(c, alpha=alfa); m = cv2.convertScaleAbs(m, alpha=alfa)
    roi = img[y0:y1, x0:x1]
    roi[:] = ustune(roi, c, m)


def toz_bulutu(img, t, t0, cx, cy, n, yayil, omur, renk, seed, boy=60):
    u = t - t0
    if not 0 <= u < omur:
        return
    r = np.random.default_rng(seed)
    qw, qh = img.shape[1] // 4, img.shape[0] // 4
    kat = np.zeros((qh, qw), np.float32)
    for i in range(n):
        a = r.uniform(0, 6.28); v = r.uniform(0.2, 1.0) * yayil
        k = 1 - math.exp(-u * 3.5)
        x = cx + math.cos(a) * v * k; y = cy + math.sin(a) * v * k * 0.8 + 60 * u * u
        rr = boy * r.uniform(0.6, 1.6) * (0.5 + 1.6 * k)
        cv2.circle(kat, (int(x / 4), int(y / 4)), int(rr / 4), float(r.uniform(0.25, 0.6)), -1)
    kat = cv2.GaussianBlur(kat, (0, 0), 9)
    g = np.clip(kat * (1 - u / omur) * 1.3, 0, 0.85)
    g = cv2.resize((g * 255).astype(np.uint8), (img.shape[1], img.shape[0]))
    r3 = np.empty_like(img); r3[:] = renk
    g3 = cv2.merge([g, g, g])
    img[:] = cv2.add(cv2.multiply(img, 255 - g3, scale=1 / 255), cv2.multiply(r3, g3, scale=1 / 255))


# ---------------- 1) duvar ----------------
def s_duvar(t0, t1):
    A, Aa = oku('duvar'); B, Ba = oku('delik'); H_, Ha = oku('balyoz')
    zemin_ = np.full_like(A, (4, 3, 3))
    A = ustune(zemin_, A, Aa); B = ustune(zemin_, B, Ba)
    polis = [cv2.convexHull(np.array(p, np.float32)).astype(np.int32) for p in json.load(open(f'{IS}/plate/taslar.json'))]
    hepsi = np.concatenate(polis)
    bx0, by0 = hepsi[:, 0, :].min(0); bx1, by1 = hepsi[:, 0, :].max(0)
    ix, iy = (bx0 + bx1) / 2, by0 + (by1 - by0) * 0.42
    delik_mask = np.zeros((PH, PW), np.uint8)
    for p in polis:
        cv2.fillConvexPoly(delik_mask, p, 255)
    delik_mask = cv2.morphologyEx(delik_mask, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    r = np.random.default_rng(4)
    taslar = []
    for p in polis:
        x, y, w, h = cv2.boundingRect(p)
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, p - (x, y), 255, cv2.LINE_AA)
        rgb = cv2.multiply(A[y:y + h, x:x + w], cv2.merge([m, m, m]), scale=1 / 255)
        cx, cy = x + w / 2, y + h / 2
        d = math.hypot(cx - ix, cy - iy)
        taslar.append(dict(rgb=rgb, a=m, cx=cx, cy=cy, gecik=d / 2600 + r.uniform(0, 0.07),
                           vx=(cx - ix) * r.uniform(0.5, 1.5) + r.uniform(-90, 90), vy=r.uniform(-420, 60),
                           om=r.uniform(-260, 260), taban=r.uniform(by1 - 30, by1 + 190), buyu=r.uniform(0.05, 0.45)))
    taslar.sort(key=lambda s: s['taban'])
    catlaklar = []
    for k in range(9):
        a = k / 9 * 6.283 + r.uniform(-0.3, 0.3); x, y = ix, iy; pts = [(x, y)]
        for i in range(12):
            a += r.uniform(-0.7, 0.7); L = r.uniform(28, 62)
            x += math.cos(a) * L; y += math.sin(a) * L; pts.append((x, y))
        catlaklar.append(np.array(pts, np.int32))
    toz = Toz(120, (110, 175, 235), (14, -9), 8, buyuk=0.10, guc=0.42)

    def catlak(img, t):
        n = 2.2 if t < CARPMA[0] else 2.2 + 6 * sm(CARPMA[0], CARPMA[0] + 0.08, t) + 4 * sm(CARPMA[1], CARPMA[1] + 0.08, t)
        kat = np.zeros((PH, PW), np.uint8)
        adet = 3 if t < CARPMA[0] else 9
        for c in catlaklar[:adet]:
            cv2.polylines(kat, [c[:int(min(n, len(c)))]], False, 255, 6 if t < CARPMA[1] else 10, cv2.LINE_AA)
        kat = cv2.bitwise_and(kat, delik_mask)
        isik = cv2.GaussianBlur(cv2.resize(kat, (PW // 4, PH // 4)), (0, 0), 6)
        isik = cv2.resize(isik, (PW, PH))
        k = 1.2 + 0.25 * math.sin(t * 23) + 1.0 * sm(CARPMA[1], YIKILIS, t)
        img[:] = cv2.add(img, cv2.merge([cv2.convertScaleAbs(isik, alpha=0.18 * k), cv2.convertScaleAbs(isik, alpha=0.6 * k), cv2.convertScaleAbs(isik, alpha=1.15 * k)]))
        koyu = cv2.dilate(kat, np.ones((7, 7), np.uint8))
        img[:] = cv2.subtract(img, cv2.merge([cv2.convertScaleAbs(koyu, alpha=0.55)] * 3))
        ince = cv2.erode(kat, np.ones((3, 3), np.uint8))
        img[:] = cv2.add(img, cv2.merge([cv2.convertScaleAbs(ince, alpha=0.25), cv2.convertScaleAbs(ince, alpha=0.6), cv2.convertScaleAbs(ince, alpha=0.95)]))

    # balyoz: sapın ucu (sprite) -> pivot (plaka)
    piv_s = (594.0, 1541.0); L_s = 933.0
    pivot = (ix + 300, iy + 730)
    olc = math.hypot(300, 730) / L_s
    vur = math.degrees(math.atan2(300, 730))

    def aci_olcek(t):
        a, b = CARPMA
        if t < a:
            k = (t / a) ** 2.2
            return lerp(-8, vur, k), lerp(1.15, 1.0, k)
        if t < b - 0.22:
            k = sm(a, b - 0.22, t)
            return lerp(vur, -20, k), lerp(1.0, 1.2, k)
        if t < b:
            k = ((t - (b - 0.22)) / 0.22) ** 2.0
            return lerp(-20, vur, k), lerp(1.2, 1.0, k)
        k = sm(b + 0.05, YIKILIS, t)
        return lerp(vur, -55, k), lerp(1.0, 1.35, k)

    def balyoz(img, t):
        if t > YIKILIS + 0.1:
            return
        dus = 900 * sm(YIKILIS - 0.25, YIKILIS + 0.1, t)
        hizli = abs(aci_olcek(t)[0] - aci_olcek(max(t - 1 / 60, 0))[0]) > 2.5
        ornek = [(t - 0.022, 0.35), (t - 0.011, 0.55), (t, 1.0)] if hizli else [(t, 1.0)]
        for tt, al in ornek:
            aci, k = aci_olcek(max(tt, 0))
            M = cv2.getRotationMatrix2D(piv_s, aci, olc * k)
            M[0, 2] += pivot[0] - piv_s[0]; M[1, 2] += pivot[1] - piv_s[1] + dus
            yapistir(img, H_, Ha, M, al)

    def f(t, u):
        if t < YIKILIS:
            img = A.copy()
            catlak(img, t)
        else:
            img = B.copy()
            du = t - YIKILIS
            for s in taslar:
                q = max(du - s['gecik'], 0)
                G = 3400.0
                vy, y0 = s['vy'], s['cy']
                dus_t = (-vy + math.sqrt(max(vy * vy + 2 * G * max(s['taban'] - y0, 0), 0))) / G
                qq = min(q, dus_t)
                x = s['cx'] + s['vx'] * qq; y = y0 + vy * qq + 0.5 * G * qq * qq
                aci = s['om'] * qq
                k = 1 + s['buyu'] * min(qq / max(dus_t, 0.01), 1)
                h, w = s['a'].shape
                M = cv2.getRotationMatrix2D((w / 2, h / 2), aci, k)
                M[0, 2] += x - w / 2; M[1, 2] += y - h / 2
                kalin = 26 * min(qq * 6, 1)
                for j in (3, 2, 1):
                    Mk = M.copy(); Mk[0, 2] += kalin * j / 3 * 0.5; Mk[1, 2] += kalin * j / 3
                    yapistir(img, cv2.convertScaleAbs(s['rgb'], alpha=0.30 + 0.05 * j), s['a'], Mk)
                yapistir(img, s['rgb'], s['a'], M)
        for i, tc in enumerate(CARPMA):
            kivilcim(img, t, tc, ix, iy, 70, seed=i + 1)
            toz_bulutu(img, t, tc, ix, iy, 16, 200 + 90 * i, 0.8, (120, 150, 185), i + 2, 45)
        toz_bulutu(img, t, YIKILIS, ix, by1 - 260, 40, 520, 1.5, (105, 140, 180), 9, 80)
        balyoz(img, t)
        toz.ciz(img, t)
        # kamera: sarsıntı + deliğe dalış
        dal = sm(1.85, t1 + 0.05, t) ** 1.6
        z = 1.0 + 0.07 * sm(0, YIKILIS, t) + 1.9 * dal
        sx = sy = 0
        for tc, g in ((CARPMA[0], 26), (CARPMA[1], 34), (YIKILIS, 46)):
            a, b = sarsinti(t, tc, g); sx += a; sy += b
        hx, hy = ix, iy + 120
        cx = lerp(PW / 2, hx, sm(1.6, t1, t)); cy = lerp(PH / 2, hy, sm(1.6, t1, t))
        s = z * W / PW * 1.035
        M = np.array([[s, 0, W / 2 - s * cx + sx], [0, s, H / 2 - s * cy + sy]], np.float32)
        out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
        fl = sm(t1 - 0.22, t1, t)
        if fl > 0:
            out = cv2.add(out, (int(40 * fl), int(110 * fl), int(190 * fl), 0))
        return out, ICERI
    return f


# ---------------- 2) yeraltı salonu ----------------
def yaklas(z, x, y):
    Px, Py = x * W - W / 2, y * H - H / 2
    return dict(z=z, px=Px * (1 - 1 / z), py=Py * (1 - 1 / z))


def s_sehir(t0, t1):
    def h(t, u):
        k = sm(t0, t1 - 0.45, t)
        return dict(yaklas(lerp(1.55, 1.03, k), 0.5, lerp(0.75, 0.5, k)), d=lerp(1.6, -0.2, k), tx=0.25 * (u - 0.5))

    def ek(img, t, u):
        a = 1 - sm(t0, t0 + 0.3, t)
        if a > 0:
            img[:] = cv2.add(img, (int(40 * a), int(110 * a), int(190 * a), 0))
    return ic('sehir', 40, h, t0, zmin=6, toz=160, seed=12, ek=ek, titre_guc=1.1)


# ---------------- 3) Kapadokya 1963 ----------------
C_KAPA = ((0.0, -17.0, 4.2), (0.0, 8.0, 4.5), 34)
BATIM = dict(ufuk_r=(110, 172, 250), orta_r=(128, 122, 190), ust_r=(118, 66, 40), bulut_koyu=(96, 72, 122), bulut_acik=(150, 188, 250), yogun=0.45, hiz=2.0)
GECE_GOK = dict(ufuk_r=(120, 68, 48), orta_r=(68, 32, 24), ust_r=(30, 11, 8), bulut_koyu=(52, 28, 26), bulut_acik=(128, 88, 96), yogun=0.40, hiz=1.6)


def s_kapa(t0, t1):
    def h(t, u):
        return dict(yaklas(1.02 + 0.30 * sm(0, 1, u) ** 1.5, 0.5, 0.66), d=2.2 * u, tx=0.5 * (u - 0.5))
    return dis('kapadokya', C_KAPA, dict(gunes=(W * 0.18, 0.10, (150, 215, 255), 1.2), **BATIM), h, t0, sis=((125, 160, 215), 30, 130, 0.6), zmin=9,
               toz=((70, (110, 180, 245), (60, -10), 4), dict(y0=900, guc=0.4)))


# ---------------- 4-5) kesit ----------------
CW, CH = 1912, 3400
YUZ = 620
DIP = 3060


def _kesit():
    r = np.random.default_rng(6)
    yy = np.arange(CH, dtype=np.float32)[:, None]
    gok = np.zeros((CH, CW, 3), np.uint8)
    k = np.clip(yy / YUZ, 0, 1)[..., None]
    gok[:] = (np.array((90, 45, 30), np.float32) * (1 - k) + np.array((120, 170, 245), np.float32) * k).astype(np.uint8)
    doku = cv2.resize(fbm_tex(512, 21), (CW, CH)); ince = cv2.resize(r.random((CH // 5, CW // 5)).astype(np.float32), (CW, CH))
    der = np.clip((yy - YUZ) / (CH - YUZ), 0, 1)
    ust_ = np.array((58, 98, 148), np.float32); alt_ = np.array((24, 40, 70), np.float32)
    toprak = ust_ + (alt_ - ust_) * der[..., None]
    katman = np.sin((yy - 40 * doku) / 55.0 + doku * 5) * 0.10
    toprak = toprak * (0.80 + 0.40 * doku + katman + 0.16 * (ince - 0.5))[..., None]
    img = np.where((yy >= YUZ)[..., None], np.clip(toprak, 0, 255).astype(np.uint8), gok)
    img = np.ascontiguousarray(img)
    del toprak, katman, doku, ince
    for _ in range(900):
        x = int(r.integers(0, CW)); y = int(r.uniform(YUZ + 30, CH - 10)); s = int(r.integers(4, 16)); ton = r.uniform(0.6, 1.5)
        cv2.ellipse(img, (x, y), (s, int(s * 0.7)), float(r.uniform(0, 180)), 0, 360, (int(55 * ton), int(82 * ton), int(110 * ton)), -1, cv2.LINE_AA)
    cv2.line(img, (0, YUZ), (CW, YUZ), (60, 120, 180), 12, cv2.LINE_AA)
    # yüzeyde peri bacaları ve evler
    for x, h, w in ((150, 300, 90), (330, 210, 70), (1520, 260, 80), (1720, 340, 100), (1860, 190, 60), (500, 150, 55)):
        cv2.fillPoly(img, [np.array([(x - w, YUZ), (x - w * 0.32, YUZ - h), (x + w * 0.32, YUZ - h), (x + w, YUZ)], np.int32)], (78, 128, 182), cv2.LINE_AA)
        cv2.fillPoly(img, [np.array([(x - w * 0.55, YUZ - h + 8), (x, YUZ - h - w * 0.9), (x + w * 0.55, YUZ - h + 8)], np.int32)], (30, 52, 86), cv2.LINE_AA)
    for x, w, h in ((700, 130, 110), (850, 100, 160), (1180, 150, 100), (1340, 90, 130)):
        cv2.rectangle(img, (x, YUZ - h), (x + w, YUZ), (70, 118, 170), -1)
        cv2.rectangle(img, (x + w // 3, YUZ - h + 25), (x + w // 3 + 28, YUZ - h + 58), (90, 200, 255), -1)
    bos = (22, 38, 66); kenar = (90, 150, 215)
    odalar = []

    def oda(cx, taban, w, h):
        p = cv2.ellipse2Poly((int(cx), int(taban - h * 0.45)), (int(w / 2), int(h * 0.55)), 0, 180, 360, 6)
        p = np.vstack([p, [(int(cx + w / 2), int(taban)), (int(cx - w / 2), int(taban))]]).astype(np.int32)
        cv2.fillPoly(img, [p], bos, cv2.LINE_AA)
        cv2.polylines(img, [p], True, kenar, 6, cv2.LINE_AA)
        odalar.append((cx, taban, w, h))

    katlar = []
    for i in range(8):
        taban = YUZ + 260 + i * 305
        xs = []
        x = 300 + r.uniform(0, 120) + (i % 2) * 90
        while x < CW - 330:
            w = r.uniform(170, 300); h = r.uniform(130, 190)
            xs.append((x + w / 2, w, h)); x += w + r.uniform(45, 110)
        katlar.append((taban, xs))
    for taban, xs in katlar:
        cv2.line(img, (int(xs[0][0]), taban - 40), (int(xs[-1][0]), taban - 40), bos, 66, cv2.LINE_AA)
    for i, (taban, xs) in enumerate(katlar[:-1]):
        for j in (int(r.integers(0, len(xs))), int(r.integers(0, len(xs)))):
            x = xs[j][0]; x2 = x + r.uniform(-150, 150)
            cv2.line(img, (int(x), taban - 40), (int(x2), katlar[i + 1][0] - 40), kenar, 52, cv2.LINE_AA)
            cv2.line(img, (int(x), taban - 40), (int(x2), katlar[i + 1][0] - 40), bos, 40, cv2.LINE_AA)
    for taban, xs in katlar:
        for cx, w, h in xs:
            oda(cx, taban, w, h)
    cv2.rectangle(img, (734, YUZ - 4), (786, YUZ + 225), bos, -1)
    for x in (734, 786):
        cv2.line(img, (x, YUZ - 4), (x, YUZ + 190), (90, 150, 215), 6, cv2.LINE_AA)
    for k in range(5):
        cv2.line(img, (734, YUZ + 30 + k * 36), (786, YUZ + 30 + k * 36), (60, 110, 165), 7, cv2.LINE_AA)
    for cx, tb, w, h in odalar:
        for i in range(int(r.integers(1, 4))):
            x = int(cx + r.uniform(-w * 0.34, w * 0.34)); b = int(r.integers(14, 24))
            cv2.ellipse(img, (x, int(tb - b - 4)), (int(b * 0.75), b), 0, 0, 360, (45, 85, 165), -1, cv2.LINE_AA)
            cv2.rectangle(img, (x - b // 4, int(tb - 2 * b - 10)), (x + b // 4, int(tb - 2 * b + 2)), (45, 85, 165), -1)
    # havalandırma bacası
    cv2.rectangle(img, (1010, YUZ - 14), (1070, DIP), bos, -1)
    cv2.line(img, (1010, YUZ - 14), (1010, DIP), kenar, 6); cv2.line(img, (1070, YUZ - 14), (1070, DIP), kenar, 6)
    cv2.ellipse(img, (1040, DIP), (90, 36), 0, 0, 360, (150, 90, 30), -1, cv2.LINE_AA)
    return img, odalar


def _kisi_ciz(img, x, y, s, renk):
    cv2.circle(img, (int(x), int(y - 34 * s)), int(9 * s), renk, -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(x), int(y)), (int(14 * s), int(26 * s)), 0, 180, 360, renk, -1, cv2.LINE_AA)


def s_kesit(t0, t1):
    taban, odalar = _kesit()
    r = np.random.default_rng(14)
    lamba = [(cx + r.uniform(-w * 0.3, w * 0.3), tb - h * 0.55) for cx, tb, w, h in odalar]
    kisiler = []
    for cx, tb, w, h in odalar:
        for i in range(int(w // 46)):
            kisiler.append((cx - w / 2 + 30 + i * 44 + r.uniform(-8, 8), tb - 6, r.uniform(0.85, 1.25), r.uniform(0, 1), int(r.integers(0, 3))))
    renkler = [(120, 210, 255), (90, 170, 255), (190, 235, 255)]

    def f(t, u):
        img = taban.copy()
        for i, (x, y) in enumerate(lamba):
            k = 0.8 + 0.2 * math.sin(t * 11 + i)
            cv2.circle(img, (int(x), int(y)), 11, (int(60 * k), int(190 * k), int(255 * k)), -1, cv2.LINE_AA)
        dolu = sm(9.95, 11.4, t)
        for x, y, s, sira, c in kisiler:
            if sira < dolu:
                _kisi_ciz(img, x, y, s * (1.0 + 0.5 * (1 - min((dolu - sira) * 8, 1))), renkler[c])
        isik = cv2.resize(img, (CW // 8, CH // 8), interpolation=cv2.INTER_AREA)
        isik = cv2.subtract(isik, (110, 160, 200, 0))
        isik = cv2.GaussianBlur(isik, (0, 0), 3)
        img = cv2.add(img, cv2.resize(isik, (CW, CH)))
        if t < 9.9:
            # dibe doğru kayan kamera
            k = sm(t0 + 0.1, 9.35, t)
            cy = lerp(720, DIP - 520, k); cx = CW / 2; s = 1.0 + 0.06 * (1 - sm(0, 0.25, t - t0))
        else:
            k = sm(9.9, 10.6, t)
            cy = lerp(DIP - 520, CH / 2, k); cx = CW / 2
            s = lerp(1.0, H / CH * 1.02, k) + 0.04 * sm(10.6, t1, t)
        M = np.array([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]], np.float32)
        return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), GUN
    return f


# ---------------- 6) taş kapı ----------------
def s_kapi(t0, t1):
    kor = Plaka('koridor', 40, zmin=4); cer = Plaka('cerceve', 40, zmin=4); deg = Plaka('degirmen', 40, zmin=4)
    D, Da = oku('degirmen')
    R = 1.55 / 7.02 * 2347; CX, CY = 594.0, 1192.0
    siyah = np.full((H, W, 3), (4, 3, 3), np.uint8)
    toz = Toz(120, (110, 175, 235), (14, -9), 31, buyuk=0.10, guc=0.45)
    BAS, BIT = 12.3, 13.9

    def f(t, u):
        k = min(max((t - BAS) / (BIT - BAS), 0), 1)
        k = k ** 1.7
        dx = -960 * (1 - k)
        if t >= BIT:
            dx = -22 * math.exp(-(t - BIT) * 9) * abs(math.sin((t - BIT) * 22))
        sx = sy = 0
        for tc, g in ((t0, 8), (BIT, 30)):
            a, b = sarsinti(t, tc, g); sx += a; sy += b
        if BAS < t < BIT:
            sx += 3.5 * math.sin(t * 90); sy += 3 * math.sin(t * 71)
        z = 1.04 + 0.16 * sm(t0, t1, t) + 0.06 * (1 - sm(0, 0.25, t - t0))
        kw = dict(z=z, px=sx, py=sy)
        m = kor.harita(d=0.3 * u, **kw)
        img = ustune(siyah, rm(kor.rgb, m), rm(kor.a, m))
        titre = 0.8 + 0.2 * math.sin(t * 17) * math.sin(t * 6)
        img = cv2.add(img, cv2.convertScaleAbs(rm(kor.isik, m), alpha=titre))
        M = cv2.getRotationMatrix2D((CX, CY), -dx / R * 57.3, 1.0); M[0, 2] += dx
        d_rgb = cv2.warpAffine(D, M, (PW, PH)); d_a = cv2.warpAffine(Da, M, (PW, PH))
        md = deg.harita(**kw)
        img = ustune(img, rm0(d_rgb, md), rm0(d_a, md))
        mc = cer.harita(**kw)
        img = ustune(img, rm0(cer.rgb, mc), rm0(cer.a, mc))
        for i, x in enumerate((200, 470, 760, 920)):
            toz_bulutu(img, t, BIT, x, 1500 - 40 * (i % 2), 9, 190, 1.0, (105, 140, 180), 20 + i, 45)
        toz_bulutu(img, t, BAS + 0.2, 240, 1500, 8, 150, 1.4, (100, 135, 175), 27, 35)
        toz.ciz(img, t)
        return img, ICERI
    return f


# ---------------- 7) gece: yaklaşanlar ----------------
def _asker(kalkan, yon):
    S = 4
    im = np.zeros((560 * S, 300 * S), np.uint8)
    def P(*p): return (np.array(p, np.float32) * S).astype(np.int32)
    cv2.line(im, tuple(P(228, 10)), tuple(P(196, 556)), 255, 8 * S, cv2.LINE_AA)
    cv2.fillPoly(im, [P((228, 0), (246, 52), (228, 70), (212, 50))], 255, cv2.LINE_AA)
    cv2.ellipse(im, tuple(P(140, 148)), (38 * S, 46 * S), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(im, tuple(P(140, 132)), (46 * S, 44 * S), 0, 180, 360, 255, -1, cv2.LINE_AA)
    cv2.fillPoly(im, [P((134, 62), (150, 62), (152, 100), (132, 100))], 255, cv2.LINE_AA)
    cv2.ellipse(im, tuple(P(142, 72)), (44 * S, 16 * S), -12, 180, 360, 255, -1, cv2.LINE_AA)
    cv2.fillPoly(im, [P((100, 186), (180, 186), (214, 230), (206, 300), (186, 292), (190, 420), (90, 420), (92, 300), (56, 330), (44, 300), (70, 226))], 255, cv2.LINE_AA)
    cv2.line(im, tuple(P(180, 222)), tuple(P(210, 280)), 255, 36 * S, cv2.LINE_AA)
    cv2.fillPoly(im, [P((92, 415), (136, 415), (120, 558), (84, 558))], 255, cv2.LINE_AA)
    cv2.fillPoly(im, [P((146, 415), (190, 415), (200, 558), (164, 558))], 255, cv2.LINE_AA)
    if kalkan:
        cv2.circle(im, tuple(P(84, 300)), 66 * S, 255, -1, cv2.LINE_AA)
    a = cv2.resize(im, (300, 560), interpolation=cv2.INTER_AREA)
    if yon < 0:
        a = a[:, ::-1].copy()
    kenar = cv2.subtract(a, cv2.erode(a, np.ones((5, 5), np.uint8)))
    rgb = np.zeros((560, 300, 3), np.uint8)
    rgb[:] = (10, 8, 10)
    rgb = cv2.multiply(rgb, cv2.merge([a, a, a]), scale=1 / 255)
    isik = cv2.merge([cv2.convertScaleAbs(kenar, alpha=0.10), cv2.convertScaleAbs(kenar, alpha=0.36), cv2.convertScaleAbs(kenar, alpha=0.75)])
    return cv2.add(rgb, isik), a


def s_gece(t0, t1):
    pl = Plaka('kapadokya', C_KAPA[2], sis=((70, 45, 35), 30, 130, 0.55), zmin=9)
    gk = gok_kamera(*C_KAPA, yildiz=340, **GECE_GOK)
    D = np.load(f'{IS}/plate/kapadokya.npy')
    uzak = cv2.resize(((D > 34) & (D < 5e4)).astype(np.uint8) * 255, (PW, PH), interpolation=cv2.INTER_LINEAR)
    r = np.random.default_rng(17)
    mesaleler = [(r.uniform(-0.05, 1.05), r.uniform(0, 1) ** 1.6, r.uniform(0, 1), r.uniform(0, 6.28)) for _ in range(170)]
    askerler = [(_asker(i % 2 == 0, 1), x, y, s, f_) for i, (x, y, s, f_) in enumerate(
        ((90, 1745, 0.86, 0.0), (990, 1760, 0.90, 1.7), (300, 1830, 1.04, 3.1), (790, 1850, 1.08, 4.4), (545, 1960, 1.20, 2.2)))]

    def f(t, u):
        kw = dict(yaklas(1.14 - 0.12 * sm(0, 1, u), 0.5, 0.6), d=-1.2 * u)
        kw['z'] += 0.08 * (1 - sm(0, 0.25, t - t0))
        sx, sy = sarsinti(t, t0, 10); kw['px'] += sx; kw['py'] += sy
        m = pl.harita(**kw)
        sky = gk.kare(t)
        img = ustune(sky, rm(pl.rgb, m), rm(pl.a, m))
        img = cv2.add(img, cv2.convertScaleAbs(rm(pl.isik, m), alpha=0.9))
        kat = np.zeros_like(img)
        gelen = sm(t0 + 0.1, t0 + 3.2, t)
        for x, der, sira, faz in mesaleler:
            if sira > 0.12 + 0.88 * gelen:
                continue
            px = x * W + (0.5 - x) * 130 * u
            py = 1005 + 175 * der + 2.5 * math.sin(t * 8 + faz)
            g = 0.65 + 0.35 * math.sin(t * 13 + faz * 3)
            nokta(kat, px, py, 1 + int(der * 2.4), (50, 150, 255), g)
            nokta(kat, px, py - 3, 0 + int(der > 0.6), (190, 235, 255), g)
        maske = rm(uzak, m)
        kat = cv2.multiply(kat, cv2.merge([maske, maske, maske]), scale=1 / 255)
        kat = cv2.add(kat, cv2.GaussianBlur(kat, (0, 0), 6))
        img = cv2.add(img, kat)
        for (rgb, a), x, y, s, faz in askerler:
            yuk = 420 * (1 - sm(t0 + 0.15, t0 + 1.2, t - faz * 0.05))
            bob = 9 * abs(math.sin(t * 3.4 + faz))
            M = np.array([[s, 0, x - 150 * s + 14 * (u - 0.5) * s], [0, s, y - 560 * s + yuk - bob]], np.float32)
            yapistir(img, rgb, a, M)
        return img, SICAK
    return f


SAHNE = [('01', 0.0, s_duvar), ('02', 2.35, s_sehir), ('03', 4.75, s_kapa), ('04', 7.30, s_kesit), ('05', 12.0, s_kapi), ('06', 14.85, s_gece)]


def sayac(a, b, y, hedef, sure_, birim, renk=ALTIN, adim=1):
    def f(img, t):
        if not a <= t < b:
            return
        n = int(round(hedef * sm(a, a + sure_, t) / adim)) * adim
        if n not in f.o:
            f.o[n] = yazi([(f'{n:,}'.replace(',', '.'), ANTON, 240, renk, 11), (birim, ANTON, 120, BEYAZ, 8)], aralik=0)
        koy(img, f.o[n], W / 2, y, 1.0 + 0.3 * (1 - sm(0, 0.2, t - a)), 1 - sm(b - 0.12, b, t))
    f.o = {}
    return f


YAZILAR = [
    etiket(0.0, 2.30, [('EVİNİN DUVARINI', ANTON, 132, BEYAZ, 9), ('YIKTI...', ANTON, 230, ALTIN, 11)], 330),
    etiket(2.42, 4.75, [('ARKASINDAN', ANTON, 104, BEYAZ, 8), ('KOCA BİR ŞEHİR', ANTON, 128, ALTIN, 9), ('ÇIKTI!', ANTON, 156, ALTIN, 10)], 290),
    etiket(4.87, 7.30, [('1963', ANTON, 290, ALTIN, 12), ('DERİNKUYU', ANTON, 160, BEYAZ, 9), ('NEVŞEHİR', POP, 58, BEYAZ, 6)], 430),
    sayac(7.40, 9.95, 330, 85, 1.9, 'METRE DERİNDE'),
    sayac(10.00, 12.0, 330, 20000, 1.4, 'KİŞİLİK ŞEHİR', adim=500),
    etiket(12.05, 13.20, [('DEV TAŞ', ANTON, 180, BEYAZ, 10), ('KAPILAR', ANTON, 220, ALTIN, 11)], 320),
    etiket(13.24, 14.85, [('SADECE', ANTON, 130, BEYAZ, 9), ('İÇERİDEN', ANTON, 220, ALTIN, 11), ('KAPANIYOR', ANTON, 130, BEYAZ, 9)], 340),
    etiket(14.90, SURE, [('KİMDEN', ANTON, 220, BEYAZ, 11), ('SAKLANIYORLARDI?', ANTON, 128, ALTIN, 10)], 340),
    etiket(16.67, SURE, [('YORUMLARA YAZ!', ANTON, 138, SARI, 10)], 800),
]

altyazi = Altyazi(ALT, 16.6, KAYDIR)

if __name__ == '__main__':
    os.makedirs(f'{IS}/out', exist_ok=True); os.makedirs(f'{IS}/prev', exist_ok=True)
    tek = [a for a in sys.argv[2:] if a.startswith('--t=')]
    calistir(SAHNE, YAZILAR, altyazi, SURE, f'{IS}/prev' if tek else f'{IS}/out', sys.argv[2:])

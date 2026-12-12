# Seri videolar için ortak parçalar: anlatım zamanları, otomatik altyazı, plaka yardımcıları, cairo çizimi, çalıştırma.
import os, sys, math, json, subprocess
import cairocffi as cairo
from kurgu import *

KAYDIR = 0.15
PW, PH = 1188, 2112
MOTOR = os.path.dirname(os.path.abspath(__file__))


class Is:
    """iş klasörü + anlatım zamanları (video zamanı)"""
    def __init__(s, yol):
        s.yol = yol
        KLASOR['plaka'] = f'{yol}/plate'
        s.k = json.load(open(f'{yol}/kelimeler.json'))
        s.son = s.k[-1][2] + KAYDIR
        s.sure = round((s.son + 1.7) * FPS) / FPS

    def t(s, kel, n=0, pay=0.12):
        """n. 'kel' kelimesinin video zamanı (sahne kesmesi için biraz önce)"""
        return round((([b for w, b, _ in s.k if w == kel][n]) + KAYDIR - pay) * FPS) / FPS

    def altyazi(s, degistir=(), y=1455):
        k = [list(x) for x in s.k]
        for eski, yeni in degistir:
            e = eski.split()
            for i in range(len(k) - len(e) + 1):
                if [x[0] for x in k[i:i + len(e)]] == e:
                    k[i:i + len(e)] = [[yeni, k[i][1], k[i + len(e) - 1][2]]]
                    break
            else:
                raise ValueError('altyazıda bulunamadı: ' + eski)
        alt = Altyazi([], s.son + 0.35, KAYDIR, y=y)
        grup = []
        for i, (w, b, _) in enumerate(k):
            grup.append((w.replace(' ', '\u00a0'), b))
            uzun = len(' '.join(x for x, _ in grup)) + (len(k[i + 1][0]) if i + 1 < len(k) else 0)
            if w[-1] in '.,!?' or len(grup) >= 3 or uzun > 20 or i == len(k) - 1:
                alt.p.append(([x for x, _ in grup], [z + KAYDIR for _, z in grup])); grup = []
        return alt


# ---------------- plaka yardımcıları ----------------
def oku(yol, ad, boyut=None):
    """premultiplied BGR + alfa"""
    im = cv2.imread(f'{yol}/plate/{ad}.png', cv2.IMREAD_UNCHANGED)
    assert im is not None, ad
    if boyut is None and os.path.exists(f'{yol}/plate/{ad}.npy') and im.shape[0] < 1000:
        boyut = (PW, PH)
    if boyut:
        im = cv2.resize(im, boyut, interpolation=cv2.INTER_CUBIC)
    a = im[..., 3].copy()
    return cv2.multiply(im[..., :3], cv2.merge([a, a, a]), scale=1 / 255), a


def kirp(rgb, a, pay=6):
    """saydam kenarları at (küçük sprite)"""
    ys, xs = np.nonzero(a > 4)
    y0, y1 = max(ys.min() - pay, 0), ys.max() + pay + 1
    x0, x1 = max(xs.min() - pay, 0), xs.max() + pay + 1
    return rgb[y0:y1, x0:x1].copy(), a[y0:y1, x0:x1].copy()


def yapistir(img, rgb, a, M, alfa=1.0):
    """rgb/a (premultiplied) M dönüşümüyle img üstüne"""
    h, w = a.shape
    pts = cv2.transform(np.array([[[0, 0], [w, 0], [w, h], [0, h]]], np.float32), M)[0]
    x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, img.shape[1]), min(y1, img.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    M2 = np.array(M, np.float32).copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    c = cv2.warpAffine(rgb, M2, (x1 - x0, y1 - y0)); m = cv2.warpAffine(a, M2, (x1 - x0, y1 - y0))
    if alfa < 0.99:
        c = cv2.convertScaleAbs(c, alpha=alfa); m = cv2.convertScaleAbs(m, alpha=alfa)
    roi = img[y0:y1, x0:x1]
    roi[:] = ustune(roi, c, m)


def sprite(img, rgb, a, cx, cy, olcek=1.0, aci=0.0, alfa=1.0, merkez=None):
    """sprite'ın merkezini (cx, cy) noktasına koyar"""
    h, w = a.shape
    mx, my = merkez or (w / 2, h / 2)
    M = cv2.getRotationMatrix2D((mx, my), aci, olcek)
    M[0, 2] += cx - mx; M[1, 2] += cy - my
    yapistir(img, rgb, a, M, alfa)


def yaklas(z, x, y):
    Px, Py = x * W - W / 2, y * H - H / 2
    return dict(z=z, px=Px * (1 - 1 / z), py=Py * (1 - 1 / z))


def kamera(img, z, x=0.5, y=0.5, sx=0.0, sy=0.0, boy=None):
    """büyük bir 2B tuvalden ekrana: z yakınlaştırma, (x, y) tuvalde bakılan oran"""
    h, w = img.shape[:2]
    s = z * max(W / w, H / h)
    cx = min(max(x * w, W / 2 / s), w - W / 2 / s); cy = min(max(y * h, H / 2 / s), h - H / 2 / s)
    M = np.array([[s, 0, W / 2 - s * cx + sx], [0, s, H / 2 - s * cy + sy]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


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


def parlama(img, cx, cy, yaricap, renk, guc=1.0):
    """toplamalı yumuşak ışık halesi (çeyrek çözünürlükte)"""
    qw, qh = W // 8, H // 8
    y, x = np.ogrid[0:qh, 0:qw]
    d2 = ((x * 8 - cx) ** 2 + (y * 8 - cy) ** 2) / float(yaricap ** 2)
    k = np.exp(-d2 * 2.0).astype(np.float32) * guc
    kat = cv2.merge([np.clip(k * c, 0, 255).astype(np.uint8) for c in renk])
    cv2.add(img, cv2.resize(kat, (W, H)), img)


def isik_patlamasi(img, a, renk=(40, 110, 190)):
    if a > 0.01:
        img[:] = cv2.add(img, (int(renk[0] * a), int(renk[1] * a), int(renk[2] * a), 0))


# ---------------- cairo ----------------
def tuval(w=W, h=H, renk=None):
    """(surface, context, numpy BGRA görünümü). renk: (r, g, b) 0-255"""
    buf = np.zeros((h, w, 4), np.uint8)
    srf = cairo.ImageSurface.create_for_data(memoryview(buf).cast('B'), cairo.FORMAT_ARGB32, w, h, w * 4)
    c = cairo.Context(srf)
    if renk:
        rgb(c, renk); c.paint()
    return srf, c, buf


def rgb(c, r, a=1.0):
    c.set_source_rgba(r[0] / 255, r[1] / 255, r[2] / 255, a)


def gecis(c, x0, y0, x1, y1, duraklar):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for p, r in duraklar:
        g.add_color_stop_rgba(p, r[0] / 255, r[1] / 255, r[2] / 255, r[3] if len(r) > 3 else 1)
    c.set_source(g)


def hale(c, x, y, r, renk, a=1.0):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, renk[0] / 255, renk[1] / 255, renk[2] / 255, a)
    g.add_color_stop_rgba(1, renk[0] / 255, renk[1] / 255, renk[2] / 255, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def yol(c, noktalar, kapali=True):
    c.move_to(*noktalar[0])
    for p in noktalar[1:]:
        c.line_to(*p)
    if kapali:
        c.close_path()


def katman(buf):
    """cairo tamponu -> (premultiplied BGR, alfa)"""
    return buf[..., :3].copy(), buf[..., 3].copy()


def koy_katman(img, buf, x=0, y=0):
    h, w = buf.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, img.shape[1]), min(y + h, img.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    l = buf[y0 - y:y1 - y, x0 - x:x1 - x]
    roi = img[y0:y1, x0:x1]
    roi[:] = ustune(roi, l[..., :3], l[..., 3])


def cizim_sahne(cizer):
    """cizer(c, t, u) -> arka planı dahil her kareyi cairo ile çizer"""
    def f(t, u):
        buf = np.zeros((H, W, 4), np.uint8)
        srf = cairo.ImageSurface.create_for_data(memoryview(buf).cast('B'), cairo.FORMAT_ARGB32, W, H, W * 4)
        cizer(cairo.Context(srf), t, u)
        srf.flush()
        return buf[..., :3].copy()
    return f


# ---------------- yazı kalıpları ----------------
def sayac(a, b, y, hedef, sure_, birim, renk=ALTIN, adim=1, buyuk=240, kucuk=120):
    def f(img, t):
        if not a <= t < b:
            return
        n = int(round(hedef * sm(a, a + sure_, t) / adim)) * adim
        if n not in f.o:
            f.o[n] = yazi([(f'{n:,}'.replace(',', '.'), ANTON, buyuk, renk, 11), (birim, ANTON, kucuk, BEYAZ, 8)], aralik=0)
        koy(img, f.o[n], W / 2, y, 1.0 + 0.3 * (1 - sm(0, 0.2, t - a)), 1 - sm(b - 0.12, b, t))
    f.o = {}
    return f


def cagri(a, b, y=800, metin='YORUMLARA YAZ!'):
    return etiket(a, b, [(metin, ANTON, 138, SARI, 10)], y)


def not_(a, b, metin, y=1620):
    """küçük açıklama (ör. 'temsili çizim')"""
    return etiket(a, b, [(metin, POP, 34, BEYAZ, 3)], y)


# ---------------- çalıştırma ----------------
def calis(IS, SAHNE, yazilar, alt, ses_ayar, argv):
    os.makedirs(f'{IS.yol}/out', exist_ok=True); os.makedirs(f'{IS.yol}/prev', exist_ok=True)
    tek = [a for a in argv if a.startswith('--t=')]
    calistir(SAHNE, yazilar, alt, IS.sure, f'{IS.yol}/prev' if tek else f'{IS.yol}/out', argv)
    if tek:
        return
    if not os.path.exists(f'{IS.yol}/out/goruntu.mp4') or argv:
        with open(f'{IS.yol}/out/liste.txt', 'w') as fl:
            for ad, _, _ in SAHNE:
                fl.write(f"file 'sahne_{ad}.mp4'\n")
        if not all(os.path.exists(f'{IS.yol}/out/sahne_{ad}.mp4') for ad, _, _ in SAHNE):
            return
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{IS.yol}/out/liste.txt', '-c', 'copy', f'{IS.yol}/out/goruntu.mp4'], check=True)
    kesmeler = [t0 for _, t0, _ in SAHNE[1:]]
    ayar = dict(sure=IS.sure, kesmeler=kesmeler, **ses_ayar)
    ayar.setdefault('finale', IS.sure - 1.8)
    json.dump(ayar, open(f'{IS.yol}/ses_ayar.json', 'w'), ensure_ascii=False)
    subprocess.run([sys.executable, f'{MOTOR}/ses.py', f'{IS.yol}/ses_ayar.json', IS.yol], check=True)

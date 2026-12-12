# Kurgu motoru: plakalar + 2.5B kamera + gökyüzü/parçacık/yazı/altyazı katmanları -> sahne sahne MP4
import cv2, numpy as np, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(2)
rg = np.random.default_rng(3)


def sm(a, b, x):
    k = min(max((x - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------- gökyüzü ----------------
def fbm_tex(n, seed, okt=6):
    r = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); a = 1.0
    for o in range(okt):
        s = 4 << o
        g = np.pad(r.random((s, s)).astype(np.float32), 2, mode='wrap')
        big = cv2.resize(g, ((s + 4) * n // s, (s + 4) * n // s), interpolation=cv2.INTER_CUBIC)
        off = 2 * n // s
        out += a * big[off:off + n, off:off + n]; a *= 0.55
    out -= out.min(); out /= out.max(); return out


BULUT = fbm_tex(1024, 11)


class Gok:
    """renkler BGR; ufuk: ufuk satırı (piksel); f: odak uzaklığı (piksel)"""
    def __init__(s, ufuk, f, ufuk_r, orta_r, ust_r, bulut_koyu, bulut_acik, yogun=0.5, hiz=1.0, gunes=None, yildiz=0):
        sw, sh = W // 3, H // 3
        xs = (np.arange(sw) * 3 - W / 2) / f; yh = np.arange(sh) * 3
        el = np.clip((ufuk - yh) / f, 0, None)
        k1 = np.clip(el / 0.16, 0, 1)[:, None] ** 0.8; k2 = np.clip((el - 0.16) / 0.45, 0, 1)[:, None]
        c = np.array(ufuk_r, np.float32) * (1 - k1) + np.array(orta_r, np.float32) * k1
        c = c * (1 - k2) + np.array(ust_r, np.float32) * k2
        base = np.repeat(c[:, None, :], sw, 1)
        if gunes:
            gx, gel, renk, sert = gunes
            X, Y = np.meshgrid(np.arange(sw) * 3, yh)
            d = np.hypot(X - gx, Y - (ufuk - gel * f))
            glow = (np.exp(-d / 260) * 0.75 + np.exp(-(d / 60) ** 2) * sert)[..., None]
            base = base + glow * (np.array(renk, np.float32) - base * 0.3)
        s.base = np.clip(base, 0, 255).astype(np.float32)
        inv = 1.0 / (el + 0.07)
        s.mx = (np.outer(inv, xs) * 120).astype(np.float32)
        s.my = np.repeat((inv * 170)[:, None], sw, 1).astype(np.float32)
        s.fade = (np.clip(el / 0.09, 0, 1)[:, None] * np.ones(sw)).astype(np.float32)
        s.koyu = np.array(bulut_koyu, np.float32); s.acik = np.array(bulut_acik, np.float32)
        s.yogun = yogun; s.hiz = hiz
        s.yildiz = Yildiz(yildiz, int(min(ufuk, H) - 120)) if yildiz else None

    def kare(s, t):
        d = t * 9 * s.hiz
        n = cv2.remap(BULUT, s.mx + d, s.my + d * 0.45, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        a = np.clip((n - (1 - s.yogun) * 0.75) * 3.2, 0, 1) * s.fade
        ic = np.clip((n - 0.62) * 3.0, 0, 1)[..., None]
        renk = s.acik * (1 - ic) + s.koyu * ic
        img = s.base + (renk - s.base) * a[..., None]
        img = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        if s.yildiz:
            s.yildiz.ciz(img, t)
        return img


class Yildiz:
    def __init__(s, n, y1):
        r = np.random.default_rng(5)
        s.x = r.integers(4, W - 4, n); s.y = r.integers(4, max(y1, 10), n)
        s.g = r.uniform(0.25, 1.0, n) ** 2; s.faz = r.uniform(0, 6.28, n); s.hz = r.uniform(1.0, 4.0, n)
        s.r = np.where(r.random(n) < 0.06, 3, np.where(r.random(n) < 0.3, 2, 1))

    def ciz(s, img, t):
        for x, y, g, faz, hz, r in zip(s.x, s.y, s.g, s.faz, s.hz, s.r):
            k = g * (0.7 + 0.3 * math.sin(t * hz + faz))
            cv2.circle(img, (int(x), int(y)), int(r), (int(255 * k), int(240 * k), int(225 * k)), -1, cv2.LINE_AA)


def egim(pos, hedef):
    d = np.subtract(hedef, pos); return math.atan2(d[2], math.hypot(d[0], d[1]))


def gok_kamera(pos, hedef, lens, **kw):
    f = lens / 36 * H
    return Gok(H / 2 + f * math.tan(egim(pos, hedef)), f, **kw)


# ---------------- plaka ----------------
def isiklar(rgb, esik=222, guc=0.55, yaricap=28):
    k = cv2.resize(rgb, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(k, cv2.COLOR_BGR2GRAY)
    m = np.clip((g.astype(np.float32) - esik) / (255 - esik), 0, 1)
    b = k.astype(np.float32) * m[..., None]
    b = cv2.GaussianBlur(b, (0, 0), yaricap / 4) * 1.6 + cv2.GaussianBlur(b, (0, 0), yaricap) * 2.2
    b = np.clip(b * guc, 0, 255).astype(np.uint8)
    return cv2.resize(b, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)


_x = (np.arange(W // 2) * 2 + 1 - W / 2).astype(np.float32)
_y = (np.arange(H // 2) * 2 + 1 - H / 2).astype(np.float32)
GRID = np.meshgrid(_x, _y)
KLASOR = {'plaka': '.'}


class Plaka:
    def __init__(s, ad, lens, sis=None, zmin=0.3):
        p = KLASOR['plaka']
        im = cv2.imread(f'{p}/{ad}.png', cv2.IMREAD_UNCHANGED)
        assert im is not None, ad
        if im.shape[0] < 1000:  # ön izleme plakası
            im = cv2.resize(im, (1188, 2112), interpolation=cv2.INTER_CUBIC)
        s.h, s.w = im.shape[:2]
        rgb = im[..., :3].copy(); a = im[..., 3].copy()
        D = np.load(f'{p}/{ad}.npy')
        Dy = np.where(D > 5e4, 1e5, D).astype(np.float32)
        yakin = cv2.erode(Dy, np.ones((3, 3), np.uint8), iterations=2)
        if sis:
            renk, basla, mesafe, enfazla = sis
            Df = cv2.resize(yakin, (s.w, s.h), interpolation=cv2.INTER_LINEAR)
            f_ = (1 - np.exp(-np.clip(Df - basla, 0, None) / mesafe)) * enfazla
            f8 = cv2.merge([(f_ * 255).astype(np.uint8)] * 3)
            kat = np.empty_like(rgb); kat[:] = renk
            rgb = cv2.add(cv2.multiply(rgb, 255 - f8, scale=1 / 255), cv2.multiply(kat, f8, scale=1 / 255))
        s.a = a
        s.rgb = cv2.multiply(rgb, cv2.merge([a, a, a]), scale=1 / 255)
        s.isik = isiklar(s.rgb)
        inv = 1.0 / np.maximum(yakin, zmin); inv[yakin > 5e4] = 0
        s.inv = cv2.GaussianBlur(cv2.resize(inv.astype(np.float32), (W // 2, H // 2), interpolation=cv2.INTER_LINEAR), (0, 0), 16)
        s.f = lens / 36 * s.h

    def harita(s, z=1.0, px=0.0, py=0.0, d=0.0, tx=0.0, ty=0.0):
        k = s.h / H
        hw, hh = W // 2, H // 2
        X, Y = GRID
        rx = (X * k / z + px * k).astype(np.float32); ry = (Y * k / z + py * k).astype(np.float32)
        sx, sy = rx, ry
        if d or tx or ty:
            for _ in range(3):
                u = ((sx + s.w / 2) / s.w * hw - 0.5).astype(np.float32); v = ((sy + s.h / 2) / s.h * hh - 0.5).astype(np.float32)
                inv = cv2.remap(s.inv, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                g = 1 - 0.24 * np.tanh(d * inv / 0.24)
                pl_ = 0.05 * s.w
                sx = rx * g + pl_ * np.tanh(s.f * tx * inv / pl_); sy = ry * g - pl_ * np.tanh(s.f * ty * inv / pl_)
        mx = cv2.resize(sx + s.w / 2 - 0.5, (W, H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(sy + s.h / 2 - 0.5, (W, H), interpolation=cv2.INTER_LINEAR)
        return mx, my


def rm(img, m):
    return cv2.remap(img, m[0], m[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)


def rm0(img, m):
    """tek nesne plakası: kenar dışı saydam"""
    return cv2.remap(img, m[0], m[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def ustune(arka, on_pre, a):
    a3 = cv2.merge([a, a, a])
    return cv2.add(on_pre, cv2.multiply(arka, 255 - a3, scale=1 / 255))


# ---------------- parçacıklar ----------------
def benek(r):
    n = int(r * 6) | 1; y, x = np.mgrid[0:n, 0:n] - n // 2
    return np.exp(-(x * x + y * y) / (r * r)).astype(np.float32)


BENEK = [benek(r) for r in (1.6, 2.4, 3.6, 6, 11, 18)]
_spr = {}


def nokta(img, x, y, boy, renk, lv=1.0):
    """toplamalı yumuşak nokta"""
    key = (boy, renk, int(max(min(lv, 1.0), 0) * 8))
    sp = _spr.get(key)
    if sp is None:
        sp = _spr[key] = cv2.merge([np.clip(BENEK[boy] * renk[c] * key[2] / 8, 0, 255).astype(np.uint8) for c in range(3)])
    n = sp.shape[0]; x0 = int(x) - n // 2; y0 = int(y) - n // 2
    if x0 < 0 or y0 < 0 or x0 + n > W or y0 + n > H:
        return
    roi = img[y0:y0 + n, x0:x0 + n]; cv2.add(roi, sp, roi)


class Toz:
    def __init__(s, n, renk, hiz, seed, y0=0, y1=H, buyuk=0.05, guc=0.5):
        r = np.random.default_rng(seed)
        s.p = np.stack([r.uniform(0, W, n), r.uniform(y0, y1, n)], 1)
        s.v = np.stack([r.uniform(0.6, 1.4, n) * hiz[0] + r.uniform(-12, 12, n), r.uniform(0.6, 1.4, n) * hiz[1] + r.uniform(-10, 10, n)], 1)
        s.i = np.where(r.random(n) < buyuk, r.integers(3, 6, n), r.integers(0, 3, n))
        s.g = r.uniform(0.3, 1.0, n) * guc * np.where(s.i >= 3, 0.35, 1.0)
        s.faz = r.uniform(0, 6.28, n)
        s.renk = renk; s.y0, s.y1 = y0, y1

    def ciz(s, img, t):
        x = (s.p[:, 0] + s.v[:, 0] * t + 18 * np.sin(t * 1.7 + s.faz)) % W
        y = s.y0 + (s.p[:, 1] - s.y0 + s.v[:, 1] * t + 12 * np.sin(t * 2.3 + s.faz)) % (s.y1 - s.y0)
        for k in range(len(x)):
            nokta(img, x[k], y[k], int(s.i[k]), s.renk, s.g[k])


def kuyruklu(img, p0, p1, u, renk=(200, 230, 255), kalin=9, boy=0.35):
    """p0->p1 boyunca ilerleyen kayan yıldız (u: 0..1+)"""
    if u <= 0 or u >= 1 + boy:
        return
    kat = np.zeros((H // 2, W // 2, 3), np.uint8)
    n = 26
    for i in range(n):
        a = u - boy * (1 - i / n); b = u - boy * (1 - (i + 1) / n)
        a, b = min(max(a, 0), 1), min(max(b, 0), 1)
        if b <= a:
            continue
        g = ((i + 1) / n) ** 2
        q0 = (int(lerp(p0[0], p1[0], a) / 2), int(lerp(p0[1], p1[1], a) / 2))
        q1 = (int(lerp(p0[0], p1[0], b) / 2), int(lerp(p0[1], p1[1], b) / 2))
        cv2.line(kat, q0, q1, tuple(int(c * g) for c in renk), max(int(kalin * g / 2), 1), cv2.LINE_AA)
    kat = cv2.add(kat, cv2.GaussianBlur(kat, (0, 0), 7))
    cv2.add(img, cv2.resize(kat, (W, H)), img)
    if u < 1:
        x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
        nokta(img, x, y, 4, renk, 1.0); nokta(img, x, y, 2, (255, 255, 255), 1.0)


def pirilti(img, x, y, u, boy=90):
    """u: 0..1 yıldız parıltısı"""
    if not 0 < u < 1:
        return
    k = math.sin(math.pi * u)
    kat = np.zeros((2 * boy + 1, 2 * boy + 1, 3), np.uint8)
    c = (boy, boy); L = int(boy * 0.9 * k)
    for dx, dy in ((1, 0), (0, 1), (0.45, 0.45), (0.45, -0.45)):
        cv2.line(kat, (int(boy - dx * L), int(boy - dy * L)), (int(boy + dx * L), int(boy + dy * L)), (int(200 * k), int(230 * k), int(255 * k)), 2, cv2.LINE_AA)
    cv2.circle(kat, c, int(5 * k) + 1, (255, 255, 255), -1, cv2.LINE_AA)
    kat = cv2.add(kat, cv2.GaussianBlur(kat, (0, 0), 5))
    x0, y0 = int(x) - boy, int(y) - boy
    if 0 <= x0 and x0 + kat.shape[1] <= W and 0 <= y0 and y0 + kat.shape[0] <= H:
        roi = img[y0:y0 + kat.shape[0], x0:x0 + kat.shape[1]]; cv2.add(roi, kat, roi)


def kivilcim(img, t, t0, x, y, n=90, seed=1):
    u = t - t0
    if not 0 <= u < 0.9:
        return
    r = np.random.default_rng(seed)
    a = r.uniform(-math.pi * 0.95, -math.pi * 0.05, n); v = r.uniform(250, 900, n); om = r.uniform(0.35, 0.9, n)
    for i in range(n):
        if u > om[i]:
            continue
        def yer(q):
            return (x + math.cos(a[i]) * v[i] * q, y + math.sin(a[i]) * v[i] * q + 900 * q * q)
        p0, p1 = yer(max(u - 0.025, 0)), yer(u)
        g = 1 - u / om[i]
        cv2.line(img, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), (int(60 + 120 * g), int(150 + 105 * g), 255), 2 + int(2 * g), cv2.LINE_AA)
    nokta(img, x, y, 5, (60, 170, 255), 1 - u / 0.9)


# ---------------- renk ----------------
def lut(golge=(0, 0, 0), aydin=(0, 0, 0), kontrast=1.06, parlak=1.0, gamma=1.0):
    x = np.linspace(0, 1, 256)
    out = np.zeros((256, 1, 3), np.uint8)
    for c in range(3):
        y = x ** gamma * parlak
        y = y + (y - 0.5) * (kontrast - 1) * np.sin(np.pi * np.clip(y, 0, 1)) * 2
        y = y + golge[c] / 255 * (1 - x) ** 2 + aydin[c] / 255 * x ** 2
        out[:, 0, c] = np.clip(y * 255, 0, 255)
    return out


SICAK = lut(golge=(10, 2, -4), aydin=(-10, 2, 8), kontrast=1.10)
TEAL = lut(golge=(16, 6, -6), aydin=(-14, 0, 10), kontrast=1.12)
ICERI = lut(golge=(9, 3, -2), aydin=(-8, 2, 6), kontrast=1.04, gamma=0.82)
LOS = lut(golge=(10, 4, -2), aydin=(-8, 2, 8), kontrast=1.02, gamma=0.72, parlak=1.04)
GUN = lut(golge=(8, 2, -3), aydin=(-6, 0, 5), kontrast=1.08, gamma=0.86)
GECE = lut(golge=(30, 8, -6), aydin=(34, 4, -30), kontrast=1.08, gamma=1.05)

_yy, _xx = np.mgrid[0:H, 0:W]
_vg = 1 - 0.34 * np.clip((((_xx - W / 2) / (W * 0.72)) ** 2 + ((_yy - H / 2) / (H * 0.66)) ** 2) - 0.25, 0, 1)
VIN = cv2.merge([(_vg * 255).astype(np.uint8)] * 3); del _xx, _yy, _vg
GREN = []
for _i in range(6):
    _n = cv2.resize(rg.normal(0, 3.4, (H // 2 + 4, W // 2 + 4)).astype(np.float32), (W + 8, H + 8))[:H, :W]
    GREN.append((cv2.merge([np.clip(_n, 0, 255).astype(np.uint8)] * 3), cv2.merge([np.clip(-_n, 0, 255).astype(np.uint8)] * 3)))

# ---------------- yazılar ----------------
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
POP = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
ALTIN = (255, 206, 72, 255); BEYAZ = (255, 255, 255, 255); SARI = (255, 222, 40, 255); KIRMIZI = (255, 70, 55, 255); MAVI = (110, 215, 255, 255)


def yazi(satirlar, aralik=8, golge=True):
    """satirlar: [(metin, font, boyut, renk, kontur)]; renk listesi verilirse kelime kelime"""
    olc = []
    for m, fn, bo, renk, kon in satirlar:
        f = ImageFont.truetype(fn, bo)
        while f.getlength(m) > W - 130 and bo > 30:
            bo -= 3; f = ImageFont.truetype(fn, bo)
        asc, desc = f.getmetrics()
        olc.append((m, f, renk, kon, f.getlength(m), asc + desc))
    th = sum(o[5] for o in olc) + aralik * (len(olc) - 1) + 80
    tw = int(max(o[4] for o in olc)) + 80
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    if golge:
        sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); y = 40
        for m, f, renk, kon, ln, hh in olc:
            ds.text(((tw - ln) / 2, y + 8), m, font=f, fill=(0, 0, 0, 235), stroke_width=kon + 6, stroke_fill=(0, 0, 0, 235)); y += hh + aralik
        a = cv2.GaussianBlur(np.array(sh), (0, 0), 14); a[..., 3] = (a[..., 3] * 0.75).astype(np.uint8)
        im = Image.alpha_composite(im, Image.fromarray(a))
    d = ImageDraw.Draw(im); y = 40
    for m, f, renk, kon, ln, hh in olc:
        x = (tw - ln) / 2
        if isinstance(renk, list):
            for i, kel in enumerate(m.split(' ')):
                d.text((x, y), kel, font=f, fill=renk[i], stroke_width=kon, stroke_fill=(10, 8, 6, 255))
                x += f.getlength(kel + ' ')
        else:
            d.text((x, y), m, font=f, fill=renk, stroke_width=kon, stroke_fill=(10, 8, 6, 255))
        y += hh + aralik
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)


def koy(img, lay, cx, cy, olcek=1.0, alfa=1.0):
    if alfa <= 0.01:
        return
    if abs(olcek - 1) > 0.004:
        lay = cv2.resize(lay, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_LINEAR)
    h, w = lay.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    ax, ay = max(-x0, 0), max(-y0, 0); bx, by = min(w, W - x0), min(h, H - y0)
    if bx <= ax or by <= ay:
        return
    l = lay[ay:by, ax:bx]; roi = img[y0 + ay:y0 + by, x0 + ax:x0 + bx]
    a = l[..., 3]
    if alfa < 0.99:
        a = cv2.convertScaleAbs(a, alpha=alfa)
    a3 = cv2.merge([a, a, a])
    roi[:] = cv2.add(cv2.multiply(l[..., :3], a3, scale=1 / 255), cv2.multiply(roi, 255 - a3, scale=1 / 255))


_onbellek = {}


def etiket(a, b, satirlar, y, x=W / 2):
    key = ('e', a, b, y, x)

    def f(img, t):
        if not a <= t < b:
            return
        if key not in _onbellek:
            _onbellek[key] = yazi(satirlar, aralik=0)
        u = t - a
        pop = 1.0 + (0.35 if a else 0.05) * (1 - sm(0, 0.2, u)) + 0.025 * sm(0, b - a, u)
        cikis = 1 - sm(b - 0.16, b, t)
        koy(img, _onbellek[key], x, y, pop, (1.0 if a == 0 else sm(0, 0.1, u)) * cikis)
    return f


class Altyazi:
    """parcalar: ["kelime:başlangıç ...", ...]; kaydir: ses videoda ne zaman başlıyor"""
    def __init__(s, parcalar, son, kaydir, y=1455):
        s.p = []
        for m in parcalar:
            kel = [w.rsplit(':', 1) for w in m.split()]
            s.p.append(([k for k, _ in kel], [float(v) + kaydir for _, v in kel]))
        s.son = son; s.y = y

    def __call__(s, img, t):
        for i, (kel, bas) in enumerate(s.p):
            bit = s.p[i + 1][1][0] if i + 1 < len(s.p) else s.son
            if bas[0] - 0.03 <= t < bit - 0.03:
                j = 0
                for k, b in enumerate(bas):
                    if t >= b - 0.03:
                        j = k
                key = ('a', id(s), i, j)
                if key not in _onbellek:
                    renk = [SARI if k == j else BEYAZ for k in range(len(kel))]
                    _onbellek[key] = yazi([(' '.join(kel), POP, 74, renk, 8)])
                u = t - bas[0]
                koy(img, _onbellek[key], W / 2, s.y, 0.88 + 0.12 * sm(0, 0.11, u), sm(-0.03, 0.04, u))
                return


def sarsinti(t, t0, guc=14):
    u = t - t0
    if u < 0 or u > 0.6:
        return 0, 0
    a = guc * math.exp(-u * 7)
    return a * math.sin(u * 77), a * math.sin(u * 61 + 1.3)


# ---------------- sahne kalıpları ----------------
def ic(ad, lens, hareket, t_bas, zmin=2.5, renk=ICERI, toz=130, seed=8, zemin=(4, 3, 3), titre_guc=1.0, ek=None, sars=()):
    """kapalı mekân / stüdyo sahnesi: koyu zemin, titreyen ışık, toz"""
    pl = Plaka(ad, lens, zmin=zmin)
    tz = Toz(toz, (110, 175, 235), (14, -9), seed, buyuk=0.10, guc=0.42)
    siyah = np.full((H, W, 3), zemin, np.uint8)

    def f(t, u):
        kw = hareket(t, u)
        kw['z'] = kw.get('z', 1.0) + 0.06 * (1 - sm(0, 0.25, t - t_bas))
        for t0, g in ((t_bas, 7),) + tuple(sars):
            sx, sy = sarsinti(t, t0, g)
            kw['px'] = kw.get('px', 0) + sx; kw['py'] = kw.get('py', 0) + sy
        m = pl.harita(**kw)
        img = ustune(siyah, rm(pl.rgb, m), rm(pl.a, m))
        titre = 0.75 + 0.16 * math.sin(t * 17.3) * math.sin(t * 6.1) + 0.12 * math.sin(t * 31.7 + 1)
        img = cv2.add(img, cv2.convertScaleAbs(rm(pl.isik, m), alpha=titre * titre_guc))
        tz.ciz(img, t)
        if ek:
            ek(img, t, u)
        return img, renk
    return f


def dis(ad, cam, gokkw, hareket, t_bas, sis=None, lut_=SICAK, zmin=100, toz=None, ek=None, ark=None):
    """açık hava sahnesi: saydam plaka + gökyüzü"""
    pl = Plaka(ad, cam[2], sis=sis, zmin=zmin)
    gk = gok_kamera(*cam, **gokkw)
    tz = Toz(*toz[0], **toz[1]) if toz else None

    def f(t, u):
        kw = hareket(t, u)
        kw['z'] = kw.get('z', 1.0) + 0.07 * (1 - sm(0, 0.25, t - t_bas))
        sx, sy = sarsinti(t, t_bas, 9)
        kw['px'] = kw.get('px', 0) + sx; kw['py'] = kw.get('py', 0) + sy
        m = pl.harita(**kw)
        sky = gk.kare(t)
        if ark:
            ark(sky, t, u)
        img = ustune(sky, rm(pl.rgb, m), rm(pl.a, m))
        img = cv2.add(img, cv2.convertScaleAbs(rm(pl.isik, m), alpha=0.8))
        if tz:
            tz.ciz(img, t)
        if ek:
            ek(img, t, u)
        return img, lut_
    return f


def bitir(img, lut_, t, k, yazilar, alt, sure):
    img = cv2.LUT(img, lut_)
    img = cv2.multiply(img, VIN, scale=1 / 255)
    p, n = GREN[k % len(GREN)]
    img = cv2.subtract(cv2.add(img, p), n)
    for y in yazilar:
        y(img, t)
    alt(img, t)
    son = 1 - sm(sure - 0.25, sure, t)
    if son < 0.999:
        img = cv2.convertScaleAbs(img, alpha=son)
    return img


def calistir(SAHNE, yazilar, alt, sure, cikti, argv):
    """argv: sahne adları (boşsa hepsi) veya --t=1.5 ile tek kare"""
    sec = [a for a in argv if not a.startswith('--')]
    tek = [float(a.split('=')[1]) for a in argv if a.startswith('--t=')]
    sinir = [s[1] for s in SAHNE] + [sure]
    for i, (ad, t0, kur) in enumerate(SAHNE):
        t1 = sinir[i + 1]
        if tek:
            ts = [t for t in tek if t0 <= t < t1]
            if not ts:
                continue
            f = kur(t0, t1)
            for t in ts:
                img, l = f(t, (t - t0) / (t1 - t0))
                cv2.imwrite(f'{cikti}/k_{t:05.2f}.jpg', bitir(img, l, t, int(t * FPS), yazilar, alt, sure), [cv2.IMWRITE_JPEG_QUALITY, 90])
            continue
        if sec and ad not in sec:
            continue
        hedef = f'{cikti}/sahne_{ad}.mp4'; gecici = f'{cikti}/_g_{ad}.mp4'
        if os.path.exists(hedef) and not sec:
            continue
        f = kur(t0, t1)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high', gecici], stdin=subprocess.PIPE)
        k0, k1 = round(t0 * FPS), round(t1 * FPS)
        for k in range(k0, k1):
            t = k / FPS
            img, l = f(t, (k - k0) / (k1 - k0))
            p.stdin.write(bitir(img, l, t, k, yazilar, alt, sure).tobytes())
        p.stdin.close()
        assert p.wait() == 0
        os.replace(gecici, hedef)
        print('sahne', ad, 'tamam', k1 - k0, 'kare', flush=True)
    if not tek and not sec:
        with open(f'{cikti}/liste.txt', 'w') as fl:
            for ad, _, _ in SAHNE:
                fl.write(f"file 'sahne_{ad}.mp4'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{cikti}/liste.txt', '-c', 'copy', f'{cikti}/goruntu.mp4'], check=True)
        print('GORUNTU TAMAM', flush=True)

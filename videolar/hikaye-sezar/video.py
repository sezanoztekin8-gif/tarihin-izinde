# Hikâye: Sezar ve korsanlar.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
IS.sure = round((IS.son + 0.95) * FPS) / FPS
P = IS.yol
TAU = 2 * math.pi


def T(k, n=0):
    return IS.t(k, n, pay=0.0)


T2 = IS.t('Yıl'); T3 = IS.t('Yirmi', 1); T4 = IS.t('O'); T5 = IS.t('Adamlarını'); T6 = IS.t('Ama'); T7 = IS.t('Uyumak')
T8 = IS.t('Şiir'); T9 = IS.t('Bir', 1); T10 = IS.t('Korsanlar', 1); T11 = IS.t('Fidye'); T12 = IS.t("Milet'ten")
T13 = IS.t('Korsanlar', 2); T14 = IS.t('Hepsini'); T15 = IS.t('Vali'); T16 = IS.t('O', 1); T17 = IS.t('Sence')

# ====================== çıkartmalar ======================
AX, AY, ABOY = 360, 872, 667          # karakter: ayak noktası ve boy (kaynak pikseli)


def yukle(ad):
    rgb_, a = oku(P, ad)
    ys, xs = np.nonzero(a > 40)
    return rgb_, a, ((xs.min() + xs.max()) / 2, ys.max())


KR = {}
for _n in ('sz_sakin sz_gul sz_konus sz_kizgin sz_uyku sz_siir sz_kahraman k1_sirit k1_sok k1_gul k1_esne k1_korku '
           'k2_sirit k2_sok k2_gul k2_korku k2_esne vali').split():
    KR[_n] = oku(P, _n)
ES = {n: yukle(n) for n in ('gemi_roma', 'gemi_korsan', 'gumus', 'sandik')}

_boyali = {}


def boyali(ad, ton):
    if ton is None:
        return KR[ad]
    if (ad, ton) not in _boyali:
        r, a = KR[ad]
        k = np.empty_like(r); k[:] = ton
        _boyali[(ad, ton)] = (cv2.multiply(r, k, scale=1 / 255), a)
    return _boyali[(ad, ton)]


_g = np.zeros((90, 300), np.uint8)
cv2.ellipse(_g, (150, 45), (112, 24), 0, 0, 360, 190, -1)
GOLGE = cv2.GaussianBlur(_g, (0, 0), 10)


def golge(img, x, y, gen, alfa=0.85):
    s = gen / 224
    g = cv2.convertScaleAbs(GOLGE, alpha=alfa)
    yapistir(img, np.zeros((90, 300, 3), np.uint8), g, np.array([[s, 0, x - 150 * s], [0, s, y - 45 * s]], np.float32))


def donusum(ax, ay, x, y, sx, sy, aci):
    c, s = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    A = np.array([[c * sx, s * sy], [-s * sx, c * sy]])
    b = np.array([x, y]) - A @ np.array([ax, ay])
    return np.array([[A[0, 0], A[0, 1], b[0]], [A[1, 0], A[1, 1], b[1]]], np.float32)


def kar(img, ad, x, y, boy, t=0.0, faz=0.0, ton=None, aci=0.0, alfa=1.0, ayna=False, zipla=0.0, titre=0.0, golge_=True):
    """karakteri ayakları (x, y) noktasında, 'boy' piksel boyunda çizer; canlı durması için nefes/zıplama"""
    r, a = boyali(ad, ton)
    s = boy / ABOY
    nefes = 0.012 * math.sin(t * 2.6 + faz)
    zp = abs(math.sin(t * 9.5 + faz)) * zipla
    ez = 0.035 * zipla / 30 * math.sin(t * 19 + faz * 2) if zipla else 0.0
    tx_ = titre * math.sin(t * 47 + faz)
    if golge_:
        golge(img, x, y + 4, 0.62 * boy * (1 - zp / 400), 0.8 * alfa)
    M = donusum(AX, AY, x + tx_, y - zp, s * (1 - nefes * 0.4 - ez) * (-1 if ayna else 1), s * (1 + nefes + ez), aci + 0.7 * math.sin(t * 1.7 + faz))
    yapistir(img, r, a, M, alfa)


def esya(img, ad, x, y, gen, aci=0.0, alfa=1.0, ayna=False):
    r, a, (ax, ay) = ES[ad]
    ys, xs = np.nonzero(a > 40)
    s = gen / (xs.max() - xs.min())
    yapistir(img, r, a, donusum(ax, ay, x, y, -s if ayna else s, s, aci), alfa)


# ====================== çizimler ======================
_balon = {}


def balon(img, satirlar, x, y, kx, ky, u, boy=88, renk=(28, 16, 10), zemin=(255, 255, 255), titre=0.0):
    """konuşma balonu: merkez (x, y), kuyruk ucu (kx, ky), u: doğuşundan beri saniye"""
    if u < 0:
        return
    key = (tuple(satirlar), boy, renk, zemin, kx - x, ky - y)
    if key not in _balon:
        yz = yazi([(m, ANTON, boy, (*renk, 255), 0) for m in satirlar], aralik=0, golge=False)
        al = yz[..., 3]; ys, xs = np.nonzero(al > 10)
        yz = yz[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = yz.shape[:2]
        rw, rh = w / 2 + 56, h / 2 + 44
        cw, ch = 1500, 1100
        srf, c, buf = tuval(cw, ch)
        cx, cy = cw / 2, ch / 2
        dx, dy = kx - x, ky - y

        def govde():
            r = min(rh, 80)
            c.new_sub_path()
            c.arc(cx + rw - r, cy - rh + r, r, -math.pi / 2, 0); c.arc(cx + rw - r, cy + rh - r, r, 0, math.pi / 2)
            c.arc(cx - rw + r, cy + rh - r, r, math.pi / 2, math.pi); c.arc(cx - rw + r, cy - rh + r, r, math.pi, 1.5 * math.pi)
            c.close_path()

        def kuyruk():
            taban = max(min(dx * 0.45, rw - 90), -rw + 90)
            yy = cy + (rh - 12 if dy > 0 else -rh + 12)
            yol(c, [(cx + taban - 44, yy), (cx + dx, cy + dy), (cx + taban + 44, yy)])
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for f_ in (govde, kuyruk):
            f_(); rgb(c, (24, 14, 8)); c.set_line_width(18); c.stroke()
        for f_ in (govde, kuyruk):
            f_(); rgb(c, zemin); c.fill()
        srf.flush()
        bgr, a = katman(buf)
        a3 = yz[..., 3:4].astype(np.float32) / 255
        y0, x0 = int(cy - h / 2), int(cx - w / 2)
        bgr[y0:y0 + h, x0:x0 + w] = (bgr[y0:y0 + h, x0:x0 + w] * (1 - a3) + yz[..., :3] * a3).astype(np.uint8)
        ys, xs = np.nonzero(a > 4)
        bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        _balon[key] = (bgr[by0:by1, bx0:bx1].copy(), a[by0:by1, bx0:bx1].copy(), (cx - bx0, cy - by0))
    bgr, a, (ax, ay) = _balon[key]
    k = sm(0, 0.16, u)
    s = 0.45 + 0.55 * k + 0.09 * math.sin(math.pi * min(u / 0.3, 1))
    yapistir(img, bgr, a, donusum(ax, ay, x + titre * math.sin(u * 60), y, s, s, titre * 0.3 * math.sin(u * 40)), sm(0, 0.07, u))


_harf = {}


def yazi_yuzen(img, metin, x, y, boy, renk, aci=0.0, olcek=1.0, alfa=1.0):
    if (metin, boy, renk) not in _harf:
        _harf[(metin, boy, renk)] = yazi([(metin, ANTON, boy, renk, 9)], golge=False)
    l = _harf[(metin, boy, renk)]
    h, w = l.shape[:2]
    a = l[..., 3]
    pm = cv2.multiply(l[..., :3], cv2.merge([a, a, a]), scale=1 / 255)
    yapistir(img, pm, a, donusum(w / 2, h / 2, x, y, olcek, olcek, aci), alfa)


def hahaha(img, t, t0, x, y, seed=1):
    r = np.random.default_rng(seed)
    for i in range(7):
        dt = t - t0 - i * 0.22
        dx, dy, a = r.uniform(-190, 190), r.uniform(-60, 60), r.uniform(-18, 18)
        if 0 <= dt < 1.1:
            yazi_yuzen(img, 'HA', x + dx, y + dy - 130 * dt, 110, SARI, a, 0.6 + 0.5 * sm(0, 0.15, dt), 1 - sm(0.75, 1.1, dt))


def zzz(img, t, x, y):
    for i in range(3):
        k = (t * 0.6 + i / 3) % 1.0
        yazi_yuzen(img, 'Z', x + 90 * k + 14 * math.sin(k * 7), y - 190 * k, 100, (170, 215, 255, 255), -12, 0.45 + 0.75 * k, sm(0, 0.15, k) * (1 - sm(0.7, 1, k)))


def paralar(img, t, t0, n=46):
    u = t - t0
    if u < 0:
        return
    r = np.random.default_rng(9)
    srf, c, buf = tuval(W, H)
    for i in range(n):
        x = r.uniform(80, W - 80); d = r.uniform(0, 1.3); hiz = r.uniform(900, 1500); boy = r.uniform(22, 40); f = r.uniform(5, 11)
        v = u - d
        if v < 0:
            continue
        y = -60 + hiz * v
        if y > H + 60:
            continue
        ez = 0.25 + 0.75 * abs(math.sin(v * f + i))
        c.save(); c.translate(x, y); c.rotate(math.sin(v * 3 + i)); c.scale(1.0, ez)
        c.arc(0, 0, boy, 0, TAU); gecis(c, -boy, -boy, boy, boy, [(0, (240, 244, 252)), (0.45, (178, 186, 204)), (0.75, (122, 128, 148)), (1, (196, 202, 218))]); c.fill_preserve()
        rgb(c, (78, 82, 98)); c.set_line_width(4); c.stroke()
        c.arc(0, 0, boy * 0.68, 0, TAU); rgb(c, (112, 118, 138)); c.set_line_width(4); c.stroke()
        c.arc(0, 0, boy * 0.30, 0, TAU); rgb(c, (138, 144, 164)); c.fill(); c.restore()
    srf.flush()
    koy_katman(img, buf)


def parmaklik(img, inis):
    """zindan demirleri yukarıdan iner; inis 0..1"""
    srf, c, buf = tuval(W, H)
    y = -H * (1 - inis)
    c.save(); c.translate(0, y)
    for i in range(8):
        x = 40 + i * 143
        c.rectangle(x - 19, 0, 38, 1470)
        gecis(c, x - 19, 0, x + 19, 0, [(0, (24, 22, 22)), (0.35, (150, 140, 134)), (0.55, (88, 80, 76)), (1, (16, 14, 14))]); c.fill()
    for yy in (520, 1330):
        c.rectangle(0, yy, W, 46)
        gecis(c, 0, yy, 0, yy + 46, [(0, (140, 130, 122)), (0.4, (80, 72, 68)), (1, (18, 16, 16))]); c.fill()
        for i in range(8):
            c.arc(40 + i * 143, yy + 23, 13, 0, TAU); rgb(c, (178, 166, 150)); c.fill()
    c.restore()
    srf.flush()
    koy_katman(img, buf)


def damga(img, metin, u, y):
    if u < 0:
        return
    k = sm(0, 0.16, u)
    yz = yazi([(metin, ANTON, 150, KIRMIZI, 0)], golge=False)
    h, w = yz.shape[:2]
    srf, c, buf = tuval(w + 40, h - 20)
    c.rectangle(14, 14, w + 12, h - 48); rgb(c, (255, 244, 225), 0.96); c.fill_preserve(); rgb(c, (225, 45, 35)); c.set_line_width(18); c.stroke()
    srf.flush()
    bgr, a = katman(buf)
    al = yz[..., 3:4].astype(np.float32) / 255
    y0 = (bgr.shape[0] - h) // 2
    yy0, yy1 = max(y0, 0), min(y0 + h, bgr.shape[0])
    bgr[yy0:yy1, 20:20 + w] = (bgr[yy0:yy1, 20:20 + w] * (1 - al[yy0 - y0:yy1 - y0]) + yz[yy0 - y0:yy1 - y0, :, :3] * al[yy0 - y0:yy1 - y0]).astype(np.uint8)
    s = 2.3 - 1.3 * k
    yapistir(img, bgr, a, donusum(bgr.shape[1] / 2, bgr.shape[0] / 2, W / 2, y, s, s, 7), sm(0, 0.08, u))


# ====================== mekânlar ======================
GUN_BATIMI = dict(ufuk_r=(80, 160, 255), orta_r=(130, 110, 180), ust_r=(110, 60, 45), bulut_koyu=(110, 80, 140), bulut_acik=(150, 190, 255), yogun=0.5, hiz=1.6, gunes=(150, 0.13, (110, 200, 255), 0.85))
GUNDUZ = dict(ufuk_r=(190, 215, 250), orta_r=(225, 185, 150), ust_r=(170, 110, 60), bulut_koyu=(205, 180, 170), bulut_acik=(245, 245, 250), yogun=0.45, hiz=1.4, gunes=(160, 0.12, (170, 225, 255), 0.6))
GECE_G = dict(ufuk_r=(95, 60, 40), orta_r=(60, 32, 20), ust_r=(30, 14, 10), bulut_koyu=(45, 28, 22), bulut_acik=(100, 70, 55), yogun=0.35, hiz=0.8, yildiz=260)
AKSAM = dict(ufuk_r=(40, 100, 250), orta_r=(70, 55, 140), ust_r=(70, 30, 35), bulut_koyu=(60, 40, 90), bulut_acik=(80, 130, 250), yogun=0.55, hiz=1.2, gunes=(120, 0.15, (60, 140, 255), 0.95))

KAMERA = {'guverte': ((0.0, -7.0, 2.2), (0.0, 0.0, 1.5), 45), 'acik_deniz': ((0.0, -18.0, 7.5), (0.0, 6.0, 2.2), 45),
          'ada': ((0.0, -8.0, 2.3), (0.0, 1.0, 1.45), 44), 'ada_gece': ((0.0, -8.0, 2.3), (0.0, 1.0, 1.45), 44),
          'liman': ((0.0, -9.0, 3.2), (0.0, 2.0, 2.0), 40), 'zindan': ((0.0, -6.0, 1.9), (0.0, 1.0, 1.75), 45)}
_pl, _gk = {}, {}


class Mekan:
    """plaka + gökyüzü; z yakınlaşma, (x, y) bakılan ekran noktası"""

    def __init__(s, ad, gok=None, gad=None):
        if ad not in _pl:
            _pl[ad] = Plaka(ad, KAMERA[ad][2], zmin=3.0)
        s.pl = _pl[ad]
        if gok is not None:
            key = (ad, id(gok))
            if key not in _gk:
                _gk[key] = gok_kamera(*KAMERA[ad], **gok)
            s.gk = _gk[key]
        else:
            s.gk = None

    def kare(s, t, z=1.0, x=540, y=960, sx=0.0, sy=0.0, bulanik=0, koyu=1.0):
        # ekran dışına taşmasın
        x = min(max(x, 540 / z), W - 540 / z); y = min(max(y, 960 / z), H - 960 / z)
        px, py = x - 540 - sx, y - 960 - sy
        m = s.pl.harita(z=z, px=px, py=py)
        sky = s.gk.kare(t) if s.gk else np.zeros((H, W, 3), np.uint8)
        img = ustune(sky, rm(s.pl.rgb, m), rm(s.pl.a, m))
        img = cv2.add(img, cv2.convertScaleAbs(rm(s.pl.isik, m), alpha=0.75 + 0.2 * math.sin(t * 17) * math.sin(t * 6)))
        if bulanik:
            k = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            img = cv2.resize(cv2.GaussianBlur(k, (0, 0), bulanik), (W, H), interpolation=cv2.INTER_LINEAR)
        if koyu < 0.999:
            img = cv2.convertScaleAbs(img, alpha=koyu)

        def yer(bx, by, boy=0):
            return (W / 2 + (bx - W / 2 - px) * z, H / 2 + (by - H / 2 - py) * z, boy * z)
        return img, yer


def sallan(img, t, t0, guc):
    sx, sy = sarsinti(t, t0, guc)
    if not (sx or sy):
        return img
    return cv2.warpAffine(img, np.float32([[1.04, 0, sx - 22], [0, 1.04, sy - 38]]), (W, H), borderMode=cv2.BORDER_REFLECT101)


def K(img, yer, ad, bx, by, boy, t, **kw):
    x, y, h = yer(bx, by, boy)
    kar(img, ad, x, y, h, t, **kw)
    return x, y, h


AKSAM_TON = (190, 215, 255)
GECE_TON = (215, 165, 140)


# ---------------- 1) kanca ----------------
def s_kanca(t0, t1):
    m = Mekan('guverte', GUN_BATIMI)
    gul_ = T('rehine') - 0.05; bu_ = T('Bu') - 0.08
    tz = Toz(70, (80, 170, 255), (14, -20), 3, buyuk=0.08, guc=0.5)

    def f(t, u):
        if t < gul_:
            k = sm(0, gul_, t)
            z, x, y = lerp(1.22, 1.06, sm(0, 0.5, t)) + 0.04 * k, 540, 1010
        elif t < bu_:
            k = sm(gul_, gul_ + 0.18, t)
            z, x, y = lerp(1.10, 1.62, k) + 0.08 * sm(gul_, bu_, t), 540, lerp(1010, 1030, k)
        else:
            k = sm(bu_, bu_ + 0.22, t)
            z, x, y = lerp(1.70, 1.04, k) + 0.04 * sm(bu_, t1, t), 540, 1000
        img, yer = m.kare(t, z, x, y)
        guldu = t >= gul_
        sok = t >= bu_
        K(img, yer, 'k1_sok' if sok else 'k1_sirit', 210, 1395, 700, t, faz=1.0, ton=AKSAM_TON, titre=5 if sok else 0)
        K(img, yer, 'k2_sok' if sok else 'k2_sirit', 872, 1385, 660, t, faz=2.2, ton=AKSAM_TON, titre=5 if sok else 0)
        K(img, yer, 'sz_gul' if (guldu and t < bu_) else ('sz_konus' if sok else 'sz_sakin'), 540, 1440, 690, t, ton=AKSAM_TON, zipla=30 if (guldu and not sok) else 0)
        if not guldu:
            balon(img, ['FİDYE!'], 300, 640, 235, 790, t - 0.85, boy=100)
        elif not sok:
            hahaha(img, t, gul_, 200, 900, 4); hahaha(img, t, gul_ + 0.11, 880, 940, 7)
        else:
            balon(img, ['BU KADAR', 'AZ MI?!'], 640, 560, 560, 760, t - bu_ - 0.05, boy=112, renk=(190, 30, 20))
        tz.ciz(img, t)
        img = sallan(img, t, gul_, 24)
        img = sallan(img, t, bu_ + 0.05, 26)
        return img, SICAK
    return f


# ---------------- 2) açık deniz ----------------
def s_deniz(t0, t1):
    m = Mekan('acik_deniz', GUNDUZ)
    carp = T('eline') - 0.1
    yas = T('Yirmi') - 0.05

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.02 + 0.10 * u, 540, 1010)
        rx = lerp(930, 640, sm(0, 2.6, v)) - 40 * sm(carp - 0.2, t1, t)
        kx = lerp(-330, 340, sm(0.3, carp - t0 + 0.25, v))
        x, y, s = yer(rx, 1180 + 9 * math.sin(t * 2.2), 560)
        esya(img, 'gemi_roma', x, y, s, aci=1.6 * math.sin(t * 2.0), ayna=True)
        x, y, s = yer(kx, 1400 + 12 * math.sin(t * 2.5 + 1), 800)
        esya(img, 'gemi_korsan', x, y, s, aci=2.2 * math.sin(t * 2.3 + 1))
        if t >= yas:
            a = sm(yas, yas + 0.25, t) * (1 - sm(carp - 0.15, carp, t))
            if a > 0.02:
                cx, cy, r = 830, 700, 185 * (0.6 + 0.4 * a)
                srf, c, buf = tuval(W, H)
                c.arc(cx, cy, r + 14, 0, TAU); rgb(c, (255, 206, 72), a); c.fill()
                c.arc(cx, cy, r, 0, TAU); rgb(c, (60, 92, 140), a); c.fill(); srf.flush()
                koy_katman(img, buf)
                kap = np.zeros((H, W, 3), np.uint8); mas = np.zeros((H, W), np.uint8)
                kar(kap, 'sz_sakin', cx, cy + r * 2.05, r * 3.0, t, golge_=False)
                cv2.circle(mas, (cx, cy), int(r), int(255 * a), -1)
                ic_ = img.copy(); cv2.circle(ic_, (cx, cy), int(r), (140, 92, 60), -1)
                kar(ic_, 'sz_sakin', cx, cy + r * 2.05, r * 3.0, t, golge_=False)
                m3 = cv2.merge([mas, mas, mas])
                img = cv2.add(cv2.multiply(ic_, m3, scale=1 / 255), cv2.multiply(img, 255 - m3, scale=1 / 255))
        isik_patlamasi(img, max(0, 1 - abs(t - carp - 0.06) / 0.14), (60, 120, 200))
        img = sallan(img, t, carp, 36)
        return img, SICAK
    return f


# ---------------- 3-4) gümüş ----------------
def s_gumus(t0, t1):
    m = Mekan('guverte', GUN_BATIMI)
    say = {}
    bas = T('talant') - 0.1

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.25 + 0.05 * u, 540, 900, bulanik=4, koyu=0.55)
        parlama(img, 700, 1100, 520, (40, 110, 200), 0.55)
        K(img, yer, 'k1_sirit', 215, 1330, 600, t, faz=1.0)
        k = sm(0.0, 0.35, v)
        esya(img, 'gumus', 700, lerp(1900, 1340, k), 520 * (1 + 0.05 * u))
        if t >= bas:
            n = int(round(20 * sm(bas, bas + 0.7, t)))
            if n not in say:
                say[n] = yazi([(str(n), ANTON, 330, ALTIN, 14), ('TALANT GÜMÜŞ', ANTON, 108, BEYAZ, 9)], aralik=0)
            koy(img, say[n], 540, 400, 1.0 + 0.25 * (1 - sm(0, 0.2, t - bas)))
        kivilcim(img, t, bas + 0.7, 700, 1150, 60, seed=12)
        return img, ICERI
    return f


def s_elli(t0, t1):
    m = Mekan('guverte', GUN_BATIMI)
    say = {}
    elli = T('elliye') - 0.1; ton = T('Bir') - 0.05

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.30 - 0.06 * u, 540, 900, bulanik=4, koyu=0.55)
        parlama(img, 540, 1150, 620, (40, 120, 210), 0.45 + 0.35 * sm(ton, ton + 0.3, t))
        g = sm(elli, ton + 0.5, t)
        sok = t >= ton
        if sok:
            K(img, yer, 'k1_sok', 185, 1190, 540, t, faz=1.0, titre=5)
            K(img, yer, 'k2_sok', 900, 1190, 520, t, faz=2.0, titre=5)
        esya(img, 'gumus', 540, 1420 + 40 * g, 560 + 420 * g)
        K(img, yer, 'sz_konus', 540 if not sok else 540, lerp(1150, 1090, g), 560, t, golge_=False)
        n = int(round(lerp(20, 50, sm(elli, elli + 0.9, t))))
        if t < ton:
            if n not in say:
                say[n] = yazi([(str(n), ANTON, 330, ALTIN if n < 50 else SARI, 14), ('TALANT!', ANTON, 120, BEYAZ, 9)], aralik=0)
            koy(img, say[n], 540, 330, 1.0 + 0.2 * sm(elli + 0.9, elli + 1.0, t) * (1 - sm(elli + 1.0, elli + 1.25, t)))
        paralar(img, t, ton)
        img = sallan(img, t, ton + 0.05, 30)
        return img, ICERI
    return f


# ---------------- 5) 38 gün ----------------
def s_gunler(t0, t1):
    m = Mekan('ada', GUNDUZ); m2 = Mekan('ada', GECE_G)
    otuz = T('otuz') - 0.1
    say = {}
    y2 = yazi([('GÜN', ANTON, 130, BEYAZ, 9)])

    def f(t, u):
        v = t - t0
        gece = 0.0
        if t >= otuz:
            p = (t - otuz) * 2.4
            gece = max(0.0, -math.cos(p * TAU) if (p % 1) else 0.0) if p < 4 else 0.0
            gece = max(0.0, math.sin(p * TAU)) * (1 - sm(3.6, 4.0, p))
        img, yer = m.kare(t, 1.04 + 0.08 * u, 540, 1010)
        # adamlar paraya gidiyor: gemi uzaklaşır
        k = sm(0, 2.4, v)
        x, y, s = yer(lerp(620, 1010, k), lerp(960, 815, k) + 4 * math.sin(t * 3), lerp(420, 110, k))
        esya(img, 'gemi_roma', x, y, s, aci=1.5 * math.sin(t * 2.4))
        K(img, yer, 'k1_sirit', 205, 1330, 600, t, faz=1.0)
        K(img, yer, 'k2_sirit', 885, 1320, 570, t, faz=2.0)
        K(img, yer, 'sz_sakin', 540, 1450, 650, t)
        if gece > 0.01:
            kara = cv2.multiply(img, np.full_like(img, (150, 90, 70)), scale=1 / 255)
            img = cv2.addWeighted(kara, gece, img, 1 - gece, 0)
        if t >= otuz:
            n = max(1, int(round(38 * sm(otuz, otuz + 1.35, t))))
            if n not in say:
                say[n] = yazi([(str(n) + '.', ANTON, 300, SARI, 14)])
            koy(img, say[n], 540, 330, 1.0 + 0.2 * (1 - sm(0, 0.2, t - otuz)))
            koy(img, y2, 540, 600)
        return img, SICAK
    return f


# ---------------- 6) esir gibi değil ----------------
def s_reis(t0, t1):
    m = Mekan('ada', GUNDUZ)

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.32 + 0.10 * u, 540, 1030, bulanik=2)
        egil = sm(0.5, 0.9, v)
        K(img, yer, 'k1_korku', 190, 1340, 520, t, faz=1.0, aci=-20 * egil)
        K(img, yer, 'k2_korku', 895, 1340, 500, t, faz=2.0, aci=20 * egil)
        k = sm(0.0, 0.3, v)
        K(img, yer, 'sz_konus', 540, 1530, lerp(580, 700, k), t)
        return img, SICAK
    return f


# ---------------- 7) sus! ----------------
def s_sus(t0, t1):
    m = Mekan('ada_gece', GECE_G)
    sus = T('susmalarını') - 0.12

    def f(t, u):
        v = t - t0
        kalk = t >= sus
        if not kalk:
            img, yer = m.kare(t, 1.06 + 0.08 * u, 540, 1030)
        else:
            img, yer = m.kare(t, lerp(1.30, 1.18, sm(sus, sus + 0.3, t)), 540, 1040)
        parlama(img, 260, 1150, 420, (20, 90, 200), 0.45 + 0.08 * math.sin(t * 13))
        K(img, yer, 'k1_korku' if kalk else 'k1_gul', 195, 1310, 560, t, faz=1.0, ton=GECE_TON, zipla=0 if kalk else 28, titre=6 if kalk else 0)
        K(img, yer, 'k2_sok' if kalk else 'k2_gul', 890, 1300, 540, t, faz=2.5, ton=GECE_TON, zipla=0 if kalk else 28, titre=6 if kalk else 0)
        if not kalk:
            # yerde uyuyan genç
            srf, c, buf = tuval(W, H)
            x0, y0, _ = yer(540, 1470, 0)
            c.save(); c.translate(x0, y0 - 18); c.scale(1, 0.24); c.arc(0, 0, 380, 0, TAU); c.restore(); rgb(c, (110, 30, 26)); c.fill(); srf.flush()
            koy_katman(img, buf)
            x, y, h = yer(825, 1385, 610)
            kar(img, 'sz_uyku', x, y, h, t, ton=GECE_TON, aci=90, golge_=False)
            zzz(img, t, x - h * 0.80, y - h * 0.22)
            hahaha(img, t, t0 + 0.1, 540, 700, 6)
        else:
            K(img, yer, 'sz_kizgin', 540, 1450, 700, t, ton=GECE_TON)
            balon(img, ['SUSUN!'], 540, 480, 590, 700, t - sus - 0.02, boy=170, renk=(190, 25, 18), titre=8)
        img = sallan(img, t, sus + 0.03, 34)
        return img, ICERI
    return f


# ---------------- 8) şiir ----------------
def s_siir(t0, t1):
    m = Mekan('ada', GUNDUZ)
    cahil = T('cahil') - 0.1; beg = T('beğenmeyene') - 0.1

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.14 + 0.08 * u, 540, 1030)
        kizdi = t >= cahil
        K(img, yer, 'k1_sok' if kizdi else 'k1_esne', 215, 1360, 600, t, faz=1.0, titre=5 if kizdi else 0)
        K(img, yer, 'k2_korku' if kizdi else 'k2_esne', 880, 1350, 570, t, faz=2.6, titre=5 if kizdi else 0)
        K(img, yer, 'sz_kizgin' if kizdi else 'sz_siir', 540, 1455, 680, t)
        if not kizdi:
            for i in range(5):
                k = (v * 0.55 + i / 5) % 1
                yazi_yuzen(img, '~', 640 + 260 * k, 780 - 200 * k + 30 * math.sin(k * 9 + i), 150, SARI, 20 * math.sin(k * 8), 0.6 + 0.5 * k, 1 - sm(0.7, 1, k))
            if t >= beg:
                balon(img, ['ESNEME!'], 250, 620, 225, 780, t - beg, boy=70)
        else:
            balon(img, ['CAHİLLER!'], 560, 540, 580, 730, t - cahil, boy=140, renk=(190, 25, 18), titre=6)
        img = sallan(img, t, cahil + 0.03, 24)
        return img, SICAK
    return f


# ---------------- 9) tehdit ----------------
def s_tehdit(t0, t1):
    m = Mekan('ada', AKSAM)
    bur = T('Buradan') - 0.08; hep = T('hepinizi') - 0.08; ger = T('gereceğim!') - 0.05

    def f(t, u):
        img, yer = m.kare(t, 1.18 + 0.22 * u, 540, 1000, koyu=1 - 0.35 * sm(hep, hep + 0.4, t))
        k = sm(t0, t1, t)
        parlama(img, 540, 1000, 520, (20, 60, 190), 0.3 + 0.4 * sm(hep, hep + 0.5, t))
        x, y, h = 540, lerp(1820, 1900, k), lerp(1080, 1180, k)
        kar(img, 'sz_konus' if t < ger + 0.5 else 'sz_sakin', x, y, h, t, ton=AKSAM_TON, golge_=False)
        if t < hep:
            balon(img, ['BURADAN', 'KURTULUNCA...'], 540, 400, 600, 640, t - bur, boy=104)
        else:
            balon(img, ['HEPİNİZİ', 'ÇARMIHA', 'GERECEĞİM!'], 540, 420, 600, 720, t - hep, boy=128, renk=(185, 18, 12), titre=4)
        img = sallan(img, t, ger, 40)
        return img, SICAK
    return f


# ---------------- 10) kahkaha ----------------
def s_gulus(t0, t1):
    m = Mekan('ada', AKSAM)
    saka = T('Şaka') - 0.1

    def f(t, u):
        v = t - t0
        if t < saka:
            img, yer = m.kare(t, 1.10 + 0.08 * u, 540, 1030)
            K(img, yer, 'sz_sakin', 545, 1250, 480, t, ton=AKSAM_TON)
            K(img, yer, 'k1_gul', 240, 1420, 690, t, faz=1.0, ton=AKSAM_TON, zipla=42)
            K(img, yer, 'k2_gul', 840, 1410, 660, t, faz=2.8, ton=AKSAM_TON, zipla=42)
            hahaha(img, t, t0, 330, 650, 2); hahaha(img, t, t0 + 0.12, 780, 720, 8)
            img = sallan(img, t, t0 + 0.05, 16)
            return img, SICAK
        k = sm(saka, t1, t)
        img, yer = m.kare(t, 1.6 + 0.15 * k, 540, 1000, bulanik=3, koyu=0.35)
        parlama(img, 540, 900, 520, (10, 20, 190), 0.55)
        kar(img, 'sz_sakin', 540, lerp(2000, 2080, k), lerp(1300, 1420, k), t, golge_=False, ton=(170, 180, 255))
        return img, ICERI
    return f


# ---------------- 11) fidye ----------------
def s_fidye(t0, t1):
    m = Mekan('ada', GUNDUZ)
    ser = T('Serbest') - 0.1

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.10 + 0.06 * u, 540, 1030)
        if t < ser:
            K(img, yer, 'k1_sirit', 205, 1290, 570, t, faz=1.0)
            K(img, yer, 'k2_sirit', 885, 1280, 540, t, faz=2.0)
            k = sm(0, 0.28, v)
            x, y, s = yer(540, lerp(500, 1450, k * k), 660)
            golge(img, x, y - 20, s * 1.1, k)
            esya(img, 'sandik', x, y, s)
            kivilcim(img, t, t0 + 0.28, 540, 1150, 80, seed=21)
            img = sallan(img, t, t0 + 0.28, 34)
        else:
            k = sm(ser, t1 + 0.2, t)
            K(img, yer, 'k1_gul', 190, 1270, 500, t, faz=1.0)
            K(img, yer, 'k2_gul', 905, 1265, 480, t, faz=2.0)
            K(img, yer, 'sz_gul', 540, 1450, 700 + 80 * k, t, zipla=26)
            kivilcim(img, t, ser, 540, 800, 90, seed=23)
            img = sallan(img, t, ser, 16)
        return img, SICAK
    return f


# ---------------- 12) donanma ----------------
def s_donanma(t0, t1):
    m = Mekan('liman', GUNDUZ)
    gemi_ = T('gemilerle') - 0.15

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.02 + 0.08 * u, 540, 1000)
        for i, (bx, by, gen, gec) in enumerate(((150, 880, 200, 0.45), (890, 900, 230, 0.6), (520, 870, 150, 0.8), (330, 1010, 400, 0.0), (790, 1090, 480, 0.2))):
            k = sm(gec * 0.6, gec * 0.6 + 1.1, v)
            x, y, s = yer(bx + 900 * (1 - k), by + 6 * math.sin(t * 2.4 + i), gen)
            esya(img, 'gemi_roma', x, y, s, aci=1.5 * math.sin(t * 2 + i), ayna=True)
        K(img, yer, 'sz_kizgin', 330, 1560, 640, t, ayna=True)
        return img, SICAK
    return f


# ---------------- 13) hâlâ koyda ----------------
def s_baskin(t0, t1):
    m = Mekan('ada_gece', GECE_G)
    fark = T('aynı') - 0.05

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.05 + 0.12 * u, 540, 1020)
        for i, (bx, by, gen, gec) in enumerate(((100, 800, 230, 0.2), (985, 805, 250, 0.45), (640, 785, 170, 0.8))):
            k = sm(gec, gec + 1.1, v)
            x, y, s = yer(bx + (-420 if bx < 540 else 420) * (1 - k), by + 4 * math.sin(t * 2 + i), gen)
            r, a, (ax, ay) = ES['gemi_roma']
            esya(img, 'gemi_roma', x, y, s, alfa=k, ayna=bx > 540)
        parlama(img, 260, 1150, 380, (20, 90, 190), 0.4 + 0.08 * math.sin(t * 13))
        uyan = t >= t1 - 0.55
        x, y, h = yer(100, 1330, 430)
        kar(img, 'k1_sok' if uyan else 'k1_esne', x if not uyan else yer(260, 0, 0)[0], y, h, t, ton=GECE_TON, aci=0 if uyan else -90, golge_=uyan)
        if not uyan:
            zzz(img, t, x + h * 0.80, y - h * 0.22)
        x, y, h = yer(985, 1450, 420)
        kar(img, 'k2_sok' if uyan else 'k2_esne', x if not uyan else yer(820, 0, 0)[0], y, h, t, ton=GECE_TON, aci=0 if uyan else 90, golge_=uyan)
        if uyan:
            isik_patlamasi(img, max(0, 1 - (t - (t1 - 0.55)) / 0.2), (40, 90, 180))
        img = sallan(img, t, t1 - 0.55, 30)
        return img, ICERI
    return f


# ---------------- 14) zindan ----------------
def s_zindan(t0, t1):
    m = Mekan('zindan')
    zin = T('zindana') - 0.2

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.04 + 0.10 * u, 540, 1010)
        K(img, yer, 'k1_korku', 330, 1400, 700, t, faz=1.0, titre=3)
        K(img, yer, 'k2_korku', 760, 1390, 660, t, faz=2.4, titre=3)
        k = sm(zin - 0.25, zin, t)
        parmaklik(img, k * k)
        kivilcim(img, t, zin, 540, 1340, 70, seed=31)
        img = sallan(img, t, t0 + 0.02, 18)
        img = sallan(img, t, zin, 44)
        return img, ICERI
    return f


# ---------------- 15) vali / söz ----------------
def s_vali(t0, t1):
    m = Mekan('liman', GUNDUZ)
    cez = T('cezayı') - 0.12; tam = T('Tam') - 0.08

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.30 + 0.06 * u, 540, 1060, bulanik=3, koyu=1 - 0.5 * sm(tam, tam + 0.25, t))
        if t < cez:
            K(img, yer, 'vali', 540, 1450, 690, t)
            balon(img, ['HMM...'], 790, 620, 690, 780, v - 0.08, boy=100)
            for i in range(3):
                k = (v * 0.8 + i / 3) % 1
                yazi_yuzen(img, '?', 180 + 60 * math.sin(i * 3), 900 - 240 * k, 150, BEYAZ, 15 * math.sin(k * 6), 1.0, sm(0, 0.2, k) * (1 - sm(0.7, 1, k)))
        else:
            k = sm(cez, cez + 0.35, t)
            K(img, yer, 'vali', lerp(540, 900, k), 1350, lerp(740, 480, k), t, ton=(150, 150, 150))
            K(img, yer, 'sz_kizgin', lerp(-250, 430, k), 1470, 780, t)
        damga(img, 'SÖZÜNÜ TUTTU', t - tam, 390)
        img = sallan(img, t, tam + 0.14, 40)
        return img, ICERI
    return f


# ---------------- 16) isim ----------------
def isinlar(img, t, cx, cy, renk, a):
    if a <= 0.01:
        return
    srf, c, buf = tuval(W // 2, H // 2)
    c.translate(cx / 2, cy / 2); c.rotate(t * 0.25)
    for i in range(14):
        yol(c, [(0, 0), (1500 * math.cos(i / 14 * TAU), 1500 * math.sin(i / 14 * TAU)), (1500 * math.cos((i + 0.42) / 14 * TAU), 1500 * math.sin((i + 0.42) / 14 * TAU))])
    rgb(c, renk, 0.20 * a); c.fill(); srf.flush()
    koy_katman(img, cv2.resize(buf, (W, H)))


def s_isim(t0, t1):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.clip(1 - np.hypot(xx - 540, yy - 1000) / 1100, 0, 1)
    zk = np.dstack([14 + 16 * d, 8 + 12 * d, 14 + 40 * d]).astype(np.uint8)
    za = np.dstack([10 + 30 * d, 14 + 90 * d, 40 + 150 * d]).astype(np.uint8)
    jul = T('Julius') - 0.1
    ad_ = yazi([('JULIUS', ANTON, 230, ALTIN, 14), ('SEZAR!', ANTON, 290, ALTIN, 16)], aralik=0)
    soru = yazi([('O GENCİN ADI...', ANTON, 130, BEYAZ, 10)])
    tz = Toz(90, (90, 190, 255), (6, -60), 41, buyuk=0.10, guc=0.7)

    def f(t, u):
        v = t - t0
        if t < jul:
            img = zk.copy()
            isinlar(img, t, 540, 1000, (255, 90, 40), 0.7)
            kar(img, 'sz_kahraman', 540, 1640, 1020 + 60 * sm(0, jul - t0, v), t, ton=(12, 8, 10), golge_=False)
            koy(img, soru, 540, 340, 1.0 + 0.25 * (1 - sm(0, 0.2, v)), sm(0, 0.12, v))
            return img, ICERI
        k = sm(jul, jul + 0.3, t)
        img = za.copy()
        isinlar(img, t, 540, 1000, (255, 226, 130), 1.0)
        kar(img, 'sz_kahraman', 540, 1780, lerp(1100, 960, k) + 30 * sm(jul, t1, t), t, golge_=False)
        tz.ciz(img, t)
        kivilcim(img, t, jul, 540, 520, 130, seed=42)
        koy(img, ad_, 540, 390, 1.9 - 0.9 * k + 0.03 * sm(jul, t1, t), sm(jul, jul + 0.08, t))
        isik_patlamasi(img, max(0, 1 - (t - jul) / 0.28), (150, 190, 230))
        img = sallan(img, t, jul + 0.05, 42)
        return img, SICAK
    return f


# ---------------- 17) sence ----------------
def s_son(t0, t1):
    m = Mekan('guverte', GUN_BATIMI)
    bas_kare = s_kanca(0.0, T2)(0.0, 0.0)[0]

    def f(t, u):
        v = t - t0
        img, yer = m.kare(t, 1.18 - 0.08 * sm(0, t1 - t0, v), 540, 1010)
        K(img, yer, 'sz_kahraman', 540, 1310, 710, t, ton=AKSAM_TON)
        K(img, yer, 'k1_korku', 230, 1460, 560, t, faz=1.0, ton=AKSAM_TON, titre=7)
        K(img, yer, 'k2_korku', 850, 1455, 540, t, faz=2.0, ton=AKSAM_TON, titre=7)
        balon(img, ['EYVAH...'], 250, 760, 245, 920, v - 0.5, boy=86)
        k = sm(t1 - 0.55, t1 - 0.2, t)
        if k > 0:
            img = cv2.addWeighted(bas_kare, k, img, 1 - k, 0)
        return img, SICAK
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_deniz), ('03', T3, s_gumus), ('04', T4, s_elli), ('05', T5, s_gunler), ('06', T6, s_reis),
         ('07', T7, s_sus), ('08', T8, s_siir), ('09', T9, s_tehdit), ('10', T10, s_gulus), ('11', T11, s_fidye), ('12', T12, s_donanma),
         ('13', T13, s_baskin), ('14', T14, s_zindan), ('15', T15, s_vali), ('16', T16, s_isim), ('17', T17, s_son)]


def E(a, b, satirlar, y=330):
    return etiket(a, b, satirlar, y)


YAZILAR = [
    E(0.0, T('rehine') - 0.1, [('KORSANLAR', ANTON, 180, BEYAZ, 12), ('FİDYE İSTEDİ...', ANTON, 140, SARI, 11)]),
    E(T('rehine') - 0.05, T('Bu') - 0.1, [('REHİNE', ANTON, 170, BEYAZ, 12), ('GÜLDÜ?!', ANTON, 220, KIRMIZI, 13)]),
    E(T2 + 0.03, T('Yirmi') - 0.1, [('MÖ 75', ANTON, 270, ALTIN, 14)]),
    E(T('Yirmi') - 0.05, T('eline') - 0.15, [('25 YAŞINDA', ANTON, 150, SARI, 11), ('BİR ROMALI', ANTON, 130, BEYAZ, 10)]),
    E(T('eline') - 0.1, T3 - 0.03, [('YAKALANDI!', ANTON, 210, KIRMIZI, 13)]),
    E(T('Bir') - 0.02, T5 - 0.03, [('1 TONDAN FAZLA', ANTON, 130, BEYAZ, 10), ('GÜMÜŞ!', ANTON, 240, ALTIN, 14)]),
    E(T5 + 0.03, T('otuz') - 0.15, [('PARAYI', ANTON, 160, BEYAZ, 11), ('BEKLERKEN...', ANTON, 140, SARI, 11)]),
    E(T6 + 0.03, T7 - 0.03, [('ESİR Mİ?', ANTON, 150, BEYAZ, 11), ('REİS Mİ?', ANTON, 180, SARI, 12)], 290),
    E(T8 + 0.03, T('cahil') - 0.12, [('ŞİİR', ANTON, 220, SARI, 13), ('OKUYOR!', ANTON, 140, BEYAZ, 10)]),
    E(T('Şaka') - 0.1, T11 - 0.03, [('ŞAKA', ANTON, 210, BEYAZ, 12), ('SANDILAR...', ANTON, 170, KIRMIZI, 12)]),
    E(T11 + 0.1, T('Serbest') - 0.12, [('FİDYE ÖDENDİ', ANTON, 150, ALTIN, 11)]),
    E(T('Serbest') - 0.08, T12 - 0.03, [('SERBEST!', ANTON, 240, SARI, 14)]),
    E(T12 + 0.03, T13 - 0.03, [('MİLET\'TEN', ANTON, 180, BEYAZ, 12), ('DONANMA!', ANTON, 210, SARI, 13)]),
    E(T13 + 0.03, T14 - 0.03, [('HÂLÂ', ANTON, 200, SARI, 13), ('ORADALAR...', ANTON, 150, BEYAZ, 11)]),
    E(T14 + 0.03, T15 - 0.03, [('BERGAMA', ANTON, 210, BEYAZ, 12), ('ZİNDANI', ANTON, 180, SARI, 12)], 300),
    E(T15 + 0.03, T('kendisi') - 0.05, [('VALİ', ANTON, 170, SARI, 12), ('OYALANDI...', ANTON, 115, BEYAZ, 9)], 290),
    E(T17 + 0.02, IS.sure - 0.5, [('ONU TANISALARDI', ANTON, 130, BEYAZ, 10), ('NE YAPARDI?', ANTON, 180, SARI, 12)], 300),
    cagri(T('onu') + 0.25, IS.sure - 0.5, y=1700),
    not_(0.0, T('Bu'), 'canlandırma', y=1740),
    not_(T2, T3, 'kaynak: Plutarkhos, Suetonius', y=1740),
]

ALT = IS.altyazi([('milattan önce yetmiş beş.', 'MÖ 75.'), ('Yirmi beş yaşında', '25 yaşında'), ('Yirmi talant', '20 talant'), ('otuz sekiz gün', '38 gün')], y=1540)

SES = dict(vurgular=[[0.1, 'davul'], [T('rehine'), 'buum'], [T('Bu'), 'davul'], [T2, 'davul'], [T('eline') - 0.1, 'buum'], [T3, 'davul'], [T('talant') + 0.6, 'cin'],
                     [T('elliye') + 0.8, 'cin'], [T('Bir'), 'buum'], [T5, 'davul'], [T6, 'davul'], [T('susmalarını') - 0.1, 'buum'], [T8, 'cin'], [T('cahil') - 0.1, 'davul'],
                     [T9, 'davul'], [T('gereceğim!'), 'buum'], [T('Şaka'), 'davul'], [T11 + 0.28, 'buum'], [T11 + 0.3, 'cin'], [T('Serbest'), 'cin'], [T12, 'davul'],
                     [T14 - 0.55, 'buum'], [T('zindana') - 0.2, 'ors'], [T('Tam') + 0.06, 'buum'], [T16, 'davul'], [T('Julius') - 0.1, 'buum'], [T17, 'davul']],
           ortam=[[0.0, T3, 'ruzgar'], [T7, T8 - T7, 'ates'], [T13, T14 - T13, 'ates']], dizi='hicaz',
           bolumler=[[0.0, 'ritim'], [T2, 'gizem'], [T3, 'ritim'], [T5, 'sakin'], [T7, 'gizem'], [T8, 'sakin'], [T9, 'gizem'], [T10, 'ritim'],
                     [T12, 'yuce'], [T13, 'gizem'], [T14, 'ritim'], [T15, 'gizem'], [T16, 'yuce']])
SES['finale'] = T('Julius') - 0.1

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

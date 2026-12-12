# 16.12: Antikythera düzeneği.  Kullanım: python3 video.py <iş klasörü> [sahne adları | --t=sn]
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor'))
from seri import *

IS = Is(sys.argv[1])
P = IS.yol
TAU = 2 * math.pi

T2, T3, T4 = IS.t('Denizin'), IS.t('Yıl'), IS.t('Aşınmış')
T5, T6, T7 = IS.t('Asıl'), IS.t("Güneş'i,"), IS.t('Kolu')
T8, T9, T10 = IS.t('Olimpiyatların'), IS.t('Bu', 1), IS.t('Peki')


def kelime_t(k, n=0):
    return IS.t(k, n, pay=0.0)


# ---------------- ortak: su ----------------
def su_zemin():
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    d = [(0.0, (70, 48, 8)), (0.30, (118, 92, 22)), (0.42, (96, 68, 22)), (1.0, (40, 22, 6))]
    out = np.zeros((H, 3), np.float32)
    for (a, ca), (b, cb) in zip(d, d[1:]):
        m = (y[:, 0] >= a) & (y[:, 0] <= b)
        k = ((y[m, 0] - a) / (b - a))[:, None]
        out[m] = np.array(ca) * (1 - k) + np.array(cb) * k
    return np.repeat(out[:, None, :], W, 1).astype(np.uint8)


def isik_huzmeleri():
    r = np.random.default_rng(7)
    katlar = []
    for j in range(2):
        k = np.zeros((H // 8, W // 8), np.float32)
        for i in range(6):
            x = r.uniform(0, W / 8); g = r.uniform(3, 11); egim = 26 + r.uniform(-6, 6)
            pts = np.array([[x, 0], [x + g, 0], [x + g * 2.6 + egim, H / 8], [x + egim - g, H / 8]], np.int32)
            cv2.fillConvexPoly(k, pts, float(r.uniform(0.35, 1.0)))
        k = cv2.GaussianBlur(k, (0, 0), 3) * np.linspace(1.0, 0.05, H // 8)[:, None]
        k = cv2.resize((k * 255).astype(np.uint8), (W, H))
        katlar.append(cv2.merge([cv2.convertScaleAbs(k, alpha=0.62), cv2.convertScaleAbs(k, alpha=0.52), cv2.convertScaleAbs(k, alpha=0.22)]))
    return katlar


SU = su_zemin()
HUZME = isik_huzmeleri()


def huzme(img, t, guc=0.75):
    a = guc * (0.55 + 0.45 * math.sin(t * 1.3)); b = guc * (0.55 + 0.45 * math.sin(t * 1.9 + 2.2))
    dx = int(26 * math.sin(t * 0.55))
    cv2.add(img, cv2.convertScaleAbs(np.roll(HUZME[0], dx, 1), alpha=a), img)
    cv2.add(img, cv2.convertScaleAbs(np.roll(HUZME[1], -dx, 1), alpha=b), img)


_rb = np.random.default_rng(11)
KABARCIK = [(float(_rb.uniform(40, W - 40)), float(_rb.uniform(0, H)), float(_rb.uniform(3, 13)), float(_rb.uniform(70, 230)), float(_rb.uniform(0, TAU))) for _ in range(34)]


def kabarciklar(img, t, adet=34, x0=None, y0=None, seed=0):
    for i, (x, y, r, v, faz) in enumerate(KABARCIK[:adet]):
        yy = (y - v * t) % (H + 60) - 30
        xx = x + 14 * math.sin(t * 2.1 + faz)
        if x0 is not None:  # tek kaynaktan yükselen
            u = (t * v / 420 + i / adet) % 1.0
            xx = x0 + 60 * math.sin(faz + t * 3) * u + (x % 60 - 30) * u; yy = y0 - u * 760
            r = 4 + r * u
        cv2.circle(img, (int(xx * 4), int(yy * 4)), int(r * 4), (215, 195, 140), 2, cv2.LINE_AA, shift=2)
        cv2.circle(img, (int((xx - r * 0.35) * 4), int((yy - r * 0.35) * 4)), int(r * 1.2), (255, 245, 225), -1, cv2.LINE_AA, shift=2)


def deniz_arka():
    pl = Plaka('deniz', 40, sis=((100, 70, 24), 4.5, 7.5, 0.97), zmin=2.0)
    pl.rgb = cv2.multiply(pl.rgb, np.full_like(pl.rgb, 1) * np.array((250, 222, 140), np.uint8), scale=1 / 255)

    def f(t, z=1.0, px=0.0, py=0.0, d=0.0, tx=0.0):
        m = pl.harita(z=z, px=px, py=py, d=d, tx=tx)
        return ustune(SU.copy(), rm(pl.rgb, m), rm(pl.a, m))
    return f


KUTLE = None


def kutle_sprite():
    global KUTLE
    if KUTLE is None:
        KUTLE = kirp(*oku(P, 'kutle'))
    return KUTLE


def disliler():
    A = kirp(*oku(P, 'disli_a')); B = kirp(*oku(P, 'disli_b')); C = kirp(*oku(P, 'disli_c'))
    return A, B, C


class Takim:
    """birbirine geçen üç dişli; aci: ana dişlinin açısı (derece, saat yönü tersine)"""
    def __init__(s, cx, cy, Ra, sprites, fi_b=-38.0, fi_c=142.0):
        A, B, C = sprites
        s.A = dict(sp=A, n=60, R=Ra, c=(cx, cy))
        s.alt = []
        for sp, n, fi in ((B, 40, fi_b), (C, 30, fi_c)):
            R = Ra * n / 60
            d = Ra + R - 0.075 * (Ra + R) / 2
            c = (cx + d * math.cos(math.radians(fi)), cy - d * math.sin(math.radians(fi)))
            f1 = ((fi - 180 / 60) / (360 / 60)) % 1.0
            g2 = (-f1) % 1.0
            th0 = fi + 180 - g2 * 360 / n
            s.alt.append(dict(sp=sp, n=n, R=R, c=c, th0=th0))

    def ciz(s, img, aci, olcek=1.0, alfa=1.0, ofs=(0, 0), golge=True):
        for d, th in [(s.A, aci)] + [(d, d['th0'] - aci * 60 / d['n']) for d in s.alt]:
            rgb, a = d['sp']
            k = d['R'] / (a.shape[1] / 2 - 6) * olcek
            x = s.A['c'][0] + (d['c'][0] - s.A['c'][0]) * olcek + ofs[0]; y = s.A['c'][1] + (d['c'][1] - s.A['c'][1]) * olcek + ofs[1]
            if golge:
                sprite(img, np.zeros_like(rgb), a, x + 14, y + 22, k, th, 0.45 * alfa)
            sprite(img, rgb, a, x, y, k, th, alfa)


def koyu_fon(merkez=(540, 860), ic=(34, 46, 70), dis_=(6, 8, 16)):
    """renkler RGB"""
    srf, c, buf = tuval()
    g = cairo.RadialGradient(merkez[0], merkez[1], 40, merkez[0], merkez[1], 1250)
    g.add_color_stop_rgb(0, ic[0] / 255, ic[1] / 255, ic[2] / 255); g.add_color_stop_rgb(1, dis_[0] / 255, dis_[1] / 255, dis_[2] / 255)
    c.set_source(g); c.paint(); srf.flush()
    return buf[..., :3].copy()


# ---------------- 1) kanca: paslı taş ----------------
def s_kanca(t0, t1):
    deniz = deniz_arka()
    rgb, a = kutle_sprite()
    h, w = a.shape
    r = np.random.default_rng(3)
    catlaklar = []
    mx, my = w * 0.52, h * 0.50
    for k in range(7):
        an = k / 7 * TAU + r.uniform(-0.3, 0.3); x, y = mx, my; pts = [(x, y)]
        for i in range(14):
            an += r.uniform(-0.7, 0.7); L = r.uniform(18, 40)
            x += math.cos(an) * L; y += math.sin(an) * L; pts.append((x, y))
        catlaklar.append(np.array(pts, np.int32))
    ac = kelime_t('bir') - 0.05

    def f(t, u):
        img = deniz(t, z=1.45 + 0.22 * u, py=-30, d=0.05 * u)
        img = cv2.convertScaleAbs(img, alpha=0.55)
        huzme(img, t, 0.8)
        n = 2 + 13 * sm(0.15, 2.3, t)
        kat = np.zeros((h, w), np.uint8)
        for c in catlaklar:
            cv2.polylines(kat, [c[:int(min(n, len(c)))]], False, 255, int(5 + 9 * sm(1.6, 2.8, t)), cv2.LINE_AA)
        kat = cv2.bitwise_and(kat, a)
        isik = cv2.resize(cv2.GaussianBlur(cv2.resize(kat, (w // 4, h // 4)), (0, 0), 6), (w, h))
        k = 0.9 + 0.25 * math.sin(t * 19) + 1.6 * sm(1.7, 3.0, t)
        sp = cv2.add(rgb, cv2.merge([cv2.convertScaleAbs(isik, alpha=0.25 * k), cv2.convertScaleAbs(isik, alpha=0.8 * k), cv2.convertScaleAbs(isik, alpha=1.3 * k)]))
        sp = cv2.add(sp, cv2.merge([cv2.convertScaleAbs(kat, alpha=0.4), cv2.convertScaleAbs(kat, alpha=0.8), kat]))
        olc = (940 / w) * (0.86 + 0.20 * u) * (1 + 0.10 * (1 - sm(0, 0.35, t)))
        sx, sy = sarsinti(t, ac, 30)
        cx, cy = 540 + sx, 880 + 12 * math.sin(t * 1.7) + sy
        parlama(img, cx, cy, 620, (60, 140, 220), 0.35 + 0.45 * sm(ac, ac + 0.5, t))
        sprite(img, sp, a, cx, cy, olc, 3.0 * math.sin(t * 0.9) - 2)
        kivilcim(img, t, ac, cx, cy, 70, seed=2)
        toz_bulutu(img, t, ac, cx, cy + 60, 22, 520, 1.3, (120, 120, 70), 5, 70)
        kabarciklar(img, t)
        fl = sm(t1 - 0.22, t1, t)
        isik_patlamasi(img, fl, (90, 190, 255))
        return img, ICERI
    return f


# ---------------- 2) içinden dişliler ----------------
def s_bilgisayar(t0, t1):
    deniz = deniz_arka()
    takim = Takim(510, 910, 330, disliler())

    def f(t, u):
        v = t - t0
        img = deniz(t, z=1.6 + 0.1 * u, py=-30)
        img = cv2.convertScaleAbs(img, alpha=0.38)
        huzme(img, t, 0.5)
        k = sm(0, 0.55, v)
        parlama(img, 540, 880, 700, (50, 150, 240), 0.75 - 0.3 * sm(0.3, 1.5, v))
        takim.ciz(img, 26 * v + 60 * (1 - math.exp(-v * 3)), olcek=(0.25 + 0.75 * k) * (1 + 0.06 * u), ofs=(0, 0))
        kivilcim(img, t, t0 + 0.02, 540, 880, 110, seed=4)
        kabarciklar(img, t, 24)
        isik_patlamasi(img, 1 - sm(0, 0.35, v), (90, 190, 255))
        return img, ICERI
    return f


# ---------------- 3) 1901: sünger avcısı ----------------
def s_dalgic(t0, t1):
    deniz = deniz_arka()
    D = kirp(*oku(P, 'dalgic'))
    rgb, a = kutle_sprite()
    dh, dw = D[1].shape
    al = kelime_t('gemiden') - 0.05

    def f(t, u):
        v = t - t0
        img = deniz(t, z=1.04 + 0.12 * u, px=40 * u, d=0.12 * u, tx=0.3 * u)
        huzme(img, t, 0.85)
        in_ = sm(0, 2.0, v)
        x = 700 - 40 * in_; y = lerp(-250, 830, in_) + 8 * math.sin(t * 2.2)
        olc = 800 / dh
        cek = sm(al, al + 1.0, t)
        kx, ky = 335 + 130 * cek, 1225 - 190 * cek
        if t >= al - 1.2:
            parlama(img, kx, ky, 230, (50, 150, 230), 0.55 + 0.2 * math.sin(t * 8))
        sprite(img, np.zeros_like(D[0]), D[1], x + 20, y + 26, olc, -4 * cek, 0.35)
        sprite(img, D[0], D[1], x, y, olc, 3 * math.sin(t * 1.4) - 5 * cek)
        sprite(img, rgb, a, kx, ky, (250 + 40 * cek) / a.shape[1], 8 * math.sin(t * 2) * cek)
        kabarciklar(img, t, 20, x0=x + 10, y0=y - 330)
        kabarciklar(img, t * 0.7, 14)
        toz_bulutu(img, t, al, 335, 1270, 18, 320, 1.4, (120, 120, 80), 8, 55)
        return img, TEAL
    return f


# ---------------- 4) tarama: içindeki dişliler ----------------
def disli_cizgi(c, x, y, R, n, aci, renk, a=1.0, kal=4.0):
    pts = []
    for i in range(n * 4):
        th = aci + i / (n * 4) * TAU
        r = R * (0.90, 0.96, 1.0, 0.96)[i % 4]
        pts.append((x + r * math.cos(th), y + r * math.sin(th)))
    yol(c, pts); rgb(c, renk, a); c.set_line_width(kal); c.stroke()
    c.arc(x, y, R * 0.76, 0, TAU); c.stroke()
    c.arc(x, y, R * 0.14, 0, TAU); c.stroke()
    for k in range(4):
        th = aci + k / 4 * TAU
        c.move_to(x + R * 0.14 * math.cos(th), y + R * 0.14 * math.sin(th)); c.line_to(x + R * 0.76 * math.cos(th), y + R * 0.76 * math.sin(th)); c.stroke()


def s_tarama(t0, t1):
    fon = koyu_fon((540, 860), (18, 52, 66), (3, 10, 16))
    rgb_, a = kutle_sprite()
    h, w = a.shape
    olc = 960 / w
    ciz_t = kelime_t('onlarca')
    DISLI = [(-95, -40, 200, 48, 0.5), (190, 130, 120, 30, -0.83), (-205, -230, 82, 22, -1.2), (120, -200, 105, 26, -0.95), (-190, 185, 115, 28, -0.87),
             (60, 40, 70, 18, 1.4), (245, -55, 64, 16, -1.5), (-30, 250, 88, 22, 1.1)]

    def f(t, u):
        v = t - t0
        img = fon.copy()
        cx, cy = 540, 860
        sprite(img, rgb_, a, cx, cy, olc * (0.98 + 0.06 * u), 0)
        cizgi = lerp(cy - 520, cy + 520, sm(0.25, ciz_t - t0 + 0.7, v))
        rontgen = fon.copy()
        sprite(rontgen, cv2.convertScaleAbs(rgb_, alpha=0.32), a, cx, cy, olc * (0.98 + 0.06 * u), 0)
        srf, c, buf = tuval()
        for dx, dy, R, n, om in DISLI:
            for kal, al in ((13, 0.20), (4.5, 0.95)):
                disli_cizgi(c, cx + dx, cy + dy, R, n, om * t, (110, 235, 255) if kal > 6 else (200, 250, 255), al, kal)
        srf.flush()
        ust = H if cizgi >= cy + 515 else int(np.clip(cizgi, 0, H))
        img[:ust] = rontgen[:ust]
        koy_katman(img, buf[:ust])
        if cy - 515 < cizgi < cy + 515:
            y = int(cizgi)
            cv2.line(img, (30, y), (W - 30, y), (255, 240, 160), 5, cv2.LINE_AA)
            parlama(img, 540, y, 120, (120, 90, 20), 1.0)
            cv2.line(img, (30, y - 14), (W - 30, y - 14), (130, 110, 60), 2, cv2.LINE_AA)
        return img, TEAL
    return f


# ---------------- 5) asıl mesele ----------------
def s_merak(t0, t1):
    fon = koyu_fon((540, 860), (70, 44, 18), (8, 5, 6))
    takim = Takim(510, 900, 360, disliler(), fi_b=-52.0, fi_c=128.0)
    soru = yazi([('?', ANTON, 620, ALTIN, 16)])
    vur = kelime_t('yaptığıydı!')

    def f(t, u):
        v = t - t0
        img = fon.copy()
        aci = 20 * v + 45 * v * v
        takim.ciz(img, aci, olcek=1.0 + 0.55 * u * u)
        img = cv2.convertScaleAbs(img, alpha=1 - 0.45 * sm(vur - 0.15, vur, t))
        if t >= vur:
            k = sm(vur, vur + 0.22, t)
            parlama(img, 540, 860, 520, (30, 120, 220), 0.8 * k)
            koy(img, soru, 540, 850, 1.7 - 0.7 * k + 0.12 * sm(vur, t1, t), k)
        sx, sy = sarsinti(t, vur, 26)
        if sx or sy:
            img = cv2.warpAffine(img, np.float32([[1.03, 0, sx - 16], [0, 1.03, sy - 29]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        isik_patlamasi(img, sm(t1 - 0.2, t1, t), (90, 180, 255))
        return img, ICERI
    return f


# ---------------- 6) gökyüzü ----------------
def kure_ciz(c, x, y, R, acik, koyu, isik=(-0.45, -0.45)):
    g = cairo.RadialGradient(x + R * isik[0], y + R * isik[1], R * 0.05, x, y, R * 1.15)
    g.add_color_stop_rgb(0, acik[0] / 255, acik[1] / 255, acik[2] / 255)
    g.add_color_stop_rgb(1, koyu[0] / 255, koyu[1] / 255, koyu[2] / 255)
    c.set_source(g); c.arc(x, y, R, 0, TAU); c.fill()


def s_gok(t0, t1):
    fon = koyu_fon((540, 700), (22, 30, 62), (3, 4, 14))
    r = np.random.default_rng(9)
    for i in range(420):
        x, y = int(r.uniform(0, W)), int(r.uniform(0, H)); g = r.uniform(60, 235)
        cv2.circle(fon, (x, y), int(1 + (r.random() > 0.94) + (r.random() > 0.98)), (g, g * 0.95, g * 0.9), -1, cv2.LINE_AA)
    ay_t = kelime_t("Ay'ı"); tut = kelime_t('tutulmaları'); hes = kelime_t('hesaplıyordu!')
    gunes_y = yazi([('GÜNEŞ', ANTON, 92, ALTIN, 7)]); ay_y = yazi([('AY', ANTON, 92, BEYAZ, 7)])
    tut_y = yazi([('TUTULMA!', ANTON, 150, SARI, 10)])

    def f(t, u):
        img = fon.copy()
        sx, sy = 540, 520          # Güneş
        ex, ey = 540, 1060         # Dünya
        srf, c, buf = tuval()
        # tunç yörünge halkaları
        for R, kal in ((250, 7), (540, 5)):
            c.arc(ex, ey, R, 0, TAU); rgb(c, (205, 160, 80), 0.75); c.set_line_width(kal); c.stroke()
            for i in range(72):
                th = i / 72 * TAU + t * (0.06 if R > 300 else -0.1)
                c.move_to(ex + (R - 12) * math.cos(th), ey + (R - 12) * math.sin(th)); c.line_to(ex + (R + 4) * math.cos(th), ey + (R + 4) * math.sin(th))
            c.set_line_width(2.5); rgb(c, (225, 185, 110), 0.55); c.stroke()
        nabiz = 1 + 0.03 * math.sin(t * 5)
        tutk = sm(tut - 0.05, tut + 0.75, t)
        hale(c, sx, sy, 330 * nabiz, (255, 190, 70), 0.55)
        for i in range(26):
            th = i / 26 * TAU + t * 0.25
            L = 150 + 45 * math.sin(i * 2.7 + t * 3)
            c.move_to(sx + 105 * math.cos(th), sy + 105 * math.sin(th)); c.line_to(sx + L * math.cos(th), sy + L * math.sin(th))
        c.set_line_width(5); rgb(c, (255, 205, 90), 0.55); c.stroke()
        kure_ciz(c, sx, sy, 118, (255, 250, 200), (245, 140, 20), (0, 0))
        kure_ciz(c, ex, ey, 100, (110, 190, 240), (8, 30, 70))
        c.save(); c.arc(ex, ey, 100, 0, TAU); c.clip()
        for dx, dy, rr in ((-30, -25, 38), (25, 20, 46), (50, -45, 22), (-50, 45, 24)):
            xx = ex + ((dx + t * 14 + 100) % 200) - 100
            c.arc(xx, ey + dy, rr, 0, TAU); rgb(c, (70, 140, 80), 0.75); c.fill()
        kure_ciz_golge = cairo.RadialGradient(ex - 40, ey - 40, 20, ex, ey, 110)
        kure_ciz_golge.add_color_stop_rgba(0.4, 0, 0, 0, 0); kure_ciz_golge.add_color_stop_rgba(1, 0, 0, 0.05, 0.75)
        c.set_source(kure_ciz_golge); c.arc(ex, ey, 100, 0, TAU); c.fill()
        c.restore()
        # Ay: dolanır, sonra Güneş'in önüne gelir
        th = -2.7 + 1.0 * (t - t0)
        mx, my = ex + 250 * math.cos(th), ey + 250 * math.sin(th)
        ax, ay = lerp(mx, sx + 6 * math.sin(t), tutk), lerp(my, sy, tutk)
        R = lerp(52, 116, tutk)
        if tutk > 0.6:
            hale(c, sx, sy, 250, (210, 225, 255), 0.8 * sm(0.75, 1.0, tutk))
        kure_ciz(c, ax, ay, R, (lerp(235, 26, sm(0.4, 0.95, tutk)), lerp(235, 28, sm(0.4, 0.95, tutk)), lerp(240, 40, sm(0.4, 0.95, tutk))), (lerp(90, 2, tutk), lerp(95, 2, tutk), lerp(110, 8, tutk)))
        if tutk > 0.8:
            c.arc(sx, sy, 122, 0, TAU); rgb(c, (255, 244, 214), 0.9 * sm(0.8, 1, tutk)); c.set_line_width(6); c.stroke()
        for i in range(3):
            cc = (i * 137) % 30
            if 0.5 < tutk < 1 or cc < 0:
                pass
        srf.flush()
        koy_katman(img, buf)
        if t < tut - 0.05:
            koy(img, gunes_y, sx, 300, 1.0, sm(t0, t0 + 0.15, t))
        if ay_t <= t < tut - 0.05:
            koy(img, ay_y, mx, my - 120, 1.0, sm(ay_t, ay_t + 0.12, t))
        if t >= tut + 0.45:
            koy(img, tut_y, 540, 300, 1.35 - 0.35 * sm(tut + 0.45, tut + 0.65, t), sm(tut + 0.45, tut + 0.55, t))
            kivilcim(img, t, tut + 0.6, sx + 82, sy - 82, 40, seed=6)
        z = 1.0 + 0.10 * sm(hes, t1, t)
        if z > 1.001:
            img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z)], [0, z, 640 * (1 - z)]]), (W, H))
        return img, GECE
    return f


# ---------------- 7) kolu çevirince ----------------
def s_kol(t0, t1):
    srf, c, buf = tuval()
    gecis(c, 0, 0, W, H, [(0, (58, 34, 18)), (0.5, (40, 23, 12)), (1, (20, 11, 6))]); c.paint()
    r = np.random.default_rng(5)
    for i in range(260):
        y = r.uniform(0, H); x = r.uniform(-200, W)
        c.move_to(x, y); c.curve_to(x + 120, y + r.uniform(-9, 9), x + 260, y + r.uniform(-9, 9), x + r.uniform(250, 520), y)
        rgb(c, (12, 6, 3) if i % 2 else (100, 62, 32), 0.35); c.set_line_width(r.uniform(1, 4)); c.stroke()
    c.arc(520, 880, 520, 0, TAU); rgb(c, (10, 6, 4), 0.55); c.fill()
    c.arc(520, 880, 520, 0, TAU); rgb(c, (176, 128, 62)); c.set_line_width(20); c.stroke()
    for i in range(24):
        th = i / 24 * TAU
        c.arc(520 + 520 * math.cos(th), 880 + 520 * math.sin(th), 9, 0, TAU); rgb(c, (240, 205, 130)); c.fill()
    srf.flush()
    fon = buf[..., :3].copy()
    takim = Takim(505, 870, 285, disliler(), fi_b=-58.0, fi_c=132.0)
    don = kelime_t('çevirince')

    def f(t, u):
        v = t - t0
        aci = 8 * v + 95 * max(t - don, 0)
        img = fon.copy()
        takim.ciz(img, aci)
        d = takim.alt[0]
        x, y = d['c']
        th = math.radians(-(d['th0'] - aci * 60 / d['n']))
        kx, ky = x + 190 * math.cos(th), y + 190 * math.sin(th)
        srf, c, buf = tuval()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for kal, renk, al, ofs in ((52, (0, 0, 0), 0.45, 26), (50, (96, 66, 30), 1, 0), (34, (206, 158, 78), 1, 0), (10, (250, 220, 150), 1, -6)):
            c.move_to(x + ofs, y + ofs); c.line_to(kx + ofs, ky + ofs); rgb(c, renk, al); c.set_line_width(kal); c.stroke()
        c.arc(x, y, 46, 0, TAU); rgb(c, (120, 84, 38)); c.fill()
        kure_ciz(c, x, y, 36, (255, 226, 160), (120, 80, 30))
        c.arc(kx + 18, ky + 30, 64, 0, TAU); rgb(c, (0, 0, 0), 0.4); c.fill()
        kure_ciz(c, kx, ky, 66, (190, 120, 62), (52, 26, 10))
        kure_ciz(c, kx, ky, 26, (255, 226, 160), (120, 80, 30))
        if don - 0.1 < t < don + 1.3:
            for i, rr in enumerate((110, 145)):
                c.arc(x, y, rr + 90, th - 1.1 - i * 0.2, th - 0.45); rgb(c, (255, 240, 200), 0.75 - 0.3 * i); c.set_line_width(9 - 3 * i); c.stroke()
        srf.flush()
        koy_katman(img, buf)
        z = 1.02 + 0.10 * u
        img = cv2.warpAffine(img, np.float32([[z, 0, 540 * (1 - z)], [0, z, 900 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT101)
        return img, SICAK
    return f


# ---------------- 8) olimpiyat takvimi ----------------
def yaprak(c, x, y, aci, L, renk):
    c.save(); c.translate(x, y); c.rotate(aci)
    c.move_to(0, 0); c.curve_to(L * 0.3, -L * 0.30, L * 0.75, -L * 0.24, L, 0); c.curve_to(L * 0.75, L * 0.24, L * 0.3, L * 0.30, 0, 0)
    rgb(c, renk); c.fill()
    c.move_to(2, 0); c.line_to(L * 0.85, 0); rgb(c, (60, 80, 30), 0.7); c.set_line_width(2); c.stroke()
    c.restore()


def s_takvim(t0, t1):
    fon = koyu_fon((540, 860), (48, 60, 52), (6, 9, 10))
    cx, cy = 540, 860
    baslik = yazi([('OLİMPİYAT', ANTON, 128, ALTIN, 9), ('TAKVİMİ', ANTON, 100, BEYAZ, 8)], aralik=0)
    rakam = [yazi([(str(i), ANTON, 96, BEYAZ, 8)]) for i in (1, 2, 3, 4)]
    vur = kelime_t('gösteriyordu!')

    def f(t, u):
        v = t - t0
        img = fon.copy()
        srf, c, buf = tuval()
        c.arc(cx + 18, cy + 28, 340, 0, TAU); rgb(c, (0, 0, 0), 0.45); c.fill()
        gecis(c, cx - 340, cy - 340, cx + 340, cy + 340, [(0, (236, 196, 116)), (0.45, (170, 120, 56)), (0.6, (196, 148, 76)), (1, (92, 62, 30))])
        c.arc(cx, cy, 340, 0, TAU); c.fill()
        secili = 3 if t >= vur else int(max(v - 0.15, 0) * 3.4) % 4
        c.move_to(cx, cy); c.arc(cx, cy, 290, -math.pi / 2 + secili * math.pi / 2, -math.pi / 2 + (secili + 1) * math.pi / 2)
        rgb(c, (255, 232, 140), 0.55 + 0.2 * math.sin(t * 9)); c.fill()
        for R, kal in ((340, 8), (290, 5), (120, 5)):
            c.arc(cx, cy, R, 0, TAU); rgb(c, (70, 46, 20)); c.set_line_width(kal); c.stroke()
        for i in range(48):
            th = i / 48 * TAU
            c.move_to(cx + 298 * math.cos(th), cy + 298 * math.sin(th)); c.line_to(cx + (332 if i % 12 == 0 else 318) * math.cos(th), cy + (332 if i % 12 == 0 else 318) * math.sin(th))
        rgb(c, (60, 38, 16), 0.85); c.set_line_width(4); c.stroke()
        for k in range(4):
            th = k * math.pi / 2
            c.move_to(cx + 120 * math.cos(th), cy + 120 * math.sin(th)); c.line_to(cx + 290 * math.cos(th), cy + 290 * math.sin(th))
        c.set_line_width(5); c.stroke()
        th = -math.pi / 2 + (secili + 0.5) * math.pi / 2
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for kal, renk in ((24, (40, 24, 10)), (12, (250, 224, 160))):
            c.move_to(cx, cy); c.line_to(cx + 262 * math.cos(th), cy + 262 * math.sin(th)); rgb(c, renk); c.set_line_width(kal); c.stroke()
        kure_ciz(c, cx, cy, 56, (255, 226, 160), (100, 66, 24))
        # zeytin dalı çelengi
        buyu = sm(0.25, max(vur - t0, 0.8), v)
        for yon in (-1, 1):
            n = int(17 * buyu)
            for i in range(n):
                th = math.pi / 2 + yon * (0.12 + i * 0.155)
                x, y = cx + 420 * math.cos(th), cy + 420 * math.sin(th)
                for s_ in (-1, 1):
                    yaprak(c, x, y, th + yon * math.pi / 2 + s_ * 0.55, 78, (132, 168, 66) if s_ > 0 else (100, 140, 52))
            if n:
                c.arc(cx, cy, 420, *( (math.pi / 2 + 0.12, math.pi / 2 + 0.12 + n * 0.155) if yon > 0 else (math.pi / 2 - 0.12 - n * 0.155, math.pi / 2 - 0.12)))
                rgb(c, (110, 84, 40)); c.set_line_width(7); c.stroke()
        srf.flush()
        koy_katman(img, buf)
        for k in range(4):
            th = -math.pi / 2 + (k + 0.5) * math.pi / 2
            koy(img, rakam[k], cx + 190 * math.cos(th), cy + 190 * math.sin(th), 1.25 if k == secili else 0.9)
        koy(img, baslik, 540, 250, 1.3 - 0.3 * sm(t0, t0 + 0.2, t), sm(t0, t0 + 0.1, t))
        kivilcim(img, t, vur, cx - 140, cy - 140, 60, seed=12)
        return img, SICAK
    return f


# ---------------- 9) bin yıl ----------------
def s_binyil(t0, t1):
    fon = koyu_fon((540, 800), (56, 40, 30), (6, 4, 6))
    takim = Takim(505, 900, 330, disliler(), fi_b=-45.0, fi_c=135.0)
    say = sayac(t0 + 0.05, t1, 800, 1000, 1.9, 'YIL BOYUNCA', adim=10, buyuk=360, kucuk=110)
    r = np.random.default_rng(21)
    kum = [(r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4.5), r.uniform(150, 420), r.uniform(0, 6)) for _ in range(260)]

    def f(t, u):
        v = t - t0
        img = fon.copy()
        takim.ciz(img, 14 * v, olcek=1.08 - 0.12 * u, alfa=0.55 - 0.25 * u, golge=False)
        for x, y, rr, hz, faz in kum:
            yy = (y + hz * v) % H; xx = x + 18 * math.sin(v * 2 + faz)
            cv2.circle(img, (int(xx * 4), int(yy * 4)), int(rr * 4), (80, 160, 215), -1, cv2.LINE_AA, shift=2)
        say(img, t)
        return img, SICAK
    return f


# ---------------- 10) kim yaptı ----------------
def s_usta(t0, t1):
    pl = Plaka('usta', 43, zmin=3.0)
    tz = Toz(90, (110, 175, 235), (12, -10), 5, buyuk=0.08, guc=0.4)
    siyah = np.full((H, W, 3), (4, 3, 3), np.uint8)
    soru = yazi([('?', ANTON, 300, ALTIN, 12)])
    yorum = kelime_t('Yorumlara')

    def f(t, u):
        v = t - t0
        m = pl.harita(z=1.04 + 0.14 * u, px=-60 + 40 * u, py=30, d=0.10 * u, tx=-0.12 + 0.22 * u)
        img = ustune(siyah, rm(pl.rgb, m), rm(pl.a, m))
        titre = 0.8 + 0.2 * math.sin(t * 17.3) * math.sin(t * 6.1)
        img = cv2.add(img, cv2.convertScaleAbs(rm(pl.isik, m), alpha=titre))
        tz.ciz(img, t)
        koy(img, soru, 330 + 8 * math.sin(t * 2), 640 + 14 * math.sin(t * 3), 1.0 + 0.4 * (1 - sm(0, 0.25, v)), sm(0, 0.12, v))
        return img, ICERI
    return f


SAHNE = [('01', 0.0, s_kanca), ('02', T2, s_bilgisayar), ('03', T3, s_dalgic), ('04', T4, s_tarama), ('05', T5, s_merak),
         ('06', T6, s_gok), ('07', T7, s_kol), ('08', T8, s_takvim), ('09', T9, s_binyil), ('10', T10, s_usta)]

YAZILAR = [
    etiket(0.0, T2 - 0.05, [('İÇİNDE NE', ANTON, 150, BEYAZ, 11), ('VARDI?', ANTON, 230, SARI, 13)], 330),
    etiket(kelime_t('iki'), T3 - 0.05, [('2000 YILLIK', ANTON, 140, ALTIN, 10), ('BİLGİSAYAR!', ANTON, 140, BEYAZ, 10)], 330),
    etiket(T3 + 0.05, kelime_t('Sünger'), [('1901', ANTON, 260, ALTIN, 12)], 330),
    etiket(kelime_t('onlarca'), T5 - 0.05, [('30’DAN FAZLA', ANTON, 118, BEYAZ, 9), ('DİŞLİ!', ANTON, 190, SARI, 11)], 260),
    etiket(T10 + 0.02, IS.sure, [('KİM YAPTI?', ANTON, 160, BEYAZ, 11)], 330),
    cagri(kelime_t('Yorumlara'), IS.sure, y=1215),
    not_(T3, T4, 'temsili canlandırma', y=1650),
]

ALT = IS.altyazi([('iki bin', '2000'), ('bin dokuz yüz bir.', '1901.'), ('bin yıl', '1000 yıl')])

SES = dict(vurgular=[[0.05, 'davul'], [T2, 'buum'], [T3, 'davul'], [kelime_t('onlarca'), 'cin'], [kelime_t('yaptığıydı!'), 'buum'],
                     [kelime_t('tutulmaları') + 0.6, 'buum'], [kelime_t('çevirince'), 'davul'], [kelime_t('gösteriyordu!'), 'cin'], [T9, 'davul'], [T10, 'buum']],
           ortam=[[T3, T4 - T3, 'ruzgar'], [T10, IS.sure - T10, 'ates']], dizi='minor',
           bolumler=[[0.0, 'gizem'], [T2, 'yuce'], [T3, 'sakin'], [T4, 'gizem'], [T6, 'ritim'], [T9, 'sakin'], [T10, 'yuce']])

calis(IS, SAHNE, YAZILAR, ALT, SES, sys.argv[2:])

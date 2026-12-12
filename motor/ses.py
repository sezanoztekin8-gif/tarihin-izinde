# Özgün müzik + efekt sentezi (telifsiz) ve anlatımla karıştırma.
# Kullanım: python3 ses.py <v1|v2|ayar.json> <iş klasörü>   (<iş>/ses.mp3 varsa anlatım eklenir, <iş>/out/goruntu.mp4 ile birleşir)
import os, sys, json, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

SR = 44100
rg = np.random.default_rng(7)
N = 0


def t_(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)
def zarf(d, a, r):
    t = t_(d); return np.clip(t / max(a, 1e-3), 0, 1) * np.clip((d - t) / max(r, 1e-3), 0, 1)
def NOTA(m): return 440 * 2 ** ((m - 69) / 12)


def ekle(buf, t0, x, g=1.0, pan=0.0):
    a = int(t0 * SR)
    if a >= N:
        return
    if a < 0:
        x = x[-a:]; a = 0
    n = min(len(x), N - a)
    buf[a:a + n, 0] += x[:n] * g * np.sqrt((1 - pan) / 2) * 1.414
    buf[a:a + n, 1] += x[:n] * g * np.sqrt((1 + pan) / 2) * 1.414


def pad(notalar, d, a=1.2, r=1.5, parlak=900):
    t = t_(d); x = np.zeros_like(t)
    for m in notalar:
        for det in (-0.09, 0.0, 0.11):
            x += 2 * ((NOTA(m + det) * t + rg.random()) % 1) - 1
    x = filt(x, 'lp', parlak) * zarf(d, a, r) * (1 + 0.12 * np.sin(2 * np.pi * 0.23 * t))
    return x / (3 * len(notalar))


def koro(notalar, d, a=1.5, r=1.8):
    t = t_(d); x = np.zeros_like(t)
    for m in notalar:
        for det in (-0.12, 0.07):
            f = NOTA(m + det) * (1 + 0.004 * np.sin(2 * np.pi * (4.6 + det) * t + rg.random() * 6))
            ph = 2 * np.pi * np.cumsum(f) / SR
            for h, g in ((1, 1), (2, .5), (3, .35), (4, .12), (5, .08)):
                x += g * np.sin(h * ph)
    return filt(x, 'bp', [300, 1900], 1) * zarf(d, a, r) / (4 * len(notalar))


def ney(m, d, nefes=0.25):
    t = t_(d); f = NOTA(m) * (1 + 0.009 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.35) * 2, 0, 1)) * (1 - 0.02 * np.exp(-t / 0.08))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    x = x + nefes * filt(rg.standard_normal(len(t)), 'bp', [NOTA(m) * 0.85, NOTA(m) * 2.6], 2) * 2.0
    return x * zarf(d, 0.11, 0.3) * 0.5


def tel(m, d=1.6, parlak=0.5):
    f = NOTA(m); P = int(SR / f); n = int(d * SR)
    exc = np.zeros(n); exc[:P] = rg.uniform(-1, 1, P); exc[:P] = filt(exc[:P], 'lp', 1500 + 4000 * parlak, 1)
    a = np.zeros(P + 2); a[0] = 1; a[P] = -0.4975; a[P + 1] = -0.4975
    return lfilter([1], a, exc) * zarf(d, 0.002, 0.4) * 0.6


def davul(f0=62, d=1.2, sert=1.0):
    t = t_(d); f = f0 * (1 + 1.3 * np.exp(-t / 0.035))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.32)
    return x + sert * 0.5 * filt(rg.standard_normal(len(t)), 'lp', 1400) * np.exp(-t / 0.035)


def def_(d=0.25):
    t = t_(d); return filt(rg.standard_normal(len(t)), 'bp', [900, 4200]) * np.exp(-t / 0.045) * 0.7 + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.07)


def buum(d=3.2):
    t = t_(d); f = 34 + 55 * np.exp(-t / 0.12)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.95)
    x += filt(rg.standard_normal(len(t)), 'lp', 320) * np.exp(-t / 0.45) * 1.6
    return x * np.clip(t / 0.004, 0, 1)


def yukselis(d):
    t = t_(d); k = t / d; g = rg.standard_normal(len(t))
    x = filt(g, 'bp', [300, 1200]) * (1 - k) + filt(g, 'bp', [1500, 6000]) * k
    x += 0.5 * np.sin(2 * np.pi * np.cumsum(80 + 320 * k * k) / SR)
    return x * k ** 2.2 * np.clip((d - t) / 0.03, 0, 1)


def vus(d=0.55):
    t = t_(d); k = t / d; g = rg.standard_normal(len(t))
    x = filt(g, 'bp', [250, 900]) * np.clip(1 - 2 * k, 0, 1) + filt(g, 'bp', [800, 2600]) * np.sin(np.pi * k) + filt(g, 'bp', [2400, 7000]) * np.clip(2 * k - 1, 0, 1)
    return x * np.sin(np.pi * k) ** 2


def ruzgar(buf, t0, d, g, hiz=0.13):
    for ch, faz in ((0, 0.0), (1, 2.2)):
        t = t_(d); x = rg.standard_normal(len(t))
        m = 0.5 + 0.5 * np.sin(2 * np.pi * hiz * t + faz); m2 = 0.5 + 0.5 * np.sin(2 * np.pi * hiz * 2.7 * t + faz * 2)
        y = (filt(x, 'bp', [150, 420]) * (0.6 + 0.4 * m) + filt(x, 'bp', [420, 1100]) * m * 0.8 + filt(x, 'bp', [1100, 2600]) * m2 * m * 0.45) * zarf(d, 0.4, 0.6)
        a = int(t0 * SR); n = min(len(y), N - a); buf[a:a + n, ch] += y[:n] * g


def ates_sesi(buf, t0, d, g):
    n = int(d * SR); x = np.zeros(n)
    for a in rg.integers(0, n - 400, int(d * 26)):
        L = int(rg.integers(40, 300)); x[a:a + L] += rg.standard_normal(L) * np.exp(-np.arange(L) / (L / 5)) * rg.uniform(0.1, 1) ** 2
    x = filt(x, 'bp', [800, 6000]) + 0.35 * filt(rg.standard_normal(n), 'bp', [120, 700])
    ekle(buf, t0, x * zarf(d, 0.3, 0.4), g, 0.25)


def cin(buf, t0, g=0.2, m=93):
    t = t_(1.4)
    x = sum(np.sin(2 * np.pi * NOTA(m) * k * t) * np.exp(-t / (0.5 / k)) / k for k in (1, 2.76, 5.4) if NOTA(m) * k < 18000)
    ekle(buf, t0, x * np.clip(t / 0.003, 0, 1), g, 0.3)


def ors_sesi(buf, t0, g=0.5):
    t = t_(1.2)
    x = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t / d) * a for i, (f, d, a) in enumerate(((587, .35, 1), (1523, .25, .7), (2790, .18, .6), (4310, .10, .4))))
    x += filt(rg.standard_normal(len(t)), 'hp', 2500) * np.exp(-t / 0.012) * 1.5
    ekle(buf, t0, x, g * 0.6, 0.15)


def gurleme(buf, t0, d, g):
    t = t_(d); k = t / d
    x = filt(rg.standard_normal(len(t)), 'lp', 260) * 2.4 + filt(rg.standard_normal(len(t)), 'bp', [600, 2400]) * 0.35
    x *= np.clip(t / 0.15, 0, 1) * (0.45 + 0.55 * k) * np.clip((d - t) / 0.25, 0, 1)
    ekle(buf, t0, x, g)


def yanki(buf, sure, t60, wet, bas=180):
    n = int(sure * SR); out = buf.copy()
    for ch in range(2):
        ir = rg.standard_normal(n) * np.exp(-np.arange(n) / (SR * t60)); ir[:int(.012 * SR)] = 0
        ir = filt(ir, 'bp', [bas, 5000]); ir /= np.sqrt((ir ** 2).sum())
        out[:, ch] += wet * fftconvolve(buf[:, ch], ir)[:N]
    return out


D2, D3, D4, D5 = 38, 50, 62, 74


def muzik(sure, dizi, bolumler, finale):
    """bolumler: [(başlangıç, tür)] tür: giris|gizem|ritim|yuce|sakin"""
    mz = np.zeros((N, 2))

    def nt(deg, o=D4):
        return o + 12 * (deg // 7) + dizi[deg % 7]
    sinir = [b[0] for b in bolumler] + [finale]
    for i, (t0, tur) in enumerate(bolumler):
        t1 = sinir[i + 1]; d = t1 - t0
        kok = (0, 0, 5, 3, 0, 1, 0, 4)[i % 8]
        ekle(mz, t0, pad([D2, D2 + 7], d + 1.0, 0.8 if t0 else 0.02, 1.2, 420), 0.45)
        if tur == 'giris':
            ekle(mz, t0, koro([D3, D3 + 7, D4], d + 0.6, 0.1, 1.0), 0.40)
            for k, (deg, dt, u) in enumerate(((4, 0.9, .7), (5, 1.6, .5), (4, 2.1, 1.3))):
                ekle(mz, t0 + dt, ney(nt(deg), u), 0.16, -0.25)
        elif tur == 'gizem':
            ekle(mz, t0, koro([nt(kok, D3), nt(kok + 2, D3)], d + 0.8), 0.28)
            t = t0 + 0.4; k = 0
            while t < t1 - 0.3:
                ekle(mz, t, tel(nt((4, 7, 5, 8, 4, 2)[k % 6], D4), 1.8, 0.7), 0.13, 0.45 if k % 2 else -0.45); t += 1.15; k += 1
            ekle(mz, t0 + 0.7, ney(nt(kok + 4), min(2.2, d - 0.8), 0.4), 0.13, 0.2)
        elif tur == 'ritim':
            B = 0.5; t = t0; k = 0
            while t < t1 - 0.05:
                ekle(mz, t, davul(58), 0.42 if k % 4 == 0 else (0.22 if k % 2 == 0 else 0.0))
                ekle(mz, t + B * 0.5, def_(), 0.11, 0.3)
                ekle(mz, t, tel(nt((0, 0, 4, 0, 1, 0, 5, 4)[k % 8], D3), 0.8), 0.22, -0.3 if k % 2 else 0.3)
                t += B; k += 1
            ekle(mz, t0, pad([nt(kok, D3), nt(kok + 2, D3), nt(kok + 4, D3)], d + 0.5, 0.5, 0.8, 900), 0.30)
        elif tur == 'yuce':
            ekle(mz, t0, pad([nt(kok, D3), nt(kok + 2, D3), nt(kok + 4, D3), nt(kok, D4)], d + 0.8, 0.4, 0.9, 1500), 0.55)
            ekle(mz, t0, koro([nt(kok + 2, D4), nt(kok + 4, D4)], d + 0.8, 0.6, 0.8), 0.26)
            t = t0; k = 0
            while t < t1 - 0.05:
                ekle(mz, t, davul(55), 0.45 if k % 4 == 0 else 0.20)
                ekle(mz, t, tel(nt((0, 2, 4, 2)[k % 4], D4), 1.0), 0.12, -0.4); t += 0.625; k += 1
            ekle(mz, t0 + 0.3, ney(nt(7), min(1.8, d), 0.2), 0.18, -0.15)
        else:
            ekle(mz, t0, koro([D3, D3 + 7], d + 0.8), 0.24)
            t = t0 + 0.2; k = 0
            while t < t1 - 0.2:
                ekle(mz, t, tel(nt((0, 2, 4, 7, 5, 4, 2, 1)[k % 8]), 1.6, 0.35), 0.15, -0.4 if k % 2 else 0.4); t += 0.5; k += 1
    ekle(mz, finale - 1.1, yukselis(1.1), 0.28); ekle(mz, finale, buum(4.0), 0.85)
    d = sure - finale
    ekle(mz, finale, pad([D3, D3 + dizi[2], D3 + 7, D4, D4 + dizi[2]], d, 0.3, 2.0, 1500), 0.50)
    ekle(mz, finale, koro([D4, D4 + dizi[2], D4 + 7], d, 0.4, 1.8), 0.30)
    t = finale; k = 0
    while t < sure - 0.8:
        ekle(mz, t, davul(55), 0.34 if k % 4 == 0 else 0.15); ekle(mz, t + 0.25, def_(), 0.07, 0.3); t += 0.5; k += 1
    for deg, dt, u in ((4, 0.3, 1.4), (5, 1.8, .6), (4, 2.4, .8), (7, 3.2, 1.8)):
        ekle(mz, finale + dt, ney(nt(deg), u, 0.2), 0.17)
    return mz


def video1(fx):
    sure = 49.2
    kesme = (2.75, 9.28, 13.50, 17.20, 21.52, 26.15, 28.75, 33.80, 36.05, 37.36, 42.88)
    for t in kesme:
        ekle(fx, t - 0.3, vus(), 0.22, rg.uniform(-0.3, 0.3))
    ekle(fx, 0.0, buum(3.0), 0.8); ekle(fx, 0.0, vus(0.9), 0.5); cin(fx, 1.6, 0.22)
    ruzgar(fx, 0.0, 3.0, 0.35, 0.3); ates_sesi(fx, 2.75, 6.5, 0.20); ates_sesi(fx, 37.4, 5.4, 0.12)
    ekle(fx, 16.5, buum(3.0), 1.0); ors_sesi(fx, 16.5, 0.25)
    cin(fx, 13.75, 0.18, 96); ekle(fx, 19.95, davul(48, 1.4, 0.4), 0.55)
    for t in (22.55, 24.35, 25.4):
        cin(fx, t, 0.14, 98)
    for t in np.arange(22.4, 23.2, 0.07):
        ekle(fx, t, def_(0.08), 0.12)
    for t in (26.3, 27.1, 28.9, 29.8):
        cin(fx, t, 0.07, 100)
    ekle(fx, 29.35, davul(80, 0.6, 1.5), 0.45); ekle(fx, 30.71, davul(80, 0.6, 1.5), 0.45)
    ekle(fx, 32.15, buum(2.4), 0.55)
    gurleme(fx, 33.6, 2.6, 0.65); ekle(fx, 35.85, buum(2.5), 0.6)
    for t in (36.17, 36.67, 37.17):
        ors_sesi(fx, t, 0.6)
    ekle(fx, 40.9, davul(52, 1.4, 0.3), 0.6); cin(fx, 41.0, 0.12, 91)
    ruzgar(fx, 42.9, sure - 42.9, 0.35, 0.2); cin(fx, 44.25, 0.18)
    dizi = [0, 1, 4, 5, 7, 8, 10]  # Hicaz
    bol = [(0.0, 'giris'), (2.75, 'gizem'), (9.28, 'gizem'), (13.50, 'ritim'), (17.20, 'sakin'), (21.52, 'gizem'),
           (26.15, 'ritim'), (33.80, 'yuce'), (37.36, 'sakin')]
    return sure, muzik(sure, dizi, bol, 42.88)


def video2(fx):
    sure = 46.4
    kesme = (4.95, 7.45, 10.65, 13.70, 19.14, 22.94, 28.10, 31.15, 37.17, 40.73)
    for t in kesme:
        ekle(fx, t - 0.3, vus(), 0.22, rg.uniform(-0.3, 0.3))
    ekle(fx, 0.0, buum(3.5), 0.9); ekle(fx, 0.0, vus(0.9), 0.5)
    ruzgar(fx, 0.0, 10.8, 0.42, 0.17); ates_sesi(fx, 10.65, 3.1, 0.35); ruzgar(fx, 13.7, 9.3, 0.30, 0.2)
    ates_sesi(fx, 22.94, 5.2, 0.28); ruzgar(fx, 28.1, 9.0, 0.30, 0.15); ates_sesi(fx, 31.2, 6.0, 0.12); ruzgar(fx, 40.7, sure - 40.7, 0.34, 0.2); ates_sesi(fx, 40.73, sure - 40.73, 0.12)
    ekle(fx, 5.1, davul(50, 1.4, 0.3), 0.55)
    for t in np.arange(7.55, 8.85, 0.09):
        ekle(fx, t, def_(0.08), 0.10)
    cin(fx, 8.9, 0.15, 91)
    for t in (10.70, 11.54, 12.63):
        ekle(fx, t, buum(1.2), 0.6); ekle(fx, t, davul(90, 0.5, 2.0), 0.45)
    ekle(fx, 15.05, davul(48, 1.4, 0.4), 0.6)
    for t in (14.2, 15.9, 17.6):
        ekle(fx, t, vus(0.8), 0.10, -0.3); ekle(fx, t + 0.5, davul(70, 0.6, 1.8), 0.20)
    for t in (19.85, 20.5, 21.18):
        ekle(fx, t, davul(75, 0.7, 1.4), 0.45); cin(fx, t, 0.08, 96)
    ekle(fx, 25.9, buum(2.5), 0.55); ekle(fx, 29.1, davul(52, 1.4, 0.3), 0.5)
    for t in (32.35, 33.4):
        ekle(fx, t, davul(75, 0.7, 1.4), 0.40)
    t = t_(2.0); su = filt(rg.standard_normal(len(t)), 'bp', [400, 2200]); mod = filt(np.abs(rg.standard_normal(len(t))), 'lp', 5)
    ekle(fx, 33.3, su * (mod / mod.max()) ** 1.5 * zarf(2.0, 0.2, 0.5), 0.25, -0.2)
    ekle(fx, 35.75, buum(2.2), 0.5)
    for t in np.arange(37.35, 40.3, 0.72):
        cin(fx, t, 0.16, 88)
    cin(fx, 41.3, 0.14)
    dizi = [0, 2, 3, 5, 7, 8, 10]  # Nihavend / minör
    bol = [(0.0, 'yuce'), (4.95, 'sakin'), (10.65, 'ritim'), (19.14, 'sakin'), (22.94, 'yuce'), (28.10, 'gizem'), (31.15, 'sakin'), (37.17, 'gizem')]
    return sure, muzik(sure, dizi, bol, 40.73)


def genel(fx, a):
    """yeni videolar: ayarlar JSON'dan (örnek: motor/ayar_ornek.json)"""
    sure = a['sure']
    for t in a.get('kesmeler', []):
        ekle(fx, t - 0.3, vus(), 0.22, rg.uniform(-0.3, 0.3))
    for t, tur in a.get('vurgular', []):
        if tur == 'buum': ekle(fx, t, buum(2.8), 0.7)
        elif tur == 'davul': ekle(fx, t, davul(60, 1.2, 0.8), 0.45)
        elif tur == 'cin': cin(fx, t, 0.14)
        elif tur == 'ors': ors_sesi(fx, t, 0.5)
        else: ekle(fx, t, vus(0.8), 0.22)
    for t0, d, tur in a.get('ortam', []):
        if tur == 'ates': ates_sesi(fx, t0, d, 0.2)
        else: ruzgar(fx, t0, d, 0.32, 0.2)
    dizi = {'hicaz': [0, 1, 4, 5, 7, 8, 10], 'minor': [0, 2, 3, 5, 7, 8, 10]}[a.get('dizi', 'minor')]
    return sure, muzik(sure, dizi, [tuple(b) for b in a['bolumler']], a['finale'])


KONUSMA = {'v1': [(0.23, 46.95)], 'v2': [(0.23, 44.07)]}


def oku_ses(yol):
    ham = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(ham, '<i2').astype(float) / 32768


def yaz_wav(yol, x):
    with wave.open(yol, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


def main(ad, IS):
    global N
    ayar = json.load(open(ad)) if ad.endswith('.json') else None
    N = int(SR * (ayar['sure'] if ayar else {'v1': 49.2, 'v2': 46.4}[ad]))
    fx = np.zeros((N, 2))
    sure, mz = genel(fx, ayar) if ayar else (video1 if ad == 'v1' else video2)(fx)
    mz = yanki(mz, 2.6, 0.55, 0.35); fx = yanki(fx, 1.4, 0.3, 0.18)
    rms = lambda x: np.sqrt(np.mean(x ** 2))
    mz *= 0.062 / rms(mz); fx *= 0.034 / rms(fx)
    anlatim = None
    for isim in ('ses.mp3', 'ses.wav', 'ses.m4a'):
        if os.path.exists(f'{IS}/{isim}'):
            anlatim = oku_ses(f'{IS}/{isim}'); break
    if anlatim is not None:
        an = np.zeros(N); a = int(0.15 * SR); n = min(len(anlatim), N - a); an[a:a + n] = anlatim[:n]
        konusurken = np.abs(an) > 0.02
        an *= 0.13 / rms(an[konusurken])
        env = lfilter([1 - np.exp(-1 / (SR * .12))], [1, -np.exp(-1 / (SR * .12))], np.abs(an))
        duck = 1 - 0.65 * np.clip(env / 0.05, 0, 1)
    else:
        an = np.zeros(N); duck = np.ones(N)
        for a_, b_ in KONUSMA.get(ad, [(0.2, sure - 2.0)]):
            duck[int(a_ * SR):int(b_ * SR)] = 0.55
        duck = lfilter([1 - np.exp(-1 / (SR * .12))], [1, -np.exp(-1 / (SR * .12))], duck - 1) + 1
    mix = (mz + fx) * duck[:, None] + an[:, None]
    mix = np.tanh(mix * 1.1) / 1.1
    mix *= np.clip((sure - np.arange(N) / SR) / 0.4, 0, 1)[:, None]
    mix /= max(np.abs(mix).max() / 0.95, 1)
    yaz_wav(f'{IS}/karisim.wav', mix)
    video = f'{IS}/out/goruntu.mp4'
    if not os.path.exists(video):
        print('ses hazır (görüntü henüz yok)', 'anlatım:', anlatim is not None); return
    # iki geçişli ses seviyesi: -14 LUFS, tepe -1.5 dB
    olc = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{IS}/karisim.wav', '-af', 'loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json', '-f', 'null', '-'],
                         capture_output=True, text=True, check=True).stderr
    j = json.loads(olc[olc.rindex('{'):olc.rindex('}') + 1])
    f = (f"loudnorm=I=-14:TP=-2.0:LRA=11:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},aresample={SR}")
    hedef = f'{IS}/{"son" if anlatim is not None else "sessiz_anlatim"}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', f'{IS}/karisim.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', f, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', hedef], check=True)
    print('HAZIR', hedef, 'anlatım:', anlatim is not None)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

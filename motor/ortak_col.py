# Çöl ve taş malzemeleri
from lib import *

def malzemeler():
    tas = mat('tas', (0.50, 0.33, 0.165), var=0.20, mottle=0.22, mottle_scale=0.09, bump=[(0.55, 0.5, 0.45), (3.0, 0.35, 0.08)])
    cekirdek = mat('cekirdek', (0.34, 0.22, 0.11), mottle=0.25, mottle_scale=0.06, bump=[(0.4, 0.6, 0.8)])
    kum = mat('kum', (0.58, 0.36, 0.16), rough=0.97, mottle=0.14, mottle_scale=0.025, bump=[(1.6, 0.30, 0.12), (14.0, 0.25, 0.02)])
    return tas, cekirdek, kum

def kumul(flat=(), amp=7.0, seed=5):
    def h(X, Y):
        n = fbm(X / 130 + Y / 420, Y / 70, 3, seed)
        ridge = 1 - np.abs(n * 2 - 1.0 + 0.12)
        z = amp * np.clip(ridge, 0, 1)**2.2 + 1.4 * fbm(X / 22, Y / 17, 3, seed + 9) + 0.25 * fbm(X / 4, Y / 3.2, 3, seed + 21)
        for (fx, fy, r) in flat:
            d = np.maximum(np.abs(X - fx), np.abs(Y - fy))
            k = np.clip((d - r) / 60.0, 0, 1); k = k * k * (3 - 2 * k)
            z = z * (0.06 + 0.94 * k)
        return z
    return h

# Anlatımı cümle cümle kurar: her parça bir ses dosyasının [i, j) kelimeleri; araya sabit duraklar.
# Kullanım: python3 anlatim.py <anlatim.json> <iş klasörü>  -> <iş>/ses.wav, <iş>/kelimeler.json
# anlatim.json: {"kaynak": {ad: {"dosya": "x.mp3", "sozler": [[kelime, baş, son], ...]}}, "sira": [[ad, i, j, durak_sn], ...]}
import sys, json, subprocess, wave
import numpy as np

SR = 44100


def oku(yol):
    ham = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(ham, '<i2').astype(np.float32) / 32768


def guc(x):
    m = np.abs(x) > 0.02
    return float(np.sqrt(np.mean(x[m] ** 2)))


def sessiz_nokta(x, a, b):
    """[a, b] saniyeleri arasında en sessiz an (örnek no)"""
    a, b = max(int((a - 0.02) * SR), 0), min(int((b + 0.02) * SR), len(x))
    n = int(0.02 * SR)
    if b - a <= n:
        return (a + b) // 2
    e = np.convolve(x[a:b] ** 2, np.ones(n) / n, 'valid')
    return a + int(np.argmin(e)) + n // 2


def dilim(x, W, i, j):
    a = sessiz_nokta(x, W[i - 1][2], W[i][1]) if i else max(int((W[0][1] - 0.08) * SR), 0)
    b = sessiz_nokta(x, W[j - 1][2], W[j][1]) if j < len(W) else len(x)
    # baştaki ve sondaki sessizliği kırp
    var = np.nonzero(np.abs(x[a:b]) > 0.012)[0]
    return a + max(var[0] - int(0.03 * SR), 0), a + min(var[-1] + int(0.09 * SR), b - a)


def yumusat(p):
    k = min(int(0.008 * SR), len(p) // 2)
    p = p.copy(); r = np.linspace(0, 1, k, dtype=np.float32)
    p[:k] *= r; p[-k:] *= r[::-1]
    return p


def kur(ayar, IS):
    a = json.load(open(ayar))
    ses = {ad: oku(f"{IS}/{k['dosya']}") for ad, k in a['kaynak'].items()}
    hedef = guc(ses['ana'])
    for ad in ses:
        ses[ad] = ses[ad] * (hedef / guc(ses[ad]))
    cikti, kelimeler, konum = [], [], 0
    for ad, i, j, durak in a['sira']:
        x, W = ses[ad], a['kaynak'][ad]['sozler']
        b0, b1 = dilim(x, W, i, j)
        sus = np.zeros(int(durak * SR), np.float32); cikti.append(sus); konum += len(sus)
        for w, s, e in W[i:j]:
            t0 = konum / SR
            kelimeler.append([w, round(t0 + max(s - b0 / SR, 0), 3), round(t0 + min(e, b1 / SR) - b0 / SR, 3)])
        p = yumusat(x[b0:b1]); cikti.append(p); konum += len(p)
    y = np.concatenate(cikti)
    y = np.clip(y * min(1.0, 0.98 / np.abs(y).max()), -1, 1)
    with wave.open(f'{IS}/ses.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes())
    json.dump(kelimeler, open(f'{IS}/kelimeler.json', 'w'), ensure_ascii=False)
    print(f'{IS}: {len(y) / SR:.2f} sn, video ~{len(y) / SR + 1.85:.1f} sn')


if __name__ == '__main__':
    kur(sys.argv[1], sys.argv[2])

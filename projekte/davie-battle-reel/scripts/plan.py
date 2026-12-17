"""Edit plan -> per-frame crop centre (x in 1280-wide source). Crop window 540x720 (3:4), scaled exactly 2x."""
import numpy as np, json
from scipy.ndimage import gaussian_filter1d
W = '/tmp/claude-0/s/569417008534/scratchpad/work/'
FPS = 24
_d, _k, pink = np.load(W + 'raw_tracks.npy')
N = len(pink)
F = json.load(open(W + 'faces.json'))
MF = json.load(open(W + 'main_faces.json'))
CW = 540
LOOK = 50  # look room: Davie looks left, Kevin looks right

# source camera cuts (tracks are never smoothed across these)
SHOTS = [0, 2.125, 5.208, 9.0, 14.333, 17.875, 23.5, 27.25, 30.0, 33.083, 40.125, 46.958, 51.6]

# host keyframes (time, x) read off the wide shots; refined to nearest small face
HOST_KF = [(17.875, 560), (18.3, 560), (18.84, 560), (28.69, 600), (28.9, 600), (29.6, 636), (30.0, 636)]

# (start, end, target)
PLAN = [
    (0.000, 4.061, 'D'), (4.061, 5.208, 'K'), (5.208, 9.000, 'D'), (9.000, 10.330, 'K'),
    (10.330, 12.569, 'M'), (12.569, 14.333, 'K'), (14.333, 17.875, 'D'), (17.875, 18.839, 'H'),
    (18.839, 22.421, 'D'), (22.421, 23.500, 'K'), (23.500, 27.250, 'D'), (27.250, 28.690, 'D'),
    (28.690, 30.000, 'H'), (30.000, 33.083, 'D'), (33.083, 34.512, 'D'), (34.512, 36.090, 'L'),
    (36.090, 38.542, 'D'), (38.542, 40.125, 'K'), (40.125, 46.958, 'D'), (46.958, 48.200, 'K'),
    (48.200, 50.900, 'C'), (50.900, 51.600, 'E'),
]

def assign():
    dav = np.full(N, np.nan); kev = np.full(N, np.nan)
    for a, b in zip(SHOTS[:-1], SHOTS[1:]):
        i0, i1 = int(round(a * FPS)), min(N, int(round(b * FPS)))
        last = {'D': None, 'K': None}
        order = list(range(i0, i1))
        for sweep in (0, 1):  # forward then backward to seed identities known later in the shot
            for i in (order if sweep == 0 else order[::-1]):
                m = sorted(MF[i], key=lambda d: -d[2])[:2]
                if len(m) == 2:
                    l, r = sorted(m, key=lambda d: d[0])
                    if r[0] - l[0] > 120:
                        kev[i], dav[i] = l[0], r[0]; last['K'], last['D'] = l[0], r[0]; continue
                if len(m) >= 1:
                    x, y, w, s, v = m[0]
                    if last['D'] is not None or last['K'] is not None:
                        dd = abs(x - last['D']) if last['D'] is not None else 1e9
                        dk = abs(x - last['K']) if last['K'] is not None else 1e9
                        who = 'D' if dd < dk else 'K'
                    else:
                        who = 'K' if (s >= 84 and v >= 100) else 'D'
                    if sweep == 1 and not np.isnan(dav[i] if who == 'D' else kev[i]): continue
                    (dav if who == 'D' else kev)[i] = x; last[who] = x
        for arr in (dav, kev):  # outlier removal inside the shot
            seg = arr[i0:i1]; ok = ~np.isnan(seg)
            if ok.sum() > 4:
                idx = np.where(ok)[0]; vals = seg[ok]
                med = np.array([np.median(vals[max(0, j - 5):j + 6]) for j in range(len(vals))])
                bad = idx[np.abs(vals - med) > 110]; seg[bad] = np.nan; arr[i0:i1] = seg
    return dav, kev
dav, kev = assign()
# manual keyframes where the detector loses Davie (shot 1: he turns away, camera pans)
DAV_KF = [(0.0, 800), (0.4, 790), (0.8, 785), (1.2, 745), (1.5, 756), (1.8, 776), (2.125, 790)]
_t = np.arange(0, int(2.125 * FPS)) / FPS
dav[:len(_t)] = np.interp(_t, *zip(*DAV_KF))

def shot_of(i):
    t = i / FPS
    for a, b in zip(SHOTS[:-1], SHOTS[1:]):
        if a <= t < b: return a, b
    return SHOTS[-2], SHOTS[-1]

def fill(arr, i0, i1):
    seg = arr[i0:i1].copy(); idx = np.arange(len(seg)); ok = ~np.isnan(seg)
    if ok.sum() == 0: return None
    return np.interp(idx, idx[ok], seg[ok])

def kevin_x(i0, i1):
    # face detections first; else pink sweater + offset calibrated inside the same source shot
    k = kev[i0:i1]
    if np.sum(~np.isnan(k)) >= max(3, 0.25 * (i1 - i0)):
        return fill(kev, i0, i1)
    a, b = shot_of(i0); s0, s1 = int(a * FPS), min(N, int(b * FPS))
    both = ~np.isnan(kev[s0:s1]) & ~np.isnan(pink[s0:s1])
    off = np.median(kev[s0:s1][both] - pink[s0:s1][both]) if both.sum() >= 3 else 168.0
    p = fill(pink, i0, i1)
    if k is not None and np.sum(~np.isnan(k)) > 0:  # blend sparse detections in
        est = p + off; kk = k.copy(); m = ~np.isnan(kk); est[m] = kk[m]; return est
    return p + off

def host_x(i0, i1):
    ts = np.arange(i0, i1) / FPS
    kf = np.array(HOST_KF)
    guess = np.interp(ts, kf[:, 0], kf[:, 1])
    out = np.full(i1 - i0, np.nan)
    for j, i in enumerate(range(i0, i1)):
        c = [(abs(x - guess[j]), x) for x, y, w, s in F[i] if 25 <= w <= 75 and 330 <= y <= 520 and abs(x - guess[j]) < 70]
        if c: out[j] = min(c)[1]
    ok = ~np.isnan(out)
    return np.interp(np.arange(len(out)), np.where(ok)[0], out[ok]) if ok.sum() > 3 else guess

SPLIT = []
for a, b, tg in PLAN:
    pts = [a] + [s for s in SHOTS if a < s < b] + [b]
    SPLIT += [(x0, x1, tg) for x0, x1 in zip(pts[:-1], pts[1:])]
centre = np.zeros(N); label = [''] * N
for a, b, tg in SPLIT:
    i0, i1 = int(round(a * FPS)), min(N, int(round(b * FPS)))
    if tg == 'D':
        x = fill(dav, i0, i1)
        if x is None: x = np.full(i1 - i0, 700.0)
        x = x - LOOK
    elif tg == 'K':
        x = kevin_x(i0, i1) + LOOK
    elif tg == 'M':
        x = (fill(dav, i0, i1) + kevin_x(i0, i1)) / 2
    elif tg == 'H':
        x = host_x(i0, i1)
    elif tg == 'L':  # Kevin head down with the crowd on the left ("senken den Blick"); masks the 0.19 s speech cut at 36.09
        x = np.full(i1 - i0, 420.0)
    elif tg == 'C':  # crowd eruption, steady centre
        x = np.full(i1 - i0, 640.0)
    elif tg == 'E':  # Kevin bowing, Davie stepping in from the right
        x = np.interp(np.arange(i0, i1) / FPS, [50.9, 51.6], [860, 820])
    x = gaussian_filter1d(x, sigma=10 if tg in 'DKHM' else 1, mode='nearest')
    centre[i0:i1] = np.clip(x, CW / 2, 1280 - CW / 2)
    for i in range(i0, i1): label[i] = tg
# within-shot focus changes: small lateral jumps read as glitches -> eased pan over one beat instead
PAN = 11  # frames (~0.45 s = one beat at 134 BPM)
SHOT_F = {int(round(s * FPS)) for s in SHOTS} | {125, 126}
for a, b, tg in SPLIT[1:]:
    i = int(round(a * FPS))
    if i in SHOT_F: continue
    jump = centre[i] - centre[i - 1]
    if abs(jump) < 200 or a >= 46.958:
        start = centre[i - 1]
        for k in range(PAN):
            if i + k >= N: break
            e = (k + 1) / PAN; e = e * e * (3 - 2 * e)
            centre[i + k] = (1 - e) * start + e * centre[i + k]
np.save(W + 'centre.npy', centre); json.dump(label, open(W + 'labels.json', 'w'))
print('ok', N, 'frames; cuts at', [p[0] for p in PLAN])

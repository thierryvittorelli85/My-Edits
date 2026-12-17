"""Build per-frame face tracks (Davie, Kevin, Host) on the CapCut-synced intermediate."""
import cv2, numpy as np, json, sys
W = '/tmp/claude-0/s/569417008534/scratchpad/work/'
F = json.load(open(W + 'faces.json'))
cap = cv2.VideoCapture(W + 'inter.mp4')
N = len(F)

def skin(hsv, x, y, w):
    h = w * 1.2
    r = hsv[int(max(0, y - h * .15)):int(min(719, y + h * .25)), int(max(0, x - w * .3)):int(min(1279, x + w * .3))].reshape(-1, 3)
    return np.median(r[:, 1]), np.median(r[:, 2])

dav = np.full(N, np.nan); kev = np.full(N, np.nan); pink = np.full(N, np.nan)
for i in range(N):
    ok, f = cap.read()
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    dc, kc = [], []
    for x, y, w, sc in F[i]:
        if w >= 55 and y < 340:
            s, v = skin(hsv, x, y, w)
            if s >= 84 and v > 60: kc.append((w, x))
            elif s < 84 and v > 40: dc.append((w, x))
    if dc: dav[i] = max(dc)[1]
    if kc: kev[i] = max(kc)[1]
    # pink sweater mask (Kevin)
    m = cv2.inRange(hsv, (140, 50, 70), (176, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        if st[k, cv2.CC_STAT_AREA] > 8000:
            top = st[k, cv2.CC_STAT_TOP]; hh = st[k, cv2.CC_STAT_HEIGHT]
            ys, xs = np.where(lab[top:top + max(8, hh // 5)] == k)
            pink[i] = xs.mean()
np.save(W + 'raw_tracks.npy', np.vstack([dav, kev, pink]))
# calibrate pink->kevin head offset where both exist
both = ~np.isnan(kev) & ~np.isnan(pink)
print('frames: davie', np.sum(~np.isnan(dav)), 'kevin', np.sum(~np.isnan(kev)), 'pink', np.sum(~np.isnan(pink)), 'both', both.sum())
if both.sum():
    d = kev[both] - pink[both]
    print('kevin-pink offset median', np.median(d), 'p10/p90', np.percentile(d, [10, 90]))

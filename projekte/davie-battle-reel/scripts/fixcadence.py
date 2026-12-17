"""Repair the screen recording's stutter: every duplicated frame is replaced by an optical-flow
in-between of its neighbouring real frames (real frames stay untouched). Then the three CapCut
segments are cut out on a constant 24 fps grid (nearest repaired frame) -> inter2.mp4."""
import cv2, numpy as np, subprocess
S = '/tmp/claude-0/s/569417008534/scratchpad/'
W = S + 'work/'
U = '/root/.claude/uploads/d56974c7-aa9e-5df3-85d7-d2de8994213e/112134b2-1000038608.mp4'
d = np.load(W + 'orig_diff.npy')            # d[i] = |frame i - frame i-1|
pts = np.loadtxt(W + 'pts.txt')
N = len(pts)
dup = np.zeros(N, bool); dup[1:] = d[1:] < 0.6
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
H, Wd = 720, 1280
gy, gx = np.mgrid[0:H, 0:Wd].astype(np.float32)

def interp(f0, f1, a):
    g0 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY); g1 = cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
    F01 = dis.calc(g0, g1, None); F10 = dis.calc(g1, g0, None)
    w0 = cv2.remap(f0, gx - a * F01[..., 0], gy - a * F01[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(f1, gx - (1 - a) * F10[..., 0], gy - (1 - a) * F10[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(w0, 1 - a, w1, a, 0)

# pass 1: repaired frames, one per source index, written losslessly-ish
cap = cv2.VideoCapture(U)
frames = []
for i in range(N):
    ok, f = cap.read(); frames.append(f[:, 160:1440].copy())
fixed = 0; skipped_cut = 0
i = 1
while i < N:
    if dup[i]:
        j = i
        while j + 1 < N and dup[j + 1]: j += 1
        p, q = i - 1, j + 1                      # real frames around the run
        if q < N:
            step = np.mean(np.abs(cv2.resize(frames[q], (320, 180)).astype(np.float32) - cv2.resize(frames[p], (320, 180)).astype(np.float32)))
            if step < 30:                        # no camera cut in between
                n = j - i + 1
                for k in range(i, j + 1):
                    frames[k] = interp(frames[p], frames[q], (k - p) / (n + 1)); fixed += 1
            else:
                skipped_cut += j - i + 1
        i = j + 1
    else:
        i += 1
print('interpolated', fixed, 'dup frames; left at cuts', skipped_cut)

# pass 2: CapCut timeline on a 24 fps grid
segs = [(0, 5.21, 6.451451), (5.21, 36.09, 14.458866), (36.09, 51.583333, 14.654286)]
NOUT = 1238
sel = []
for n in range(NOUT):
    t = n / 24
    off = next(o for a, b, o in segs if a <= t < b) if t < 51.583333 else segs[-1][2]
    sel.append(int(np.argmin(np.abs(pts - (t + off)))))
np.save(W + 'sel.npy', np.array(sel))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x720', '-r', '24', '-i', '-',
                      '-c:v', 'libx264', '-crf', '8', '-preset', 'fast', '-pix_fmt', 'yuv420p', W + 'inter2.mp4'], stdin=subprocess.PIPE)
for k in sel: p.stdin.write(frames[k].tobytes())
p.stdin.close(); p.wait()
rep = np.diff(sel)
print('output frames', len(sel), '| source steps: 1 ->', int(np.sum(rep == 1)), ' 2 (skip) ->', int(np.sum(rep == 2)), ' 0 (repeat) ->', int(np.sum(rep == 0)), ' other ->', int(np.sum(rep > 2)))

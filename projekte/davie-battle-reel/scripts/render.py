"""Render: per-frame crop -> 2x lanczos -> 1080x1920 canvas -> burnt-in subtitles -> CapCut audio (+3.2 dB gain only)."""
import cv2, numpy as np, subprocess, sys
S = '/tmp/claude-0/s/569417008534/scratchpad/'
W = S + 'work/'
CAPCUT = '/root/.claude/uploads/d56974c7-aa9e-5df3-85d7-d2de8994213e/aa8de2c1-1000038609.mp4'
out = sys.argv[1]
centre = np.load(W + 'centre.npy')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', CAPCUT, '-vn', '-c:a', 'pcm_f32le', W + 'mix.wav'], check=True)
vf = ("scale=1080:1440:flags=lanczos+accurate_rnd+full_chroma_int,unsharp=5:5:0.45:5:5:0,"
      "pad=1080:1920:0:240:black,ass=" + W + "subs.ass:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p")
cmd = ['ffmpeg', '-v', 'error', '-y',
       '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '540x720', '-r', '24', '-i', '-',
       '-i', W + 'mix.wav',
       '-vf', vf, '-af', 'volume=3.2dB',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
       '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
       '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
       '-shortest', '-movflags', '+faststart', out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
cap = cv2.VideoCapture(W + 'inter.mp4'); cap2 = cv2.VideoCapture(W + 'inter.mp4')
REMAP = {125: 126}
i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    j = REMAP.get(i, i)
    if j != i:  # flash frame at the speech cut -> use the next frame (image and framing)
        cap2.set(cv2.CAP_PROP_POS_FRAMES, j); f = cap2.read()[1]
    x0 = int(round(centre[min(j, len(centre) - 1)] - 270))
    x0 = max(0, min(1280 - 540, x0))
    p.stdin.write(np.ascontiguousarray(f[:, x0:x0 + 540]).tobytes())
    i += 1
p.stdin.close(); p.wait()
print('frames', i, 'rc', p.returncode)

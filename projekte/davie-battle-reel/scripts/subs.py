"""Word-highlight subtitles (ASS) on the CapCut timeline."""
import json, re, numpy as np, soundfile as sf
from PIL import ImageFont
S = '/tmp/claude-0/s/569417008534/scratchpad/'
words = [dict(w=w['w'].strip(), s=w['s'], e=w['e']) for seg in json.load(open(S + 'audio/cc_words.json')) for w in seg['words']]

# --- text fixes (misheard by ASR) and token merges
fix = {'oft': 'auf', 'heuschen': 'heucheln', 'ne': "'ne"}
out = []
for w in words:
    t = w['w']
    if t == '.15' and out and out[-1]['w'] == '20':
        out[-1]['w'] = '20:15'; out[-1]['e'] = w['e']; continue
    if t.startswith('-') and out:
        out[-1]['w'] += t; out[-1]['e'] = w['e']; continue
    core = re.sub(r'[.,!?]', '', t)
    if core in fix: t = t.replace(core, fix[core])
    out.append(dict(w=t, s=w['s'], e=w['e']))
words = out

# --- refine onsets after pauses with the voice-only envelope (ASR tends to start early)
v, sr = sf.read(S + 'audio/cc_voice.wav')
hop = int(0.01 * sr)
env = 20 * np.log10(np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, 'same'))[::hop] + 1e-9)
for k, w in enumerate(words):
    gap = w['s'] - words[k - 1]['e'] if k else 9
    if gap > 0.12 or k == 0:
        a, b = int(w['s'] * 100), int(min(w['e'], w['s'] + 0.6) * 100)
        seg = env[a:b]
        if len(seg):
            thr = max(seg.max() - 14, -38)
            on = np.argmax(seg > thr)
            w['s'] = round(w['s'] + on / 100 - 0.03, 2)

# --- chunking (hand-set phrase breaks, word counts per caption)
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 84)
def width(t): return FONT.getlength(t)
MAXW = 880
SIZES = [3,3,3,3, 3,3,1,2,3, 3,1,4,3, 2,3,2,3, 3,2,2,1,3, 3,3,4, 2,2,3,2,2, 3,3,2,2, 3,1,3, 1,3,3,2,3, 2,3,3]
assert sum(SIZES) == len(words), (sum(SIZES), len(words))
chunks, k = [], 0
for n in SIZES:
    chunks.append(words[k:k + n]); k += n
def clean(t): return re.sub(r'[.,]', '', t)
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

HL = '&H003CC8FF&'   # gold (BGR)
WH = '&H00FFFFFF&'
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Display Black,84,{WH},{WH},&H00000000&,&H90000000&,0,0,0,0,100,100,0,0,1,9,4,2,60,60,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
END = 51.58
for ci, c in enumerate(chunks):
    nxt_start = chunks[ci + 1][0]['s'] if ci + 1 < len(chunks) else END
    c_end = min(nxt_start, c[-1]['e'] + 0.6) if nxt_start - c[-1]['e'] > 0.05 else nxt_start
    for wi, w in enumerate(c):
        a = w['s']
        b = c[wi + 1]['s'] if wi + 1 < len(c) else c_end
        parts = []
        for wj, x in enumerate(c):
            col = HL if wj == wi else WH
            parts.append(f"{{\\c{col}}}{clean(x['w'])}")
        full = clean(' '.join(x['w'] for x in c))
        # measured: libass ink width = 0.819 x PIL advance width; +18 px outline; keep <= 820 px
        # (centred 130..950, clear of Instagram's right-hand button column)
        fs = 124 if ci == len(chunks) - 1 else 108
        px84 = width(full) * 0.819
        fs = min(fs, int(84 * (820 - 18) / max(1, px84)))
        pop = (r'{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}' if wi == 0 else '') + f'{{\\fs{fs}}}'
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{pop}{' '.join(parts)}")
open(S + 'work/subs.ass', 'w').write(hdr + '\n'.join(ev) + '\n')
for c in chunks:
    print(f"{c[0]['s']:6.2f}-{c[-1]['e']:6.2f}  {clean(' '.join(x['w'] for x in c))}")

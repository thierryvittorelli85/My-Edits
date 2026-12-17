import json, glob, sys
from faster_whisper import WhisperModel
mp=glob.glob('/tmp/claude-0/s/569417008534/scratchpad/hf/models--Systran--faster-whisper-large-v3/snapshots/*')[0]
m=WhisperModel(mp, device='cpu', compute_type='int8', cpu_threads=4)
import numpy as np, scipy.io.wavfile as wv
sr,a=wv.read(sys.argv[1]); a=a.astype(np.float32)/32768
segs,info=m.transcribe(a, language='de', word_timestamps=True, beam_size=5, vad_filter=False,
  initial_prompt="Rap-Battle auf Deutsch. Davie gegen Kevin. Battle, Line, Punchline.")
out=[]
for s in segs:
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
    out.append({'start':s.start,'end':s.end,'text':s.text,'words':[{'w':w.word,'s':w.start,'e':w.end,'p':w.probability} for w in s.words]})
json.dump(out, open(sys.argv[2],'w'), ensure_ascii=False, indent=1)

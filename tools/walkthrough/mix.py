# Author::ImaadUllahKhanYameen
"""Sync a one-take narration (11 parts separated by pauses) to the 11 walkthrough scenes and mux it.
usage: python tools/walkthrough/mix.py narration.mp3   (run film.py first; needs ffmpeg)
Writes media/HSE_Site_Check_Walkthrough_Voiceover.mp4 and media/HSE_Site_Check_Voiceover.mp3"""
x
os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
src = sys.argv[1]
scenes = sorted(f for f in os.listdir(SC) if re.match(r's\d\d_.*\.mp4$', f) and 'tmp' not in f)
assert len(scenes) == 11, scenes
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())
sdur = [dur(os.path.join(SC, f)) for f in scenes]

# 1. find the pauses between the 11 narration parts
wav = TMP + '/voice.wav'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', '48000', wav], check=True)
total = dur(wav)
def silences(db, d):
    log = subprocess.run(['ffmpeg', '-i', wav, '-af', f'silencedetect=noise={db}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    return [(a, b) for a, b in zip(st, en)]
sil = []
for db, d in [(-38, 0.55), (-35, 0.45), (-32, 0.35), (-30, 0.3)]:
    s = [x for x in silences(db, d) if x[0] > 0.2 and x[1] < total - 0.2]
    if len(s) >= 10: sil = s; break
assert len(sil) >= 10, f'found only {len(sil)} pauses'
gaps = sorted(sorted(sil, key=lambda x: x[1] - x[0], reverse=True)[:10])
bounds = [0.0] + [g for pair in gaps for g in pair] + [total]
parts = [(bounds[2 * i], bounds[2 * i + 1]) for i in range(11)]
# tighten each part to its speech
def trim(a, b):
    log = subprocess.run(['ffmpeg', '-ss', str(a), '-to', str(b), '-i', wav, '-af', 'silencedetect=noise=-40dB:d=0.08', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)]
    s0 = en[0] if st and st[0] < 0.02 and en else 0.0
    e0 = st[-1] if st and (len(en) < len(st)) else (b - a)
    return a + max(0, s0 - 0.04), a + min(b - a, e0 + 0.08)
parts = [trim(a, b) for a, b in parts]

# 2. fit scenes: lead-in before each part, tail after; extend a scene with a held last frame if needed
LEAD = [0.35, 0.9, 0.9, 0.9, 0.9, 0.6, 0.6, 0.7, 0.7, 0.7, 0.5]
TAIL = 0.35
plan = []; t = 0.0; concat = []
for i, f in enumerate(scenes):
    need = LEAD[i] + (parts[i][1] - parts[i][0]) + TAIL
    extra = max(0.0, need - sdur[i])
    concat.append(os.path.join(SC, f))
    if extra > 0.05:
        last = f'{TMP}/last_{i:02d}.jpg'; hold = f'{TMP}/hold_{i:02d}.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-sseof', '-0.1', '-i', os.path.join(SC, f), '-frames:v', '1', '-q:v', '2', last], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', last, '-vf', f'scale=1080:1920,format=yuv420p,loop=-1:1,trim=duration={extra:.3f}',
                        '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', hold], check=True)
        concat.append(hold)
    plan.append({'scene': f, 'start': round(t, 3), 'voice_at': round(t + LEAD[i], 3), 'voice_len': round(parts[i][1] - parts[i][0], 2), 'scene_len': round(sdur[i] + extra, 2), 'held_extra': round(extra, 2)})
    t += sdur[i] + extra
open(TMP + '/v.txt', 'w').write(''.join(f"file '{p}'\n" for p in concat))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', TMP + '/v.txt', '-c', 'copy', TMP + '/video.mp4'], check=True)
vlen = dur(TMP + '/video.mp4')

# 3. place each part at its scene and build the voice track
inputs = []; filt = []
for i, (a, b) in enumerate(parts):
    inputs += ['-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', wav]
    ms = int(plan[i]['voice_at'] * 1000)
    filt.append(f'[{i}:a]afade=t=in:d=0.03,afade=t=out:st={max(0, b - a - 0.06):.3f}:d=0.06,adelay={ms}|{ms}[a{i}]')
filt.append(''.join(f'[a{i}]' for i in range(11)) + f'amix=inputs=11:normalize=0,apad,atrim=0:{vlen:.3f},loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000[out]')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-ac', '2', '-c:a', 'aac', '-b:a', '160k', TMP + '/voice.m4a'], check=True)
final = OUT + '/HSE_Site_Check_Walkthrough_Voiceover.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', TMP + '/video.mp4', '-i', TMP + '/voice.m4a', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', final + '.tmp.mp4'], check=True)
os.replace(final + '.tmp.mp4', final)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', TMP + '/voice.m4a', '-c:a', 'libmp3lame', '-b:a', '160k', OUT + '/HSE_Site_Check_Voiceover.mp3'], check=True)
print(json.dumps(plan, indent=1)); print('video', round(vlen, 1), 's')

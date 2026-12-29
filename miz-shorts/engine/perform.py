"""Performs every line (several takes), keeps the take that transcribes correctly and has the liveliest delivery,
then force-aligns letters -> captions + mouth shapes. Output: audio/<ep>/<id>.wav + .json"""
import sys, os, re, json; sys.path[:0] = [os.path.dirname(__file__), os.path.dirname(__file__)+'/../episodes']
from voices import *; from scripts import L
import librosa
OUT = os.environ.get('MIZ_AUDIO', os.path.dirname(os.path.abspath(__file__))+'/../assets/audio')
norm = lambda s: re.sub(r'[^a-z ]', '', re.sub(r'\[.*?\]', '', s.lower()).replace('-', ' ').replace('—',' ')).split()
NUM = {'6':'six','3':'three','5':'five','7':'seven','2':'two','10':'ten','40':'forty','50':'fifty','39':'thirtynine','300':'threehundred','0':'zero','1976':'nineteenseventysix','700':'sevenhundred','4':'four','11':'eleven','12':'twelve'}
def key(s):
    s = re.sub(r"\d+", lambda m: NUM.get(m[0], m[0]), s); return ''.join(norm(s)).replace('foot','ft').replace('feet','ft').replace('ok','okay').replace('okayay','okay')
def sim(a, b):
    import difflib; return difflib.SequenceMatcher(None, key(a), key(b)).ratio()
class Align:
    def __init__(s): s.s = sess(f'{M}/w2v/model.onnx'); s.v = json.load(open(f'{M}/w2v/vocab.json'))
    def __call__(s, wav, words):
        a = librosa.resample(wav, orig_sr=SR, target_sr=16000); a = (a-a.mean())/(a.std()+1e-7)
        lg = s.s.run(None, {s.s.get_inputs()[0].name: a[None].astype(np.float32)})[0][0]; lp = lg - np.log(np.exp(lg - lg.max(1, keepdims=True)).sum(1, keepdims=True)) - lg.max(1, keepdims=True)
        toks = []; own = []
        for i, w in enumerate(words):
            for ch in re.sub(r"[^A-Z']", '', w.upper()): toks.append(s.v[ch]); own.append((i, ch))
            toks.append(s.v['|']); own.append((i, '|'))
        T, N = len(lp), len(toks); blank = s.v['<pad>']; ex = [blank]
        for k in toks: ex += [k, blank]
        X = len(ex); dp = np.full((T, X), -1e9); bp = np.zeros((T, X), int); dp[0, 0] = lp[0, blank]; dp[0, 1] = lp[0, ex[1]]
        for t in range(1, T):
            for x in range(X):
                c = [(dp[t-1, x], x)]
                if x: c.append((dp[t-1, x-1], x-1))
                if x > 1 and ex[x] != blank and ex[x] != ex[x-2]: c.append((dp[t-1, x-2], x-2))
                b = max(c); dp[t, x] = b[0]+lp[t, ex[x]]; bp[t, x] = b[1]
        x = X-1 if dp[-1, X-1] > dp[-1, X-2] else X-2; path = []
        for t in range(T-1, -1, -1): path.append((t, x)); x = bp[t, x]
        ch = {}
        for t, x in reversed(path):
            if x % 2: ch.setdefault(x//2, []).append(t)
        dt = len(wav)/SR/T; out = []
        for j, (i, c) in enumerate(own):
            if j in ch: out.append((i, c, ch[j][0]*dt, (ch[j][-1]+1)*dt))
        return out
def trim(w):
    e = librosa.feature.rms(y=w, frame_length=480, hop_length=120)[0]; k = np.where(e > max(.006, e.max()*.035))[0]
    return w if not len(k) else w[max(0, k[0]*120-480):min(len(w), k[-1]*120+1800)]
def post(w, o):
    """pitch by resampling (moves formants too: chipmunk when tiny, monstrous when giant), then tempo-correct."""
    p = o.get('pitch', 0); sp = 1.0
    if p:
        r = 2**(p/12); w = librosa.resample(w, orig_sr=int(SR*r), target_sr=SR, res_type='soxr_hq' if False else 'polyphase'); sp = 1/r
        keep = .45 if abs(p) > 3 else 1.0; sp = sp**keep
    if o.get('slow'): sp *= o['slow']
    if abs(sp-1) > .01:
        sf.write('/dev/shm/_a.wav', w, SR); os.system(f'ffmpeg -v error -y -i /dev/shm/_a.wav -af atempo={sp:.4f} /dev/shm/_b.wav'); w, _ = sf.read('/dev/shm/_b.wav', dtype='float32')
    return w
if __name__ == '__main__':
    from faster_whisper import WhisperModel
    eps = [int(a) for a in sys.argv[1].split(',')]; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None; base = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    K = Kokoro(); C = Chatterbox(); W = WhisperModel(f'{M}/whisper', device='cpu', compute_type='int8', cpu_threads=4); A = Align(); os.makedirs(f'{OUT}/ref', exist_ok=True)
    for ep in eps:
        os.makedirs(f'{OUT}/{ep:02d}', exist_ok=True)
        for ln in L[ep]:
            i, who, txt = ln[:3]; o = ln[3] if len(ln) > 3 else {}; f = f'{OUT}/{ep:02d}/{i}'
            if os.path.exists(f+'.json') and not (only and i in only): continue
            if only and i not in only: continue
            ref = f'{OUT}/ref/{who}.wav'
            if not os.path.exists(ref): v, s_, t = VOICES[who]; sf.write(ref, K.say(t, v, s_), SR)
            say = o.get('say', txt); best = None
            for k in range(3):
                w = trim(C.say(say, ref, seed=base+100*ep+k*17+hash(i) % 97 if False else base+1000*ep+k*17+sum(map(ord, i)), temp=.8)); d = len(w)/SR
                hyp = ' '.join(s.text for s in W.transcribe(librosa.resample(w, orig_sr=SR, target_sr=16000), language='en', beam_size=2, condition_on_previous_text=False)[0]).strip()
                r = sim(say, hyp); f0 = librosa.yin(w, fmin=70, fmax=500, sr=SR, frame_length=1200); e = librosa.feature.rms(y=w, frame_length=1200, hop_length=300)[0]; n = min(len(f0), len(e)); vv = np.log2(f0[:n][e[:n] > e.max()*.25]+1); live = float(np.std(vv)) if len(vv) else 0
                nw = max(1, len(norm(say))); pace = d/nw; sc = r*4 + min(live, .35)*1.5 - max(0, pace-.55)*1.2 - max(0, .17-pace)*4
                if best is None or sc > best[0]: best = (sc, w, hyp, r, live, d)
                if r > .97 and live > .16 and k >= 1: break
            sc, w, hyp, r, live, d = best; w = post(w, o); w = w/np.abs(w).max()*.9
            words = o.get('show', txt).split(); al = A(w, words); e = librosa.feature.rms(y=w, frame_length=1200, hop_length=800)[0]
            if o.get('rev'):      # backwards line: mirror the sound, the letters and the caption
                n = len(words); d = len(w)/SR; w = w[::-1].copy(); e = e[::-1]; al = [(n-1-k, c, d-b, d-a) for k, c, a, b in reversed(al)]; words = [q[::-1] for q in reversed(words)]
            sf.write(f+'.wav', w, SR); json.dump(dict(id=i, who=who, text=' '.join(words) if o.get('rev') else o.get('show', txt), words=words, chars=al, dur=len(w)/SR, env=(e/e.max()).round(3).tolist(), opts=o), open(f+'.json', 'w'))
            print(f'{ep:02d} {i:4s} {who:8s} sim={r:.2f} live={live:.2f} dur={len(w)/SR:.2f} | {txt} | {hyp}', flush=True)

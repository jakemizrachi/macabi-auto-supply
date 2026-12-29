"""Stage: actors on keyframed channels, 2.5-D painted sets, camera, light, wind, props, captions, lip-sync.
Everything is a pure function of time, so any frame can be rendered on its own (and in parallel)."""
import os, json, math, random, bisect
import numpy as np, cv2, skia
import rig
from rig import P, col, lerp, D
W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.abspath(__file__))+'/..'
PLATES = os.environ.get('MIZ_PLATES', ROOT+'/assets/plates'); AUDIO = os.environ.get('MIZ_AUDIO', ROOT+'/assets/audio'); FONT = ROOT+'/assets/fonts/LeagueSpartan-Bold.ttf'

# ───────────── easing ─────────────
def _el(u, w=11., k=5.2): return 1-math.exp(-k*u)*math.cos(w*u) if u < 1 else 1.
EASE = dict(lin=lambda u: u, io=lambda u: u*u*(3-2*u), out=lambda u: 1-(1-u)**3, **{'in': lambda u: u**3},
  back=lambda u: 1+2.4*(u-1)**3+1.4*(u-1)**2, elastic=lambda u: lerp(_el(u), 1, max(0, (u-.85)/.15)),
  expo=lambda u: 1-2**(-10*u) if u < 1 else 1., expoin=lambda u: 2**(10*(u-1)) if u > 0 else 0., step=lambda u: 1. if u > 0 else 0.)
DISCRETE = {'lh', 'rh'}
class Tracks:
    def __init__(s, base): s.base = dict(base); s.ev = []
    def key(s, t, d, dur=.25, ease='back'): s.ev.append((t, dict(d), max(dur, 1e-3), ease)); s.ev.sort(key=lambda e: e[0])
    def at(s, t):
        v = dict(s.base)
        for t0, d, dur, e in s.ev:
            if t < t0: break
            u = min(1., (t-t0)/dur)
            if u >= 1: v.update(d); continue
            q = EASE[e](u); qs = EASE['out'](u) if e in ('back', 'elastic') else q
            for k, b in d.items():
                if k in DISCRETE: v[k] = b if u > .3 else v[k]
                else: a = v[k]; v[k] = a+(b-a)*(qs if k in ('light', 'lid', 'low', 'alpha', 'blush') else q)
        return v

# ───────────── voices → mouths ─────────────
VIS = {}
for ch, v in {'A':(.85,.55,0,0),'E':(.45,.72,0,0),'I':(.50,.62,0,0),'O':(.72,.30,0,.8),'U':(.42,.22,0,.9),'Y':(.35,.6,0,0),'M':(0,.45,0,0),'B':(0,.45,0,0),'P':(0,.42,0,0),
  'F':(.14,.5,1,0),'V':(.14,.5,1,0),'L':(.38,.5,0,0),'D':(.26,.52,.6,0),'T':(.22,.52,.6,0),'N':(.24,.5,.5,0),'S':(.16,.62,1,0),'Z':(.16,.62,1,0),'C':(.24,.55,.8,0),'H':(.42,.48,0,0),
  'R':(.32,.34,0,.4),'W':(.28,.2,0,.9),'Q':(.28,.2,0,.9),'K':(.34,.5,0,0),'G':(.34,.5,0,0),'J':(.28,.42,.6,.2),'X':(.2,.55,.8,0),"'":(.2,.5,0,0),'|':(.0,.45,0,0)}.items(): VIS[ch] = v
class Line:
    def __init__(s, ep, i): s.__dict__.update(json.load(open(f'{AUDIO}/{ep:02d}/{i}.json'))); s.path = f'{AUDIO}/{ep:02d}/{i}.wav'; s.st = [c[2] for c in s.chars]
    def vis(s, u):
        if u < 0 or u > s.dur+.05 or not s.chars: return None
        k = bisect.bisect_right(s.st, u+.02)-1
        if k < 0: return (0, .45, 0, 0)
        w, c, a, b = s.chars[k]
        if u > b+.14: return (0, .45, 0, 0)
        return VIS.get(c, VIS["'"])
    def mouth(s, u):
        acc = [0., 0., 0., 0.]; n = 0
        for d, w in ((-.045, .22), (0, .5), (.04, .28)):
            v = s.vis(u+d)
            if v is None: v = (0, .45, 0, 0)
            for i in range(4): acc[i] += v[i]*w
        e = s.energy(u); acc[0] *= .55+.75*e
        return acc
    def energy(s, u):
        k = u*30; i = int(k)
        if u < 0 or i >= len(s.env): return 0.
        return lerp(s.env[i], s.env[min(i+1, len(s.env)-1)], k-i)

# ───────────── actors ─────────────
class Actor:
    def __init__(s, shot, who, over, kw):
        s.shot = shot; s.ep = shot.ep; s.who = who; s.spec = dict(rig.CAST[who]); b = dict(rig.BASE); b.update(shot.lightdef)
        for o in over: b.update(rig.POSES.get(o) or rig.FACES.get(o) or {})
        s.clip = kw.pop('clip', None); s.z = kw.pop('z', 0); s.shadowv = kw.pop('sh', None); s.spec.update(kw.pop('spec', {})); s.on = kw.pop('on', (-1e9, 1e9)); s.look = kw.pop('look', None)
        b.update(kw)
        if 'px' not in kw: b['px'] = .62*(1 if b['yaw'] > 0 else -1) if abs(b['yaw']) > .2 else 0
        s.tr = Tracks(b); s.lines = []; s.pulses = []; s.walks = []; s.seed = random.Random(f'{who}{len(shot.actors)}{shot.t0:.2f}'); s.ph = s.seed.random()*9
        t = shot.t0-1; s.blinks = []
        while t < shot.t0+40: t += s.seed.uniform(1.7, 4.2); s.blinks.append(t); (s.blinks.append(t+.26) if s.seed.random() < .2 else None)
        s.fxs = []; s.filt = None
    # — acting verbs (times default to the episode cursor) —
    def do(self, *names, at=0., dur=.28, ease='back', **kw):
        s = self; d = {}
        for n in names: d.update(rig.POSES.get(n) or rig.FACES.get(n) or (_ for _ in ()).throw(KeyError(n)))
        d.update(kw)
        if 'yaw' in kw and 'px' not in kw: d['px'] = .62*np.sign(kw['yaw']) if abs(kw['yaw']) > .2 else 0
        s.tr.key(s.ep.t+at, d, dur, ease); return s
    def pulse(s, k, amp, at=0., dur=.5, freq=3.5): s.pulses.append((s.ep.t+at, k, amp, dur, freq)); return s    # damped wobble added on top
    def walk(s, at=0., dur=99., speed=1., side=False): s.walks.append((s.ep.t+at, s.ep.t+at+dur, speed, side)); return s
    def grow(s, legs, at=0., dur=.75, antic=.16, wob=.55, face='shock', arms='panic', sfx=True, ease='elastic'):
        """Squash-anticipation → legs shoot out on a spring, wobble travels down the legs, arms and hair drag behind."""
        s.do(at=at, dur=antic, ease='out', hipy=.75*min(2, max(1, s.tr.at(s.ep.t+at)['legs']**.5)), sqx=1.10, sqy=.88, lean=4)
        g = at+antic; s.do(at=g, dur=dur, ease=ease, legs=legs, hipy=0., lean=0.); s.do(at=g, dur=.10, ease='out', sqx=.80, sqy=1.26); s.do(at=g+.12, dur=.45, ease='elastic', sqx=1., sqy=1.)
        if arms: s.do(at=g, dur=.12, ease='out', la1=8, la2=4, ra1=-8, ra2=-4, lh=6, rh=6); s.do(arms, at=g+.20, dur=.3, lean=0, tilt=0)
        if face: s.do(face, at=g, dur=.12)
        s.pulse('wob', wob, at=g, dur=1.5, freq=2.6)
        if sfx: s.ep.sfx('stretch', at=g-.02, dur=min(1.1, dur+.15), gain=-3); s.ep.sfx('boing', at=g+.10, gain=-5)
        return s
    def raw(s, t):
        v = s.tr.at(t)
        for t0, k, a, dur, f in s.pulses:
            u = t-t0
            if 0 <= u < dur*1.6: v[k] += a*math.exp(-3.4*u/dur)*math.sin(2*math.pi*f*u)
        return v
    def state(s, t):
        v = s.raw(t); q = s.raw(t-.07); ph = s.ph; lag = (q['tilt']+q['lean']*.5-v['tilt']-v['lean']*.5)*1.1 + (q['x']+q['ox']-v['x']-v['ox'])*.25
        v['torso'] *= 1+.007*math.sin(t*2.3+ph); v['lean'] += .7*math.sin(t*1.1+ph); v['tilt'] += 1.0*math.sin(t*.9+ph*2)
        for n, sg in (('la1', 1), ('la2', 1), ('ra1', -1), ('ra2', -1)): v[n] += sg*1.6*math.sin(t*1.7+ph+(n[0] == 'r')*.8)
        for b in s.blinks:
            if b-.09 < t < b+.12: v['blink'] = max(v['blink'], 1-abs(t-b)/.10 if t < b else 1-(t-b)/.13)
        sac = math.floor((t+ph)*.9); r = random.Random(sac*7+int(ph*100)); v['px'] += r.uniform(-.07, .07); v['py'] += r.uniform(-.06, .06)
        for t0, t1, sp, side in s.walks:
            if t0 <= t < t1:
                k = min(1, (t-t0)/.25, (t1-t)/.25); f = (t-t0)*sp*1.75*math.pi*2; 
                a, b = math.sin(f), math.sin(f+math.pi)
                if side:
                    d = 1 if v['yaw'] > 0 else -1
                    v['lfx'] = lerp(v['lfx'], a*.62*d, k); v['rfx'] = lerp(v['rfx'], b*.62*d, k); v['lfy'] += k*max(0, math.cos(f)*.34); v['rfy'] += k*max(0, math.cos(f+math.pi)*.34); v['ltoe'] = v['rtoe'] = d; v['kd'] = d
                    v['lfr'] = -k*d*18*max(0, math.cos(f)); v['rfr'] = -k*d*18*max(0, math.cos(f+math.pi)); sw = 24
                else:
                    v['lfy'] += k*max(0, a)*.42; v['rfy'] += k*max(0, b)*.42; v['lfx'] += k*.08*a; v['rfx'] -= k*.08*b; v['lfr'] += k*22*max(0, a); v['rfr'] -= k*22*max(0, b); sw = 9; v['hipx'] += .05*k*a
                v['hipy'] += k*(.05+.06*abs(math.sin(f))); v['tilt'] += k*2.2*math.sin(f); v['la1'] += k*sw*b; v['la2'] += k*sw*1.2*b; v['ra1'] += k*sw*b; v['ra2'] += k*sw*1.2*b
        for ln, t0 in s.lines:
            u = t-t0
            if -.05 < u < ln.dur+.08:
                o, w, th, rd = ln.mouth(u); e = ln.energy(u); v['mo'] = max(o, v['mo'] if v['mo'] > .5 else 0); v['mw'] = w; v['teeth'] = th if o < .3 else 0; v['mround'] = rd*.9 if v['smile'] < .7 else rd*.4
                v['nod'] += (e-.35)*4.0*(1 if v['yaw'] > 0 else -1); v['brow'] += (e-.3)*.10; v['oy'] -= e*3*v['s']
                g = math.sin(u*7.5)*e*9; v['la2'] += g; v['ra2'] -= g; v['ra1'] -= g*.4; v['la1'] += g*.4
        return v, lag

# ───────────── sets ─────────────
_plates = {}
class Plate:
    def __init__(s, name):
        s.name = name; im = cv2.imread(f'{PLATES}/{name}.jpg') if os.path.exists(f'{PLATES}/{name}.jpg') else None
        if im is None: im = cv2.resize(cv2.imread(f'{PLATES}/{name}.png'), None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
        h = im.shape[0]; tw = int(round(h*W/H)); o = (im.shape[1]-tw)//2; im = im[:, o:o+tw].copy(); s.img = im; s.k = h/H; s.h = H   # exact 9:16
        dp = f'{PLATES}/{name}_depth.png'; s.depth = np.full((480, 270), .5, np.float32)
        if os.path.exists(dp): d = cv2.imread(dp, 0); q = int(d.shape[0]*W/H); e = (d.shape[1]-q)//2; s.depth = cv2.resize(d[:, e:e+q], (270, 480)).astype(np.float32)/255
        s._twinkle_setup(name)
        s.wind = np.zeros((480, 270), np.float32); s.top = 0
        for (x, y, rx, ry) in SET.get(name, {}).get('wind', []): cv2.ellipse(s.wind, (int(x*270), int(y*480)), (int(rx*270), int(ry*480)), 0, 0, 360, 1., -1)
        if s.wind.any(): s.wind = cv2.GaussianBlur(s.wind, (0, 0), 9)
    def _twinkle_setup(s, name):
        """Find small lit windows in the painting; a few of them switch off and on during a shot."""
        s.tw = []
        if 'night' not in name: return
        b, g, r = [s.img[..., i].astype(int) for i in range(3)]; m = ((r > 200) & (g > 170) & (b < 150)).astype(np.uint8); n, lab, stt, _ = cv2.connectedComponentsWithStats(m)
        c = [q for q in stt[1:] if 60 < q[4] < 1400 and q[2] < 60 and q[3] < 60 and q[4] > .5*q[2]*q[3]]; random.Random(name).shuffle(c)
        for j, (x, y, w, h, _) in enumerate(c[:14]):
            x0, y0, x1, y1 = x-2, y-2, x+w+2, y+h+2; on = s.img[y0:y1, x0:x1].copy(); k = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.float32), (0, 0), 1)[..., None]
            if on.size: s.tw.append((y0, y1, x0, x1, on, (on*(1-k)+np.array([74, 52, 44])*k).astype(np.uint8), 2.2+j*.7, j*1.7))
        s.twst = [1]*len(s.tw)
    def twinkle(s, t):
        for j, (y0, y1, x0, x1, on, off, per, o) in enumerate(getattr(s, 'tw', [])):
            v = 0 if ((t+o) % (per*2)) < per*.55 else 1
            if v != s.twst[j]: s.img[y0:y1, x0:x1] = on if v else off; s.twst[j] = v
def nomoon(a, name):
    """One moon per sky: paint the lower plates' moon out when skies are stacked."""
    if 'moon' not in SET.get(name, {}): return a
    x, y, r = SET[name]['moon']; yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx-x, yy-y); L = np.clip(int(x-r*1.02), 0, W-1); Q = np.clip(int(x+r*1.02), 0, W-1); u = np.clip((xx-L)/(Q-L), 0, 1)[..., None]
    lc = cv2.GaussianBlur(a[:, max(0, L-8):L+8].mean(1)[:, None], (1, 41), 0).reshape(H, 1, 3); rc = cv2.GaussianBlur(a[:, Q-8:Q+8].mean(1)[:, None], (1, 41), 0).reshape(H, 1, 3)
    m = np.clip((r-d)/(r*.18), 0, 1)[..., None]; return (a*(1-m)+(lc*(1-u)+rc*u)*m).astype(np.float32)
class Tall:
    """Plates stacked bottom→top, feather-blended through their skies, so the camera can ride upward in one take."""
    def __init__(s, names, feather=520):
        ps = [plate(n) for n in names]; k = 1.0; s.k = k; f = feather; n = len(ps); tot = H*n-f*(n-1); s.h = H; s.top = -(tot-H)
        img = np.zeros((tot, W, 3), np.float32); dep = np.zeros((tot//4, W//4), np.float32)
        for i, p in enumerate(ps):
            a = cv2.resize(p.img, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); a = nomoon(a, names[i]) if i < n-1 else a; y0 = tot-H-i*(H-f); d = cv2.resize(p.depth, (W//4, H//4))
            if i and names[i] == 'sky_day':      # its rooftops would ghost through the seam: continue the clean sky downward instead
                r0 = 1690; sky = cv2.GaussianBlur(a[r0-30:r0].mean(0)[None], (301, 1), 0); k_ = np.clip((np.arange(H)-r0+30)/60, 0, 1)[:, None, None]; a = a*(1-k_)+sky*k_; d = d.copy(); d[r0//4-8:] = d[r0//4-9:r0//4-8].min()
            m = np.ones(H, np.float32)
            if i: m[-f:] = .5+.5*np.cos(np.linspace(0, np.pi, f))
            img[y0:y0+H] = img[y0:y0+H]*(1-m[:, None, None])+a*m[:, None, None]; m4 = m[::4]; q = y0//4; h4 = min(H//4, dep.shape[0]-q); dep[q:q+h4] = dep[q:q+h4]*(1-m4[:h4, None])+d[:h4]*m4[:h4, None]
        s.img = img.astype(np.uint8); s.depth = dep; s.wind = np.zeros_like(dep); s.name = names[0]
    def twinkle(s, t): pass
def plate(n):
    if n not in _plates: _plates[n] = Plate(n) if isinstance(n, str) else Tall(n)
    return _plates[n]
# per-set lighting + living details, positions in 0..1 of the plate
SET = {}
def _amb(name, **k): SET[name] = k
def _load_sets():
    exec(compile(open(ROOT+'/engine/sets.py').read(), 'sets.py', 'exec'), globals())

import types as _ty
def freeze(fn, _d=0):
    """Snapshot the numbers a drawing lambda closed over, so reusing `g`/`t0` later in an episode can't move earlier props."""
    if not isinstance(fn, _ty.FunctionType) or not fn.__closure__ or _d > 3: return fn
    cells = []
    for q in fn.__closure__:
        try: v = q.cell_contents
        except ValueError: cells.append(q); continue
        cells.append(_ty.CellType(freeze(v, _d+1) if isinstance(v, _ty.FunctionType) else v) if isinstance(v, (int, float, _ty.FunctionType)) else q)
    n = _ty.FunctionType(fn.__code__, fn.__globals__, fn.__name__, fn.__defaults__, tuple(cells)); n.__kwdefaults__ = fn.__kwdefaults__; n.__dict__.update(fn.__dict__); return n

class Shot:
    def __init__(s, ep, bg, t0, cam, light):
        s.ep = ep; s.bg = bg; s.t0 = t0; s.t1 = None; s.actors = []; s.props = []; s.shakes = []; s.pips = []; s.par = 1.; s.dof = 0; s.macro = None
        name = bg if isinstance(bg, str) else (bg[0] if bg else None); s.cfg = SET.get(name, {}); s.lightdef = dict(s.cfg.get('light', {})); s.lightdef.update(light or {}); s.shadow = s.cfg.get('shadow', (.5, -.2, .4))
        c = dict(x=540., y=960., z=1.05, rot=0., dark=0.); c.update(cam or {}); s.cam = Tracks(c); s.follow = None; s.seed = random.Random(t0); s.par = s.cfg.get('par', 1.)
    def add(self, who, *over, **kw): a = Actor(self, who, over, kw); self.actors.append(a); return a
    def move(s, at=0., dur=1., ease='io', **kw): s.cam.key(s.ep.t+at, kw, dur, ease); return s
    def shake(s, amp=16, at=0., dur=.5): s.shakes.append((s.ep.t+at, amp, dur)); return s
    def punch(s, z=.07, at=0.): s.shakes.append((s.ep.t+at, -z, .35)); return s
    def prop(s, fn, z=1, t0=None, t1=None): s.props.append((freeze(fn), z, s.ep.t if t0 is None else t0, 1e9 if t1 is None else t1)); return s
    def camat(s, t):
        c = s.cam.at(t); c['x'] += 5*math.sin(t*.7+s.t0); c['y'] += 5*math.sin(t*.53+1+s.t0); c['rot'] += .12*math.sin(t*.6)
        if s.follow:
            a, oy, k = s.follow; st = a.raw(t); J = rig.joints(st); c['y'] = lerp(c['y'], st['y']+J['headc'][1]+oy, k if not callable(k) else k(t))
        for t0, a, d in s.shakes:
            u = t-t0
            if 0 <= u < d*1.5:
                e = math.exp(-4*u/d)
                if a < 0: c['z'] *= 1-a*e
                else: c['x'] += a*e*math.sin(u*71); c['y'] += a*e*math.cos(u*63); c['rot'] += a*.05*e*math.sin(u*57)
        return c

# ───────────── painting a frame ─────────────
_gx, _gy = np.meshgrid((np.arange(W//4)*4+2).astype(np.float32), (np.arange(H//4)*4+2).astype(np.float32))
def paint_bg(shot, t, c, cprev):
    if shot.bg is None: return np.zeros((H, W, 4), np.uint8)+np.array([18, 12, 10, 255], np.uint8)
    p = plate(shot.bg); p.twinkle(t); z = c['z']; X = c['x']; Y = c['y'];
    if shot.macro: k, bx, by = shot.macro; z = z*k; X = bx+(X-540)/k; Y = by+(Y-960)/k      # tiny-character shots: camera pressed right up to the set
    elif not str(shot.bg if isinstance(shot.bg, str) else shot.bg[0]).startswith(('facade', 'bedroom')): hw = min(W/2, W/2/z*1.03); X = min(max(X, hw), W-hw)      # never pan past the painted edge (sets with props glued to them are exempt)
    a = D(c['rot']); ca, sa = math.cos(a), math.sin(a)
    u = (_gx-W/2); v = (_gy-H/2); u, v = u*ca+v*sa, -u*sa+v*ca
    wx = X+u/z; wy = Y+v/z
    def smp(m, x, y): return cv2.remap(m, (x/W*m.shape[1]).astype(np.float32)-.5, ((y-p.top)/(p.h-p.top)*m.shape[0]).astype(np.float32)-.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = smp(p.depth, wx, wy)-.55; par = shot.par*(.55 if p.top == 0 else .25)
    ze = z*np.power(z, d*par*.8); wx = X+u/ze+(X-540)*d*par*.22; wy = Y+v/ze+(Y-960)*d*par*(.16 if p.top == 0 else 0)
    if p.wind.any():
        m = smp(p.wind, wx, wy); g = .6+.4*math.sin(t*.8); wx = wx+m*g*(3.6*np.sin(t*1.9+wy*.012+wx*.006)+1.6*np.sin(t*4.1+wy*.05+wx*.03)); wy = wy+m*g*1.5*np.sin(t*2.6+wx*.02)
    mx = cv2.resize((wx*p.k).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); my = cv2.resize(((wy-p.top)*p.k).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    im = cv2.remap(p.img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    vy = abs(c['y']-cprev['y'])*z*.6; vx = abs(c['x']-cprev['x'])*z*.6
    if vy > 14: im = cv2.blur(im, (1, int(min(vy, 260))|1))
    if vx > 14: im = cv2.blur(im, (int(min(vx, 260))|1, 1))
    if shot.dof: im = cv2.GaussianBlur(im, (0, 0), shot.dof)
    if c['dark'] > .01: im = cv2.convertScaleAbs(im, alpha=1-c['dark'])
    return cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)

_vig = None
def vignette(c, a=.42):
    sh = skia.GradientShader.MakeRadial(skia.Point(W/2, H*.46), H*.66, [skia.Color(0,0,0,0), skia.Color(0,0,0,0), skia.Color(3,4,16,int(255*a))], [0, .55, 1]); c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))
def glow(c, x, y, r, cc, a):
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, [col(cc, a), col(cc, a*.35), col(cc, 0)], [0, .35, 1]); c.drawCircle(x, y, r, skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kScreen, AntiAlias=True))

def paint_shot(shot, t):
    cm = shot.camat(t); cp = shot.camat(t-1/FPS); arr = paint_bg(shot, t, cm, cp)
    sf = skia.Surface(arr, colorType=skia.kBGRA_8888_ColorType) if False else skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), arr, W*4)
    c = sf.getCanvas(); c.save(); c.translate(W/2, H/2); c.rotate(-cm['rot'] if False else cm['rot']); c.scale(cm['z'], cm['z']); c.translate(-cm['x'], -cm['y'])
    if 'live' in shot.cfg: shot.cfg['live'](c, t, shot)
    items = [(z, 0, i, ('p', f)) for i, (f, z, a, b) in enumerate(shot.props) if a <= t < b]+[(a.z, 1, i, ('a', a)) for i, a in enumerate(shot.actors) if a.on[0] <= t < a.on[1]]
    for z, _, _, (k, o) in sorted(items, key=lambda q: q[:3]):
        if k == 'p': c.save(); o(c, t); c.restore(); continue
        st, lag = o.state(t); c.save()
        if o.clip:
            if callable(o.clip): c.clipPath(o.clip(t), True)
            else: c.clipRect(skia.Rect.MakeXYWH(*o.clip), skia.ClipOp.kIntersect, True)
        if o.filt and o.filt(t) is not None: q = skia.Paint(ColorFilter=o.filt(t)); c.saveLayer(None, q)
        rig.draw(c, o.spec, st, t, lag, shadow=o.shadowv if o.shadowv is not None else shot.shadow)
        if o.filt and o.filt(t) is not None: c.restore()
        for fn in o.fxs: fn(c, t, st, rig.joints(st))
        c.restore()
    c.restore(); sf.flushAndSubmit() if hasattr(sf, 'flushAndSubmit') else None
    vignette(c, shot.cfg.get('vig', .40))
    return sf, arr

# ───────────── captions (matched to the night reference: Spartan bold, black pill, orange-red active word) ─────────────
_tf = None
def font(sz):
    global _tf
    if _tf is None: _tf = skia.Typeface.MakeFromFile(FONT)
    f = skia.Font(_tf, sz); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def rows_of(words):
    n = sum(len(w)+1 for w in words)
    if n <= 19 or len(words) < 3: return [list(range(len(words)))]
    best = min(range(1, len(words)), key=lambda k: abs(sum(len(w)+1 for w in words[:k])-sum(len(w)+1 for w in words[k:]))-(.5 if k > len(words)/2 else 0)); return [list(range(best)), list(range(best, len(words)))]
def chunks(line):
    ws = line.words; tm = {}
    for w, ch, a, b in line.chars:
        if ch != '|': tm[w] = (min(tm.get(w, (9e9, 0))[0], a), max(tm.get(w, (0, 0))[1], b))
    last = 0
    for i in range(len(ws)): tm.setdefault(i, (last, last+.2)); last = tm[i][1]
    out = []; cur = []
    for i, w in enumerate(ws):
        cur.append(i); n = sum(len(ws[k])+1 for k in cur); rem = len(ws)-i-1
        if (w[-1] in '.!?—' and w not in ('...',)) or (len(cur) >= 6 or n > 25) and rem != 1 or (w[-1] == ',' and len(cur) >= 3): out.append(cur); cur = []
    if cur: out.append(cur)
    # merge one-word orphans into a neighbour when short
    m = []
    for g in out:
        if m and (len(g) == 1 or len(m[-1]) == 1) and sum(len(ws[k])+1 for k in m[-1]+g) <= 22 and tm[g[0]][0]-tm[m[-1][-1]][1] < .45: m[-1] = m[-1]+g
        else: m.append(list(g))
    return [dict(words=[ws[k] for k in g], t=[tm[k] for k in g]) for g in m]
def caption(c, caps, t, y=1500, cuts=None):
    '''cuts: shot changes; a finished line does not linger into the next shot, and a new line replaces the old one'''
    for t0, line, ch, yy in (caps if cuts is None else reversed(caps)):
        for i, k in enumerate(ch):
            a = t0+k['t'][0][0]-.06; b = t0+(ch[i+1]['t'][0][0]-.06 if i+1 < len(ch) else min(line.dur, k['t'][-1][1])+.28)
            if cuts is not None and i+1 == len(ch): q = t0+k['t'][-1][1]-.12; b = min([b]+[x for x in cuts if q <= x < b])
            if a <= t < b: _cap(c, k, t-t0, yy or y, min(1, (t-a)/.09)); return
def _cap(c, k, u, y, pop):
    sz = 66; f = font(sz); R = rows_of(k['words']); act = 0
    for i, (a, b) in enumerate(k['t']):
        if u >= a-.03: act = i
    sp = f.measureText(' ')+4; c.save(); s = .86+.14*EASE['back'](pop); c.translate(W/2, y); c.scale(s, s); lh = 92
    lay = []
    for ri, row in enumerate(R):
        ww = [f.measureText(k['words'][i]) for i in row]; tot = sum(ww)+sp*(len(row)-1); lay.append((row, ww, tot))
    mx = max(l[2] for l in lay); q = min(1, 930/mx); c.scale(q, q)
    for ri, (row, ww, tot) in enumerate(lay):
        yy = (ri-(len(R)-1)/2)*lh; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-tot/2-30, yy-lh/2, tot/2+30, yy+lh/2+(1 if ri < len(R)-1 else 0)), 22, 22), P((0,0,0), .97))
    for ri, (row, ww, tot) in enumerate(lay):
        yy = (ri-(len(R)-1)/2)*lh; x = -tot/2
        for i, w in zip(row, ww):
            if i == act:
                g = min(1, max(0, (u-k['t'][i][0]+.03)/.08)); e = 2*(1-g); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x-11-e, yy-lh/2+7-e, x+w+11+e, yy+lh/2-7+e), 13, 13), P((251,80,46)))
            c.drawString(k['words'][i], x, yy+sz*.315, f, P((255,255,255))); x += w+sp
    c.restore()

# ───────────── episode ─────────────
class Episode:
    def __init__(s, n, title): s.n = n; s.title = title; s.t = 0.; s.shots = []; s.caps = []; s.voice = []; s.sfxs = []; s.music = []; s.over = []; s.end = None; s.beds = []
    def shot(s, bg, cam=None, light=None, trans=None):
        if s.shots: s.shots[-1].t1 = s.t
        s.over = [(a, min(b, s.t) if getattr(fn, 'cut', 0) and a < s.t else b, fn) for a, b, fn in s.over]
        sh = Shot(s, bg, s.t, cam, light); sh.trans = trans; s.shots.append(sh); return sh
    def cut(s, sh):                      # return to an earlier shot's setup (angle/reverse-angle editing)
        import copy
        s.shots[-1].t1 = s.t if s.shots[-1].t1 is None else s.shots[-1].t1; n = copy.copy(sh); n.t0 = s.t; n.t1 = None; n.trans = None; s.shots.append(n); return n
    def say(s, i, actor=None, at=0., gap=.12, y=None, adv=True, gain=0., mute=False):
        ln = Line(s.n, i); t = s.t+at
        for a in (actor if isinstance(actor, (list, tuple)) else [actor]):
            if a is not None: a.lines.append((ln, t))
        if not mute: s.voice.append((t, ln, gain))
        if not ln.opts.get('nocap'): s.caps.append((t, ln, chunks(ln), y))
        if adv: s.t = t+ln.dur+gap
        return ln
    def wait(s, d): s.t += d; return s
    def to(s, t): s.t = max(s.t, t); return s
    def sfx(s, name, at=0., gain=0., **k): s.sfxs.append((s.t+at, name, gain, k))
    def bed(s, name, gain=-20., at=0., dur=None): s.beds.append([s.t+at, name, gain, dur])
    def play(s, style, gain=-17., at=0., dur=None, **k): 
        for m in s.music:
            if m[3] is None: m[3] = s.t+at-m[0]
        s.music.append([s.t+at, style, gain, dur, k])
    def hush(s, at=0.):
        for m in s.music:
            if m[3] is None: m[3] = s.t+at-m[0]
    def overlay(s, fn, t0=None, dur=None): t0 = s.t if t0 is None else t0; s.over.append((t0, 1e9 if dur is None else t0+dur, freeze(fn)))
    def fin(s, t=None): s.end = t or s.t; s.shots[-1].t1 = s.end; return s
    def frame(s, t):
        sh = next((x for x in reversed(s.shots) if x.t0 <= t+1e-6), s.shots[0]); sf, arr = paint_shot(sh, t); c = sf.getCanvas()
        for pip, rect, a, b, side in sh.pips:
            if a <= t < b:
                e = EASE['back'](min(1, (t-a)/.3))*(1-EASE['in'](max(0, min(1, (t-b+.2)/.2)))); sf2, arr2 = paint_shot(pip, t); im = sf2.makeImageSnapshot(); x, y, w, h = rect; dx = (1-e)*(w+120)*side
                c.save(); rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x+dx, y, w, h), 40, 40); q = P((0,0,0), .5); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18)); c.drawRRect(rr, q)
                c.save(); c.clipRRect(rr, True); k = max(w/W, h/H); c.drawImageRect(im, skia.Rect.MakeXYWH(x+dx+w/2-W*k/2, y+h/2-H*k/2, W*k, H*k), skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
                c.drawRRect(rr, P((255,255,255), 1, 10)); c.drawRRect(rr, P((10,10,14), 1, 3)); c.restore()
        for a, b, fn in s.over:
            if a <= t < b: c.save(); fn(c, t-a, t); c.restore()
        caption(c, s.caps, t, cuts=[q.t0 for q in s.shots] if s.n > 200 else None); sf.flushAndSubmit() if hasattr(sf, 'flushAndSubmit') else None
        return arr
import sys as _sys
_sys.modules.setdefault('stage', _sys.modules[__name__]); _load_sets()

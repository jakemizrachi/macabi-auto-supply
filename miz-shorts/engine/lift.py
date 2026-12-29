"""Props and effects for THE ELEVATOR WITH INFINITE FLOORS: the elevator, its talking display, buttons, footage, giants, gold, pigeons."""
from kit import *
import stage, numpy as np
from stage import plate, paint_shot, Shot, Tracks, FPS
from props import burst, poof, dust, sparks, shards
G = 1345; LED = (255, 86, 52); GOLD = (255, 204, 70)
def ease(t, t0, d, k='io'): return EASE[k](max(0, min(1, (t-t0)/d)))
def ski(p):
    if not hasattr(p, '_ski'): p._ski = skia.Image.fromarray(np.ascontiguousarray(np.dstack([p.img, np.full(p.img.shape[:2], 255, np.uint8)])), colorType=skia.kBGRA_8888_ColorType)
    return p._ski
def pic(c, name, x, y, w, h, z=1., cx=.5, cy=.5):
    '''a painted set seen through an opening'''
    im = ski(plate(name)); iw, ih = im.width(), im.height(); k = max(w/iw, h/ih)*z; W_, H_ = w/k, h/k; sx = min(max(0, cx*iw-W_/2), iw-W_); sy = min(max(0, cy*ih-H_/2), ih-H_)
    c.drawImageRect(im, skia.Rect.MakeXYWH(sx, sy, W_, H_), skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
# ── the elevator's voice: an LED display with a face ──
class Lift:
    '''e.L = Lift(e): floor(t) label + mouth that follows the voice lines'''
    def __init__(s, e): s.e = e; s.lab = [(-1, '0')]; s.lines = []; s.mood = [(-1, 'flat')]
    def say(s, i, **k): t = s.e.t+k.get('at', 0); ln = s.e.say(i, None, **k); s.lines.append((ln, t)); return ln
    def set(s, txt, at=0., mood=None): s.lab.append((s.e.t+at, txt)); (s.mood.append((s.e.t+at, mood)) if mood else None)
    def spin(s, a, b, at=0., dur=1.5, fmt=None): s.lab.append((s.e.t+at, (a, b, s.e.t+at, dur, fmt or (lambda v: f'{int(v):,}'))))
    def label(s, t):
        v = [q for q in s.lab if q[0] <= t][-1][1]
        if isinstance(v, tuple): a, b, t0, d, f = v; u = min(1, (t-t0)/d); return f(a+(b-a)*u**2.4)
        return v
    def talk(s, t):
        for ln, t0 in s.lines:
            if 0 <= t-t0 < ln.dur: return .12+ln.energy(t-t0)
        return 0
    def draw(s, c, x, y, w=300, h=96, t=0, face=True):
        k = h/96; rr(c, x-w/2, y-h/2, w, h, 18*k, (34, 26, 24), 8*k); rr(c, x-w/2+9*k, y-h/2+9*k, w-18*k, h-18*k, 11*k, (18, 8, 8), 3*k); lab = s.label(t); m = s.talk(t); fx_ = x-w/2+(62*k if face else 0)
        if face:
            bl = (t % 3.7) < .12; mo = [q for q in s.mood if q[0] <= t][-1][1]
            for q in (-1, 1): X = fx_+q*17*k; (c.drawLine(X-7*k, y-9*k, X+7*k, y-9*k, P(LED, 1, 5*k)) if bl or mo == 'flat' else c.drawCircle(X, y-10*k, 7*k, P(LED))) ; (c.drawLine(X, y-9*k, X, y-2*k, P(LED, 1, 8*k)) if mo == 'flat' and not bl else None)
            if m: o = 5+17*m; c.drawOval(skia.Rect.MakeXYWH(fx_-13*k, y+8*k, 26*k, o*k), P(LED))
            else: c.drawLine(fx_-12*k, y+15*k, fx_+12*k, y+15*k, P(LED, 1, 5*k))
        f = font(58*k); tw = f.measureText(lab); room = w-(118*k if face else 40*k); q = min(1, room/max(1, tw)); X = (x+(44*k if face else 0)); c.save(); c.translate(X, y+20*k); c.scale(q, q)
        gl = P(LED, .55); gl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9*k)); c.drawString(lab, -tw/2, 0, f, gl); c.drawString(lab, -tw/2, 0, f, P((255,150,110))); c.restore()
# ── riding inside: painted cabin, real sliding doors ──
R_ = 1440
DR = dict(x0=286, x1=799, y0=627, y1=1410, led=516)       # door opening of the painted cabin, measured on the plate
def ride(e, cam_=None, dest=None, dz=1., dcx=.5, dcy=.55, live=None, fall=None, **k):
    '''shot inside the cabin, facing the doors. s.doors(1) opens them onto `dest`'''
    s = e.shot('lift_in', cam_ or cam(1.14, 540, 1070)); s.cfg = dict(s.cfg); op = Tracks(dict(v=k.get('open', 0.))); s.op = op; s.dest = dest
    def doors(v, at=0., dur=.8, sfx=True): op.key(e.t+at, dict(v=v), dur, 'io'); (e.sfx('doors', at=at, gain=-6, dur=dur) if sfx else None); return s
    def lv(c, t, sh):
        o = op.at(t)['v']; x0, x1, y0, y1 = (DR[q] for q in ('x0', 'x1', 'y0', 'y1')); w = x1-x0; h = y1-y0; mid = (x0+x1)/2; r = skia.Rect.MakeLTRB(x0, y0, x1, y1)
        if o > .002:
            c.save(); c.clipRect(r, skia.ClipOp.kIntersect, True)
            if s.dest: pic(c, s.dest, x0, y0, w, h, dz, dcx, dcy)
            else: c.drawRect(r, P((10,8,20)))
            if live: live(c, t)
            g = skia.GradientShader.MakeLinear([skia.Point(x0, 0), skia.Point(x1, 0)], [skia.Color(0,0,0,120), skia.Color(0,0,0,0), skia.Color(0,0,0,0), skia.Color(0,0,0,120)], [0, .12, .88, 1]); c.drawRect(r, skia.Paint(Shader=g)); c.restore(); im = ski(plate('lift_in')); kk = plate('lift_in').k
            for d in (-1, 1):
                a, b = (x0, mid) if d < 0 else (mid, x1); dx = d*o*(w/2-14); c.save(); c.clipRect(r, skia.ClipOp.kIntersect, True); c.drawImageRect(im, skia.Rect.MakeLTRB(a*kk, y0*kk, b*kk, y1*kk), skia.Rect.MakeLTRB(a+dx, y0, b+dx, y1), skia.SamplingOptions(skia.FilterMode.kLinear)); X = mid+dx; c.drawLine(X, y0, X, y1, P(INK, 1, 7)); c.restore()
            c.drawRect(r, P(INK, 1, 7))
        elif s.falling: u = [q for q in s.falling if q[0] <= t < q[1]]; (streak(c, t, mid, y0, y1) if u else None)
        e.L.draw(c, mid, DR['led'], 400, 88, t)
    s.falling = []; s.cfg['live'] = lv; s.doors = doors; return s
def streak(c, t, x, y0, y1, up=1): u = (t*5.2) % 1; yy = lerp(y1, y0, u) if up > 0 else lerp(y0, y1, u); L = 240; q = P((255,240,190), .95, 9); c.save(); c.clipRect(skia.Rect.MakeLTRB(x-60, y0, x+60, y1)); c.drawLine(x, yy-L/2, x, yy+L/2, q); glow(c, x, yy, 170, (255,220,140), .8); c.restore()
def drop(e, s, folk, dur=2., amp=14, up=False):
    '''free fall: everyone lifts off the floor'''
    s.falling.append((e.t, e.t+dur)); s.shake(amp, dur=dur*1.2); e.sfx('fall', dur=dur, gain=-3)
    for i, a in enumerate(folk): a.do('fly', 'terror', at=.05, dur=.2); a.do(at=.05, dur=.6, y=a.tr.base['y']-(150+40*(i % 2)), ease='out'); a.pulse('rot', 16*(1 if i % 2 else -1), at=.1, dur=dur*1.6, freq=.9); a.do(at=dur, dur=.14, y=a.tr.base['y'], ease='in'); a.do(at=dur+.12, dur=.12, hipy=.9, sqx=1.12, sqy=.86); a.do('idle', 'cringe', at=dur+.24, dur=.35, hipy=0, sqx=1, sqy=1, ease='elastic')
    e.sfx('thud', at=dur+.1, gain=1); s.shake(24, at=dur+.1, dur=.4)
# ── the elevator seen from outside, standing in another world ──
class Cab:
    '''Cab(e, s, x, y, k): back z=-3, doors+frame z=-.5. Put riders at z=-1..-2, spaced ±190*k around x'''
    def __init__(s, e, sh, x=540, y=G, k=1., open=0., z=0., label=None, w=680, h=850):
        s.e = e; s.x = x; s.y = y; s.k = k; s.w = w; s.h = h; s.op = Tracks(dict(v=open, dx=0., dy=0., a=1.)); s.sh = sh; s.lab = label
        sh.prop(s.back, z-3, t0=-1e9); sh.prop(s.front, z-.5, t0=-1e9)
    def doors(s, v, at=0., dur=.7, sfx=True, gain=-5): s.op.key(s.e.t+at, dict(v=v), dur, 'io'); (s.e.sfx('doors', at=at, gain=gain, dur=dur) if sfx else None); return s
    def do(s, at=0., dur=.5, ease='io', **k): s.op.key(s.e.t+at, k, dur, ease); return s
    def _in(s, c, t): v = s.op.at(t); c.translate(s.x+v['dx'], s.y+v['dy']); c.scale(s.k, s.k); return v
    def back(s, c, t):
        s._in(c, t); w, h = s.w/2, s.h; r = skia.Rect.MakeLTRB(-w, -h, w, 0); sh = skia.GradientShader.MakeRadial(skia.Point(0, -h*.72), h*.95, [skia.Color(214,150,92), skia.Color(140,84,48), skia.Color(74,42,28)], [0, .55, 1]); c.drawRect(r, skia.Paint(Shader=sh))
        iw = w*.72; c.drawPath(poly([(-w, 0), (-iw, -70), (iw, -70), (w, 0)]), P((122,84,58))); [c.drawLine(-iw+2*iw*i/4, -70, -w+2*w*i/4, 0, P((70,44,30), .7, 5)) for i in range(1, 4)]; c.drawRect(skia.Rect.MakeLTRB(-iw, -h+50, iw, -70), P(INK, .55, 6)); [c.drawLine(q*iw, -70, q*w, 0, P(INK, .55, 6)) for q in (-1, 1)]; [c.drawLine(q*iw, -h+50, q*w, -h, P(INK, .55, 6)) for q in (-1, 1)]
        c.drawLine(-iw, -330, iw, -330, P(INK, 1, 20)); c.drawLine(-iw, -330, iw, -330, P((226,176,92), 1, 10)); glow(c, 0, -h+30, 420, (255,226,160), .55)
    def front(s, c, t):
        v = s._in(c, t); w, h, o = s.w/2, s.h, v['v']; r = skia.Rect.MakeLTRB(-w, -h, w, 0); c.save(); c.clipRect(r, skia.ClipOp.kIntersect, True)
        for d in (-1, 1):
            c.save(); c.translate(d*o*(w-12), 0); a, b = (-w, 0) if d < 0 else (0, w); q = skia.Rect.MakeLTRB(a, -h, b, 0); sh = skia.GradientShader.MakeLinear([skia.Point(a, 0), skia.Point(b, 0)], [skia.Color(206,160,84), skia.Color(246,212,136), skia.Color(196,146,74)], [0, .45, 1]); c.drawRect(q, skia.Paint(Shader=sh)); m = (a+b)/2; c.drawRect(q, P(INK, 1, 8))
            for f in (.36, .24): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(m-w*f, -h*(.5+f*1.55), m+w*f, -h*(.5-f*1.55)), 60*f*3, 60*f*3), P((120,80,38), 1, 6))
            c.drawPath(poly([(m, -h*.62), (m+w*.12, -h*.5), (m, -h*.38), (m-w*.12, -h*.5)]), P((150,104,52))); c.restore()
        c.restore(); f = 52
        for z in ((-w-f, -h-f, f, h+f), (w, -h-f, f, h+f)): rr(c, *z, 8, (150,100,56), 9)
        rr(c, -w-f-20, -h-f-64, 2*(w+f)+40, 92, 16, (176,122,66), 9); s.e.L.draw(c, 0, -h-f-18, 330, 92, t)
        if s.lab is None: rr(c, w+f*.5-17, -h*.5-42, 34, 84, 10, (70,48,34), 5); c.drawCircle(w+f*.5, -h*.5-18, 10, P((255,200,90))); c.drawCircle(w+f*.5, -h*.5+18, 10, P((110,90,80)))
# ── button panel close-up ──
def button(c, x, y, r, lab, lit=0., f=(236,222,190), dn=0.):
    c.drawCircle(x, y+6, r+9, P(INK)); c.drawCircle(x, y, r+3, P((120,84,46))); y += 5*dn; q = mixc(f, (255,214,110), lit); c.drawCircle(x, y, r-3, P(q)); c.drawCircle(x, y, r-3, P(INK, 1, 6)); c.drawArc(skia.Rect.MakeXYWH(x-r*.68, y-r*.72, r*1.36, r*1.36), 200, 70, False, P((255,255,255), .7, 6)); (glow(c, x, y, r*2.6, (255,190,80), .8*lit) if lit > .05 else None); text(c, lab, x, y+r*.32, r*(.95 if len(lab) < 3 else .62), (40,26,22))
def panel(press=None, t0=0, zero=True, warn=True, many=0):
    '''press = time the 0 is pushed'''
    def f(c, t):
        n = 0
        for j in range(3):
            for i in range(3): button(c, 270+i*270, 420+j*230, 82, str(9-(j*3+2-i)))
        lit = ease(t, press, .08) if press else 0; dn = lit*(1-ease(t, press+.25, .2)) if press else 0
        if zero:
            [glow(c, 540, 1190, 330, (255,60,40), .35+.25*math.sin(t*5))]; button(c, 540, 1190, 128, '0', lit, (232,70,58), dn*2)
        if warn: c.save(); c.translate(540, 1010); c.rotate(-3); rr(c, -330, -62, 660, 100, 8, (255,226,90), 7); [c.drawPath(poly([(-330+q*60, 38), (-300+q*60, 38), (-312+q*60, 22), (-342+q*60, 22)]), P(INK)) for q in range(1, 11)]; text(c, 'DO NOT PRESS', 0, 6, 74, (30,20,20)); c.restore()
    return f
def finger(e, tx, ty, press, x0=1250, y0=2050, hold=.35, s=1., wiggle=0.):
    '''cartoon hand sliding in to press at (tx, ty)'''
    a0 = e.t
    def f(c, t):
        u = ease(t, a0, max(.05, press-a0-.12), 'out'); v = ease(t, press-.09, .09, 'in'); w = ease(t, press+hold, .3, 'in'); x = lerp(x0, tx+120*s, u); y = lerp(y0, ty+150*s, u); x = lerp(x, tx+12*s, v); y = lerp(y, ty+20*s, v); x = lerp(x, x0, w); y = lerp(y, y0, w); x += wiggle*9*math.sin(t*22)*(1-v)
        dx, dy = 520*s, 700*s; c.drawLine(x+70*s, y+100*s, x+dx, y+dy, P(INK, 1, 92*s)); c.drawCircle(x+74*s, y+104*s, 84*s, P(INK)); c.drawLine(x+60*s, y+84*s, x, y, P(INK, 1, 56*s)); c.drawLine(x+92*s, y+60*s, x+40*s, y+40*s, P(INK, 1, 46*s)); c.drawLine(x+20*s, y+110*s, x-10*s, y+88*s, P(INK, 1, 44*s))
    return f
# ── the shaft ──
def fallshaft(e, dur, sgn=1, box=True, y=900):
    a0 = e.t
    def f(c, t):
        u = t-a0; r = random.Random(4)
        for i in range(34):
            x = r.choice([r.uniform(20, 330), r.uniform(750, 1060)]); sp = r.uniform(2400, 5200); yy = (r.uniform(0, 2600)-sgn*sp*u) % 2600-340; cc = r.choice([(255,206,110), (120,230,255), (255,120,160), (150,255,170), (200,150,255)]); L = 60+sp*.05; k = r.uniform(.5, 1.2); c.drawRect(skia.Rect.MakeXYWH(x, yy, 46*k, L+70*k), P(cc, .8)); glow(c, x+23*k, yy+60, 130*k, cc, .6)
        if box: c.save(); c.translate(540+7*math.sin(t*40), y+9*math.cos(t*33)); c.rotate(2.5*math.sin(t*9)); [c.drawLine(q, -1400, q*.6, -260, P(INK, 1, 9)) for q in (-60, 60)]; rr(c, -190, -270, 380, 500, 18, (168,112,60), 12); rr(c, -140, -200, 280, 380, 8, (255,226,150), 9); c.drawLine(0, -200, 0, 180, P(INK, 1, 9)); glow(c, 0, 0, 480, (255,214,120), .55); [c.drawLine(x, 240, x+10*math.sin(t*30+x), 330+60*abs(math.sin(t*23+x)), P((255,190,80), .9, 14)) for x in (-130, 0, 130)]; c.restore()
    return f
# ── gold ──
def _gmat(k):
    a = [.34, .50, .16]; r = [q*.62 for q in a]; g = [q*.60 for q in a]; b = [q*.34 for q in a]; M = [r+[0, .44], g+[0, .25], b+[0, .03], [0, 0, 0, 1, 0]]; I = [[1,0,0,0,0], [0,1,0,0,0], [0,0,1,0,0], [0,0,0,1,0]]
    return skia.ColorFilters.Matrix([lerp(I[i][j], M[i][j], k) for i in range(4) for j in range(5)])
GOLDF = _gmat(1.)
def gild(a, t0, dur=.45, off=1e9): a.filt = lambda t: None if t < t0 or t > off+.5 else _gmat(ease(t, t0, dur)*(1-ease(t, off, .5))); return a
def twinkles(x, y, r, t0, n=7, seed=2, t1=1e9):
    def f(c, t):
        if not t0 <= t < t1: return
        q = random.Random(seed)
        for i in range(n): X = x+q.uniform(-r, r); Y = y+q.uniform(-r, r)*1.3; k = max(0, math.sin((t-t0)*2.6+i*2.1))**6*26; c.drawPath(poly([(X, Y-k), (X+k*.18, Y-k*.18), (X+k, Y), (X+k*.18, Y+k*.18), (X, Y+k), (X-k*.18, Y+k*.18), (X-k, Y), (X-k*.18, Y-k*.18)]), P((255,255,236)))
    return f
def coin(c, x, y, r, sp=0.): w = abs(math.cos(sp))*r+3; c.drawOval(skia.Rect.MakeLTRB(x-w, y-r, x+w, y+r), P(GOLD)); c.drawOval(skia.Rect.MakeLTRB(x-w, y-r, x+w, y+r), P(INK, 1, r*.2)); c.drawOval(skia.Rect.MakeLTRB(x-w*.58, y-r*.6, x+w*.58, y+r*.6), P((206,140,36), 1, r*.14))
def coinrain(t0, dur=2.5, n=60, seed=3, v=900):
    def f(c, u, t):
        q = random.Random(seed)
        for i in range(n): x = q.uniform(0, W); d = q.uniform(0, dur); w = u-d; (coin(c, x, -60+q.uniform(.7, 1.3)*v*w+500*w*w, q.uniform(18, 40), t*9+i) if w > 0 else None)
    f.cut = True; return f
def sandwich(c, x, y, s=1., gold=0., bite=False):
    c.save(); c.translate(x, y); c.scale(s, s); F = lambda q: mixc(q, GOLD, gold)
    rr(c, -92, 14, 184, 40, 18, F((226,170,98)), 8); rr(c, -98, -6, 196, 24, 12, F((104,186,84)), 6); rr(c, -94, -26, 188, 24, 10, F((232,92,72)), 6); p = skia.Path(); p.moveTo(-96, -24); p.cubicTo(-96, -96, 96, -96, 96, -24); p.close(); ink(c, p, F((234,180,106)), 8); c.restore()
# ── key ──
def key(c, x, y, s=1., rot=0., t=0., letter='B', gl=1.):
    c.save(); c.translate(x, y); (glow(c, 0, 0, 340*s, (255,220,120), .75*gl*(.85+.15*math.sin(t*4))) if gl else None); c.rotate(rot); c.scale(s, s); p = skia.Path(); p.addCircle(-86, 0, 62); p.addRoundRect(skia.Rect.MakeLTRB(-40, -15, 140, 15), 8, 8); p.addRect(skia.Rect.MakeLTRB(84, 8, 106, 54)); p.addRect(skia.Rect.MakeLTRB(118, 8, 140, 44)); p = skia.Simplify(p); ink(c, p, GOLD, 10); c.drawCircle(-86, 0, 38, P((255,236,170))); c.drawCircle(-86, 0, 38, P(INK, 1, 6)); text(c, letter, -86, 20, 58, (120,70,20)); c.drawLine(-20, -5, 120, -5, P((255,250,210), .9, 6)); c.restore()
def rays(c, x, y, t, r=900, n=14, cc=(255,232,150), a=.30):
    for i in range(n): q = i/n*math.tau+t*.35; c.drawPath(poly([(x, y), (x+math.cos(q-.09)*r, y+math.sin(q-.09)*r), (x+math.cos(q+.09)*r, y+math.sin(q+.09)*r)]), P(cc, a))
def cereal(c, x, y, s=1., rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); rr(c, -120, -340, 240, 340, 10, (246,120,50), 9); p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-84, -150, 84, -40)); ink(c, p, (120,200,250), 7); [(c.drawCircle(-52+i*26, -120+((i*17) % 30), 15, P((250,214,120), 1, 9)), c.drawCircle(-52+i*26, -120+((i*17) % 30), 21, P(INK, 1, 3))) for i in range(5)]; text(c, 'LOOPY', 0, -262, 70, (255,240,90), 1, 14, (150,30,30)); text(c, 'O\'S', 0, -196, 70, (255,240,90), 1, 14, (150,30,30)); c.save(); c.translate(66, -330); c.rotate(14); c.drawCircle(0, 0, 58, P((230,40,60))); c.drawCircle(0, 0, 58, P(INK, 1, 7)); text(c, 'FREE', 0, -4, 38); text(c, 'PRIZE', 0, 28, 34); c.restore(); c.restore()
def cart(c, x, y, s=1., t=0., flip=False):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s); c.rotate(1.5*math.sin(t*30)); L = P((196,204,218), 1, 9); K = P(INK, 1, 17); pts = [(-210, -330), (220, -300), (170, -110), (-150, -110)]
    for q in (K, L):
        c.drawPath(poly(pts), q); [c.drawLine(lerp(-210, 220, i/7), lerp(-330, -300, i/7), lerp(-150, 170, i/7), -110, q) for i in range(1, 7)]; [c.drawLine(lerp(-210, -150, j/3), lerp(-330, -110, j/3), lerp(220, 170, j/3), lerp(-300, -110, j/3), q) for j in (1, 2)]; c.drawLine(-210, -330, -290, -390, q); c.drawLine(-150, -110, -170, -40, q); c.drawLine(-170, -40, 170, -40, q)
    [(c.drawCircle(q, -22, 24, P((60,62,74))), c.drawCircle(q, -22, 24, P(INK, 1, 8)), c.drawCircle(q, -22, 7, P((200,204,214)))) for q in (-140, 140)]; c.restore()
# ── pigeon ──
def pigeon(c, x, y, s=1., t=0., fly=0., flip=False, back=False):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s); b = (150,158,182)
    if fly > .5: c.translate(0, 16*math.sin(t*26))
    else: [c.drawLine(q, -6, q, 26, P((240,120,90), 1, 7)) for q in (-10, 14)]
    ink(c, poly([(-60, -40), (-132, -14), (-120, -48)]), (96,104,130), 6); p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-78, -82, 58, 6)); ink(c, p, b, 7); nd = 7*max(0, math.sin(t*7))*(fly < .5); p = skia.Path(); p.addCircle(58+nd, -98, 34); c.drawLine(38, -60, 54+nd, -90, P(INK, 1, 46)); c.drawLine(38, -58, 54+nd, -90, P((96,170,150), 1, 32)); ink(c, p, b, 7); ink(c, poly([(86+nd, -106), (124+nd, -92), (86+nd, -82)]), (250,170,70), 5); c.drawCircle(68+nd, -104, 13, P((255,140,50))); c.drawCircle(68+nd, -104, 13, P(INK, 1, 4)); c.drawCircle(70+nd, -104, 5, P(INK))
    a = math.sin(t*26)*fly; w = [(-30, -52), (-78, -52-150*a if fly > .5 else -20), (10, -40-90*a if fly > .5 else -14), (26, -56)]; ink(c, poly(w), (112,120,146), 7); c.restore()
# ── twins' fight cloud ──
def brawl(x, y, t0, dur, s=1.):
    def f(c, t):
        u = t-t0
        if not 0 <= u < dur: return
        k = min(1, u/.15)*min(1, (dur-u)/.12); r = random.Random(5)
        for lay in (1, 0):
            for i in range(16): a = i/16*math.tau+t*3.2*(1 if i % 2 else -1); R = (170+46*math.sin(t*11+i*2))*s*k; c.drawCircle(x+math.cos(a)*R*1.35, y+math.sin(a)*R, (100+18*math.sin(t*17+i))*s*k+lay*7, P(INK if lay else (232,226,216)))
        c.drawOval(skia.Rect.MakeLTRB(x-215*s*k, y-160*s*k, x+215*s*k, y+160*s*k), P((232,226,216)))
        for i in range(7): a = i*.9+int(t*9)*1.7; R = 330*s*k; X, Y = x+math.cos(a)*R*1.25, y+math.sin(a)*R; c.drawLine(x+math.cos(a)*200*s*k, y+math.sin(a)*150*s*k, X, Y, P(INK, 1, 17*s)); c.drawCircle(X, Y, 25*s*k, P(INK))
        for i in range(4): a = t*7+i*1.6; X, Y = x+math.cos(a)*400*s*k, y+math.sin(a*1.3)*300*s*k; rig._star(c, X, Y, 42*s*k, INK); rig._star(c, X, Y, 32*s*k, ((255,214,60),(255,110,90),(120,210,255),(255,160,220))[i])
    return f
# ── footage ──
def footage(date='OCT 12 1976', cam_='CAM 04', sepia=(255,232,196), live=False):
    def f(c, u, t):
        q = skia.Paint(Color=skia.Color(128,128,128)); q.setBlendMode(skia.BlendMode.kSaturation); R = skia.Rect.MakeWH(W, H)
        if not live: c.drawRect(R, q)
        q = skia.Paint(Color=skia.Color(*(sepia if not live else (186,255,214)))); q.setBlendMode(skia.BlendMode.kMultiply); c.drawRect(R, q); fl = .05+.05*math.sin(t*31)+.04*math.sin(t*77); c.drawRect(R, P((255,255,255), max(0, fl)))
        [c.drawLine(0, y, W, y, P((0,0,0), .16, 3)) for y in range(0, H, 9)]; yy = (t*420) % (H+500)-250; b = P((255,255,255), .10); c.drawRect(skia.Rect.MakeXYWH(0, yy, W, 130), b); r = random.Random(int(t*15)); [c.drawLine(x, r.uniform(0, H), x+r.uniform(-4, 4), r.uniform(0, H), P((255,255,255), .22, 2)) for x in [r.uniform(0, W) for _ in range(2)]]; [c.drawCircle(r.uniform(0, W), r.uniform(0, H), r.uniform(2, 7), P((10,10,10), .6)) for _ in range(5)]
        d = date(t) if callable(date) else date; f_ = font(74); c.drawString(d, 70, 250, f_, P((0,0,0), .8, 12)); c.drawString(d, 70, 250, f_, P((255,255,255))); text(c, cam_, 900, 246, 52, (255,255,255), 1, 10)
        if (t % 1) < .6: c.drawCircle(96, 330, 20, P((255,50,40))); c.drawString('LIVE' if live else 'REC', 130, 348, font(54), P((0,0,0), .8, 10)); c.drawString('LIVE' if live else 'REC', 130, 348, font(54), P((255,255,255)))
        p = skia.Path(); p.addRect(R.makeOutset(20, 20)); p.addRoundRect(R.makeInset(22, 22), 90, 90); p.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(p, P((6,6,8)))
    f.cut = True; return f
def static(dur=.3, a=.9):
    def f(c, u, t):
        r = np.random.default_rng(int(t*30)); n = (r.integers(20, 235, (120, 68), np.uint8)); im = skia.Image.fromarray(np.ascontiguousarray(np.dstack([n, n, n, np.full_like(n, 255)])), colorType=skia.kBGRA_8888_ColorType); q = skia.Paint(); q.setAlphaf(a*(1-u/dur)**.4 if u < dur else 0); c.drawImageRect(im, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kNearest), q)
    return f
def crt(c, x, y, w, h, fn, t, on=1., tint=(150,255,220)):
    rr(c, x-22, y-22, w+44, h+58, 26, (58,62,74), 8); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 22, 22); c.save(); c.clipRRect(r, True); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((10,16,20))); fn(c, t); q = skia.Paint(Color=skia.Color(128,128,128)); q.setBlendMode(skia.BlendMode.kSaturation); q.setAlphaf(.75); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), q); q = skia.Paint(Color=skia.Color(*tint)); q.setBlendMode(skia.BlendMode.kMultiply); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), q); [c.drawLine(x, yy, x+w, yy, P((0,0,0), .2, 2)) for yy in range(int(y), int(y+h), 7)]; c.drawRect(skia.Rect.MakeXYWH(x, y+((t*160) % (h+80))-60, w, 46), P((255,255,255), .10)); c.restore(); c.drawRRect(r, P(INK, 1, 8)); c.drawCircle(x+w-8, y+h+18, 7, P((90,255,120) if (t % 1) < .7 else (40,90,50)))
def mini(c, who, x, y, s, t, *over, **k):
    '''small figure drawn straight into a prop (monitors, doorways)'''
    st = rig.state(*over, x=x, y=y, s=s, **{**dict(light=.95, rim=0.), **k}); st['tilt'] += 2*math.sin(t*1.3+x); [st.__setitem__(n, st[n]+3*math.sin(t*1.9+x+i)) for i, n in enumerate(('la2', 'ra2'))]; rig.draw(c, dict(rig.CAST[who], **k.get('spec', {})), st, t)
def sub(shot, x, y, w, h, z=1.):
    '''another staged shot played inside a rectangle'''
    def f(c, t): sf, arr = paint_shot(shot, t); im = sf.makeImageSnapshot(); k = max(w/W, h/H)*z; c.drawImageRect(im, skia.Rect.MakeXYWH(x+w/2-W*k/2, y+h/2-H*k/2, W*k, H*k), skia.SamplingOptions(skia.FilterMode.kLinear)); f._keep = arr
    return f
def sign(c, x, y, txt, s=1., rot=0.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); L = txt.split('\n'); f = font(62); w = max(f.measureText(q) for q in L)+60; h = 72*len(L)+46; rr(c, -w/2, -h/2, w, h, 8, (226,196,150), 8); [text(c, q, 0, -h/2+76+72*i, 62, (40,26,22)) for i, q in enumerate(L)]; c.restore()
# ── giants ──
def bighand(c, x, y, s, rot=0., f=INK, pinch=False):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); q = lambda *a: c.drawLine(*a[:4], P(f, 1, a[4])); q(0, -900, 0, -60, 120); c.drawCircle(0, 0, 112, P(f)); 
    if pinch: q(-60, 40, -44, 210, 62); q(60, 40, 26, 214, 62); q(-10, 60, 6, 190, 60)
    else: [q(dx*.5, 40, dx, 220-abs(dx)*.4, 58) for dx in (-96, -34, 34, 96)]; q(80, -10, 170, 90, 58)
    c.restore()
def ripple(x, y, t0, n=3, s=1.):
    def f(c, t):
        for i in range(n):
            u = (t-t0-i*.14)/.8
            if 0 < u < 1: r = 60+420*s*EASE['out'](u); c.drawOval(skia.Rect.MakeLTRB(x-r, y-r*.22, x+r, y+r*.22), P((255,255,255), .7*(1-u), 10*(1-u)+2))
    return f
def quake(e, s, at=0., amp=26, gain=2): e.sfx('stomp', at=at, gain=gain); s.shake(amp, at=at, dur=.7); [a.do(at=at, dur=.12, oy=-46, ease='out') and a.do(at=at+.12, dur=.18, oy=0, ease='in') for a in s.actors if a.tr.base['s'] < 1.6]
def button_glow(c, x, y, r, t, a=1.): glow(c, x, y, r, (255,150,60), a*(.6+.4*math.sin(t*6)))
def darkroom(a=.35, cc=(10,6,30)): return lambda c, u, t: c.drawRect(skia.Rect.MakeWH(W, H), P(cc, a))
def flicker(seed=0, a=.5):
    def f(c, u, t): r = random.Random(int(t*18)+seed); (c.drawRect(skia.Rect.MakeWH(W, H), P((4,6,10), a*r.uniform(.4, 1))) if r.random() < .16 else None)
    return f
def start(n, title, bed='room', g=-30): e = Episode(n, title); e.L = Lift(e); (e.bed(bed, g) if bed else None); opener(e, title); return e
def trio(s, xs=(270, 540, 810), y=G, z=0., sc=1., faces=('smug', 'worried', 'neutral'), poses=('idle',)*3, yaw=(1, 0, -1), who=('jay', 'ben', 'zoe'), **k): return [s.add(w, p, f, x=x, y=y, s=sc, yaw=q*.85, z=z+.01*i, **k) for i, (w, x, f, p, q) in enumerate(zip(who, xs, faces, poses, yaw))]
def ledshot(e, line, z=2.2, gap=.1, **k): s = ride(e, cam(z, 540, 640)); s.move(dur=1.6, z=z*1.06); e.L.say(line, gap=gap, **k); return s
def shamble(a, dx, dur, at=0.): a.walk(at=at, dur=dur, side=True, speed=.55); a.do(at=at, dur=dur, x=a.tr.at(a.ep.t+at)['x']+dx, ease='lin'); a.pulse('tilt', 9, at=at, dur=dur*1.5, freq=.7); return a
def horde(s, n=6, y=G, seed=1, xs=None, sc=(.7, 1.0), face='deadpan', toward=None, pose=True, z0=0.):
    q = random.Random(seed); A = []; W_ = ('zombie', 'zombie2', 'zombie3', 'zombie4')
    for i in range(n):
        x = xs[i] if xs else 60+960*((i*.618+.1) % 1); d = 1 if x < (540 if toward is None else toward) else -1; k = sc[0]+(sc[1]-sc[0])*(i/max(1, n-1)); a = s.add(W_[(i+seed) % 4], ('reachR' if d > 0 else 'reachL') if pose else 'idle', face, x=x, y=y+q.uniform(-20, 40)*k, s=k, yaw=d, z=z0+.02*i, lid=q.uniform(.25, .6), tilt=q.uniform(-14, 14), mo=.25, smile=-.3); a.pulse('tilt', 8, dur=8, freq=.5+.1*(i % 3)); A.append(a)
    return A
def pop_text(e, txt, x, y, sz=150, cc=(255,214,60), rot=-6, dur=.7, at=0.): e.overlay(pr.impact(txt, x, y, sz, cc, rot, dur), t0=e.t+at)
def sneaker(c, x, y, s, f=(226,70,70)):
    c.save(); c.translate(x, y); c.scale(s, s); p = skia.Path(); p.moveTo(-260, -60); p.lineTo(-270, -330); p.quadTo(-120, -380, -40, -330); p.cubicTo(10, -220, 120, -200, 240, -170); p.quadTo(330, -140, 320, -60); p.close(); ink(c, p, f, 14); rr(c, -290, -80, 630, 80, 34, (246,244,238), 14); t_ = skia.Path(); t_.addOval(skia.Rect.MakeLTRB(190, -178, 330, -70)); c.save(); c.clipPath(p, True); ink(c, t_, (246,244,238), 10); c.restore(); [(c.drawLine(-70+i*52, -330+i*46, 0+i*52, -350+i*50, P(INK, 1, 24)), c.drawLine(-70+i*52, -330+i*46, 0+i*52, -350+i*50, P((250,250,250), 1, 12))) for i in range(4)]; rig._star(c, -180, -200, 60, INK); rig._star(c, -180, -200, 46, (255,214,70)); c.restore()
def sock(c, x, y, s, t=0.):
    c.save(); c.translate(x, y); c.scale(s, s); p = skia.Path(); p.moveTo(-230, -600); p.quadTo(-110, -570, 10, -600); p.cubicTo(30, -470, 0, -380, 30, -300); p.cubicTo(80, -210, 260, -240, 330, -170); p.cubicTo(400, -90, 370, 0, 270, 0); p.lineTo(-120, 0); p.cubicTo(-250, 0, -270, -120, -245, -240); p.cubicTo(-225, -360, -250, -480, -230, -600); p.close(); ink(c, p, (240,240,236), 14); c.save(); c.clipPath(p, True); [c.drawLine(-400, q, 400, q-10, P(cc, 1, 50)) for q, cc in ((-480, (230,80,80)), (-390, (70,130,220)))]; [(c.drawCircle(a, b, r, P((230,80,80))), c.drawCircle(a, b, r, P(INK, 1, 9))) for a, b, r in ((370, -70, 130), (-240, -40, 130))]; [c.drawLine(-230+i*34, -600, -232+i*34, -530, P(INK, .5, 7)) for i in range(1, 7)]; c.restore(); c.drawPath(p, P(INK, 1, 14)); c.restore(); [c.drawPath((lambda q: (q.moveTo(x-120*s+i*120*s, y-680*s), q.cubicTo(x-160*s+i*120*s+20*math.sin(t*3+i), y-740*s, x-80*s+i*120*s, y-790*s, x-120*s+i*120*s+14*math.sin(t*3+i), y-860*s), q)[-1])(skia.Path()), P((130,190,80), .8, 13*s)) for i in range(3)]
def pizza(c, x, y, s=1., n=8, table=None):
    c.save(); c.translate(x, y); c.scale(s, s*.42); c.drawCircle(0, 0, 190, P((235,235,240))); c.drawCircle(0, 0, 190, P(INK, 1, 9))
    for i in range(n): c.drawArc(skia.Rect.MakeLTRB(-160, -160, 160, 160), i*45, 45, True, P((250,196,84))); c.drawArc(skia.Rect.MakeLTRB(-160, -160, 160, 160), i*45, 45, True, P(INK, 1, 7)); a = D(i*45+22); c.drawCircle(math.cos(a)*100, math.sin(a)*100, 24, P((214,60,48)))
    c.restore()
D = math.radians
def slice_(c, x, y, s=1., rot=0.): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ink(c, poly([(-52, -40), (52, -40), (0, 76)]), (250,196,84), 7); rr(c, -62, -62, 124, 30, 14, (214,146,72), 7); [c.drawCircle(a, b, 14, P((214,60,48))) for a, b in ((-18, -14), (18, -8), (0, 24))]; c.restore()

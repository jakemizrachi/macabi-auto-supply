"""Vector props and effects in the same ink style as the cast."""
import math, random, skia, numpy as np
import rig
from rig import P, INK, lerp, D, col
from stage import W, H, font, glow, EASE
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; (p.close() if close else None); return p
def ink(c, p, f, w=7, a=1.): c.drawPath(p, P(f, a)); c.drawPath(p, P(INK, a, w))
def rr(c, x, y, w, h, r, f, lw=7): q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r); c.drawRRect(q, P(f)); (c.drawRRect(q, P(INK, 1, lw)) if lw else None)
def text(c, s, x, y, sz, cc=(255,255,255), a=1., stroke=None, sc=(0,0,0)):
    f = font(sz); w = f.measureText(s)
    if stroke: c.drawString(s, x-w/2, y, f, P(sc, a, stroke))
    c.drawString(s, x-w/2, y, f, P(cc, a)); return w
def bez(p0, p1, p2, u): return tuple((1-u)**2*a+2*u*(1-u)*b+u*u*d for a, b, d in zip(p0, p1, p2))
# ── traffic ──
def car(c, x, y, s, f=(150,50,54), night=True, front=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-150, -18, 300, 40), P((0,0,0), .45)); [rr(c, q, -52, 46, 52, 10, (18,18,22), 5) for q in (-128, 82)]
    ink(c, poly([(-92,-128), (-66,-196), (66,-196), (92,-128)]), (52,66,92), 7); rr(c, -142, -134, 284, 100, 26, f, 8); rr(c, -60, -92, 120, 26, 8, (24,24,30), 5)
    for q in (-102, 102):
        c.drawCircle(q, -92, 21, P((255,244,200) if front else (255,70,60))); c.drawCircle(q, -92, 21, P(INK, 1, 6))
        if night: glow(c, q, -92, 150, (255,232,170) if front else (255,50,40), .75)
    c.restore()
def traffic(c, t, a, b, s0, s1, period=6., off=0., colors=((150,50,54),(52,96,150),(196,168,60),(90,94,104)), night=True, away=False):
    k = (t+off)/period; i = math.floor(k); u = k-i
    if u > .8: return
    u /= .8; v = (1-u) if away else u; e = v**2.2; car(c, lerp(a[0], b[0], e), lerp(a[1], b[1], e), lerp(s0, s1, e), colors[i % len(colors)], night, not away)
def patch(c, plate, pts):       # re-lay a piece of the painting over something (posts in front of cars)
    if not hasattr(plate, '_ski'): plate._ski = skia.Image.fromarray(np.ascontiguousarray(plate.img), colorType=skia.kBGRA_8888_ColorType) if plate.img.shape[2] == 4 else skia.Image.fromarray(np.ascontiguousarray(np.dstack([plate.img, np.full(plate.img.shape[:2], 255, np.uint8)])), colorType=skia.kBGRA_8888_ColorType)
    c.save(); c.clipPath(poly(pts), True); c.drawImageRect(plate._ski, skia.Rect.MakeWH(plate.img.shape[1]/plate.k, plate.img.shape[0]/plate.k), skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
def stars(c, t, n=26, seed=1, y0=0, y1=700, x0=0, x1=W):
    r = random.Random(seed)
    for i in range(n):
        x, y, s, p = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1.4, 3.6), r.uniform(0, 7); a = .35+.65*max(0, math.sin(t*(1+p*.25)+p))**2; c.drawCircle(x, y, s, P((255,255,240), a))
        if s > 3: k = s*4*a; q = P((255,255,240), a*.7, 1.6); c.drawLine(x-k, y, x+k, y, q); c.drawLine(x, y-k, x, y+k, q)
def shooting(c, t, t0, x=200, y=200):
    u = (t-t0)/.8
    if 0 < u < 1: X, Y = x+u*620, y+u*210; sh = skia.GradientShader.MakeLinear([skia.Point(X-190, Y-64), skia.Point(X, Y)], [skia.Color(255,255,255,0), skia.Color(255,255,255,int(230*(1-u)))]); q = skia.Paint(AntiAlias=True, Shader=sh, StrokeWidth=5, Style=skia.Paint.kStroke_Style); c.drawLine(X-190, Y-64, X, Y, q)
def motes(c, t, n=22, seed=3, cc=(255,226,160), y0=500, y1=1700, a=.5, up=14):
    r = random.Random(seed)
    for i in range(n): x = r.uniform(0, W)+30*math.sin(t*.5+i); y = y0+((r.uniform(0, 1)*(y1-y0)-t*up*(1+r.random())) % (y1-y0)); c.drawCircle(x, y, r.uniform(1.5, 4), P(cc, a*(.4+.6*math.sin(t*1.3+i*2)**2)))
def drift_clouds(c, t, y, n=4, s=1., a=.5, cc=(180,196,236), seed=5, sp=14):
    r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(0, W+700)+t*sp*(1+r.random())) % (W+700)-350; yy = y+r.uniform(-120, 120); p = P(cc, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16*s))
        for j in range(6): c.drawOval(skia.Rect.MakeXYWH(x+(j-3)*70*s, yy-r.uniform(20, 70)*s, 190*s, 90*s), p)
def cloud(c, x, y, s, f=(236,240,252), sh=(176,190,226), a=1.):
    c.save(); c.translate(x, y); c.scale(s, s); p = skia.Path(); [p.addCircle(q, w, r) for q, w, r in ((-120,0,60), (-50,-46,82), (50,-60,92), (130,-10,66), (0,10,80))]; p.addRect(skia.Rect.MakeLTRB(-125, 0, 135, 58)); p = skia.Simplify(p); c.drawPath(p, P(sh, a)); c.save(); c.clipPath(p, True); c.translate(-10, -22); c.drawPath(p, P(f, a)); c.restore(); c.drawPath(p, P((40,50,90), a*.9, 5)); c.restore()
# ── effects ──
def burst(x, y, t0, n=16, r=300, cc=(255,236,150), seed=2, dur=.45):
    def f(c, t):
        u = (t-t0)/dur
        if not 0 <= u < 1: return
        q = random.Random(seed)
        for i in range(n): a = i/n*math.tau+q.uniform(-.1, .1); R = r*q.uniform(.7, 1.15); r0 = R*(.35+.65*u); r1 = R*(.35+.65*min(1, u*1.7+.25)); c.drawLine(x+math.cos(a)*r0, y+math.sin(a)*r0, x+math.cos(a)*r1, y+math.sin(a)*r1, P(cc, 1-u, 11*(1-u)+2))
    return f
def sparks(x, y, t0, n=26, cc=((255,240,170),(255,200,90),(255,255,255)), seed=4, v=620, g=1500, dur=1.1, size=7):
    def f(c, t):
        u = t-t0
        if not 0 <= u < dur: return
        q = random.Random(seed)
        for i in range(n): a = q.uniform(0, math.tau); s = q.uniform(.25, 1)*v; X = x+math.cos(a)*s*u; Y = y+math.sin(a)*s*u-240*u+g*u*u/2; c.drawLine(X, Y, X-math.cos(a)*16, Y-math.sin(a)*16-g*u*.012, P(cc[i % len(cc)], 1-u/dur, size*(1-u/dur)+1))
    return f
def shards(x, y, t0, n=18, seed=6, cc=(190,226,255), v=520, dur=1.3, size=26, floor=1e9):
    def f(c, t):
        u = t-t0
        if not 0 <= u < dur: return
        q = random.Random(seed)
        for i in range(n):
            a = q.uniform(0, math.tau); s = q.uniform(.3, 1)*v; X = x+math.cos(a)*s*u; Y = min(floor-q.uniform(0, 14), y+math.sin(a)*s*u-200*u+900*u*u); z = size*q.uniform(.5, 1.2); rt = q.uniform(-9, 9)*u
            pts = [(X+math.cos(rt+k*2.1+q.uniform(-.4, .4))*z, Y+math.sin(rt+k*2.1)*z*.8) for k in range(3)]; ink(c, poly(pts), cc, 3, max(0, 1-u/dur) if u > dur*.6 else 1)
    return f
def dust(x, y, t0, n=12, s=1., cc=(206,196,180), dur=.8, seed=7, spread=1.):
    def f(c, t):
        u = (t-t0)/dur
        if not 0 <= u < 1: return
        q = random.Random(seed)
        for i in range(n):
            d = (-1 if i % 2 else 1)*q.uniform(.3, 1)*260*s*EASE['out'](u)*spread; r = q.uniform(24, 56)*s*(.5+u); X, Y = x+d, y-q.uniform(0, 60)*s*u*1.6; c.drawCircle(X, Y, r, P(cc, .75*(1-u))); c.drawCircle(X, Y, r, P(INK, .5*(1-u), 4*s))
    return f
def poof(x, y, t0, s=1., cc=(240,240,250), dur=.65, seed=8, n=14):
    def f(c, t):
        u = (t-t0)/dur
        if not 0 <= u < 1: return
        q = random.Random(seed)
        for i in range(n): a = i/n*math.tau; R = 170*s*EASE['out'](u)*q.uniform(.6, 1.1); r = 74*s*(1-u*.75)*q.uniform(.7, 1.1); c.drawCircle(x+math.cos(a)*R, y+math.sin(a)*R, r, P(cc, 1-u**2)); c.drawArc(skia.Rect.MakeXYWH(x+math.cos(a)*R-r, y+math.sin(a)*R-r, 2*r, 2*r), math.degrees(a)-80, 160, False, P(INK, 1-u**2, 5*s))
        if u < .25: c.drawCircle(x, y, 150*s*(1-u), P((255,255,255), 1-u*4))
    return f
def speedlines(t0, dur, up=True, n=26, cc=(230,238,255), seed=9, a=.55):
    def f(c, u, t):
        q = random.Random(seed); e = min(1, u/.08)*min(1, max(0, (dur-u)/.12))
        for i in range(n): x = q.uniform(0, W); L = q.uniform(160, 620); y = ((q.random()+u*q.uniform(2.6, 4.6)*(1 if up else -1)) % 1.4-.2)*H; c.drawLine(x, y, x, y+L, P(cc, a*e*q.uniform(.3, 1)*(.25+.75*abs(x/W-.5)*2), q.uniform(2, 7)))
    return f
def focuslines(cx, cy, r0=430, n=70, cc=(10,10,16), a=.85, seed=10):
    def f(c, u, t):
        q = random.Random(seed+int(t*12)); e = min(1, u/.1)
        for i in range(n): an = q.uniform(0, math.tau); r = r0*q.uniform(1, 1.35); w = q.uniform(.004, .017); c.drawPath(poly([(cx+math.cos(an)*r, cy+math.sin(an)*r), (cx+math.cos(an-w)*2200, cy+math.sin(an-w)*2200), (cx+math.cos(an+w)*2200, cy+math.sin(an+w)*2200)]), P(cc, a*e))
    return f
def flash(dur=.18, cc=(255,255,255), a=.9): return lambda c, u, t: c.drawRect(skia.Rect.MakeWH(W, H), P(cc, max(0, a*(1-u/dur))))
def iris(cx, cy, dur=.5):
    def f(c, u, t): r = 1500*(1-EASE['io'](min(1, u/dur))); p = skia.Path(); p.addRect(skia.Rect.MakeWH(W, H)); p.addCircle(cx, cy, max(0, r)); p.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(p, P((0,0,0)))
    return f
def impact(txt, x, y, sz=150, cc=(255,214,60), rot=-7, dur=.75, sc=(16,12,20)):
    """BOING! lettering"""
    def f(c, u, t):
        if u > dur: return
        s = EASE['back'](min(1, u/.14))*(1+.03*math.sin(u*40)*max(0, 1-u*3)); a = 1-max(0, (u-dur+.18)/.18); c.translate(x, y); c.rotate(rot); c.scale(s, s); f_ = font(sz); w = f_.measureText(txt)
        c.drawString(txt, -w/2+7, 9, f_, P(sc, a, sz*.20)); c.drawString(txt, -w/2, 0, f_, P(sc, a, sz*.17)); c.drawString(txt, -w/2, 0, f_, P((255,255,255), a, sz*.055)); c.drawString(txt, -w/2, 0, f_, P(cc, a))
    f.cut = True; return f
def feet(v): v *= 12; f = int(v/12+1e-6); i = int(round(v-12*f)); (f, i) = (f+1, 0) if i == 12 else (f, i); return f"{f:,}'{i}\""
def meter(keys, label='HEIGHT', fmt=feet, y=235, cc=(255,214,60)):
    """The honest height counter: keys=[(t, value)…]; spins up exponentially between keys."""
    def f(c, u, t):
        v = keys[0][1]; hot = 0
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t >= t0: q = min(1, (t-t0)/max(.01, t1-t0)); e = EASE['out'](q); v = math.exp(lerp(math.log(a), math.log(b), e)); hot = max(hot, 1-q) if q < 1 else hot
        s = fmt(v); f1, f2 = font(34), font(74); w = max(f2.measureText(s), f1.measureText(label))+72; e = EASE['back'](min(1, u/.25)); c.translate(W/2, y); k = e*(1+.07*hot*abs(math.sin(t*34))); c.scale(k, k); c.rotate(hot*1.6*math.sin(t*60))
        q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2, -74, w, 142), 30, 30); c.drawRRect(q, P((0,0,0), .86)); c.drawRRect(q, P(cc if hot > .02 else (255,255,255), .95, 5)); c.drawString(label, -f1.measureText(label)/2, -32, f1, P((200,204,216))); c.drawString(s, -f2.measureText(s)/2, 42, f2, P(cc if hot > .02 else (255,255,255)))
    return f
def title(txt, ep, dur=2.2):
    """small series bug + title card pill, first seconds only"""
    def f(c, u, t):
        e = EASE['back'](min(1, u/.3))*(1-EASE['in'](max(0, min(1, (u-dur+.25)/.25)))); c.translate(W/2, 250); c.scale(e, e); f1, f2 = font(36), font(62); ws = txt.split(); ln = []; 
        if f2.measureText(txt) < 820: ln = [txt]
        else: k = min(range(1, len(ws)), key=lambda k: max(f2.measureText(' '.join(ws[:k])), f2.measureText(' '.join(ws[k:])))); ln = [' '.join(ws[:k]), ' '.join(ws[k:])]
        hh = 74*len(ln)+80; wd = max([f2.measureText(s) for s in ln]+[f1.measureText('THE ELEVATOR  •  EPISODE 10') if ep > 200 else 0])+84; rr(c, -wd/2, -58, wd, hh, 34, (251,80,46), 0); rr(c, -wd/2, -58, wd, hh, 34, (251,80,46), 7); s = f"EPISODE {ep}" if ep < 200 else f"THE ELEVATOR  •  EPISODE {ep % 100}"; c.drawString(s, -f1.measureText(s)/2, -10, f1, P((255,226,200))); [c.drawString(q, -f2.measureText(q)/2, 58+74*i, f2, P((255,255,255))) for i, q in enumerate(ln)]
    return f
# ── set pieces ──
def tinyface(c, x, y, r, t, i=0, mood='shock', skin=(246,242,234)):
    c.drawCircle(x, y, r, P(skin)); c.drawCircle(x, y, r, P(INK, 1, r*.14)); 
    for s in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(x+s*r*.36-r*.27, y-r*.45, r*.54, r*.66), P((255,255,255))); c.drawOval(skia.Rect.MakeXYWH(x+s*r*.36-r*.27, y-r*.45, r*.54, r*.66), P(INK, 1, r*.08)); c.drawCircle(x+s*r*.36-r*.08, y-r*.1, r*.11, P(INK))
    o = .16+.12*abs(math.sin(t*9+i)); c.drawOval(skia.Rect.MakeXYWH(x-r*.2, y+r*.38, r*.4, r*o*1.6), P((20,10,14))); 
    for k in (-.2, .05): c.drawLine(x+k*r, y-r*.98, x+(k*1.8+.1)*r, y-r*1.35, P(INK, 1, r*.09))
def airplane(c, x, y, s, t, faces=True, night=True, flip=False):
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s); c.rotate(1.2*math.sin(t*2.2))
    ink(c, poly([(-560,-60), (-700,-290), (-610,-290), (-430,-90)]), (214,70,60), 9)
    p = skia.Path(); p.moveTo(-640, -60); p.cubicTo(-560, -120, -300, -128, 330, -124); p.cubicTo(560, -120, 660, -40, 676, 12); p.cubicTo(640, 78, 440, 96, 300, 96); p.cubicTo(-200, 100, -420, 60, -640, -60); p.close(); ink(c, p, (232,236,246), 9)
    c.save(); c.clipPath(p, True); c.drawRect(skia.Rect.MakeLTRB(-700, 38, 700, 120), P((160,172,204))); c.drawRect(skia.Rect.MakeLTRB(-700, 28, 700, 42), P((214,70,60))); c.restore()
    ink(c, poly([(500,-70), (596,-62), (630,-20), (520,-20)]), (120,190,240), 7)
    for i in range(8):
        q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-392+i*108, -88, 86, 96), 34, 34); c.drawRRect(q, P((255,226,140))); c.save(); c.clipRRect(q, True)
        if faces: (c.scale(1, 1), tinyface(c, -349+i*108, -34+5*math.sin(t*7+i*1.9), 40, t, i))
        c.restore(); c.drawRRect(q, P(INK, 1, 7))
    ink(c, poly([(-60,50), (170,50), (-120,250), (-250,250)]), (190,200,226), 9); rr(c, -40, 118, 130, 62, 28, (208,214,232), 8)
    if night:
        b = (t % 1) < .12; c.drawCircle(-655, -285, 12, P((255,60,50))); (glow(c, -655, -285, 170, (255,60,50), .9) if b else None); (glow(c, 660, 20, 260, (255,250,220), .8))
    c.restore()
def helicopter(c, x, y, s, t, flip=False):
    c.save(); c.translate(x, y+10*math.sin(t*2)); c.scale(-s if flip else s, s); c.rotate(5); ink(c, poly([(-60,-20), (-330,-50), (-330,-26), (-40,40)]), (50,70,120), 8); ink(c, poly([(-300,-40), (-370,-110), (-330,-110), (-280,-46)]), (50,70,120), 7)
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(-130, -90, 150, 90)); ink(c, p, (60,84,146), 9); q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(10, -70, 146, 40)); ink(c, q, (150,214,255), 7); c.drawLine(0, -90, 0, -130, P(INK, 1, 12)); k = abs(math.cos(t*40)); c.drawLine(-300*k, -132, 300*k, -132, P(INK, .8, 9)); c.drawLine(-110, 120, 130, 120, P(INK, 1, 10)); [c.drawLine(q, 80, q, 120, P(INK, 1, 8)) for q in (-50, 70)]; tinyface(c, 76, -16, 34, t); c.restore()
def curtain(c, x, y, w, h, op, cc=(196,72,82), left=True):
    ww = w*lerp(1., .20, op); x0 = x if left else x+w-ww; n = 6; p = skia.Path(); p.moveTo(x0, y); p.lineTo(x0+ww, y)
    p.cubicTo(x0+ww+(14 if left else 0), y+h*.4, x0+ww-(18 if left else 0), y+h*.7, x0+ww, y+h); p.lineTo(x0, y+h); p.close(); ink(c, p, cc, 6); c.save(); c.clipPath(p, True); [c.drawLine(x0+ww*i/n, y, x0+ww*i/n+4, y+h, P((90,20,34), .55, 7)) for i in range(1, n)]; c.restore()
def splash(x, y, t0, seed=11, cc=(92,54,32), n=14):
    def f(c, t):
        u = t-t0
        if not 0 <= u < 1: return
        q = random.Random(seed)
        for i in range(n): a = q.uniform(-2.9, -.2); s = q.uniform(150, 430); X = x+math.cos(a)*s*u; Y = y+math.sin(a)*s*u+800*u*u; c.drawOval(skia.Rect.MakeXYWH(X-9, Y-13, 18, 26), P(cc, 1-u*.6))
    return f
def fallmug(x, y, t0, R=90, floor=1e9, vx=60, spin=300):
    def f(c, t):
        u = t-t0
        if u < 0: return
        X, Y = x+vx*u, y-120*u+1300*u*u
        if Y > floor: return
        c.translate(X, Y); c.rotate(spin*u); rig.draw_mug(c, 0, 0, R, False)
    return f

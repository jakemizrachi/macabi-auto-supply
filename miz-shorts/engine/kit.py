"""Shared direction helpers for the season."""
import math, random, skia
from stage import Episode, Shot, W, H, EASE, glow, font, SET
import props as pr, rig
from rig import P, INK, lerp, col
from props import ink, poly, rr, text
def pip(e, bg, cam=None): return Shot(e, bg, e.t, cam, None)
def black(e, s, hit=('bonk','boom'), end=.35):
    """hard comedic cut to black on a hit"""
    for h in hit: e.sfx(h, gain=-1)
    e.over.append((e.t, 1e9, lambda c, u, t: c.clear(skia.Color(0,0,0)))); s.t1 = e.t; e.beds = [[a, n, g, (min(d, e.t-a) if d else e.t-a)] for a, n, g, d in e.beds]; e.hush(); e.t += end; return e.fin()
def opener(e, title): e.overlay(pr.title(title, e.n), t0=0., dur=2.3)
def cam(z=1.05, x=540, y=960): return dict(z=z, x=x, y=y)
def legs(xs, y=1255, w=13, gap=36, top=-3400):
    '''lower halves of very tall bystanders'''
    def f(c, t):
        for i, x in enumerate(xs):
            b = 5*math.sin(t*1.3+i*2)
            for q in (0, gap): c.drawLine(x+q+b, top, x+q, y, P(INK, 1, w)); c.drawOval(skia.Rect.MakeXYWH(x+q-22, y-9, 44, 20), P(INK))
    return f
def at(t0, fn, dur=1e9): return lambda c, t: fn(c, t-t0, t) if 0 <= t-t0 < dur else None
# ── thought bubble ──
def bubble(t0, dur, x, y, w, h, tx, ty, draw, flip=False):
    def f(c, t):
        u = t-t0
        if not 0 <= u < dur: return
        e = EASE['back'](min(1, u/.3))*(1-EASE['in'](max(0, min(1, (u-dur+.2)/.2))))
        for i, k in enumerate((.18, .42, .68)):
            if u > i*.05: r = (10+i*9)*e; X, Y = lerp(tx, x, k), lerp(ty, y+h*.36, k); c.drawCircle(X, Y+3*math.sin(t*3+i), r, P((255,255,255))); c.drawCircle(X, Y+3*math.sin(t*3+i), r, P(INK, 1, 6))
        c.translate(x, y+5*math.sin(t*1.7)); c.scale(e, e); p = skia.Path(); n = 15
        for i in range(n): a = i/n*math.tau; p.addCircle(math.cos(a)*w*.42, math.sin(a)*h*.38, (h*.17)*(1+.12*math.sin(i*2.3+t*1.5)))
        p.addOval(skia.Rect.MakeLTRB(-w*.46, -h*.42, w*.46, h*.42)); p = skia.Simplify(p); q = P((0,0,0), .25); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); c.save(); c.translate(6, 14); c.drawPath(p, q); c.restore(); c.drawPath(p, P((255,255,255))); c.drawPath(p, P(INK, 1, 8)); c.save(); c.clipPath(p, True); draw(c, u, t); c.restore()
    return f
# ── animals: same round-head / thin-limb language as the cast ──
def _legs(c, xs, y, l, t, run, w=13):
    for i, x in enumerate(xs): a = math.sin(t*15+i*1.9)*.75*run; k = x+math.sin(a)*l*.5; ky = y+l*.5; fx = k+math.sin(a*1.4-.35*run)*l*.5; c.drawPath(poly([(x, y), (k, ky), (fx, y+l*(1 if not run else .98-.12*max(0, math.sin(t*15+i*1.9+1))))], False), P(INK, 1, w)); c.drawOval(skia.Rect.MakeXYWH(fx-9, y+l*.97-5, 30, 14), P(INK))
def _eyes(c, x, y, r, t, seed=0, look=.4): 
    for s in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(x+s*r*.95-r*.8, y-r, r*1.6, r*2), P((255,255,255))); c.drawOval(skia.Rect.MakeXYWH(x+s*r*.95-r*.8, y-r, r*1.6, r*2), P(INK, 1, r*.2)); (c.drawCircle(x+s*r*.95+look*r*.4, y+r*.1, r*.36, P(INK)) if (t+seed) % 3 > .12 else c.drawLine(x+s*r*.95-r*.8, y, x+s*r*.95+r*.8, y, P(INK, 1, r*.3)))
def beast(c, x, y, s, t, kind='horse', run=0., flip=False, seed=0, chew=0.):
    """horse / deer standing with hooves on y"""
    c.save(); c.translate(x, y-abs(math.sin(t*15+seed))*26*run*s); c.scale(-s if flip else s, s); f = (156,98,58) if kind == 'horse' else (186,128,76); L = 150
    p = skia.Path(); p.moveTo(-150, -L-90); p.quadTo(-230-20*math.sin(t*5), -L-60, -214+16*math.sin(t*5), -L+(40 if kind == 'horse' else -70)); c.drawPath(p, P(INK, 1, 24 if kind == 'horse' else 14)); _legs(c, (-120, -84, 74, 108), -L-10, L, t+seed, run)
    b = skia.Path(); b.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-160, -L-120, 140, -L+22), 72, 72)); ink(c, b, f, 9); (c.drawOval(skia.Rect.MakeXYWH(-60+i*40, -L-96+(i % 2)*22, 17, 13), P((250,232,196))) for i in range(4))
    if kind == 'deer': [c.drawOval(skia.Rect.MakeXYWH(-110+i*42, -L-98+(i % 2)*24, 18, 14), P((250,232,196))) for i in range(5)]
    n = poly([(66, -L-80), (134, -L-250), (196, -L-226), (138, -L-20)]); ink(c, n, f, 9); hd = -L-268+5*math.sin(t*3+seed)
    if kind == 'horse': ink(c, poly([(60,-L-90), (92,-L-292), (150,-L-320), (118,-L-200), (98,-L-96)]), (60,36,24), 7)
    else:
        for q in (-1, 1): m = skia.Path(); m.moveTo(152+q*20, hd-52); m.quadTo(152+q*70, hd-110, 152+q*62, hd-176); m.moveTo(152+q*52, hd-106); m.lineTo(152+q*100, hd-140); m.moveTo(152+q*62, hd-140); m.lineTo(152+q*26, hd-178); c.drawPath(m, P(INK, 1, 23)); c.drawPath(m, P((222,190,140), 1, 11))
    for q in (-1, 1): ink(c, poly([(150+q*40, hd-44), (150+q*66, hd-92), (150+q*12, hd-62)]), f, 7)
    h = skia.Path(); h.addCircle(156, hd, 66); ink(c, h, f, 9); z = skia.Path(); z.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(138, hd+2, 124, 72+6*math.sin(t*9)*chew), 34, 34)); ink(c, z, mixc(f, (255,236,206), .55), 9); [c.drawOval(skia.Rect.MakeXYWH(214+q*24, hd+20, 11, 15), P(INK)) for q in (0, 1)]; c.drawLine(180, hd+56, 236, hd+52, P(INK, 1, 6)); _eyes(c, 158, hd-20, 21, t, seed); c.restore()
def mixc(a, b, t): return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))
def critter(c, x, y, s, t, kind='cat', rot=0, f=None, seed=0, stand=False):
    f = f or ((240,160,70), (120,120,132), (250,244,232), (60,56,66))[seed % 4] if kind == 'cat' else (f or ((190,130,80), (240,226,200), (110,80,60), (220,176,120))[seed % 4]); c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    q = skia.Path(); q.moveTo(-60, -40); q.quadTo(-130, -60+18*math.sin(t*9+seed), -112, -120); c.drawPath(q, P(INK, 1, 22)); c.drawPath(q, P(f, 1, 10)); k = 0 if stand else 1
    for i, lx in enumerate((-44, -22, 22, 44)): a = (-1 if i < 2 else 1)*.8*k+.3*math.sin(t*14+i+seed)*k; c.drawLine(lx, -14, lx+math.sin(a)*44, -14+math.cos(a)*44, P(INK, 1, 13))
    b = skia.Path(); b.addOval(skia.Rect.MakeLTRB(-70, -66, 62, 8)); ink(c, b, f, 7); h = skia.Path(); h.addCircle(62, -78, 50)
    if kind == 'cat': [ink(c, poly([(62+w*46, -100), (62+w*40, -152), (62+w*8, -122)]), f, 7) for w in (-1, 1)]
    ink(c, h, f, 7); _eyes(c, 64, -88, 15, t, seed)
    if kind == 'cat': c.drawPath(poly([(58, -66), (72, -66), (65, -58)]), P((230,110,120))); [c.drawLine(65+w*14, -58+v*5, 65+w*58, -62+v*12, P(INK, 1, 3)) for w in (-1, 1) for v in (-1, 1)]; c.drawOval(skia.Rect.MakeXYWH(54, -54, 22, 16+4*math.sin(t*12+seed)), P(INK))
    else:
        for w in (-1, 1): e = skia.Path(); e.addOval(skia.Rect.MakeXYWH(62+w*48-16, -112, 32, 62)); ink(c, e, mixc(f, (40,24,16), .45), 7)
        c.drawOval(skia.Rect.MakeXYWH(50, -72, 30, 20), P(INK)); c.drawOval(skia.Rect.MakeXYWH(56, -52, 20, 26), P((226,110,110))); c.drawOval(skia.Rect.MakeXYWH(56, -52, 20, 26), P(INK, 1, 4))
    c.restore()
def brain(c, x, y, s, t, run=1.):
    c.save(); c.translate(x, y-abs(math.sin(t*13))*20*run*s); c.scale(s, s); _legs(c, (-26, 26), -58, 58, t, run, 12)
    for w in (-1, 1): c.drawLine(w*70, -110, w*(112+8*math.sin(t*13)), -128+24*math.sin(t*13+w), P(INK, 1, 11))
    p = skia.Path(); [p.addCircle(a, b, r) for a, b, r in ((-46,-120,44), (0,-146,50), (46,-120,44), (-30,-90,42), (30,-90,42), (0,-108,50))]; p = skia.Simplify(p); ink(c, p, (246,150,166), 8)
    for a, b, r in ((-40,-140,22), (36,-144,24), (-62,-104,16), (60,-102,18), (0,-168,16)): c.drawArc(skia.Rect.MakeXYWH(a-r, b-r, 2*r, 2*r), 30, 210, False, P((190,84,110), 1, 6))
    c.drawLine(0, -190, 0, -140, P((190,84,110), 1, 6)); _eyes(c, 0, -112, 19, t); c.drawArc(skia.Rect.MakeXYWH(-22, -92, 44, 26), 10, 160, False, P(INK, 1, 6)); c.restore()
# ── furniture ──
def desk(c, x, y, w, h, f=(168,104,58), night=False):
    rr(c, x-w/2+26, y+30, w-52, h-30, 10, mixc(f, (0,0,0), .22), 8); rr(c, x-w/2, y, w, 44, 12, f, 8); c.drawLine(x-w/2+20, y+15, x+w/2-20, y+15, P(mixc(f, (255,255,255), .35), .7, 5)); rr(c, x+w*.18, y+70, w*.22, 62, 8, mixc(f, (0,0,0), .12), 6); c.drawCircle(x+w*.29, y+100, 9, P((236,200,120)))
def laptop(c, x, y, s=1.):
    c.save(); c.translate(x, y); c.scale(s, s); ink(c, poly([(-84,-118), (84,-118), (92,0), (-92,0)]), (84,92,112), 7); c.drawCircle(0, -60, 12, P((200,210,230))); rr(c, -112, -8, 224, 16, 7, (120,128,148), 6); c.restore()
def bed(c, x, y, s=1., f=(70,120,190), breathe=0., head=(140,88,52)):
    """seen from the foot end. call twice: part 'back' then 'front' around the sleeper"""
def bed_back(c, x, y, head=(140,88,52), sheet=(244,240,232)):
    rr(c, x-330, y-470, 660, 520, 46, head, 10); rr(c, x-290, y-430, 580, 300, 34, mixc(head, (0,0,0), .18), 6); rr(c, x-230, y-300, 460, 190, 70, sheet, 8); c.drawArc(skia.Rect.MakeXYWH(x-200, y-280, 400, 150), 200, 60, False, P(INK, .3, 6))
def bed_front(c, x, y, t, f=(70,120,190), head=(140,88,52), puff=1.):
    b = 10*math.sin(t*1.6)*puff; p = skia.Path(); p.moveTo(x-330, y+190); p.lineTo(x-330, y-80); p.cubicTo(x-250, y-150-b, x-90, y-170-b, x, y-168-b); p.cubicTo(x+90, y-170-b, x+250, y-150-b, x+330, y-80); p.lineTo(x+330, y+190); p.close(); ink(c, p, f, 10); c.save(); c.clipPath(p, True)
    q = skia.Path(); q.moveTo(x-340, y-60); q.cubicTo(x-250, y-120-b, x-90, y-134-b, x, y-132-b); q.cubicTo(x+90, y-134-b, x+250, y-120-b, x+340, y-60); q.lineTo(x+340, y-170-b); q.lineTo(x-340, y-170-b); q.close(); c.drawPath(q, P(mixc(f, (255,255,255), .72))); c.drawPath(q, P(INK, 1, 6))
    for i in range(4): c.drawPath((lambda w: (w.moveTo(x-230+i*150, y-70), w.quadTo(x-210+i*150+20, y+40, x-240+i*160, y+200), w)[-1])(skia.Path()), P(mixc(f, (0,0,0), .4), .6, 7))
    c.restore(); rr(c, x-350, y+150, 700, 74, 26, head, 10)
def clock(c, x, y, s, t, label, on=False, cc=(255,70,60)):
    c.save(); c.translate(x+(6*math.sin(t*90) if on else 0), y); c.scale(s, s); c.rotate(4*math.sin(t*70) if on else 0); rr(c, -112, -92, 224, 118, 26, (52,56,72), 9); rr(c, -92, -74, 184, 80, 12, (18,10,14), 5); rr(c, -58, -118, 116, 32, 14, (232,72,62), 7); [c.drawCircle(q, 32, 10, P(INK)) for q in (-80, 80)]; text(c, label, 0, -14, min(62, 300/max(1, len(label))*1.05), cc, 1 if not on or (t*4) % 1 < .7 else .35)
    if on:
        for q in (-1, 1): [c.drawArc(skia.Rect.MakeXYWH(q*(118+i*26)-30, -80-i*8, 60, 90+i*16), -50 if q > 0 else 130, 100, False, P((255,240,200), .9, 7)) for i in range(2)]
    c.restore()
def warpfx(dur=1.5, cc=((120,200,255),(200,140,255),(255,255,255)), rev=False, y0=None, y1=None):
    """time-skip: spinning tunnel + year counter"""
    def f(c, u, t):
        k = u/dur; a = min(1, u/.12)*min(1, (dur-u)/.18); c.drawRect(skia.Rect.MakeWH(W, H), P((14,12,40), .86*a)); c.save(); c.translate(W/2, H*.46); c.rotate((-1 if rev else 1)*u*260)
        for i in range(26): q = ((i/26+(-u if rev else u)*1.1) % 1); r = 60+1200*q**1.7; c.drawArc(skia.Rect.MakeXYWH(-r, -r, 2*r, 2*r), i*47, 130, False, P(cc[i % 3], a*(1-q)*.95, 6+20*q))
        c.restore()
        if y0 is not None: yr = int(lerp(y0, y1, EASE['io'](min(1, k*1.12)))); text(c, str(yr) if yr < 100000 else '????', W/2, H*.49, 210, (255,255,255), a, 34, (20,16,50))
    return f
def newspaper(c, x, y, s, rot=0): c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); rr(c, -60, -620, 120, 640, 50, (236,232,220), 10); [c.drawLine(-36, -560+i*52, 36, -548+i*52, P((90,90,96), .7, 7)) for i in range(11)]; c.drawOval(skia.Rect.MakeXYWH(-60, -6, 120, 44), P((200,196,186))); c.drawOval(skia.Rect.MakeXYWH(-60, -6, 120, 44), P(INK, 1, 9)); c.restore()
def steam(t0, x, y, s=1., dur=1e9):
    def f(c, t):
        if not t0 <= t < t0+dur: return
        for sd in (-1, 1):
            for i in range(5): u = ((t-t0)*1.6+i/5) % 1; c.drawCircle(x+sd*(118+170*u)*s, y-(60*u+10*math.sin(t*9+i))*s, (16+40*u)*s, P((250,250,255), .85*(1-u))); c.drawCircle(x+sd*(118+170*u)*s, y-(60*u+10*math.sin(t*9+i))*s, (16+40*u)*s, P(INK, .6*(1-u), 4*s))
    return f
def confetti(t0, dur=3., n=70, seed=12):
    def f(c, u, t):
        r = random.Random(seed)
        for i in range(n): x = r.uniform(0, W)+40*math.sin(u*3+i); y = -100+(r.uniform(300, 760)*u*1.3+r.uniform(-500, 0)); c.save(); c.translate(x, y); c.rotate(u*r.uniform(-400, 400)); c.drawRect(skia.Rect.MakeXYWH(-9, -14, 18, 28*abs(math.cos(u*6+i))+3), P(((255,96,84),(255,206,72),(96,200,130),(90,160,255),(220,120,240))[i % 5])); c.restore()
    return f
def megaphone(c, x, y, s, flip=False): c.save(); c.translate(x, y); c.scale(-s if flip else s, s); ink(c, poly([(0,-22), (120,-76), (120,76), (0,22)]), (240,84,70), 8); rr(c, -46, -26, 52, 52, 14, (240,240,246), 7); c.restore()
def soundwaves(c, x, y, t, s=1., d=1):
    for i in range(3): u = ((t*2.2+i/3) % 1); r = (60+190*u)*s; c.drawArc(skia.Rect.MakeXYWH(x-r, y-r, 2*r, 2*r), -36 if d > 0 else 144, 72, False, P((255,255,255), 1-u, 9*s))

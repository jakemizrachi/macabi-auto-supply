"""Reusable stickman rig. Every part (head, lids, pupils, brows, mouth, hair, spine,
upper/lower limbs, hands, feet) is its own vector element driven by its own channel.
Proportions were measured off the reference clip; the unit is R = head outer radius.
"""
import math, copy
import skia
D = math.radians
def lerp(a, b, t): return a + (b-a)*t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def col(c, a=1.0): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(max(0, min(1, a))*255))
def P(c, a=1.0, w=None, **k):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
INK = (6, 6, 9)

# ───────────────────────── neutral channel values ─────────────────────────
BASE = dict(
    x=540., y=1500., s=1.0,            # ground anchor + scale (s=1 -> R=101px)
    legs=1.0, torso=1.0, wob=0., wobk=2.0, wobp=0.,   # stretch physics
    sqx=1.0, sqy=1.0,                  # head squash
    lean=0., hipx=0., hipy=0.,         # spine
    tilt=0., yaw=1.0, pitch=0., nod=0., # head
    px=.62, py=0., pup=1.0, eye=1.0,   # eyes
    lid=0., low=0., lida=0., blink=0., squint=0.,
    brow=0., browa=0., browc=1.0, browd=0.,          # brow raise / angle(+angry) / curl / asymmetry
    smile=.1, mo=0., mw=.5, teeth=0., tongue=0., grin=0., mskew=0., mround=0.,
    la1=16., la2=8., ra1=-16., ra2=-8.,  # arms: + = screen-left (shoulder angle, elbow angle; absolute from down)
    lh=0., rh=0.,                      # hand types (see HANDS)
    lfx=-.36, lfy=0., rfx=.36, rfy=0., ltoe=-1., rtoe=1., lfr=0., rfr=0., # feet
    kd=0.,                              # knee direction: 0 = front view, +-1 = both knees bend that way
    light=.35, lside=1.0, rim=.6, bags=0., sweat=0., tears=0., blush=0.,
    rot=0., oy=0., ox=0., alpha=1., shadow=1.0, armlen=1.0, headr=1.0, neck=0., anger=0., zipm=0., red=0.,
)
HANDS = dict(mitt=0, open=1, point=2, fist=3, phone=4, thumb=5, spread=6, mug=7, mic=8)

# ───────────────────────── pose + face library ─────────────────────────
def _p(**k): return k
_ARM0 = dict(la1=16., la2=8., ra1=-16., ra2=-8., lh=0, rh=0)
POSES = {
 'idle':   _p(**_ARM0, lean=0, hipx=0, hipy=0, tilt=0, lfx=-.36, rfx=.36, lfy=0, rfy=0),
 'shrug':  _p(la1=30., la2=108., ra1=-30., ra2=-108., lh=1, rh=1, lean=0, tilt=4),
 'openR':  _p(la1=18., la2=6., ra1=-24., ra2=-100., lh=0, rh=1, lean=2),
 'openL':  _p(la1=24., la2=100., ra1=-18., ra2=-6., lh=1, rh=0, lean=-2),
 'hips':   _p(la1=52., la2=-38., ra1=-52., ra2=38., lh=3, rh=3, lean=0),
 'pointR': _p(la1=18., la2=6., ra1=-78., ra2=-88., lh=0, rh=2, lean=5),
 'pointL': _p(la1=78., la2=88., ra1=-18., ra2=-6., lh=2, rh=0, lean=-5),
 'pointUpR': _p(la1=20., la2=8., ra1=-100., ra2=-156., lh=0, rh=2, lean=-4, tilt=-8),
 'pointUpL': _p(la1=100., la2=156., ra1=-20., ra2=-8., lh=2, rh=0, lean=4, tilt=8),
 'pointDown': _p(la1=24., la2=8., ra1=-30., ra2=-26., lh=3, rh=2, lean=14, tilt=10),
 'panic':  _p(la1=98., la2=162., ra1=-98., ra2=-162., lh=6, rh=6, lean=-3),
 'headgrab': _p(la1=92., la2=203., ra1=-92., ra2=-203., lh=0, rh=0, lean=0),
 'facepalm': _p(la1=20., la2=8., ra1=-66., ra2=-196., lh=0, rh=0, lean=6, tilt=10),
 'phoneR': _p(la1=20., la2=8., ra1=-58., ra2=-188., lh=0, rh=4, lean=0, tilt=-4),
 'phoneL': _p(la1=58., la2=188., ra1=-20., ra2=-8., lh=4, rh=0, lean=0, tilt=4),
 'lookphoneR': _p(la1=20., la2=8., ra1=-30., ra2=-128., lh=0, rh=4, lean=4, tilt=6),
 'lookphoneL': _p(la1=30., la2=128., ra1=-20., ra2=-8., lh=4, rh=0, lean=-4, tilt=-6),
 'armsup': _p(la1=104., la2=172., ra1=-104., ra2=-172., lh=3, rh=3, lean=0),
 'flex':   _p(la1=92., la2=182., ra1=-92., ra2=-182., lh=3, rh=3, lean=-2),
 'thumbR': _p(la1=52., la2=-38., ra1=-40., ra2=-125., lh=3, rh=5, lean=0),
 'chin':   _p(la1=44., la2=-62., ra1=-30., ra2=-168., lh=0, rh=0, lean=2, tilt=6),
 'cross':  _p(la1=36., la2=-74., ra1=-36., ra2=74., lh=0, rh=0, lean=-2),
 'talk1':  _p(la1=22., la2=60., ra1=-26., ra2=-84., lh=0, rh=1, lean=1),
 'talk2':  _p(la1=26., la2=84., ra1=-22., ra2=-60., lh=1, rh=0, lean=-1),
 'stop':   _p(la1=20., la2=8., ra1=-84., ra2=-128., lh=0, rh=6, lean=-6),
 'wave':   _p(la1=18., la2=6., ra1=-92., ra2=-162., lh=0, rh=6, lean=0),
 'laughdoubled': _p(la1=30., la2=-50., ra1=-30., ra2=50., lh=0, rh=0, lean=26, tilt=14, hipy=.35, lfx=-.6, rfx=.6),
 'lookdown': _p(la1=40., la2=60., ra1=-40., ra2=-60., lh=6, rh=6, lean=0, tilt=0),
 'mugR':   _p(la1=18., la2=6., ra1=-28., ra2=-118., lh=0, rh=7, lean=0),
 'mugL':   _p(la1=28., la2=118., ra1=-18., ra2=-6., lh=7, rh=0, lean=0),
 'desk':   _p(la1=36., la2=-52., ra1=-36., ra2=52., lh=0, rh=0),
 'crouch': _p(la1=34., la2=54., ra1=-34., ra2=-54., lh=0, rh=0, lean=10, hipy=1.1, lfx=-.6, rfx=.6),
 'mic':    _p(la1=24., la2=8., ra1=-34., ra2=-150., lh=0, rh=8, lean=2),
 'reachR': _p(la1=-66., la2=-84., ra1=-84., ra2=-96., lh=6, rh=6, lean=7, tilt=8),
 'reachL': _p(la1=84., la2=96., ra1=66., ra2=84., lh=6, rh=6, lean=-7, tilt=-8),
 'highR':  _p(la1=18., la2=6., ra1=-96., ra2=-150., lh=0, rh=6, lean=3),
 'highL':  _p(la1=96., la2=150., ra1=-18., ra2=-6., lh=6, rh=0, lean=-3),
 'fly':    _p(la1=70., la2=100., ra1=-70., ra2=-100., lh=6, rh=6, lean=0),
}
FACES = {
 'neutral': _p(lid=0, low=0, lida=0, brow=0, browa=0, browc=1, browd=0, smile=.05, eye=1, pup=1, squint=0, grin=0, mskew=0),
 'smug':   _p(lid=.36, low=.2, lida=.06, brow=-.10, browa=.30, browc=-.4, browd=0, smile=.55, eye=1, pup=1, squint=0, grin=0, mskew=.3),
 'confident': _p(lid=.3, low=.12, lida=0, brow=.02, browa=.12, browc=.3, browd=.16, smile=.62, eye=1, pup=1, squint=0, grin=0, mskew=.35),
 'happy':  _p(lid=0, low=.12, lida=0, brow=.10, browa=0, browc=1.2, browd=0, smile=.85, eye=1, pup=1.1, squint=0, grin=0, mskew=0),
 'grin':   _p(lid=.1, low=.18, lida=0, brow=.08, browa=0, browc=1, browd=0, smile=.8, eye=1, pup=1, squint=0, grin=1, mskew=.1),
 'worried': _p(lid=0, low=0, lida=-.1, brow=.10, browa=-.42, browc=.7, browd=0, smile=-.35, eye=1.02, pup=.92, squint=0, grin=0, mskew=0),
 'shock':  _p(lid=0, low=0, lida=0, brow=.34, browa=-.12, browc=1.3, browd=0, smile=-.2, eye=1.26, pup=.55, squint=0, grin=0, mskew=0),
 'terror': _p(lid=0, low=0, lida=0, brow=.30, browa=-.55, browc=.8, browd=0, smile=-.6, eye=1.34, pup=.36, squint=0, grin=0, mskew=0),
 'annoyed': _p(lid=.42, low=.08, lida=.12, brow=-.12, browa=.42, browc=-.2, browd=0, smile=-.3, eye=1, pup=1, squint=0, grin=0, mskew=-.1),
 'angry':  _p(lid=.24, low=.14, lida=.24, brow=-.14, browa=.75, browc=-.4, browd=0, smile=-.55, eye=1.04, pup=.8, squint=0, grin=0, mskew=0),
 'deadpan': _p(lid=.48, low=0, lida=0, brow=-.04, browa=0, browc=.15, browd=0, smile=-.04, eye=1, pup=1, squint=0, grin=0, mskew=0),
 'confused': _p(lid=.06, low=0, lida=0, brow=.06, browa=.05, browc=.7, browd=.30, smile=-.2, eye=1, pup=1, squint=0, grin=0, mskew=-.3),
 'sad':    _p(lid=.26, low=0, lida=-.26, brow=.08, browa=-.62, browc=.3, browd=0, smile=-.6, eye=1, pup=1.1, squint=0, grin=0, mskew=0),
 'laugh':  _p(lid=0, low=0, lida=0, brow=.2, browa=-.05, browc=1.3, browd=0, smile=1., eye=1, pup=1, squint=1, grin=0, mskew=0),
 'cringe': _p(lid=0, low=0, lida=0, brow=-.05, browa=-.35, browc=.4, browd=0, smile=-.6, eye=1, pup=1, squint=1, grin=1, mskew=0),
 'love':   _p(lid=.12, low=.12, lida=-.1, brow=.14, browa=-.22, browc=1.1, browd=0, smile=.8, eye=1.06, pup=1.45, squint=0, grin=0, mskew=0),
 'suspicious': _p(lid=.46, low=.3, lida=.05, brow=-.06, browa=.2, browc=.1, browd=.26, smile=-.12, eye=1, pup=1, squint=0, grin=0, mskew=-.2),
 'nervous': _p(lid=0, low=.1, lida=-.08, brow=.12, browa=-.38, browc=.9, browd=0, smile=.35, eye=1.06, pup=.78, squint=0, grin=1, mskew=0),
}

# ───────────────────────── character specs (model sheet) ─────────────────────────
# extra looks used by later episodes are set with spec=dict(...) when an actor is added
WHITE = dict(lit=(246,242,234), dark=(142,140,154), shade_lit=(197,193,198), shade_dark=(112,110,128))
GREEN = dict(lit=(176,206,132), dark=(96,122,92), shade_lit=(132,164,100), shade_dark=(70,94,72))
CAST = {
 'main':   dict(hair='sprigL', name='MAIN', **WHITE),
 'friend': dict(hair='sprigR', name='FRIEND', **WHITE),
 'girl':   dict(hair='long', lashes=True, dress=(214,72,96), hairc=(74,38,28), **WHITE),
 'granny': dict(hair='bun', glasses=True, wrinkles=True, robe=(150,106,170), hairc=(206,204,212), **WHITE),
 'mom':    dict(hair='bob', lashes=True, shirt=(70,140,128), hairc=(96,52,30), **WHITE),
 'boss':   dict(hair='comb', glasses=True, shirt=(236,238,242), tie=(204,36,44), hairc=(30,28,32), **WHITE),
 'astro':  dict(hair='none', suit=True, **WHITE),
 'guyblue': dict(hair='spiky', shirt=(38,126,214), **WHITE),
 'guygreen': dict(hair='sprigR', shirt=(38,152,64), **WHITE),
 'guyyellow': dict(hair='sprigL', shirt=(240,196,40), **WHITE),
 'girlb':  dict(hair='pony', lashes=True, shirt=(236,130,60), hairc=(228,184,92), **WHITE),
 'mayor':  dict(hair='comb', shirt=(44,52,82), tie=(196,40,48), sash=True, hairc=(120,118,124), **WHITE),
 'wizard': dict(hair='none', beard=(222,222,230), hood=(86,62,148), robe=(86,62,148), **WHITE),
 'robot':  dict(hair='none', suit=True, robot=True, lit=(196,226,236), dark=(110,130,150), shade_lit=(140,176,192), shade_dark=(80,96,116)),
 'news':   dict(hair='bob', lashes=True, shirt=(196,48,60), hairc=(232,190,96), **WHITE),
 # The Elevator With Infinite Floors
 'jay':  dict(hair='sprigL', shirt=(222,58,50), **WHITE),
 'ben':  dict(hair='sprigR', shirt=(44,120,222), **WHITE),
 'zoe':  dict(hair='pony', lashes=True, shirt=(244,190,48), hairc=(70,38,26), **WHITE),
 'ejay': dict(hair='sprigL', shirt=(222,58,50), **WHITE),
 'eben': dict(hair='sprigR', shirt=(44,120,222), **WHITE),
 'ezoe': dict(hair='pony', lashes=True, shirt=(244,190,48), hairc=(70,38,26), **WHITE),
 'kid':  dict(hair='comb', shirt=(86,190,120), stripe=(250,250,240), hairc=(150,88,42), **WHITE),
 'oldben': dict(hair='sprigR', shirt=(44,120,222), beard=(228,228,234), beardk=.56, wrinkles=True, hairc=(190,190,198), **WHITE),
 'zombie': dict(hair='comb', shirt=(110,96,84), tie=(120,40,40), short=True, hairc=(52,46,40), scar=True, **GREEN),
 'zombie2': dict(hair='long', lashes=True, dress=(120,78,120), hairc=(66,60,44), scar=True, **GREEN),
 'zombie3': dict(hair='spiky', shirt=(70,104,120), scar=True, **GREEN),
 'zombie4': dict(hair='bun', glasses=True, wrinkles=True, robe=(120,104,84), hairc=(170,176,160), scar=True, **GREEN),
 'waiter': dict(hair='comb', shirt=(28,28,34), bow=(200,40,50), hairc=(40,28,22), **WHITE),
}

def _ik(ax, ay, bx, by, l1, l2, side, fold=1.):
    dx, dy = bx-ax, by-ay; d = max(1e-4, math.hypot(dx, dy)); L = l1+l2
    if d >= L: return ax+dx*l1/L, ay+dy*l1/L
    a = (l1*l1-l2*l2+d*d)/(2*d); h = math.sqrt(max(0, l1*l1-a*a))*fold
    return ax+a*dx/d + side*h*abs(dy)/d, ay+a*dy/d - side*h*dx/d

def _limb(c, pts, w, paint_c=INK, a=1.0):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, P(paint_c, a, w))

def _hand(c, x, y, ang, kind, side, R, u=None):
    """Small solid black rounded hands. ang = direction the forearm travels (deg, 0=down, + = screen-left)."""
    kind = int(round(kind)); r = .175*R
    c.save(); c.translate(x, y); c.rotate(ang)      # +y now runs along the forearm
    f = P(INK)
    def cap(x1, y1, x2, y2, w): c.drawLine(x1*R, y1*R, x2*R, y2*R, P(INK, 1, w*R))
    if kind == 0:
        c.drawOval(skia.Rect.MakeLTRB(-.145*R, -.05*R, .145*R, .36*R), f); cap(.10*side, .06, .17*side, .20, .10)
    elif kind == 1:   # palm-up open hand
        c.drawOval(skia.Rect.MakeLTRB(-.12*R, -.05*R, .12*R, .30*R), f)
        cap(0, .16, -.05*side, .52, .13); cap(-.02*side, .10, .17*side, .34, .10)
    elif kind == 2:
        c.drawCircle(0, .10*R, .185*R, f); cap(.05*side, .12, .02*side, .62, .115); cap(0, .16, -.15*side, .24, .10)
    elif kind == 3:
        c.drawCircle(0, .11*R, .20*R, f); c.drawCircle(.08*side*R, .20*R, .11*R, f)
    elif kind == 5:
        c.drawCircle(0, .11*R, .19*R, f); c.rotate(90*side); cap(.1, 0, .12, -.36, .12)
    elif kind == 6:
        c.drawCircle(0, .10*R, .165*R, f)
        for a in (-34, -11, 12, 34): cap(0, .1, math.sin(D(a))*.40, .1+math.cos(D(a))*.34, .095)
        cap(0, .06, .30*side, .12, .095)
    elif kind in (4, 7, 8):
        c.drawCircle(0, .10*R, .19*R, f)
        c.rotate(-ang)
        if kind == 4:   # phone
            c.rotate(-8*side); rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-.17*R, -.30*R, .34*R, .62*R), .06*R, .06*R)
            c.drawRRect(rr, P((30,33,42))); c.drawRRect(rr, P(INK, 1, .035*R))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-.125*R, -.24*R, .25*R, .49*R), .03*R, .03*R), P((126,196,255)))
            cap(-.17*side, .10, .10*side, .14, .09)
        elif kind == 7: draw_mug(c, 0, 0, R)
        else:
            c.drawLine(0, .15*R, 0, -.25*R, P((40,42,50), 1, .13*R)); c.drawCircle(0, -.36*R, .17*R, P((150,154,166))); c.drawCircle(0, -.36*R, .17*R, P(INK, 1, .04*R))
    c.restore()

def draw_mug(c, x, y, R, liquid=True):
    c.save(); c.translate(x, y)
    c.drawArc(skia.Rect.MakeXYWH(.10*R, -.20*R, .26*R, .28*R), -90, 180, False, P(INK, 1, .13*R))
    c.drawArc(skia.Rect.MakeXYWH(.10*R, -.20*R, .26*R, .28*R), -90, 180, False, P((232,92,72), 1, .06*R))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-.22*R, -.28*R, .42*R, .46*R), .05*R, .05*R)
    c.drawRRect(rr, P((232,92,72))); c.drawRRect(rr, P(INK, 1, .045*R))
    if liquid: c.drawOval(skia.Rect.MakeXYWH(-.19*R, -.32*R, .36*R, .10*R), P((74,42,26))); c.drawOval(skia.Rect.MakeXYWH(-.19*R, -.32*R, .36*R, .10*R), P(INK, 1, .03*R))
    c.restore()

def joints(st):
    """Skeleton in local px; origin = ground anchor."""
    R = 101.*st['s']; J = {'R': R}
    Lleg = 3.02*R*st['legs']; Lt = 2.04*R*st['torso']
    hx = st['hipx']*R; hy = -(Lleg*.99 - st['hipy']*R)
    le = D(st['lean'])
    nx = hx + math.sin(le)*Lt; ny = hy - math.cos(le)*Lt
    J['hip'] = (hx, hy); J['neck'] = (nx, ny)
    hR = R*st['headr']
    t = D(st['tilt'] + st['lean']*.35 + st['nod'])
    J['headc'] = (nx + math.sin(t)*(hR*.96 + st['neck']*R), ny - math.cos(t)*(hR*.96 + st['neck']*R)); J['headrot'] = math.degrees(t)
    for n, s in (('l', -1), ('r', 1)):
        fx, fy = st[n+'fx']*R*(1 if st['legs'] < 2 else 1.25), -st[n+'fy']*R
        J['f'+n] = (fx, fy)
        J['k'+n] = _ik(hx, hy, fx, fy - .06*R, Lleg*.5, Lleg*.503, s if abs(st['kd']) < .3 else st['kd'], .42 if abs(st['kd']) < .3 else 1.)
        a1, a2 = D(st[n+'a1']), D(st[n+'a2']); U = 1.18*R*st['armlen']; W = 1.12*R*st['armlen']
        sx, sy = nx, ny + .06*R
        ex, ey = sx - math.sin(a1)*U, sy + math.cos(a1)*U
        J['e'+n] = (ex, ey); J['h'+n] = (ex - math.sin(a2)*W, ey + math.cos(a2)*W); J['s'+n] = (sx, sy)
    return J

def _leg_pts(st, J, n):
    h, k, f = J['hip'], J['k'+n], J['f'+n]
    if st['legs'] < 1.6 and abs(st['wob']) < .02: return [h, k, (f[0], f[1]-.06*J['R'])]
    R = J['R']; s = -1 if n == 'l' else 1; N = 44; pts = []
    b = max(0, 1-(st['legs']-1)*.8)
    for i in range(N+1):
        u = i/N
        kx = lerp(h[0], f[0], u); 
        kx = lerp(kx, (lerp(h[0], k[0], u*2) if u < .5 else lerp(k[0], f[0], u*2-1)), b)
        env = math.sin(math.pi*u)
        pts.append((kx + env*st['wob']*R*math.sin(st['wobk']*math.pi*u*2 + st['wobp'] + .35*s) + env*s*.10*R, lerp(h[1], f[1]-.06*R, u)))
    return pts

def body(c, spec, st, J, front=False):
    R = J['R']; w = .165*R
    if spec.get('suit'): return _suit_body(c, st, J)
    for n, s in (('l', -1), ('r', 1)):
        _limb(c, _leg_pts(st, J, n), w)
        fx, fy = J['f'+n]; toe = st[n+'toe']
        c.save(); c.translate(fx, fy - .02*R); c.rotate(st[n+'fr'])
        c.drawOval(skia.Rect.MakeLTRB((-.16 if toe > 0 else -.16-.20*abs(toe))*R, -.17*R, (.16+.20*abs(toe) if toe > 0 else .16)*R, .09*R), P(INK)); c.restore()
    nx, ny = J['neck']; hx, hy = J['hip']
    p = skia.Path(); p.moveTo(nx, ny - .05*R); mx, my = (nx+hx)/2, (ny+hy)/2
    p.quadTo(mx - math.sin(D(st['lean']))*.18*R + st['wob']*.0*R, my, hx, hy); c.drawPath(p, P(INK, 1, w))
    cl = spec.get('dress') or spec.get('robe') or spec.get('shirt')
    if cl: _clothes(c, spec, st, J, cl)
    for n, s in (('l', -1), ('r', 1)): arm(c, spec, st, J, n, s)

def arm(c, spec, st, J, n, s):
    R = J['R']; w = .155*R
    if spec.get('suit'): return
    _limb(c, [J['s'+n], J['e'+n], J['h'+n]], w)
    cl = spec.get('robe') or spec.get('shirt') or (spec.get('dress') if False else None)
    if cl:
        k = .95 if spec.get('robe') or spec.get('tie') and not spec.get('short') else .42
        ex, ey = J['e'+n]; sx, sy = J['s'+n]; q = [(sx, sy+.05*R), (lerp(sx, ex, min(1, k)), lerp(sy, ey, min(1, k)))]
        if spec.get('robe'): hx, hy = J['h'+n]; q.append((lerp(ex, hx, .72), lerp(ey, hy, .72)))
        d = shade(cl, st); _limb(c, q, .40*R); _limb(c, q, .30*R, d)
    _hand(c, *J['h'+n], st[n+'a2'], st[n+'h'], 1 if n == 'l' else -1, R)

def shade(c, st): k = lerp(.52, 1.0, st['light']); return tuple(int(v*k) for v in c)

def _clothes(c, spec, st, J, cl):
    R = J['R']; nx, ny = J['neck']; hx, hy = J['hip']; d = shade(cl, st)
    ang = math.atan2(hx-nx, hy-ny); L = math.hypot(hx-nx, hy-ny)
    c.save(); c.translate(nx, ny); c.rotate(-math.degrees(ang)); p = skia.Path()
    if spec.get('dress'):
        p.moveTo(-.16*R, .02*R); p.cubicTo(-.42*R, .3*R, -.26*R, .8*R, -.24*R, 1.05*R); p.cubicTo(-.4*R, 1.6*R, -.75*R, 2.2*R, -.86*R, L+.75*R)
        p.quadTo(0, L+.98*R, .86*R, L+.75*R); p.cubicTo(.75*R, 2.2*R, .4*R, 1.6*R, .24*R, 1.05*R); p.cubicTo(.26*R, .8*R, .42*R, .3*R, .16*R, .02*R); p.close()
    elif spec.get('robe'):
        p.moveTo(-.2*R, .02*R); p.cubicTo(-.62*R, .25*R, -.6*R, 1.4*R, -.74*R, L+1.35*R); p.quadTo(0, L+1.52*R, .74*R, L+1.35*R); p.cubicTo(.6*R, 1.4*R, .62*R, .25*R, .2*R, .02*R); p.close()
    else:
        p.moveTo(-.2*R, .02*R); p.cubicTo(-.55*R, .12*R, -.5*R, .6*R, -.46*R, L+.08*R); p.quadTo(0, L+.2*R, .46*R, L+.08*R); p.cubicTo(.5*R, .6*R, .55*R, .12*R, .2*R, .02*R); p.close()
    c.drawPath(p, P(d)); c.save(); c.clipPath(p, True)
    c.drawRect(skia.Rect.MakeXYWH((-1.2 if st['lside'] > 0 else .14)*R, -R, 1.06*R, 9*R), P(mix(d, (0,0,20), .28)))
    if spec.get('robe') and not spec.get('hood'): c.drawLine(0, 0, 0, L+1.6*R, P(mix(d, (0,0,0), .4), 1, .05*R)); c.drawLine(-R, 1.35*R, R, 1.35*R, P(mix(d, (255,255,255), .35), 1, .14*R))
    if spec.get('stripe'): [c.drawLine(-R, q*R, R, q*R, P(shade(spec['stripe'], st), 1, .2*R)) for q in (.45, .95, 1.45, 1.95)]
    if spec.get('sash'): c.drawLine(-.6*R, .1*R, .6*R, L, P(shade((232,186,60), st), 1, .22*R))
    c.restore(); c.drawPath(p, P(INK, 1, .07*R))
    if spec.get('tie'):
        t = skia.Path(); t.moveTo(-.07*R, .1*R); t.lineTo(.07*R, .1*R); t.lineTo(.15*R, 1.1*R); t.lineTo(0, 1.32*R); t.lineTo(-.15*R, 1.1*R); t.close()
        c.drawPath(t, P(shade(spec['tie'], st))); c.drawPath(t, P(INK, 1, .045*R))
    if spec.get('bow'):
        for s in (-1, 1):
            t = skia.Path(); t.moveTo(0, .16*R); t.lineTo(s*.26*R, .04*R); t.lineTo(s*.26*R, .3*R); t.close(); c.drawPath(t, P(shade(spec['bow'], st))); c.drawPath(t, P(INK, 1, .04*R))
    c.restore()

def _suit_body(c, st, J):
    R = J['R']; d = shade((232,234,240), st); g = shade((150,156,172), st)
    for wd, cc in ((.62*R, INK), (.48*R, d)):
        for n in 'lr': _limb(c, [J['hip'], J['k'+n], (J['f'+n][0], J['f'+n][1]-.2*R)], wd, cc)
    for n in 'lr':
        fx, fy = J['f'+n]; r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx-.32*R, fy-.34*R, .64*R, .36*R), .14*R, .14*R); c.drawRRect(r, P(g)); c.drawRRect(r, P(INK, 1, .06*R))
    nx, ny = J['neck']; hx, hy = J['hip']
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(nx-.86*R, ny-.2*R, 1.72*R, hy-ny+.1*R), .25*R, .25*R); c.drawRRect(r, P(g)); c.drawRRect(r, P(INK, 1, .07*R))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH((nx+hx)/2-.62*R, ny-.05*R, 1.24*R, hy-ny+.4*R), .4*R, .4*R); c.drawRRect(r, P(d)); c.drawRRect(r, P(INK, 1, .07*R))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(nx-.3*R, ny+.6*R, .6*R, .42*R), .06*R, .06*R); c.drawRRect(r, P((60,66,84))); c.drawRRect(r, P(INK, 1, .04*R))
    for i, cc in enumerate(((230,70,60), (240,190,60), (80,190,120))): c.drawCircle(nx+(-.16+.16*i)*R, ny+.80*R, .05*R, P(cc))
    for wd, cc in ((.50*R, INK), (.36*R, d)):
        for n in 'lr': _limb(c, [J['s'+n], J['e'+n], J['h'+n]], wd, cc)
    for n, s in (('l', 1), ('r', -1)): c.drawCircle(*J['h'+n], .25*R, P(INK)); _hand(c, *J['h'+n], st[n+'a2'], st[n+'h'], s, R*1.15)

# ───────────────────────── head ─────────────────────────
def _strand(c, R, pts, w=.062):
    p = skia.Path(); p.moveTo(pts[0][0]*R, pts[0][1]*R); p.quadTo(pts[1][0]*R, pts[1][1]*R, pts[2][0]*R, pts[2][1]*R); c.drawPath(p, P(INK, 1, w*R))

def _hair_back(c, spec, st, R, lag):
    h = spec['hair']; 
    if h in ('long', 'bob', 'pony'):
        hc = shade(spec['hairc'], st); p = skia.Path(); y = st['yaw']*.12; L = 1.75 if h == 'long' else (.95 if h == 'bob' else .35)
        p.moveTo(-1.0*R, -.2*R); p.cubicTo(-1.15*R, -1.35*R, 1.15*R, -1.35*R, 1.0*R, -.2*R)
        p.cubicTo(1.28*R, .5*R, (1.05+lag*.02)*R, L*.8*R, (1.12+lag*.04)*R, L*R); p.quadTo(lag*.03*R, (L+.12)*R, (-1.12+lag*.04)*R, L*R); p.cubicTo((-1.05+lag*.02)*R, L*.8*R, -1.28*R, .5*R, -1.0*R, -.2*R); p.close()
        if h != 'pony': c.drawPath(p, P(hc)); c.drawPath(p, P(INK, 1, .08*R))
        else:
            s = -1 if st['yaw'] > 0 else 1; q = skia.Path(); q.moveTo(s*.7*R, -.7*R); q.cubicTo(s*1.7*R, -1.1*R, s*(1.9)*R+lag*.03*R, .2*R, s*1.35*R+lag*.05*R, .75*R); q.cubicTo(s*1.4*R, .2*R, s*1.3*R, -.2*R, s*.8*R, -.3*R); q.close(); c.drawPath(q, P(hc)); c.drawPath(q, P(INK, 1, .08*R))
    if h == 'bun':
        hc = shade(spec['hairc'], st); c.drawCircle(0, -1.12*R, .42*R, P(hc)); c.drawCircle(0, -1.12*R, .42*R, P(INK, 1, .08*R)); c.drawArc(skia.Rect.MakeXYWH(-.22*R, -1.34*R, .44*R, .44*R), 20, 230, False, P(INK, .5, .035*R))

def _hair_front(c, spec, st, R, lag):
    h = spec['hair']; g = lag*.012
    if h == 'sprigL':     # main character: forelock + two swept strands (reference, right stickman)
        _strand(c, R, [(.09,-.985), (-.02,-.94), (-.12,-.83)], .058)
        _strand(c, R, [(-.02,-1.0), (-.14,-1.14), (-.40+g,-1.24)], .052); _strand(c, R, [(.18,-1.0), (.13,-1.19), (-.05+g,-1.32)], .052)
    elif h == 'sprigR':   # best friend: three strands swept the other way (reference, left stickman)
        _strand(c, R, [(-.22,-.98), (-.06,-.95), (.06,-.83)], .058)
        _strand(c, R, [(-.14,-1.0), (-.10,-1.20), (.12+g,-1.38)], .052); _strand(c, R, [(-.04,-1.0), (.08,-1.18), (.38+g,-1.28)], .052); _strand(c, R, [(.06,-1.0), (.26,-1.10), (.52+g,-1.03)], .046)
    elif h == 'spiky':
        for x in (-.4, -.2, 0, .2, .4): _strand(c, R, [(x,-.93), (x*1.1,-1.15), (x*1.5+.12+g,-1.3)], .055)
    elif h == 'comb':
        hc = shade(spec.get('hairc', INK), st); p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-.97*R, -.97*R, .97*R, .97*R), 200, 140); p.cubicTo(.6*R, -.5*R, .1*R, -.45*R, -.25*R, -.72*R); p.cubicTo(-.4*R, -.55*R, -.7*R, -.45*R, -.91*R, -.33*R); p.close(); c.drawPath(p, P(hc)); c.drawPath(p, P(INK, 1, .05*R))
    elif h in ('long', 'bob', 'pony', 'bun'):
        hc = shade(spec['hairc'], st); y = st['yaw']*.18; p = skia.Path()
        p.addArc(skia.Rect.MakeLTRB(-.99*R, -.99*R, .99*R, .99*R), 188, 164)
        k = -.52 if h != 'bun' else -.66
        p.cubicTo(.92*R, -.5*R, (.45+y)*R, (k-.05)*R, (.05+y)*R, -.86*R); p.cubicTo((-.25+y)*R, (k)*R, -.8*R, -.45*R, -.98*R, -.12*R); p.close(); c.drawPath(p, P(hc)); c.drawPath(p, P(INK, 1, .055*R))

def head(c, spec, st, J, lag=0., t=0.):
    R = J['R']*st['headr']; hx, hy = J['headc']
    c.save(); c.translate(hx, hy); c.rotate(J['headrot']); c.scale(st['sqx'], st['sqy'])
    _hair_back(c, spec, st, R, lag)
    ol = .095*R; ri = R - ol*.5; L = st['light']
    base = mix(spec['dark'], spec['lit'], L); sh = mix(spec['shade_dark'], spec['shade_lit'], L)
    if st['anger'] > .01: base = mix(base, (255,96,72), .72*st['anger']); sh = mix(sh, (196,52,52), .72*st['anger'])
    ls = st['lside']; disc = skia.Path.Circle(0, 0, ri)
    c.drawPath(disc, P(sh)); c.save(); c.clipPath(disc, True)
    c.drawCircle(.17*R*ls, -.04*R, ri*1.0, P(base))
    soft = P((255,255,255), .10*L+.05); soft.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .22*R)); c.drawCircle(.34*R*ls, -.30*R, .42*R, soft)
    if st['rim'] > .02:
        q = skia.Path.Circle(0, 0, ri*1.02); q2 = skia.Path.Circle(-.045*R*ls, .03*R, ri*.995)
        r = skia.Op(q, q2, skia.PathOp.kDifference_PathOp)
        if r is not None: c.drawPath(r, P((255,236,196), .85*st['rim']*(1-L*.6)))
    _face(c, spec, st, R, base, sh, t)
    c.restore(); c.drawPath(disc, P(INK, 1, ol))
    _hair_front(c, spec, st, R, lag)
    if spec.get('beard'): _beard(c, spec, st, R)
    if st['zipm'] > .01:
        x0 = (st['yaw']*.27-.34)*R; x1 = x0+.68*R*st['zipm']; y = .52*R; c.drawLine(x0, y, x0+.68*R, y, P(INK, 1, .05*R)); c.drawLine(x0, y, x1, y, P((180,184,196), 1, .13*R))
        for i in range(int(9*st['zipm'])+1): c.drawLine(x0+i*.075*R, y-.06*R, x0+i*.075*R, y+.06*R, P(INK, 1, .028*R))
        z = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x1-.06*R, y-.09*R, .16*R, .30*R), .05*R, .05*R); c.drawRRect(z, P((255,206,80))); c.drawRRect(z, P(INK, 1, .04*R))
    if spec.get('scar'):
        q = -st['yaw']*.2; c.drawLine((q-.62)*R, -.62*R, (q-.30)*R, -.74*R, P((86,60,60), 1, .05*R)); [c.drawLine((q-.62+.1*i)*R, (-.70-.035*i)*R, (q-.58+.1*i)*R, (-.56-.035*i)*R, P((86,60,60), 1, .035*R)) for i in range(4)]
    if spec.get('cap'):
        q = shade(spec['cap'], st); d = 1 if st['yaw'] >= 0 else -1; p = skia.Path(); p.moveTo(-.95*R, -.62*R); p.cubicTo(-1.2*R, -1.35*R, 1.2*R, -1.35*R, .95*R, -.62*R); p.quadTo(0, -.80*R, -.95*R, -.62*R); p.close(); c.drawPath(p, P(q)); c.drawPath(p, P(INK, 1, .07*R)); p = skia.Path(); p.moveTo(-.2*d*R, -.72*R); p.quadTo(.9*d*R, -.78*R, 1.3*d*R, -.46*R); p.quadTo(.6*d*R, -.56*R, -.2*d*R, -.60*R); p.close(); c.drawPath(p, P((24,26,40))); c.drawPath(p, P(INK, 1, .05*R)); _star(c, .1*d*R, -.95*R, .2*R, (255,214,92))
    if spec.get('shades'):
        E_ = _eyes_geo(st); [c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB((E_[n][0]-.33)*R, (E_[n][1]-.24)*R, (E_[n][0]+.33)*R, (E_[n][1]+.28)*R), .12*R, .16*R), P((24,20,40))) for n in 'lr']; c.drawLine(-.8*R, -.14*R, .8*R, -.14*R, P(INK, 1, .09*R)); [c.drawLine((E_[n][0]-.2)*R, (E_[n][1]-.08)*R, (E_[n][0]-.05)*R, (E_[n][1]-.16)*R, P((255,255,255), .8, .05*R)) for n in 'lr']
    if spec.get('tiara'):
        k = [(-.62,-.72), (-.66,-1.22), (-.32,-1.02), (0,-1.44), (.32,-1.02), (.66,-1.22), (.62,-.72)]; p = skia.Path(); p.moveTo(k[0][0]*R, k[0][1]*R); [p.lineTo(a*R, b*R) for a, b in k[1:]]; p.quadTo(0, -.98*R, k[0][0]*R, k[0][1]*R); p.close(); c.drawPath(p, P((255,206,72))); c.drawPath(p, P(INK, 1, .06*R)); [(c.drawCircle(a*R, b*R, .09*R, P(q)), c.drawCircle(a*R, b*R, .09*R, P(INK, 1, .035*R))) for (a, b), q in zip(((0,-1.12), (-.42,-1.0), (.42,-1.0)), ((255,90,150), (110,200,255), (110,200,255)))]
    if spec.get('hood'): _hat(c, spec, st, R)
    if spec.get('glasses'): _glasses(c, st, R)
    if spec.get('stache'):
        y = st['yaw']*.27; b = shade(spec['stache'], st); p = skia.Path(); p.moveTo(y*R, .30*R); p.cubicTo((y+.2)*R, .26*R, (y+.42)*R, .36*R, (y+.52)*R, .56*R); p.cubicTo((y+.3)*R, .50*R, (y+.1)*R, .50*R, y*R, .42*R); p.cubicTo((y-.1)*R, .50*R, (y-.3)*R, .50*R, (y-.52)*R, .56*R); p.cubicTo((y-.42)*R, .36*R, (y-.2)*R, .26*R, y*R, .30*R); p.close(); c.drawPath(p, P(b)); c.drawPath(p, P(INK, 1, .045*R))
    if spec.get('robot'):
        c.drawLine(0, -.98*R, 0, -1.4*R, P(INK, 1, .07*R)); c.drawCircle(0, -1.45*R, .13*R, P((255,90,80) if (t*2) % 1 < .5 else (120,40,40))); c.drawCircle(0, -1.45*R, .13*R, P(INK, 1, .04*R))
        for q in (-1, 1): e = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH((q*1.02-.12)*R, -.25*R, .24*R, .5*R), .08*R, .08*R); c.drawRRect(e, P((120,190,210))); c.drawRRect(e, P(INK, 1, .05*R))
    if spec.get('suit') and not spec.get('robot'):
        for a, w, cc in ((.95, .16, INK), (.95, .10, shade((232,234,240), st))): c.drawCircle(0, 0, 1.22*R, P(cc, a, w*R))
        c.drawCircle(0, 0, 1.18*R, P((150,205,255), .14)); c.drawArc(skia.Rect.MakeLTRB(-1.0*R, -1.0*R, 1.0*R, 1.0*R), 205, 48, False, P((255,255,255), .75, .09*R)); c.drawArc(skia.Rect.MakeLTRB(-1.0*R, -1.0*R, 1.0*R, 1.0*R), 262, 10, False, P((255,255,255), .75, .09*R))
    if st['sweat'] > .02: _sweat(c, st, R, t)
    c.restore()

def _beard(c, spec, st, R):
    k = spec.get('beardk', 1.); c.save(); c.translate(0, .3*R*(1-k)); c.scale(1, k)
    b = shade(spec['beard'], st); y = st['yaw']; p = skia.Path(); p.moveTo(-.92*R, .22*R)
    p.cubicTo(-.8*R, 1.2*R, -.45*R, 1.9*R, (.1*y)*R, 2.35*R); p.cubicTo(.45*R, 1.9*R, .8*R, 1.2*R, .92*R, .22*R); p.cubicTo(.6*R, .55*R, .45*R, .30*R, (.3*y)*R, .30*R); p.cubicTo(-.45*R, .30*R, -.6*R, .55*R, -.92*R, .22*R); p.close()
    c.drawPath(p, P(b)); c.drawPath(p, P(INK, 1, .07*R)); [c.drawLine(q*R, 1.15*R, q*.5*R, 1.75*R, P(INK, .5, .035*R)) for q in (-.3, 0, .3)]; c.restore(); _mouth(c, st, R, .62 if k > .9 else .56)
def _hat(c, spec, st, R):
    d = shade(spec['hood'], st); p = skia.Path(); p.moveTo(-1.25*R, -.55*R); p.quadTo(0, -1.05*R, 1.25*R, -.55*R); p.quadTo(.8*R, -.75*R, .62*R, -1.0*R); p.cubicTo(.4*R, -1.8*R, .3*R, -2.2*R, .7*R, -2.6*R); p.cubicTo(-.1*R, -2.5*R, -.5*R, -1.7*R, -.65*R, -1.0*R); p.quadTo(-.8*R, -.75*R, -1.25*R, -.55*R); p.close()
    c.drawPath(p, P(d)); c.drawPath(p, P(INK, 1, .08*R))
    for x, y, r in ((-.1,-1.4,.09), (.2,-1.9,.07), (.28,-1.1,.08)): _star(c, x*R, y*R, r*R*1.6, (255,214,92))
def _star(c, x, y, r, cc):
    p = skia.Path()
    for i in range(10):
        a = -math.pi/2+i*math.pi/5; q = r if i % 2 == 0 else r*.45; (p.moveTo if i == 0 else p.lineTo)(x+math.cos(a)*q, y+math.sin(a)*q)
    p.close(); c.drawPath(p, P(cc))

def _eyes_geo(st):
    y = st['yaw']; e = {}
    for n, s in (('l', -1), ('r', 1)):
        q = s*y
        e[n] = ((s*.355 + y*.30), -.04 + st['pitch']*.22 + (-.02 if q > 0 else .01)*abs(y), (.315 - .095*q if q > 0 else .315 - .025*q), .375 - (.02*abs(q) if q > 0 else 0))
    return e

def _face(c, spec, st, R, base, sh, t):
    E = _eyes_geo(st); lw = .052*R; ez = st['eye']
    if st['blush'] > .02:
        for n in 'lr':
            x, y, rx, ry = E[n]; b = P((255,120,120), .45*st['blush']); b.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .08*R)); c.drawOval(skia.Rect.MakeXYWH((x-.2)*R, (y+ry-.02)*R, .4*R, .2*R), b)
    lidc = mix(base, (92,88,108), .36)
    for n, s in (('l', -1), ('r', 1)):
        x, y, rx, ry = E[n]; x *= R; y *= R; rx *= R*ez; ry *= R*ez
        if st['bags'] > .02:
            b = P((70,60,90), .30*st['bags']); c.drawOval(skia.Rect.MakeLTRB(x-rx*1.12, y-ry*.2, x+rx*1.12, y+ry*1.32), b)
        lid = max(st['lid'], st['blink']); low = st['low']*(1-st['blink'])
        if st['squint'] > .5:       # laughing / cringing ">" "<" eyes
            k = 1 if n == 'l' else -1; p = skia.Path(); m = .62
            if st['smile'] > 0: p.moveTo(x-rx*.85, y+ry*.22); p.quadTo(x, y-ry*.75, x+rx*.85, y+ry*.22)
            else: p.moveTo(x-k*rx*m, y-ry*.45); p.lineTo(x+k*rx*m, y); p.lineTo(x-k*rx*m, y+ry*.45)
            c.drawPath(p, P(INK, 1, lw*1.15)); continue
        if lid > .93:
            p = skia.Path(); p.moveTo(x-rx*.98, y+ry*.10); p.quadTo(x, y+ry*(.20 if st['smile'] < .5 else .02), x+rx*.98, y+ry*.10); c.drawPath(p, P(INK, 1, lw))
            if spec.get('lashes'): _lashes(c, x, y+ry*.12, rx, ry*.2, s, R, True)
            continue
        el = skia.Path.Oval(skia.Rect.MakeLTRB(x-rx, y-ry, x+rx, y+ry))
        c.drawPath(el, P(mix((214,212,222), (255,255,255), .35+.65*st['light']))); c.save(); c.clipPath(el, True)
        pr = .105*R*st['pup']; ph = .150*R*st['pup']; ph = lerp(ph, pr*1.05, min(1, max(0, 1-st['pup'])*.5))
        rxi = max(0, rx-pr-.035*R); ryi = max(0, ry-ph-.03*R)
        top = y-ry + 2*ry*lid; bot = y+ry - 2*ry*low*.9
        pyy = y+st['py']*ryi
        if lid > .1 or low > .1: pyy = min(max(pyy, top+ph*.45), max(top+ph*.45, bot-ph*.35))
        c.drawOval(skia.Rect.MakeLTRB(x+st['px']*rxi-pr, pyy-ph, x+st['px']*rxi+pr, pyy+ph), P(mix((8,8,10), (255,34,24), st['red'])))
        if st['pup'] > 1.2: c.drawCircle(x+st['px']*rxi+pr*.3, pyy-ph*.4, pr*.32, P((255,255,255)))
        if lid > .02:
            sl = st['lida']*ry*1.1*(-s); q = skia.Path(); q.moveTo(x-rx*1.2, y-ry*1.6); q.lineTo(x+rx*1.2, y-ry*1.6); q.lineTo(x+rx*1.2, top+sl); q.lineTo(x-rx*1.2, top-sl); q.close(); c.drawPath(q, P(lidc))
            c.drawLine(x-rx*1.2, top-sl, x+rx*1.2, top+sl, P(INK, 1, lw))
        if low > .02:
            q = skia.Path(); q.moveTo(x-rx*1.2, y+ry*1.6); q.lineTo(x+rx*1.2, y+ry*1.6); q.lineTo(x+rx*1.2, bot); q.quadTo(x, bot-ry*.08, x-rx*1.2, bot); q.close(); c.drawPath(q, P(base))
            p = skia.Path(); p.moveTo(x-rx*1.2, bot); p.quadTo(x, bot-ry*.08, x+rx*1.2, bot); c.drawPath(p, P(INK, 1, lw))
        c.restore(); c.drawPath(el, P(INK, 1, lw))
        if spec.get('lashes'): _lashes(c, x, y, rx, ry, s, R)
        if st['bags'] > .02: c.drawArc(skia.Rect.MakeLTRB(x-rx*.95, y-ry*.6, x+rx*.95, y+ry*1.3), 55, 60, False, P(INK, .8*st['bags'], .03*R))
        if st['tears'] > .02:
            tr = P((120,196,255), .9); c.drawOval(skia.Rect.MakeXYWH(x-rx*.35, y+ry*(.85), rx*.7, (.25+.5*st['tears'])*R), tr)
    if not spec.get('hood') or True:
        for n, s in (('l', -1), ('r', 1)):
            x, y, rx, ry = E[n]; w = .20 if s*st['yaw'] > .3 else .25
            by = y - .375*max(1, ez*.93) - .165 - st['brow']*.42 - (st['browd']*.55 if s == (1 if st['yaw'] > 0 else -1) else 0) + (st['lid'] > .3)*.02
            a = st['browa']*.30; cur = st['browc']*.115
            x1, x2 = (x - w)*R, (x + w)*R        # inner end is toward the nose
            inner = x2 if s < 0 else x1; outer = x1 if s < 0 else x2
            p = skia.Path(); p.moveTo(outer, (by - a*.55 + .02)*R); p.quadTo(x*R, (by - cur*1.5)*R, inner, (by + a)*R)
            if st['browa'] > .25 : p.lineTo(inner + (.02 if s < 0 else -.02)*R, (by + a - .085*min(1, st['browa']*2))*R)
            c.drawPath(p, P(shade(spec['hairc'], st) if spec.get('wrinkles') else INK, 1, (.060 if not spec.get('wrinkles') else .075)*R))
    if spec.get('wrinkles'):
        y = st['yaw']*.2
        for dx, dy, w in ((-.72, .22, .12), (.68, .22, .12), (-.02, -.74, .3), (.02, -.82, .2)): c.drawArc(skia.Rect.MakeXYWH((dx+y-w/2)*R, dy*R, w*R, .09*R), 200, 140, False, P(INK, .5, .028*R))
    if not spec.get('beard') and st['zipm'] < .01: _mouth(c, st, R)

def _lashes(c, x, y, rx, ry, s, R, closed=False):
    for a in (18, 40, 62):
        an = D(a); d = 1 if not closed else -.6
        x1, y1 = x+s*math.cos(an)*rx, y-math.sin(an)*ry*d; c.drawLine(x1, y1, x1+s*math.cos(an)*.12*R, y1-math.sin(an)*.12*R*d, P(INK, 1, .045*R))

def _glasses(c, st, R):
    E = _eyes_geo(st)
    for n in 'lr':
        x, y, rx, ry = E[n]; r = max(rx, ry)*1.12; o = skia.Rect.MakeLTRB((x-rx*1.18)*R, (y-r)*R, (x+rx*1.18)*R, (y+r)*R); c.drawOval(o, P((200,225,255), .16)); c.drawOval(o, P(INK, 1, .06*R))
    a, b = E['l'], E['r']; c.drawLine((a[0]+a[2]*1.18)*R, a[1]*R, (b[0]-b[2]*1.18)*R, b[1]*R, P(INK, 1, .06*R))

def _mouth(c, st, R, my0=None):
    y = st['yaw']; mx = y*.27; my = (.50 if my0 is None else my0) + st['pitch']*.16; sm = st['smile']; o = max(0., st['mo'])
    w = lerp(.20, .40, st['mw']) * (1 + .18*max(0, sm)) * (1-.45*st['mround']); sk = st['mskew']*.09*(1 if y >= 0 else -1)
    lw = .050*R; lx, rx = mx-w, mx+w; cu = sm*.15
    if st['grin'] > .5 and o < .16:   # clenched-teeth grin
        h = .13+.05*abs(sm); p = skia.Path(); p.moveTo(lx*R, (my-cu*.8)*R); p.quadTo(mx*R, (my+cu*.35)*R, rx*R, (my-cu*.8-sk)*R)
        p.quadTo((rx+.02)*R, (my+h*.6)*R, (mx+w*.5)*R, (my+h+cu*.5)*R); p.quadTo(mx*R, (my+h+cu*.8)*R, (mx-w*.6)*R, (my+h+cu*.4)*R); p.quadTo((lx-.02)*R, (my+h*.5)*R, lx*R, (my-cu*.8)*R); p.close()
        c.drawPath(p, P((250,250,248))); c.save(); c.clipPath(p, True); c.drawLine((lx-.1)*R, (my+h*.42)*R, (rx+.1)*R, (my+h*.42-sk*.4)*R, P(INK, .85, .026*R))
        for k in (-.5, 0, .5): c.drawLine((mx+w*k)*R, (my-.2)*R, (mx+w*k)*R, (my+.4)*R, P(INK, .35, .02*R))
        c.restore(); c.drawPath(p, P(INK, 1, lw)); return
    if o < .07:
        p = skia.Path(); p.moveTo(lx*R, (my-cu*.7+(sk if sk < 0 else 0))*R); p.quadTo(mx*R, (my+cu*1.35)*R, rx*R, (my-cu*.7-(sk if sk > 0 else 0))*R); c.drawPath(p, P(INK, 1, lw))
        if abs(sm) > .3 and sm > 0:
            ex = rx if y >= 0 else lx; d = 1 if y >= 0 else -1; c.drawLine((ex-.02*d)*R, (my-cu*.7-sk-.045)*R, (ex+.035*d)*R, (my-cu*.7-sk+.03)*R, P(INK, 1, lw*.8))
        c.drawLine((mx-.05)*R, (my+.10+max(0, cu)*.75)*R, (mx+.06)*R, (my+.10+max(0, cu)*.75)*R, P(INK, .75, .026*R)); return
    h = .10 + o*.42; rd = st['mround']
    top = my - .04 - o*.10; tl = top + (.02 - cu*.55); p = skia.Path(); s = 1 if y >= 0 else -1
    if rd > .45: p.addOval(skia.Rect.MakeLTRB((mx-w)*R, (top-.02)*R, (mx+w)*R, (top+h)*R))
    else:
        p.moveTo(lx*R, (tl+sk)*R); p.cubicTo((mx-w*.4)*R, (top-.05+cu*.35)*R, (mx+w*.4)*R, (top-.05+cu*.35)*R, rx*R, (tl-sk)*R)
        bl = top + h*(.92 if sm > -.1 else 1.0); wb = .80 if sm > 0 else .92
        p.cubicTo((mx+w*1.02)*R, (tl+h*.55)*R, (mx+w*wb*.75)*R, bl*R, (mx+.02)*R, (bl+max(0, cu)*.25)*R); p.cubicTo((mx-w*wb*.75)*R, bl*R, (mx-w*1.02)*R, (tl+h*.55)*R, lx*R, (tl+sk)*R); p.close()
    c.drawPath(p, P((14,8,12))); c.save(); c.clipPath(p, True)
    if o > .22 or st['tongue'] > .1: c.drawOval(skia.Rect.MakeXYWH((mx-w*.62-.05*s)*R, (top+h*.66-st['tongue']*.05)*R, w*1.15*R, h*.62*R), P((214,108,104)))
    th = min(.10, .045+h*.16) + st['teeth']*.03
    if rd < .5: c.drawRect(skia.Rect.MakeLTRB((mx-w*.72)*R, (top-.12)*R, (mx+w*.72)*R, (top+th*.9+cu*.1)*R), P((250,250,248)))
    if st['teeth'] > .5: c.drawRect(skia.Rect.MakeLTRB((mx-w*.8)*R, (top+h-.07)*R, (mx+w*.8)*R, (top+h+.1)*R), P((250,250,248)))
    c.restore(); c.drawPath(p, P(INK, 1, lw))

def _sweat(c, st, R, t):
    s = -1 if st['yaw'] > 0 else 1
    for i in range(3):
        u = (t*1.4+i*.37) % 1; x = s*(.62+.12*i)*R; y = (-.75+.35*i+u*.5)*R; a = min(1, 4*u)*min(1, 4*(1-u))*st['sweat']
        p = skia.Path(); p.moveTo(x, y-.13*R); p.cubicTo(x+.10*R, y, x+.08*R, y+.09*R, x, y+.09*R); p.cubicTo(x-.08*R, y+.09*R, x-.10*R, y, x, y-.13*R); c.drawPath(p, P((140,206,255), a)); c.drawPath(p, P((40,90,150), a, .02*R))

def draw(c, spec, st, t=0., lag=0., shadow=None, fg=None):
    """shadow=(dx, dy, alpha): direction a long ground shadow is thrown, per px of body height."""
    J = joints(st)
    c.save(); c.translate(st['x']+st['ox'], st['y']+st['oy'])
    if shadow and st['shadow'] > .02 and st['alpha'] > .5:
        dx, dy, a = shadow; R = J['R']
        p = skia.Paint(AntiAlias=True); 
        k = P((22,14,8), .30*st['shadow']); k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .14*R)); c.drawOval(skia.Rect.MakeXYWH(-1.0*R, -.16*R, 2.0*R, .34*R), k)
        lay = skia.Paint(ColorFilter=skia.ColorFilters.Blend(col((10,8,20)), skia.BlendMode.kSrcIn), ImageFilter=skia.ImageFilters.Blur(.045*R, .045*R)); lay.setAlphaf(a*st['shadow'])
        H = min(9*R, -J['headc'][1]+R)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-14*R, -9*R, 14*R, 9*R)); c.saveLayer(None, lay)
        m = skia.Matrix(); m.setAll(1, -dx, 0, 0, -dy, 0, 0, 0, 1); c.concat(m)
        body(c, dict(hair='none', **WHITE), st, J)
        c.drawCircle(*J['headc'], J['R'], P(INK)); c.restore(); c.restore()
    if st['alpha'] < .995: q = skia.Paint(); q.setAlphaf(st['alpha']); c.saveLayer(None, q)
    if st['rot']:
        c.rotate(st['rot'], 0, J['hip'][1] if st['legs'] < 2 else J['neck'][1])
    if st['rim'] > .05 and not spec.get('suit'):   # faint warm edge so black limbs read against night backgrounds
        rl = skia.Paint(ColorFilter=skia.ColorFilters.Blend(col((255,214,150)), skia.BlendMode.kSrcIn)); rl.setAlphaf(.26*st['rim'])
        c.saveLayer(None, rl); c.translate(st['lside']*.030*J['R'], -.012*J['R']); body(c, dict(hair='none', **WHITE), st, J); c.restore()
    body(c, spec, st, J); 
    head(c, spec, st, J, lag, t)
    # hands that are raised in front of the face must be redrawn above the head
    for n, s in (('l', -1), ('r', 1)):
        hx, hy = J['h'+n]
        if math.hypot(hx-J['headc'][0], hy-J['headc'][1]) < 1.35*J['R'] and not spec.get('suit'): arm(c, spec, st, J, n, s)
    if st['alpha'] < .995: c.restore()
    c.restore(); return J

def state(*over, **k):
    st = dict(BASE)
    for o in over: st.update(POSES.get(o) or FACES.get(o) if isinstance(o, str) else o)
    st.update(k); return st

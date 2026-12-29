from kit import *
G = 1345
def build():
    e = Episode(2, "Every Excuse Makes Him Smaller"); e.bed('room', -34); e.play('bounce', -21, seed=1); opener(e, e.title)
    def grownups(s, main=True, **k):
        b = s.add('boss', 'cross', 'annoyed', x=300, y=G, yaw=1., py=.1); m = s.add('main', 'idle', 'nervous', x=740, y=G, yaw=-1.); return b, m
    small = pr.meter
    s = e.shot('office', cam(1.12, 540, 980)); b, m = grownups(s); m.tr.base['x'] = 1240; m.walk(dur=.95, side=True, speed=1.1); m.do(at=0, dur=.95, x=740, ease='out'); s.move(dur=2.2, z=1.22, y=960); b.do('lookdown' if False else 'hips', at=.7); e.wait(.95); e.say('b1', b, gap=.12)
    s = e.shot('office', cam(1.42, 640, 900)); b, m = grownups(s); m.do('shrug', 'grin', at=.1); s.move(dur=1.2, z=1.5); e.say('m1', m, gap=.05); e.hush()
    def poink(m, s, size, h0, h1, y=None, dur=.32, txt=True):
        g = e.t; m.do('shock', 'panic', at=.02, dur=.1); m.do(at=0, dur=.1, sqx=1.25, sqy=1.2, ease='out'); m.do(at=.1, dur=dur, s=size, ease='back'); m.do(at=.12, dur=.4, sqx=1, sqy=1, ease='elastic'); e.sfx('shrink', dur=.42, gain=-3); e.sfx('pop', at=.36, gain=-2); s.shake(10, at=.1, dur=.35); e.overlay(small([(g+.08, h0), (g+.42, h1)], cc=(120,226,255)), t0=g, dur=1.35); s.prop(pr.burst(m.tr.base['x'], G-200, g+.1, 14, 260, (180,230,255)), 2)
    s = e.shot('office', cam(1.12, 540, 980)); b, m = grownups(s); poink(m, s, .55, 5.583, 3.1); e.overlay(pr.impact('POINK!', 760, 660, 150, (120,226,255), 8, .7), dur=.7); b.do('confused', at=.3, py=.6); m.do('lookdown', 'confused', at=.6, py=.8); e.play('bounce', -21, seed=2, at=.5); e.wait(1.05); b.do('hips', 'suspicious', at=.0, py=.5); e.say('b2', b, gap=.1)
    s = e.shot('office', cam(1.75, 640, 1090)); b, m = grownups(s); m.tr.base['s'] = .55; b.tr.base['py'] = .6; m.do('phoneR' if False else 'talk1', 'nervous', at=0, py=-.6); e.say('m2', m, gap=.04)
    poink(m, s, .20, 3.1, 1.15); s.move(at=.15, dur=.5, z=2.0, x=700, y=1210); e.wait(.85)
    s = e.shot('office', cam(1.3, 600, 980)); b, m = grownups(s); m.tr.base['s'] = .20; b.tr.base.update(py=.8); f = s.add('friend', 'pointL', 'shock', x=1180, y=G+20, yaw=-1, py=.7); f.do(at=0, dur=.35, x=900, ease='back'); e.sfx('whoosh', gain=-14, dur=.25); m.do('worried', at=.2, py=-.8, yaw=.2, px=.3); f.do('headgrab', at=1.2, yaw=-.4); e.wait(.2); e.say('f1', f, gap=.15)
    s = e.shot('office', cam(1.6, 330, 850)); b, m = grownups(s); m.tr.base['s'] = .20; b.tr.base.update(py=.8); b.do('pointDown', 'angry', py=.8, at=.05); s.move(dur=1.3, z=1.72); e.say('b3', b, gap=.08)
    s = e.shot('office', cam(3.0, 740, 1255)); b, m = grownups(s); m.tr.base['s'] = .20; m.do('shrug', 'grin', at=.05, py=-.7, yaw=-.5); e.wait(.25); e.say('m3', m, gap=.03); poink(m, s, .035, 1.15, .06); e.wait(.8); e.hush()
    s = e.shot('office', cam(1.5, 330, 900)); b = s.add('boss', 'pointDown', 'deadpan', x=300, y=G, yaw=.6, py=.95); e.say('b4', b, gap=.2)
    # ── ant's-eye view ──
    s = e.shot('floormacro', cam(1.05)); m = s.add('main', 'lookdown', 'terror', x=560, y=1400, s=.62, yaw=0, px=0, py=-.8); bigf = s.add('boss', 'idle', x=-60, y=1290, s=5.2, z=-1, yaw=1); s.move(dur=2.4, z=1.35, x=560, y=1180); e.play('sneak', -21, seed=7); m.do(at=.5, px=-.8, yaw=-.5); m.do(at=.9, px=.8, yaw=.5); e.wait(1.1); m.do('sad', at=-.1, yaw=0, px=0, py=0); e.say('m4', m, gap=.2)
    s = e.shot('office', cam(1.5, 560, 820)); gr = s.add('granny', 'mugL', 'happy', x=560, y=G, yaw=-.6); gr.do('shock', at=.3, py=.9, dur=.1); gr.do('panic', at=.35, lh=7); s.shake(10, at=.35); s.prop(pr.fallmug(430, 850, e.t+.45, 90, 1e9, -30, -260), 1); s.prop(pr.splash(430, 850, e.t+.45), 1); e.sfx('glass', at=1.0, gain=-8, k='mug', n=18); gr.do('armsup', 'angry', at=.95, rh=3, py=.9); e.wait(.35); e.say('g1', gr, gap=.12)
    s = e.shot('floormacro', cam(1.05)); m = s.add('main', 'panic', 'terror', x=250, y=1420, s=.62, yaw=1.); m.walk(dur=9, side=True, speed=2.); e.play('tension', -21, dur=3.6); t0 = e.t
    m.do(at=.0, dur=1.0, x=760, ease='io'); m.do(at=1.05, yaw=-1, dur=.08); m.do(at=1.05, dur=1.0, x=300, ease='io'); m.do(at=2.1, yaw=1, dur=.08); m.do(at=2.1, dur=.9, x=620, ease='out')
    for i, (tt, x) in enumerate(((.55, 330), (1.5, 800), (2.45, 210))):
        s.prop(lambda c, t, tt=tt+t0, x=x: newspaper(c, x, 1450-2200*max(0, 1-(t-tt+.22)/.2)**2 if t < tt+.25 else 1450-2600*((t-tt-.25)/.3)**2, 1.5, 4) if tt-.2 < t < tt+.55 else None, 2); e.sfx('bugslap', at=tt-.13, gain=1); s.shake(34, at=tt, dur=.4); s.prop(pr.dust(x, 1450, t0+tt, 14, 1.2), 2); m.do(at=tt, dur=.12, oy=-90, ease='out'); m.do(at=tt+.12, dur=.18, oy=0, ease='in')
    e.wait(.55); e.say('m5', m, gap=.35); 
    s = e.shot('office', cam(1.7, 560, 850)); f = s.add('friend', 'pointDown', 'worried', x=520, y=G, yaw=.3, py=.9); f.do('stop', 'angry', at=.35, py=.9); e.say('f2', f, gap=.1)
    s = e.shot('office', cam(3.4, 740, 1290)); m = s.add('main', 'openR', 'angry', x=740, y=G, s=.10, yaw=-.2, px=0, py=-.6); e.say('m6', m, gap=.0)
    def grow(m, s, size, h0, h1): g = e.t; m.do('happy', 'armsup', at=.08, dur=.15); m.do(at=0, dur=.1, sqx=1.2, sqy=.8); m.do(at=.1, dur=.6, s=size, ease='elastic'); m.do(at=.1, dur=.5, sqx=1, sqy=1, ease='elastic'); e.sfx('stretch', dur=.45, gain=-6); e.sfx('boing', at=.12, gain=-5); s.shake(12, at=.12); e.overlay(small([(g+.08, h0), (g+.5, h1)]), t0=g, dur=1.2)
    grow(m, s, .5, .3, 2.8); s.move(at=.1, dur=.5, z=1.75, y=1130, x=700); e.play('bounce', -21, seed=5); e.wait(.7); m.do('talk2', 'cringe', yaw=-.3, squint=0); e.say('m7', m, gap=.0)
    s = e.shot('office', cam(1.2, 540, 960)); b, m = grownups(s); m.tr.base['s'] = .5; f = s.add('friend', 'idle', 'happy', x=985, y=G+16, s=.94, yaw=-1.); grow(m, s, 1., 2.8, 5.583); m.do('shrug', 'sad', at=.75, yaw=-1); e.wait(.55); e.say('m8', m, gap=.3)
    s = e.shot('office', cam(1.6, 330, 850)); b, m = grownups(s); b.do('thumbR', 'happy', at=0, blush=.3); s.move(dur=2.6, z=2.1, y=780); e.say('b5', b, gap=.55); e.hush(); b.do('idle', 'deadpan', at=-.45); e.say('b6', b, gap=.15); e.sfx('wah', at=-.2, gain=-9)
    # ── the last excuse ──
    s = e.shot('street_day', cam(1.12, 540, 980)); e.bed('day', -30); f = s.add('friend', 'idle', 'happy', x=360, y=G, yaw=1.); m = s.add('main', 'idle', 'sad', x=740, y=G, yaw=-1., lside=-1.); drop = [1e9]
    def box(c, t): y = G-470+min(346, 1500*max(0, t-drop[0]-.1)**2); rr(c, 662, y, 168, 124, 8, (196,150,96), 7); c.drawLine(746, y, 746, y+124, P(INK, .4, 5)); rr(c, 694, y+48, 40, 28, 4, (240,236,226), 4)
    s.prop(box, 2); m.do(la1=30, la2=-60, ra1=-30, ra2=60); f.walk(dur=1.2); m.walk(dur=1.2); s.move(dur=2.4, z=1.2); e.play('sneak', -21, seed=3); e.wait(1.1); f.do('openR', at=0); e.say('f3', f, gap=.12); m.do('grin', at=-.05, yaw=-.6); e.say('m9', m, gap=.0); e.hush()
    g = e.t; drop[0] = g; m.do(at=0, dur=.08, sqx=1.3, sqy=1.2); m.do('shock', at=0, dur=.06); m.do(at=.08, dur=.14, s=.012, ease='in'); e.sfx('pop', at=.16, gain=1, f=620); e.sfx('thud', at=.6, gain=-6); s.prop(pr.poof(745, G-90, g+.18, .8), 2); f.do('confused', at=.3, py=.2); f.do('worried', at=.8, py=.9, tilt=10); e.wait(1.25); f.do(at=.1, yaw=.4); e.say('f4', f, gap=.3)
    s = e.shot('street_day', cam(1.02)); s.macro = (3.0, 470, 1015); s.dof = 2.2; m = s.add('main', 'headgrab', 'terror', x=560, y=1420, s=.55, yaw=0, px=0, py=-.95, sweat=1); big = s.add('friend', x=1090, y=1210, s=9.5, z=2, lfx=-.62, rfx=1., lfy=.62, lfr=-4, ltoe=-1.4); big.pulse('lfy', .035, dur=5, freq=1.2); s.prop(lambda c, t: c.drawOval(skia.Rect.MakeXYWH(140, 1360, 860, 130), P((0,0,0), .30)), -1); s.move(dur=3.2, z=1.28, x=560, y=1200); e.play('tension', -20, dur=3.4); m.do('stop', at=.35, yaw=-.2); e.wait(.35); e.say('m10', m, gap=.12); big.do(at=0, dur=.16, lfy=-.1, ease='in'); e.wait(.13)
    return black(e, s, ('thud', 'boom'), .5)

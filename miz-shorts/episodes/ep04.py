from kit import *
G = 1345
def build():
    e = Episode(4, "Everything He Says Happens Literally"); e.bed('day', -29); e.play('bounce', -21, seed=11); opener(e, e.title)
    def two(z=1.1, y=980, x=540, fx=330, mx=720): s = e.shot('street_day', cam(z, x, y)); f = s.add('friend', 'idle', 'happy', x=fx, y=G, yaw=1.); m = s.add('main', 'idle', 'sad', x=mx, y=G, yaw=-1., lside=-1.); return s, f, m
    s, f, m = two(1.28, 1000); f.walk(dur=3.4); m.walk(dur=3.6); s.move(dur=3.6, z=1.08, y=960); e.wait(.3); f.do('openR', at=0); e.say('f1', f, gap=.12); m.do('shrug', 'annoyed', at=.1, yaw=-.4); m.do('facepalm', 'sad', at=1.5); e.say('m1', m, gap=.02); e.hush()
    s, f, m = two(1.0, 960, fx=190, mx=560); g = e.t; H0 = 880; s.prop(lambda c, t: beast(c, H0, G+20, 1.18, t, 'horse', flip=True, chew=1) if t > g+.12 else None, 0); s.prop(pr.poof(H0, G-280, g+.08, 2.1), 1); e.sfx('poof', gain=1); e.sfx('neigh', at=.3, gain=-4); f.do('shock', 'panic', at=.15); m.do('shock', at=.15, yaw=1, px=.8); s.shake(18, at=.08); e.overlay(pr.impact('NEIGH!', 740, 560, 150, (255,214,60), 8, 1.), t0=g+.35); e.wait(1.5); e.play('sneak', -21, seed=2); f.do('pointR', 'confused', at=0); m.do('confused', 'idle', at=.4, yaw=.8); e.say('f2', f, gap=.12); m.do('shrug', 'worried', at=0, yaw=-.4); m.do('annoyed', 'openL', at=.9); e.say('m2', m, gap=.0); e.hush()
    # ── cats & dogs ──
    s, f, m = two(1.0, 960, fx=300, mx=660); s.prop(lambda c, t: beast(c, 1000, G+30, 1., t, 'horse', flip=True), 0); g = e.t; R = random.Random(5); AN = [(R.uniform(40, 1040), R.uniform(0, 2.6), R.choice(['cat', 'dog']), R.uniform(-260, 260), i, R.uniform(.75, 1.15), R.uniform(G-60, G+330)) for i in range(38)]
    def rain(front):
        def fn(c, t):
            for x, d, k, sp, i, z, fl in AN:
                if (i % 2 == 0) != front: continue
                u = t-g-.2-d
                if u < 0: continue
                y = -160+1500*u+500*u*u
                if y < fl: critter(c, x, y, z, t, k, sp*u, seed=i)
                else: v = u-((-1500+math.sqrt(1500**2+2000*(fl+160)))/1000); hop = 90*abs(math.sin(min(v, .7)/.7*math.pi*2))*max(0, 1-v/.7); dr = (1 if i % 4 < 2 else -1)*max(0, v-.7)*330; critter(c, x+dr, fl-hop, z, t, k, 0, seed=i)
        return fn
    s.prop(rain(False), -1); s.prop(rain(True), 2); s.prop(lambda c, t: pr.drift_clouds(c, t, 150, 7, 2.2, min(.95, (t-g)*3), (92,98,120), 5, 20), -2); e.sfx('boom', at=.0, gain=-6); m.do('terror', 'headgrab', at=.4); f.do('terror', 'crouch', at=.5, la1=60, la2=200, ra1=-60, ra2=-200)
    for i, (x, d, k, *_r) in enumerate(AN[:26]): e.sfx('meow' if k == 'cat' else 'bark', at=.55+d, gain=-11-(i % 3)*2, pan=(x-540)/600, f=(480+37*(i % 7)) if k == 'cat' else 240+30*(i % 5)); e.sfx('thud', at=1.0+d, gain=-15)
    s.shake(8, at=.8, dur=3); s.move(dur=3, z=1.1); e.play('epic', -21, dur=3.0); e.wait(1.75); f.do('panic', 'terror', at=0, hipy=0, lfx=-.36, rfx=.36, lean=0); f.do('pointR', 'angry', at=.7, ra1=-80, ra2=-95); e.say('f3', f, gap=.12)
    # ── sealed ──
    s, f, m = two(1.7, 850, 690); m.do('stop', 'nervous', at=0, yaw=-.3, px=0); e.say('m3', m, gap=.0); e.hush(); e.sfx('zip', gain=1); m.do(at=0, dur=.36, zipm=1., ease='lin'); m.do('shock', at=.3, px=0); s.move(dur=.5, z=2.2, x=715, y=800); m.do(at=.5, py=.8); e.wait(.95); m.do('panic', 'terror', at=0); m.pulse('tilt', 14, dur=1.2, freq=6); e.sfx('gulp', at=.1, gain=-4); e.sfx('gulp', at=.4, gain=-4); e.wait(.6)
    s, f, m = two(1.35, 900); m.tr.base['zipm'] = 1.; m.tr.base.update(rig.FACES['annoyed']); m.do('cross', at=.0); f.do('hips', 'happy', at=0); f.do('laugh', at=.3); e.play('lounge', -20); e.say('f4', f, gap=.35); f.do('worried', 'pointR', at=-.2, rh=0); e.sfx('zip', at=.0, gain=-3); m.do(at=0, dur=.3, zipm=0., ease='lin'); e.wait(.32); e.hush(); m.do('panic', 'terror', at=0, yaw=-.2, px=0); e.say('m4', m, gap=.0)
    # ── losing it ──
    s, f, m = two(1.35, 860, 640); g = e.t; e.sfx('pop', gain=2, f=260); e.sfx('boing', at=.05, gain=-4); m.do('deadpan', 'idle', at=.05, px=0, yaw=0, lid=.2, pup=.6); m.do(at=.3, tongue=1., mo=.35, smile=.4); f.do('shock', 'panic', at=.1)
    def br(c, t):
        u = t-g
        if u < .5: brain(c, 720+60*u, 560-900*u+1900*u*u, 1.05, t, 0)
        else: brain(c, 750+max(0, u-.75)*560, min(G+40, 560-900*u+1900*u*u) if u < 1.2 else G+40, 1.05, t, 1 if u > .75 else 0)
    s.prop(br, 2); s.prop(pr.burst(720, 620, g, 16, 260, (255,170,190)), 2); s.move(at=.3, dur=.6, z=1.02, y=960, x=560); [e.sfx('step', at=.9+i*.14, gain=-6, k=i) for i in range(8)]; f.do(at=.5, py=.7, yaw=1); e.wait(1.25); f.do('pointR', 'angry', at=0); f.do(at=.15, x=1300, dur=.8, ease='in'); f.walk(at=.1, dur=1., side=True, speed=2.); e.say('f5', f, gap=.0); e.sfx('whoosh', at=-.4, gain=-9); e.wait(.35)
    s = e.shot('street_day', cam(1.05)); t1 = e.t; f = s.add('friend', 'armsup', 'angry', x=-450, y=G, yaw=1.); f.walk(dur=1.4, side=True, speed=2.4); f.do(at=0, dur=1.35, x=1500, ease='lin'); s.prop(lambda c, t: brain(c, 40+(t-t1)*1150, G+30, 1., t, 1), 1); e.play('epic', -20, dur=1.5); [e.sfx('step', at=i*.11, gain=-6, k=i) for i in range(12)]; e.wait(1.15)
    s, f, m = two(1.5, 880, 540); m.tr.base.update(rig.FACES['deadpan']); m.tr.base.update(mo=.35, tongue=1., smile=.4, pup=.6, yaw=0, px=0); f.tr.base.update(rig.POSES['armsup']); f.tr.base.update(rig.FACES['angry']); f.tr.base.update(x=430); s.prop(lambda c, t: brain(c, 580, 760, .8, t, .4) if t < T1 else None, 2); T1 = e.t+.45; f.do(at=.3, dur=.15, ra1=-100, ra2=-60, x=500); e.sfx('slap', at=.44, gain=2); e.sfx('ding', at=.5, gain=-6); s.shake(18, at=.45); m.do('shock', at=.46, dur=.08, mo=0, tongue=0, sqx=1.15, sqy=.85); m.do('confused', at=.8, sqx=1, sqy=1, yaw=-.6); f.do('idle', 'annoyed', at=.75, x=330); e.wait(1.2)
    # ── a million bucks ──
    s, f, m = two(1.22, 940); f.do('talk1', 'worried', at=0, yaw=1); f.do('pointUpR', at=1.5); e.play('sneak', -22, seed=6); m.do('chin', 'neutral', at=1.0); s.move(dur=5, z=1.4, y=900); e.say('f6', f, gap=.35); m.do('love', 'openL', at=-.2, yaw=.2, px=0, py=-.5); e.say('m5', m, gap=.25); m.do('happy', at=0, yaw=-1); f.do('hips', 'happy', at=0); e.say('f7', f, gap=.0); e.hush()
    e.sfx('stampede', at=.1, dur=4.6, gain=-1); s.shake(5, at=.25, dur=4.); s.shake(9, at=1.2, dur=3); f.do('neutral', at=.5); m.do('neutral', at=.55); e.wait(.9); f.do(at=0, py=.7); m.do(at=0, py=.7); e.wait(.55); f.do('worried', at=-.1, yaw=.6, py=0); s.move(dur=1.6, z=1.9, x=520, y=800); e.say('f8', f, gap=.35); m.do('nervous', at=-.3, yaw=0, px=0, sweat=1); e.wait(.3); m.do('terror', at=-.1, px=0); e.say('m6', m, gap=.05)
    s = e.shot('street_day', cam(1.02)); g = e.t; f = s.add('friend', 'panic', 'terror', x=330, y=G+20, yaw=.2, z=1); m = s.add('main', 'panic', 'terror', x=720, y=G+20, yaw=-.2, z=1); f.walk(speed=2.6); m.walk(speed=2.6); [a.do(at=0, dur=1.5, s=1.5, y=1720, ease='in') for a in (f, m)]; D_ = sorted([(random.Random(i).uniform(.02, 1), random.Random(i+99).uniform(-1, 1), i) for i in range(64)])
    def herd(c, t):
        u = t-g; o = sorted((((d+u*.62) % 1.15 if u > d*.5 else d*.2), x, i) for d, x, i in D_)
        for q, x, i in o: k = q**2.0; beast(c, 545+x*(60+900*k), 1072+k*760, .07+.95*k, t, 'deer', 1, flip=i % 2 == 0, seed=i)
    s.prop(herd, 0); s.prop(lambda c, t: [c.drawCircle(545+random.Random(i).uniform(-1, 1)*(140+700*(t-g)), 1120+random.Random(i+7).uniform(0, 300)*(t-g), 50+90*(t-g), P((214,196,160), .35)) for i in range(16)], -1); e.play('epic', -18, dur=2.4); s.shake(22, dur=3); s.move(dur=1.7, z=1.2, y=1050); e.overlay(pr.meter([(g, 4), (g+1.6, 1e6)], label='BUCKS', fmt=lambda v: f'{int(v):,}'), t0=g, dur=2.2); e.wait(1.75)
    return black(e, s, ('boom', 'neigh'), .6)

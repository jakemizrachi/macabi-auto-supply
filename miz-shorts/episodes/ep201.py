from lift import *
def build():
    e = start(201, "Never Press Floor 0"); L = e.L; L.set('1', at=-1); e.play('lounge', -21, seed=3)
    # cold open: the button
    s = e.shot('brass', cam(1.04, 540, 960)); s.prop(panel(), 1); s.move(dur=2.4, z=1.22, y=1050); e.wait(.15); e.say('z1', None, gap=.08)
    s = ride(e); j, b, z = trio(s, (270, 540, 810), R_, faces=('smug', 'nervous', 'suspicious')); j.do('chin', at=.1); b.do('stop', 'worried', at=.1); s.move(dur=4, z=1.26, y=1060); e.say('b1', b, gap=.08); j.do('pointR', 'grin', at=0); e.say('j1', j, gap=.02); e.hush()
    b.do('panic', 'terror', at=0, yaw=-1, dur=.15); z.do('stop', 'shock', at=0, dur=.15); s.punch(.1); e.say('b2', b, adv=False); e.say('z2', z, gap=.05)
    # press
    s = e.shot('brass', cam(1.35, 540, 1150)); t = e.t+.95; s.prop(panel(t), 1); s.prop(finger(e, 540, 1190, t, hold=.4, wiggle=1.), 2); e.sfx('tick', at=.25, gain=-6); e.sfx('tick', at=.55, gain=-6); e.sfx('click', at=.95, gain=4); e.sfx('buzz', at=1.0, gain=-3); s.shake(12, at=.95); s.move(at=.95, dur=.2, z=1.5); e.overlay(pr.flash(.35, (255,60,40), .55), t0=t); e.wait(1.55)
    s = ledshot(e, 'l1', 2.2, gap=.25); L.set('0', at=-3); e.overlay(flicker(2, .6), t0=s.t0, dur=e.t-s.t0)
    s = ride(e, cam(1.3, 540, 1010)); j, b, z = trio(s, (270, 540, 810), R_, faces=('confused', 'terror', 'shock'), yaw=(1, .2, -1)); [a.do(at=.05, py=-.9, pitch=-.4) for a in (j, b, z)]; e.say('j2', j, gap=.1)
    s = ledshot(e, 'l2', 2.5, gap=.25)
    # the drop
    s = ride(e, cam(1.12, 540, 1050)); A = trio(s, (260, 540, 820), R_, faces=('worried', 'terror', 'worried'), yaw=(1, .1, -1)); e.wait(.3); drop(e, s, A, dur=5.0, amp=12); e.play('tension', -18, dur=5.); L.spin(0, 4000000, at=.1, dur=4.6); e.say('b3', A[1], at=.1, adv=False); e.wait(1.35)
    s2 = e.shot('shaft', cam(1.0)); s2.prop(fallshaft(e, 3), 1); s2.shake(14, dur=1.6); e.overlay(pr.speedlines(e.t, 1.3, up=True, n=40, a=.7), dur=1.3); e.wait(1.25)
    s = ride(e, cam(1.3, 600, 1000)); A = trio(s, (240, 540, 830), R_-170, faces=('terror', 'terror', 'angry'), poses=('fly', 'fly', 'fly'), yaw=(1, .1, -1)); s.falling.append((e.t, e.t+3)); [a.pulse('rot', 14*(1 if i % 2 else -1), dur=6, freq=.9) for i, a in enumerate(A)]; s.shake(12, dur=3); e.say('z3', A[2], gap=.1); [a.do(at=0, dur=.12, y=R_, ease='in') for a in A]; [a.do('idle', 'cringe', at=.12, dur=.4, ease='elastic') for a in A]; e.hush(); e.sfx('thud', at=.08, gain=2); s.shake(30, at=.08); e.wait(.5)
    s = ledshot(e, 'l3', 2.2, gap=.0); L.set('4,000,000', at=-3); e.sfx('lift', at=-.2, gain=-5)
    # moon
    e.bed('space', -25, dur=5.2); s = e.shot('moon', cam(1.08, 540, 1010)); k = Cab(e, s, 690, 1430, .72); A = trio(s, (550, 690, 830), 1420, z=-2, sc=.68, faces=('neutral',)*3, yaw=(-1, -1, -1)); a = s.add('astro', 'mugR', 'deadpan', x=230, y=1560, yaw=1., px=.7, z=1); k.doors(1, at=.15, dur=.6); [q.do('shock', at=.6+.06*i, dur=.12) for i, q in enumerate(A)]; e.wait(1.6); a.do(at=-.2, yaw=.9); e.say('a1', a, gap=.45); k.doors(0, at=0, dur=.55); e.wait(.75)
    # negotiations
    s = ride(e, cam(1.2, 540, 1050)); j, b, z = trio(s, (270, 540, 810), R_, faces=('shock', 'sad', 'annoyed'), yaw=(1, 0, -1)); b.do('armsup', 'terror', at=.05, py=-.8); e.play('lounge', -23, seed=5); e.say('b4', b, gap=.08); L.say('l4', gap=.1); z.do('hips', 'suspicious', at=0, py=-.8); s.move(dur=1.2, z=1.35, x=640, y=1010); e.say('z4', z, gap=.25); e.hush()
    s = ledshot(e, 'l5', 2.7, gap=.45); L.set('∞' if False else 'YES', at=-.9)
    s = ride(e, cam(1.2, 540, 1050)); j, b, z = trio(s, (270, 540, 810), R_, faces=('confident', 'worried', 'annoyed')); j.do('shrug', at=.3); j.do('thumbR', 'grin', at=1.7); e.play('bounce', -22, seed=6); e.say('j3', j, gap=.1); L.set('700', at=.1); e.sfx('lift', gain=-6); L.say('l6', gap=.05); b.do('happy', 'armsup', at=.05, yaw=.3); s.move(dur=1.4, z=1.42, y=1000); e.say('b5', b, gap=.0); e.hush()
    # groceries
    e.bed('room', -26, dur=6); s = e.shot('market', cam(1.06, 540, 990)); e.overlay(flicker(5, .55), dur=5); k = Cab(e, s, 540, 1300, .74); A = trio(s, (400, 540, 680), 1290, z=-2, sc=.70, faces=('happy', 'happy', 'neutral'), yaw=(1, 0, -1)); H = [s.add(w, 'idle', 'deadpan', x=x, y=y, s=q, yaw=yw, z=1+i*.1, lid=.4, tilt=ti) for i, (w, x, y, q, yw, ti) in enumerate((('zombie', 130, 1440, .98, -1, -12), ('zombie2', 940, 1450, 1., 1, 12), ('zombie3', 270, 1390, .82, 1, 14), ('zombie4', 810, 1400, .84, -1, -10)))]
    k.doors(1, at=.1, dur=.8); e.wait(1.0); [e.sfx('groan', at=.12+.33*i, gain=-2, k=i, f=78+9*i) for i in range(4)]
    for i, q in enumerate(H): d = 1 if q.tr.base['x'] < 540 else -1; q.do('reachR' if d > 0 else 'reachL', at=.15+.3*i, dur=.45, yaw=d, mo=.4, tilt=8*d)
    [q.do('terror', at=.5+.1*i, dur=.12) for i, q in enumerate(A)]; s.move(at=.5, dur=1.4, z=1.32, y=1010); e.wait(1.75)
    s = e.shot('market', cam(2.0, 540, 890)); k = Cab(e, s, 540, 1300, .74, open=1); A = trio(s, (400, 540, 680), 1290, z=-2, sc=.70, faces=('cringe', 'deadpan', 'cringe'), yaw=(1, 0, -1)); A[1].do('deadpan', at=0, px=0, py=0); e.wait(.3); e.say('b6', A[1], gap=.12)
    # somebody is watching
    e.hush(); s = e.shot('security', cam(1.02, 540, 930)); e.sfx('tape', gain=-8, dur=.35); e.bed('wind', -20, dur=6); e.overlay(darkroom(.12), dur=6); e.overlay(static(.18), dur=.18)
    b0 = Shot(e, 'market', e.t, cam(1.25, 540, 1000), None); Cab(e, b0, 540, 1300, .74, open=1); T3 = trio(b0, (400, 540, 680), 1290, z=-2, sc=.70, faces=('terror', 'terror', 'terror'), poses=('panic', 'panic', 'panic'), yaw=(.3, 0, -.3))
    s.prop(lambda c, t: crt(c, 130, 380, 820, 720, sub(b0, 130, 380, 820, 720), t), -1); o = s.add('oldben', 'idle', 'neutral', x=540, y=1690, s=1.25, yaw=0, px=0, light=0., z=1); o.filt = lambda t: skia.ColorFilters.Blend(skia.Color(8, 8, 16), skia.BlendMode.kSrcIn); s.move(dur=3, z=1.2, y=900); e.wait(.7); e.say('o1', None, gap=.45)
    return black(e, s, hit=('stomp', 'boom'))

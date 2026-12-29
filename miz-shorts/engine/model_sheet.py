"""python engine/model_sheet.py [out_dir] — draws the character model sheet and the cast sheet straight from the production rig."""
import sys, os; ROOT = os.path.dirname(os.path.abspath(__file__))+'/..'; sys.path.insert(0, ROOT+'/engine')
import skia, rig
from rig import P, INK
OUT = sys.argv[1] if len(sys.argv) > 1 else ROOT+'/assets'; TF = skia.Typeface.MakeFromFile(ROOT+'/assets/fonts/LeagueSpartan-Bold.ttf')
BG, PANEL, ORANGE = (30,38,70), (70,86,140), (251,80,46)
def txt(c, s, x, y, sz=30, cc=(255,255,255), a=1, mid=False): f = skia.Font(TF, sz); f.setEdging(skia.Font.Edging.kAntiAlias); c.drawString(s, x-(f.measureText(s)/2 if mid else 0), y, f, P(cc, a))
def panel(c, x, y, w, h, t): c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 26, 26, P(PANEL)); f = skia.Font(TF, 30); w2 = f.measureText(t)+40; c.drawRoundRect(skia.Rect.MakeXYWH(x+24, y-22, w2, 46), 14, 14, P(ORANGE)); txt(c, t, x+44, y+11, 30)
def head(c, who, x, y, sc, **k):
    st = rig.state('idle', k.pop('face', 'neutral'), **dict(dict(s=sc, light=1, rim=0, yaw=.35, px=.2), **k)); J = rig.joints(st); st.update(x=x-J['headc'][0], y=y-J['headc'][1]); R = 101*sc; c.save(); c.clipRect(skia.Rect.MakeLTRB(x-R*1.7, y-R*1.9, x+R*1.7, y+R*1.13)); rig.draw(c, rig.CAST[who], st, 0.); c.restore()
def sheet():
    W, H = 2800, 3560; s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(*BG))
    txt(c, 'MIZ SHORTS', 70, 110, 44, ORANGE); txt(c, 'Character model sheet: the two leads', 70, 178, 66)
    # proportions
    panel(c, 60, 250, 900, 980, 'PROPORTIONS (R = head radius)'); R = 116; st = rig.state('idle', 'neutral', x=620, y=1185, s=R/101, light=1, rim=0, yaw=-.75, px=-.6); rig.draw(c, rig.CAST['main'], st, 0.); J = rig.joints(st)
    hy, ny, py_ = 1185+J['headc'][1], 1185+J['neck'][1], 1185+J['hip'][1]
    for a, b, t in ((hy-R, hy+R, 'head 2.00 R'), (hy+R, py_, 'torso 2.04 R'), (py_, 1185, 'legs 3.02 R')): c.drawLine(330, a+4, 330, b-4, P(ORANGE, 1, 6)); c.drawLine(314, a+4, 346, a+4, P(ORANGE, 1, 6)); c.drawLine(314, b-4, 346, b-4, P(ORANGE, 1, 6)); txt(c, t, 96, (a+b)/2+10, 32)
    # turnaround
    panel(c, 1000, 250, 1740, 980, 'TURNAROUND')
    for i, yw in enumerate((-1, -.5, 0, .5, 1)): rig.draw(c, rig.CAST['main'], rig.state('idle', 'neutral', x=1190+i*340, y=1130, s=1.02, light=1, rim=0, yaw=yw, px=yw*.6, lside=-1.), 0.); txt(c, ('left', '3/4 left', 'front', '3/4 right', 'right')[i], 1190+i*340, 1190, 28, (190,204,240), mid=True)
    # expressions
    F = ['neutral', 'happy', 'smug', 'confident', 'grin', 'suspicious', 'confused', 'worried', 'nervous', 'sad', 'annoyed', 'angry', 'deadpan', 'shock', 'terror', 'cringe', 'laugh', 'love']; panel(c, 60, 1300, 2680, 760, 'EXPRESSIONS')
    for i, f in enumerate(F): x = 205+(i % 9)*300; y = 1480+(i//9)*350; head(c, 'main', x, y, .98, face=f); txt(c, f, x, y+158, 28, (190,204,240), mid=True)
    # mouths
    panel(c, 60, 2130, 1500, 400, 'LIP SYNC'); import stage
    for i, (t, ch) in enumerate((('rest / M B P', 'M'), ('A', 'A'), ('E', 'E'), ('O', 'O'), ('F V', 'F'), ('W Q', 'W'))): o, w, th, rd = stage.VIS[ch]; x = 190+i*246; head(c, 'main', x, 2305, .86, mo=o, mw=w, teeth=th, mround=rd, yaw=.15, px=0); txt(c, t, x, 2460, 28, (190,204,240), mid=True)
    # light
    panel(c, 1600, 2130, 1140, 400, 'LIGHT ON THE FACE')
    for i, (t, l, d) in enumerate((('streetlight', 1., 1.), ('half', .55, 1.), ('shadow', .1, 1.), ('lit from left', 1., -1.))): x = 1750+i*280; head(c, 'main', x, 2305, .92, light=l, lside=d); txt(c, t, x, 2460, 28, (190,204,240), mid=True)
    # poses + stretch
    panel(c, 60, 2600, 1960, 900, 'BODY LANGUAGE (friend)')
    for i, p in enumerate(('openR', 'hips', 'panic', 'chin', 'facepalm', 'armsup')): rig.draw(c, rig.CAST['friend'], rig.state(p, ('smug', 'confident', 'shock', 'suspicious', 'cringe', 'happy')[i], x=250+i*320, y=3400, s=.9, light=1, rim=0), 0.)
    panel(c, 2060, 2600, 680, 900, 'STRETCH'); 
    c.save(); c.clipRect(skia.Rect.MakeXYWH(2064, 2630, 672, 866)); [rig.draw(c, rig.CAST['main'], rig.state('idle', ('neutral', 'worried', 'terror')[i], x=2190+i*210, y=3440, s=.44, legs=l, light=1, rim=0, yaw=-.3), 0.) for i, l in enumerate((1, 2.2, 4.1))]; c.restore(); txt(c, 'Only the legs grow.', 2090, 2700, 28, (190,204,240)); txt(c, 'Head never scales.', 2090, 2736, 28, (190,204,240))
    s.makeImageSnapshot().save(OUT+'/model_sheet.png', skia.kPNG)
def cast():
    N = ['main', 'friend', 'girl', 'mom', 'granny', 'boss', 'astro', 'wizard', 'mayor', 'news', 'waiter', 'robot', 'guyblue', 'girlb', 'guygreen', 'guyyellow']; NM = ['Miz', 'Best friend', 'The girl', 'Mom', 'Granny', 'The boss', 'Astronaut', 'Wizard', 'Mayor', 'Newscaster', 'Waiter', 'Robot', 'Extra', 'Extra', 'Extra', 'Extra']
    PO = [('hips','smug'),('shrug','happy'),('idle','happy'),('hips','suspicious'),('mugR','neutral'),('cross','annoyed'),('mugR','deadpan'),('cross','deadpan'),('mic','grin'),('mic','happy'),('desk','neutral'),('wave','happy'),('idle','confident'),('phoneR','happy'),('openR','nervous'),('wave','grin')]
    s = skia.Surface(2800, 1790); c = s.getCanvas(); c.clear(skia.Color(*BG)); txt(c, 'MIZ SHORTS', 70, 100, 40, ORANGE); txt(c, 'The cast', 70, 162, 60)
    for i, n in enumerate(N): x = 190+(i % 8)*345; y = 900+(i//8)*790; rig.draw(c, rig.CAST[n], rig.state(*PO[i], x=x, y=y, s=.9, light=1, rim=0, yaw=.3), 0.); txt(c, NM[i], x, y+56, 32, mid=True)
    s.makeImageSnapshot().save(OUT+'/cast_sheet.png', skia.kPNG)
sheet(); cast()

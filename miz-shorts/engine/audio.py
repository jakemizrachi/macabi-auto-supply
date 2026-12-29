"""Original sound: every effect, ambience and note is synthesised here (no samples, no licensed music). 48 kHz stereo mix."""
import numpy as np, soundfile as sf, math, os, subprocess, zlib
from scipy import signal as sg
SR = 48000; TAU = 2*np.pi
def T(d): return np.arange(int(d*SR))/SR
def rng(k): return np.random.default_rng(zlib.crc32(str(k).encode()))
def nz(d, k=0): return rng(k).standard_normal(int(d*SR))
def bp(x, a, b, o=2): return sg.sosfilt(sg.butter(o, [a, min(b, SR*.49)], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x)
def ph(f): return TAU*np.cumsum(f)/SR
def fade(x, a=.004, b=.02): n, m = int(a*SR), int(b*SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def norm(x, p=.9): return x/max(1e-9, np.abs(x).max())*p
def pad(x, n): return np.concatenate([x, np.zeros(max(0, n-len(x)))])[:max(n, len(x))]
def mixl(*xs): n = max(map(len, xs)); return sum(pad(x, n) for x in xs)
def rev(x, d=.8, wet=.25, k='r', dark=5000): 
    t = T(d); ir = lp(nz(d, k)*np.exp(-5.5*t/d), dark); ir /= np.sqrt((ir**2).sum()); return mixl(x, wet*sg.fftconvolve(x, ir))
FX = {}
def fx(f): FX[f.__name__.strip('_')] = f; return f
@fx
def stretch(dur=.9, up=True, lo=170, hi=980):
    t = T(dur); u = t/dur; g = u**1.35 if up else 1-u**.8; f = lo*(hi/lo)**g*(1+.018*np.sin(TAU*(7+9*u)*t))
    slide = np.sin(ph(f))+.35*np.sin(2*ph(f))+.12*np.sin(3*ph(f)); r = 26+70*g; saw = (np.cumsum(r)/SR) % 1; creak = (np.diff(saw, prepend=0) < -.5).astype(float)
    b, a = sg.iirpeak(720, 6, fs=SR); c = sg.lfilter(b, a, creak)*6; b, a = sg.iirpeak(1650, 9, fs=SR); c += sg.lfilter(b, a, creak)*4
    return fade(norm(.62*slide*(.35+.65*np.sin(np.pi*np.clip(u, 0, 1))**.5)+.55*norm(c)*(.4+.6*u)), .02, .05)
@fx
def shrink(dur=.8): return stretch(dur, up=False, lo=200, hi=1250)
@fx
def boing(dur=.95, f=165):
    t = T(dur); w = 15*np.exp(-1.6*t)+7; fr = f*(1+.55*np.exp(-3.4*t)*np.sin(TAU*np.cumsum(w)/SR)); p = ph(fr); m = np.sin(p+3.2*np.exp(-3*t)*np.sin(2.01*p)+1.4*np.sin(ph(w*1.0)))
    return fade(norm(m*np.exp(-3.6*t)+.35*np.sin(3.02*p)*np.exp(-6*t)), .002, .08)
@fx
def boom(dur=1.7, f=150):
    t = T(dur); s = np.sin(ph(34+f*np.exp(-13*t)))*np.exp(-3.1*t); n = lp(nz(dur, 'b'), 900)*np.exp(-9*t); c = hp(nz(dur, 'c'), 1800)*np.exp(-55*t); return fade(norm(rev(np.tanh(2.2*s+.9*n+.25*c), 1.3, .35, dark=1200)), .001, .2)
@fx
def thud(dur=.35): t = T(dur); return fade(norm(np.sin(ph(48+110*np.exp(-28*t)))*np.exp(-11*t)+.4*lp(nz(dur, 't'), 1300)*np.exp(-40*t)), .001, .05)
@fx
def bonk(dur=1.1):
    t = T(dur); x = sum(a*np.sin(TAU*f*t+i)*np.exp(-d*t) for i, (f, a, d) in enumerate([(286,1,7),(633,.7,9),(1187,.55,8),(1893,.4,11),(2911,.3,14),(4210,.2,18)])); return fade(norm(rev(x+1.1*pad(thud(), len(t)), .7, .2)), .001, .1)
@fx
def glass(dur=1.1, n=46, k='g'):
    r = rng(k); x = np.zeros(int(dur*SR)); 
    for i in range(n):
        s = int(abs(r.normal(0, .16))*SR); d = r.uniform(.04, .28); q = T(d); y = np.sin(TAU*r.uniform(2100, 9800)*q)*np.exp(-q*r.uniform(16, 60))*r.uniform(.2, 1); y = y[:max(0, len(x)-s)]; x[s:s+len(y)] += y
    return fade(norm(x+1.6*hp(nz(dur, k), 3000)*np.exp(-26*T(dur))), .001, .1)
@fx
def step(dur=.12, k=0): t = T(dur); r = rng(k); return fade(norm(lp(nz(dur, k), 700+r.uniform(0, 500))*np.exp(-48*t)+.5*np.sin(TAU*(85+r.uniform(-12, 12))*t)*np.exp(-38*t)+.12*hp(nz(dur, k), 3000)*np.exp(-90*t)), .001, .02)
@fx
def pop(dur=.14, f=420): t = T(dur); return fade(norm(np.sin(ph(f+900*t/dur*(t < .06)+f*np.exp(-60*t)))*np.exp(-26*t)+.3*hp(nz(dur), 2000)*np.exp(-120*t)), .001, .02)
@fx
def whoosh(dur=.5, lo=300, hi=3200): 
    t = T(dur); u = t/dur; x = np.zeros_like(t); n = nz(dur, 'w'); B = 24
    for i in range(B): a, b = i*len(t)//B, (i+1)*len(t)//B; c = lo*(hi/lo)**math.sin(math.pi*(i+.5)/B); y = bp(n, c*.6, c*1.7); x[a:b] = y[a:b]*(c/lo)**-.2
    return fade(norm(lp(x, 7000)*np.sin(np.pi*u)**1.6), .02, .05)
@fx
def ding(dur=1.4, f=1318): t = T(dur); return fade(norm(sum(a*np.sin(TAU*f*m*t)*np.exp(-d*t) for m, a, d in [(1,1,4),(2.76,.4,8),(5.4,.2,14)])), .001, .2)
@fx
def ring(dur=1.5):       # original marimba ringtone
    x = np.zeros(int(dur*SR)); 
    for i, n in enumerate([79, 83, 86, 83, 79, 76, 79, 83]): 
        s = int(i*.115*SR); y = mar(n, .4); y = y[:len(x)-s]; x[s:s+len(y)] += y
    return norm(x, .8)
@fx
def beepoff(): t = T(.5); return fade(np.sin(TAU*480*t)*((t % .25) < .13)*.4)
@fx
def scratch(dur=.42): t = T(dur); f = 900+1500*np.sin(TAU*3.4*t); return fade(norm(bp(nz(dur, 's'), 700, 4200)*np.abs(np.sin(TAU*3.6*t))+.4*sg.sawtooth(ph(np.abs(f)))*np.abs(np.sin(TAU*3.6*t))), .005, .04)
@fx
def wah(dur=2.1):       # sad trombone
    x = []; 
    for i, (n, d) in enumerate([(58,.38),(57,.38),(56,.38),(55,.95)]):
        t = T(d); f = 440*2**((n-69)/12)*(1+(.022*np.sin(TAU*5.6*t)*(i == 3))-.03*np.exp(-22*t)); s = sg.sawtooth(ph(f)); c = 420+900*np.exp(-5*t); y = lp(s, 1100)*.8+.4*bp(s, 500, 1400)*np.abs(np.sin(TAU*2.6*t)); x.append(fade(y*np.minimum(1, t*26), .02, .05))
    return norm(rev(np.concatenate(x), .7, .2), .8)
@fx
def rim(): x = np.zeros(int(1.5*SR)); [x.__iadd__(pad(np.zeros(int(s*SR)).tolist()+list(y), len(x))[:len(x)]) for s, y in ((0, thud()), (.13, snare()), (.36, cym(1.1)*.8), (.36, thud()*.8))]; return norm(x)
def snare(d=.2): t = T(d); return norm(hp(nz(d, 'sn'), 1200)*np.exp(-22*t)+.6*np.sin(TAU*190*t)*np.exp(-28*t))
def cym(d=1.2): t = T(d); return norm(hp(nz(d, 'cy'), 5000)*np.exp(-4*t))
@fx
def inflate(dur=.8): t = T(dur); u = t/dur; f = 320+900*u+60*np.sin(TAU*22*t); return fade(norm(.6*sg.square(ph(f), .3)*(.5+.5*np.sin(TAU*31*t))+.5*bp(nz(dur, 'i'), 900, 5000)*u), .02, .05)*.8
@fx
def deflate(dur=1.0): t = T(dur); u = t/dur; r = 95-45*u+12*np.sin(TAU*6*t); s = np.maximum(0, sg.sawtooth(ph(r))); return fade(norm(lp(s, 1800)*.9+.45*bp(nz(dur, 'd'), 500, 3800)*(s > .3)+.25*np.sin(ph(900-600*u))), .01, .1)*.85
@fx
def zip(dur=.42): t = T(dur); u = t/dur; return fade(norm(bp(nz(dur, 'z'), 1800, 8000)*(sg.square(ph(70+190*u)) > 0)), .01, .02)*.8
@fx
def magic(dur=1.7):
    x = np.zeros(int(dur*SR)); r = rng('m')
    for i in range(22): s = int(i*.045*SR); y = ding(.7, 440*2**(([0,2,4,7,9][i % 5]+12*(i//5)+12)/12))*(.4+.4*r.random()); y = y[:len(x)-s]; x[s:s+len(y)] += y
    return norm(rev(x, 1.2, .4), .75)
@fx
def poof(dur=.6): t = T(dur); return fade(norm(lp(nz(dur, 'p'), 2600)*np.exp(-8*t)*np.minimum(1, t*60)+.6*np.sin(ph(70+240*np.exp(-22*t)))*np.exp(-9*t)), .002, .1)
@fx
def alarm(dur=1.6): t = T(dur); return fade(norm(sg.square(TAU*988*t, .4)*((t % .5) < .36)*(((t % .5) % .12) < .07)), .002, .02)*.42
@fx
def bell(dur=1.6): return norm(mixl(ding(1.2, 784), np.concatenate([np.zeros(int(.38*SR)), ding(1.2, 622)])), .7)
@fx
def plane(dur=4.):
    t = T(dur); u = t/dur; e = np.exp(-((u-.5)/.21)**2); dop = 1.12-.24/(1+np.exp(-(u-.5)*16)); w = sum(np.sin(ph(f*dop))*a for f, a in ((92,1),(184,.6),(277,.35),(1460,.10),(1475,.10))); return fade(norm((lp(nz(dur, 'pl'), 1500)*1.5+.7*w)*e), .2, .2)
@fx
def heli(dur=3.): t = T(dur); return fade(norm(lp(nz(dur, 'h'), 900)*(.2+np.maximum(0, np.sin(TAU*11.5*t))**5)), .3, .4)*.7
@fx
def neigh(dur=1.3): t = T(dur); u = t/dur; f = (950-430*u)*(1+.10*np.sin(TAU*13*t)*np.minimum(1, u*3)); s = sg.sawtooth(ph(f)); return fade(norm(bp(s, 700, 1500)+.7*bp(s, 2000, 3300)+.25*bp(nz(dur, 'n'), 900, 4000))*np.sin(np.pi*np.minimum(1, u*1.02))**.5, .03, .15)
@fx
def meow(dur=.62, f=560): t = T(dur); u = t/dur; s = sg.sawtooth(ph(f*(.82+.42*np.sin(np.pi*u**.8)))); a = bp(s, 700, 1200)*(1-u)+bp(s, 1300, 2600)*np.sin(np.pi*u); return fade(norm(a)*np.sin(np.pi*u)**.6, .02, .06)
@fx
def bark(dur=.2, f=300): t = T(dur); u = t/dur; s = sg.sawtooth(ph(f*(1.5-.8*u))); return fade(norm(bp(s, 400, 1500)+.6*bp(nz(dur, 'bk'), 500, 2500))*np.sin(np.pi*u)**.7, .004, .03)
@fx
def stampede(dur=4.):
    x = lp(nz(dur, 'st'), 160)*2.5; r = rng('st2')
    for i in range(int(dur*26)): s = int(r.uniform(0, dur-.2)*SR); y = thud()*r.uniform(.2, .7); x[s:s+len(y)] += y[:len(x)-s]
    return fade(norm(np.tanh(x*.8*np.linspace(.1, 1.2, len(x))**1.3)), .3, .02)
@fx
def slurp(dur=.6): t = T(dur); return fade(norm(bp(nz(dur, 'sl'), 900, 3500)*(.5+.5*np.sin(TAU*28*t))*np.sin(np.pi*t/dur)), .02, .05)*.6
@fx
def scrub(dur=1.6): t = T(dur); return fade(norm(bp(nz(dur, 'sc'), 1500, 6000)*np.abs(np.sin(TAU*3.4*t))**1.5+.3*np.sin(ph(1500+500*np.sin(TAU*3.4*t)))*np.abs(np.sin(TAU*3.4*t))**4), .02, .1)*.6
@fx
def roar(dur=1.6): t = T(dur); u = t/dur; s = sg.sawtooth(ph(70*(1.3-.5*u)*(1+.05*np.sin(TAU*27*t))))+.6*sg.sawtooth(ph(105*(1.2-.4*u))); return fade(norm(np.tanh(2*lp(s, 1100))+.6*lp(nz(dur, 'ro'), 1500))*np.sin(np.pi*u)**.5, .05, .3)
@fx
def slap(dur=.12): t = T(dur); return fade(norm(bp(nz(dur, 'sp'), 700, 5000)*np.exp(-45*t)+.5*np.sin(TAU*160*t)*np.exp(-30*t)), .001, .02)
@fx
def clink(dur=.6): return ding(.6, 2637)*.8
@fx
def warp(dur=1.4): t = T(dur); u = t/dur; f = 90*2**(4.2*u**1.6); return fade(norm(rev(np.sin(ph(f))+.5*sg.sawtooth(ph(f*1.007))*.6+.4*bp(nz(dur, 'wp'), 600, 6000)*u, .8, .4)), .05, .08)
@fx
def unwarp(dur=1.4): return warp(dur)[::-1]
@fx
def bugslap(): return norm(mixl(whoosh(.2), np.concatenate([np.zeros(int(.12*SR)), slap(), thud()])))
@fx
def scream(dur=1.5):     # layered under the granny line
    t = T(dur); f = 940*(1+.02*np.sin(TAU*6.5*t))*(1+.16*np.minimum(1, t*7)); s = sg.sawtooth(ph(f)); return fade(norm(bp(s, 900, 1700)+.8*bp(s, 2500, 3900))*np.minimum(1, t*18)*np.exp(-.6*t), .01, .2)*.8
@fx
def tick(dur=.05): t = T(dur); return fade(norm(np.sin(TAU*2100*t)*np.exp(-130*t)), .001, .01)
@fx
def hum(dur=.4): return fade(np.sin(TAU*60*T(dur)))
@fx
def zap(dur=.5): t = T(dur); return fade(norm(bp(nz(dur, 'zp'), 1200, 9000)*(rng('zz').random(len(t)) > .6)*np.exp(-6*t)+.3*sg.sawtooth(TAU*120*t)*np.exp(-7*t)), .001, .05)
@fx
def lift(dur=1.7): return mixl(ding(1.5, 1047)*.8, np.concatenate([np.zeros(int(.22*SR)), ding(1.3, 784)*.7]))
@fx
def doors(dur=.8): t = T(dur); u = t/dur; return fade(norm(lp(nz(dur, 'do'), 900)*np.sin(np.pi*u)**.6+.35*np.sin(ph(95+50*u))*np.sin(np.pi*u)+pad(np.concatenate([np.zeros(int((dur-.12)*SR)), .9*thud(.11)]), len(t))[:len(t)]), .02, .04)
@fx
def click(dur=.16): t = T(dur); return fade(norm(bp(nz(dur, 'ck'), 1500, 6000)*(np.exp(-160*t)+.7*np.exp(-160*np.maximum(0, t-.07))*(t > .07))+.7*np.sin(TAU*190*t)*np.exp(-50*t)), .001, .02)
@fx
def fall(dur=2.): t = T(dur); u = t/dur; return fade(norm(bp(nz(dur, 'fa'), 260, 2600)*(.3+.7*u)+.5*sg.sawtooth(ph(880*2**(-2.6*u)))*.3+.35*np.sin(ph(60+20*np.sin(TAU*7*t)))), .05, .12)
@fx
def groan(dur=1.3, f=88, k=0): t = T(dur); u = t/dur; r = rng(('gr', k)); g = f*(1+.25*np.sin(np.pi*u)+.03*np.sin(TAU*r.uniform(4, 7)*t)); s = sg.sawtooth(ph(g))+.4*nz(dur, ('gn', k))*.4; v = bp(s, 260, 760)+.55*bp(s, 800, 1300)*np.sin(np.pi*u); return fade(norm(np.tanh(2.2*norm(v)))*np.sin(np.pi*u)**.7, .08, .15)*.7
@fx
def coins(dur=1.1, n=16, k=0): r = rng(('co', k)); x = np.zeros(int((dur+.6)*SR)); [x.__iadd__(pad(np.concatenate([np.zeros(int(r.uniform(0, dur*.8)*SR)), ding(.45, r.uniform(2300, 4600))*r.uniform(.3, 1)]), len(x))[:len(x)]) for _ in range(n)]; return norm(x)*.75
@fx
def gild(dur=1.2): t = T(dur); return fade(norm(rev(norm(sum(a*np.sin(TAU*620*m*t)*np.exp(-d*t) for m, a, d in ((1,1,3), (1.52,.7,4), (2.41,.6,5), (3.9,.4,7), (5.3,.3,9))))+.4*bp(nz(dur, 'gi'), 3000, 9000)*np.exp(-9*t), .9, .35)), .001, .2)
@fx
def buzz(dur=.5): t = T(dur); return fade(norm(sg.square(TAU*100*t, .3)*(rng('bz').random(len(t)//900+1).repeat(900)[:len(t)] > .35)+.3*bp(nz(dur, 'bu'), 2000, 7000)), .005, .03)*.35
@fx
def tape(dur=.8): t = T(dur); u = t/dur; return fade(norm(bp(nz(dur, 'tp'), 900, 5000)*.5+sg.sawtooth(ph(420+900*u+120*np.sin(TAU*19*t)))*.25), .02, .05)*.5
@fx
def flutter(dur=.7): t = T(dur); return fade(norm(lp(nz(dur, 'fl'), 1800)*np.maximum(0, np.sin(TAU*13*t))**2), .02, .1)*.7
@fx
def coo(dur=.8): t = T(dur); u = t/dur; return fade(norm(np.sin(ph(390+60*np.sin(np.pi*u)+22*np.sin(TAU*24*t)))+.3*np.sin(ph(780+120*np.sin(np.pi*u)+44*np.sin(TAU*24*t))))*np.sin(np.pi*u)**.6, .03, .1)*.6
@fx
def squeak(dur=.22): t = T(dur); u = t/dur; return fade(norm(np.sin(ph(1500+700*np.sin(np.pi*u)))+.3*bp(nz(dur, 'sq'), 2000, 6000))*np.sin(np.pi*u), .01, .03)*.4
@fx
def stomp(dur=1.6): t = T(dur); return fade(norm(rev(np.sin(ph(34+70*np.exp(-14*t)))*np.exp(-4*t)+.5*lp(nz(dur, 'sm'), 400)*np.exp(-9*t), 1.4, .3)), .001, .3)
@fx
def laugh(dur=1.6): t = T(dur); f = 150*(1.2-.3*t/dur); s = sg.sawtooth(ph(f)); g = np.maximum(0, np.sin(TAU*4.6*t))**.7; return fade(norm(rev(np.tanh(2*norm(bp(s, 400, 1200)+.5*bp(s, 1600, 2600)))*g*np.exp(-.7*t), 1.4, .35)), .01, .2)*.7
@fx
def gulp(dur=.25): t = T(dur); return fade(norm(np.sin(ph(140+260*np.sin(np.pi*t/dur)**2))*np.sin(np.pi*t/dur)), .01, .03)
# ───────────── beds ─────────────
def b_crickets(d):
    t = T(d); x = np.zeros(len(t))
    for f, r, o, a in ((4300, 2.1, 0, 1), (4720, 1.7, .5, .6), (3950, 2.6, 1.3, .4)): x += a*np.sin(TAU*f*t)*(np.sin(TAU*38*t+o) > 0)*(np.sin(TAU*r*t+o) > .15)*(.5+.5*np.sin(TAU*.13*t+o))
    return lp(x, 6500)*.35
def b_city(d): t = T(d); return norm(lp(nz(d, 'ct'), 260)*1.0+.22*bp(nz(d, 'c2'), 300, 1400)*(.5+.5*np.sin(TAU*.11*t)))*.7
def b_wind(d): t = T(d); n = nz(d, 'wd'); g = .5+.5*np.sin(TAU*.19*t+1); return norm(bp(n, 220, 700)*(1-g)+bp(n, 500, 1500)*g*.9+.12*np.sin(ph(420+240*g))*g)
def b_space(d): t = T(d); return norm(np.sin(TAU*55*t)+.6*np.sin(TAU*82.6*t+np.sin(TAU*.1*t))+.4*lp(nz(d, 'sp'), 200))*.6
def b_room(d): return norm(lp(nz(d, 'rm'), 420)+.12*np.sin(TAU*120*T(d)))*.4
def b_day(d):
    x = b_city(d)*.7; r = rng('birds'); t = 0
    while t < d-.5:
        for j in range(r.integers(2, 5)): q = T(.07); y = np.sin(ph(r.uniform(3200, 4600)+900*np.sin(TAU*12*q)))*np.sin(np.pi*q/.07); s = int((t+j*.1)*SR); y = y[:max(0, len(x)-s)]; x[s:s+len(y)] += .16*y
        t += r.uniform(.8, 2.6)
    return x
def b_gym(d): t = T(d); return b_room(d)+.08*norm(lp(nz(d, 'gy'), 2000))
def b_resto(d): t = T(d); return norm(bp(nz(d, 're'), 250, 1600)*(.6+.4*np.sin(TAU*.7*t)*np.sin(TAU*.31*t)))*.5
BEDS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('b_')}
# ───────────── instruments ─────────────
def hz(n): return 440*2**((n-69)/12)
def ks(n, d, br=.5, k=0, dec=.996):
    f = hz(n); N = max(2, int(SR/f)); L = int(d*SR); e = lp(rng(n*7+k).uniform(-1, 1, N), 1500+7000*br); x = np.zeros(L); x[:N] = e[:min(N, L)]; a = np.zeros(N+2); a[0] = 1; a[N] = -dec*.5; a[N+1] = -dec*.5; y = sg.lfilter([1.], a, x); return fade(y/max(1e-6, np.abs(y).max()), .001, .02)
def pizz(n, d=.5): t = T(d); return ks(n, d, .35, dec=.985)*np.exp(-5*t)
def bass(n, d=.5): return lp(ks(n, d, .15, dec=.995), 700)*1.2
def mar(n, d=.5): t = T(d); f = hz(n); return fade(np.sin(TAU*f*t)*np.exp(-6.5*t)+.32*np.sin(TAU*f*3.98*t)*np.exp(-16*t)+.05*np.sin(TAU*f*9.1*t)*np.exp(-40*t), .001, .02)
def ep(n, d=1.2): t = T(d); f = hz(n); return fade(np.sin(TAU*f*t+1.1*np.exp(-4*t)*np.sin(TAU*f*t)+.25*np.exp(-9*t)*np.sin(TAU*f*7*t))*np.exp(-1.6*t), .003, .1)
def pno(n, d=1.8): t = T(d); f = hz(n); return fade(sum(np.sin(TAU*f*h*(1+.0004*h*h)*t)*np.exp(-(1.3+.6*h)*t)/h**1.35 for h in range(1, 8)), .003, .2)
def padc(ns, d): t = T(d); x = sum(sg.sawtooth(TAU*hz(n)*q*t+i) for i, n in enumerate(ns) for q in (.997, 1.003)); return fade(lp(x, 900)/len(ns)/2, min(.4, d/3), min(.5, d/3))
def strs(n, d): t = T(d); return fade(lp(sum(sg.sawtooth(TAU*hz(n)*q*t+3*np.sin(TAU*5.2*t)*.06) for q in (.996, 1, 1.004)), 2200)/3, .03, .06)
def brass(n, d): t = T(d); return fade(sum(np.sin(TAU*hz(n)*h*t+.05*np.sin(TAU*5*t))/h**1.1*(1-np.exp(-t*(30/h))) for h in range(1, 9)), .02, .08)*.6
def whis(n, d): t = T(d); return fade(np.sin(ph(hz(n)*(1+.012*np.sin(TAU*5.5*t)*np.minimum(1, t*4)-.05*np.exp(-30*t))))+.05*bp(nz(d, n), 1000, 4000), .03, .06)*.5
def kick(): return thud(.28)
def snap(): t = T(.09); return bp(nz(.09, 'snp'), 1400, 4200)*np.exp(-55*t)*2
def hat(d=.05): t = T(d); return hp(nz(d, 'ht'), 7500)*np.exp(-70*t)*.6
def shaker(d=.07): t = T(d); return hp(nz(d, 'sh'), 5000)*np.sin(np.pi*t/d)*.5
def compose(style, dur, seed=0):
    r = rng(f'{style}{seed}'); n = int((dur+2.5)*SR); L = np.zeros(n); R = np.zeros(n)
    def put(t, y, g=1., p=0.):
        s = int(t*SR)
        if s >= n or t > dur: return
        y = y[:n-s]; L[s:s+len(y)] += y*g*math.cos((p+1)*math.pi/4)*1.2; R[s:s+len(y)] += y*g*math.sin((p+1)*math.pi/4)*1.2
    if style in ('sneak', 'bounce', 'lounge'):
        bpm = dict(sneak=108, bounce=118, lounge=92)[style]; b = 60/bpm; sw = .62 if style != 'bounce' else .54
        prog = dict(sneak=[(45,'m'),(45,'m'),(50,'m'),(52,'7'),(45,'m'),(53,'M'),(50,'m'),(52,'7')], bounce=[(48,'M'),(57,'m'),(53,'M'),(55,'7')], lounge=[(50,'m9'),(55,'9'),(48,'M7'),(57,'m9')])[style]
        Q = dict(m=(0,3,7), M=(0,4,7), M7=(0,4,7,11), m9=(0,3,7,10), **{'7':(0,4,7,10), '9':(0,4,10,14)}); bar = 0; t = 0; mot = [r.choice([0,1,2,3,4], 5) for _ in range(3)]
        while t < dur:
            root, q = prog[bar % len(prog)]; ch = [root+12+i for i in Q[q]]
            if style == 'sneak':
                for i, d in enumerate((0, 7, 12, 10 if q == 'm' else 7)): put(t+i*b, bass(root-12+d if root-12+d > 33 else root+d, b*.9), .75)
                for i in range(4): put(t+(i+sw)*b, pizz(ch[(i+bar) % len(ch)]+12, .35), .42, -.4); put(t+(i+(i % 2 == 0)*0)*b, snap(), .16 if i % 2 else 0, .3); put(t+(i+sw)*b, hat(), .10, .5)
                if bar % 2 == 1 or bar > 3:
                    for i, k in enumerate(mot[bar % 3]): put(t+(i*.75+(.0 if i % 2 == 0 else -.08))*b, mar(ch[k % len(ch)]+12+(12 if k > 2 else 0), .4), .34, .35)
            elif style == 'bounce':
                for i in (0, 2): put(t+i*b, bass(root-12+(0 if i == 0 else 7), b), .75); put(t+i*b, kick(), .22)
                for i in range(4):
                    for j, k in enumerate(ch): put(t+(i+.5)*b+j*.008, ks(k+12, .3, .7, dec=.985), .16, -.3)
                    put(t+i*b, shaker(), .10, .4); put(t+(i+sw)*b, shaker(), .15, .4)
                put(t+b, snap(), .22); put(t+3*b, snap(), .22)
                for i, k in enumerate(mot[bar % 3][:4]): put(t+(i*1.0+(.5 if i in (1,) else 0))*b, (whis if bar % 8 > 3 else lambda n, d: mar(n, d))(ch[k % len(ch)]+24-(12 if k > 3 else 0), b*.8), .20, .2)
            else:
                put(t, bass(root-12, b*1.5), .7); put(t+2.5*b, bass(root-5, b), .55)
                for i in (0, 1.62, 3): [put(t+i*b+j*.012, ep(k+12, b*1.4), .15, -.25+.1*j) for j, k in enumerate(ch)]
                for i in range(4): put(t+i*b, hat(), .10, .4); put(t+(i+sw)*b, hat(), .06, .4)
                put(t+b, snap(), .12); put(t+3*b, snap(), .12)
                for i, k in enumerate(mot[bar % 3][:3]): put(t+(1+i*.8)*b, ep(ch[k % len(ch)]+24, .8), .13, .3)
            bar += 1; t += 4*b
    elif style == 'tension':
        b = .25; i = 0; t = 0
        while t < dur: u = t/dur; put(t, strs(40+int(u*5)+(0 if i % 4 else 12), b*.9), .20+.35*u, -.2); put(t, thud(.2), (.18+.4*u)*(i % 2 == 0)); i += 1; t += b
        x = T(dur); y = strs(64, dur)*np.linspace(.02, .22, len(x)); put(0, y, 1, .3)
    elif style == 'epic':
        b = .27; t = 0; i = 0; pr = [(45,(0,7,12,15)),(41,(0,7,12,16)),(48,(0,7,12,16)),(43,(0,7,12,16))]
        while t < dur:
            root, ch = pr[(i//8) % 4]; put(t, strs(root+12+ch[i % 4], b*.9), .26, -.3)
            if i % 8 == 0: [put(t, brass(root+12+c, b*7), .20, .2) for c in ch]; put(t, boom(1.2), .45)
            if i % 8 in (3, 6): put(t, thud(.3), .5)
            if i % 2: put(t, snare(.1), .10)
            i += 1; t += b
    elif style in ('sad', 'heart'):
        b = .78 if style == 'sad' else .66; pr = [(57,(0,3,7)),(53,(0,4,7)),(48,(0,4,7)),(55,(0,4,7))] if style == 'sad' else [(48,(0,4,7)),(55,(0,4,7)),(57,(0,3,7)),(53,(0,4,7))]; t = 0; i = 0
        while t < dur:
            root, ch = pr[i % 4]; put(t, pno(root-12, b*3), .42); 
            for j, c in enumerate((ch[0], ch[1], ch[2], ch[1]+12)): put(t+j*b*.5+b*.5*0, pno(root+12+c, b*2), .26, .1*j-.15)
            put(t+b, pno(root+24+ch[int(r.integers(0, 3))], b*2), .30, .2); 
            if style == 'heart' or i > 1: put(t, padc([root+c for c in ch], b*2.6), .20)
            i += 1; t += 2*b
    elif style == 'space':
        t = 0; i = 0
        while t < dur: put(t, padc([45, 52, 59, 64] if i % 2 == 0 else [41, 48, 57, 64], 4.4), .45); [put(t+j*.55, ding(1.6, hz([76, 83, 88, 81, 90][(j+i) % 5]))*.5, .16, r.uniform(-.7, .7)) for j in range(7)]; i += 1; t += 4
    x = np.stack([L, R]); e = int((dur)*SR); f = int(.35*SR); x[:, e-f:e] *= np.linspace(1, 0, f)**.7; x[:, e:] *= 0
    x = np.stack([rev(c, .6, .12, k=i) for i, c in enumerate(x)])[:, :n]; return x/max(.01, np.sqrt((x[:, :e]**2).mean()))*.12
# ───────────── voice colour ─────────────
def voicefx(x, o):
    f = o.get('fx'); x = hp(x, 85)
    if f == 'phone': x = np.tanh(2.6*bp(x, 380, 3300, 3))*.6
    elif f == 'radio': y = np.tanh(2.6*bp(x, 420, 3000, 3))*.6; n = bp(nz(len(x)/SR+.3, 'rad'), 800, 4000)*.02; x = mixl(y, n); b = T(.09); x = np.concatenate([fade(np.sin(TAU*2475*b)*.16), np.zeros(1), x, fade(np.sin(TAU*2525*b)*.12)])
    elif f == 'giant': x = rev(mixl(x, .55*lp(x, 900)), 1.6, .5, dark=2500); x = np.tanh(1.6*x)
    elif f == 'pa': y = np.tanh(1.7*bp(x, 240, 5200, 2)); x = rev(norm(y, .5)+.0*y, .5, .16, dark=4200)*1.25
    elif f == 'tiny': x = hp(x, 480)*.8
    elif f == 'robot': t = np.arange(len(x))/SR; x = np.tanh(1.8*(.45*x+.75*x*np.sin(TAU*92*t)+.35*np.concatenate([np.zeros(int(.007*SR)), x])[:len(x)]))*.8
    elif f == 'muffle': x = lp(x, 750)*1.5
    return x
def comp(x, th=.16, ratio=3.2):
    e = np.sqrt(lp(x**2, 18, 1).clip(1e-9)); g = np.where(e > th, (e/th)**(1/ratio-1), 1.); return x*g
def mixdown(ep, out):
    N = int((ep.end+.02)*SR); V = np.zeros(N); X = np.zeros((2, N)); M = np.zeros((2, N)); B = np.zeros((2, N))
    def put(bus, t, y, g, p=0.):
        s = int(t*SR)
        if s < 0: y = y[-s:]; s = 0
        if s >= N: return
        y = y[..., :N-s]; g = 10**(g/20)
        if bus.ndim == 1: bus[s:s+len(y)] += y*g
        elif y.ndim == 2: bus[:, s:s+y.shape[1]] += y*g
        else: bus[0, s:s+len(y)] += y*g*math.cos((p+1)*math.pi/4)*1.414; bus[1, s:s+len(y)] += y*g*math.sin((p+1)*math.pi/4)*1.414
    for t, ln, g in ep.voice:
        x, sr = sf.read(ln.path); x = sg.resample_poly(x, 2, 1); loud = np.sqrt((x**2).mean()); x = comp(x/max(loud, 1e-4)*.13); shout = ln.text.upper() == ln.text and len(ln.text) > 4
        if shout: x = np.tanh(1.9*sg.sosfilt(sg.butter(1, [1200, 5000], 'bandpass', fs=SR, output='sos'), x)*.8+1.5*x)*.85
        y = voicefx(x, ln.opts); put(V, t-(.09 if ln.opts.get('fx') == 'radio' else 0), y, g+(1.5 if shout else 0)+ln.opts.get('vol', 0))
    for t, name, g, k in ep.sfxs:
        k = dict(k); p = k.pop('pan', 0.); put(X, t, FX[name](**k), g-4, p)
    for t, name, g, d in ep.beds: d = (ep.end-t) if d is None else d; y = BEDS[name](d); y = fade(y, min(.4, d/4), min(.4, d/4)); put(B, t, y, g)
    for i, (t, st, g, d, k) in enumerate(ep.music): d = (ep.end-t) if d is None else d; (put(M, t, compose(st, d, k.get('seed', i)), g+16) if d > .3 else None)
    side = np.sqrt(lp(V**2, 6, 1).clip(0)); duck = 1/(1+7*side/.13*.35); duck = lp(duck, 8, 1)
    m = V[None]*1.05+X*(1-.25*(1-duck))+M*duck+B; m = np.tanh(m*.95)
    sf.write(out+'.raw.wav', m.T, SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',out], check=True); os.remove(out+'.raw.wav')
    return master(out)

def master(wav, ceil=-1.0):
    """AAC can overshoot the limiter by a few dB on hard transients: encode, measure the true peak of the *decoded* file, tighten the limiter until it stays under `ceil`."""
    aac = wav[:-4]+'.m4a'; lim = -1.5
    for _ in range(8):
        subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-af',f'aresample=192000,alimiter=limit={10**(lim/20):.4f}:level=0:attack=2:release=40,aresample=48000','-c:a','aac','-b:a','256k',aac], check=True)
        r = subprocess.run(['ffmpeg','-hide_banner','-i',aac,'-af','ebur128=peak=true','-f','null','-'], capture_output=True, text=True).stderr; r = r[r.rindex('Summary'):]
        tp = float(r[r.index('Peak:')+5:].split()[0]); print(f'master: limiter {lim:.1f} dB -> encoded true peak {tp:.1f} dBFS', flush=True)
        if tp <= ceil: break
        lim -= max(.4, min(1.5, (tp-ceil)*.6))
    return aac

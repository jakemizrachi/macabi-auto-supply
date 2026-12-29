# Executed inside stage.py. World coordinates are 1080x1920; (plate px of the 768x1344 painting - (6,0)) * 1.4286.
import props as pr
NIGHT = dict(light=.80, lside=1., rim=.7); DIM = dict(light=.30, lside=1., rim=1.); DAY = dict(light=1., lside=1., rim=0.); IN = dict(light=.97, lside=-1., rim=0.)
def lamp(c, x, y, r, t, k=0, a=.30): f = 1-.05*math.sin(t*13+k)-.05*math.sin(t*7.3+k*2); glow(c, x, y, r, (255,214,120), a*f)
def beam(c, x, y, w, h, a=.16):
    p = skia.Path(); p.moveTo(x-26, y); p.lineTo(x+26, y); p.lineTo(x+w, y+h); p.lineTo(x-w, y+h); p.close(); sh = skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y+h)], [col((255,220,140), a), col((255,220,140), 0)]); q = skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kScreen); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16)); c.drawPath(p, q)
def _street_night(c, t, sh):
    p = plate('street_night') if isinstance(sh.bg, str) else None
    pr.stars(c, t, 22, 1, 0, 560, 250, 1060)
    if p is not None:
        pr.traffic(c, t, (604, 1078), (1010, 1300), .05, .58, 5.2, sh.seed_off if hasattr(sh, 'seed_off') else 1.2); pr.traffic(c, t, (640, 1076), (1200, 1210), .05, .5, 6.7, 4.1, away=True)
        pr.patch(c, p, [(692,770), (716,770), (722,1130), (736,1204), (690,1204), (704,1130)]); pr.patch(c, p, [(934,400), (958,400), (968,1140), (990,1400), (908,1400), (928,1140)])
    lamp(c, 881, 440, 260, t); lamp(c, 699, 782, 130, t, 2); lamp(c, 621, 932, 80, t, 4); beam(c, 881, 452, 250, 900); pr.motes(c, t, 16, 3, (255,226,160), 560, 1500, .35)
_amb('street_night', light=NIGHT, shadow=(-.55, .19, .55), live=_street_night, moon=(604,248,170), wind=[(.12,.20,.26,.20),(.30,.36,.20,.16),(.92,.51,.08,.05)], vig=.42)
def _night_sky(n=30, y1=700): 
    def f(c, t, sh): pr.stars(c, t, n, 2, 0, y1)
    return f
_amb('facade_night', light=dict(light=.62, lside=-1., rim=.9), shadow=(0, 0, 0), wind=[(.05,.45,.10,.16),(.80,.32,.09,.17),(.08,.80,.12,.12),(.88,.80,.12,.12)], vig=.45)
def _roofs(c, t, sh): pr.stars(c, t, 30, 2, 0, 600); pr.traffic(c, t, (520, 1360), (560, 1330), .06, .06, 5)
_amb('rooftops_night', light=dict(light=.45, lside=1., rim=1.), shadow=(0, 0, 0), live=_roofs)
def _towers(c, t, sh): pr.stars(c, t, 30, 3, 0, 900); pr.drift_clouds(c, t, 1500, 5, 1.1, .20)
_amb('towers_night', light=dict(light=.5, lside=1., rim=1.), shadow=(0, 0, 0), live=_towers, par=.25, moon=(547,355,190))
def _clouds(c, t, sh): pr.stars(c, t, 40, 4, 0, 1000); pr.drift_clouds(c, t, 1650, 6, 1.4, .22, sp=22)
_amb('clouds_night', light=dict(light=.62, lside=1., rim=1.), shadow=(0, 0, 0), live=_clouds, par=.6, moon=(793,412,290))
_amb('citywide_night', light=dict(light=.75, lside=1., rim=.6), shadow=(-.4, .10, .4), live=_night_sky(40, 900))
_amb('moon', light=dict(light=.92, lside=-1., rim=.6), shadow=(.7, .12, .5), live=_night_sky(34, 800), vig=.5)
_amb('space', light=dict(light=.85, lside=-1., rim=.8), shadow=(0, 0, 0), live=_night_sky(46, 1500), vig=.5)
def _dustlight(c, t, sh): pr.motes(c, t, 18, 5, (255,250,230), 300, 1400, .30, 8)
_amb('bedroom', light=IN, shadow=(.25, .10, .28), live=_dustlight, vig=.28, par=.08)
for n in ('office', 'interview', 'livingroom', 'kitchen', 'hallway', 'gym'): _amb(n, light=IN, shadow=(.25, .10, .28), live=_dustlight, vig=.28, par=.35)
_amb('bedroom_old', light=dict(light=.6, lside=-1., rim=.3), shadow=(.3, .1, .3), live=_dustlight, vig=.5, par=.08)
_amb('bedroom_future', light=dict(light=.85, lside=1., rim=.5), shadow=(.3, .1, .3), vig=.35, par=.08)
_amb('wasteland', light=dict(light=.85, lside=1., rim=.4), shadow=(-.6, .12, .4), live=lambda c, t, sh: pr.motes(c, t, 30, 6, (230,170,110), 200, 1800, .5, -6), vig=.45)
_amb('deskmacro', light=IN, shadow=(.4, .12, .35), vig=.35); _amb('floormacro', light=dict(light=.8, lside=1., rim=0), shadow=(.4, .12, .35), vig=.4)
_amb('sky_day', light=DAY, shadow=(0, 0, 0), vig=.18)
_amb('street_day', light=DAY, shadow=(-.45, .15, .32), wind=[(.12,.22,.26,.22),(.30,.36,.20,.16)], vig=.18)
for n in ('citywide_day', 'plaza_day', 'porch'): _amb(n, light=DAY, shadow=(-.4, .12, .32), vig=.18)
_amb('facade_day', light=DAY, shadow=(0, 0, 0), vig=.2)
def _resto(c, t, sh): pr.motes(c, t, 14, 7, (255,210,140), 200, 1500, .3, 6)
_amb('restaurant', light=dict(light=.9, lside=1., rim=.4), shadow=(-.3, .10, .4), live=_resto, vig=.42)
def _fount(c, t, sh): pr.stars(c, t, 26, 8, 0, 600); pr.motes(c, t, 34, 9, (190,255,150), 500, 1500, .8, 5)
_amb('fountain', light=dict(light=.72, lside=1., rim=.8), shadow=(-.4, .14, .42), live=_fount, vig=.42)

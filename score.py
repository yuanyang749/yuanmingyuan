"""圆明园 · 水云间。55 s, D pentatonic, original two-part score and soundscape."""
import numpy as np
from scipy import signal
from scipy.io import wavfile

rate = 48000
rng = np.random.default_rng(129)
intro = 7
mix = np.zeros(((intro + 48) * rate, 2))
tau = 2 * np.pi


def times(length):
    return np.arange(round(length * rate)) / rate


def smooth(x):
    return .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))


def noise(t, lo, hi):
    filt = signal.butter(2, [lo, hi], 'bandpass', fs=rate, output='sos')
    y = signal.sosfilt(filt, rng.standard_normal(len(t)))
    return y / y.std()


def drift(t, speed):
    grid = np.arange(0, t[-1] + 1 / speed, 1 / speed)
    return np.interp(t, grid, rng.standard_normal(len(grid)))


def put(at, sound, pan):
    i = round((intro + at) * rate)
    j = min(i + len(sound), len(mix))
    mix[i:j] += sound[:j-i, None] * np.sqrt([1-pan, 1+pan])


def freq(midi):
    return 440 * 2 ** ((midi - 69) / 12)


# A silk string's higher modes decay first. Sliding notes soften as the left hand
# moves on the soundboard. A quieter second string rings in sympathy.
def qin(at, key, gain, bend=0):
    f = freq(key)
    t = times(4.4)
    slide = smooth((t - .26) / .42)
    cents = 5*np.exp(-27*t) + slide * (bend * 100 + (3 if bend else .5)*np.sin(t*27))
    phase = tau * np.cumsum(f * 2**(cents/1200)) / rate
    touch = rng.uniform(.133, .199)
    y = np.zeros_like(t)
    for h in range(1, 20):
        level = np.sin(tau/2 * h*touch) / (h**1.18 * np.sin(tau/2*touch))
        level *= np.exp(-f*h/4500) * (.77 + .41 * rng.random())
        mode = phase * h * (1 + .000065*h*h)
        decay = (.89 + f/570 + .2*h + .037*h*h) * rng.uniform(.89, 1.1)
        y += level * np.exp(-decay*t) * np.sin(mode)
        if h < 5:
            y += .115 * level * np.exp(-.75*decay*t) * np.sin(mode*1.0022 + .6)
    # Bridge/body attack and a soft fingertip noise.
    y += .22*noise(t, 180, 640)*np.exp(-54*t) + .1*noise(t, 1350, 3500)*np.exp(-75*t)
    y *= smooth(t / .003) * smooth((t[-1]-t) / .4)
    put(at, .145*gain*y, -.2 + .0019*(key-57))


# Phrases include grace notes, portamento, and a tapering air column.
def xiao(at, gain, contour):
    stamps, keys = np.array(contour).T
    length = stamps[-1]
    t = times(length)
    pitch = np.interp(t, stamps, keys)
    vibrato = np.sin(tau*np.cumsum(4.65+.26*drift(t, 4))/rate)
    pressure = (.91 + .056*drift(t, 3) + .018*drift(t, 12) + .025*vibrato)
    pressure *= smooth(t/.21) * smooth((length-t)/.43)
    pitch += .05*drift(t, 3) + .012*drift(t, 33) + .093*vibrato*smooth(t/.62)
    pitch -= .42*np.exp(-13*t) + .23*(1-smooth((length-t)/.34))
    phase = tau * np.cumsum(freq(pitch) * (1+.0018*noise(t, 31, 185))) / rate
    y = np.sin(phase) + .22*pressure*np.sin(2*phase-.3) + .13*np.sin(3*phase+.6)
    y += pressure**2 * (.052*np.sin(4*phase+.8) + .022*np.sin(5*phase))
    air = .12*noise(t, 540, 1200) + .061*noise(t, 1550, 3700)
    y = y * pressure + air * (np.sqrt(pressure) + .16*smooth(t/.06)*np.exp(-8*t))
    put(at, .066*gain*y, .23)


# Opening, first court, and the lake beyond the hall.
strings = [
    (.42,50,.9), (.95,57,.58), (1.37,64,.64), (1.78,66,.82,3), (3.31,69,.54),
    (4.15,59,.61), (5.25,54,.41), (5.81,57,.45), (6.13,62,.74),
    (7.26,45,1), (7.41,52,.54), (7.67,57,.68), (8.58,64,.68),
    (9.37,66,.87,-2), (10.56,62,.61), (11.09,59,.69), (12.04,57,.52),
    (13.04,50,.81), (13.71,57,.54), (14.18,62,.74), (15.55,64,.5),
    (16.5,54,.53), (17.22,57,.51), (17.66,62,.59), (18.35,66,.59),
    # Winding water, a brief solo, then the wide view across Fuhai.
    (19.2,47,.8), (19.52,54,.5), (19.97,59,.74), (20.62,66,.77),
    (20.93,69,.58), (21.47,71,.75,-2), (22.51,66,.6), (22.93,64,.48),
    (23.56,62,.72), (24.2,57,.55), (24.73,62,.41), (24.88,64,.42),
    (25.10,50,.93), (25.15,57,.6), (25.25,66,.71), (25.43,69,.62),
    (26.88,62,.5), (27.8,59,.63), (28.48,66,.54), (29.62,52,.61),
    (30.16,57,.46), (30.57,64,.56), (31.76,57,.4),
    # Water clock, distant birds and a descending cadence.
    (32.6,54,.74), (32.85,59,.51), (33.49,66,.65), (34.38,71,.59),
    (35.07,69,.55), (35.79,66,.57,-2), (37.07,52,.51), (37.58,57,.57),
    (38.38,64,.47), (39.21,50,.9), (39.49,57,.55), (40.27,66,.66),
    (41.22,59,.64), (42.03,54,.45), (42.57,57,.57), (43.45,64,.53),
    (44.6,50,.8), (44.71,57,.52), (44.89,62,.72), (45.31,74,.27),
]
for note in strings:
    qin(*note)

xiao(2.63, .72, [(0,64),(.23,66),(1.2,66),(1.4,69),(2.35,69),(2.47,71),
                 (2.63,69),(2.9,66),(3.7,66)])
xiao(8.14, .67, [(0,62),(.17,64),(1.22,64),(1.36,66),(1.55,64),
                 (1.87,62),(3.45,62)])
xiao(13.35, .77, [(0,66),(.26,69),(1.13,69),(1.27,71),(1.9,71),
                  (2.14,74),(3.15,74),(3.3,71),(3.9,71),(4.18,69),(5.15,69)])
xiao(24.98, .85, [(0,69),(.25,71),(.72,71),(.91,74),(2.55,74),(2.68,76),
                  (2.89,74),(3.21,71),(3.86,71),(4.18,69),(5.06,69),
                  (5.25,66),(6.06,66)])
xiao(35.96, .56, [(0,69),(.32,66),(1.03,66),(1.28,64),(2.63,64)])
xiao(39.17, .76, [(0,64),(.22,66),(1.17,66),(1.42,69),(2.12,69),
                  (2.36,66),(3,66),(3.14,64),(4.04,64),(4.29,62),(6.45,62)])

# Two small birds answer across the water.
for start, pan in [(1.3,-.67), (11.83,.54), (17.16,-.55), (23.69,.47), (41.5,-.74)]:
    for j, base in enumerate([1750, 2190, 1890]):
        t = times(rng.uniform(.095,.175))
        phase = tau*np.cumsum(base*(1+.2*np.sin(t*23 + j) + .036*np.sin(t*87)))/rate
        y = np.sin(phase) * np.sin(np.pi*t/t[-1])**2
        put(start+.195*j, .006*y, pan)

# A low, spacious introduction for the plan of the three gardens.
for note in [(-6.60, 38, .82), (-6.31, 45, .71), (-5.9, 57, .50),
             (-4.7, 62, .56), (-4.16, 64, .59, 2), (-3.26, 69, .47),
             (-2.09, 59, .46), (-1.73, 57, .49), (-.97, 52, .61)]:
    qin(*note)

# Early reflections and a darker, diffuse tail in the garden.
t = times(3.5)
for channel in range(2):
    impulse = noise(t, 135, 3600) * np.exp(-t*2.35) * smooth((t-.026)/.04)
    impulse *= .35 / np.linalg.norm(impulse)
    for delay, level in [(.018,.12),(.041,.1),(.065,.084),(.096,.069)]:
        impulse[int(rate*(delay+.003*channel))] += level
    mix[:,channel] += signal.oaconvolve(mix[:,channel], impulse)[:len(mix)]

# Air among trees, lake lapping against stone, then layered fountain spray.
t = times(intro+48)-intro
water = .14 + .64*smooth((t-11)/2) + .22*smooth((t-23)/2)
fountain = smooth((t-31.3)/1.7)*smooth((39.6-t)/1.7)
for channel in range(2):
    rustle = .00155*noise(t, 125, 640) + .00076*noise(t, 850, 3200)
    mix[:,channel] += rustle*(1+.19*drift(t, .53))
    lap = .0023*noise(t, 260, 1150) + .00135*noise(t, 1200, 4200)
    mix[:,channel] += lap * water * np.maximum(.1, .65+.26*drift(t, 1.08)+.08*drift(t, 12))
    spray = .0044*noise(t, 240, 950) + .004*noise(t, 1150, 6500)
    mix[:,channel] += spray * fountain * (1+.078*drift(t, 4.8))
for start in rng.uniform(12.5, 46.8, 320):
    intensity = .22 + .78*fountain[int((start+intro)*rate)]
    t1 = times(.11)
    bubble = np.sin(tau*rng.uniform(480,2400)*t1*(1+.84*t1))
    put(start, .011*intensity*bubble*np.exp(-46*t1)*smooth(t1/.004), rng.uniform(-.9,.9))

mix *= (smooth((t+intro)/.64)*smooth((48-t)/2.75))[:,None]
mix *= min(.78/np.max(np.abs(mix)), .071/np.sqrt(np.mean(mix**2)))
print('peak/rms dBFS',20*np.log10([np.max(np.abs(mix)),np.sqrt(np.mean(mix**2))]))
wavfile.write('score.wav', rate, np.round(mix*32767).astype(np.int16))

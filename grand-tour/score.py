"""画中行 · original synthesized string and flute score, 48 kHz."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from src.ensemble import play

rate = 48000
rng = np.random.default_rng(129)
intro = 0
mix = np.zeros((420 * rate, 2),np.float32)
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
from functools import lru_cache
@lru_cache(None)
def string(key,bend):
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
    return y.astype(np.float32)

def qin(at,key,gain,bend=0):
    put(at, .145*gain*string(key,bend), -.2 + .0019*(key-57))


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


# Sections share a five-note mode. Each phrase has its own duration and breath.
import json
route=json.load(open('work/route.json'))
roots=[38,45,47,40,42,38,47,45,38,42,47,40,45,38]
steps=[50,52,54,57,59,62,64,66,69,71,74,76,78]
patterns=[[3,5,6,7,8,6,5],[5,4,3,1,4,3],[4,6,7,9,8,6,4,3],
 [1,3,6,5,4,3,1],[7,8,10,9,8,5],[5,6,4,3,4,3,0],
 [0,3,4,5,7,5,4,3],[4,3,1,3,5,6,5],[3,4,6,5,3,1,0],
 [2,3,5,4,2,1,3],[5,6,8,10,8,7,5],[3,5,6,5,4,1]]
for j,shot in enumerate(route):
    start,i,span=shot['start'],shot['id'],shot['duration']
    if i in [34,49,52,61]:continue
    key=roots[(j+j//5)%len(roots)] if i not in (0,68,71,70) else 38
    gain=(.71 if i in (53,51,54,60) else 1)*rng.uniform(.75,1.01)
    if i in (1,3,23,29,51,53):gain*=.79
    qin(start+.28,key,.83*gain)
    if j%3!=1:qin(start+.55,key+7,.53*gain)
    pat=patterns[(j*5+j//9)%len(patterns)]
    if i==68:pat=[5,4,3,1,0,3,5,0]
    if i==0:pat=[0,3,5,7,8,5,4,3]
    if j%4==3:pat=pat[1::2]
    stamps=np.cumsum(rng.choice([.45,.55,.95,1.24,1.68],len(pat)))
    stamps=.44+stamps*(span-(3.15 if i==68 else 1.24))/stamps[-1]
    for k,(sec,idx) in enumerate(zip(stamps,pat)):
        if k==2 and j%5==1:qin(start+sec-.141,steps[max(0,idx-1)],.31*gain)
        slide=-2 if idx in [6,7,9] and k==2 and j%3==0 else 0
        qin(start+sec,steps[idx],gain*rng.uniform(.38,.75),slide)
    if j%3==1 and i not in [51,53,54,67,68] or i in [8,32,42,70,71]:
        melody=patterns[(j+6)%len(patterns)][:5]
        pitch=[steps[5+n%6] for n in melody]
        contour=[(0,pitch[0]-.82),(.2,pitch[0])]
        for k,note in enumerate(pitch[1:]):
            at=.81+k*.92
            contour.extend([(at,contour[-1][1]),(at+.157,note)])
        contour.append((5.95,pitch[-1]))
        xiao(start+.65,.57*gain,contour)
    if j%4==2 and i!=53:
        for k,base in enumerate(rng.choice([1750,2010,2410,2250],3)):
            t=times(rng.uniform(.091,.17))
            phase=tau*np.cumsum(base*(1+.14*np.sin(t*23+k)+.026*np.sin(t*87)))/rate
            put(start+1.7+.243*k,.006*np.sin(phase)*np.sin(np.pi*t/t[-1])**2,.68*(-1)**(j//4))
mix*=.81
play(mix,rate,put,route)
print('Instruments complete',flush=True)
t=times(3.2)
for channel in range(2):
    ir=noise(t,135,3600)*np.exp(-t*2.21)*smooth((t-.026)/.04)
    ir*=.374/np.linalg.norm(ir)
    for delay,level in [(.018,.12),(.041,.1),(.065,.084),(.096,.069)]:
        ir[int(rate*(delay+.003*channel))]+=level
    mix[:,channel]+=signal.oaconvolve(mix[:,channel],ir.astype('f'))[:len(mix)]

# Let the listener hear the water a little before the cut. Spray, bubbles and rustle
# each have a separate envelope. Keep the pool close in the second Haiyantang take.
pools=[(289,296,.87),(307,331,.95),(316,323,.7),(331,336,.3),(402.8,411,1.08)]
for start in range(0,420,10):
    t=times(11)
    offset=t+start
    env=smooth(t)*smooth(11-t)
    lap=.21+.6*(.5-.5*np.cos(.19*offset))
    mist=0
    for a,b,k in pools:mist+=k*smooth((offset-a+.71)/1.13)*smooth((b+.52-offset)/1.32)
    for channel in range(2):
        air=.00141*noise(t,130,670)+.00074*noise(t,902,3402)
        waves=.00237*noise(t,210,1290)+.00144*noise(t,1200,4610)
        spray=.0053*noise(t,260,1190)+.0049*noise(t,1650,7280)
        y=air*(1+.2*drift(t,.42))+waves*lap*np.maximum(.1,.65+.23*drift(t,1.14)+.08*drift(t,11))
        y+=spray*mist*(1+.09*drift(t,5.1))
        put(start,y*env*.707,channel*2-1)
    for second in rng.uniform(.04,9.94,108):
        volume=.172+.73*mist[int(second*rate)]
        if volume<.2 and rng.random()>.27:continue
        tt=times(.125)
        y=np.sin(tau*rng.uniform(490,2280)*tt*(1+.88*tt))
        put(start+second,.012*volume*y*np.exp(-45*tt)*smooth(tt/.004),rng.uniform(-.88,.88))
mix[-4*rate:]*=smooth(times(4)[::-1]/3.41)[:,None]
mix*=min(.78/np.max(np.abs(mix)),.069/np.sqrt(np.mean(mix**2)))
print('peak/rms dBFS',20*np.log10([np.max(np.abs(mix)),np.sqrt(np.mean(mix**2))]),flush=True)
wavfile.write('work/score.wav',rate,np.round(mix*32767).astype(np.int16))

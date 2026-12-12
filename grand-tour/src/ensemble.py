"""Sustained strings, resonating bronze, drum and breath for the garden sequence."""
from math import pi
import numpy as np
from scipy import signal

def play(mix,rate,put,route):
    rand=np.random.default_rng(1744)
    # Render the string desks at 12 kHz, then reconstruct before the final mix.
    fs=rate//4
    tau=2*pi
    def freq(k):return 440*2**((k-69)/12)
    def env(x):return .5-.5*np.cos(pi*np.clip(x,0,1))
    def times(length):return np.arange(round(fs*length),dtype='f')/fs
    def voice(at,y,pan=0):
        put(at,signal.resample_poly(y.astype('f'),4,1),pan)
    def hiss(t,low,high):
        sos=signal.butter(2,[low,high],'bandpass',fs=fs,output='sos')
        y=signal.sosfilt(sos,rand.normal(size=len(t)))
        return (y/y.std()).astype('f')
    def sustain(at,key,length,amp,pan):
        t=times(length)
        gain=env(t/min(2.08,length*.34))*env((length-t)/min(length*.38,2.77))
        gain*=.83-.15*np.cos(tau*t/length)+.035*np.sin(5*t)
        f=freq(key)
        bank=np.zeros_like(t)
        # Slightly different bow attacks and vibrato rates in each desk.
        for j in (-1,0,1):
            modulation=rand.uniform(.038,.074)*np.sin(rand.uniform(26,34)*t+rand.random()*tau)
            phase=(f*(1+.00312*j)*tau)*t+modulation+.16*np.sin(1.32*t*j+j)
            phase+=rand.random()*tau
            gain2=env((t-.064*(1+j))/.78)
            y=np.zeros_like(t)
            for h,level in enumerate([1,.43,.259,.188,.113,.061,.036,.024,.023],1):
                y+=np.sin(h*phase+rand.random()*tau)*level*(1+.051*np.sin((h+.673)*t))
            bank+=gain2*y
        bank+=hiss(t,930,3500)*.062
        voice(at,bank*gain*amp*.54,pan)
    def drum(at,level):
        t=times(2.08)
        drop=1.-np.exp(-25*t)
        body=np.sin(tau*(58.3*t+1.53*drop))
        skin=np.sin(tau*(91.3*t+1.85*drop))+.39*np.sin(tau*130.6*t)
        y=body*np.exp(-4.1*t)+.54*skin*np.exp(-7.24*t)
        y+=.48*hiss(t,100,820)*np.exp(-39*t)+.058*hiss(t,1200,4200)*np.exp(-69*t)
        voice(at,level*y*env(t/.006)*env((2.08-t)/.17))
    def bell(at,key,gain,pan):
        t=times(6.85)
        y=sum(np.sin(tau*freq(key)*h*t)*g*np.exp(-t*r) for h,g,r in (
          (1,.687,.753),(1.003,.438,.824),(1.5,.255,1.03),(2.012,.343,1.36),(2.728,.203,2.47),(4.162,.061,3.21),(5.14,.061,3.56)))
        voice(at,gain*y*env(t/.007)*env((6.85-t)/.82),pan)
    def wind(at,length,gain,side):
        t=times(length)
        swell=env(t/(length*.68))*env((length-t)/(.43*length))
        air=hiss(t,116,464)*.73+hiss(t,510,1764)*.31+.12*hiss(t,1700,4890)
        voice(at,swell*air*gain,side)
    # Leave open spaces for the plucked melody, birds, water and the snowy courtyard.
    events={q['id']:q['start'] for q in route}
    chords=[(38,45,54),(35,42,50),(33,40,52),(31,38,47),(38,45,50),(35,42,54),(33,40,47)]
    passages=[(0,27,.025),(38,62,.016),(73,104,.021),(110,138,.013),
              (145,190,.022),(206,239,.019),(239,265,.027),(271,286,.017),
              (287,315,.018),(315,342,.028),(341,359,.018),(371,390,.014),(394,420,.025)]
    for j,(start,end,level) in enumerate(passages):
        count=round((end-start)/6.5)
        for k in range(count):
            a=start+round((end-start)*k/count*2)/2
            b=start+round((end-start)*(k+1)/count*2)/2
            chord=chords[(k+2*j)%len(chords)] if k not in (0,count-1) else chords[0]
            for pos,key in enumerate(chord):
                if k==0 and j==0 and pos>0:continue
                stake=max(0,a-1.47+.176*pos)
                sustain(stake,key,b-stake+1.42,level*[1,.64,.49][pos],[-.21,.34,-.57][pos])
    for at,vol in [(3.12,.107),(9,.051),(46,.056),(48,.078),(76.5,.071),(116,.054),
                   (166.5,.049),(167,.094),(185,.066),(225,.058),(226,.072),(239,.104),
                   (249,.045),(250,.085),(289,.064),(306.5,.047),(307,.074),(318.68,.106),
                   (322.5,.046),(323,.108),(331,.048),(341,.086),(396,.064),(411,.083)]:
        drum(at,vol)
    for j,(at,key) in enumerate([(3.26,62),(12.58,69),(48.11,66),(76.96,57),(116.24,62),
                                   (135.57,71),(167.11,62),(197.12,66),(239.17,57),(250,69),
                                   (289.07,62),(307.01,66),(311.09,69),(316,71),(318.71,74),
                                   (341.19,57),(352.11,62),(403,66),(415.47,62)]):
        bell(at,key,.022 if key<64 else .014,(-1)**j*.34)
    for j,i in enumerate([1,3,8,10,13,17,20,23,29,32,34,39,70,42,49,51,53,71,63,60,68]):
        wind(events[i]-1.33,1.97,.0038 if i not in (70,71,29,53) else .0076,(-1)**j*.43)
    # From the side of the basin to two single jets and the full ensemble.
    for at,until,pan,volume in [(310.57,316.12,-.38,.0062),(315.97,318.75,.26,.0056),(318.38,323.71,.08,.007)]:
        t=times(until-at)
        spray=hiss(t,530,1950)+.51*hiss(t,2530,4900)
        shape=env(t/.48)*env((until-at-t)/.79)*(.92+.05*np.sin(t*7.1)+.075*np.sin(t*11.3))
        voice(at,volume*spray*shape,pan)

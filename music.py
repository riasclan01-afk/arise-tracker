"""Render three original stereo synth mixes in sections. Requires Python and NumPy."""
from pathlib import Path
import numpy as np
import wave, math, functools

folder = Path(__file__).resolve().parent / 'build' / 'audio'
folder.mkdir(parents=True, exist_ok=True)
rate = 44100
tau = 2 * math.pi
mixes = [
    ('coast', 1800, 104, 38, [[0,-4,3,-2],[0,3,5,-2],[0,7,-4,3],[0,5,3,-2]]),
    ('drive', 2700, 124, 40, [[0,3,-2,-4],[0,5,-2,3],[0,-4,-2,5],[0,3,7,5]]),
    ('dusk', 1167, 84, 36, [[0,-2,-4,-2],[0,3,-4,5],[0,5,-2,-4],[0,7,3,-2]])
]
# Stereo voices and room tails are cached by note. Only a few bars are in memory.
@functools.lru_cache(360)
def voice(kind, pitch, length):
    t = np.arange(round(length * rate)) / rate
    remaining = length - t
    rng = np.random.default_rng(830+pitch)
    f = 440 * (2 ** ((pitch - 69) / 12))
    x = tau * f * t
    if kind == 'kick':
        v = np.sin(tau*(48*t+1.8*(1-np.exp(-t*85))))*np.exp(-t*10)
        v += .13*rng.normal(size=t.size)*np.exp(-t*500)
    elif kind == 'hat':
        v = np.diff(rng.normal(size=t.size+1))*.24*np.exp(-t*32)
    elif kind == 'clap':
        v = rng.normal(size=t.size)
        v = np.convolve(v,[.12,.25,.1,-.1,-.25,-.12],'same')*(np.exp(-t*15)+np.exp(-abs(t-.027)*100))
    elif kind == 'bass':
        v = np.tanh(1.3*np.sin(x)+.44*np.sin(x*2)+.19*np.sin(x*3))
        v *= np.exp(-t*1.8)*np.minimum(1,t*100)
    elif kind == 'pad':
        v = sum(np.sin(x*r*(1+detune))/(r**1.6) for detune in [-.003,.002] for r in [1,2,3,4])*.41
        v *= np.minimum(1,t*2.8)*np.minimum(1,remaining*1.8)*(.83+.17*np.sin(4*t))
    else:
        v = np.sin(x+.55*np.sin(2*x)*np.exp(-t*10))+.24*np.sin(2.003*x)+.13*np.sin(3*x)
        v *= np.exp(-t*(6 if kind=='pluck' else 2.8))*np.minimum(1,t*95)
    return (v*np.minimum(1,remaining*80)).astype(np.float32)

def render(name,seconds,bpm,root,progressions):
    rng=np.random.default_rng(20261214+bpm)
    beat=60/bpm
    n=round(beat*rate*4)
    frames=seconds*rate
    bars=math.ceil(frames/n)
    tail=np.zeros((n*4,2),dtype=np.float32)
    def play(kind,at,vol,pitch=0,duration=.5,pan=0):
        wavelet=voice(kind,pitch,duration)
        def add(start,gain,position):
            i=round(rate*start)
            tail[i:i+len(wavelet),0]+=wavelet*(gain*(1-position))
            tail[i:i+len(wavelet),1]+=wavelet*(gain*(1+position))
        add(at*beat,vol,pan)
        if kind in ('pluck','bell'):
            add((at+.75)*beat,vol*.33,-.48)
            add((at+1.5)*beat,vol*.17,.5)
            add((at+2.25)*beat,vol*.085,-pan)
    with wave.open(str(folder/(name+'.wav')),'wb') as out:
        out.setparams((2,2,rate,0,'NONE',''))
        for bar in range(bars):
            section=bar//16
            if bar%16==0:
                melody=rng.choice([0,2,3,5,7,10,12],size=8)
                offset=rng.choice([0,0,5,-2])
                phrase=progressions[int(rng.integers(len(progressions)))]
            key=int(root+offset+phrase[(bar//2)%4])
            chord=[0,4 if key-root-offset in (-2,-4,3) else 3,7,10]
            quiet=section%8 in (0,7) or bar>=bars-12
            breakbeat=bar%16==15 or bar>=bars-4
            if bar%2==0:
                for k,p in enumerate(chord): play('pad',0,.083,key+12+p,beat*9.2,[-.18,.33,-.33,.18][k])
            if not breakbeat:
                for j in ([0,2] if quiet else [0,1,2,3]):
                    play('kick',j,.42 if not quiet else .28)
                if not quiet or name=='dusk':
                    for j in [1,3]:play('clap',j,.16,0,.32,.08)
                for j in range(4):
                    play('hat',j+.51,.092 if not quiet else .044,0,.19,.18)
                    if not quiet and rng.random()>.46:play('hat',j+.76,.056,1,.14,-.27)
                for j in ([0,2.5] if quiet else [.02,.5,1.5,2.01,2.5,3.5]):
                    play('bass',j,.21,int(key+(12 if j==2.5 and bar%4==2 else 0)),beat*(1.4 if quiet else .43))
            if not quiet and section%3!=1:
                for j in range(8):
                    if j%4!=0 and rng.random()<.83:
                        play('pluck',j*.5,.071,key+24+chord[(j+bar//4)%4],.64,.24 if j%2 else -.24)
            if bar%4<3 and section%5!=2:
                for j,at in enumerate([0,1.5,2.5,3.5] if not quiet else [0,2.5]):
                    if j==0 or rng.random()>.26:
                        play('bell',at,.103,int(root+offset+24+melody[(bar%2)*4+j]),1.5,.13)
            take=min(n,frames-bar*n)
            block=tail[:take]
            if bar<4 or bar>=bars-6:
                t=np.arange(take)+bar*n
                block*=np.clip(np.minimum(t/(rate*3),(frames-t)/(rate*9)),0,1)[:,None]
            out.writeframesraw((np.tanh(block*1.27)*31700).astype('<i2').tobytes())
            tail[:-n]=tail[n:]
            tail[-n:]=0
    print(name, seconds, 'seconds', flush=True)
for mix in mixes:
    render(*mix)

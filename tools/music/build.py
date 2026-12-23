"""Composes assets/lofi.mp3: an original 64-second space-lofi loop, made from scratch with numpy (no samples). Needs numpy and ffmpeg.
Everything wraps around the end of the loop, so echoes of the last bar are heard in the first and the seam is silent.
The file holds PAD seconds of the loop's other end on each side; app.js loops between PAD and PAD+length."""
import subprocess
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parents[2]/'assets'/'lofi.mp3'
SR=44100; BEAT=1.; BARS=16; N=int(SR*BEAT*4*BARS); PAD=.25          # 60 beats a minute, 64 seconds
rng=np.random.default_rng(11); hz=lambda m:440*2**((m-69)/12); T=lambda s:np.arange(int(s*SR))/SR; P2=2*np.pi
bus={k:np.zeros((N,2)) for k in('pad','sub','arp','star','keys','drum','pass')}
def put(name,beat,snd,gain=1,pan=0):     # pan: -1 left, 1 right, or an array that moves
    i=(int(beat*BEAT*SR)+np.arange(len(snd)))%N; a=(np.asarray(pan)+1)*np.pi/4
    np.add.at(bus[name],i,np.stack([snd*np.cos(a),snd*np.sin(a)],1)*gain*1.414)
def band(x,lo,hi,sl=2):                  # smooth band-pass over the whole (circular) signal
    f=np.fft.rfftfreq(len(x),1/SR); g=1/np.sqrt(1+(f/hi)**(2*sl))*(1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*sl)) if lo else 1)
    return np.fft.irfft(np.fft.rfft(x,axis=0)*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def swell(t,d,a,r): return np.sin(np.pi/2*np.clip(t/a,0,1))**2*np.sin(np.pi/2*np.clip((d-t)/r,0,1))**2
def pad(m,d):                            # three slightly detuned voices that breathe in and out
    t=T(d); f=hz(m); s=sum(np.sin(P2*f*c*h*t+rng.uniform(0,P2))/h**1.5 for c in(.9965,1,1.0035) for h in(1,2,3,4,5)); return s/3*swell(t,d,3,4)
def bell(m,d,k=1.6):
    t=T(d); f=hz(m); return (np.sin(P2*f*t)+.22*np.sin(P2*f*2.003*t)*np.exp(-t*3)+.08*np.sin(P2*f*5.01*t)*np.exp(-t*9))*np.exp(-t*k)*np.minimum(1,t/.008)*np.clip((d-t)/.3,0,1)
def rhodes(m,d):
    t=T(d); f=hz(m); return np.sin(P2*f*t+(.7*np.exp(-t*2.5)+.1)*np.sin(P2*f*t))*np.exp(-t*.9)*np.minimum(1,t/.02)*np.clip((d-t)/.6,0,1)
# two bars per chord: (bass, pad voicing, notes the arpeggio climbs)
song=[(41,(53,60,64,67,71),(65,72,76,79,83,79,76,72)),   # Fmaj9 with a raised fourth: the weightless one
      (40,(52,59,62,67,72),(64,67,72,74,79,74,72,67)),   # C over E
      (38,(50,57,60,64,69),(62,69,72,76,77,76,72,69)),   # Dm9
      (45,(52,57,60,67,71),(64,69,72,76,83,76,72,69)),   # Am9
      (41,(53,60,64,67,71),(65,72,76,79,84,79,76,72)),   # Fmaj9 again
      (43,(50,55,60,64,69),(62,67,72,76,81,76,72,67)),   # G6 suspended
      (40,(52,59,62,66,71),(64,71,74,78,83,78,74,71)),   # Em9
      (45,(52,57,60,64,71),(64,69,72,76,79,76,72,69))]   # Am9, home to F
for c,(root,ch,arp) in enumerate(song):
    o=c*8
    for k,m in enumerate(ch): put('pad',o-1.5,pad(m,12),.1,(-.8,.7,-.35,.45,0)[k])
    t=T(9.5); f=hz(root-12 if root>40 else root); put('sub',o-.5,(np.sin(P2*f*t)+.3*np.sin(P2*2*f*t))*swell(t,9.5,1.2,2.2),.2)
    for e in range(16):                  # the arpeggio thins out on every other chord, like stars going by
        if c%2 and e%4 in(1,3): continue
        put('arp',o+e*.5+(.06 if e%2 else 0),bell(arp[e%8],2.4,2.4),.07*rng.uniform(.7,1.1)*(.75+.25*np.sin(np.pi*e/15)),.55*np.sin(P2*e/8))
    for k,m in enumerate(ch[1:4]): put('keys',o+k*.05,rhodes(m,4.5),.07,(-.3,0,.3)[k]); put('keys',o+4.5+k*.05,rhodes(m,3),.045,(.3,0,-.3)[k])
for _ in range(34):                      # far-off twinkles
    put('star',rng.uniform(0,64),bell(int(rng.choice([88,91,93,95,96,100])),2.5,2.2),rng.uniform(.012,.032),rng.uniform(-.9,.9))
def heart(): t=T(.5); return np.sin(P2*(42*t+1.8*(1-np.exp(-t*24))))*np.exp(-t*8)*np.minimum(1,t/.006)
def brush(): t=T(.35); n=band(rng.standard_normal(len(t)),1200,4500); return n/np.abs(n).max()*np.exp(-t*13)*np.minimum(1,t/.012)
for bar in range(2,BARS):                # a slow, half-asleep beat
    put('drum',bar*4,heart(),.34); put('drum',bar*4+2.56,heart(),.2); put('drum',bar*4+2.02,brush(),.085,.1)
def flyby(d,m,way):                      # a planet passes: louder, then lower in pitch as it leaves, crossing the ears
    t=T(d); u=(t-d/2)/(d*.11); near=1/np.sqrt(1+u*u); shift=-.045*u*near      # Doppler
    tone=sum(np.sin(P2*np.cumsum(hz(m+q)*(1+shift))/SR)*g for q,g in((0,1),(7,.5),(12,.35)))
    n=rng.standard_normal(len(t)); lo,hi=(lambda x:x/np.abs(x).max())(band(n,120,420)),(lambda x:x/np.abs(x).max())(band(n,500,1900))
    return (.3*tone+1.0*lo*near+.75*hi*near**3)*near**1.6*np.sin(np.pi*t/d)**.5, way*u*near*.95
for beat,m,way in((3,53,1),(19,52,-1),(35,53,1),(51,55,-1)): s,p=flyby(10,m,way); put('pass',beat,s,.1,p)
# tape drift, in whole cycles so the loop still closes
x=np.arange(N)/N; drift=(.0014*np.sin(P2*9*x)+.0005*np.sin(P2*31*x))*SR
def tape(s): i=np.arange(N)+drift; k=np.floor(i).astype(int); w=(i-k)[:,None]; return s[k%N]*(1-w)+s[(k+1)%N]*w
n=int(7*SR); q=np.arange(n)/SR; hall=np.zeros((N,2)); hall[:n]=rng.standard_normal((n,2))*(np.exp(-q*.95)*np.minimum(1,q/.06))[:,None]; hall=band(hall,180,3600); hall/=np.sqrt((hall**2).sum(0))
H=np.fft.rfft(hall,axis=0); wet=lambda s,dry,g:dry*s+g*np.fft.irfft(np.fft.rfft(s,axis=0)*H,N,axis=0)
def pingpong(s,beats,fb,times):
    out=s.copy(); e=s
    for r in range(1,times+1): e=band(np.roll(e[:,::-1],int(beats*BEAT*SR),0),200,3200)*fb; out=out+e
    return out
open_=(.5-.5*np.cos(P2*2*x))[:,None]     # the pads brighten and darken twice per loop
pads=tape(bus['pad']); pads=band(pads,90,700)*(1-open_)+band(pads,90,2400)*open_
tide=(.72+.28*np.sin(P2*(4*x-.06)))[:,None]    # the pads swell towards each passing planet
part=dict(pad=wet(pads,1,.6)*.5*tide, sub=band(bus['sub'],28,400)*.5, arp=wet(pingpong(tape(band(bus['arp'],250,4200)),.75,.55,5),.8,.7)*1.35, star=wet(pingpong(bus['star'],1.25,.6,4),.6,1.)*2,
          keys=wet(tape(band(bus['keys'],120,2200)),.9,.6)*1.1, drum=wet(band(bus['drum'],30,4500),.9,.25)*1.25, drift=wet(bus['pass'],.9,.55)*2.5)
air=band(rng.standard_normal((N,2)),250,2600)*.0022*(1+.6*np.sin(P2*3*x))[:,None]
mix=band(sum(part.values())+air,26,10000); mix/=np.abs(mix).max(); mix=np.tanh(1.25*mix)/np.tanh(1.25)*.8
p=int(PAD*SR); full=np.concatenate([mix[-p:],mix,mix[:p]])
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','96k','-metadata','title=Between the planets','-metadata','artist=Harel Ringel',str(OUT)],input=(full*32767).astype('<i2').tobytes(),check=True)
rms=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9)
print(f'loop {N/SR:.3f}s  rms {rms(mix):.1f} dB  seam jump {np.abs(mix[0]-mix[-1]).max():.4f}  typical step {np.abs(np.diff(mix,axis=0)).mean():.4f}  {OUT.stat().st_size//1024} KB')
for k,s in part.items(): print(f'  {k:5} rms {rms(s):.1f} dB peak {np.abs(s).max():.2f}')
a=(3+5)*SR; print('  flyby left/right level, before and after passing:',[tuple(round(float(np.sqrt((bus["pass"][int(a+d*SR):int(a+d*SR)+SR//2,c]**2).mean())),4) for c in(0,1)) for d in(-1.2,.7)])

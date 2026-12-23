"""Composes assets/lofi.mp3: an original 16-bar lofi loop, made from scratch with numpy (no samples). Needs numpy and ffmpeg.
Everything wraps around the end of the loop, so echoes of the last bar are heard in the first and the seam is silent.
The file holds PAD seconds of the loop's other end on each side; app.js loops between PAD and PAD+length."""
import subprocess, sys
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parents[2]/'assets'/'lofi.mp3'
SR=44100; BPM=75; BEAT=60/BPM; BARS=16; N=int(SR*BEAT*4*BARS); PAD=.25   # 51.2 seconds
rng=np.random.default_rng(7); hz=lambda m:440*2**((m-69)/12)
bus={k:np.zeros((N,2)) for k in('keys','lead','bass','drum','hat')}
def put(name,beat,snd,gain=1,pan=0):
    i=(int(beat*BEAT*SR)+np.arange(len(snd)))%N
    np.add.at(bus[name],i,snd[:,None]*gain*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414)
def T(s): return np.arange(int(s*SR))/SR
def rhodes(m,dur,vel=1):                 # electric piano: a sine whose bright bell fades first
    t=T(dur+.5); f=hz(m); body=np.sin(2*np.pi*f*t+(.9*vel*np.exp(-t*3.2)+.12)*np.sin(2*np.pi*f*t)+.16*vel*np.exp(-t*9)*np.sin(2*np.pi*f*7*t))
    return body*np.exp(-t*(.75+m/110))*np.minimum(1,t/.006)*np.clip((dur+.5-t)/.45,0,1)
def bell(m,dur):
    t=T(dur+1); f=hz(m); return (np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*4)+.1*np.sin(2*np.pi*f*4.02*t)*np.exp(-t*14))*np.exp(-t*2.1)*np.minimum(1,t/.004)*np.clip((dur+1-t)/.3,0,1)
def bass(m,dur):
    t=T(dur+.1); f=hz(m); return np.tanh(1.3*(np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t)))*np.exp(-t*.7)*np.minimum(1,t/.012)*np.clip((dur+.1-t)/.09,0,1)
def band(x,lo,hi,sl=2):                  # smooth band-pass over the whole (circular) signal
    f=np.fft.rfftfreq(len(x),1/SR); g=1/np.sqrt(1+(f/hi)**(2*sl))*(1/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*sl)) if lo else 1)
    return np.fft.irfft(np.fft.rfft(x,axis=0)*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def kick(): t=T(.32); return np.sin(2*np.pi*(48*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*11)*np.minimum(1,t/.002)
def snare(): t=T(.26); n=band(rng.standard_normal(len(t)),900,4200); return (.55*n/np.abs(n).max()*np.exp(-t*19)+.4*np.sin(2*np.pi*185*t)*np.exp(-t*26))*np.minimum(1,t/.001)
def hat(d): t=T(.12); n=band(rng.standard_normal(len(t)),5000,9500); return n/np.abs(n).max()*np.exp(-t*d)*np.minimum(1,t/.001)
# chords as (bass note, keys voicing); the second half answers the first
A=[(38,(53,57,60,64)),(43,(53,57,59,64)),(36,(52,55,59,62)),(45,(52,55,60,64))]              # Dm9  G13  Cmaj9  Am7
B=[(41,(52,57,60,64)),(40,(50,55,59,64)),(38,(53,57,60,64)),(43,(53,57,60,64))]              # Fmaj7 Em7 Dm9 G11
song=A+B+A+B[:3]+[(43,(53,57,59,62))]
SW=.09                                    # how late the off-beats fall, in beats
for bar,(root,ch) in enumerate(song):
    o=bar*4; ease=lambda:rng.normal(0,.008)
    for b,d,v in((0,2.55,.95),(2.5+SW,1.5,.66)):
        for k,m in enumerate(ch): put('keys',o+b+k*.022+abs(ease()),rhodes(m,d*BEAT,v*rng.uniform(.88,1)),.15*v,(-.35,-.1,.12,.35)[k])
    put('bass',o,bass(root,1.35*BEAT),.34); put('bass',o+2.5+SW,bass(root+(7 if bar%2 and root<43 else 0),.95*BEAT),.27)
    if bar%4==3: put('bass',o+3.5+SW,bass(root+2 if root<43 else root-2,.4*BEAT),.2)
    drums=bar not in(0,1)
    if drums:
        for b,g in((0,1),(2.5+SW,.8))+(((1.75,.4),) if bar%4==2 else ()): put('drum',o+b,kick(),.52*g)
        for b in(1,3): put('drum',o+b+.022,snare(),.33*rng.uniform(.9,1.05),.05)
    for e in range(8):
        if drums or e%2==0: put('hat',o+e/2+(SW if e%2 else 0)+ease(),hat(32 if e!=7 else 16),(.055 if e%2==0 else .034)*rng.uniform(.75,1.1),.25)
# a sparse tune in C major pentatonic: (bar, beat, note, beats)
tune=[(4,1,76,1),(4,2+SW/2,79,.8),(4,3,76,1.4),(5,1.5+SW,74,1.6),(6,1,72,.9),(6,2,74,.9),(6,3,69,1.8),(7,2.5+SW,67,1.2),
      (9,1,74,.8),(9,1.5+SW,76,1.5),(10,1,79,1),(10,2.5+SW,76,1.6),(11,2,72,1.8),(12,1,76,.9),(12,2,81,1.1),(12,3.5+SW,79,1.5),(13,2,74,1.8),(14,1,72,.8),(14,2,69,.9),(14,3,72,1.8)]
for bar,b,m,d in tune: put('lead',bar*4+b,bell(m,d*BEAT),.085,-.2)
# tape: every part but the drums drifts slightly in pitch, in whole cycles so the loop still closes
t=np.arange(N)/N; drift=(.0011*np.sin(2*np.pi*13*t)+.00016*np.sin(2*np.pi*170*t))*SR
def tape(x):
    i=np.arange(N)+drift; k=np.floor(i).astype(int); w=(i-k)[:,None]; return x[k%N]*(1-w)+x[(k+1)%N]*w
n=int(1.7*SR); room=np.zeros((N,2)); room[:n]=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR*3.6)[:,None]; room=band(room,250,3200); room/=np.sqrt((room**2).sum(0))
wet=lambda x,g:x+g*np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(room,axis=0),N,axis=0)
echo=lambda x:x+.3*np.roll(x[:,::-1],int(.75*BEAT*SR),0)+.12*np.roll(x,int(1.5*BEAT*SR),0)
# the kick gently ducks the keys, which makes the beat breathe
duck=np.ones(N)
for bar in range(2,BARS):
    for b in(0,2.5+SW):
        i=(int((bar*4+b)*BEAT*SR)+np.arange(int(.35*SR)))%N; duck[i]=np.minimum(duck[i],1-.28*np.exp(-np.arange(len(i))/SR*9))
LEVEL=dict(keys=1.15,lead=2.3,bass=.5,drum=1,hat=5.5)
for k in bus: bus[k]*=LEVEL[k]
mix=wet(tape(band(bus['keys'],110,3300)),.3)*duck[:,None]+wet(echo(tape(band(bus['lead'],250,3400))),.4)+band(bus['bass'],32,700)+wet(band(bus['drum'],30,5200),.09)+band(bus['hat'],3000,8500)
pops=np.zeros((N,2)); idx=rng.integers(0,N,int(N/SR*5)); pops[idx,rng.integers(0,2,len(idx))]=rng.exponential(.12,len(idx))*rng.choice([-1,1],len(idx))
mix+=band(pops,900,6000)*.5+band(rng.standard_normal((N,2)),300,5000)*.0011
mix=band(mix,28,9000); mix/=np.abs(mix).max(); mix=np.tanh(1.35*mix)/np.tanh(1.35)*.8
p=int(PAD*SR); full=np.concatenate([mix[-p:],mix,mix[:p]])
subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-c:a','libmp3lame','-b:a','96k','-metadata','title=Nemala at the desk','-metadata','artist=Harel Ringel',str(OUT)],input=(full*32767).astype('<i2').tobytes(),check=True)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print(f'loop {N/SR:.3f}s  peak {np.abs(mix).max():.2f}  rms {rms(mix):.1f} dB  seam jump {np.abs(mix[0]-mix[-1]).max():.4f}  typical step {np.abs(np.diff(mix,axis=0)).mean():.4f}  {OUT.stat().st_size//1024} KB')
for k,x in(('keys',band(bus['keys'],110,3300)),('lead',bus['lead']),('bass',bus['bass']),('drum',bus['drum']),('hat',bus['hat'])): print(f'  {k:5} rms {rms(x):.1f} dB peak {np.abs(x).max():.2f}')

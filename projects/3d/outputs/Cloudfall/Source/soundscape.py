"""The pass soundscape. Original, band-limited sources with seamless air and water beds."""
from pathlib import Path
import numpy as np, wave, sys
sr=32000;pi=np.pi
rng=np.random.default_rng(6172)
out=Path(__file__).resolve().parents[1]/'Explore'/'Assets'/'Sound'
out.mkdir(exist_ok=True,parents=True)
def field(n,low,high,slope=0):
    freqs=np.fft.rfftfreq(n,1/sr)
    z=np.fft.rfft(rng.normal(size=n))
    h=1/np.sqrt((1+(freqs/high)**6)*(1+(low/np.maximum(1,freqs))**6))
    signal=np.fft.irfft(z*h*np.maximum(30,freqs)**(-slope),n=n)
    return signal/(signal.std()+1e-10)
def save(name,y,peak):
    y=np.nan_to_num(y)
    y=peak*y/(abs(y).max()+1e-5)
    with wave.open(str(out/(name+'.wav')),'wb') as audio:
        audio.setnchannels(1 if y.ndim==1 else y.shape[1])
        audio.setsampwidth(2);audio.setframerate(sr)
        audio.writeframes(np.rint(y*32766).astype('<i2').tobytes())
    print(name,len(y)/sr,'RMS',round(np.sqrt(np.mean(y*y)),4),'peak',round(abs(y).max(),4))
def tide(t,f):return .5+.5*np.sin(2*pi*t*f+rng.random()*2*pi)
def wavelet(freq,t):return np.sin((2*pi/sr)*np.cumsum(freq+np.zeros_like(t)))
def air():
    t=np.arange(sr*23)/sr;n=len(t)
    sw=.4+.26*tide(t,1/23)+.24*tide(t,3/23)+.12*tide(t,7/23)
    low=field(n,38,263,.27)*sw
    return low+.49*sw**2*field(n,190,1080,.68)+.17*field(n,352,400,.18)*tide(t,2/23)+.084*field(n,840,3800,.69)*sw**2
save('Valley',np.stack([air(),air()],axis=-1),.52)
def water():
    t=np.arange(sr*17)/sr;n=len(t)
    return field(n,56,460,.47)*.74+field(n,360,1710,.73)*(.56+.087*tide(t,4/17))+.32*field(n,1150,7560,.4)*(.95+.14*tide(t,7/17)+.13*tide(t,13/17))
save('Cascade',water(),.7)
def birds():
    y=np.zeros(sr*27)
    for start,q,rate in [(2.16,1900,.84),(2.63,2530,.67),(8.42,2370,1.14),(16.9,1690,.88),(17.5,2080,1.03),(24.67,2560,.86)]:
        for j in range(int(rng.integers(2,5))):
            t=np.arange(int(sr*rate*rng.uniform(.076,.195)))/sr
            k=t/t[-1]
            hz=q*(1+.14*np.sin(pi*k+rng.uniform(-.8,.7))-.12*k+.017*np.sin(2*pi*29*t))
            a=wavelet(hz,t)+.117*wavelet(hz*2,t)
            sample=a*np.sin(pi*k)**1.67*rng.uniform(.31,.93)/(1+j*.4)
            for off,vol in [(0,1),(.127,.14),(.292,.07),(.44,.034)]:
                ix=int((start+off)*sr)
                y[ix:ix+len(sample)]+=vol*sample
            start+=t[-1]+rng.uniform(.029,.11)
    return y
save('Swifts',birds(),.35)
y=np.zeros(sr*21)
for tm,hz in [(1.42,784),(1.59,1175),(2.67,1046.5),(11.74,659),(12.28,987.8),(13.96,880)]:
    t=np.arange(5*sr)/sr;waveout=0.
    for f,k in [(1,1),(2.74,.24),(4.16,.1),(6.1,.05)]:
        waveout+=k*np.sin(2*pi*hz*f*t)*np.exp(-t*(1.53+f*.21))
    ix=int(tm*sr)
    y[ix:ix+len(t)]+=waveout*(1-np.exp(-t*123))*rng.uniform(.4,1.)
save('Porcelain',y,.38)
for kind in ['Cedar','Grate']:
    for i in range(4):
        t=np.arange(int(.62*sr))/sr;u=t+rng.uniform(-.002,.002)
        env=(1-np.exp(-t*343))*np.exp(-t*20)
        impact=field(len(t),64,220,.4)*env
        step=.6*impact
        grip=field(len(t),420,4000,.48)*(.12*np.exp(-t*26)+.095*np.exp(-((t-.113)/.039)**2))
        resonances=[(128,.35,19),(225,.16,22),(379,.09,29)] if kind=='Cedar' else [(253,.24,15),(621,.225,11),(1024,.093,9),(1779,.05,15)]
        for f,a,d in resonances:
            step+=a*np.sin(2*pi*f*rng.uniform(.964,1.027)*u)*np.exp(-t*d)*(1-np.exp(-t*423))
        step+=grip+np.roll(.36*impact,int(sr*rng.uniform(.084,.133)))
        step*=np.minimum(1,t*760)*np.minimum(1,(t[-1]-t)*35)
        save(kind+str(i),step,.74)

# Spring-loaded switch, and a deliberately narrow-band weather station lullaby.
t=np.arange(int(.25*sr))/sr
y=(field(len(t),970,5100,.29)+.48*np.sin(2*pi*1440*t))*np.exp(-t*63)
y+=.67*np.roll(y,int(sr*.052))
save("Latch",y,.64)
n=sr*32
y=np.zeros(n)
def note(at,midinum,vol,duration,bell=False):
    f=440*2**((midinum-69)/12)
    t=np.arange(round(sr*duration))/sr
    sound=np.zeros_like(t)
    for k,amp in [(1,.85),(2,.33),(3,.15),(4,.04),(5,.01)]:
        freq=f*k*(1+.00021*k)
        sound+=amp*np.sin(2*pi*freq*t+.017*np.sin(t*23.5))*np.exp(-t*(1.26+.23*k))
    if bell:sound+=.3*np.sin(2*pi*t*f*2.67)*np.exp(-t*5)
    sound*=vol*(1-np.exp(-t*(230 if bell else 33)))*np.minimum(1,(t[-1]-t)*8)
    p=(round(at*sr)+np.arange(len(t)))%n
    y[p]+=sound
chords=[[50,57,62,66,69],[45,52,61,64,69],[47,54,59,62,66],[43,50,59,62,66],[52,59,62,67,71],[42,49,57,61,66],[43,50,57,62,67],[45,52,59,61,64]]
tune=[[74,76,78,81,78],[76,73,69,71],[74,78,76,74,71],[69,71,67],[71,74,79,78],[76,73,69,66,69],[71,74,76,78],[73,76,74]]
for i,chord in enumerate(chords):
    for j,k in enumerate([0,1,2,3,4,3,2,1]):
        note(i*4+j*.5,chord[k],.37 if j else .46,2.6)
    for j,k in enumerate(tune[i]):
        off=[.075,.77,1.51,2.27,3.39][j]
        note(i*4+off,k,.55-.065*(j%3),2.49,True)
y=y+.195*np.roll(y,int(.246*sr))+.081*np.roll(y,int(.319*sr))
t=np.arange(n)/sr
y=np.tanh(y*1.13)*(.8+.16*tide(t,3/32))+.017*field(n,318,4106,.48)
save("Shortwave",y,.71)

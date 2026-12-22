# 影片底聲：自己合成，沒有外部素材
import numpy as np, wave
sr=44100; T=30; t=np.arange(sr*T)/sr; x=np.zeros_like(t); rng=np.random.default_rng(3)
def env(a,b,fi,fo): return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
def pad(fs,a,b,g,fi=1.2,fo=1.2):
    global x
    for f in fs:
        for d in (-.35,.3): x+=g*env(a,b,fi,fo)*np.sin(2*np.pi*(f+d)*t+rng.random()*6)*(1+.2*np.sin(2*np.pi*.17*t))
def bell(f,a,g=.09):
    global x
    m=t>=a; u=t[m]-a
    for k,h in ((1,1),(2.01,.4),(3.9,.15)): x[m]+=g*h*np.sin(2*np.pi*f*k*u)*np.exp(-u*(1.6+k))
pad([55,110],0,30,.10,2,1.5); pad([164.8,220],0,9.2,.03); pad([146.8,220,293.7],8.8,14.2,.035); pad([110,164.8,207.7],13.8,20.2,.035); pad([130.8,196,261.6,329.6],19.8,25,.03); pad([110,164.8,220,277.2,329.6],24.6,30,.04)
n=np.cumsum(rng.normal(size=t.size)); n-=np.convolve(n,np.ones(400)/400,'same'); n/=np.abs(n).max(); x+=.05*n*env(13.8,20.2,1,1)
for f,a in ((440,3.7),(554,6.3),(659,9),(740,10.7),(880,12.3),(440,14),(587,20),(659,25),(880,25.35),(1108.7,25.7)): bell(f,a)
x*=np.clip(t/1.2,0,1)*np.clip((T-t)/1.2,0,1); x*=.7/np.abs(x).max()
w=wave.open('sound.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x*32767).astype('<i2').tobytes())

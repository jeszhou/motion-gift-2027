"""机械声与音符。保留原片波形、力度和包络，噪声带通换用 NumPy FFT，免装 SciPy。"""
import wave,json
from pathlib import Path
from math import pi
import numpy as np
R=48000
rng=np.random.default_rng(12679)
tau=np.float32(2*pi)
def noise(t,lo,hi):
 a=rng.standard_normal(len(t),dtype='f')
 x=np.fft.rfft(a)
 f=np.fft.rfftfreq(len(t),1/R)
 x[(f<lo)|(f>hi)]=0
 b=np.fft.irfft(x,n=len(t))
 return (b/np.maximum(b.std(),1e-6)).astype('f')

# next/score.py:15
def add(x,s,a=1,p=0,out=None):
 if out is None:out=music
 i=int(round(R*x));j=max(-i,0);l=min(N-i,len(s))
 if l<=j:return
 z=s[j:l]*a
 out[i+j:i+l,0]+=z*np.sqrt(1.-p)
 out[i+j:i+l,1]+=z*np.sqrt(1.+p)

# next/score.py:21
def tm(d):return np.arange(round(R*d),dtype='f')/R

# next/score.py:22
def gate(t,attack,release):
 k=np.minimum(np.minimum(t/attack,(t[-1]-t)/release),1.)
 return k*k*(3-2*k)

# next/score.py:27
def note(n):return 440*2**((n-69)/12)

# next/score.py:62
def knock(x,g=.025,p=.0,fr=518,dec=.133):
 t=tm(dec);z=tau*t*fr
 a=(np.sin(z-.27*np.exp(-t*182))+.32*np.sin(z*2.15)+.28*np.sin(z*3.93)+.57*noise(t,1355,6800))
 add(x,a*gate(t,.00074,dec*.25)*np.exp(-t*7/dec),g,p,foley)

# next/score.py:72
def air(x,d,a,p,l=92,h=915):
 t=tm(d);add(x,noise(t,l,h)*np.sin(t*pi/d)**2,a,p,foley)

# next/score.py:74
def turn(x,f=.9,s=1):
 air(x-.33*f,.57*f,.023*s,-.63,152,500)
 air(x-.188*f,.416*f,.018*s,.64,390,1640)
 air(x-.059*f,.22*f,.007*s,.29,1400,5600)

# next/score.py:81
def shutter(x,v=1):
 for i,f,g,p in [(0,510,.061,-.48),(.014,1280,.048,.4),(.065,413,.077,.32),(.076,910,.03,-.36),(.101,1865,.02,.75)]:
  knock(x+i,v*g,p,f,.16)
 air(x-.017,.168,.027*v,.04,150,3400)

# reverse/sound.py:7
def lever(x,p=0,m=1.):
 knock(x,.076*m,p,299,.133)
 knock(x+.013,.042*m,p-.028,1184,.098)
 knock(x+.084,.037*m,-p,641,.121)
 air(x-.007,.138,.016*m,p,1060,5300)

# reverse/sound.py:12
def spring(x,g=1.,p=0):
 t=tm(.568)
 f=258*t-.89*np.exp(-46*t)+.48*np.sin(110*t)*np.exp(-8.2*t)
 sig0=(np.sin(f*tau)+.48*np.sin(f*tau*2.467)+.22*np.sin(f*tau*4.183))
 add(x,sig0*np.exp(-9*t)*gate(t,.001,.21),.048*g,p,foley)

# reverse/sound.py:17
def pop(x,m,p,g):
 t=tm(.183)
 z=tau*note(m)*(t+.041*np.exp(-16.4*t))
 add(x,(np.sin(z)+.28*np.sin(z*2.401))*np.exp(-30*t)*gate(t,.002,.087),g,p,foley)

# reverse/sound.py:21
def felt(x,n,g,p):
 t=tm(.683);z=tau*note(n)*t
 y=np.sin(z)+np.sin(z*3.974)*.293*np.exp(-37*t)+.117*noise(t,1454,5740)*np.exp(-120*t)
 add(x,gate(t,.0018,.163)*np.exp(-6.875*t)*y,g,p)

# reverse/this/music.py:53
def click(t,p=0,g=1):
 knock(t,.071*g,p,327,.119)
 knock(t+.012,.027*g,p+.05,855,.106)
 knock(t+.063,.031*g,-p,623,.097)
 air(t-.021,.151,.009*g,p,784,4527)

def make(target,cues,length):
 global N,music,foley
 N=round(R*length)
 music,foley=[np.zeros((N,2),'f')for _ in range(2)]
 actions=dict(拨杆=lever,弹簧=spring,弹珠=pop,敲键=knock,翻身=turn,卡扣=click,快门=shutter,毛毡琴=felt)
 for line in json.loads(Path(cues).read_text()):
  name,at,*args=line
  if not 0<=at<length: raise ValueError(line)
  actions[name](at,*args)
 y=(music+foley)*2.05
 y[-12000:]*=np.linspace(1,0,12000)[:,None]
 with wave.open(str(target),'wb')as wav:
  wav.setparams((2,2,R,0,'NONE','NONE'))
  wav.writeframes((np.tanh(y)*31900).astype('<i2').tobytes())

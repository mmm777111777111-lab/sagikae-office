#!/usr/bin/env python3
"""City Lights 쇼츠 소리: 노래 55.98~80.05초 + 엔딩(반주만) + 코드로 합성한 엔딩 효과음.
python3 mix.py <노래 44.1k wav> <반주 44.1k wav> <출력 wav>"""
import sys, numpy as np, soundfile as sf
R=44100; A=55.98; M=722/30; D=30.0; n=int(D*R); T=np.arange(n)/R; rg=np.random.default_rng(7)
def cut(p):
    x,sr=sf.read(p,start=int(A*R),frames=n,always_2d=True); assert sr==R and len(x)==n; return x
song,inst=cut(sys.argv[1]),cut(sys.argv[2])
k=np.clip((T-(M-.15))/.15,0,1)[:,None]                      # 엔딩부터는 다음 절 보컬 없이 반주만
duck=(1-.45*np.clip((T-M+.05)/.2,0,1))*np.clip((D-T)/1.1,0,1)*np.clip(T/.03,0,1)
mix=(song*(1-k)+inst*k)*duck[:,None]*.8
def put(sig,at,g):
    i=int(at*R); m=min(len(sig),n-i); mix[i:i+m]+=(sig[:m]*g)[:,None]
def tt(d): return np.arange(int(d*R))/R
def noise(d,lo,hi):
    m=int(d*R); F=np.fft.rfft(rg.standard_normal(m)); f=np.fft.rfftfreq(m,1/R); F[(f<lo)|(f>hi)]=0; x=np.fft.irfft(F,m); return x/abs(x).max()
def boom():
    t=tt(1.3); return np.sin(2*np.pi*(42*t+55*(1-np.exp(-t*18))/18*2))*np.exp(-t*3.6)+.5*noise(1.3,60,900)*np.exp(-t*14)
def whoosh(d,pk):
    t=tt(d); e=np.where(t<pk,(t/pk)**2.5,np.exp(-(t-pk)*14)); w=t/d; return (noise(d,300,1800)*(1-w)+noise(d,1200,7000)*w)*e
def click():
    t=tt(.09); return noise(.09,1500,9000)*np.exp(-t*170)+.6*np.sin(2*np.pi*1900*t)*np.exp(-t*120)
def ding():
    t=tt(1.6); return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in((1318.5,.6,3.2),(2637,.3,5),(3955,.12,8)))*np.clip((1.6-t)/.3,0,1)
put(whoosh(1.1,.85),M-.85,.28); put(boom(),M,.62); put(click(),M+1.45,.6); put(ding(),M+1.6,.32); put(click(),M+2.35,.6); put(whoosh(.8,.5),M+2.35,.28); put(boom(),M+4.2,.26)
sf.write(sys.argv[3],mix,R,subtype='FLOAT')

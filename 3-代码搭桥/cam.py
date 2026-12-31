"""镜头路径（世界坐标，Blender 和合成共用）。t = 底片秒。"""
import numpy as np
KEYS=[ # t, 眼, 看, 焦距
 (4.40,(-11.5,-15.5,8.6),(-6.5,0,7.4),35),
 (4.97,(-14,-27,10),(-3.2,0,6.4),35),
 (5.60,(-15,-49,12.0),(0,0,2.9),35),
 (6.30,(-4,-51.5,11.2),(0,0,2.9),35),
 (6.88,(9.5,-49,10.0),(0,0,3.2),35),
 (7.30,(12.0,-48.4,9.7),(0,0,3.2),35),
 (8.10,(14.5,-47.5,9.5),(0,0,3.2),35)]
_t=[k[0] for k in KEYS]; _v=np.array([[*k[1],*k[2],k[3]] for k in KEYS],float); _h=np.diff(_t); _d=np.diff(_v,axis=0)/_h[:,None]
_m=np.zeros_like(_v); _m[0]=_d[0]*.4; _m[-1]=_d[-1]
for i in range(1,len(_t)-1): # 单调三次插值：经过每个关键点，不来回晃
    a,b=_d[i-1],_d[i]; w1,w2=2*_h[i]+_h[i-1],_h[i]+2*_h[i-1]; ok=a*b>0
    _m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
def _f(t):
    i=min(len(_h)-1,max(0,int(np.searchsorted(_t,t,'right'))-1)); h=_h[i]; u=(t-_t[i])/h
    return (2*u**3-3*u*u+1)*_v[i]+(u**3-2*u*u+u)*h*_m[i]+(3*u*u-2*u**3)*_v[i+1]+(u**3-u*u)*h*_m[i+1]
def cam(t):
    v=_f(min(max(t,_t[0]),_t[-1])); return v[:3],v[3:6],float(v[6])
if __name__=='__main__':
    import json,os
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/cam.json'); json.dump({str(f):[list(map(float,e)),list(map(float,l)),F] for f in range(172,234) for e,l,F in [cam(f/30)]},open(p,'w')); print('镜头已更新')

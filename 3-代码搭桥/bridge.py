"""代码搭桥：四个字 → 一行代码 → 代码搭成的桥 → 手拖指针 → 雨夜真桥
用法见 README.md

    python3 bridge.py            出整段视频 → 代码搭桥.mp4
    python3 bridge.py 150 190    只出这几帧，存到 frames/，改东西时先这样看
"""
TITLE = "代码视频"      # ← 改这里，换成你的四个字

import sys,os,json,cv2,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
from cam import cam
np.seterr(all='ignore')                                            # 部分 Mac 上 numpy 会误报警告，不影响画面
W,H=1920,1080; f32=np.float32; cv2.setNumThreads(4)
sat=lambda x:np.clip(x,0,1); ss=lambda x:(lambda u:u*u*(3-2*u))(sat(x)); K=lambda t,a,b:float(sat((t-a)/(b-a))); io=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2; mix=lambda a,b,k:a+(b-a)*k
V=lambda *a:np.array(a,float)
yy,xx=np.mgrid[0:H,0:W].astype(f32)
YL=(77,216,255); BG=f32([13,11,11])            # BGR
MONO='fonts/Mono.ttf'
font=lambda s:ImageFont.truetype(MONO,s)
# —— 大标题：默认用做好的图；改了 TITLE 就用随包字体现画 ——
T={n:cv2.imread(f'data/t_{n}.png',-1).astype(f32) for n in('solid','code','rows')}
if TITLE!='代码视频':
    n=433; F=lambda n:ImageFont.truetype('fonts/Heavy.ttf',n)
    while F(n).getlength(TITLE)>1732: n-=4
    im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((960,560),TITLE,font=F(n),fill=255,anchor='mm'); a=np.asarray(im).astype(f32)
    T['solid']=np.dstack([a*0+228,a*0+243,a*0+251,a]); T['code']=np.dstack([a*0+52,a*0+62,a*0+68,a])
class Cam:
    def __init__(s,t):
        s.e,l,F=cam(t); d=l-s.e; d/=np.linalg.norm(d); u=V(d[1],-d[0],0); u/=np.linalg.norm(u); s.d,s.u,s.up=d,u,np.cross(u,d); s.F=F*W/36
    def __call__(s,p):
        q=np.asarray(p,float)-s.e; z=q@s.d; zz=np.maximum(z,.05); return np.stack([W/2+s.F*(q@s.u)/zz,H/2-s.F*(q@s.up)/zz],-1),z
# —— 构件 ——
_d=json.load(open('data/parts.json')); S=[]
for part,k,faces in _d:
    p=f32([q for fc in faces[:2] for q in fc]); q=p[:,1].mean(); st=(.36+.64*ss((2.5-q)/5.15))*(.45+.55*min(1,k))
    if '编木' in part and p[:,2].mean()<6.8: st*=1.14
    S.append((p,min(1.,st),1 if k<.57 or '重檐' in part else 2))
PTS=np.vstack([s[0] for s in S]); IX=np.cumsum([0]+[len(s[0]) for s in S])
def cage(c,X0):
    """线稿 + 暗面。靠近指针的构件更亮。"""
    xy,z=c(PTS); dep=np.add.reduceat(z,IX[:-1])/np.diff(IX); zmin=np.minimum.reduceat(z,IX[:-1]); wx=np.add.reduceat(PTS[:,0],IX[:-1])/np.diff(IX)
    q=np.round(np.clip(xy,-4000,6000)*16).astype(np.int32); line=np.zeros((H,W),np.uint8); shade=np.zeros((H,W),np.uint8)
    for j in np.argsort(-dep):
        if zmin[j]<.6: continue
        a=q[IX[j]:IX[j+1]]
        if a[:,0].max()<0 or a[:,0].min()>W*16 or a[:,1].max()<0 or a[:,1].min()>H*16: continue
        h=cv2.convexHull(a); st=S[j][1]; near=np.exp(-max(0,wx[j]-X0)/4.5)
        cv2.fillConvexPoly(line,h,0,cv2.LINE_AA,4); cv2.polylines(line,[h],True,int(min(255,(105+150*near)*st+40*near)),S[j][2] if dep[j]<30 or near>.4 else 1,cv2.LINE_AA,4); cv2.fillConvexPoly(shade,h,int(60+130*st),cv2.LINE_8,4)
    return line.astype(f32),shade
# —— 桥身上的代码：真的写在桥的立面上（世界坐标平面）——
PXM=110; X_L,X_R,Z_B,Z_T=-23.,23.,0.,18.
def ink(step,size,seed,rows):
    im=Image.new('L',(int((X_R-X_L)*PXM),int((Z_T-Z_B)*PXM*2)),0); d=ImageDraw.Draw(im); r=np.random.default_rng(seed); y=0; f=font(int(size*PXM)); n=0
    while y<im.height:
        x=-r.uniform(0,3)*PXM; 
        while x<im.width:
            s=rows[n%len(rows)]; n+=1; d.text((x,y),s,font=f,fill=int(r.uniform(120,255))); x+=f.getlength(s)+r.uniform(.4,1.6)*PXM
        y+=int(step*PXM); n+=5
    return np.asarray(im)
R1=['def deck(x):','x = abs(x)','slope = max(0, min(x, 13.9) - C)','return 8.15 - .172*slope','def bottom(x):','rise = max(0, abs(x)-C)','return 6.97 - .585 * rise','for x in grid:','h = deck(x)','cross(x, h + 2.53, .21, .26)','P = L * 2 / N','grid = series(-L, L, N)','A = 25.7 / 2','roof(True)','width = 3.08 if cap else 3.43','t = min(1., abs(y)/width)','path(pts, .117, .116, 5)','beam((x,y,h-.22),(x,y,h+3.0),.245)','B = 4.86 / 2']
FR=ink(.52,.36,3,R1); BK=ink(.30,.19,8,R1)
def plane(c,tex,y0,scroll,w=None):
    h=int((Z_T-Z_B)*PXM); o=int(scroll*PXM)%h
    P=[V(X_L,y0,Z_T),V(X_R,y0,Z_T),V(X_R,y0,Z_B),V(X_L,y0,Z_B)]; q,z=c(P)
    if z.min()<.6: return np.zeros((H,W),f32)
    t=tex[o:o+h]; M=cv2.getPerspectiveTransform(f32([[0,0],[t.shape[1],0],[t.shape[1],h],[0,h]]),f32(q)); s=np.linalg.norm(q[1]-q[0])/t.shape[1]
    if s<.7: k=max(1,int(round(1/s))); t=cv2.resize(t,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); M=M@np.diag([k,k,1.])
    return cv2.warpPerspective(t,M,(W,H),flags=cv2.INTER_LINEAR).astype(f32)
# —— 时间轴台面 ——
O=V(0,-9.2,.3); EX=V(1,0,0); EV=V(0,-.60,-.80); EN=np.cross(EX,EV)*-1; EN=EN if EN[2]>0 else -EN
LH,LG=1.42,.17; sx=lambda s:(s-6.55)*6.55
T0=4.42
LAN=[[(2.93,4.1,'P = L * 2 / N',(-15,8.6)),(4.12,5.62,'C = 1.5 * P',(-3.5,9.6)),(5.64,7.3,'grid = series(-L, L, N)',(1.5,9.4)),(7.32,8.86,'for x in grid:',(8,9)),(8.88,10.05,'h = deck(x)',(16,8.4))],
     [(2.88,3.56,'L = 41.7 / 2',(-17,6.6)),(3.58,5.18,'B = 4.86 / 2',(-11,6.2)),(5.2,6.32,'#',(-6.4,7.35)),(6.34,8.31,'cross(x, h + 2.53, .21, .26)',(5,7.2)),(8.33,9.72,'roof(True)',(14,6.8))],
     [(2.88,4.35,'def bottom(x):',(-14,4.8)),(4.37,6.13,'A = 25.7 / 2',(-8.6,5.2)),(6.15,7.75,'path(pts, .117, .116, 5)',(2,6)),(7.77,8.85,'roof(False)',(10,5.6)),(8.87,10.2,'N = 15',(17,5))]]
TI=T['solid'].astype(np.uint8); ys,xs=np.where(TI[...,3]>10); TB=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); TG=TI[TB[1]:TB[3],TB[0]:TB[2],3]
CP=64
def card(w,s,hot=False):
    w_,h_=int(w*CP),int(LH*CP); im=Image.new('RGBA',(w_*2,h_*2)); d=ImageDraw.Draw(im); d.rounded_rectangle((2,2,w_*2-3,h_*2-3),16,fill=(255,216,77,255) if s=='#' else (34,34,39,250),outline=(255,216,77,255) if hot or s=='#' else (84,84,92,255),width=4)
    if s!='#': d.line((26,h_*2*.28,26,h_*2*.72),fill=(140,140,146,255),width=4); d.text((50,h_),s,font=font(int(h_*2*.38)),fill=(250,250,248,255) if hot else (205,205,212,255),anchor='lm')
    return np.asarray(im)[...,[2,1,0,3]].astype(f32)
CARDS=[]
for i,row in enumerate(LAN):
    for j,(a,b,s,src) in enumerate(row): CARDS.append(dict(l=i,a=sx(a)+.06,b=sx(b)-.06,s=s,src=src,t=4.95+[.16,.05,.0,.10,.20][j]+i*.045,tex=card(sx(b)-sx(a)-.12,s,hot=(i==1 and j==3))))
CARDS[7]['t']=5.0                                                  # 黄的那条就是「代码视频」
def quad(p0,ex,ev,w,h): return np.array([p0,p0+ex*w,p0+ex*w+ev*h,p0+ev*h])
def over(im,tex,q,a=1.,gain=1.):
    x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    if x0>=x1 or y0>=y1: return
    h,w=tex.shape[:2]; s=np.linalg.norm(q[1]-q[0])/w; t=tex
    if s<.7: k=1/s; t=cv2.resize(tex,(max(2,int(w*s*1.15)),max(2,int(h*s*1.15))),interpolation=cv2.INTER_AREA); h,w=t.shape[:2]
    M=cv2.getPerspectiveTransform(f32([[0,0],[w,0],[w,h],[0,h]]),f32(q-[x0,y0])); p=cv2.warpPerspective(np.dstack([t[...,:3]*(t[...,3:]/255),t[...,3:]]),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); al=p[...,3:]/255*a; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-al)+p[...,:3]*a*gain
def poly(im,q,col,a=1.):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(np.clip(q,-9000,9000)*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m[...,None]/255.*a; im[:]=im*(1-m)+f32(col)*m
def layout(cd,t):
    k=io(K(t,cd['t'],cd['t']+.46)); w=cd['b']-cd['a']; end=O+EX*cd['a']+EV*(cd['l']*(LH+LG)); sw=w*.62 if cd['s']!='#' else 5.6; r=mix(sw/w,1,k); st=V(cd['src'][0]-sw/2,-3.0,cd['src'][1]+LH*r/2)
    ev=V(0,0,-1)*(1-k)+EV*k; ev/=np.linalg.norm(ev); ex=EX; p=st*(1-k)+end*k+V(0,-6.5,2.2)*np.sin(np.pi*k)*(1-.25*cd['l']); return p,ex,ev,w*r,LH*r,k
def label(im,t,c):
    """大标题四个字一路缩成黄条里的那四个字，同一批笔画，不换字。"""
    cd=CARDS[7]; p,ex,ev,w,h,k=layout(cd,t); q,z=c(quad(p,ex,ev,w,h)); g=io(K(t,T0,4.93)); full=f32([[TB[0],TB[1]],[TB[2],TB[1]],[TB[2],TB[3]],[TB[0],TB[3]]])
    ar=(TB[2]-TB[0])/(TB[3]-TB[1]); th=h*.50; tw=th*ar; px=p+ex*(w*.965-tw-.34*h)+ev*(h-th)/2; tq,_=c(quad(px,ex,ev,tw,th)); tq=full*(1-g)+tq*g
    cg=ss((g-.72)/.28)
    if cg>0:
        cq=q; land=K(t,cd['t']+.40,cd['t']+.62)
        if k>.5: b,_=c(quad(p-EN*.34,ex,ev,w,h)); poly(im,np.array([cq[3],cq[2],b[2],b[3]]),(20,118,150),cg)
        over(im,cd['tex'],cq,cg,1+.35*np.sin(np.pi*land)*(0<land<1)); tx=Image.new('L',(int(w/h*220),220)); d=ImageDraw.Draw(tx); u=(px-p)@ex/h*220
        d.text((u-8,112),'label = "',font=font(88),fill=255,anchor='rm'); d.text((u+tw/h*220+6,112),'"',font=font(88),fill=255,anchor='lm'); a=np.asarray(tx).astype(f32); over(im,np.dstack([a*0+18,a*0+14,a*0+14,a]),cq,cg)
    col=mix(f32([228,243,251]),f32([14,14,18]),cg); a=TG.astype(f32); over(im,np.dstack([np.ones_like(a)*col[0],np.ones_like(a)*col[1],np.ones_like(a)*col[2],a]),tq)
def ruler():
    w,h=66,1.5; im=Image.new('RGBA',(w*40,int(h*40))); d=ImageDraw.Draw(im)
    d.line((0,4,w*40,4),fill=(110,110,116,255),width=3)
    for k in range(10,140):
        x=(sx(k/10)+33)*40; L=26 if k%10==0 else 15 if k%5==0 else 9; d.line((x,4,x,4+L),fill=(205,205,210,255) if k%10==0 else (112,112,118,255),width=3)
        if k%10==0: d.text((x,46),'00:%02d'%(k//10),font=font(22),fill=(205,205,210,255),anchor='mm')
    return np.asarray(im)[...,[2,1,0,3]].astype(f32)
RU=ruler()
DR=[(5.84,6.28,-21.5,7.5),(6.33,6.57,7.5,-8.5),(6.60,6.92,-8.5,24.5)]
def head(t):
    x=DR[0][2]
    for a,b,u,v in DR:
        if t>=a: x=mix(u,v,io(K(t,a,b)))
    return x
# —— 指针边上的火星：桥面上的点，指针靠近时离开线稿、落回真桥 ——
rg=np.random.default_rng(5); SP=PTS[rg.integers(0,len(PTS),5200)].astype(float); SR=rg.random((5200,4))
def sparks(im,c,X0,t,a):
    d=SP[:,0]-X0; on=(d>-1.2)&(d<7); p,r,d=SP[on],SR[on],d[on]; u=sat(d/7); env=np.where(d<0,1+d/1.2,(1-u)**1.7)
    ph=t*5+r[:,3]*6.3; q=p+np.stack([1.6*u*r[:,0]+.2*np.sin(ph),-(.4+4.5*r[:,1]**3)*np.sin(np.pi*sat(u*1.5)),(3.4*r[:,2]**2-.5)*np.sin(np.pi*sat(u*1.3))+.25*np.cos(ph)],1)
    xy,z=c(q); lay=np.zeros((H,W),f32)
    for (x,y),e,g,zz in zip(xy,env,r[:,0],z):
        if zz>1 and 2<x<W-3 and 2<y<H-3: cv2.circle(lay,(int(x*8),int(y*8)),int((.6+1.5*g*g*40/zz)*8),float(min(1,e*(.35+g))),-1,cv2.LINE_AA,3)
    im+=(lay[...,None]*f32([170,232,255])+cv2.GaussianBlur(lay,(0,0),5)[...,None]*f32([70,190,255])*1.5)*a
# —— 真桥 ——
SKY=None
def sky(c):
    global SKY
    if SKY is None:
        p='data/sky.npy'
        a=np.load(p); SKY=(a[:-1].reshape(H,W,3),float(a[-1])-11,Cam0)
    s,h0,c0=SKY; q,_=c([c.e+V(c.d[0],c.d[1],0)*1e5]); yaw=np.arctan2(c.d[0],c.d[1])-np.arctan2(c0.d[0],c0.d[1]); z=c.F/c0.F*1.12
    M=f32([[z,0,960-960*z-yaw*c.F],[0,z,q[0,1]-h0*z]]); return cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
class _C(Cam):
    def __init__(s): 
        s.e=V(-6.6,-53.5,8.3); d=V(0,0,3.68)-s.e; d/=np.linalg.norm(d); u=V(d[1],-d[0],0); u/=np.linalg.norm(u); s.d,s.u,s.up=d,u,np.cross(u,d); s.F=35*W/36
Cam0=_C(); rr=np.random.default_rng(3); RN=(rr.random((1500,2)),rr.random(1500))
def rain(t):
    m=np.zeros((H,W),np.uint8); v=2600*(.7+.6*RN[1]); y=(RN[0][:,1]*1400+v*t)%1400-160; x=(RN[0][:,0]*2300-.2*v*t)%2300-150; L=22+60*RN[1]**3
    for a,b,l,k in zip(x,y,L,RN[1]): cv2.line(m,(int(a*8),int(b*8)),(int((a-.2*l)*8),int((b+l)*8)),int(20+70*k**2),1,cv2.LINE_AA,3)
    return m.astype(f32)
def real(f,c,t):
    p=cv2.imread(f'plate/{min(f,233):05d}.png',-1); p=(p if p.shape[0]==H else cv2.resize(p,(W,H),interpolation=cv2.INTER_CUBIC)).astype(f32); a=p[...,3:]/255; b=p[...,:3]; hz,_=c([c.e+V(c.d[0],c.d[1],0)*1e5]); hz=hz[0,1]; mist=(np.exp(-np.maximum(hz-yy,0)/110)*30)[...,None]*f32([1.06,1,.93]); im=(sky(c)*.62+mist)*(1-a)+b*1.10*a
    lum=b.max(2)*a[...,0]; hot=np.clip(im-120,0,None)*(lum>120)[...,None]; s=cv2.resize(hot,(480,270),interpolation=cv2.INTER_AREA); im+=cv2.resize(cv2.GaussianBlur(s,(0,0),3)*.35+cv2.GaussianBlur(s,(0,0),13)*.55,(W,H))
    return im+rain(t)[...,None]*f32([1,.96,.9])*.55
def draw(t):
    f=int(t*30+1e-3); c=Cam(t); X0=head(t) if t>=5.80 else -30.; im=np.empty((H,W,3),f32); im[:]=BG*ss((t-4.40)/.3)*.9
    fade=ss((t-T0-.04)/.36); done=t>=6.93
    if not done and fade>0:
        ln,sh=cage(c,X0); m=cv2.morphologyEx((sh>0).astype(np.uint8)*255,cv2.MORPH_CLOSE,np.ones((15,25),np.uint8)); m=cv2.GaussianBlur(m,(0,0),1.2).astype(f32)/255
        fr=plane(c,FR,-2.75,2+(t-4.4)*.55); bk=plane(c,BK,2.3,(t-4.4)*.9)
        near=K(t,4.97,5.6); keep=1-sat(cv2.dilate(fr,np.ones((7,9),np.uint8))/110)*.8
        code=np.maximum(ln*(.46+.20*near)*keep,m*np.maximum(fr*.80,bk*keep*.42)); g=code[...,None]*f32([.97,.96,.94]); gl=cv2.GaussianBlur(cv2.resize(code,(480,270),interpolation=cv2.INTER_AREA),(0,0),4); im+=(g+cv2.resize(gl,(W,H))[...,None]*.30)*fade
        im*=(1-.75*ss((yy-690)/260)*near)[...,None]
    if t>=5.80:
        r=real(f,c,t)
        if done: im=r
        else:
            q,_=c([V(X0,-3.4,-1),V(X0,-3.4,17)]); (xa,ya),(xb,yb)=q; lx=xa+(yy-ya)*(xb-xa)/(yb-ya); w=np.clip(lx-xx,0,1)[...,None]; im=im*(1-w)+r*w
            e=np.exp(-np.maximum(xx-lx,0)/90)*(xx>lx); im+=(e*.10)[...,None]*f32([77,190,255])
            sparks(im,c,X0,t,K(t,5.80,5.95))
    pan=ss((t-5.18)/.34); out=0
    if out<1:
        O_=O+V(0,-1.5,-5)*out**2
        if pan>0:
            q,z=c(quad(O_+EX*-40+EV*-.55,EX,EV,80,9)); poly(im,q,(15,12,12),.90*pan*(1-out))
        scale(im,t)
        for cd in sorted(CARDS,key=lambda d:-d['l']):
            if cd['s']=='#': continue
            p,ex,ev,w,h,k=layout(cd,t); a=ss((t-cd['t']+.10)/.12)*(1-out)
            if a<=0: continue
            p=p+(O_-O); q,z=c(quad(p,ex,ev,w,h))
            if z.min()<1: continue
            b,_=c(quad(p-EN*.34*k,ex,ev,w,h)); poly(im,np.array([q[3],q[2],b[2],b[3]]),(20,17,17),a); poly(im,np.array([q[1],q[2],b[2],b[1]]),(16,14,14),a)
            on=cd['a']<X0<cd['b'] and t>5.8; land=K(t,cd['t']+.40,cd['t']+.62); over(im,cd['tex'],q,a,1+.5*np.sin(np.pi*land)+(.55 if on else 0))
        if out<.5: label(im,t,c)
    ov(im,t,1866)
    im*=(1.03-.42*(((xx-960)/960)**2*.55+((yy-540)/540)**2*.6))[...,None] if t>=4.75 else 1-ss((t-4.40)/.35)*(1-(1.03-.42*(((xx-960)/960)**2*.55+((yy-540)/540)**2*.6))[...,None])
    return im
HP=np.array([(-20,4),(-24,-3),(-24,-8),(-22,-11),(-18,-12),(-13,-8),(-14,-18),(-12,-21),(-8,-21),(-5,-18),(-5,-12),(-5,-21),(-3,-24),(2,-24),(5,-21),(5,-12),(5,-19),(8,-21),(12,-21),(15,-18),(15,-10),(15,-14),(18,-17),(22,-16),(24,-13),(24,2),(20,11),(16,16),(16,21),(-8,21),(-8,17),(-15,10),(-20,4)],float)
def hand(im,x,y,t,a):
    e=1-ss((t-5.52)/.26); 
    if t<5.5: return
    q=HP*1.35*(1-.07*np.sin(np.pi*K(t,5.74,5.9)))+[x+12+330*e,y+22+190*e]; poly(im,q+[3,4],(4,4,5),.5*a); poly(im,q,(250,251,251),a); p=np.round(q*16).astype(np.int32); cv2.polylines(im,[p],True,(10,8,8),2,cv2.LINE_AA,4)
# —— v8：指针从表盘一路带过来，再也不消失。尺子也是同一把 ——
U2,YB=60,930                                                       # 平面时间轴：每单位像素、尺子上沿
G3=lambda t:io(K(t,4.50,5.36))
def ruler2():
    w,h=66,1.5; im=Image.new('RGBA',(w*80,int(h*80))); d=ImageDraw.Draw(im); d.line((0,8,w*80,8),fill=(110,110,116,255),width=5)
    for k in range(10,140):
        x=(sx(k/10)+33)*80; L=52 if k%10==0 else 30 if k%5==0 else 18; d.line((x,8,x,8+L),fill=(205,205,210,255) if k%10==0 else (112,112,118,255),width=5)
        if k%10==0: d.text((x,92),'00:%02d'%(k//10),font=font(44),fill=(205,205,210,255),anchor='mm')
    return np.asarray(im)[...,[2,1,0,3]].astype(f32)
RU2=ruler2(); RU3=cv2.resize(RU2,(RU.shape[1],RU.shape[0]),interpolation=cv2.INTER_AREA)
def scale(im,t):
    """尺子：表盘的圆圈刻度摊平成直尺，再倒进三维台面"""
    if t<3.4667: return
    if t<3.70:
        k=ss(K(t,3.4667,3.70)); cur=(1-k)/640; yb=mix(1180,YB,k); lay=np.zeros((H,W),np.uint8); y0=yb+U2*8/80
        def P(s,o):                                                # 沿尺子走 s 像素、往下 o 像素
            a=s*cur; return (960+(np.sin(a)/cur if cur>1e-6 else s)+np.sin(a)*o, y0-((1-np.cos(a))/cur if cur>1e-6 else 0)+np.cos(a)*o)
        L=lambda a,b,v:cv2.line(lay,(int(a[0]*8),int(a[1]*8)),(int(b[0]*8),int(b[1]*8)),v,4,cv2.LINE_AA,3)
        ex=min(1980,2.4/cur if cur>0 else 1980)
        for a in np.arange(-ex,ex,24): L(P(a,0),P(a+24,0),int(mix(200,112,k)))
        for n in range(10,140):
            s_=sx(n/10)*U2
            if abs(s_)<ex: l=(52 if n%10==0 else 30 if n%5==0 else 18)*U2/80; L(P(s_,0),P(s_,l*mix(2.2,1,k)),int(mix(255,207 if n%10==0 else 114,k)))
        l=lay[...,None]/255.; im[:]=im*(1-l)+f32([255,252,250])*l; return
    g=G3(t); q2=f32([[960-33*U2,YB],[960+33*U2,YB],[960+33*U2,YB+1.5*U2],[960-33*U2,YB+1.5*U2]]); q3,_=Cam(max(t,5.62))(quad(O+EX*-33+EV*5.0,EX,EV,66,1.5)); kr=ss(K(t,5.62,6.0)); over(im,RU2 if kr<=0 else RU3*(1-kr)+RU*kr if kr<1 else RU,q2*(1-g)+q3*g)
def ov(im,t,X,half=None,dark=0.,grab=1.,top=-20.,bot=None):
    """同一根指针 + 抓手。X=平面阶段的横坐标；half=半粗；dark=浅底上的墨边"""
    g=G3(t); c=Cam(max(t,5.62)); hx=head(t) if t>=5.80 else -21.5; q3,_=c([O+EX*hx+EV*5.35,O+EX*hx+EV*-.4,V(hx,-3.4,O[2]+.1),V(hx,-3.4,17.5)]); yh=YB+21
    q=f32([[X,yh if bot is None else bot],[X,yh-60],[X,yh-90],[X,top]])*(1-g)+q3*g; half=mix(3.0,1.0,g) if half is None else half; w=max(2,int(round(half*2)))
    pl=lambda m,w:cv2.polylines(m,[np.round(q*16).astype(np.int32)],False,255,w,cv2.LINE_AA,4)
    if dark>0: d=np.zeros((H,W),np.uint8); pl(d,w+5); im[:]=im*(1-d[...,None]/255.*dark)
    lay=np.zeros((H,W),np.uint8); pl(lay,w); l=lay.astype(f32)/255; gl=cv2.GaussianBlur(cv2.resize(l,(960,540),interpolation=cv2.INTER_AREA),(0,0),7); im+=cv2.resize(gl,(W,H))[...,None]*f32([40,170,235])*mix(1.1,2.2,g)*(1-.6*dark); im[:]=im*(1-l[...,None])+f32(YL)*l[...,None]
    if grab>0:
        x,y=q[0]; k=mix(1.5,1.1,g)*mix(.3,1,grab); hh=np.array([[0,-22],[13,-10],[13,14],[-13,14],[-13,-10]])
        if dark>0: poly(im,hh*k*1.22+[x,y+1],(14,12,12),dark*grab)
        poly(im,hh*k+[x,y],YL,grab); e=1-grab; s=mix(1.9,1.35,g)*(1-.07*np.sin(np.pi*K(t,5.74,5.9)))*(1+.14*np.sin(np.pi*K(t,3.36,3.46)))
        p=HP*s+[x+12*s/1.35+330*e,y+mix(24,22,g)*s/1.35+150*e]; poly(im,p+[3,4],(4,4,5),.5*min(1,grab*2)); poly(im,p,(250,251,251),min(1,grab*2)); cv2.polylines(im,[np.round(p*16).astype(np.int32)],True,(10,8,8),2,cv2.LINE_AA,4)
# —— 开场：指针扫出大标题 ——
CUT=3.4667
def sweep(t):
    x=mix(960,58,io(K(t,CUT+.03,3.61)))
    for a,b in((3.61,520),(3.76,960),(3.90,1400),(4.04,1866)): x=mix(x,b,1-(1-K(t,a,a+.13))**3)
    return x
def title(t):
    x=sweep(t); XR=-10 if t<3.61 else x; im=T['rows'][...,:3]*K(t,CUT,3.6)*(1-K(t,4.05,4.35)); a=K(t,CUT,3.56); c=T['code']; s=T['solid']
    r=np.clip(xx-XR,0,1)[...,None]; im=im*(1-(1-r)*.55)+c[...,:3]*(c[...,3:]/255)*r*1.5*a; sa=s[...,3:]/255*(1-r); im=(im*(1-sa)+s[...,:3]*sa).astype(f32); scale(im,t); ov(im,t,x,half=mix(4.0,3.0,K(t,CUT,3.7))); return im
def save(f):
    """一帧 = 几次曝光取平均，动得快的地方多取几次，就有了运动模糊"""
    t=f/30; n=24 if f<108 else 8 if f<128 else 3 if f<162 else 1; fr=lambda t:title(t) if t<4.40 else draw(t)
    cv2.imwrite(f'frames/{f:05d}.jpg',np.clip(sum(np.clip(fr(t+1e-4+i/n*.5/30),0,255) for i in range(n))/n,0,255).astype(np.uint8),[1,95]); print('第',f,'帧',flush=True)
FIRST,LAST=104,233                                                 # 30 帧/秒，共 130 帧
if __name__=='__main__':
    import subprocess
    os.makedirs('frames',exist_ok=True); want=[int(x) for x in sys.argv[1:]]
    if want:
        for f in want: save(f)
    else:
        N=3; me=os.path.basename(__file__); ps=[subprocess.Popen([sys.executable,me]+[str(f) for f in range(FIRST+i,LAST+1,N)]) for i in range(N)]
        if any([p.wait() for p in ps]): sys.exit('有画面没出成，看上面的报错')
        subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-start_number',str(FIRST),'-i','frames/%05d.jpg','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','代码搭桥.mp4'],check=True); print('好了：代码搭桥.mp4')

# Extracts of the released shot functions. Only scene wording, palette and resource locations vary.
from engine import *
import os,json
def load(name):
 return json.loads(Path(os.environ[name]).read_text())
C=load('JKT_COPY')
palette=load('JKT_PALETTE')
CREAM=palette['CREAM']
W=palette['W']
PAPER=palette['PAPER']
G=palette['G']
BLUE=palette['BLUE']
COB=palette['COB']
DARK=palette['DARK']
INK=palette['INK']
BLACK=palette['BLACK']
CHAR=palette['CHAR']
RED=palette['RED']
RUBY=palette['RUBY']
GOLD=palette['GOLD']
ALOY=palette['ALOY']
MINT=palette['MINT']
SKY=palette['SKY']
WALL=palette['WALL']
KEYEDGE=palette['KEYEDGE']
PLATEN=palette['PLATEN']
WIRE=palette['WIRE']
WIREJOINT=palette['WIREJOINT']
STUDIO=palette['STUDIO']
PANEL=palette['PANEL']
RIB=palette['RIB']
NIGHT=palette['NIGHT']
STAIR=palette['STAIR']
WIPEPAPER=palette['WIPEPAPER']
WIPEINK=palette['WIPEINK']
WIPEKEY=palette['WIPEKEY']

# prop.py:3–20
def keyface(e,s,col=INK,f=0,size=.53,wh=1,corner='',line='',side=182):
 if not s and not corner and not line:return none
 k=('k',s,col,f,size,wh,corner,line)
 def paint(d,w,h):
  n=min(size*h, (w*.87/max(1,len(s)) if not s.isascii() else w*1.32/max(1,len(s))))
  if s in ['▶','◀']:
   X=w*.522;Y=h*(.424 if line else .49);l=h*(.254 if line else .31)
   xy=[(X-l*.76,Y-l),(X-l*.76,Y+l),(X+l*.94,Y)]
   d.polygon(xy,fill=fill(col));d.line([*xy,xy[0]],fill=fill(col),width=round(.032*h),joint='curve')
  elif s=='●':d.ellipse((w*.25,h*.25,w*.75,h*.75),fill=fill(col))
  elif s=='×':
   for sign in (-1,1):d.line((w*.5-.22*h,h*.5-.22*h*sign,w*.5+.22*h,h*.5+.22*h*sign),fill=fill(col),width=int(h*.071))
  else:
   if s=='?':n=h*.79
   letter(d,w*.5,h*(.467 if not line else .417),s,n,col,f)
  if corner:letter(d,w*.104,h*.168,corner,h*.105,col,3,'lm')
  if line:letter(d,w*.5,h*.817,line,h*.098,col,3)
 return e.atlas.paint(k,round(wh*side),side,paint)

# prop.py:21–28
def stripe(e,text,text2='',col=INK,bg=None,w=720,h=120,n=0,accent=RED):
 def paint(d,w,h):
  if bg:d.rectangle((0,0,w,h),fill=fill(bg))
  if text2:
   letter(d,w*.046,h*.47,text,h*.57,col,n,'lm')
   letter(d,w*.945,h*.5,text2,h*.265,accent,3,'rm')
  else:letter(d,w*.5,h*.475,text,min(h*.64,w*.91/max(1,len(text))*(1.41 if text.isascii()else 1)),col,n)
 return e.atlas.paint((text,text2,col,bg,w,h,n,accent),w,h,paint)

# prop.py:29–31
def bolt(e,x,y,z,r=.083,a=0):
 e.cyl((x,y,z),r,.034,ALOY,metal=.91)
 e.box((x,y,z+.019),(r*1.33,r*.267,.012),BLACK,.005,RZ(a),True)

# prop.py:32–35
def speaker(e,x,y,z,n=9,h=.47,col=INK):
 for j in range(n):
  xx=x+(j-n*.5+.5)*.116
  e.box((xx,y,z),(.057,h,.035),col,.016,low=True)

# prop.py:36–40
def key(e,p,s='',bg=CREAM,ink=INK,*,width=1.,h=1.,rot=I,face=None,rear=none,detail=False,cap=.44,depth=.605,f=0,edge=.095,lit=0,low=False):
 if face is None:face=keyface(e,s,ink,f,cap,round(width/h,1))
 e.box(p,(width,h,depth),bg,edge,rot,low,front=face,back=rear,taper=.103,gloss=.56,lit=lit)
 if detail:
  e.box(np.asarray(p)-rot[:,2]*depth*.495,(width*.97,h*.97,.083),DARK,.035,rot,low=True)

# prop.py:41–42
def wire(e,pts,width,col,metal=.8):
 for a,b in zip(pts,pts[1:]):e.pipe(a,b,width,col,metal=metal)

# prop.py:43–45
def coil(e,x,y,lo,hi,r=.139,n=5.6,w=.026):
 pts=[v(x+r*cos(q*2*pi*n),y+r*sin(q*2*pi*n),lo+(hi-lo)*q) for q in np.linspace(0,1,round(n*21))]
 wire(e,pts,w,ALOY)

# prop.py:46–47
def pad(e,x,y,z,w=1.1,h=1.1,r=.083):
 e.box((x,y,z),(w,h,.075),BLACK,r,low=True)

# prop.py:48–58
def play(e,p,scale=1.,rot=I,flipped=False):
 s=scale
 q=np.asarray(p)
 if flipped:rot=rot@RY(pi)
 a=keyface(e,C['正面'],W,0,.7,1,'',C['铭文'],460)
 b=keyface(e,C['背面'],W,94 if C['背面']=='?' else 0,.82 if C['背面']=='?' else .54,1,'','',410)
 e.box(q,(s,s,.497*s),RED,.104*s,rot,front=a,back=b,gloss=.94)
 for i in [-1,1]:
  e.box(q+rot[:,0]*.497*s*i,(s*.008,.48*s,.088*s),RUBY,.003*s,rot,low=True,gloss=.5)
  for j in range(-3,4):
   e.box(q+rot@v(.501*s*i,j*.058*s,0),(s*.013,.025*s,.084*s),KEYEDGE,.006*s,rot,low=True)

# prop.py:59–65
def screen(e,p,w,h,plate=film,rot=I,body=CREAM,power=True,detail=True):
 z=np.asarray(p);s=w/8
 e.box(z-rot[:,2]*.365*s,(w+.63*s,h+.65*s,s*.76),body,.228*s,rot,gloss=.73)
 e.box(z-rot[:,2]*.061*s,(w+.20*s,h+.20*s,s*.22),BLACK,.09*s,rot)
 e.box(z+rot[:,2]*.047*s,(w,h,.05*s),BLACK,.02*s,rot,front=plate,gloss=0,lit=1 if plate!=film else 0,low=True)
 if detail:
  for j in range(3):e.cyl(z+rot@v(w*.5-(j*.112+.049)*s,-h*.5-.183*s,.009*s),.028*s,.013*s,[RED,GOLD,MINT][j] if power else BLACK,rot,lit=1.7)

# prop.py:69–71
def bar(e,p,d,text='',label='',ink=INK,c=CREAM,rot=I,f=0):
 tex=stripe(e,text,label,ink,w=600,h=round(600*d[1]/d[0]),n=f)
 e.box(p,d,c,.049,rot,front=tex)

# prop.py:72–108
def board(e,pressed=0,ready=1,omit=False):
 # The playback switch in context. The labels are the actual questions asked in the film.
 e.box((0,0,-1.12),(27,20,1.1),DARK,.37)
 e.box((0,0,-.57),(23,19,.26),CHAR,.115)
 rows=[
 ('ESC','TAB','⇧','A','S','D','F','G','H','J','K','L',';','/','⇥'),
 ('1','2','3','4','5','6','7','8','9','0','+','-','=','%','*'),
 ('Q','W','E','R','T','Y','U','I','O','P','↑','[',']','回','录'),
 ('Z','X','C','V','B','N','M','','R','E','C','/','?','!','[ ]'),
 ('⇧','@','A','S','D','F','G','H','J','K','L','←','↓','→','⌥'),
 ('剪','辑','1','2','3','录','制','暂','停','导','出',';','O','P','-'),
 ('0','1','E','R','T','Y','U','I','O','P','O','P','-','+','=')]
 for j in range(-3,4):
  for i in range(-7,8):
   if abs(i)<=1 and j in [-1,0,1]:continue
   s=rows[3-j][i+7]
   if j==2 and -3<=i<=3:s=C['上排'].center(7)[i+3]
   if j==-2 and -4<=i<=4:s=C['键盘'].center(9)[i+4]
   bg,ink=(CREAM,INK) if j!=3 else (G,INK)
   if (i,j) in [(-2,0),(2,-1),(-3,2),(-4,0),(1,-2),(4,2),(3,3),(0,2)]:bg,ink=(BLUE,W)
   if (i,j) in [(-2,1),(4,0),(-4,-2),(-3,3)]:bg,ink=(GOLD,INK)
   k=0 if j==0 else .065*j
   key(e,(i*1.05+k,j*1.05,-.068+(.026*j)-.14*hit(pressed-hypot(i,j)*.043,0,.28)),s,bg,ink,depth=.71,cap=.42,f=3,low=(abs(i)>3))
 e.box((0,0,-.27),(3.10,3.12,.326),PLATEN,.145)
 e.box((0,0,-.098),(2.92,2.93,.06),INK,.03,low=True)
 e.box((0,0,-.048),(2.74,2.74,.082),BLACK,.039,low=True)
 for i in [-1,1]:
  for j in [-1,1]:bolt(e,1.227*i,1.23*j,.021,.058,i*j*.5)
 e.cyl((0,0,.005),1.04,.083,COB)
 e.cyl((0,0,.047),.81,.079,BLACK)
 e.cyl((0,0,.090),.639,.055,ALOY,metal=.8)
 e.cyl((0,0,.122),.535,.04,INK)
 if not omit:
  z=.22+.73*ready
  coil(e,0,0,.135,z,.323,5.2,.048)
  e.cyl((0,0,z),.434,.114,ALOY,metal=.78)
  e.cyl((0,0,z+.061),.325,.062,RED)

# prop.py:109–121
def tool(e,p,spread,swing=0):
 for i in (-1,1):
  x=p[0]+spread*i
  top=p[2]+1.66
  for j in [-1,1]:
   y=p[1]+.64*j
   pts=[v(x-.15*i,y,p[2]-.35),v(x,y,p[2]-.35),v(x,y,p[2]+.54),v(x-.17*i,p[1]+.38*j,top),v(x-.6*i,p[1]+.235*j,top+.77)]
   wire(e,pts,.046,WIRE,.97)
   for a in pts[1:-1]:e.ball(a,.046,WIREJOINT,metal=.9)
  e.box((x-.47*i,p[1],top+.6),(1,.91,.45),BLUE,.075)
  for jj in range(3): e.box((x-.4*i-jj*.11*i,p[1],top+.825),(.038,.55,.029),DARK,.012,low=True)
  e.box((x-.79*i,p[1],top+.82),(.094,.60,.053),GOLD,.014,low=True)
  bolt(e,x-.21*i,p[1],top+.834,.091)

# film.py:2–19
def pry(e,t):
 # Lift, detach and flip. The wire catches the lip before the return spring rises.
 t0=t;pr=hit(t,1.57,.53)
 k=ramp(t,2.39,.89);open_=out(t,2.60,.99)
 h=.843-.111*pr+3.6*k+.07*sin(3*t)*open_
 slide=E(t,2.82,1.17)
 q=v(-.32*slide,.20*slide,h)
 turn=ramp(t,4.08,1.46)
 rot=RZ(.078*slide-.36*sin(pi*turn)+.024*t*slide)@RX(.11*slide+.16*sin(3.9*t)*open_)@RY(-pi*turn+.07*slide*sin(t*2.31))
 z=E(t,0,1.82)
 push=ramp(t,5.92,.78)
 e.camera(q+v(.02-.39*(1-z),.07-.04*z,-.17+.10*k),mix(4.3,8.17,z)+.53*E(t,1.81,.876)-1.46*open_-.82*turn-5.64*push,.89-.53*z+.25*sin(pi*k)-.13*slide,-.41+.46*z+.16*slide-.067*turn,.38-.17*z-.31*slide,.99,.030,-.51+.10*slide)
 e.sun=v(-.54,.57,.89)
 board(e,t-1.49,.109+.79*open_-.098*pr)
 play(e,q,2.31,rot)
 if 1.13<t<3.61:
  tool(e,v(q[0],q[1],q[2]+4.8*(1-ramp(t,1.13,.56))+6.6*ramp(t,3.05,.55)),1.2+.68*(1-E(t,1.72,.33))+1.17*E(t,2.99,.24))
 e.motion=(.0015*sin(pi*turn),.002*sin(k*pi))

# acts.py:2–3
def bench(e,c=CREAM):
 e.box((0,0,-.79),(120,110,1.1),c,.09,low=True,gloss=.19)

# acts.py:4–6
def labelplate(e,x,y,z,w,h,s,bg=CREAM,ink=INK,f=0,h2='',r=.029,rot=I):
 tx=stripe(e,s,h2,ink,w=620,h=max(35,round(620*h/w)),n=f)
 e.box((x,y,z),(w,h,.076),bg,r,rot,front=tx,gloss=.16,low=True)

# acts.py:7–9
def led(e,x,y,z,c,r=.068,on=1):
 e.cyl((x,y,z),r*1.5,.052,BLACK)
 e.cyl((x,y,z+.031),r,.055,c,lit=.64+on*1.5)

# acts.py:10–17
def tuning(e,x,y,z,r,a,bg=INK):
 e.cyl((x,y,z),r*1.14,.1,BLACK)
 e.cyl((x,y,z+.105),r,.23,bg,metal=.12)
 for i in range(25):
  u=i*2*pi/25+a
  e.box((x+.99*r*cos(u),y+.99*r*sin(u),z+.114),(.021,.033,.17),DARK,.008,RZ(u),True)
 e.cyl((x,y,z+.223),.85*r,.064,bg)
 e.box((x+r*.60*cos(a),y+r*.60*sin(a),z+.26),(r*.46,.049,.017),W,.008,RZ(a),True)

# acts.py:18–21
def meter(e,x,y,z,phase,c=GOLD,n=13,p=.153):
 for i in range(n):
  col=RED if i>=n-2 else c
  e.box((x+p*i,y,z),(p*.65,p*1.5,.047),col if phase*n>i else CHAR,.019,low=True,lit=1.22 if phase*n>i else 0)

# acts.py:22–48
def console(e,t):
 # The question mark lands in a two-channel desk, then makes the choice for us.
 bench(e,STUDIO)
 z=ramp(t,0,.94);p=out(t,1.45,.53);q=out(t,2.67,.56)
 sel=-2.32*p+4.64*q;close=ramp(t,4.22,.81)
 target=v(.18*sel,-.19,.49)
 e.camera(target,1.9+10.25*z-.41*p-.14*q-9.19*close,.10+.43*z-.28*close,.23*sin(t*1.28)-.13,-.21+.27*z+.08*sin(t*1.82),1.28,.030,-.16)
 e.box((0,0,-.042),(10.24,5.10,.65),DARK,.271)
 e.box((0,0,.179),(10.17,5.036,.477),CREAM,.198)
 e.box((0,-.04,.374),(9.66,4.23,.147),G,.064)
 e.box((0,0,.442),(9.48,4.08,.088),PANEL,.041,low=True)
 for a in [-1,1]:
  for b in [-1,1]:bolt(e,4.85*a,2.26*b,.43,.075,.44*a)
 labelplate(e,-2.14,1.61,.514,4.55,.53,C['问题'],PAPER,INK,0,C['页码'])
 speaker(e,3.78,1.51,.494,9,.31)
 for i in range(4):led(e,.78+.29*i,1.54,.51,[RED,GOLD,MINT,BLUE][i],.064,i==int(t*6)%4)
 for i in range(2):
  a=t-(1.56,2.70)[i];x=3.02*(2*i-1)
  e.box((x,-.03,.49),(2.96,1.89,.114),INK,.05,low=True)
  v1=hit(a,0,.51)
  f=keyface(e,[C['左键'],C['右键']][i],[INK,W][i],0,.39,1.62,'0'+str(i+1),['A','B'][i],298)
  key(e,(x,-.03,.786-.188*v1),'',[GOLD,BLUE][i],width=2.8,h=1.73,depth=.57,face=f)
  meter(e,x-1.19,-1.37,.50,.56+.31*sin((t-1.)*7.+i)+.18*v1,GOLD if i==0 else MINT,17,.147)
 play(e,(0,0,.85-.24*close),1.85,RY(pi)@RZ(sin(t*3)*.102),False)
 e.box((0,-1.39,.508),(2.15,.168,.112),INK,.055,low=True)
 e.box((sel*.383,-1.39,.612),(.37,.47,.233),RED,.051)
 e.flash=.19*hit(t,4.82,.29)

# acts.py:49–90
def fork(e,t):
 bench(e,COB)
 s=out(t,.08,1.72);z=ramp(t,2.2,1.27);deep=ramp(t,3.56,.88)
 e.camera((-.64+1.*s+1.7*deep,1.8-1.53*s-1.15*z-.82*deep,.72),5.74+6.84*s-1.31*z-6.11*deep,.13+.47*s-.25*z,-.29+.31*z,.36-.25*s-.22*z,1.02,.041,-.035)
 # A miniature railway switch with paired nickel rails. The explanation literally forks.
 e.box((0,.3,-.11),(13.2,9.5,.49),BLUE,.206)
 for i in (-1,1):
  for j in range(7):
   e.box((i*(4.93+.21*j),.6,.14),(.113,8.6,.12),RIB,.053,low=True)
 for i in [-1,1]:
  for j in [-1,1]:bolt(e,i*4.43,j*3.35,.167,.103,.38*i)
 labelplate(e,-2.86,2.58,.21,2.39,.465,C['轨道'],GOLD,INK,0)
 labelplate(e,-2.86,1.94,.202,2.43,.51,C['轨道注'],INK,W,3)
 speaker(e,2.97,2.58,.174,12,.414,INK)
 for j in range(8):
  e.box((2.27+j*.19,1.98,.183),(.122,.257,.081),W if j!=int(t*6)%8 else RED,.036,low=True)
 def curve(q,sign):
  return v(2.11*sign*smooth((q-.322)/.49),3.75-7.7*q,.509)
 for sign in [-1,1]:
  q0=0 if sign<0 else .322
  pts=[curve(u,sign)for u in np.linspace(q0,1.,60)]
  lines=[[],[]]
  for i,p in enumerate(pts):
   a=unit(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)])
   b=v(a[1],-a[0],0)
   for j in range(2):lines[j].append(p+b*(j-.5)*.593)
   if i%3==0:
    ang=atan2(b[1],b[0])
    e.box(p-v(0,0,.169),(.96,.098,.294),DARK,.035,RZ(ang),True)
  for line in lines:wire(e,line,.067,ALOY,.91)
 for sign in [-1,1]:
  e.cyl((sign*2.11,-3.18,.208),.739,.18,BLACK)
  e.ring((sign*2.11,-3.18,.359),.75,GOLD if sign==-1 else RED)
 u=(t-.32)/3.64
 for j in range(4):
  q=u-.214*j
  if q<-.07 or q>1.06:continue
  for sign in ([-1,1]if q>.321 else [-1]):
   p=curve(q,sign)
   p[2]+=.44+.192*hit(q,.322,.28)-1.53*E(q,.874,.164)
   e.ball(p,.505 if j==0 else .404,[RED,GOLD,CREAM,MINT][(j+(1 if sign==1 else 0))%4],gloss=1.45)
 e.flash=.46*hit(t,4.05,.37)

# devices.py:74–91
def robot(e,x,y,z,n,t,scale=1,heads=False):
 s=scale
 o=v(x,y,z)
 c=[CREAM,GOLD,MINT,CREAM,RED,CREAM,SKY][n%7]
 phase=(n*7.799+1.31*sin(n*25.516))%6.28
 R=RZ(.093*sin(3.41*t+phase))@RY(.16*cos(2*t+phase))
 if not heads:
  e.box(o+v(0,-.262*s,-.15*s),(.471*s,.503*s,.365*s),c,.077*s,low=True)
  for i in [-1,1]:
   pos=o+v(i*.31*s,-.204*s,-.085*s)
   a=i*(.748+.81*sin(6*t+phase+i))
   e.box(pos+RZ(a)@v(0,-.118*s,0),(.117*s,.345*s,.17*s),c,.055*s,RZ(a),True)
   e.box(o+v(.129*s*i,-.536*s,-.119*s),(.186*s,.129*s,.26*s),DARK,.054*s,low=True)
 e.box(o,(.788*s,.565*s,.507*s),c,.117*s,R,True,gloss=.70)
 e.box(o+R@v(0,0,.245*s),(.60*s,.296*s,.094*s),DARK,.043*s,R,True)
 blink=.026 if (phase+t)%3.51<.139 else .126
 for i in [-1,1]:
  e.box(o+R@v(i*.145*s+.021*s*sin(7*t+phase),0,.292*s),(.074*s,blink*s,.046*s),W,.019*s,R,True,lit=1.27)

# blue/close.py:25–68
def cross_steps(e,t):
 # A gap in the staircase. The red cap turns into the missing step.
 z=ramp(t,.03,2.02);k=ramp(t,2.45,2.073);m=ramp(t,6.487,1.631)
 u=ramp(t,3.102,1.234)
 cross=E(t,4.784,.902)+E(t,5.94,.827)
 pupil=-2+E(t,.516,.634)+.03*sin(t*3)+cross
 foot=.704*hit(t,.5,.67)+.82*hit(t,4.784,.902)+.831*hit(t,5.94,.827)+.154*hit(t,5.42,.677)
 y=.528*pupil+foot
 x=1.394*pupil
 # Light falls on the gap. The glyph comes towards the camera at the very end.
 q=v(.0,6.92*(1-u)+.328*hit(t,4.112,.437),1.03*m)
 flip=RY(pi+.11*(1-u))@RX(-.16*(1-u)+.139*m)
 e.camera((mix(x,.0,z)-.226*k+.226*m,mix(y+.82,.576,z)-.466*m,.063+.927*m),4.94+7.074*z-2.637*k-6.588*m,-.194+.289*z-.205*k+.11*m,.298-.62*z+.267*k+.165*m,.112-.088*z-.189*k+.149*m,1.297,.039,-.264)
 e.sun=v(-.28,.966,.573)
 e.box((0,0,-10.2),(68,52,.869),NIGHT,.227,low=True)
 # A wave runs away up the stairs, one cap per beat.
 for i in range(-10,11):
  if i==0:continue
  zt=E(t,1.09+.139*i,.733) if i>1 else 1
  xx=i*1.394; yy=i*.528-5*(1-zt)
  e.box((xx,yy-4.034,-.187),(1.121,7.743,.861),STAIR,.069,low=True)
  p=v(xx,yy,-.017)
  e.box(p,(1.295,.962,1.194),CREAM if i%3 else GOLD,.127,front=keyface(e,str(4+i).zfill(2) if i>=-3 else '',INK,94,.468,1.3),taper=.092)
  if i>1:led(e,xx,yy-.761,.271,GOLD,.049)
 for i in range(150):
  # Drifting out-of-focus pin lights keep the dark spaces alive.
  s=i*37%151
  xx=(s/151-.5)*28+.419*cos(t*.83+i*.37)
  yy=((i*2.711+.241*t)%14.4)-7.2
  zz=-(i*3.927%7.752)-1.536
  e.ball((xx,yy,zz),.015+.027*(i%8==0)+.009*sin(i+.856*t),[MINT,SKY,GOLD,CREAM][i%4],lit=.81+.476*sin(t+i))
 for i in [-1,1]:e.box((i*.559,-2.513,-.337),(.081,4.151,.202),BLUE,.04,low=True)
 for j in range(12):e.box((0,-.832-.307*j,-.326),(1.106,.038,.139),GOLD,.018,low=True)
 e.origin=v(x,y+1.08,.092);e.parent=RY(.337+.43*k)@RZ(.164*sin(t*3)*z)@RX(-.041-.267*hit(t,3.08,1.387))
 robot(e,0,0,0,3,t,1.063)
 e.parent=I;e.origin=v(0,0,0)
 # The one who got there first turns around.
 xx=1.394*(2-E(t,2.04,.963)+E(t,5.187,.868));yy=1.087+xx*.379+.482*hit(t,2.061,.929)+.69*hit(t,5.187,.868)-5*(1-E(t,1.368,.733))
 e.origin=v(xx,yy-.133*hit(t,4.115,.777),.076)
 e.parent=RY(.07-1.046*E(t,2.06,1.052)+.5*E(t,4.91,1.18))@RZ(.131*hit(t,4.139,.712))
 robot(e,0,0,0,4,t,1.051)
 e.parent=I;e.origin=v(0,0,0)
 play(e,q,1.254,flip)
 e.flash=.121*hit(t,4.086,.466)

# ending.py:46–56
def reply(e,t):
 # Match the width and attitude of the prop in the preceding shot.
 drop=ramp(t,2.832,1.519)
 f=ramp(t,1.483,1.49);push=ramp(t,4.463,.537);h=hit(t,4.307,.497)
 p=v(0,.0,4.626-3.731*drop-.148*h+.052*sin(3.1*t)*(1-drop))
 R=RZ(.197*sin(f*pi)-.046*sin(1.86*t)*(1-drop))@RX(.131*(1-drop)+.133*sin(f*pi))@RY(pi*(1-f))
 e.camera(p+v(.0,.31*exp(-1.71*t),-.02),5.015+1.55*E(t,0,1.77)+1.26*drop-6.473*push,-.07+.373*drop-.24*push,.1-.314*drop+.237*push,.066*sin(t*1.775),1.056,.038,-.482)
 board(e,t-4.34,1-.824*drop-.179*h)
 play(e,p,2.31,R)
 e.flash=.39*push
 e.motion=(.002*sin(f*pi),0)

# match/penpal.py:15–19
def anchor(e,size,weight,width,angle=0):
 capsule=next(a for a in e.objs[0] if abs(a[12]*2-size)<.0002 and abs(a[14]*2-.497*size)<.001)
 r=np.array(capsule[:12]).reshape(3,4)
 spin=r[:,:3]@RY(pi)
 approach(e,weight,r[:,3],size*width,spin@RZ(angle),-.249*size)

# match/penpal.py:4–13
def approach(e,weight,target,width,orientation=I,focus=0.,lens=1.18):
 # Tie both optical axes to a point on the prop. Orthogonalise the interpolated camera frame.
 if weight<=0:return
 l,r=np.linalg.svd(mix(e.basis,orientation,weight))[::2]
 e.basis=l@r
 e.at=mix(e.at,np.array(target),weight)
 depth=mix(e.dist/e.span,lens,weight)
 f=mix(e.focus-e.dist,focus,weight)
 e.span=mix(e.span,width,weight);e.dist=depth*e.span;e.focus=e.dist+f
 e.eye=e.at+e.basis[:,2]*e.dist

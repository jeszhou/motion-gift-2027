"""Instanced mechanical toy stage. Z points out toward the lens. All timing in seconds."""
from pathlib import Path
from functools import lru_cache
from math import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2,moderngl as gl
cv2.setNumThreads(1)
A=Path(__file__).resolve().parent.parent/'风格'
fonts=[A/'SansBlack.otf',A/'SansMedium.otf',A/'SerifBold.otf',A/'SarasaMonoSlabSC-Bold.ttf',Path('/System/Library/Fonts/Avenir Next Condensed.ttc'),Path('/System/Library/Fonts/HelveticaNeue.ttc'),A/'SarasaMonoSlabSC-Bold.ttf']
fonts=[f if f.exists() else A/'SansBlack.otf' for f in fonts]
@lru_cache(250)
def font(s,n=0):return ImageFont.truetype(str(fonts[n%10]),round(s),index=n//10)
def v(*a):return np.array(a,'f')
I=np.eye(3,dtype='f')
def RX(a):
 c,s=cos(a),sin(a);return np.array(((1,0,0),(0,c,-s),(0,s,c)),'f')
def RY(a):
 c,s=cos(a),sin(a);return np.array(((c,0,s),(0,1,0),(-s,0,c)),'f')
def RZ(a):
 c,s=cos(a),sin(a);return np.array(((c,-s,0),(s,c,0),(0,0,1)),'f')
def unit(x):return x/max(.00001,np.linalg.norm(x))
def norm(x):return max(0,min(1,x))
def smooth(x):x=norm(x);return x*x*(3-2*x)
def E(t,a=0,w=1):return smooth((t-a)/w)
def out(t,a=0,w=1):return 1-(1-norm((t-a)/w))**4
def snap(t,a=0,w=1):x=norm((t-a)/w);return 1-(1-x)**3*cos(x*6.25)
def hit(t,a=0,w=.21):return sin(pi*norm((t-a)/w))**2
def ramp(t,a=0,w=1):x=norm((t-a)/w);return x*x*x*(x*(6*x-15)+10)
def mix(a,b,k):return a+(b-a)*k
def frame(n):
 u=v(0,1,0) if abs(n[1])<.94 else v(0,0,1)
 x=unit(np.cross(u,n));return np.stack([x,np.cross(n,x),n],axis=1)
def mat4(a):return np.ascontiguousarray(a.T,dtype='f').tobytes()
@lru_cache(256)
def rgb(value):
 if type(value)!=str:return value
 return tuple(int(value[j:j+2],16)/255 for j in (0,2,4))
def quadmesh(p,rows,cols,vertices,faces,reverse=False):
 start=len(vertices);vertices.extend(p)
 for i in range(rows-1):
  for j in range(cols-1):
   a=i*cols+j+start;b=a+cols
   f=[a,a+1,b,a+1,b+1,b];faces.extend(f[::-1] if reverse else f)
def cube(k=3):
 vs=[];fs=[]
 u=np.arange(k,-1,-1)/k
 steps=[(-1,-a)for a in u]+[(1,a)for a in u[::-1]]
 for z in range(3):
  for side in [-1,1]:
   ps=[]
   for y,y1 in steps:
    for x,x1 in steps:
     pt=np.roll([x,y,side],z-2)
     n=np.roll(unit(v(x1,y1,side)),z-2)
     ps.append([*pt,*n])
   quadmesh(ps,len(steps),len(steps),vs,fs,side<0)
 return vs,fs
def lathe(shape,k=48):
 vs=[];fs=[];p=[]
 for z,r,z1,r1 in shape:
  for i in range(k+1):
   a=i*2*pi/k
   p.append([r*cos(a),r*sin(a),z,r1*cos(a),r1*sin(a),z1])
 quadmesh(p,len(shape),k+1,vs,fs)
 return vs,fs
def geo(kind):
 if kind==0:return cube(3)
 if kind==3:return cube(1)
 if kind==1:return lathe([(-1,0,-1,0),(-1,.966,-1,0),(-.987,.991,-.707,.707),(-.97,1,0,1),(.97,1,0,1),(.987,.991,.707,.707),(1,.966,1,0),(1,0,1,0)],52)
 if kind==2:return lathe([(sin(t),cos(t),sin(t),cos(t))for t in np.linspace(-pi/2,pi/2,25)],40)
 if kind==4:return lathe([(-1,0,-1,0),(-1,1,0,1),(1,1,0,1),(1,0,1,0)],10)
 if kind==5:return lathe([(sin(t)*.10,.9+cos(t)*.10,sin(t),cos(t)) for t in np.linspace(-pi,pi,17)],52)
none=(0.,0.,0.,0.)
film=(0.,0.,-1.,1.)
class Atlas:
 def __init__(self,ctx):
  self.size=4096;self.tex=ctx.texture((self.size,self.size),4,dtype='f1');self.tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
  self.x=self.y=self.h=2;self.cache={};self.dirty=True
 def add(self,k,img):
  if k in self.cache:return self.cache[k]
  w,h=img.size
  if self.x+w+6>=self.size:self.x=3;self.y+=self.h+6;self.h=0
  assert self.y+h+3<self.size,(k,self.y,h)
  uv=tuple(e/self.size for e in [self.x+.5,self.y+.5,w-1,h-1])
  self.tex.write(img.convert('RGBA').tobytes(),viewport=(self.x,self.y,w,h))
  self.cache[k]=uv;self.h=max(self.h,h);self.x+=w+6;self.dirty=True
  return uv
 def paint(self,k,w,h,fn):
  if k in self.cache:return self.cache[k]
  a=Image.new('RGBA',(w,h));fn(ImageDraw.Draw(a),w,h);return self.add(k,a)
 def bind(self):
  if self.dirty:self.tex.build_mipmaps();self.dirty=False
  self.tex.use(0)
def label(a,key,w,h,fn):return a.paint(key,w,h,fn)
def fill(c):return '#'+c if isinstance(c,str)else c
def letter(d,x,y,text,n,ink,f=0,anchor='mm',**args):
 d.text((round(x),round(y)),text,font=font(round(n),f),anchor=anchor,fill=fill(ink),**args)
def verts(x,y,w,h,z):
 return [(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)]
class Engine:
 def __init__(self,W=1920,aa=1):
  self.w=W;self.h=W*9//16
  ctx=self.ctx=gl.create_standalone_context(require=410)
  print(ctx.info['GL_RENDERER'],self.w,self.h,flush=True)
  self.atlas=Atlas(ctx)
  self.movie=ctx.texture((1920,1080),3,dtype='f1');self.movie.filter=(gl.LINEAR,gl.LINEAR)
  self.overlay=ctx.texture((1920,1080),4,dtype='f1');self.overlay.filter=(gl.LINEAR,gl.LINEAR)
  self.overlay.repeat_x=self.overlay.repeat_y=False
  self.overlay.write(bytes(1920*1080*4))
  src=Path('stage.vert').read_text()
  self.p=ctx.program(vertex_shader=src,fragment_shader=Path('stage.frag').read_text())
  self.sp=ctx.program(vertex_shader=src,fragment_shader='#version 410 core\nvoid main(){}')
  self.post=ctx.program(vertex_shader='#version 410 core\nout vec2 uv;void main(){uv=vec2(float(gl_VertexID==1)*2.,float(gl_VertexID==2)*2.);gl_Position=vec4(uv*2.-1.,0.,1.);}',fragment_shader=Path('post.frag').read_text())
  self.strip=ctx.vertex_array(self.post,[])
  dims=(round(self.w*aa),round(self.h*aa))
  self.raw=ctx.texture(dims,4,dtype='f2');self.norm=ctx.texture(dims,4)
  self.depth=ctx.depth_texture(dims);self.depth.compare_func='';self.depth.filter=gl.NEAREST,gl.NEAREST
  self.shadow=ctx.depth_texture((2048,2048));self.shadow.compare_func='<=';self.shadow.filter=gl.LINEAR,gl.LINEAR
  self.frame=ctx.framebuffer([self.raw,self.norm],self.depth)
  self.sframe=ctx.framebuffer(depth_attachment=self.shadow)
  self.out=ctx.simple_framebuffer((self.w,self.h),components=4)
  for t in [self.raw,self.norm,self.depth,self.shadow]:t.repeat_x=t.repeat_y=False
  for j,key in enumerate(['images','movie','shadowTex']):self.p[key].value=j
  for j,key in enumerate(['base','depth','normals','overlay']):self.post[key].value=j
  self.geom=[]
  for k in range(6):
   vs,fs=geo(k)
   ar=ctx.buffer(np.array(vs,'f').tobytes())
   indices=ctx.buffer(np.array(fs,'u4').tobytes())
   ib=ctx.buffer(reserve=128*8192,dynamic=True)
   def vao(prog):
    return ctx.vertex_array(prog,[(ar,'3f 3f','pt','norm'),(ib,'4f 4f 4f 4f 4f 4f 4f 4f/i','r1','r2','r3','halfSize','paint','front','back','finish')],indices,skip_errors=True)
   self.geom.append((ib,vao(self.p),vao(self.sp)))
  self.reset(0)
 def reset(self,t):
  self.t=t;self.objs=[[]for k in self.geom]
  self.origin=v(0,0,0);self.parent=I
  self.flash=0;self.fade=1;self.motion=(0,0);self.tint=(1.,1.,1.);self.sun=v(-.48,.65,1);self.extent=0.
  self.camera()
 def camera(self,at=(0,0,0),span=10,pitch=0,yaw=0,roll=0,lens=1.12,blur=.053,focus=0):
  self.at=v(*at);self.basis=RZ(roll)@RY(yaw)@RX(pitch)
  self.dist=span*lens;self.span=span;self.focus=self.dist+focus;self.blur=blur
  self.eye=self.at+self.basis[:,2]*self.dist
 def obj(self,kind,p,dim,r,col,rot=I,front=none,back=none,gloss=.55,metal=0,taper=0,lit=0):
  if self.parent is not I:
   p=self.origin+self.parent@p;rot=self.parent@rot
  elif self.origin[0] or self.origin[1] or self.origin[2]:p=self.origin+p
  self.objs[kind].append((*rot[0],p[0],*rot[1],p[1],*rot[2],p[2],*dim,r,*rgb(col),gloss,*front,*back,metal,taper,lit,1))
 def box(self,p,d,col,r=.04,rot=I,low=False,**kw):
  a,b,c=d
  self.obj(3 if low else 0,p,(a*.5,b*.5,c*.5),min(r,.499*min(d)),col,rot,**kw)
 def cyl(self,p,r,h,col,rot=I,**kw):self.obj(1,p,(r,r,h*.5),0,col,rot,**kw)
 def ball(self,p,r,col,**kw):self.obj(2,p,(r,r,r),0,col,**kw)
 def pipe(self,a,b,rad,col,**kw):
  vec=np.asarray(b)-a;self.obj(4,(np.asarray(b)+a)*.5,(rad,rad,np.linalg.norm(vec)*.5+.001),0,col,frame(unit(vec)),**kw)
 def ring(self,p,r,col,rot=I,**kw):self.obj(5,p,(r,r,r),0,col,rot,**kw)
 def feed(self,img):
  self.movie.write(np.ascontiguousarray(cv2.resize(img,(1920,1080),interpolation=1)[:,:,::-1]))
 def render(self):
  ctx=self.ctx
  A=self.basis;d=self.dist;w=self.span
  near=max(.035,d*.034);far=d+max(54,w*5)
  V=np.eye(4);V[:3,:3]=A.T;V[:3,3]=-A.T@self.eye
  f=2*d/w
  proj=np.array([[f,0,0,0],[0,f*16/9,0,0],[0,0,(far+near)/(near-far),2*far*near/(near-far)],[0,0,-1,0]])
  l=unit(self.sun);sun=np.eye(4)
  extent=max(self.extent,1.52*w,5.5)
  sun[:3,:3]=np.diag([2/extent,2/extent,-1/max(14.,w*1.6)])@frame(l).T
  sun[:3,3]=-sun[:3,:3]@self.at
  for k,a in enumerate(self.objs):
   if a:self.geom[k][0].write(np.asarray(a,'f').tobytes())
  ctx.enable_only(gl.DEPTH_TEST|gl.CULL_FACE)
  self.sframe.use();self.sframe.clear()
  self.sp['vp'].write(mat4(sun))
  for k,a in enumerate(self.objs):
   if a:
    self.sp['typeId'].value=(0 if k==3 else k)
    self.geom[k][2].render(instances=len(a))
  self.frame.use();self.frame.clear(.048,.059,.082,1.)
  self.atlas.bind();self.movie.use(1);self.shadow.use(2)
  self.p['sun'].write(mat4(sun));self.p['vp'].write(mat4(proj@V))
  self.p['eye'].value=tuple(self.eye);self.p['keydir'].value=tuple(l);self.p['tint'].value=self.tint
  for k,a in enumerate(self.objs):
   if a:
    self.p['typeId'].value=(0 if k==3 else k)
    self.geom[k][1].render(instances=len(a))
  ctx.enable_only(0);self.out.use()
  for j,t in enumerate((self.raw,self.depth,self.norm,self.overlay)):t.use(j)
  for k,x in dict(nearZ=near,farZ=far,focal=self.focus,aperture=self.blur,time=self.t,span=w*self.focus/d,axisX=tuple(A[:,0]),axisY=tuple(A[:,1]),axisZ=tuple(A[:,2]),flash=self.flash,fade=self.fade,motion=self.motion).items():self.post[k].value=x
  self.strip.render(vertices=3)
  return np.frombuffer(self.out.read(components=4,alignment=1),dtype='uint8').reshape(self.h,self.w,4)[::-1]

from toys import *

# this/frames.py:108–113
def setup(e):
 e.join=e.ctx.program(vertex_shader='#version 410 core\nout vec2 uv;void main(){uv=vec2(float(gl_VertexID==1)*2.,float(gl_VertexID==2)*2.);gl_Position=vec4(uv*2.-1.,0.,1.);}',fragment_shader=Path('track.frag').read_text())
 for uniform,col in [('cream',WIPEPAPER),('blue',WIPEINK),('red',WIPEKEY)]:e.join[uniform].value=rgb(col)
 e.joinvao=e.ctx.vertex_array(e.join,[])
 e.plates=[e.ctx.texture((e.w,e.h),4)for j in range(2)]
 for a in e.plates:a.repeat_x=a.repeat_y=False
 for i,n in enumerate(['src','dst','overlay']):e.join[n].value=i

# this/frames.py:114–138
def draw(e,t,scene,joins):
 for cut,left,right,kind,x,y in joins:
  if not cut-left<=t<cut+right:continue
  if not hasattr(e,'join'):setup(e)
  h=t-cut
  s=(h+left)/(left+right)
  for j,a in enumerate([min(cut-.00001,t),max(t,cut+.00001)]):
   scene(e,a)
   e.plates[j].write(np.ascontiguousarray(e.render()))
  for i,tex in enumerate([*e.plates,e.overlay]):tex.use(i)
  for k,a in dict(mode=kind,u=s,dt=h,pin=(x,y)).items():e.join[k].value=a
  e.joinvao.render(vertices=3)
  return np.frombuffer(e.out.read(components=4,alignment=1),dtype='uint8').reshape(e.h,e.w,4)[::-1]
 scene(e,t)
 return e.render()

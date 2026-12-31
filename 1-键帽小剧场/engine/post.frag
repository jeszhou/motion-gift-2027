#version 410 core
in vec2 uv;
out vec4 frag;
uniform sampler2D base,depth,normals,overlay;
uniform float nearZ,farZ,focal,aperture,time,span,flash,fade;
uniform vec3 axisX,axisY,axisZ;
uniform vec2 size;
uniform vec2 motion;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float distZ(vec2 p){
 float z=texture(depth,p).r;
 return nearZ*farZ/(farZ-z*(farZ-nearZ));
}
float coc(float z){return min(.025,abs(1.-focal/max(.01,z))*aperture);}
vec3 camera(vec2 xy,float z){return (axisX*(xy.x-.5)+axisY*(xy.y-.5)*.5625)*span*z/focal -axisZ*z;}
void main(){
 float z=distZ(uv);
 vec3 pos=camera(uv,z);
 vec3 n=normalize(texture(normals,uv).xyz*2.-1.);
 vec4 col=texture(base,uv);
 vec3 sum=col.rgb;
 float total=1.;
 float blur=coc(z);
 float occ=0.,cover=0.;
 float phase=hash(floor(gl_FragCoord.xy)) * 6.283185;
 vec2 d=vec2(cos(phase),sin(phase));
 vec3 glow=vec3(0.);
 float rad=clamp(.32*focal/z/span,.002,.056);
 for(int i=0;i<20;i++){
   float k=(float(i)+.55)*.05;
   d=mat2(-.737368,-.67549,.67549,-.737368)*d;
   vec2 aoSample=uv+vec2(1.,1.77777778)*d*(rad*(k*k+.035));
   float za=distZ(aoSample);
   vec3 rel=camera(aoSample,za)-pos;
   float r=length(rel);
   float w=max(dot(rel,n)/max(.0001,r)-.065,0.);
   occ+=w*(1.-smoothstep(.004,.60,r));
   vec2 l=uv+vec2(1.,1.77777778)*d*sqrt(k)*max(blur,.00039)+motion*(k-.5);
   float zb=distZ(l);
   float m=1.-.88*smoothstep(.02,.6,zb-z)*smoothstep(.0002,.006,blur-coc(zb));
   vec3 v=texture(base,l).rgb;
   sum+=m*v;
   total+=m;
   if(i<8){
     vec3 q=texture(base,uv+.032*sqrt(k)*d).rgb;
     glow+=max(q-.88,vec3(0));
   }
 }
 vec3 c=sum/total*exp(-.093*occ*(1.-smoothstep(.001,.018,blur)));
 c+=glow*.012;
 if(time>54.78 && time<57.26){
   float dt=time-54.78;
   for(int j=0;j<18;++j){
     float i=float(j),a=fract(.8374*i+.35),b=fract(i*.6184+.14);
     float tr=dt*(.69+a*.55)-b*1.5;
     float radius=.023+fract(i*.5521+.06)*.107;
     vec2 cc=vec2((j%2==1?.205:.80)+.125*sin(i*8.1+1.6*dt),-.16+.848*tr);
     vec2 dp=(uv-cc)*vec2(1.777778,1.)/radius;
     float r=length(dp);
     if(r<1.02){
       vec3 lens=texture(base,uv+(cc-uv)*(.24-.56*r*r)).rgb;
       vec3 pearl=.56+.44*cos(6.4*r+dp.x*3.1-dp.y*2.9+vec3(.15,1.9,4.05));
       float glint=smoothstep(.78,.93,dot(dp,vec2(-.67,.75))/max(.03,r));
       float shine=exp(-pow((r-.83)*23.,2.))*glint+.73*exp(-pow(length(dp-vec2(-.56,.42))/.085,2.));
       vec3 refracted=mix(c,lens,.5)+pearl*(.02+.68*pow(r,9.))+.99*shine+.066*pow(r,4.);
       c=mix(c,refracted,1.-smoothstep(.963,1.01,r));
     }
   }
 }
 float vign=1.-.40*dot(uv-.5,uv-.5);
 c*=vign;
 c=mix(c,vec3(1.,.97,.89)*1.45,flash);
 c=mix(c,c/(1.+c*.23)*1.08,.53);
 c=pow(max(vec3(.0),c),vec3(1./2.2));
 c=clamp((c-.38)*1.057+.38,.0,1.);
 c+=vec3(.004,.006,.016)*clamp(1.-c*2.,0.,1.);
 c+=(hash(gl_FragCoord.xy+fract(time*3.023)*345.)-.5)*.018;
 vec4 text=texture(overlay,vec2(uv.x,1.-uv.y));
 c=mix(c,text.rgb,text.a);
 frag=vec4(c*fade,1.);
}

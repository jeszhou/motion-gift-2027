#version 410 core
uniform sampler2D images;
uniform sampler2D movie;
uniform sampler2DShadow shadowTex;
uniform vec3 eye;
uniform vec3 keydir;
uniform vec3 tint;
uniform int typeId;
in vec3 P,N,local,L,sh;
in vec4 color,tile,mat;
layout(location=0) out vec4 outColor;
layout(location=1) out vec4 outNormal;
const vec3 W=vec3(1.,.956,.88);
float shadow(vec3 pos,float ndl){
 vec3 p=pos;
 p.z-=.00019+.00054*(1.-ndl);
 if(any(lessThan(p,vec3(.001)))||any(greaterThan(p,vec3(.999))))return 1.;
 float s=0.;
 const vec2 taps[8]=vec2[](vec2(-.613,.617),vec2(.17,-.094),vec2(.519,.394),vec2(-.483,-.508),vec2(.021,-.92),vec2(.85,-.32),vec2(-.87,.022),vec2(.069,.795));
 for(int k=0;k<8;k++)s+=texture(shadowTex,vec3(p.xy+.00155*taps[k],p.z));
 return .125*s;
}
float gaussian(float x){return exp(-x*x);}
vec3 srgb(vec3 x){return pow(max(x,vec3(0)),vec3(.45455));}
float noise(vec3 p){
 p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.zyx+33.33);
 return fract((p.x+p.y)*p.z);
}
void main(){
 vec3 albedo=color.rgb;
 float metal=mat.x;
 vec3 n=normalize(N);
 vec3 V=normalize(eye-P);
 vec3 d=normalize(keydir);
 vec3 e=reflect(-V,n);
 float ndl=dot(n,d);
 float fres=pow(1.-max(0.,dot(n,V)),4.);
 float sun=shadow(sh,max(0.,ndl));
 float glossy=color.a;
 vec4 tex=vec4(0.);
 if(abs(tile.z)>.00001&&abs(L.z)>.55){
   vec2 uv=local.xy*vec2(.5,-.5)/(1.-mat.y*max(0.,L.z))+.5;
   if(L.z<0.)uv.x=1.-uv.x;
   if(tile.z<0.)tex=texture(movie,clamp(uv,.0005,.9995));
   else tex=texture(images,tile.xy+clamp(uv,0.,1.)*tile.zw);
   tex.a*=smoothstep(.64,.98,abs(L.z));
   albedo=mix(albedo,tex.rgb,tex.a);
 }
 vec3 raw=pow(albedo,vec3(2.2));
 float fleck=(noise(floor(P*152.))-.5)*.047;
 vec3 ambient=mix(vec3(.105,.103,.137),vec3(.452,.50,.585),.5+.5*dot(n,normalize(vec3(-.25,.72,.54))));
 vec3 base=raw*(ambient+(1.19*sun*W*max(0.,ndl))+.12*max(0.,n.x)*vec3(.94,.80,.55));
 float bend=smoothstep(-.95,.73,local.z);
 if(mat.y>0.)base*=.58+.42*bend;
 vec3 halfV=normalize(d+V);
 float ndh=clamp(dot(n,halfV),0.,1.);
 float refl=pow(ndh,77.)*.28+pow(ndh,416.)*.51;
 float band=gaussian((e.x+e.z*.35+.35)*11.)*smoothstep(-.7,.1,e.y)+.78*gaussian((e.y-.42)*21.)*smoothstep(.12,.6,e.x);
 vec3 spec=glossy*(.57*refl*sun+(.043+.72*fres)*band)*W;
 spec+=vec3(.54,.715,.98)*pow(max(0.,dot(n,normalize(vec3(.77,.42,-.54)))),6.)*glossy*.34;
 spec+=glossy*fres*(W*.14+.42*max(0.,dot(n,vec3(-.74,.5,.1))));
 if(metal>0.){
   float h=e.y+.21*e.x+.11*sin(e.x*7.6+e.z*3.);
   vec3 c=mix(vec3(.054,.049,.05),vec3(.84,.96,1.),smoothstep(.08,.22,h))*.88;
   c+=.79*gaussian((h+.42)*9.)+1.32*gaussian((h-.19)*12.)+band*2.;
   c*=.24+.76*sun;
   base=mix(base,c*albedo,metal);
 }
 vec3 col=(base+spec)*(1.+fleck);
 if(mat.z>0.)col=mix(col,raw*(1.+max(mat.z-1.,0.)),min(1.,mat.z));
 if(tile.z<0.)col=mix(col,raw*(1.+.065*gaussian((local.y+.3)*3.)),.96*tex.a);
 outColor=vec4(col*tint,mat.w);
 outNormal=vec4(n*.5+.5,1.);
}

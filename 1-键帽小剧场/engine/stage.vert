#version 410 core
uniform mat4 vp;
uniform mat4 sun;
uniform int typeId;
in vec3 pt, norm;
in vec4 r1,r2,r3,halfSize,paint,front,back,finish;
out vec3 P,N;
out vec3 local;
out vec3 L;
out vec4 color;
out vec4 tile;
out vec4 mat;
out vec3 sh;
void main(){
 mat3 rot=transpose(mat3(r1.xyz,r2.xyz,r3.xyz));
 vec3 p; vec3 dim=halfSize.xyz;
 vec3 n=norm;
 if(typeId==0){
   float r=halfSize.w;
   p=(dim-r)*pt+r*norm;
   float slope=finish.y*0.5;
   p.xy*=1.-slope*(p.z/dim.z+1.);
   n.z+=dot(n.xy,p.xy)*slope/dim.z;
 }else{
   p=pt*dim;
   n=normalize(n/dim);
 }
 vec3 w=rot*p+vec3(r1.w,r2.w,r3.w);
 P=w;N=normalize(rot*n); L=norm;local=p/dim;
 tile=norm.z>=0?front:back;
 color=paint;mat=finish;
 vec4 q=sun*vec4(w,1.);
 sh=q.xyz*.5+.5;
 gl_Position=vp*vec4(w,1.);
}

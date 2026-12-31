#version 410 core
in vec2 uv;
out vec4 frag;
uniform sampler2D src,dst,overlay;
uniform float u,dt;
uniform vec2 pin;
uniform int mode;
const vec2 asp=vec2(1.,.5625);
const float pi=3.14159265;
uniform vec3 cream,blue,red;
float sq(float a){return a*a;}
float bell(float a){return exp(-sq(a));}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float card(vec2 p,vec2 b,float r){
 vec2 q=abs(p)-b+r;
 return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
vec3 samplem(sampler2D image,vec2 st,vec2 dir) {
 vec3 s=texture(image,st).rgb*2.;
 for(int i=1;i<=4;i++){
  vec2 k=dir*float(i)/4.;
  s+=texture(image,st+k).rgb+texture(image,st-k).rgb;
 }
 return s*.1;
}
void main(){
 vec2 q=vec2(uv.x,1.-uv.y);
 float p=smoothstep(0.,1.,u);
 float h=sin(pi*p);
 vec2 d=(q-pin)*asp;
 vec3 A=texture(src,q).rgb,B=texture(dst,q).rgb;
 vec3 c=A;
 if(mode==0 || mode==13 || mode==19 || mode==20) {
  // Both cameras point at the same object. Rack the background through its plane of focus.
  float k=smoothstep(.110,.346,length(d));
  float v=smoothstep(-.108-.11*k,.093+.107*k,dt);
  float sm=k*bell(dt*8.);
  vec2 blur=sm*(d+vec2(d.y,-d.x)*.61)*.059;
  c=mix(samplem(src,q,blur),samplem(dst,q,blur),v);
  if(mode==20){
   float area=card(d,vec2(.345,.174),.048);
   c=mix(c,mix(A,B,smoothstep(-.061,.064,dt)),1.-smoothstep(0.,.058,area));
  }
  if(mode==13 || mode==19){
   // The lettered key turns edge on before the new legend arrives.
   float a=smoothstep(-.181,.178,dt);
   float lh=cos(a*pi);
   float rise=sin(a*pi);
   float width=mode==13?.222:mix(.256,.752,smoothstep(.285,.716,a));
   float halfH=mode==13?mix(.149,.042,smoothstep(.321,.71,a)):.147;
   vec2 local=d/vec2(1.,max(.001,abs(lh)));
   float side=card(d,vec2(width,halfH*abs(lh)+.044*rise),.014);
   float front=card(d,vec2(width,halfH*abs(lh)),.013);
   vec3 wall=mode==13?red:vec3(.975,.725,.153);
   vec3 paint=lh>0.?texture(src,pin+local/asp).rgb:texture(dst,pin+local/asp).rgb;
   vec3 shell=wall*(.91+.094*cos(d.y*74.));
   vec2 axis=vec2(0.,.079*rise);
   float gap=smoothstep(-.071,.072,dt);
   vec3 bg=mix(samplem(src,q,axis),samplem(dst,q,axis),gap);
   float strong=smoothstep(.0,.325,rise);
   c=mix(c,bg*(1.-.583*rise),strong);
   c=mix(c,shell,(1.-smoothstep(-.003,.006,side))*strong);
   c=mix(c,paint*(.66+.34*abs(lh))+.123*rise,(1.-smoothstep(-.001,.002,front))*strong);
  }
 } else if(mode==1) {
  // The full stop lifts out of the question mark. Hand its specular light back to the track.
  float z=smoothstep(-.409,.326,dt);
  vec2 o=mix(vec2(.485,.437),vec2(.584,.071),z)+vec2(-.058*sin(z*pi),.162*sin(z*pi));
  float r=mix(.029,.051,z)+.862*pow(max(0.,sin(pi*z)),2.35);
  vec2 D=(q-o)*asp/r;
  float l=length(D);
  float a=smoothstep(.05,.947,p);
  c=mix(A,B,smoothstep(-.126,-.006,dt));
  float f=1.-smoothstep(.929,1.035,l);
  float n=sqrt(max(0.,1.-l*l));
  vec3 N=vec3(D,n);
  float rim=pow(1.-n,3.);
  vec3 C=mix(cream,red,smoothstep(.016,.34,p));
  vec3 I=C*(.65+.42*max(0.,dot(N,normalize(vec3(-.55,-.72,1.)))))+rim*vec3(.28,.25,.31);
  I+=.72*bell((D.x+.367)*7.)*bell((D.y+.461)*23.)+.39*bell((l-.86)*14.)*max(0.,-D.y-.1);
  I+=.093*mix(A,B,a)*rim;
  c=mix(c,I,f*smoothstep(0.,.137,u)*(1.-smoothstep(.913,.964,u)));
 } else if(mode==2 || mode==7 || mode==14) {
  // Inside a switch, a countdown clock, or a tape bobbin.
  float r=length(d);
  float k=mode==14 ? 1.-p:p;
  float R=mix(-.041,.724,k);
  float a=atan(d.y,d.x);
  float e=r-R;
  vec2 dir=vec2(d.y,-d.x);
  vec2 Q=pin+(rot((mode==14?.295:-.128)*h)*d)/asp;
  vec3 outer=mode==14 ? samplem(dst,Q,dir*h*.041) : samplem(src,Q,dir*h*.031);
  vec3 inner=mode==14 ? samplem(src,pin+(q-pin)*(1.-.17*p),d*h*.026):samplem(dst,pin+(q-pin)*(.903+.097*p),d*h*.021);
  float rimw=mode==7?.008:.017;
  c=mix(inner*(1.-.4*bell(e/.042)),outer, smoothstep(-.003,.003,e));
  float tick=smoothstep(.58,.89,cos((a+3.29*p)*(mode==7?90.:42.)));
  vec3 rail=mode==7?cream:mix(vec3(.16,.18,.227),red,.6-.3*cos(a+1.37));
  rail*=.86+.17*sin(a*3.+p*6.);
  rail+=.23*bell((e-.005)/.0025)+.55*bell((a+2.1)/.27);
  rail*=1.-.53*tick*smoothstep(.002,.009,e);
  c=mix(c,rail,1.-smoothstep(rimw*.58,rimw,abs(e)));
 } else if(mode==3 || mode==10) {
  // Paper rolls from the same direction as the platen, casting a travelling occlusion.
  bool clack=(mode==10);
  float angle=clack?-.197:.041;
  vec2 g=rot(angle)*((q-.5)*asp);
  float y=g.y+(p-.5)*.91;
  vec2 shift=vec2(.0,.181*h);
  vec3 a=samplem(src,q+shift*p,vec2(.0,h*.022));
  vec3 b=samplem(dst,q-shift*(1.-p),vec2(.0,h*.017));
  c=mix(a*(1.-.385*bell((y+.02)/.053)),b,smoothstep(-.003,.003,y));
  float r=clack?.057:.025;
  float dy=y/r;
  float edge=1.-smoothstep(.871,1.025,abs(dy));
  float shine=bell((dy+.295)*4.7);
  vec3 metal=vec3(.229,.257,.315)*(.743+.25*cos(dy*3.14))+vec3(.244,.22,.205)*shine;
  if(clack){
   float z=fract((g.x+.44*y-p*.101)*9.7);
   metal=mix(blue*.689,cream,smoothstep(.15,.235,z)-smoothstep(.622,.727,z))*(.893+.092*shine);
  }else if(abs(g.x)>.359 && abs(g.x)<.409)metal=red*(.795+.174*cos(dy*pi))+.17*shine;
  c=mix(c,metal,edge);
 } else if(mode==4) {
  // Two leaves swing open around a spine. They carry the next real plate.
  float t=.5*pi*p;
  float w=sin(t)*.588;
  float x=abs(d.x);
  float fold=cos(t);
  vec2 samplePos=vec2(.5+d.x/max(.008,sin(t)*1.14-.14*p),.5+(q.y-.5)*(1.-fold*.339*x));
  vec3 art=samplem(dst,samplePos,vec2(h*.008,0.))*(1.+h*(d.x>0.?.069:-.124));
  art+=.167*h*bell((x-w+.013)/.033);
  c=mix(A*(1.-.422*h*bell((x-w)/.088)),art,1.-smoothstep(w-.004,w+.001,x));
  c*=1.-.205*bell(x/.007)*h;
 } else if(mode==5 || mode==9) {
  // The old plate is carried on the faces of a bank of hinged tiles.
  vec2 size=(mode==5?vec2(13.,7.):vec2(6.,1.));
  vec2 cell=floor(q*size);
  vec2 loc=fract(q*size)-.5;
  vec2 center=(cell+.5)/size;
  float delay=mode==5?(.371*center.x+.247*(1.-center.y)):.467*abs(center.x-pin.x)*1.847;
  float a=smoothstep(delay,delay+(mode==5?.409:.51),u);
  float f=cos(pi*a);
  vec2 pos=vec2(loc.x,loc.y/(abs(f)+.0002));
  vec2 S=(pos+.5+cell)/size;
  vec3 tex=f<0.?texture(dst,S).rgb:texture(src,S).rgb;
  float transition=sin(a*pi);
  float vis=1.-smoothstep(.482,.50,abs(pos.y));
  vec3 base=blue*.73+vec3(.165,.161,.157)*(1.-transition);
  vec3 panel=tex*(1.-.24*transition)+.159*transition*bell((pos.y-.25)*6.);
  panel+=.203*transition*bell((pos.y+.443)*29.);
  if(mode==5) panel=mix(panel,blue*.36,transition*smoothstep(.418,.503,abs(loc.x)));
  c=mix(mix(A,B,step(.5,a)),mix(base,panel,vis),smoothstep(.0,.232,transition));
 } else if(mode==6) {
  // Playhead exits the miniature at real time, runs back across the display to expose its footage.
  float x=1.105-1.232*smoothstep(.027,.951,u);
  float z=q.x-x;
  vec2 Q=pin+(q-pin)*(1.-.058*h);
  c=mix(samplem(src,Q,vec2(.009*h,.0)),samplem(dst,Q,vec2(.006*h,.0)),smoothstep(-.002,.002,z));
  c*=1.-.167*bell(z/.019);
  float a=abs(z);
  float b=min(q.y,1.-q.y);
  c+=vec3(.199,.007,.003)*bell(z/.0092);
  c=mix(c,red+.05,(1.-smoothstep(.003,.005,a))+(1.-smoothstep(.0,.004,abs(z)+b*.456-.024))*smoothstep(.004,.006,a));
 } else if(mode==8 || mode==17) {
  // Collapse real camera into a spectator's glass visor, or into the end machine.
  bool face=(mode==8);
  vec2 end=face?vec2(.331,.382):vec2(.52,.43);
  vec2 center=mix(vec2(.5),end,p);
  vec2 halfw=mix(vec2(.54,.30375),face?vec2(.076,.034):vec2(.395,.015),p);
  vec2 local=rot((face?.365:-.113)*p)*((q-center)*asp);
  float r=card(local,halfw,mix(.014,.011,p));
  float v=smoothstep(.76,1.,u);
  float gloss=bell((r-.006)/.003);
  vec2 samplePos=.5+.5*local/halfw;
  vec3 pan=samplem(src,samplePos,(samplePos-.5)*h*.041);
  float edge=1.-smoothstep(-.001,.003,r);
  c=mix(B,mix(B*(1.-.284*bell(r/.04)),blue*.53+.295*gloss,1.-smoothstep(.011,.015,r)),1.-v);
  c=mix(c,pan,edge*(1.-v));
 } else if(mode==11 || mode==12) {
  // Refraction and the thin-film interference colours follow the smaller bubbles in the footage.
  bool reverse=(mode==12);
  float k=reverse?1.-p:p;
  vec2 o=mix(pin,vec2(.5,.485),k);
  vec2 D=(q-o)*asp;
  float r=length(D)/max(.002,.757*k+.006);
  vec2 off=D/asp*(.211*min(1.,r*r*r)-.105)*h;
  vec3 outside=reverse?B:A;
  vec2 caustic=mix(vec2(.513,.425)+(q-o+off)/(.263+1.694*k),q+off,smoothstep(.105,.443,k));
  vec3 inside=(reverse?texture(src,q+off):texture(dst,caustic)).rgb;
  vec3 pearl=.53+.47*cos(6.4*r+D.x*6.-D.y*4.5+vec3(.15,1.9,4.05));
  float light=smoothstep(.7,.924,dot(normalize(D),vec2(-.67,-.75)));
  float shine=bell((r-.878)*19.)*light+.713*bell((r-.966)*35.);
  inside+=pearl*(.03+.58*pow(min(r,1.),9.))*h+shine*h+.045*h;
  c=mix(outside,inside,(1.-smoothstep(.955,1.017,r))*smoothstep(.006,.072,k));
 } else if(mode==15) {
  // A rubber hub becomes a blue pin in the printed quote.
  vec2 o=mix(vec2(.5,.5),vec2(.152,.421),p);
  vec2 l=(q-o)*asp;
  float r=length(l);
  float R=mix(.193,.013,p)+.689*pow(h,2.);
  vec2 hq=pin+rot(-.336*p)*d/asp;
  vec2 bq=.5+rot(.239*(1.-p))*((q-.5)*asp)/asp;
  c=mix(samplem(src,hq,vec2(.019,.016)*h),samplem(dst,bq,vec2(.03,-.005)*h),smoothstep(.396,.594,p));
  vec3 edge=mix(red,vec3(.08,.196,.63),smoothstep(.508,.921,p))*(.744+.259*cos(length(l)*2.5)+.066*sin(atan(l.y,l.x)));
  vec2 slot=rot(9.*p)*l;
  edge+=.238*bell((r-R*.941)/.013)*max(.0,-l.y*.95);
  edge=mix(edge,vec3(.637,.671,.702)*(.751+.207*cos(slot.x*5.)),1.-smoothstep(.351,.371,r/R));
  edge=mix(edge,blue*.25,1.-smoothstep(-.002,.004,card(slot,vec2(.219,.026)*R,.001)));
  c=mix(c,edge,h*(1.-smoothstep(.971*R,R,r)));
 } else if(mode==16) {
  // Grow the white PLAY triangle through the lens.
  float a=p*p*2.64+.012;
  vec2 l=d/a;
  float D=max(-l.x-.44,abs(l.y)+.526*l.x-.434)*a;
  vec3 shot=samplem(dst,pin+(q-pin)*(.83+.17*p),d*h*.014);
  c=mix(A,shot,1.-smoothstep(-.009,.007,D));
  c+=cream*.391*bell(D/.017)*h;
 } else {
  // The lights go out after the end title. An eyelid reopens on the sleeping reader.
  float a=1.-smoothstep(0.,.478,u)+smoothstep(.403,1.,u);
  float y=abs(d.y)+.383*d.x*d.x;
  vec3 cover=mix(vec3(.071,.138,.272),vec3(.121,.266,.588),a)*(.772+.261*cos(q.y*3.14159));
  c=mix(cover,mix(A,B,smoothstep(.421,.478,u)),1.-smoothstep(.428*a-.014,.428*a+.005,y));
  c+=vec3(.019,.056,.137)*bell((y-.438*a)*59.);
  float glow=bell(length(d)/.016)*h;
  c+=vec3(.998,.245,.088)*glow;
 }
 vec4 text=texture(overlay,q);
 frag=vec4(mix(c,text.rgb,text.a),1.);
}

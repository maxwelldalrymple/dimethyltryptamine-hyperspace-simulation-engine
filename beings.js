// Twenty-five beings as distance fields, sculpted on the graphics card into a 3D texture.
// Output: r = distance, g = eye (1 at the pupil, 0 at the rim), b = chrome, a = inner light. x >= 0 only: all are mirrored.
import * as THREE from 'three'; import { SLOTS } from './slots.js';
import { ACTS } from './acts.js'; import { SCULPTOR } from './sculptor.js';
const small = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches;      // phones get smaller sculptures
export const COUNT = 25, DEEP = 13, SIZE = small ? [50, 122, 72] : [72, 176, 104], LO = [0, -1.95, -1.25], HI = [1.75, 2.25, 1.25], BLO = [-1.95, -2.2, -1.5], BHI = [1.95, 2.5, 1.9];      // BLO, BHI: the room its leaning and swaying need
const SCULPT = `
  float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
  float ell(vec3 p,vec3 c,vec3 r){ p-=c; float a=length(p/r), b=length(p/(r*r)); return b<1e-6 ? -min(r.x,min(r.y,r.z)) : a*(a-1.)/b; }
  float cap(vec3 p,vec3 a,vec3 b,float r,float s){ vec3 u=b-a; float t=clamp(dot(p-a,u)/dot(u,u),0.,1.); return length(p-a-u*t)-mix(r,s,t); }
  mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,s,-s,c); }
  vec4 join(vec4 a, vec4 b, float k){ float d=smin(a.x,b.x,k), w=clamp(.5+.5*(b.x-a.x)/k,0.,1.); return vec4(d,mix(b.yzw,a.yzw,w)); }
  vec4 skin(float d){ return vec4(d,0.,0.,0.); }
  vec4 eye(vec3 p, vec3 c, float r){ vec3 q=p-c; return vec4(length(q)-r, clamp(1.-length(q.xy)/r,0.,1.)*step(0.,q.z), 0.,0.); }
  vec4 put(vec4 a, vec4 b){ return a.x<b.x ? a : b; }

  vec4 face(vec3 p, float open){
    float x=p.x=abs(p.x); 
    float d=ell(p,vec3(0.,.30,-.10),vec3(.60,.70,.74)); d=smin(d,ell(p,vec3(0.,-.18,.10),vec3(.46,.68,.55)),.18);
    d=smin(d,ell(p,vec3(0.,-.76,.43),vec3(.13,.10,.11)),.2); d=smin(d,ell(p,vec3(.32,-.13,.42),vec3(.16,.12,.15)),.16);
    d=smin(d,cap(p,vec3(.07,.13,.655),vec3(.36,.17,.50),.04,.035),.12);
    d=-smin(-d,ell(p,vec3(.215,-.005,.70),vec3(.145,.09,.12)),.10);
    d=smin(d,cap(p,vec3(0.,.12,.63),vec3(0.,-.19,.775),.035,.055),.09); d=smin(d,ell(p,vec3(0.,-.225,.77),vec3(.06,.05,.065)),.04);
    d=smin(d,ell(p,vec3(.075,-.245,.69),vec3(.042,.038,.06)),.04);
    d=smin(d,ell(p,vec3(.045,-.418,.645),vec3(.105,.036,.065)),.03); d=smin(d,ell(p,vec3(0.,-.492,.635),vec3(.105,.045,.068)),.025);
    d=-smin(-d,cap(p,vec3(0.,-.453,.72),vec3(.15,-.447,.64),.009,.006),.02);
    d=smin(d,ell(p,vec3(.635,.02,-.06),vec3(.05,.19,.10)),.05);
    vec4 s=skin(d); vec3 e=vec3(.215,-.012,.505); 
    if(open<.5) s=join(s,vec4(ell(p,e,vec3(.13,.09,.11)),0.,0.,smoothstep(.03,.0,abs(p.y+.05-.5*(x-.215)*(x-.215)))*step(abs(x-.215),.11)),.025);
    else { vec4 b=eye(p,e+vec3(0.,0.,-.005),.112); s=put(s,b); float lid=abs(length((p-e).xy*vec2(.80,1.35))-.098); s=join(s,skin(max(lid-.014,abs(p.z-.585)-.05)),.03); }
    return s;
  }
  vec4 shoulders(vec4 s, vec3 p){ float d=cap(p,vec3(0.,-.55,-.12),vec3(0.,-1.2,-.18),.25,.29); d=smin(d,ell(p,vec3(0.,-1.62,-.18),vec3(1.08,.42,.40)),.26); return join(s,skin(d),.12); }

  vec4 sleeper(vec3 p){ return shoulders(face(p,0.),p); }
  vec4 listener(vec3 p){                         // long-skulled, seated, hands open on its knees
    vec3 q=p-vec3(0.,1.02,0.); float d=ell(q,vec3(0.,.42,-.12),vec3(.60,.62,.66)); d=smin(d,ell(q,vec3(0.,-.12,.14),vec3(.33,.52,.36)),.32); d=smin(d,ell(q,vec3(0.,-.55,.30),vec3(.09,.09,.09)),.2);
    d=smin(d,cap(q,vec3(.06,.18,.50),vec3(.46,.40,.28),.05,.03),.12); d=smin(d,cap(q,vec3(0.,.10,.50),vec3(0.,-.16,.53),.02,.035),.08); d=-smin(-d,cap(q,vec3(0.,-.36,.50),vec3(.07,-.355,.48),.008,.005),.03);
    vec4 s=skin(d); vec3 e=q-vec3(.25,.07,.36); e.xy=rot(-.50)*e.xy; float ed=ell(e,vec3(0.),vec3(.235,.115,.13)); s=put(s,vec4(ed,clamp(1.-length(e.xy/vec2(.235,.115)),0.,1.)*step(0.,e.z),0.,0.));
    float b=cap(p,vec3(0.,.55,-.06),vec3(0.,.05,-.10),.095,.12); b=smin(b,ell(p,vec3(0.,-.18,-.08),vec3(.40,.34,.22)),.16); b=smin(b,ell(p,vec3(0.,-.85,-.10),vec3(.27,.45,.20)),.22);
    for(int i=0;i<4;i++){ float y=-.18-.13*float(i); b=smin(b,cap(p,vec3(0.02,y+.04,.13),vec3(.30-.03*float(i),y,.02),.018,.012),.04); }
    b=smin(b,cap(p,vec3(.38,-.02,-.08),vec3(.72,-.62,-.02),.085,.065),.10); b=smin(b,cap(p,vec3(.72,-.62,-.02),vec3(.98,-1.10,.42),.065,.05),.05);
    for(int i=0;i<4;i++){ float a=-.5+.34*float(i); b=smin(b,cap(p,vec3(.98,-1.10,.42),vec3(.98+.26*sin(a+.35),-1.02+.10*cos(a*2.),.48+.24*cos(a)),.034,.014),.04); }
    b=smin(b,cap(p,vec3(.14,-1.22,-.02),vec3(.98,-1.32,.22),.17,.11),.12); b=smin(b,cap(p,vec3(.98,-1.32,.22),vec3(.02,-1.48,.50),.11,.06),.08);
    vec4 t=join(s,skin(b),.10); t=put(t,vec4(length(p-vec3(0.,-.16,.15))-.055,0.,0.,1.)); return t;
  }
  vec4 ram(vec3 p){                              // horned, winged, a star in its chest
    float d=ell(p,vec3(0.,.22,-.02),vec3(.44,.46,.46)); d=smin(d,cap(p,vec3(0.,.05,.25),vec3(0.,-.36,.62),.27,.19),.20); d=smin(d,ell(p,vec3(0.,-.50,.50),vec3(.17,.13,.20)),.12);
    d=smin(d,cap(p,vec3(.05,.22,.44),vec3(.36,.34,.22),.06,.05),.10); d=-smin(-d,ell(p,vec3(.085,-.33,.82),vec3(.035,.03,.06)),.04); d=-smin(-d,cap(p,vec3(0.,-.47,.74),vec3(.20,-.42,.50),.012,.008),.03);
    d=smin(d,cap(p,vec3(.40,.10,-.02),vec3(.86,-.02,.02),.10,.02),.08);
    vec4 s=skin(d); s=put(s,eye(p,vec3(.245,.12,.37),.105)); float h=9.; vec3 a=vec3(.20,.52,.05);
    for(int i=1;i<=15;i++){ float t=float(i)/15., an=1.9-t*5.6, r=.46*(1.-.62*t); vec3 b=vec3(.62,.66,-.05)+vec3(-cos(an+1.25)*r*1.15,sin(an+1.25)*r,.34*t); float w=mix(.15,.025,t)*(1.+.16*float(i%2)); h=smin(h,cap(p,a,b,w,w*.92),.02); a=b; }
    s=join(s,vec4(h,0.,.85,0.),.06);
    float b=cap(p,vec3(0.,-.40,-.15),vec3(0.,-.95,-.15),.28,.34); b=smin(b,ell(p,vec3(0.,-1.35,-.15),vec3(.78,.50,.40)),.25); s=join(s,skin(b),.14);
    float f=9.; for(int i=0;i<7;i++){ float t=float(i)/6.; vec3 q=p-vec3(.55,-1.05,-.38); q.xy=rot(-(1.25-1.55*t))*q.xy; float L=1.02-.28*t; f=smin(f,max(ell(q,vec3(L*.55,0.,.03*float(i)),vec3(L*.55,.105,.05)),-9.),.03); }
    s=join(s,vec4(f,0.,.25,0.),.05); return put(s,vec4(length(p-vec3(0.,-1.12,.24))-.10,0.,0.,1.));
  }
  vec4 many(vec3 p){                             // three faces grown from one skull
    vec4 s=face(p,1.); for(int i=0;i<2;i++){ vec3 q=p; float a=float(i)<.5 ? 1.02 : 2.05; q.x-=float(i)<.5 ? .30 : .34; q.xz=rot(a)*q.xz; q*=1.10; vec4 f=face(q,1.); f.x/=1.10; s=join(s,f,.10); }
    s=join(s,vec4(length(p-vec3(0.,.52,.60))-.055,0.,0.,1.),.03); return shoulders(s,p);
  }
  vec4 tower(vec3 p){                            // faces climbing out of faces
    vec4 s=shoulders(face((p-vec3(0.,-.35,0.))*1.12,1.)*vec4(1./1.12,1.,1.,1.),p); float k=1., y=-.35;
    for(int i=0;i<5;i++){ k*=.74; y+=.60*k+.10; vec4 f=face((p-vec3(0.,y,-.02-.10*float(i)))/(k*.95),1.); f.x*=k*.95; s=join(s,f,.07*k+.015); }
    return put(s,vec4(length(p-vec3(0.,2.02,-.40))-.05,0.,0.,1.));
  }
  vec4 serpent(vec3 p){                          // a still face under a hood of seven serpents
    vec4 s=face((p-vec3(0.,-.25,.10))/.74,0.); s.x*=.74; float hood=max(ell(p,vec3(0.,.30,-.45),vec3(1.10,1.25,.16)),-9.); hood+=.018*sin(p.x*22.)*sin(p.y*16.); s=join(s,skin(hood),.12);
    for(int i=0;i<4;i++){ float t=float(i), a=t*.43; vec3 c=vec3(sin(a)*1.10,.42+cos(a)*1.18,-.10), m=vec3(sin(a)*.82,.30+cos(a)*.95,-.42); float b=smin(cap(p,m,c,.12,.10),cap(p,vec3(sin(a)*.4,.1,-.5),m,.16,.12),.06);
      vec3 q=p-c; b=smin(b,ell(q,vec3(0.,.0,.10),vec3(.135,.10,.21)),.06); s=join(s,skin(b),.05); vec3 e=q; if(i==0) e.x=abs(e.x); s=put(s,eye(e,vec3(.07,.055,.20),.040)); if(i>0) s=put(s,eye(q,vec3(-.07,.055,.20),.040)); }
    float y=p.y+1.45, co=length(vec2(length(p.xz-vec2(0.,-.1))-.62,y))-.20; co=smin(co,length(vec2(length(p.xz-vec2(0.,-.1))-.46,y-.30))-.17,.04); co=smin(co,length(vec2(length(p.xz-vec2(0.,-.1))-.30,y-.56))-.15,.04); co=smin(co,cap(p,vec3(0.,-.6,-.05),vec3(0.,-1.,-.1),.2,.22),.1);
    return join(s,vec4(co,0.,.15,0.),.08);
  }
  vec4 flower(vec3 p){                           // no face at all, one eye, opening
    vec4 s=eye(p,vec3(0.,.15,.18),.46); s=put(s,skin(length(vec2(length(p.xy-vec2(0.,.15))-.45,p.z-.22))-.07)); vec2 c=p.xy-vec2(0.,.15); float r=length(c), a=atan(c.x,c.y);
    for(int i=0;i<3;i++){ float n=8.+4.*float(i), w=6.2831853/n, b=mod(a+(i==1?0.:w*.5),w)-w*.5, L=.40+.30*float(i); vec3 q=vec3(sin(b)*r,cos(b)*r,p.z-.16+.20*float(i)); q.yz=rot(.50-.30*float(i))*(q.yz-vec2(.42,0.)); 
      float pe=ell(q,vec3(0.,L*.55,0.),vec3(.15+.03*float(i),L*.62,.045)); pe=smin(pe,cap(q,vec3(0.,0.,.03),vec3(0.,L*1.05,.02),.022,.008),.03); s=join(s,vec4(pe,0.,0.,0.),.03); s=put(s,eye(q,vec3(0.,L*.85,.035),.050)); }
    for(int i=0;i<3;i++){ vec3 o=vec3(.06+.12*float(i),-.55,-.1), u=o; for(int j=1;j<=7;j++){ float t=float(j)/7.; vec3 v=o+vec3(t*(.25+.30*float(i))+.10*sin(t*7.+float(i)*2.),-1.15*t+.1*float(i),.22*sin(t*5.+float(i))); s=join(s,vec4(cap(p,u,v,.07*(1.-.8*t)+.012,.06*(1.-.8*t)+.012),0.,.7,0.),.03); u=v; } }
    return s;
  }
  vec4 mantis(vec3 p){                           // the oracle: all eyes and folded blades
    vec3 q=p-vec3(0.,.55,0.); float d=ell(q,vec3(0.,.10,.02),vec3(.46,.30,.30)); d=smin(d,cap(q,vec3(0.,.0,.10),vec3(0.,-.48,.30),.24,.07),.16); d=smin(d,cap(q,vec3(.05,-.46,.32),vec3(.10,-.62,.36),.04,.01),.04); vec4 s=skin(d);
    vec3 e=q-vec3(.44,.22,.10); e.xy=rot(.45)*e.xy; s=put(s,vec4(ell(e,vec3(0.),vec3(.23,.34,.25)),clamp(1.-length((e.xy-vec2(-.02,.0))/vec2(.23,.34)),0.,1.)*step(-.05,e.z),0.,0.)); s=put(s,eye(q,vec3(0.,.20,.29),.06)); s=put(s,eye(q,vec3(.11,.28,.25),.04));
    vec3 u=vec3(.10,.95,.12); for(int i=1;i<=8;i++){ float t=float(i)/8.; vec3 v=vec3(.10+1.05*t*t+.12*sin(t*3.),.95+1.15*sin(t*2.1),.12+.30*t); s=join(s,vec4(cap(p,u,v,.030*(1.-.6*t),.028*(1.-.6*t)),0.,.8,t*t),.03); u=v; }
    float b=cap(p,vec3(0.,.30,-.02),vec3(0.,-.15,-.12),.08,.14); b=smin(b,cap(p,vec3(0.,-.15,-.12),vec3(0.,-1.0,-.28),.16,.24),.10); b=smin(b,ell(p,vec3(0.,-1.45,-.38),vec3(.34,.55,.38)),.15); for(int i=0;i<5;i++) b=smin(b,length(vec2(length(p.xz-vec2(0.,-.36))-.33,p.y+1.15+.15*float(i)))-.03,.03);
    s=join(s,skin(b),.08); vec3 A=vec3(.16,-.28,-.05), B=vec3(.92,-.72,.22), C=vec3(.62,.18,.55), D=vec3(.26,-.36,.72); float l=cap(p,A,B,.09,.075); l=smin(l,cap(p,B,C,.10,.05),.05); l=smin(l,cap(p,C,D,.05,.010),.03); for(int i=0;i<6;i++){ vec3 g=mix(B,C,.15+.14*float(i)); l=smin(l,cap(p,g,g+vec3(-.13,-.03,.07),.026,.003),.02); }
    s=join(s,vec4(l,0.,.6,0.),.05); for(int i=0;i<2;i++){ float y=-.95-.28*float(i); s=join(s,vec4(smin(cap(p,vec3(.15,y,-.25),vec3(1.05,y+.45,-.1),.05,.035),cap(p,vec3(1.05,y+.45,-.1),vec3(1.45,-1.75,.25),.035,.008),.03),0.,.6,0.),.04); }
    return s;
  }
  vec4 king(vec3 p){                             // crowned skull, empty sockets with one far light in each
    float d=ell(p,vec3(0.,.28,-.05),vec3(.56,.62,.68)); d=smin(d,ell(p,vec3(0.,-.22,.16),vec3(.34,.46,.42)),.16); d=smin(d,cap(p,vec3(.10,.16,.60),vec3(.40,.18,.42),.06,.05),.08); d=smin(d,cap(p,vec3(.36,-.10,.44),vec3(.50,-.04,.10),.07,.04),.06);
    d=-smin(-d,ell(p,vec3(.21,-.01,.62),vec3(.145,.135,.30)),.04); d=-smin(-d,ell(p,vec3(.035,-.25,.62),vec3(.045,.09,.14)),.03); d=-smin(-d,ell(p,vec3(.30,-.36,.30),vec3(.13,.14,.16)),.06);
    for(int i=0;i<5;i++){ float x=.035+.065*float(i); d=-smin(-d,cap(p,vec3(x,-.44,.64-x*x*.9),vec3(x,-.58,.60-x*x*.9),.008,.006),.012); } d=-smin(-d,cap(p,vec3(0.,-.51,.66),vec3(.28,-.49,.50),.010,.008),.012);
    vec4 s=skin(d); s=put(s,vec4(length(p-vec3(.21,-.01,.42))-.030,0.,0.,1.));
    for(int i=0;i<6;i++){ float a=float(i)/5.*2.9, L=.75+.55*abs(cos(a*1.5)); vec3 b=vec3(sin(a)*.54,.50,-.05+cos(a)*.60); s=join(s,vec4(cap(p,b,b+vec3(sin(a)*.22,L,cos(a)*.10),.060,.005),0.,1.,0.),.04); }
    s=join(s,vec4(length(vec2(length(p.xz-vec2(0.,-.05))-.58,p.y-.50))-.055,0.,1.,0.),.03);
    float r=cap(p,vec3(0.,-.5,-.15),vec3(0.,-1.9,-.25),.10,.10); for(int i=0;i<6;i++){ float y=-.92-.16*float(i), w=.52-.035*float(i); vec3 q=p-vec3(0.,y,-.05); q.yz=rot(-.35)*q.yz; r=smin(r,max(length(vec2(length(q.xz*vec2(1.,1.45))-w,q.y))-.036,.05-abs(q.x)*step(0.,q.z)),.03); }
    r=smin(r,cap(p,vec3(0.,-.82,.18),vec3(.95,-.74,-.12),.05,.07),.05); return put(join(s,skin(r),.08),vec4(length(p-vec3(.0,-1.25,.0))-.10,0.,0.,1.));
  }
  vec4 widow(vec3 p){                            // a porcelain face carried by a spider
    vec4 s=face((p-vec3(0.,-.10,.18))/.62,0.); s.x*=.62; float b=ell(p,vec3(0.,.18,-.35),vec3(.50,.46,.46)); b=smin(b,ell(p,vec3(0.,.75,-.75),vec3(.72,.70,.48)),.16); s=join(s,skin(b),.10);
    s=put(s,eye(p,vec3(.10,.50,.06),.075)); s=put(s,eye(p,vec3(.27,.44,.02),.095)); s=put(s,eye(p,vec3(.40,.30,-.04),.060)); s=put(s,eye(p,vec3(.17,.64,-.04),.045));
    for(int i=0;i<4;i++){ float t=float(i); vec3 A=vec3(.34,.10-.06*t,-.35), B=vec3(.88+.10*t,1.35-.48*t,-.15+.08*t), C=vec3(1.50-.06*t,.62-.62*t,.15+.05*t), D=vec3(1.18-.12*t,-1.05-.22*t,.45-.12*t); float l=smin(cap(p,A,B,.085,.060),cap(p,B,C,.070,.042),.03); l=smin(l,cap(p,C,D,.048,.006),.02); s=join(s,vec4(l,0.,.75,0.),.04); }
    s=join(s,vec4(min(cap(p,vec3(.10,-.50,.45),vec3(.17,-.82,.62),.07,.05),cap(p,vec3(.17,-.82,.62),vec3(.04,-1.08,.60),.05,.004)),0.,1.,0.),.03); return s;
  }
  vec4 maw(vec3 p){                              // nothing but a throat, and something looking out of it
    vec3 q=p-vec3(0.,.10,0.); float r=length(q.xy), a=atan(q.x,q.y); float d=ell(q,vec3(0.,0.,-.25),vec3(1.12,1.20,.75)); d=-smin(-d,max(r-.74+.35*(.5-q.z)*.8,-(q.z+.75)),.10); vec4 s=skin(d);
    for(int i=0;i<4;i++){ float t=float(i), n=26.-4.*t, w=6.2831853/n, b=mod(a+w*.5*t,w)-w*.5, R=.80-.13*t, z=.34-.22*t; vec3 u=vec3(sin(b)*r,cos(b)*r,q.z); s=join(s,vec4(cap(u,vec3(0.,R+.06,z-.04),vec3(0.,R-.23,z+.16),.052-.004*t,.004),0.,1.,0.),.02); }
    s=put(s,eye(q,vec3(0.,0.,-.62),.26)); for(int i=0;i<5;i++){ float t=-.9+.62*float(i); vec3 c=vec3(sin(t+1.2)*1.02,cos(t+1.2)*1.08,.02); s=put(s,eye(q,c,.075+.02*sin(t*9.))); }
    for(int i=0;i<4;i++){ vec3 o=vec3(.12+.24*float(i),-.95+.06*float(i),-.2), u=o; for(int j=1;j<=5;j++){ float t=float(j)/5.; vec3 v=o+vec3(.35*t*float(i)*.4+.09*sin(t*6.+float(i)),-.9*t,.25*sin(t*4.+float(i)*1.7)); s=join(s,skin(cap(p,u,v,.10*(1.-.8*t)+.01,.09*(1.-.8*t)+.01)),.04); u=v; } } return s;
  }
  vec4 deep(vec3 p){                             // drowned thing with a lamp
    float d=ell(p,vec3(0.,.75,-.22),vec3(.74,.98,.72)); d=smin(d,ell(p,vec3(0.,.02,.06),vec3(.52,.42,.48)),.25); d+=.012*sin(p.y*17.)*sin(p.x*15.); d=smin(d,cap(p,vec3(.12,.24,.50),vec3(.50,.20,.30),.07,.05),.10); vec4 s=skin(d);
    s=put(s,eye(p,vec3(.30,.04,.42),.135)); s=put(s,eye(p,vec3(.16,.34,.50),.045));
    for(int i=0;i<6;i++){ float f=float(i); vec3 o=vec3(.04+.085*f,-.26+.03*f,.46-.07*f), u=o; for(int j=1;j<=8;j++){ float t=float(j)/8.; vec3 v=o+vec3(t*t*(.05+.22*f)+.09*t*sin(t*8.+f*1.9),-1.55*t+.55*t*t*f*.28,.20*sin(t*5.+f*1.3)*t); float w=(.085-.006*f)*(1.-.85*t)+.010; s=join(s,skin(cap(p,u,v,w+.008,w)),.025); u=v; } }
    vec3 u=vec3(0.,1.55,.05); for(int j=1;j<=6;j++){ float t=float(j)/6.; vec3 v=vec3(0.,1.55+.55*sin(t*2.2),.05+1.0*t); s=join(s,vec4(cap(p,u,v,.035,.028),0.,.5,0.),.02); u=v; } s=put(s,vec4(length(p-vec3(0.,1.92,1.05))-.10,0.,0.,1.)); return s;
  }
  vec4 plague(vec3 p){                           // beaked saint under a wide black brim
    float d=ell(p,vec3(0.,.22,-.06),vec3(.42,.50,.48)); d=smin(d,cap(p,vec3(0.,.10,.35),vec3(0.,-.18,.82),.20,.11),.12); d=smin(d,cap(p,vec3(0.,-.18,.82),vec3(0.,-.62,1.12),.11,.012),.06); d=-smin(-d,cap(p,vec3(.02,-.12,.92),vec3(.16,.02,.42),.010,.008),.02); vec4 s=skin(d);
    s=put(s,vec4(length(vec2(length(p.xy-vec2(.22,.20))-.125,p.z-.38))-.035,0.,1.,0.)); s=put(s,eye(p,vec3(.22,.20,.31),.115));
    float b=max(length(p.xz-vec2(0.,-.05))-1.12,abs(p.y-.60-.10*dot(p.xz,p.xz))-.022); b=smin(b,cap(p,vec3(0.,.62,-.05),vec3(0.,1.35,-.12),.42,.30),.06); s=join(s,vec4(b,0.,.35,0.),.03);
    float c=cap(p,vec3(0.,-.35,-.15),vec3(0.,-2.1,-.20),.34,.95); c+=.045*cos(atan(p.x,p.z+.15)*13.)*smoothstep(-.3,-1.,p.y); s=join(s,skin(c),.10);
    s=join(s,vec4(cap(p,vec3(.95,-1.95,.55),vec3(.95,1.15,.45),.028,.028),0.,1.,0.),.01); s=put(s,vec4(length(p-vec3(.95,1.28,.45))-.11,0.,0.,1.)); return s;
  }
  vec4 antler(vec3 p){                           // deer skull, a forest growing out of it
    float d=ell(p,vec3(0.,.05,-.05),vec3(.36,.36,.42)); d=smin(d,cap(p,vec3(0.,-.08,.20),vec3(0.,-.78,.52),.23,.11),.12); d=smin(d,cap(p,vec3(.24,.06,.22),vec3(.34,-.16,.16),.07,.05),.06); d=-smin(-d,ell(p,vec3(.235,-.06,.36),vec3(.095,.12,.18)),.03); d=-smin(-d,cap(p,vec3(.045,-.50,.60),vec3(.055,-.72,.66),.034,.028),.03);
    vec4 s=skin(d); s=put(s,vec4(length(p-vec3(.235,-.06,.28))-.036,0.,0.,1.)); vec3 u=vec3(.17,.34,-.08);
    for(int i=1;i<=7;i++){ float t=float(i)/7.; vec3 v=vec3(.17+1.12*sin(t*1.75),.34+1.55*t*t+.18*t,-.08-.35*sin(t*3.)); float w=.075*(1.-.75*t)+.008; s=join(s,vec4(cap(p,u,v,w+.012,w),0.,.55,0.),.03); vec3 e=v+vec3(i%2==0?.32:-.14,.42-.14*t,.26); s=join(s,vec4(cap(p,v,e,w*.8,.005),0.,.55,0.),.03); if(i>2&&i%2==1){ vec3 h=v+vec3(.04,-.36,.05); s=put(s,vec4(cap(p,v,h,.007,.007),0.,1.,0.)); s=put(s,eye(p,h-vec3(0.,.07,0.),.078)); } u=v; }
    float b=cap(p,vec3(0.,-.30,-.22),vec3(0.,-1.1,-.28),.20,.30); b=smin(b,ell(p,vec3(0.,-1.60,-.28),vec3(.92,.62,.46)),.22); b+=.03*sin(p.y*19.+6.*abs(sin(p.x*9.)))*smoothstep(-.6,-1.,p.y); return join(s,skin(b),.08);
  }
  float hand(vec3 p){                            // palm facing +z, fingers up
    float d=ell(p,vec3(0.,0.,0.),vec3(.17,.20,.065)); for(int i=0;i<4;i++){ float f=float(i)-1.5; vec3 a=vec3(f*.085,.14,0.), b=vec3(f*.135,.36-.025*f*f,.03); d=smin(d,cap(p,a,b,.042,.036),.03); d=smin(d,cap(p,b,b+vec3(f*.030,.20-.02*f*f,.07),.036,.016),.015); }
    d=smin(d,cap(p,vec3(-.13,-.06,.02),vec3(-.31,.12,.08),.05,.022),.04); return smin(d,cap(p,vec3(0.,-.14,0.),vec3(0.,-.62,-.05),.085,.10),.06); }
  vec4 hands(vec3 p){                            // it sees through its palms
    vec4 s=shoulders(face(p,0.),p); vec3 q=p-vec3(.25,.02,.66); q.xy=rot(-.28)*q.xy; q.yz=rot(.12)*q.yz; s=join(s,skin(hand(q)),.03); s=put(s,eye(q,vec3(0.,.0,.045),.072));
    for(int i=0;i<5;i++){ float a=.02+.62*float(i)+.31; vec3 c=vec3(sin(a)*1.18,.28+cos(a)*1.22,-.42); vec3 h=p-c; h.xy=rot(a)*h.xy; h*=1.05; float d=hand(h)/1.05; s=join(s,skin(d),.05); s=put(s,eye(h,vec3(0.,.0,.045),.070)); } return s;
  }
  vec4 moth(vec3 p){                             // wings that stare
    float d=ell(p,vec3(0.,.45,.02),vec3(.34,.34,.34)); d=smin(d,ell(p,vec3(0.,-.10,-.05),vec3(.36,.42,.34)),.12); d=smin(d,cap(p,vec3(0.,-.4,-.08),vec3(0.,-1.55,-.10),.27,.07),.12); d+=.016*sin(p.y*34.)*smoothstep(.2,-.2,p.y); d+=.010*sin(atan(p.x,p.z)*30.)*smoothstep(.3,.0,abs(p.y+.02)); vec4 s=skin(d);
    s=put(s,vec4(ell(p,vec3(.23,.50,.20),vec3(.17,.20,.17)),clamp(1.-length((p.xy-vec2(.24,.50))/vec2(.17,.20)),0.,1.),0.,0.));
    for(int k=0;k<2;k++){ vec3 q=p-(k==0?vec3(.92,.62,-.30):vec3(.80,-.72,-.36)); q.xy=rot(k==0?-.55:.65)*q.xy; float w=ell(q,vec3(0.),k==0?vec3(.88,.62,.045):vec3(.74,.52,.045)); w+=.010*sin(length(q.xy-vec2(-.7,0.))*34.); s=join(s,skin(w*.8),.04); s=put(s,eye(q,vec3(.16,.0,.02),k==0?.25:.19)); s=put(s,vec4(length(vec2(length(q.xy-vec2(.16,0.))-(k==0?.32:.25),q.z-.03))-.022,0.,1.,0.)); }
    vec3 u=vec3(.10,.74,.10); for(int i=1;i<=7;i++){ float t=float(i)/7.; vec3 v=vec3(.10+.72*t*t,.74+1.15*t,.10+.28*sin(t*3.)); s=join(s,vec4(cap(p,u,v,.022,.018),0.,.8,0.),.015); vec3 n=vec3(.22*(1.-t)+.04,-.06,.0); s=put(s,vec4(min(cap(p,v,v+n,.013,.004),cap(p,v,v-n*vec3(.8,1.,1.),.013,.004)),0.,.8,0.)); u=v; } return s;
  }
  vec4 weeper(vec3 p){                           // a scream that is slowly running down
    vec3 q=p; float m=smoothstep(.2,-1.2,p.y); q.y=p.y<.0?p.y*(1.-.38*m):p.y; float d=ell(q,vec3(0.,.35,-.08),vec3(.54,.72,.66)); d=smin(d,ell(q,vec3(0.,-.35,.10),vec3(.40,.85,.48)),.2); d=smin(d,cap(q,vec3(.08,.28,.56),vec3(.38,.08,.46),.05,.05),.10);
    d=-smin(-d,ell(q,vec3(.22,.06,.60),vec3(.12,.20,.26)),.07); d=-smin(-d,ell(q,vec3(0.,-.60,.58),vec3(.165,.36,.42)),.06); vec4 s=skin(d); s=put(s,vec4(length(p-vec3(.22,.08,.42))-.038,0.,0.,1.));
    for(int i=0;i<8;i++){ float f=float(i), x=.06+.105*f, y=-.15-.35*abs(sin(f*2.3)), z=.50-.07*f; float L=.55+.85*abs(sin(f*1.7+.6)); s=join(s,skin(cap(p,vec3(x,y,z),vec3(x*1.03,y-L,z+.02),.030,.052)),.09); s=put(s,vec4(length(p-vec3(x*1.03,y-L-.10,z+.02))-.040,0.,1.,0.)); }
    s=put(s,face((p-vec3(0.,-.86,.16))/.17,1.)*vec4(.17,1.,1.,1.)); float b=ell(p,vec3(0.,-1.75,-.15),vec3(1.15,.50,.55)); b+=.03*sin(p.x*14.)*cos(p.z*11.); return join(s,skin(b),.35);
  }
  vec4 ophanim(vec3 p){                          // wheels within wheels, all of them awake
    vec3 c=p-vec3(0.,.15,0.); vec4 s=eye(c,vec3(0.),.34); s=put(s,vec4(length(vec2(length(c.xy)-.37,c.z))-.035,0.,1.,0.));
    for(int k=0;k<4;k++){ float f=float(k), R=.66+.27*f; vec3 q=c; q.yz=rot(k%2==0?.95:-.75+.2*f)*q.yz; float r=length(q.xy), a=atan(q.x,q.y); s=put(s,vec4(max(abs(r-R)-.085,abs(q.z)-.045)-.018,0.,.55,0.)); float n=10.+4.*f, w=6.2831853/n, b=mod(a,w)-w*.5; vec3 u=vec3(sin(b)*r,cos(b)*r-R,abs(q.z)-.055); float g=length(u)-.066; s=put(s,vec4(g,clamp(1.-length(u.xy)/.066,0.,1.),0.,0.)); }
    for(int i=0;i<5;i++){ float a=.31+.62*float(i); vec3 d=vec3(sin(a),cos(a),0.); s=put(s,vec4(cap(c,d*.42,d*1.75,.030,.003),0.,1.,.5)); } return s;
  }
  vec4 split(vec3 p){                            // the face opens, the real one is inside
    vec3 q=p; q.x-=.52+.20*(p.y+.3); q.xz=rot(-.62)*q.xz; float h=max(face(vec3(abs(q.x),q.yz),1.).x,-q.x); vec4 o=face(q,1.); o.x=max(o.x,-q.x-.01); float shell=-(face(q*1.12,0.).x/1.12); o.x=max(o.x,shell-.02); vec4 s=o;
    vec4 f=face((p-vec3(0.,-.08,-.18))/.66,1.); f.x*=.66; f.w=max(f.w,.0); s=put(s,f); for(int i=0;i<7;i++){ float y=.80-.24*float(i); s=put(s,vec4(cap(p,vec3(.40+.20*(y+.3),y,.36-.2*abs(y)),vec3(.02,y-.07,.46-.2*abs(y)),.030,.004),0.,1.,0.)); }
    s=put(s,vec4(length(p-vec3(0.,.30,.36))-.05,0.,0.,1.)); return shoulders(s,p);
  }
  vec4 hive(vec3 p){                             // a queen whose skull is full
    vec4 s=face(p,0.); float d=s.x; for(int i=0;i<4;i++) for(int j=0;j<4;j++){ float a=-.1+.50*float(j)+.25*float(i%2), y=.30+.17*float(i), R=.66*sqrt(max(1.-pow((y-.30)/.74,2.),.02)); vec3 c=vec3(sin(a)*R*.92,y,-.10+cos(a)*R*1.10); float o=.088-.007*float(i); d=-smin(-d,length(p-c)-o,.02); s.x=d; s=put(s,eye(p,c-normalize(c-vec3(0.,.3,-.1))*.065,o*.62)); s=put(s,vec4(abs(length(p-c)-o)-.006+step(.02,abs(d))*1.,0.,1.,0.)); d=min(d,s.x); }
    for(int i=0;i<5;i++){ float y=-.95-.21*float(i), w=.20+.11*float(i); s=join(s,skin(ell(p,vec3(0.,y,-.12),vec3(w+.12,.15,w))),.05); } for(int i=0;i<3;i++){ float t=float(i); vec3 q=p-vec3(.72,-.55-.35*t,-.42); q.xy=rot(-.75+.55*t)*q.xy; s=join(s,vec4(ell(q,vec3(.30,0.,0.),vec3(.72-.1*t,.15,.022)),0.,.5,0.),.02); } return s;
  }
  vec4 grin(vec3 p){                             // the one that knows the joke
    float d=ell(p,vec3(0.,.12,-.05),vec3(.60,.66,.62)); d=smin(d,ell(p,vec3(0.,-.60,.36),vec3(.12,.20,.13)),.22); d=smin(d,cap(p,vec3(0.,.16,.52),vec3(0.,-.10,.90),.05,.030),.09); d=smin(d,ell(p,vec3(.34,-.06,.42),vec3(.15,.12,.12)),.10); d=smin(d,cap(p,vec3(.10,.34,.54),vec3(.42,.48,.36),.045,.03),.07);
    vec2 g=p.xy-vec2(0.,.28); float m=max(abs(length(g)-.60)-.085,g.y+.22+.0*g.x); d=-smin(-d,max(m,abs(p.z-.45)-.32),.025); vec4 s=skin(d); s=put(s,eye(p,vec3(.22,.14,.47),.095));
    for(int i=0;i<8;i++){ float a=.055+.135*float(i); vec3 c=vec3(sin(a)*.60,.28-cos(a)*.60,.555-.34*sin(a)*sin(a)); s=put(s,vec4(ell(p,c,vec3(.036,.076,.030)),0.,1.,0.)); }
    vec3 u=vec3(.22,.66,-.05); for(int i=1;i<=9;i++){ float t=float(i)/9.; vec3 v=vec3(.22+1.05*t,.66+1.05*sin(t*2.75),-.05+.16*sin(t*4.)); float w=.25*(1.-t)+.035; s=join(s,skin(cap(p,u,v,w+.02,w)),.04); u=v; } s=put(s,vec4(length(p-u-vec3(0.,-.08,0.))-.085,0.,.2,1.)); vec3 c=vec3(0.,.70,-.05); u=c; for(int i=1;i<=5;i++){ float t=float(i)/5.; vec3 v=c+vec3(0.,1.20*t,-.35*t*t); float w=.24*(1.-t)+.03; s=join(s,skin(cap(p,u,v,w+.04,w)),.04); u=v; } s=put(s,vec4(length(p-u)-.08,0.,.2,1.));
    float w=6.2831853/18., a=atan(p.x,p.z+.1), r=length(p.xz-vec2(0.,-.1)); float col=abs(p.y+.98+.13*cos(a*9.)*smoothstep(.2,1.,r))-.030; col=max(col,r-1.02); s=join(s,skin(col*.6),.05); return s;
  }
  vec4 roots(vec3 p){                            // an old tree that was never a tree
    vec4 s=face((p-vec3(0.,-.10,.16))/.60,1.); s.x*=.60; float t0=cap(p,vec3(0.,-1.1,-.12),vec3(0.,.75,-.16),.52,.34); t0+=.035*sin(atan(p.x,p.z+.1)*11.+2.5*sin(p.y*3.)); s=join(s,skin(t0),.12);
    for(int i=0;i<5;i++){ float f=float(i); vec3 o=vec3(.06+.06*f,.62-.05*f,-.16), u=o; for(int j=1;j<=6;j++){ float t=float(j)/6.; vec3 v=o+vec3(t*(.18+.34*f)+.10*sin(t*9.+f*2.),1.50*t*(1.-.16*f),.28*sin(t*4.+f*2.4)); float w=.13*(1.-.88*t)+.004; s=join(s,skin(cap(p,u,v,w+.012,w)),.04); if(j==4) s=join(s,skin(cap(p,v,v+vec3(.26,.22,.12),w*.8,.006)),.03); u=v; } if(i%2==0) s=put(s,vec4(length(p-u)-.048,0.,0.,1.)); }
    for(int i=0;i<5;i++){ float f=float(i); vec3 o=vec3(.08+.09*f,-.95,.06-.06*f), u=o; for(int j=1;j<=6;j++){ float t=float(j)/6.; vec3 v=o+vec3(t*(.15+.30*f)+.09*sin(t*7.+f*3.),-.95*t+.18*t*t*f*.6,.45*t*cos(f*1.9)); float w=.14*(1.-.8*t)+.01; s=join(s,skin(cap(p,u,v,w+.015,w)),.05); u=v; } } s=put(s,eye(p,vec3(.36,.52,.14),.075)); return put(s,eye(p,vec3(.26,-.86,.34),.085));
  }
  vec4 centipede(vec3 p){                        // a hood with only eyes in it, worn by something long
    float h=ell(p,vec3(0.,-.05,-.05),vec3(.62,.80,.62)); h=-smin(-h,ell(p,vec3(0.,-.10,.50),vec3(.40,.56,.66)),.08); h=smin(h,cap(p,vec3(0.,-.6,-.1),vec3(0.,-1.9,-.15),.45,.95),.2); h+=.030*cos(atan(p.x,p.z+.1)*15.)*smoothstep(-.6,-1.1,p.y); vec4 s=skin(h);
    for(int i=0;i<4;i++){ float f=float(i); s=put(s,eye(p,vec3(.09+.055*f*mod(f,2.),.22-.17*f,.16),.052)); } vec3 u=vec3(0.,-1.3,-.75);
    for(int i=1;i<=15;i++){ float t=float(i)/15.; vec3 v=vec3(0.,-1.3+3.35*sin(t*1.75),-.75-.30*sin(t*3.14)+1.45*smoothstep(.62,1.,t)); float w=.24-.10*t; s=join(s,vec4(min(cap(p,u,v,w,w*.8),length(p-v)-w*1.12),0.,.35,0.),.02); vec3 a=v+vec3(w*.9,0.,0.), b=a+vec3(.42-.15*t,.12,.16), c=b+vec3(.10,-.34,.24); s=put(s,vec4(min(cap(p,a,b,.036,.028),cap(p,b,c,.028,.004)),0.,1.,0.)); u=v; }
    s=put(s,eye(p,u+vec3(.10,.02,.11),.062)); return put(s,vec4(cap(p,u+vec3(.06,-.06,.12),u+vec3(.03,-.34,.26),.034,.004),0.,1.,0.));
  }
  vec4 faceless(vec3 p){                         // robe, six arms, a light where the face should be
    float h=ell(p,vec3(0.,.35,-.10),vec3(.46,.66,.50)); h=-smin(-h,ell(p,vec3(0.,.26,.36),vec3(.29,.46,.46)),.05); h=smin(h,cap(p,vec3(0.,-.2,-.15),vec3(0.,-2.1,-.22),.30,.82),.16); h+=.028*cos(atan(p.x,p.z+.2)*17.+2.*sin(p.y*3.))*smoothstep(-.1,-.7,p.y); vec4 s=skin(h); s=put(s,vec4(ell(p,vec3(0.,.28,-.06),vec3(.17,.30,.10)),0.,0.,.9));
    for(int i=0;i<3;i++){ float f=float(i); vec3 A=vec3(.28,-.32-.18*f,-.12), B=vec3(.98,-.02-.55*f,-.02), C=vec3(1.18-.10*f,.95-.85*f,.25+.16*f); float l=smin(cap(p,A,B,.075,.048),cap(p,B,C,.048,.036),.03); vec3 q=p-C-vec3(0.,.16,.02); q*=1.55; l=smin(l,max(hand(q)/1.55,-(q.y+.22)),.03); s=join(s,skin(l),.05); s=put(s,eye(q,vec3(0.,0.,.045),.075)); } return s;
  }
  vec4 blacksun(vec3 p){                         // a lid the size of a world, not quite shut
    vec3 c=p-vec3(0.,.15,0.); float r=length(c.xy), a=atan(c.x,c.y); vec4 s=eye(c,vec3(0.,0.,0.),.62); s.y*=.9; float lid=length(c)-.70; lid=max(lid,-(abs(c.y+.10-.22*c.x*c.x)-.17+.18*c.x*c.x*step(0.,c.z))); lid=max(lid,-(length(c)-.63)); s=put(s,skin(lid));
    for(int i=0;i<2;i++){ float n=i==0?14.:22., w=6.2831853/n, b=mod(a+(i==0?w*.5:0.),w)-w*.5; vec3 q=vec3(sin(b)*r,cos(b)*r,c.z+.12*float(i)); float L=(i==0?1.62:1.15)+.22*cos(a*3.); s=join(s,vec4(cap(q,vec3(0.,.66,0.),vec3(.05*sin(a*2.),L,.06),.085-.03*float(i),.004),0.,.75,0.),.03); }
    for(int i=0;i<3;i++){ float b=.55+1.02*float(i); vec3 q=p-vec3(sin(b)*1.28,.15+cos(b)*1.36,.28); vec4 k=king((q+vec3(0.,0.,0.))/.20); k.x=max(k.x,-(q.y/.20)-.70)*.20; k.x=max(k.x,q.y-.11); s=put(s,k); } return s;
  }
`;
// Everything up to the first being is shared; each being is then compiled on its own.
const start = SCULPT.indexOf('  vec4 sleeper(vec3 p)'), SHARED = SCULPT.slice(0, start), REST = SCULPT.slice(start);
const part = name => { const a = REST.search(new RegExp(`\\n? {2}vec4 ${name}\\(vec3 p\\)`)), b = REST.slice(a+3).search(/\n {2}(vec4|float) \w+\(vec3 p\)\{/); return REST.slice(a, b < 0 ? undefined : a+3+b); };
const HAND = REST.slice(REST.indexOf('  float hand(vec3 p)'), REST.indexOf('  vec4 hands(vec3 p)'));
const needs = { hands: HAND, faceless: HAND, blacksun: part('king') };

// name, shader, skin, tone
export const BEINGS = [
  ['Sleeper', 'sleeper', 0, .10], ['Hollow King', 'king', 7, .02], ['Serpent Mother', 'serpent', 5, .42],
  ['Listener', 'listener', 6, .55], ['Widow', 'widow', 7, .75], ['Many-Faced', 'many', 7, .95],
  ['The Maw', 'maw', 4, 1.20], ['Plague Saint', 'plague', 3, .30], ['Ram of Light', 'ram', 5, .15],
  ['Drowned Lamp', 'deep', 6, .48], ['Ophanim', 'ophanim', 1, .60], ['Tower of Faces', 'tower', 0, 1.10],
  ['Moth Prophet', 'moth', 5, .70], ['Antler Priest', 'antler', 7, .12], ['Weeping Stone', 'weeper', 0, .80],
  ['Flower Eye', 'flower', 2, .08], ['The Grin', 'grin', 2, .62], ['Hive Queen', 'hive', 4, .10],
  ['The Hands', 'hands', 0, .35], ['Mantis Oracle', 'mantis', 5, .33], ['Split Face', 'split', 4, 1.30],
  ['Root Mother', 'roots', 7, .28], ['Centipede Monk', 'centipede', 3, .50], ['The Faceless', 'faceless', 1, .78], ['Black Sun', 'blacksun', 7, .04]
].map(([name, shader, skin, tone], i) => ({ name, shader, skin, tone, shape: [0,2,5,1,3,4][i%6], wall: [7,4,1,0,5,7,3,4,0,6][i%10] }));   // shape and wall: what its room turns into

// What cast.js needs to sculpt one of these.
const v = a => `vec3(${a.map(x => x.toFixed(4)).join(',')})`;
const sculpt = (head, call, uniforms) => new THREE.ShaderMaterial({ depthTest: false, uniforms: { uZ: { value: 0 }, uLo: { value: new THREE.Vector3(...LO) }, uHi: { value: new THREE.Vector3(...HI) }, ...uniforms }, vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
  fragmentShader: `uniform float uZ; uniform vec3 uLo, uHi; varying vec2 vUv; ${SHARED} ${head} void main(){ gl_FragColor=${call}(mix(uLo,uHi,vec3(vUv,uZ))); }` });
export const byHand = name => sculpt((needs[name] ?? '')+part(name), name), byParts = G => sculpt(SCULPTOR, 'entity', { G, uHeadT: { value: null }, uBustT: { value: null }, uBall: { value: new THREE.Vector4() } });
// The head once more, much finer: half as wide a step as the body. In the head's own space; it lies 5 by 5 in one block.
export const FINE = small ? [40, 118, 98] : [60, 176, 148], FLO = [0, -1.25, -.80], FSIZE = [.75, 2.2, 1.85];

export const READ = ACTS + `
  uniform highp sampler3D uBeings, uFine; uniform vec4 uFineAt[${SLOTS}];      // uFineAt: height and depth of its head, its scale, and the size of its eyeball (0: it has no fine head)
  const vec3 LO=${v3(LO)}, HI=${v3(HI)}, BLO=${v3(BLO)}, BHI=${v3(BHI)};
  vec4 readBeing(float n, vec3 p){ int who = int(n)/200; vec3 p0 = p; p.x=sqrt(p.x*p.x+.0009); vec3 q=(p-LO)/(HI-LO); vec3 c=clamp(q,vec3(.5/${SIZE[0]}.,.5/${SIZE[1]}.,.5/${SIZE[2]}.),vec3(1.)-vec3(.5/${SIZE[0]}.,.5/${SIZE[1]}.,.5/${SIZE[2]}.));
    vec4 s=texture(uBeings,vec3((c.x+floor(float(who)/${DEEP}.))*.5,c.y,(float(who%${DEEP})+c.z)/${DEEP}.)); s.x+=length((q-c)*(HI-LO)*vec3(step(.5,q.x),1.,1.));
    vec4 F=uFineAt[who]; if(F.w>0.&&s.x<.09&&s.x>-.12) { vec3 a=(vec3(sqrt(p0.x*p0.x+.00003),p0.y-F.x,p0.z-F.y)/F.z-${v3(FLO)})/${v3(FSIZE)}; float w=min(min((1.-a.x)*12.,min(a.y,1.-a.y)*30.),min(a.z,1.-a.z)*25.); if(w>0.) { const vec3 H=vec3(.5/${FINE[0]}.,.5/${FINE[1]}.,.5/${FINE[2]}.); a=clamp(a,H,1.-H); vec2 f=texture(uFine,vec3((a.xy+vec2(float(who%5),float(who/5)))/5.,a.z)).rg; s.xy=mix(s.xy,f,min(w,1.)); } } return s; }`;
function v3(a) { return `vec3(${a.map(x => x.toFixed(4)).join(',')})`; }

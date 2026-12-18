import { PLAY } from './acts.js'; import { HIDES } from './hides.js'; import { BEND } from './limbs.js'; import { dirs, side1, side2 } from './hyper.js';
export const common = `
  uniform mat4 uView; uniform vec4 uEye, uEyeIn; uniform vec3 uFwd; uniform mat4 uBack; uniform vec4 uBend; uniform float uLag, uWind; uniform highp sampler2D uRooms; uniform vec3 uUp;
  uniform int uMask, uHost; uniform ivec3 uCode; uniform vec3 uGlow; uniform vec4 uShade; vec3 warm(vec3 c, float k){ return c*mix(uShade.rgb,vec3(1.),smoothstep(.25,1.15,k))*uShade.a; }     /* how a face room's solids go dark: a fire goes to red, not to brown */      // uGlow: the colour of the light along the edges in a face room, its own for every picture
 
  uniform float uNow, uSight, uC, uSharp, uPat, uRelief, uBulge, uDoor, uShow, uOdd, uPulse, uBeat, uHeat[12];
  uniform vec4 uKin[25], uDen[25]; uniform float uLap, uSwell, uTrip, uMight, uAge, uPush;
#ifdef WALLCAP
  #define PUSH9 min(uPush,1.)
  #define MIGHT9 (uAge*min(uPush,1.))
#else
  #define PUSH9 uPush
  #define MIGHT9 uMight
#endif
 uniform float uSpin, uMorphUp, uMorphDown, uWay, uCrowd;      // clocks for the beings' ways (main.js), run up on the CPU so a change of strength never makes them race      // uTrip: how far into the trip you are, 0 when you arrive, 1 after ten minutes
  // A part is numbered 0..199 and decides how the room and the skin look; who plays it (the sculpture, 200 times its slot) is added in stand().
  float skinOf(int a){ a %= 200; return mod(uKin[a%25].x+float(a/25)*3.,8.); } float toneOf(int a){ a %= 200; return uKin[a%25].y+fract(float(a/25)*.618); }
  float shapeOf(int a){ return uDen[a%25].x; } float wallOf(int a){ return mod(uDen[a%25].y+float(a/25)*5.,8.); }
  float uTime = 0.;       // the time HERE. Every room keeps its own clock, and what you see of it is as old as it is far: walk towards a thing and it hurries, walk away and it slows, even runs back
  // How strong every effect is: .35 when you arrive, ten times that after ten minutes (owner, 2026-12-14: "from 0-10mins all the effect strengths should multiply by 10"), times the strength slider.
  float grown(){ return MIGHT9; }
  // Time eases off below m; the slider does not: uPush is 1 at 100%, 2.5 at 300%, 0 at 0%. They were one number until the owner found that "effect strength set at 300% doesnt effect all the effects": at ten minutes everything stood against its ceiling and the slider moved it by 3 to 30% (2026-12-14). What would tear, turn black or strobe has its limit at its own place, never in here
  float most(float m){ return m*(1.-exp(-uAge/m))*PUSH9; }
  float fair(float m){ return m*(1.-exp(-uAge/m))*min(PUSH9,1.+.4*(PUSH9-1.)); }      // a gentler share of the slider, 1.6 at 300%: where more would break a face or turn a pattern to grain
  // how far the slider stands past 100%, 0 to 1.5: for what is a share or a chance and already full
  float extra(){ return max(PUSH9-1.,0.); }
  float tick(float clock, float d){ return uNow+clock-1.15*min(d,4.5)*uOdd*fair(2.2); }
  float eddy(vec3 p){ return uOdd*fair(2.5)*(1.5*sin(dot(p,vec3(3.1,-2.3,1.7))+uNow*.19)+1.1*sin(dot(p,vec3(-1.9,2.7,3.3))-uNow*.27)); }     // and inside one room some corners are quick and some slow
  const vec3 HAZE = vec3(.030,.006,.026);
  #define PI 3.14159265
  /* bent light: a turn about uBend.xyz through the eye that grows with true distance, and levels off where walls are made of large triangles: slabs() in look.mjs */
  float away4(vec4 v){ return min(atanh(min(length(v.xyz)/max(v.w,1e-5),.9999)),4.5); }
  mat3 swirl(float d){ float t = uBend.w*d*d/(1.+.6*d*d), c = cos(t), s = sin(t), k = 1.-c; vec3 a = uBend.xyz; return mat3(c+a.x*a.x*k,a.x*a.y*k+a.z*s,a.x*a.z*k-a.y*s, a.x*a.y*k-a.z*s,c+a.y*a.y*k,a.y*a.z*k+a.x*s, a.x*a.z*k+a.y*s,a.y*a.z*k-a.x*s,c+a.z*a.z*k); }
  vec4 curve(vec4 v){ if (uBend.w==0.) return v; v.xyz = swirl(away4(v))*v.xyz; return v; }
  mat3 tumble(float t){ float a = t*.13-uWind*.6, b = t*.09+.4*sin(t*.11), ca = cos(a), sa = sin(a), cb = cos(b), sb = sin(b); return mat3(ca,sa,0.,-sa,ca,0.,0.,0.,1.)*mat3(1.,0.,0.,0.,cb,sb,0.,-sb,cb); }   /* the shape of a room slowly turns over */
`;
const rooms = `
  const vec3 AXIS = vec3(${dirs[0].map(x => x.toFixed(8)).join(',')}), AX1 = vec3(${side1.map(x => x.toFixed(8)).join(',')}), AX2 = vec3(${side2.map(x => x.toFixed(8)).join(',')});
  int par(int m){ m^=m>>8; m^=m>>4; m^=m>>2; m^=m>>1; return m&1; }
  int code(int m){ return par(m&uCode.x)+2*par(m&uCode.y)+4*par(m&uCode.z); }
  float mood(int m){ return float(par(m&0x2D3)+2*par(m&0x96C)); }
  int step4(int h){ return (h&1)+((h>>1)&1)+((h>>2)&1)+((h>>3)&1); }      // 0..4 with odds 1 4 6 4 1
  float bell(float t, float n){ return (sin(t+n*1.7)+sin(t*1.618+n*2.9+1.)+sin(t*.731+n*4.3+2.)+sin(t*2.236+n*5.1+4.))*.25; }      // -1..1, mostly near 0, the ends rare
  const float PACE[5] = float[5](.4,.7,1.,1.5,2.2); float dev = 0., roomClock = 0.;      // dev: how far this room has run ahead of, or behind, its kind
#ifndef GATE9
#define GATE9 40u
#endif
#ifndef TIDE9
#define TIDE9 .45
#endif
#ifndef RAIN9
#define RAIN9 .12
#endif
  uniform float uHome9, uOld9, uOldK9; float gGate9 = 1.;
  float gate9(int m){ float base = ((uint(m)*2654435761u)>>16u)%GATE9 == 0u ? 1. : 0.; return m==int(uHome9+.5) ? 1. : m==int(uOld9+.5) ? max(uOldK9,base) : base; }      /* owner, 2026-12-15: "u didnt make them rare enough - needs to be 1/1000": only one room in GATE9 can be a face by itself, besides the room you stand in (it turns into one around you) and, fading, the one you just left. The same sum in main.js (gateOf) */
  vec4 who4(int m, float lap){ gGate9 = gate9(m); float beat = uBeat*PACE[step4(m*7+(m>>4)*5+(m>>8)*3)]+float((m*37+(m>>3)*11)%200)+uLap+dev+lap, b = floor(beat); return vec4(mod(b,200.), mod(b+1.,200.), smoothstep(.36,.98,fract(beat)), fract(beat)); }      // every kind of room changes at its own pace
  vec3 who(int m){ return who4(m,0.).xyz; }   // each room belongs to one creature: now, next, how far along
  float apart(vec3 e, vec3 p){ return acosh(max((1.-dot(e,p))/sqrt(max((1.-dot(e,e))*(1.-dot(p,p)),1e-7)),1.)); }   // true distance between two places in one room's coordinates
  // Distance from the middle to the surface of a solid whose corners are at 1: sphere, tetrahedron, cube, octahedron, dodecahedron, icosahedron
  float solid(float k, vec3 u){ vec3 a = abs(u); const float g = 1.618034; if (k<.5) return .78;
    if (k<1.5) return mix(.33333*1.7320508/max(max(u.x+u.y+u.z,-u.x-u.y+u.z),max(-u.x+u.y-u.z,u.x-u.y-u.z)),.72,.30); if (k<2.5) return .57735/max(a.x,max(a.y,a.z)); if (k<3.5) return 1./(a.x+a.y+a.z);
    if (k<4.5) return .79465*1.902113/max(a.y+g*a.z,max(a.x+g*a.y,a.z+g*a.x)); return .79465*1.7320508/max(a.x+a.y+a.z,max(a.x/g+g*a.z,max(g*a.x+a.y/g,g*a.y+a.z/g))); }
  mat4 fetch(int n){ int i=n*4; ivec2 b=ivec2(i%1024,i/1024);
    return transpose(mat4(texelFetch(uRooms,b,0),texelFetch(uRooms,b+ivec2(1,0),0),texelFetch(uRooms,b+ivec2(2,0),0),texelFetch(uRooms,b+ivec2(3,0),0))); }
  vec4 back(mat4 G, vec4 v){ v.w=-v.w; v = transpose(G)*v; v.w=-v.w; return v; }   // inverse of a room's placement
  // Rooms can be any shape. How far the wall is from the middle, in direction u, for creature number a's room: .4 (close) to past .8 (the far corners)
  // How far a thing strays from the ordinary: odds on a bell, so most hardly do and the wildest are rare. stray: 0..1, lean: -1..1
  float lean(float a, float k){ vec4 h = fract(sin(vec4(a,a+311.,a+622.,a+933.)*12.9898+k*78.233)*43758.5453); return dot(h,vec4(.5))-1.; }
  float stray(int a, float k){ return min(abs(lean(float(a),k))*.86*MIGHT9,1.); }      // the bell opens wider the longer you stay
  float limb = 0.;      // set by hall: 1 on the parts that stand out of the wall (arches, columns, crystals), 0 on the wall itself
  float hall(int a, vec3 u, float t){ int k = (a*7+(a/25)*3)%15; float z = u.z, az = abs(z), th = atan(u.y,u.x+1e-6), ro = length(u.xy), n = 3.+float((a*5+a/7)%4), lat = asin(clamp(z,-1.,1.)); vec3 b = abs(u);
    if (k==0) { float r = 1./length(vec3(u.xy/.47,z/.95)), y = r*z; limb = smoothstep(.35,.75,cos(y*21.-t*.2))*smoothstep(.97,.75,az); return r*(1.-.22*limb); }              // a long hall of arches
    if (k==1) { limb = smoothstep(.2,.8,.5+.5*cos(th*(n+4.)+t*.1))*smoothstep(.35,.6,ro); return 1./length(vec3(u.xy/.95,z/.37))*(1.-.20*limb); }                          // a great flat disc, pleated
    if (k==2) { float r = min(.50/max(b.x,.01),min(.56/max(b.y,.01),.82/max(az,.01))); vec3 g = abs(fract(u*r*3.2+.5)-.5); float mm = max(b.x/.50,max(b.y/.56,az/.82)); vec3 on = vec3(b.x/.50<mm-1e-4,b.y/.56<mm-1e-4,az/.82<mm-1e-4); limb = 1.-smoothstep(.09,.15,min(on.x>.5?g.x:1.,min(on.y>.5?g.y:1.,on.z>.5?g.z:1.))); return r*(1.-.15*limb); }      // a tall box of beams
    if (k==3) { vec4 f = vec4(u.x+u.y+u.z,-u.x-u.y+u.z,-u.x+u.y-u.z,u.x-u.y-u.z); float m1 = max(max(f.x,f.y),max(f.z,f.w)), m2 = -9.; for (int i=0;i<4;i++) if (f[i]<m1) m2 = max(m2,f[i]); limb = 1.-smoothstep(.06,.16,m1-m2); return .60/m1*(1.-.12*limb); }      // a four-cornered tent on poles
    if (k==4) { float c = max(b.x,max(b.y,b.z)); limb = smoothstep(.78,.83,c)*(1.-smoothstep(.86,.91,c)); return .42+.44*smoothstep(.86,.92,c)-.05*limb; }                       // six deep shafts with collars
    if (k==5) { float w = fract((th+lat*2.6)/(2.*PI)*2.+t*.02); limb = smoothstep(.80,.88,w)+1.-smoothstep(.0,.10,w); return .37+.42*w*(1.-smoothstep(.90,1.,w)); }            // a nautilus
    if (k==6) { limb = smoothstep(.35,.70,cos(th*(n+3.)+t*.08))*(1.-smoothstep(.66,.76,az)); return .70-.28*limb; }                                                          // a ring of columns
    if (k==7) { limb = smoothstep(.2,.7,cos(lat*16.-t*.4)); return (.37+.50*smoothstep(.10,.75,az))*(1.-.15*limb); }                                                           // an hourglass
    if (k==8) { float r = .98/(b.x+b.y+b.z), f = r*8., e = fract(f); limb = smoothstep(.30,.5,e)*(1.-smoothstep(.85,1.,e)); return (floor(f)+smoothstep(.30,.60,e))/8.; }      // a stepped pit
    if (k==9) { float c = sqrt(abs(sin(u.x*5.+t*.1)*sin(u.y*5.+1.)*sin(z*5.-t*.08))); limb = 1.-smoothstep(.16,.34,c); return .40+.48*c; }                                       // a cave of bubbles
    if (k==10) { limb = smoothstep(.3,.8,cos(lat*9.+th*2.+t*.3)); return .58+.28*u.x-.22*u.y*u.y-.09*limb; }                                                                   // a bean, bent round you
    if (k==11) { float w = abs(mod(th+t*.03,2.*PI/5.)-PI/5.), q = .36/max(cos(w-PI/5.*1.9),.30)/max(ro,.2), top = .74/max(az,.01); limb = q<top ? 1.-smoothstep(.04,.12,w) : 0.; return min(q,top); }      // a star-shaped tower
    if (k==12) { float c = .5+.5*cos(th*3.+t*.05); limb = 1.-smoothstep(.06,.22,c*ro); return .40+.44*pow(c,1.5)*ro*ro; }                                                       // three halls that meet
    if (k==13) { limb = smoothstep(.0,.4,sin(u.y*12.-t*.5)); return 1./length(vec3(u.x/.54,u.y/.88,z/.54))*(1.-.22*limb); }                                                    // a ringed throat
    float d = abs(cos(u.x*8.+t*.1)*cos(u.y*8.-t*.07)*cos(z*8.+1.)); limb = smoothstep(.30,.55,d); return .72-.36*pow(d,1.4); }                                                  // a geode: crystals growing in at you
  // Doorways too. How far the opening reaches in direction th. Both rooms of a doorway work it out alike, so they always meet.
  float outline(int k, float th){ float c = cos(th), s1 = sin(th); if (k==0) return .85; if (k==1) return .62/cos(mod(th,2.0943951)-1.0471976);                              // round, three-sided
    if (k==2) return 1./sqrt(c*c/.16+s1*s1/1.7); if (k==3) return .78+.42*pow(.5+.5*cos(th*5.),3.)-.18; if (k==4) return .80+.22*cos(th*6.);                               // a slit, a star, a flower
    if (k==5) return .74/max(abs(c),abs(s1)); if (k==6) return s1>0. ? .62+.1*s1 : .62+.62*pow(-s1,6.); return 1./sqrt(c*c/1.6+s1*s1/.14)*(1.+.12*cos(th*2.)); }          // square, keyhole, a mouth
  float gate(int place, int f, float th){ int id = min(place,place^(1<<f)), h = (id*29+(id>>5)*17+f*13)&255; float b = uNow*(.03+.0002*float(h))+float(h)*.37, w = smoothstep(.55,1.,fract(b)); int k = int(mod(floor(b),8.));
    th += float(h)+uNow*.07*(float(h&1)*2.-1.); float odd = stray(id,3.); return mix(1.,mix(outline(k,th),outline((k+1)%8,th),w),odd)*.88*exp2(.7*most(1.5)*lean(float(id),4.))*(1.+.06*odd*sin(uNow*.6+th*3.+float(h))); }      // an ordinary doorway is round
  // No room has twelve doors. Each one slowly heals over and later opens again, at its own times, by bell odds: mostly a little drawn in, seldom sealed. The longer you stay the wider that bell.
  float ajar(int place, int f){ int id = min(place,place^(1<<f)), h = (id*53+(id>>4)*31+f*41)&255; return 1.-smoothstep(-.30,.75,grown()*bell(uNow*(.035+.0001*float(h)),float(h)*2.39)); }
  // Some rooms ARE the creature. You stand inside it, and the wall across from you is its face, upright, always turned to you.
  uniform float uFall, uAlive; uniform vec3 uFaceTo, uDirs[12]; uniform float uAside, uParted; uniform vec3 uFaceUp; uniform vec3 uSideTo, uSideAim, uSideUp, uPastTo, uPastAim, uPastUp;      // uFall 1: the trial where you fall through the faces
  #ifdef NOFACE      /* for walls with no face on them just now: see lighter() in main.js */
  float visaged(int a){ return 0.; }
  #else
  float visaged(int a){ int p = a>>1, h = (p*6+p/25+15)%25; float t = .08+.02*float(p%16); return h<1 ? max(smoothstep(t,t+.12,uTrip)*gGate9,uFall) : uFall; }      // which rooms are faces never hangs on the effect strength: a face room is a place, not an effect
  #endif
#ifndef ROOMIS
#define ROOMIS 1.
#endif
  float walled(float l){ return max(smoothstep(.010,.026,l)*(ROOMIS>.5 ? 1. : 1.-smoothstep(.665,.69,l)),uFall); }      /* owner, 2026-12-15: "its like the face room is just overlayed in a regular room, when it should be the room itself": the cables end where you step through the wall; from next door that wall is the woven wall (woven9 in chamberFragment), so nothing of the face room hangs into the room next door */      /* owner, 2026-12-15: "the wall cables need to act like the wall and are attached to the back wall - so you never see another room till you cross the furthest back wall barrier": cables, wall parts and the backing stay whole until you are past the backing (.664), never melting away from .55 as met() does */
  float met(float l){ return max(smoothstep(.010,.026,l)*(ROOMIS>.5 ? 1. : 1.-smoothstep(.55,.665,l)),uFall); }      /* owner, 2026-12-15: "the face room is not a room right now its still an overlay - it needs to be the actual room itself": a face room is all there wherever you stand, as in the falling rooms; it used to be drawn only from inside */
       /* and it grows out of the wall as you come in: from next door its parts are not drawn, so its doorway was a black hole (2026-12-14) */      // and the faces only come later, one kind after another
  // A face room belongs to its giant alone: nobody floats in it (owner, 2026-12-14: "just make sure no floating heads are allowed in the face rooms"). The one who was there shrinks away before the face shows, and another grows once it has gone. The same sum in seed() in main.js
  float alone(vec3 W){ return 1.-smoothstep(0.,.45,mix(visaged(int(W.x)),visaged(int(W.y)),W.z)); }
  // With several giants in a room one may hang right behind your back, and a step backwards put you inside its head. So as you come near it, it draws back into the wall and its part of the wall opens round you; out in the middle they are all there. 1: there, 0: gone. to: where it hangs, u: the place on the wall
  float atBack(vec3 to, vec3 eye, vec3 u){ float r = length(eye); if (uFall<1e9) return 1.;      /* owner, 2026-12-15: "the wall cables need to act like the wall and are attached to the back wall": they no longer part in a ring as you come near; the rest below is kept only for the record */ if (uFall>.5||r<.10||dot(to,eye)<.75*r) return 1.; float A = .30*smoothstep(.50,.62,r)-.06,      /* owner, 2026-12-14: the back wall opposite the face was so thin you could see through it: the cables only part in a small ring where you actually touch the wall, never a wide cone from the middle of the room */ a = acos(clamp(dot(u,eye)/r,-1.,1.)); return smoothstep(A-.05,A+.05,a); }
  float nearBack(vec3 to, vec3 eye){ float r = length(eye); return uFall>.5||dot(to,eye)<.75*r ? 1. : 1.-smoothstep(.07,.17,r); }
  uniform vec4 uHold9; uniform vec3 uHoldUp9;      /* the face held still while you fly at it (owner, 2026-12-18: "Yes, hold it still", so you can go in through its mouth): xyz the way it hung, w how far it is held. Only in the room you are in; the same in acrossYou() in main.js */
  uniform vec3 uUp9;      /* the up the beings and the giant stand to, seen from you: turned only by the turns you make yourself (I, K, J, L, Q, E, the mouse), so you can look round a full circle and hang upside down (owner, 2026-12-15: "you should be able to be upside down", then with a recording: "if you hold i or k its always auto correcting you back to straigh on view you can never do i full 360"). The same in acrossYou() in main.js */
  mat3 facing(mat4 G){ vec4 e = back(G,uEye); vec3 eye = e.xyz/e.w; mat3 B = swirl(away4(uView*G*vec4(0.,0.,0.,1.))); vec4 ue = back(G,uBack*vec4(transpose(B)*uUp9,0.)); vec3 f = normalize(eye+uFwd*1e-5), U = ue.xyz*e.w-e.xyz*ue.w; if (uFall>.5) { vec3 to = G[3].w<1.0001||G[3].w>3. ? vec3(0.) : normalize(G[3].xyz), aim = G[3].w<1.0001 ? uFaceTo : dot(G[3].xyz,uFaceTo)<0. ? f : -f, d = uDirs[0]; U = uFaceUp; if (dot(to,uPastTo)>.99) { aim = uPastAim; U = uPastUp; } else if (dot(to,uSideTo)>.99) { aim = uSideAim; U = uSideUp; } else if (uAside>0.&&G[3].w>1.0001&&abs(dot(normalize(G[3].xyz),uFaceTo))<.99) { aim = uDirs[0]; U = vec3(.31,.2,.9); }      // the others that meet there hang the same whichever room you are in, or they would jump as you cross
           // the room you came from stays as it was; the one behind the wall you push on stands ready
      for (int i=1;i<12;i++) if (dot(uDirs[i],aim)>dot(d,aim)) d = uDirs[i]; f = -d; /* the wall hangs still: it does not turn with your head */ } else if (uHold9.w>0.&&G[3].w<1.0001) { U = normalize(U-f*dot(U,f)); f = normalize(mix(f,uHold9.xyz,uHold9.w)); U = mix(U,uHoldUp9,uHold9.w); } U -= f*dot(U,f); U = length(U)>1e-5 ? normalize(U) : normalize(cross(f,vec3(.31,.2,.9))); return mat3(cross(U,f),U,-f); }
  vec2 onFace(mat3 R, vec3 u){ vec3 c = u*R; return c.xy/max(length(c.xy),1e-5)*acos(clamp(c.z,-1.,1.))*.80; }      // a flat map of the face: sideways and up, as angles
  // Walk round a room, any way you like, and it is the next room, for ever. The walls beside and behind you hold still; the far side, across from you,
  // turns into what comes next. It is a smooth wave all the way round, so there is no join anywhere. In whole turns.
  float lap(vec3 e, vec3 p){ vec2 a = vec2(dot(e,AX1),dot(e,AX2)), b = vec2(dot(p,AX1),dot(p,AX2)); float la = length(a), lb = length(b); return (a.x*b.y-a.y*b.x)/max(la*lb,1e-5)/(2.*PI)*smoothstep(.02,.22,la)*smoothstep(.0,.22,lb); }
#ifndef OPENW
#define OPENW 0.
#endif
  uniform mat4 uPal9;      /* owner, 2026-12-15: "make it match source image": the cords between the cables take the four main colours of this room's own picture (match.py), no longer the teal room's */
  vec3 cord9(float w, vec3 u, float k, out float tube, out float h){ float band = floor(w), f = fract(w); h = fract(sin(band*12.9898+3.1+k*7.)*43758.5); tube = sqrt(max(sin(3.14159*f),0.)); vec3 c = h<.5 ? uPal9[0].rgb : h<.75 ? uPal9[1].rgb : h<.9 ? uPal9[2].rgb : uPal9[3].rgb; float rib = .78+.22*smoothstep(-.3,.3,sin(dot(u,k>.5 ? vec3(.62,.48,-.62) : vec3(.5,-.7,.5))*70.+h*6.)); return c*(.12+.88*tube*rib)*(.8+.4*fract(h*7.))+vec3(.55,.6,.5)*pow(tube,9.)*.35*rib; }
  vec3 strands9(vec3 u, float t){ float wa = dot(u,vec3(.62,.48,-.62))*40.+4.*sin(dot(u,vec3(-.4,.8,.45))*5.+t*.05)+2.*sin(dot(u,vec3(.7,.1,.7))*11.), wb = dot(u,vec3(.5,-.7,.5))*34.+3.*sin(dot(u,vec3(.8,.3,-.5))*6.-t*.04)+1.5*sin(dot(u,vec3(-.2,.6,.8))*13.), ta, tb, ha, hb; vec3 ca = cord9(wa,u,0.,ta,ha), cb = cord9(wb,u,1.,tb,hb); float over = mod(floor(wa)+floor(wb),2.); vec3 a = over>.5 ? mix(cb*(.5+.5*(1.-ta)), ca, smoothstep(.05,.35,ta)) : mix(ca*(.5+.5*(1.-tb)), cb, smoothstep(.05,.35,tb)); return a; }      /* owner, 2026-12-15: a face room's wall where no cable lies looks like packed cables, never a flat or painted sheet: two sets of round cords cross over and under like a weave, each ribbed with a shine along its top, dark between them */
  float lapF(vec3 e, vec3 p){ return lap(e,p)*(OPENW>.5 ? 1.-smoothstep(.62,.70,length(e)) : 1.); }      /* owner, 2026-12-15: seen from outside, a face room is one beat all round, or parts of its walls fall out of the face and show bare */
  // Rooms swell and shrink, from half to twice their size. Part of it is the walls drawing in, which is this; the rest is you getting smaller or larger in there.
  float fills(int m, float clock){ return uFall>.5 ? exp2(.35*uSwell*(bell((uNow+clock)*.16,float(m&63)*.7)-1.)) : 1.; }      // walls that two rooms share cannot draw in for one of them: there it is you who gets smaller or larger
  int plain(int y){ return (y&4095)^uMask; }  int named(int y){ return plain(y)^(y>>12); }      // where a room is, and who lives there: rooms you are not looking at change`;

// The face rooms. p: a point of the picture, -1 to 1 each way. First everything in it is moved, then it is read; its depth and its colours are moved alike.
export const mural = `
  uniform sampler2D uArt, uDeep; uniform highp sampler2D uTurns; uniform float uBuilt, uTell; uniform sampler2D uWho; uniform highp sampler2D uCells; const float SPAN = .86, BAND = .4945;
  vec2 onArt(vec2 p){ return .5+BAND*p; }  vec2 onDeep(vec2 p){ vec2 u = onArt(p); return vec2(u.x,1.-u.y); }
  vec2 artOf(vec3 c){ return c.xy/max(length(c.xy),1e-5)*acos(clamp(c.z,-1.,1.))*(.80/SPAN); }
  // past its edge the picture goes on: every hose that reaches it is drawn out along itself, on and on
  // and it wanders like a root, more the further it has come
  const float SHARP = .55;      // what the way to the screen softens is given back, so the drawing is as crisp as the picture's own
  // A wall built of parts (cells.py in the picture-to-wall skill): cells stand evenly all the way round, so nothing is stretched and nothing meets in a point.
  // uBuilt 1: all of it. 2: only past the picture's edge. 3: the same, as machinery (weave.py)
  // How big a room feels (owner, 2026-12-14: "1.5 times"). Rooms of this space cannot be stretched, so what is in them is smaller: uSmall = 1/1.5. The wall's pattern is drawn together round the face by the one way that keeps every shape true (angles stay angles), finer(): how much smaller things are at that place
  uniform float uSmall; vec3 tight(vec3 u){ vec2 q = u.xy*uSmall; float a = 1.+u.z, b = dot(q,q); return u.z>-.99999 ? vec3(2.*q*a,a*a-b)/(a*a+b) : vec3(0.,0.,-1.); } float finer(vec3 u){ return 2.*uSmall/((1.+u.z)+uSmall*uSmall*(1.-u.z)); } vec3 tightBack(vec3 u){ return tight(u*vec3(1.,1.,-1.))*vec3(1.,1.,-1.); } float drawn(float r){ return tanh(.758-(.758-atanh(r))*uSmall); }
  // The giant and its hands are uGiant times bigger again (owner, 2026-12-14: "giant 1.25 bigger", "and hands"); the floating heads stay small. Four and more share a room, so there a little less
  uniform float uGiant; float giantly(int many){ return uSmall*(1.+(uGiant-1.)*(many<4 ? 1. : many<5 ? .8 : many<6 ? .6 : .48)); } vec3 tightBy(vec3 u, float s){ vec2 q = u.xy*s; float a = 1.-u.z, b = dot(q,q); return u.z<.99999 ? vec3(2.*q*a,-(a*a-b))/(a*a+b) : vec3(0.,0.,1.); } float finerBy(vec3 u, float s){ return 2.*s/((1.+u.z)+s*s*(1.-u.z)); }
  vec3 dirOf(vec2 z){ float l = length(z), a = l*SPAN/.80; return vec3(z/max(l,1e-5)*sin(a),cos(a)); }  vec2 zOf(vec3 u){ return u.xy/max(length(u.xy),1e-5)*atan(length(u.xy),u.z)*(.80/SPAN); }
  vec4 cellAt(int i, int k){ return texelFetch(uCells,ivec2(i,k),0); }
  vec3 sway(vec3 u, float t, float k){ return normalize(u+k*.008*(.35+.65*uAlive*most(2.))*vec3(sin(u.y*9.+t*.9)+.5*sin(u.z*17.-t*1.3),cos(u.x*8.-t*.8)+.5*sin(u.z*15.+t*1.2),sin(u.x*11.+u.y*7.+t*.7))); }
  ivec2 whoAt(vec3 u){ vec3 a = abs(u); float f; vec2 q; if (a.x>=a.y&&a.x>=a.z) { f = u.x>0. ? 0. : 1.; q = u.yz/a.x; } else if (a.y>=a.z) { f = u.y>0. ? 2. : 3.; q = u.xz/a.y; } else { f = u.z>0. ? 4. : 5.; q = u.xy/a.z; } float m = float(textureSize(uWho,0).y); vec2 c = clamp(floor((q*.5+.5)*m),0.,m-1.); return ivec2(texelFetch(uWho,ivec2(int(f*m+c.x),int(c.y)),0).rg*255.+.5); }
  float offCell(int i, vec3 u){ if (i>254) { vec2 z = abs(zOf(u)); return max(max(z.x,z.y)-.70,0.)*3.1; } vec4 c = cellAt(i,0); return acos(clamp(dot(u,c.xyz),-1.,1.))/pow(c.w,.75); }
  vec2 onward(vec2 p){ float m = max(abs(p.x),abs(p.y)); if (m<=.90) return p; float w = m-.90, a = atan(p.y,p.x), g = min(w*w/(w+.25),.9), t = uNow*.16, d = g*(.34*sin(a*4.+w*5.-t)+.17*sin(a*9.-w*9.+t*1.3+1.)+.09*sin(a*19.+w*17.-t*1.7+2.)); p = mat2(cos(d),sin(d),-sin(d),cos(d))*p; return p/max(abs(p.x),abs(p.y))*(.90+.07*(1.-exp(-w/.07))); }
  // rings along a hose, as on a windpipe: each hose its own
  float ribs(vec2 p){ float w = max(abs(p.x),abs(p.y))-.90; if (w<=0.||uBuilt>.5) return 1.; vec2 e = onward(p); float a = atan(e.y,e.x)*17.; float r = .5+.5*sin(w*(52.+18.*sin(floor(a)*2.4))-uNow*.9+floor(a)*1.7); return 1.-.42*r*smoothstep(.0,.25,w)*smoothstep(0.,.25,.5-abs(fract(a)-.5)); }
  // strong: how far each kind of movement goes, its own bell odds, growing with the time you have been here
  float strong(float k){ return uAlive*most(1.9)*(.55+.75*max(bell(uNow*.05,k),0.)); }
  float wider = 0., hole = 0.; bool real = false;  float widen(vec3 eye, vec3 to){ return max(uFall,uHold9.w*step(.5,uShow))*smoothstep(.36,.07,apart(eye,to*.66))*step(dot(eye,to),.6687); }      /* and behind a held face (owner, 2026-12-18) */      // in a fall the way through the wall opens as you come out of the throat
  const vec2 EYE = vec2(.1538,.2462); const float LIPS = -.0295;
  vec2 stir(vec2 p, float t, out float gap){
    if (uBuilt>.5&&uBuilt<1.5) { p = zOf(sway(dirOf(p),t,-1.)); float r0 = .073+1.5*wider*wider; gap = uFall>.5 ? 1.-smoothstep(r0-.002,r0+.002,length(p)) : 0.; return p; }
    p = onward(p); vec4 m = textureLod(uDeep,onDeep(p),3.); vec2 a = vec2(abs(p.x),p.y); float sd = p.x<0. ? -1. : 1.; gap = 0.;
    #ifndef SOLID
    { vec2 d = p-vec2(0.,.12); float l = length(d)+1e-4; d /= l; vec2 c = vec2(-d.y,d.x); p += m.g*smoothstep(.2,.5,l)*min(strong(1.),3.2)*(c*(.0085*sin(l*15.-t*1.3+d.x*7.+d.y*5.)+.0045*sin(l*31.-t*2.1-d.y*11.))+d*.008*sin(l*8.-t*.9+d.x*9.)); }      // the hoses snake, and what runs in them runs outward
    { float ph = a.y*5.+sd*.6, k = m.a*strong(2.); p += k*vec2(sd*.013*sin(t*.63+ph),.016*sin(t*.81+ph*1.3)); }      // the heads at the side nod, each in its own time
    { float w = m.b, k = strong(3.), fan = atan(a.x-.36,a.y+.72); vec2 o = vec2(a.x-.36,a.y+.72); float an = w*w*k*(.040*sin(t*.57+sd*.5)+.042*sin(t*1.07+fan*5.5)); o = mat2(cos(an),sin(an),-sin(an),cos(an))*o; o *= 1.+.02*w*k*sin(t*.9+fan*4.); p = mix(p,vec2(sd*(.36+o.x),o.y-.72),step(1e-4,w)); }      // the fingers play, one after another
    #endif
    // the giant: it breathes, its mouth opens, its lids fall
    float head = (1.-smoothstep(.75,1.15,length((p-vec2(0.,.05))/vec2(.36,.44)))), k4 = strong(4.); if (!real) p -= head*k4*vec2(p.x*.018*sin(t*.5),(p.y-.1)*.012*sin(t*.5+.6)+.006*sin(t*.37));
    if (uFall>.5) { float r0 = .073+1.5*wider*wider; gap = (1.-smoothstep(r0-.002,r0+.002,length(p))); } else if (!real) { float wd = wider*(1.+.06*sin(t*1.7)), x = p.x/mix(.135,.25,wd), lip = LIPS-.010*min(x*x,1.), h = .42*wd*sqrt(max(1.-x*x,0.)), up = h*mix(.30,.24,wd), dn = h-up, y = p.y-lip; if (h>1e-4) { if (y>-dn&&y<up) gap = min(min(up-y,y+dn)/.006,1.); p.y += y>0. ? -min(up,y)*exp(-max(y-up,0.)*mix(16.,9.,wd)) : min(dn,-y)*exp(-max(-y-dn,0.)*mix(9.,5.,wd)); } }
    { vec2 e = vec2(abs(p.x),p.y)-EYE; float x = e.x/.058, arc = sqrt(max(1.-x*x,0.)), T = .036*arc, B = -.034*arc, beat = fract(uNow*.085), c = exp(-pow((beat-.5)*34.,2.)), E = mix(T,B,c), y = e.y, far = T+.055; if (arc>.0&&c>.01&&y<far&&y>E) p.y = EYE.y+T+(y-E)*(far-T)/max(far-E,1e-4)*arc; }
    p += .0022*min(strong(5.),3.2)*vec2(sin(p.y*37.+t*1.1)+.5*sin(p.y*83.-t*1.7),cos(p.x*41.-t*1.3)+.5*cos(p.x*79.+t*1.5));      // and nothing in it ever keeps quite still
    return p; }
  float within(vec2 z){ return smoothstep(1.16,.90,max(abs(z.x),abs(z.y))); }      // past the picture's edge nothing stands out, in any room: so nothing pops as you come in
  float roam(vec3 eye, vec3 to){ return max(smoothstep(.06,.18,length(eye-to*dot(eye,to))),uAside); }  float opens(vec3 eye, vec3 to){ return mix(mix(.20,.07,roam(eye,to)),.19,uParted); }  float edgeOf(vec3 u){ float m = .1; for (int i=0;i<12;i++) m = max(m,dot(uDirs[i],u)); return .66874/m; }      // uParted: how far a wall stands open round you
        // 0 in the mouth, 1 anywhere else: out there you may come right up to things
  float standsOut(vec2 p, float lod){ vec2 b = smoothstep(vec2(1.16),vec2(.93),abs(p)); return textureLod(uDeep,onDeep(p),lod).r*b.x*b.y; }
  const float REAR = .640, OUT = .235, DEEP = 2.9;      // the wall, and how far the highest point of the picture reaches in from it
`;
// The living skin. a = angle-like coordinate (whole turns are whole numbers), b = depth coordinate, q = flat coordinates.
export const skin = `
  // How much pattern fits in one pixel. A creature works it out from distance and slant (gFoot), because at its folds the pixel next door may be another part of it.
  float gFoot = 0.;
  float wide(vec2 q, float s){ return gFoot>0. ? gFoot*s : max(fwidth(q.x),fwidth(q.y)); }
  float thin(float f, float most){ return gFoot>0. ? min(fwidth(f),gFoot*most) : fwidth(f); }
  struct Skin { vec3 col; float h; float metal; float glow; };
  vec3 spec(float t){ vec3 k = .5+.5*cos(2.*PI*(t+vec3(0.,.36,.68))); k = mix(vec3(dot(k,vec3(.33))),k,1.35); return clamp(k,0.,1.); }
  float lineAt(float d, float w, float px){ return 1.-smoothstep(w, w+max(px,.001)*1.5, abs(d)); }
  float worms(vec2 q, float t){                // even-width worms that keep joining and parting
    float n = cos(1.57*q.x+1.0*q.y+t)+cos(-.9*q.x+1.81*q.y-.8*t)+.8*cos(2.3*q.x-.5*q.y+.6*t);
    return cos(PI*q.x)+cos(PI*q.y)+1.0*clamp(n*1.1,-1.,1.);
  }
  Skin serpent(vec2 q, vec2 ring, float tone, float t){
    Skin s; float f = worms(q,t*.75), px = wide(q,1.35), v = abs(f), keep = 1.-smoothstep(.22,.6,px);
    float up = step(0.,f), band = v*1.25-t*.30;
    vec3 a = mix(vec3(.78,.62,.20), vec3(.35,.78,.28), .5+.5*sin(tone*5.+t*.07)), b = mix(vec3(.62,.36,.78), vec3(.20,.50,.85), .5+.5*sin(tone*4.+2.+t*.09));
    vec3 c = mix(b,a,up); c = mix(c, spec(band*.5+tone*.6), .38+.34*smoothstep(.9,1.7,v));
    c *= .35+.75*smoothstep(0.,.55,v);
    c = mix(c, vec3(.03,.0,.07), lineAt(f,.11,px*3.)); c = mix(c, c*1.5+.12, lineAt(v-.62,.05,px*3.)*.7); c = mix(c, vec3(.05,.0,.09), lineAt(v-1.22,.045,px*3.)*.8);
    s.col = mix(vec3(.36,.25,.33), c, keep); s.h = sqrt(min(v*.8,1.))*smoothstep(0.,.06+px*2.,v)*.5*keep*up+.18*keep; s.metal = 0.; s.glow = 0.; return s;
  }
  Skin collar(vec2 p, float tone, float t){    // rows of teardrop eyelets, full neon
    Skin s; float row = floor(p.y); vec2 c = vec2(fract(p.x+.5*mod(row,2.))-.5, fract(p.y)-.5); float px = wide(p,.9);
    c.y += .07*sin(t*.9+row*1.9); c.x /= mix(.62,1.08,smoothstep(-.5,.45,c.y*cos(t*.35+row*.8)))*(1.+.16*sin(t*1.1+row*2.3)); float d = length(c*vec2(1.15,1.))*2., keep = 1.-smoothstep(.25,.7,px);
    float k = d*2.6-t*.50+row*.31; vec3 n = spec(k*.5+tone*.4); n = mix(n, vec3(1.,.86,.08), .55*smoothstep(.75,.95,d)*(1.-smoothstep(.95,1.1,d)));
    n = mix(n, vec3(.02,.0,.08), lineAt(fract(k)-.5,.10,px*3.)*.85); n = mix(n, vec3(.02,.0,.10), 1.-smoothstep(.12,.17+px,d)); n += vec3(.9)*(1.-smoothstep(.05,.09+px,length(c-.09*vec2(cos(t*.8+row),sin(t*.8+row)))));
    n = mix(n, vec3(.55,.08,.75), smoothstep(1.02,1.1,d)*.8);
    s.col = mix(vec3(.45,.25,.45), n, keep); s.h = (1.-smoothstep(.2,1.1,d))*.8*keep; s.metal = 0.; s.glow = .25; return s;
  }
  Skin lace(vec2 p, float tone, float t){      // flower of life in thin light
    Skin s; vec2 h = vec2(p.x+.5*p.y, p.x-.5*p.y); float px = wide(h,1.2), keep = 1.-smoothstep(.16,.5,px);
    float l = min(min(abs(fract(h.x)-.5),abs(fract(h.y)-.5)),abs(fract(p.y)-.5));
    float w = cos(2.*PI*h.x)+cos(2.*PI*h.y)+cos(2.*PI*p.y), pet = min(abs(w+.95-.45*sin(t*.7+p.y*.8)),abs(w-.55-.8*sin(t*.53+p.x*.7))*.8);
    float g = .85*exp(-l*l/(.0016+px*px*.5))+.6*exp(-pet*pet/(.02+px*px*10.))+.22*exp(-l*9.);
    vec3 c = mix(vec3(.10,.95,.42), vec3(.55,.22,1.), .5+.5*sin(p.y*.55+tone*5.-t*.25)); c = mix(c, vec3(.10,.75,1.), .35+.35*sin(p.x*.9+t*.17));
    vec3 hot = mix(vec3(1.,.45,.75), vec3(1.,.82,.35), .5+.5*sin(t*.2+p.y));
    float star = smoothstep(1.7,2.9,w+.7*sin(t*.9+p.x*1.3+p.y));
    s.col = mix(vec3(.10,.15,.26), vec3(.012,.008,.045)+c*g+hot*star*.9, keep); s.h = .35*keep*smoothstep(-1.,2.5,w); s.metal = 0.; s.glow = .65; return s;
  }
  Skin op(vec2 p, float tone, float t){        // rhombs with a light edge and a dark edge
    Skin s; float y = p.y-t*.16; vec2 h = vec2(p.x+y, p.x-y), id = floor(h), f = fract(h)-.5; float px = wide(h,1.2), keep = 1.-smoothstep(.2,.65,px);
    float in1 = max(abs(f.x),abs(f.y)), rise = f.x-f.y; float odd = mod(id.x+id.y,2.);
    vec3 blue = vec3(.035,.06,.80), amber = vec3(.92,.34,.02); vec3 c = blue;
    float a = px+.004, z = .27+.13*sin(t*.8+id.x*1.3+id.y*.9), edge = smoothstep(z-a,z+a,in1)*(1.-smoothstep(z+.105-a,z+.105+a,in1));
    c = mix(amber*(.85+.35*rise), c, smoothstep(z-a,z+a,in1));
    c = mix(c, rise>0. ? vec3(1.) : vec3(.0,.0,.03), edge);
    s.col = mix(vec3(.36,.22,.38), c, keep); s.h = (1.-smoothstep(.22,.42,in1))*.6*keep; s.metal = 0.; s.glow = .1; return s;
  }
  Skin panels(vec2 p, vec2 q, float tone, float t){ // every facet its own pattern
    Skin s; vec2 g = vec2(p.x*.5, p.y*.42), id = floor(g), f = fract(g); id.x = mod(id.x,2.); float px = wide(q,1.35), pg = wide(g,.4);
    float n = mod(id.x*3.+id.y*2.+floor(tone*4.+.5),5.), v;
    if (n<1.) v = sin(q.x*3.2+1.6*sin(q.y*1.5+t*.4)+t*.3);
    else if (n<2.) { vec2 c = fract(q*.9)-.5; v = cos(length(c)*15.-t*.8); }
    else if (n<3.) { float r = floor(q.y*1.4); vec2 c = vec2(fract(q.x*1.2+.5*mod(r,2.))-.5, fract(q.y*1.4)); v = cos(length(c)*13.-t*1.1); }
    else if (n<4.) v = sin(q.y*5.+abs(fract(q.x*.55)-.5)*13.-t*.6);
    else v = worms(q*1.1,t*.4)*1.1;
    float wv = thin(v,4.), ln = exp(-v*v/(.035+wv*wv)), keep = 1.-smoothstep(.2,.6,px);
    vec3 c = mix(vec3(.05,.95,.35), vec3(.08,.38,1.), fract(id.x*.37+id.y*.41+tone*.3)); if (n>=1.&&n<2.) c = vec3(.62,.15,1.); if (n>=4.) c = mix(c,vec3(1.,.42,.10),.55);
    vec3 col = vec3(.005,.012,.04)+c*(ln*1.05+.16*smoothstep(-1.,1.,v));
    float b = min(min(f.x,1.-f.x),min(f.y,1.-f.y)); col *= smoothstep(.0,.16,b)*.8+.2; col += vec3(.45,.75,1.)*exp(-b*b/(.00035+pg*pg))*.9;
    s.col = mix(vec3(.05,.17,.20), col, keep); s.h = ln*.45*keep; s.metal = 0.; s.glow = .55; return s;
  }
  Skin flame(vec2 q, float tone, float t){     // a burning net: galaxies in the holes, eyes on the knots
    Skin s; float px = wide(q,1.35), keep = 1.-smoothstep(.16,.5,px); vec2 g = q*.62; float row = floor(g.y); g.x += .5*mod(row,2.); vec2 id = floor(g), c = fract(g)-.5; c += .09*vec2(sin(t*.7+id.x*2.1+id.y),cos(t*.6+id.y*1.7))*(1.-4.*c*c).yx*(1.-4.*c*c); float red = smoothstep(.62,.80,fract(tone*.5+.25));
    float a = atan(c.y,c.x+1e-6), lick = .5+.5*sin(a*11.+3.*sin(a*5.+t*.6)+t*.5), sq = pow(pow(abs(c.x),3.)+pow(abs(c.y),3.),1./3.); float e = sq-(.335+.045*sin(t*.8+id.x*2.4+id.y*1.1)-.075*lick*lick);
    vec3 fire = mix(mix(vec3(.85,.16,.01),vec3(1.,.72,.10),smoothstep(.0,.14,e)*(.6+.4*sin(a*11.+t*.5))), mix(vec3(.42,.0,.05),vec3(.92,.16,.18),smoothstep(.0,.14,e)), red);
    float l = length(c), arm = .5+.5*cos(2.*a-7.*log(l+.03)-t*.5); vec3 night = mix(vec3(.10,.01,.02),vec3(.02,.03,.16),max(red,step(.5,fract(id.x*.5+id.y*.25))));
    vec3 gal = night+mix(vec3(1.,.55,.18),vec3(.45,.65,1.),red)*exp(-l*8.)*(.25+1.1*arm)+vec3(1.,.95,.85)*exp(-l*l*260.);
    vec3 col = mix(gal, fire, smoothstep(-.012-px,.012+px,e)); col = mix(col, vec3(.05,.0,.01), lineAt(e,.016,px)*.8);
    float kn = floor(g.y+.5), kx = q.x*.62+.5*mod(kn,2.)+.5, kp = kn*2.3+floor(kx)*1.7; vec2 k = vec2(fract(kx)-.5, g.y+.5-floor(g.y+.5)-.5); { float ka = .7*sin(t*.5+kp), kc = cos(ka), ks = sin(ka); k = mat2(kc,ks,-ks,kc)*k; } float wink = smoothstep(.0,.35,sin(t*.75+kp)+.75), lid = abs(k.y)-.085*(1.+.35*sin(t*.6+kp*2.))*wink*(1.-k.x*k.x*28.); vec2 kl = k-vec2(.055*sin(t*.9+kp),.018*cos(t*1.2+kp)); float ko = .026+.014*sin(t*1.3+kp);
    float on = (1.-smoothstep(-.01,.01+px,lid))*step(abs(k.x),.19); vec3 eye = mix(vec3(.95,.9,.82), red>.5 ? vec3(.12,.55,.15) : vec3(.10,.32,.95), 1.-smoothstep(.060,.070+px,length(kl))); eye = mix(eye, vec3(0.), 1.-smoothstep(ko,ko+.006+px,length(kl)));
    col = mix(col, eye, on*keep); s.col = mix(mix(vec3(.48,.17,.04),vec3(.26,.05,.10),red), col, keep); s.h = smoothstep(-.02,.12,e)*.6*keep; s.metal = 0.; s.glow = .35; return s;
  }
  Skin jewel(vec2 q, float tone, float t){     // beaded chains winding round black stars
    Skin s; float px = wide(q,1.35), keep = 1.-smoothstep(.10,.34,px), f = worms(q*.42,t*.55)*1.9+2.3, n = floor(f), b = fract(f); float size = mod(n,2.)<1. ? 1.9 : 3.6; vec2 g = q*size*.5; g.x += .5*mod(floor(g.y),2.); vec2 c = fract(g)-.5;
    c *= 1.+.28*sin(t*1.1+n*2.+floor(g.x)*1.9+floor(g.y)*1.3); float bead = length(c), rope = 1.-smoothstep(.06,.13,min(b,1.-b)); vec3 hue = spec(n*.19+tone+.55); hue = mix(hue, vec3(.35,.12,.95), .35);
    vec3 col = hue*(1.15-1.9*bead)*(1.-smoothstep(.40,.47+px,bead))+vec3(1.)*(1.-smoothstep(.06,.13,length(c-vec2(-.12,.14))))*.8; col = mix(col, vec3(.10,.50,.28)*(.5+.5*sin(q.x*3.+q.y*2.)), rope); col = mix(col, vec3(.0), smoothstep(5.2,5.7,f));
    s.col = mix(vec3(.17,.13,.28), col, keep); s.h = (sqrt(max(.22-bead*bead,0.))+rope*.4)*keep; s.metal = 0.; s.glow = .2; return s;
  }
  Skin silk(vec2 q, float tone, float t){      // cold blue skin, engraved
    Skin s; float px = wide(q,1.35), f = worms(q*.22,t*.7)*2.4, pf = thin(f,3.), fd = fract(f)-.5, ln = lineAt(fd,.035,pf), gw = max(.075,pf*2.2), keep = 1.-smoothstep(.2,.7,px);
    vec3 c = mix(vec3(.05,.16,.30), vec3(.30,.62,.72), .5+.5*sin(q.y*.35+tone*6.)); s.col = c+vec3(.35,.8,.9)*ln*.45*keep; s.h = -.25*exp(-fd*fd/(gw*gw))*(.075/gw)*keep; s.metal = .38; s.glow = .05; return s;
  }
  Skin vein(vec2 q, float tone, float t){      // black glass with something alive inside
    Skin s; float px = wide(q,1.35), f = worms(q*.55,t*.7), g = worms(q*1.3+7.,t*.6), keep = 1.-smoothstep(.2,.6,px);
    float v = exp(-f*f*38.)+.45*exp(-g*g*30.), beat = .65+.35*sin(t*1.5-length(q)*.35); vec3 hot = mix(vec3(1.,.08,.03), vec3(.75,.12,1.), smoothstep(.35,.8,tone));
    s.col = vec3(.018,.014,.028)+hot*v*beat*.95*keep+vec3(.06,.05,.09)*smoothstep(0.,1.5,f); s.h = .35*smoothstep(.0,.7,abs(f))*keep; s.metal = .16*(1.-v); s.glow = clamp(v,0.,.9); return s;
  }
  Skin pick(float k, vec2 p, vec2 q, float tone, float t){
    vec2 flow = vec2(sin(q.y*.9+t*1.15)+.5*sin(q.x*1.6-t*.83), cos(q.x*.8-t*1.0)+.5*sin(q.y*1.5+t*.91)); q += flow*.34; p += flow.yx*.10;      // no drawing ever holds its shape
    if (k>6.5) return vein(q,tone,t); if (k>5.5) return silk(q,tone,t); if (k>4.5) return jewel(q,tone,t); if (k>3.5) return flame(q,tone,t);
    if (k<.5) return serpent(q,p,tone,t); if (k<1.5) return lace(p,tone,t); if (k<2.5) return op(p*vec2(.5,.62),tone,t); return panels(p,q,tone,t); }
  Skin blend(Skin a, Skin b, float k){ return Skin(mix(a.col,b.col,k), mix(a.h,b.h,k), mix(a.metal,b.metal,k), mix(a.glow,b.glow,k)); }
  // how near a direction is to an edge of each solid (0 on the edge)
  float edgeOf(float k, vec3 u){ vec3 a = abs(u); const float g = 1.618034; if (k<.5) return 1.; vec4 f;
    if (k<1.5) { f = vec4(u.x+u.y+u.z,-u.x-u.y+u.z,-u.x+u.y-u.z,u.x-u.y-u.z)/1.732; float m1 = max(max(f.x,f.y),max(f.z,f.w)), m2 = -9.; for (int i=0;i<4;i++) if (f[i]<m1) m2 = max(m2,f[i]); return m1-m2; }
    if (k<2.5) { float m = max(a.x,max(a.y,a.z)), l = min(a.x,min(a.y,a.z)); return 2.*m-(a.x+a.y+a.z-l); } if (k<3.5) return min(a.x,min(a.y,a.z))*1.15;
    if (k<4.5) { vec3 d = vec3(a.y+g*a.z,a.x+g*a.y,a.z+g*a.x)/1.902; float m = max(d.x,max(d.y,d.z)), l = min(d.x,min(d.y,d.z)), side = m==d.x?a.y:m==d.y?a.x:a.z; return min(2.*m-(d.x+d.y+d.z-l),side*1.05); }
    f = vec4(a.x+a.y+a.z,a.x/g+g*a.z,g*a.x+a.y/g,g*a.y+a.z/g)/1.732; float m1 = max(max(f.x,f.y),max(f.z,f.w)), m2 = -9.; for (int i=0;i<4;i++) if (f[i]<m1) m2 = max(m2,f[i]); float side = m1==f.x?9.:m1==f.y?a.x:m1==f.z?a.y:a.z; return min(m1-m2,side*.71); }
  Skin living(float m, vec2 p, vec2 q, float tone, float t){   // rooms drift from skin to skin
    float k = mod(m*1.5+uTime/24.,6.), i = floor(k), f = smoothstep(.80,1.,fract(k)); Skin a = pick(i,p,q,tone,t);
    if (f>0.) a = blend(a, pick(mod(i+1.,6.),p,q,tone,t), f); return a; }
  vec3 chrome(vec3 n, vec3 v, float tone){
    vec3 r = reflect(-v,n); float y = r.y*.5+.5, b = .5+.5*sin(r.y*9.+r.x*4.); vec3 c = mix(vec3(.16,.12,.30),vec3(.80,.84,1.),smoothstep(.25,.8,y)*.6+.4*b*b);
    return c*(.75+.25*spec(r.x*.5+tone))+vec3(1.)*pow(max(dot(r,normalize(vec3(.3,.9,.5))),0.),22.); }
  vec3 bump(vec3 n, vec3 pos, float h, float amount){
    vec3 dx = dFdx(pos), dy = dFdy(pos), r1 = cross(dy,n), r2 = cross(n,dx); float det = dot(dx,r1);
    vec2 dh = vec2(dFdx(h),dFdy(h)); float steep = length(dh)*4.5; amount /= 1.+steep*steep;      // a groove narrower than a few pixels would only turn into beads
    vec3 g = sign(det)*(dh.x*r1+dh.y*r2); vec3 k = abs(det)*n-amount*g; return dot(k,k)>0. ? normalize(k) : n; }
  vec3 shade(Skin s, vec3 n, vec3 v, float tone){
    vec3 l = normalize(v+vec3(.25,.75,.2)); float d = .30+.80*max(dot(n,l),0.), sp = pow(max(dot(reflect(-v,n),l),0.),18.), rim = pow(clamp(1.-abs(dot(n,v)),0.,1.),3.);
    vec3 c = s.col*mix(d,1.,s.glow)+vec3(.9,.85,1.)*sp*.30*(1.-s.glow*.5)+spec(tone+rim*.5)*rim*.22;
    return mix(c, chrome(n,v,tone), s.metal); }
  vec3 fog(vec3 c, float d, float fade){ return mix(HAZE, c, mix(1.,exp(-.22*max(d-.8,0.))*fade,smoothstep(.5,1.,uC))); }`;

// The ordinary room is a cell of the hive: twelve flat walls. Each creature's room strays from that towards a shape of its own, by odds on a bell.
const cell = `
  float plainFar = 1.;      // a room far off is a plain cell; it grows its own shape as you come
  float form(int a, vec3 u, vec3 us, int f, float t){ float w = stray(a,1.)*plainFar, c = .61/max(dot(FACE[f],u),.2); limb = 0.; if (w<.02) return c; float h = hall(a,us,t), g9 = smoothstep(.35,3.5,MIGHT9); h = h<c ? c*(1.-mix(1.,.45,g9)*pow(1.-h/c,mix(1.,1.3,g9))) : h; limb *= w;      /* a shape can only stand inward of its cell, so the stronger the effects the closer the walls came, a fifth at full strength (owner, 2026-12-14: "the head rooms seem smaller"). The shape grows wilder, the room keeps its size: sizes() in look.mjs */ return mix(c,h,w); }`;
// One wall, two rooms (owner, 2026-12-14: "neighbouring cell walls should warp together so that when you travel through them there is no gap ... its just a thin wall you phase through").
// Rooms that meet are mirror images of each other in the wall between them, so a place on it has the same name in both. Each room pulls at its walls towards a shape of its own; a wall goes where the two pulls leave it, and both rooms work out both pulls.
// Four rooms meet at an edge and eight at a corner: there the pulls of all of them count, the same sum whichever of them does it. So only what all rooms share may be used here: places (never who lives there), uNow, uBeat, the distance from your eye. Never a room's own clock, its creature or uMask.
const sheet = `
#ifndef KCALM
#define KCALM 0.
#endif
  const float WALL = .66874, WC = 1.34500, WS = .89945; float push9 = 0.;      // still(): walls of a room that is a face just now lie still, behind its picture. push9: which of the two rooms has the stronger pull
  vec3 moldOf(int m){ gGate9 = gate9(m); float beat = uBeat*PACE[step4(m*7+(m>>4)*5+(m>>8)*3)]+float((m*37+(m>>3)*11)%200)+.9*most(1.)*bell(uNow*.06,float(m&63)*1.3), b = floor(beat); return vec3(mod(b,200.),mod(b+1.,200.),smoothstep(.36,.98,fract(beat))); }
  float clockOf(int m, vec3 P){ return uNow*(.7+.6*float((m*29+(m>>5)*13)&63)/63.)+eddy(P); }
  float leaning(int a, vec3 us, float c, float pf, float t){ float w = stray(a,1.)*pf; limb = 0.; if (w<.02) return 0.; float h = hall(a,us,t); limb *= w; return w*clamp(1.-h/c,-.35,.55); }
  float brew(int m, vec3 P, vec3 u, float c, float pf){ vec3 W = moldOf(m); float t = clockOf(m,P), x = 0.; vec3 us = tumble(t)*u; if (W.z<.999) x += (1.-W.z)*leaning(int(W.x),us,c,pf,t); if (W.z>.001) x += W.z*leaning(int(W.y),us,c,pf,t); return x+.16*uSwell*pf*bell(uNow*.10,float(m&63)*.7); }      // and whole rooms swell against their neighbours
  // Worked out at every corner of every wall this took four times as long as all the rest at 300% (72 thousandths of a second a picture). So each near room's pull is drawn once a picture, all directions of it, on a small sheet (moldPass); walls only read it. Both rooms read the same spot, so they still agree
  uniform highp sampler2D uMold, uMoldAt; const float TILE = 36., ACROSS = 20.; float shapeFar(float d){ return 1.-smoothstep(1.6,2.25,d); }
  vec2 fold(vec3 u){ u /= abs(u.x)+abs(u.y)+abs(u.z); vec2 q = u.z>=0. ? u.xy : (1.-abs(u.yx))*vec2(u.x<0. ? -1. : 1.,u.y<0. ? -1. : 1.); return q*.5+.5; }
  vec3 unfold(vec2 q){ q = q*2.-1.; vec3 u = vec3(q,1.-abs(q.x)-abs(q.y)); if (u.z<0.) u.xy = (1.-abs(u.yx))*vec2(u.x<0. ? -1. : 1.,u.y<0. ? -1. : 1.); return normalize(u); }
  float still(int m){ return texelFetch(uMoldAt,ivec2(m&63,m>>6),0).g; }
  float pull(int m, vec2 q, float pf){ float k = texelFetch(uMoldAt,ivec2(m&63,m>>6),0).r; if (k<0.) return 0.; return pf*textureLod(uMold,(vec2(mod(k,ACROSS),floor(k/ACROSS))*TILE+.5+q*(TILE-1.))/(TILE*ACROSS),0.).r; }
  
  float side(int m, int f){ return float((m>>f)&1)*2.-1.; }      // one room of two is the inside of a ripple, the other its outside
  float soft9(float x){ return .31*tanh(x*.95/.31); }
  vec3 shared(vec3 P, int f, int m, float pf){ if (pf<=0.) return P; float g0 = sqrt(1.-dot(P,P)); vec4 X = vec4(P,1.)/g0; int f1 = 0, f2 = 0; float d1 = -9., d2 = -9.;
    for (int i=0;i<12;i++) { if (i==f) continue; float d = dot(FACE[i],P); if (d>d1) { d2 = d1; f2 = f1; d1 = d; f1 = i; } else if (d>d2) { d2 = d; f2 = i; } } d1 = asinh((WS-WC*d1)/g0); d2 = asinh((WS-WC*d2)/g0);
    float w1 = 1.-smoothstep(0.,.36,d1), w2 = 1.-smoothstep(0.,.36,d2), D0 = 0., D1 = 0., D2 = 0., calm9 = 0.; vec3 u = normalize(P); vec2 q = fold(u);
    for (int i=0;i<8;i++) { int b0 = i&1, b1 = (i>>1)&1, b2 = i>>2; if (b1>0&&w1<=0.||b2>0&&w2<=0.) continue; int m1 = m^(b0<<f)^(b1<<f1)^(b2<<f2); float x = pull(m1,q,pf), q1 = b1>0 ? w1*.5 : 1.-w1*.5, q2 = b2>0 ? w2*.5 : 1.-w2*.5; calm9 += q1*q2*still(m1); D0 += (b0>0 ? -x : x)*q1*q2; D1 += (b1>0 ? -x : x)*.5*q2; D2 += (b2>0 ? -x : x)*.5*q1; }
    push9 = D0; float rip = pf*(1.6*.0227*most(1.)*sin(u.x*7.+uNow*1.1)*sin(u.y*8.-uNow*.8)*sin(u.z*6.+uNow*.9+2.)+1.2*.0103*most(1.)*sin(uNow*.8+length(P)*9.)+.012*uPulse), k = 1.-KCALM*clamp(calm9*4.,0.,1.);      /* owner, 2026-12-15: a face room's wall moves like a wall too, half as much, so its giant stays whole */
    D0 = soft9(D0+rip*side(m,f))*k; D1 = soft9(D1+rip*side(m,f1))*k*w1; D2 = soft9(D2+rip*side(m,f2))*k*w2;
    vec4 N0 = vec4(FACE[f]*WC,WS), N1 = vec4(FACE[f1]*WC,WS), N2 = vec4(FACE[f2]*WC,WS); float x1 = dot(N1.xyz,X.xyz)-N1.w*X.w, x2 = dot(N2.xyz,X.xyz)-N2.w*X.w; N1 = (N1+x1*X)/sqrt(1.+x1*x1); N2 = (N2+x2*X)/sqrt(1.+x2*x2);
    vec4 V = -(D0*N0+D1*N1+D2*N2); float L = sqrt(max(dot(V.xyz,V.xyz)-V.w*V.w,1e-12)); X = cosh(L)*X+sinh(L)/L*V; return X.xyz/X.w; }
`;
export const moldPass = '#define WALLCAP\n' + common + rooms + sheet + `
  uniform highp sampler2D uMoldOf; out vec4 told;
  void main(){ vec2 at = gl_FragCoord.xy-.5, tile = floor(at/TILE), q = (at-tile*TILE)/(TILE-1.); float m = texelFetch(uMoldOf,ivec2(tile),0).r; told = vec4(0.); if (m<0.) return; vec3 u = unfold(q); float most1 = 0.; for (int i=0;i<12;i++) most1 = max(most1,dot(FACE[i],u)); told.r = brew(int(m+.5),u*WALL/most1,u,.61/max(most1,.2),1.); }`;
export const chamberVertex = '#define WALLCAP\n' + common + rooms + cell + sheet + mural + `
  uniform int uMural, uMural2, uMural3;
  #ifdef FAR
  #define GATE .88
  #else
  #define GATE mix(.88,gate(vPlace,f,polar.x),plainFar)
  #endif

  attribute vec3 p0,n0,p1,n1,p2,n2,polar,axis; attribute vec2 rims; attribute vec4 room; attribute float face;
  varying vec3 vL, vN, vV; varying vec2 vU; varying float vS, vD, vCut; flat varying float vFade, vMood, vHeat, vFace, vUp; flat varying vec3 vWho; flat varying int vPlace; flat varying float vHand, vClock, vDev; flat varying vec3 vEyeL; flat varying int vName; flat varying mat3 vFaceR; flat varying float vShut, vPlainFar, vSolid; varying vec3 vSlow; varying vec4 vEven;
  void main(){
    vSolid = uBuilt>2.5&&uAside>0.||int(room.x)==uMural||int(room.x)==uMural2||int(room.x)==uMural3 ? 1. : 0.; dev = room.w; mat4 G = fetch(int(room.x)); int m = named(int(room.y)), f = int(face+.5); vec3 n = FACE[f];
    vec4 ei = back(G,uEyeIn); float away = acosh(max(ei.w,1.)); vClock = room.z; vDev = room.w; vEyeL = ei.xyz/ei.w; vName = m; uTime = tick(room.z,away); plainFar = 1.-smoothstep(2.1,2.75,away); vPlainFar = plainFar;
    float T = clamp(uDoor,0.,1.)*(1.12+.22*sin(mix(uTime,uNow,uShow)*.47+2.4*float(min(plain(int(room.y)),plain(int(room.y))^(1<<f))&63))*uShow)*(1.-smoothstep(uSight-1.5,uSight-.6,away)),   // the furthest rooms are closed, so there is never a hole
       a = min(T,1.), b = max(T-1.,0.); vHeat = uHeat[f]; vFace = face; vUp = dot(n,uUp); vMood = mood(m); vWho = who(m); vPlace = plain(int(room.y)); vHand = determinant(uView*G);
    vec3 p = mix(mix(p0,p1,a),p2,b), nn = -normalize(mix(mix(n0,n1,a),n2,b)); float s = polar.z, rim0 = mix(mix(0.,rims.x,a),rims.y,b);
    #ifdef FAR
    vFaceR = mat3(1.); vShut = uShow*(1.-ajar(vPlace,f)); float near1 = 0.;
    #else
    vFaceR = facing(G); float near1 = OPENW>1.5 ? max(smoothstep(.010,.026,length(vEyeL))*(1.-smoothstep(.55,.665,length(vEyeL))),uFall) : met(length(vEyeL));      /* option C (owner, 2026-12-15): seen from outside a face room keeps its doorways open, so you look in */
    { vec4 D = who4(m,uShow*lapF(vEyeL,n*.6)); vShut = uShow*near1*mix(visaged(int(D.x)),visaged(int(D.y)),D.z)*(1.-smoothstep(1.30,1.65,length(onFace(vFaceR,n)))); vShut = max(max(vShut*plainFar,uShow*(1.-ajar(vPlace,f))),uFall*uShow); }      // a face has no doors in it
    #endif

    float rim = min(rim0*(s<.999 && rim0>0. && uShow>0. && vShut<.999 ? mix(1.,GATE,uShow) : 1.),polar.y*.90)*(1.-vShut);
    { vec3 c0 = n*dot(p,n); float r0 = mix(rim0,polar.y,s), r1 = mix(rim,polar.y,s); if (r0>1e-5) p = c0+(p-c0)*mix(1.,r1/r0,uShow); }
    p = mix(position,p,uBulge); nn = normalize(mix(-n,nn,uBulge));
    if (uFall<.5) {      // a sheet shared by the rooms on both sides of it: see shared()
      vec3 flat1 = p*WALL/max(dot(n,p),.05); float pf = shapeFar(apart(vEyeL,flat1)); vEven = vec4(flat1,0.); vec3 s1 = uShow>0. ? shared(flat1,f,vPlace,pf) : p; vEven.w = push9;
      uTime = tick(room.z,apart(vEyeL,flat1*.98))+eddy(flat1); vec4 W = who4(m,uShow*lapF(vEyeL,flat1)); float q = clamp(W.z*1.7-.7*length(flat1)*1.2,0.,1.); q = q*q*(3.-2.*q); float va = visaged(int(W.x))*near1*plainFar, vb = visaged(int(W.y))*near1*plainFar, v9 = mix(va,vb,q);
      if (v9>0.) { vec3 u = normalize(flat1); float g0, k = 1.-smoothstep(1.5,2.0,length(onFace(vFaceR,u))); vec2 z = artOf(u*vFaceR); float outer = min(mix(.668,.640,smoothstep(1.20,1.45,max(abs(z.x),abs(z.y)))),.995*WALL/max(dot(n,u),.2)); s1 = mix(s1,u*(uBuilt>2.5 ? max(outer,length(s1)+.012) : mix(outer,REAR-.6*OUT*standsOut(stir(z,uTime,g0),4.),within(z))),v9*k*max(smoothstep(0.,.2,s),vShut)); }      // a face stands out of its wall; a built wall stays just behind the sheet its cables follow, or where the sheet swells out the cables slip behind it (galaxy, 2026-12-15: bands of the bare wall showed through) into the room. Behind woven cables the dark lies flat: it used to bulge where the hands and heads of the picture were and swallowed the cables there (owner, 2026-12-14: black voids)
      vCut = uShow*mix(.97*smoothstep(.04,.30,s),1.,vShut); p = mix(p,s1,uShow);
    } else {
    // the room takes the shape of its creature; only the openings stay put, so neighbours always join
    uTime = tick(room.z,apart(vEyeL,p*.98))+eddy(p); vec4 W = who4(m,uShow*lapF(vEyeL,p)); int A = int(W.x), B = int(W.y); float q = clamp(W.z*1.7-.7*length(p)*1.2,0.,1.); q = q*q*(3.-2.*q);
    vEven = vec4(p,0.); vec3 u = normalize(p), us = tumble(uTime)*u; float seam = sin(PI*W.z), va = visaged(A)*near1*plainFar, vb = visaged(B)*near1*plainFar, sa = .6, sb = .6; if (q<.999 && va<.999) sa = form(A,u,us,f,uTime); if (q>.001 && vb<.999) sb = form(B,u,us,f,uTime); if (q<=.001) sb = sa; if (q>=.999) sa = sb;      // only what is seen is worked out
    if (va+vb>0.) { wider = widen(vEyeL,vFaceR[2]); float g0, k = uFall>.5 ? 1. : 1.-smoothstep(1.5,2.0,length(onFace(vFaceR,u))); vec2 z = artOf(u*vFaceR); float outer = mix(.668,.625,smoothstep(1.20,1.45,max(abs(z.x),abs(z.y)))), back1 = uBuilt>2.5&&uAside>0.||int(room.x)==uMural||int(room.x)==uMural2||int(room.x)==uMural3 ? outer : mix(outer,REAR-.6*OUT*standsOut(stir(z,uTime,g0),4.),within(z)); sa = mix(sa,back1,va*k); sb = mix(sb,back1,vb*k); }      // beyond the picture the wall stands a little inside the room's border, or the next room shows through along the edges
    float want = mix(sa,sb,q)*(1.+.07*seam*sin(length(p)*22.+u.y*9.-uTime*2.)+.0227*most(1.)*sin(u.x*7.+uTime*1.1)*sin(u.y*8.-uTime*.8)*sin(u.z*6.+uTime*.9+2.)); want = tanh(atanh(clamp(want,.36,.95))*fills(m,room.z)); want = min(want,.985*.66874/max(dot(n,u),.2));      // never past the border of its own place
    vCut = uShow*mix(.97*smoothstep(.04,.30,s),1.,vShut); p = mix(p, u*want, vCut); p += u*(.0103*most(1.)*sin(uTime*.8+s*5.+face*(1.-s))+.012*uPulse)*uBulge*smoothstep(0.,.2,s); { float lp = length(p); p *= mix(1.,min(1.,.985*.66874/max(dot(n,p/lp),.2)/lp),vCut*uShow); }      // at their shared edge two walls breathe as one, or a crack opens; and breathing out they must not break into the next room
    // There is no outside. A wall gives way in front of you until it reaches the border of the room, and past the border you are in the next one.
    { float le = length(vEyeL), lp = length(p); u = p/lp; float edge = .66874/max(dot(n,u),.2); float yield = uShow*(1.-smoothstep(mix(.15,.55,uAside),mix(.50,1.30,uAside),apart(vEyeL,u*min(le,edge*.999)))), to = min(edge,tanh(atanh(min(le,.9999))+mix(.26,.60,uAside))); to = mix(to,max(to,edge*.9995),uAside); p = u*mix(lp,max(lp,to),yield); }      // where you push through, both walls lie close together, so no gap shows between two rooms
    if (uBuilt>2.5&&uFall>.5&&uShow>.5) { u = normalize(p); p = u*.66874/max(dot(n,u),.2); }      // behind woven cables the dark lies still, exactly on the room's border: if it breathes or stands further in, it swells up in front of the cables as black patches
    }
    float r = mix(rim,polar.y,s); vU = r*vec2(cos(polar.x),sin(polar.x)); vS = mix(s,1.,vShut); vFade = 1.-smoothstep(uSight-.7,uSight,away);
    vec4 e = back(G,uEye); vV = e.xyz-p*e.w; vL = p; vN = nn; vD = apart(ei.xyz/ei.w,p);
    { float e9 = eddy(p), t9 = tick(room.z,vD)+e9; vSlow = vec3(e9,lap(vEyeL,p),sin(p.x*5.3+t9*.23+2.*sin(p.y*3.1-t9*.17))+sin(p.z*4.7-t9*.19+2.*sin(p.x*2.7+t9*.13))); }      // what changes slowly along a wall is worked out at its corners and handed on, not again at every pixel (2026-12-14)
    vec3 lap9 = s>.999&&uShow>.5&&uFall<.5 ? (p-n*dot(p,n))*LAP+p*TUCK : vec3(0.);      // neighbouring walls overlap by a hair: each works out their shared edge for itself, and rounding left a dotted dark line between them (2026-12-14)
    vec4 V1 = curve(uView*G*vec4(p+lap9,1.)); gl_Position = projectionMatrix*V1;
    if (uBuilt>2.5&&uFall>.5&&uShow>.5) { float k1 = clamp(length(V1.xyz)/max(abs(V1.w),1e-6),1e-4,.9999); gl_Position.z += projectionMatrix[3][2]*V1.w*(k1/tanh(atanh(k1)+.7)-1.); }      // the dark is always the last thing behind: the wall swells and draws back past this flat border, and wherever it did the dark cut through it (owner: "voids opening where the outside area leaks through")
  }`;
export const chamberFragment = '#define WALLCAP\n' + common + rooms + cell + sheet + skin + mural + `
  varying vec3 vL, vN, vV; varying vec2 vU; varying float vS, vD, vCut; flat varying float vFade, vMood, vHeat, vFace, vUp; flat varying vec3 vWho; flat varying int vPlace; flat varying float vHand, vClock, vDev; flat varying vec3 vEyeL; flat varying int vName; flat varying mat3 vFaceR; flat varying float vShut, vPlainFar, vSolid; varying vec3 vSlow; varying vec4 vEven; uniform float uSide;
  // Close up, a pattern turns out to be made of smaller copies of itself, without end; and now and then it is turning into another one.
  // The card draws pixels in groups of four and takes every slope inside a group. Where the four disagree about which drawing they are in, or how fine it is, the slopes are rubbish: dotted lines ran along every such border, in all versions until 2026-12-14. So such choices are made by the group: the mean of its four
  float four(float v){ vec2 s = .5-mod(floor(gl_FragCoord.xy),2.); v += s.x*dFdx(v); return v+s.y*dFdy(v); }
  Skin layered(float kA, float kB, float melt, vec2 p, vec2 q, float tone, float t){ vec2 a = dFdx(q), b = dFdy(q); float px = sqrt(max(dot(a,a),dot(b,b))), l = four(clamp(log2(.011/max(px,1e-6))*.5,0.,5.)), i = floor(l+1e-4), f = uShow*smoothstep(.40,.95,l-i); bool first = four(melt)<.5; float m = min(first?melt:1.-melt,.5), main1 = first?kA:kB; if (uShow<.5) i = 0.;
    float z = exp2(i*2.); f *= 1.-smoothstep(0.,.15,four(m)); m = kA==kB ? 0. : .5*smoothstep(.15,.5,m);      // never both at once, so two looks are enough
    Skin s = pick(main1,p*z,q*z,tone+i*.13,t); if (f>.01||four(m)>.005) { bool deep = f>.01; float y = deep ? z*4. : z; Skin d = pick(deep?main1:first?kB:kA,p*y,q*y,deep?tone+(i+1.)*.13:tone+i*.13,t); if (deep) d.col = d.col*.75+s.col*.45; s = blend(s,d,deep?f*.85:m); } return s; }
  // one cell: its stuff and its colours come from the picture, its drawing is made here, as fine as the screen
  vec3 part(int i, vec3 u, vec3 ux, vec3 uy, float edge, float t){
    vec4 c0 = cellAt(i,0), c1 = cellAt(i,1), c2 = cellAt(i,2), hot = cellAt(i,3), mid = cellAt(i,4), low = cellAt(i,5); vec3 t2 = cross(c0.xyz,c1.xyz); vec2 q = vec2(dot(u,c1.xyz),dot(u,t2))/c0.w, qx = vec2(dot(ux,c1.xyz),dot(ux,t2))/c0.w, qy = vec2(dot(uy,c1.xyz),dot(uy,t2))/c0.w; float l = length(q), px = max(length(qx),length(qy)), id = float(i);
    float sp = t*c1.w*.35, cs = cos(sp), sn = sin(sp); mat2 M = mat2(cs,-sn,sn,cs); if (c2.w>.5) M = mat2(1.); vec2 o = M*q; vec3 c, flame = mix(mid.rgb,hot.rgb,.22)*vec3(1.08,.88,.6);
    vec3 paint = textureGrad(uArt,onArt(c2.xy+o*c2.z*min(1.,.92/max(l,.01))),M*qx*c2.z*BAND*.7,M*qy*c2.z*BAND*.7).rgb;
    float an = atan(o.y,o.x), n1 = sin(an*3.+l*7.+id)+sin(an*5.-l*11.+id*2.);
    if (c2.w<.5) { float turn = an-4.0/.66*pow(max(l-.10,0.),.91)*1.0-id, arm = .5+.5*cos(turn*2.+.25*n1), thin = .5+.5*cos(turn*6.+l*9.+.8*n1), dust = .5+.5*sin(an*17.+l*38.+3.*n1), fade = 1.-smoothstep(.03,.12,px); c = low.rgb*.55; c = mix(c,mid.rgb,smoothstep(1.15,.25,l)*(.35+.65*arm)); c = mix(c,mid.rgb*1.15,.45*fade*thin*thin*smoothstep(1.,.3,l)); c = mix(c,hot.rgb*1.15,exp(-l*l*5.)*(.55+.45*arm)); c *= 1.-.30*fade*dust*smoothstep(.15,.6,l)*(1.-arm); c = mix(c,paint,.30*smoothstep(1.,.7,l)); c += hot.rgb*exp(-l*l*38.)*(.45+.35*strong(6.)*(1.+sin(t*.9+id)));
      vec2 g = o*13., gi = floor(g), gf = fract(g)-.5; float h = fract(sin(dot(gi,vec2(12.99,78.23))+id)*43758.5), h2 = fract(h*57.3); vec2 at2 = (vec2(h2,fract(h*131.7))-.5)*.6; float w1 = max(px*13.,.02), dot1 = smoothstep(.10+.10*h2+w1,.10+.10*h2-w1,length(gf-at2))*step(.58,h)*(1.-smoothstep(.15,.5,px*13.)); c = mix(c,hot.rgb*1.35,dot1*smoothstep(1.2,.3,l)*(.55+.45*sin(t*(1.+2.*h)+h*40.)*strong(5.))); }      // a galaxy: two arms, dust, stars
    else if (c2.w<1.5) { float w1 = sin(l*15.+2.4*n1-t*.8), w2 = sin(q.y*21.+3.*sin(q.x*7.+t*.4+id)+n1); c = mix(low.rgb,hot.rgb,.42+.22*w1+.18*w2); c = mix(c,paint,.35); c = mix(c,hot.rgb*1.3,smoothstep(.75,.95,.5+.5*sin((q.x+q.y*.6)*5.+n1*.6-t*.5))*.5); c *= .75+.45*smoothstep(0.,.25,edge); flame = cellAt(i<1 ? 1 : 0,4).rgb*1.2; }      // a pane of glass, with slow weather in it
    else if (c2.w>2.5) { vec2 d9 = cellAt(i,6).xy, y9 = vec2(-d9.y,d9.x)*sign(c1.w), k9 = vec2(c0.w/(SPAN/.80)*.62); vec2 b9 = q*k9, bx = qx*k9, by = qy*k9; return warm(textureGrad(uArt,onArt(c2.xy+d9*b9.x+y9*b9.y),(d9*bx.x+y9*bx.y)*BAND*.7,(d9*by.x+y9*by.y)*BAND*.7).rgb*.70*(.45+.55*smoothstep(0.,.14,edge)),.6); }      // a floor of the picture's own machinery, deep in the dark under the parts
    else { float w0 = an+.55*l*sin(id*3.)+.10*sin(l*6.+t*.5+id), N1 = 17.+2.*floor(mod(id,4.)), v = w0/(2.*PI)*N1, k0 = mod(floor(v),N1), f1 = fract(v)*2.-1., h1 = fract(sin(k0*91.7+id*13.)*4375.5), hi1 = sqrt(max(1.-f1*f1,0.)), rib1 = .5+.5*sin(l*(46.+30.*h1)-t*(.5+h1)); vec3 tube = textureLod(uArt,onArt(vec2(-.95+.33*h1,.36-.28*fract(h1*37.7))),3.).rgb; { float g2 = dot(tube,vec3(.33)); tube = max(mix(vec3(g2),tube,1.5),0.)*(.42/max(g2,.16)); } tube *= (.03+1.10*hi1*hi1*(.75+.25*f1))*mix(1.,.72+.28*rib1,1.-smoothstep(.1,.4,px*20.)); tube += tube*.9*pow(max(1.-abs(f1-.25)*2.2,0.),4.); float run = fract(l*.8-t*.22+h1)-.5; tube *= clamp(1.+strong(6.)*.9*exp(-run*run*70.),.14,4.5);      // hoses run from the coil to the edge
      c = mix(tube*(.55+.45*smoothstep(0.,.22,edge)),paint*1.2,smoothstep(1.02,.92,l)); flame = mid.rgb; }      // a coil in its ring
    float tongue = .10+.085*abs(sin(an*9.+1.7*sin(an*4.+id)+t*.22))+.05*abs(sin(an*21.-t*.35)), w3 = max(fwidth(edge),.004), lick = smoothstep(tongue+w3,tongue-w3,edge); if (c2.w<1.5) { c *= 1.-.45*smoothstep(tongue+.16,tongue,edge)*(1.-lick); c = mix(c,flame*(.50+.42*smoothstep(tongue,.02,edge)+.16*sin(an*31.+edge*40.+2.*sin(an*9.))),lick); }      // flames lick into it from the strands
    return c; }
  vec3 built(vec2 p0, vec3 u0, float t, out bool own){ vec3 u = sway(u0,t,-1.), ux = dFdx(u0), uy = dFdy(u0); ivec2 w = whoAt(u); float a = offCell(w.x,u), b = offCell(w.y,u); int i = a<=b ? w.x : w.y; own = i>254; if (own) return vec3(0.); float ra = w.x>254 ? .12 : cellAt(w.x,0).w, rb = w.y>254 ? .12 : cellAt(w.y,0).w, e = abs(b-a)/((w.x>254 ? 2.9 : pow(ra,-.75))+(w.y>254 ? 2.9 : pow(rb,-.75)))/mix(cellAt(i,0).w,.085,.7)*.62; vec3 c = part(i,u,ux,uy,e,t);
    float f = fract(acos(clamp(u.z,-1.,1.))*4.6-t*.75+1.5*sin(atan(u.y,abs(u.x))*4.))-.5; return c*clamp(1.+strong(6.)*(.9*exp(-f*f*60.)-.17),.14,4.5); }
  vec3 picture(vec2 p0, vec3 n, float t){
    if (uBuilt>2.5) { float g9; stir(p0,t,g9); hole = g9; vec3 u9 = dirOf(p0); float m9 = .5+.5*sin(dot(u9,vec3(7.,-5.,6.))+2.*sin(dot(u9,vec3(-4.,8.,5.))+t*.3)); return (uBuilt>3.5 ? (ROOMIS>.5 ? vec3(.30,.06,.02) : vec3(.17,.022,.008)) : (ROOMIS>.5 ? strands9(u9,t) : vec3(.010,.016,.030)))*(.5+m9)*(1.-(ROOMIS>.5 ? .3 : .8)*hole); }      // a woven wall has no picture on it at all: only solid parts, and darkness behind them (owner: "remove the image skin wall")
    if (uBuilt>.5) { bool own; vec3 c9 = built(p0,dirOf(p0),t,own); if (!own) { hole = 0.; if (uBuilt<1.5) { float g9; stir(p0,t,g9); hole = g9; } c9 = warm(c9,.28+1.5*dot(c9,vec3(.33))); return c9*(1.-.8*hole)*(.97+.06*uPulse); } }
    float gap; vec2 p = stir(p0,t,gap); hole = gap; vec2 dx = dFdx(p0), dy = dFdy(p0), u = onArt(p); vec3 c = textureGrad(uArt,u,dx*BAND*.6,dy*BAND*.6).rgb; c = max(c+(c-textureGrad(uArt,u,dx*BAND*3.,dy*BAND*3.).rgb)*SHARP,c*.5); float l0 = length(p), px = max(length(dx),length(dy));
    vec4 d = texture2D(uTurns,onDeep(p)); if (d.b>0.&&max(abs(p.x),abs(p.y))<.995) { vec2 o = p-d.rg; float l = length(o)/d.b, an = t*d.a*1.5, cs = cos(an), sn = sin(an); mat2 M = mat2(cs,sn,-sn,cs); c = mix(textureGrad(uArt,onArt(d.rg+M*o),M*dx*BAND,M*dy*BAND).rgb,c,smoothstep(.82,.99,l)); }      // the round things turn
    vec4 m = texture2D(uDeep,onDeep(p)); vec2 dr = (p-vec2(0.,.12))/max(l0,.05);
    { float w = l0*5.-t*.75+2.*dr.x+3.*sin(dr.y*4.), f = fract(w)-.5; c *= clamp(1.+m.g*strong(6.)*(1.5*exp(-f*f*60.)-.28),.14,4.5); }      // light runs out along the hoses
    { float e = length((vec2(abs(p.x),p.y)-EYE)/vec2(.055,.040)); float blue = smoothstep(.02,.35,c.b-c.r); c *= clamp(1.+blue*exp(-e*e*1.2)*(.05+.30*strong(7.)*(1.+sin(t*1.3))),.14,4.5); c += vec3(.0,.16,.26)*exp(-e*1.6)*(.03+.16*strong(7.)*(.5+.5*sin(t*1.3))); }      // the eyes burn
    { float b = exp(-pow(p.x/.13,2.))*smoothstep(.55,.85,p.y); c *= max(1.+b*strong(8.)*(.35*sin(p.y*26.-t*2.4)+.25*sin(p.y*61.-t*3.7)),.15); }      // the light above it streams up
    { float tip = m.b*m.b*smoothstep(.15,.5,c.r-c.b); c *= max(1.+tip*strong(9.)*.45*sin(t*1.1+atan(abs(p.x)-.36,p.y+.72)*5.),.15); }
    if (uFall>.5) c *= 1.-.8*smoothstep(0.,1.,gap); else if (gap>0.) { float y = (p0.y-LIPS)/.05; c = mix(c,vec3(.10,.01,.06)*(1.+y)+vec3(.0,.30,.42)*exp(-pow((p0.x)/.05,2.)-y*y*3.)*(.5+.5*sin(t*1.3)),gap); }
    const float E = .006; vec2 slope = vec2(textureLod(uDeep,onDeep(p+vec2(E,0.)),1.).r-textureLod(uDeep,onDeep(p-vec2(E,0.)),1.).r,textureLod(uDeep,onDeep(p+vec2(0.,E)),1.).r-textureLod(uDeep,onDeep(p-vec2(0.,E)),1.).r)/(2.*E); vec3 fn = normalize(vec3(-slope*.30,1.)); float s0 = dot(fn,normalize(vec3(.8*sin(t*.31),.5,.8)));      // a light that wanders over it
    return c*clamp(1.+.30*uAlive*(s0-.8),.8,1.15)*(.97+.06*uPulse)*mix(1.,.8,smoothstep(3.5,11.,length(slope))); }      // the picture has its own light in it: ours only plays over that
  void main(){ if (uShow>.5 && (gl_FrontFacing ? 1. : -1.)*vHand*uSide<0.) discard;
    if (OPENW>.5 && OPENW<1.5 && uShow>.5 && uFall<.5) { int f9 = int(vFace+.5); float l9 = length(vEyeL); if (still(vPlace)<.5 && l9<.68 && still(vPlace^(1<<f9))>.5) discard; if (still(vPlace)>.5 && l9>.69 && l9<.97 && dot(FACE[f9],vEyeL/l9)>.8) discard; }      /* option A (owner, 2026-12-15): the wall between the room you stand in and a face room is open, from both sides */
    bool woven9 = ROOMIS>1.5 && uBuilt>2.5 && uShow>.5 && uFall<.5 && length(vEyeL)<.68 && still(vPlace)<.5 && still(vPlace^(1<<int(vFace+.5)))>.5;      /* owner, 2026-12-15: "the face room is not a room right now its still an overlay - it needs to be the actual room itself - and you need to do it in a way that doesnt create the black": the wall a plain room shares with a face room is that face room's own woven wall, solid, on this side too. Only for the room you stand in: a room's name repeats far off */
#ifdef DBGW
    if (woven9) { gl_FragColor = vec4(1.,0.,1.,1.); return; }
#endif
    uTime = tick(vClock,vD)+vSlow.x; dev = vDev; float conW = fwidth(length(vL)*13.-uTime*.22);      /* here at the start: taken at the end, after the discards, it was wrong along the seams between walls and left dotted lines (2026-12-14) */ plainFar = vPlainFar; vec4 W = who4(vName,uShow*four(vSlow.y));
    vec2 u = vU; float r = length(u), th = atan(u.y,u.x+1e-7), t = uTime, w = 2.*PI/5., wedge = abs(mod(th+w*.5,w)-w*.5);
    vec2 k = r*vec2(cos(wedge),sin(wedge));    // folded so both sides of every seam agree
    vec3 v = normalize(vV), n = normalize(vN), facet = cross(dFdx(vL),dFdy(vL)); float fl = length(facet); if (fl>1e-12) { facet /= fl; if (dot(facet,vL)>0.) facet = -facet; n = normalize(mix(n,facet,vCut*.92)); }
    if (uTell>.5&&uBuilt>2.5) { gl_FragColor = vec4(0.,1.,0.,1.); return; }      // for the test voids() only
    if (uBuilt>2.5&&vD<1.6*uAside) discard;      // behind woven cables there is nothing but dark, so as you push in it clears out of the way and you see the cables of the rooms beyond
    // walls do not shut you out or snap past you: they part like water round where you are
    float part = 9.; if (uShow>.5 && vD<.4) { part = vD-.20-.035*sin(vL.x*31.+t*1.3)*sin(vL.y*27.-t)*sin(vL.z*29.+t*.7)-.03*sin(th*5.+r*30.-t*2.); if (part<0.) discard; }
    
    int A = int(W.x), B = int(W.y); float melt = clamp(W.z*1.7-.7*length(vL)*1.2+.12*sin(vL.x*9.+vL.y*11.-t)*sin(PI*W.z),0.,1.); melt = melt*melt*(3.-2.*melt);
    float tone = length(vL)*.9+.10*sin(t*.31+r*4.)*uShow+mix(toneOf(A),toneOf(B),melt)+vMood*.06+vFace*.05*(1.-uBulge), strength = most(3.5), tide = uShow*.17*min(strength,TIDE9)*vSlow.z, past = min(max(strength-.34,0.),3.6), sA = wallOf(A), sB = wallOf(B); if (sA==sB && uShow>.5) sB = mod(sA+3.,8.);
    tone += tide;      // the colours run on over the walls in tides, wider the longer you stay
    float depth = log(.10+vS)*1.0; depth = (depth+2.302585)/2.397895;             // 0 at the opening, 1 at the seam
    float grow = 1.+.5*smoothstep(.2,1.,vHeat)*uRelief;
    float deep = max(.66874-dot(FACE[int(vFace+.5)],vL),0.)*uShow; vec2 p = vec2(wedge/(2.*PI)*20., depth*8.+deep*22.), q = k*(19.*grow)*(1.+deep*2.6/max(r,.12));      // patterns follow the real length of the surface, so a doorway's tube is not a smear
    #ifdef FAR
    { float riot = mix(stray(A,2.),stray(B,2.),melt), ring = .40; vec2 k1 = k*9.; q = q+vec2(sin(k1.y*1.1+t*.83),cos(k1.x*1.3-t*.71))*(.92+.50*most(5.)); p.y -= t*.42; Skin s = pick(melt<.5?sA:sB,p,q,tone,t*2.3); s.col = mix(s.col,spec(tone+.04*sin(t*.3+r*6.))*(.22+.30*dot(s.col,vec3(.33))),.5*(1.-riot));
      { float l9 = dot(s.col,vec3(.33)); s.col = mix(s.col,spec(tone+s.h*.35)*(.10+1.25*l9),clamp(.34*past,0.,RAIN9)); } vec3 live = shade(s,n,v,tone); float lit = exp(-pow(length(vL)/.66,4.)*1.1)*(.35+.65*max(dot(n,-normalize(vL)),0.))*1.35+.19+.20*min(past,1.9); vec3 glow = mix(vec3(1.,.50,.30),spec(mix(toneOf(A),toneOf(B),melt)+tide),.45);
      gl_FragColor = vec4(fog(live*(lit*(.86+.50*uPulse))*mix(vec3(1.),glow*1.6,.55)+s.col*s.glow*(.14+.22*min(past,2.1)),vD,vFade),1.); return; }
    #endif
    float va = woven9 ? 1. : visaged(A)*plainFar, vb = woven9 ? 1. : visaged(B)*plainFar, mask1 = 0., lum1 = 0., hem1 = 0.; vec3 seen = vec3(0.); if (uShow>.5 && va+vb>0.) { vec3 u0 = normalize(vL); vec2 z = artOf(u0*vFaceR); mask1 = mix(va,vb,melt)*met(length(vEyeL)); float rim1 = uFall>.5||uBuilt>2.5&&ROOMIS>.5 ? 1. : 1.-smoothstep(.85,2.15,length(z)*SPAN+.07*sin(t*.6+vL.x*17.)+.07*sin(vL.y*23.-t*.5)); hem1 = uFall>.5||uBuilt>2.5&&ROOMIS>.5 ? 0. : mask1*(1.-smoothstep(.95,2.5,length(z)*SPAN)); if (mask1*rim1>.002) { wider = widen(vEyeL,vFaceR[2]); seen = picture(z,n,t); if (uFall>.5&&(hole>.5||(vSolid>.5&&uBuilt<2.5&&length(z)<.85))) discard; seen *= ribs(z); lum1 = dot(seen,vec3(.33)); mask1 *= smoothstep(0.,.45,rim1*1.5-.5+(lum1-.10)*2.2*(1.-rim1)*min(rim1*4.,1.)); seen = mix(seen,(.25+spec(tone+lum1*.5))*lum1*1.5,.8*smoothstep(.35,1.,1.-rim1)); } else mask1 = 0.;      // towards its rim the picture comes apart into the wall, its brightest strands last
      if (mask1>.985) { gl_FragColor = vec4(fog(seen+(part<.05&&uBuilt<2.5 ? spec(tone+part*9.)*pow(1.-part/.05,2.)*.16 : vec3(0.)),vD,vFade),1.); return; } }
    // Nothing on a wall keeps still: patterns pour out of the openings, swirl, swell, and other patterns break through in drifting patches
    float go = uShow, tw = t*(1.+1.3*go); vec2 k0 = k*9.; vec2 sw = vec2(sin(k0.y*1.1+t*.83)+.6*sin(k0.x*1.9-t*.61+k0.y), cos(k0.x*1.3-t*.71)+.6*sin(k0.y*2.1+t*.97)); 
    q = q*(1.+.22*go*sin(t*.37+r*5.))+sw*(.92+.50*most(5.))*go; p += vec2(.30*sin(t*.41+depth*5.)+.16*sw.x, -t*.42+.28*sw.y)*go;
    float riot = mix(stray(A,2.),stray(B,2.),melt), plainer = uShow*(1.-riot);
    float patchy = sin(k0.x*1.7+t*.47+sw.y)*sin(k0.y*1.5-t*.39+sw.x)+.5*sin(r*13.-t*.9), young = W.w; melt = max(melt, go*.92*riot*smoothstep(.30,.62,patchy)*smoothstep(.0,.2,young)); melt = clamp(melt,0.,1.);
    Skin s; s.col = vec3(0.); s.h = 0.; s.metal = 0.; s.glow = 0.; if (uPat>0.) s = layered(sA,sB,melt,p,q,tone,tw);      // a bare room costs nothing extra
    // the true form of the room, at every pixel: its own slope for the light, and its arches, columns and crystals as things of their own
    // Slopes are taken between neighbouring pixels, so never inside a branch that the pixel next door may not share: there the card answers with rubbish, and it showed as dotted lines (2026-12-14)
    float side9 = four(melt), own = 0., crease = 0., free = 0., in9 = 0.; vec3 u0 = normalize(vL), p9 = vL; if (uShow>.5 && vCut>.3 && mask1<.99 && vD<2.25 && uFall<.5) { int fc = int(vFace+.5), m9 = four(vEven.w)>0. ? vPlace : vPlace^(1<<fc); u0 = normalize(vEven.xyz); float pf = shapeFar(vD), t9 = clockOf(m9,vEven.xyz), c9 = .61/max(dot(FACE[fc],u0),.2); vec3 W9 = moldOf(m9); bool one = W9.z<.5; float x9 = leaning(int(one ? W9.x : W9.y),tumble(t9)*u0,c9,pf,t9);      /* the shape of whichever of the two rooms pulls harder here, pixel by pixel */
        own = limb; free = smoothstep(.02,.12,abs(x9))*smoothstep(.3,.8,vCut)*(1.-mask1)*smoothstep(0.,.22,abs(W9.z-.5)); p9 = u0*c9*(m9==vPlace ? 1.-x9 : 1.+x9); in9 = m9==vPlace ? 1. : 2.; }
    else if (uShow>.5 && vCut>.3 && mask1<.99 && vD<3.2) { mat3 T = tumble(t); bool one = side9<.5; int a0 = one ? A : B; if ((one ? va : vb)<.97) { int fc = int(vFace+.5);
        float h0 = form(a0,u0,T*u0,fc,t); own = limb; float cut = .985*.66874/max(dot(FACE[fc],u0),.2); free = (1.-smoothstep(cut-.02,cut+.01,h0))*smoothstep(.3,.8,vCut)*(1.-mask1)*smoothstep(0.,.22,abs(melt-.5)); p9 = u0*h0; in9 = one ? 1. : 2.; } }
    vec3 nt = cross(dFdx(p9),dFdy(p9)); free *= (1.-smoothstep(.3,1.,fwidth(own)))*step(fwidth(in9),.01);      // the slope comes from the pixels beside it: working the shape out twice more cost a sixth of the picture (2026-12-14)
    if (in9>0.) { if (free>.004&&dot(nt,nt)>0.) { nt = normalize(nt); if (dot(nt,u0)>0.) nt = -nt; nt = normalize(mix(nt,-u0,smoothstep(.45,.1,-dot(nt,u0)))); n = normalize(mix(n,nt,.9*free)); }
        own *= free; crease = 4.*own*(1.-own);
        vec3 pale = spec(tone+.47); s.col = mix(s.col*(1.-.45*free),s.col*.50+pale*(.35+.25*dot(s.col,vec3(.33))),own)*(1.-.75*crease); s.h *= 1.-.6*own; s.glow = mix(s.glow,s.glow*.5,free); }
    vec3 hem = part<.05 ? spec(tone+part*9.)*pow(1.-part/.05,2.)*.16 : vec3(0.);

    s.col = mix(s.col,spec(tone+.04*sin(t*.3+r*6.))*(.22+.30*dot(s.col,vec3(.33))),.50*plainer*(1.-vShut*0.)); s.h *= 1.-.4*plainer;      // an ordinary wall is quiet: one colour, its drawing faint

    // petals at the heart of each wall, or a collar of eyelets round each opening
    float ring = mix(.44, .40, uDoor), edge = smoothstep(ring-.012,ring+.012,vS);
    float wear = mix(sA>2.5&&sA<3.5||sA>6.5?.0:.85, sB>2.5&&sB<3.5||sB>6.5?.0:.85, melt)*(1.-.75*uShow)*(1.-mask1);
    if (wear>.004 && edge<.999) { Skin c = collar(vec2(wedge/(2.*PI)*(vS<ring*.52 ? 20. : 30.), vS/ring*2.+ (vS<ring*.52 ? 0. : 3.)-t*.5*go), tone, tw); s = blend(s, blend(c,s,edge), wear); }

    // raised chrome molecules: seven-sided cells, three to a corner
    float foot = fwidth(r);
    if (uRelief>0. && uShow<.5 && foot<.03 && mask1<.99) {      // only before the breakthrough: past it there is nothing like a honeycomb anywhere

      float g = 2.6, rho = atanh(min(r,.97))*g; vec2 z = k/max(r,1e-5)*tanh(rho*.5); { vec2 b = uShow*(.30+.14*sin(t*.23))*vec2(cos(t*.19+vFace),sin(t*.27+vFace)), nu = z+b, de2 = vec2(1.+dot(b,z), b.x*z.y-b.y*z.x); z = vec2(dot(nu,de2), nu.y*de2.x-nu.x*de2.y)/dot(de2,de2); } const float P7=.44879895, CA=2.01219, R2=3.04891; float layer=0.;
      for (int i=0;i<10;i++){ float a=atan(z.y,z.x+1e-7); a=abs(mod(a+P7,2.*P7)-P7); z=length(z)*vec2(cos(a),sin(a)); vec2 c2=z-vec2(CA,0.); float d=dot(c2,c2); if(d>=R2) break; z=vec2(CA,0.)+c2*R2/d; layer+=1.; }
      float zz=dot(z,z), de=abs(length(z-vec2(CA,0.))-sqrt(R2))*2./(1.-zz); vec2 vx=vec2(.27092,.13047); float dv=length(z-vx)*2./(1.-zz);
      float some = smoothstep(-.25,.35, sin(layer*2.4+vMood*1.9+.6+t*.45*uShow)), tube = max(1.-de/.085, 1.-dv/.17), raised = sqrt(clamp(tube,0.,1.))*some*uRelief*edge*(1.-wear*0.)*(1.-smoothstep(.015,.03,foot))*(1.-mask1);
      float on = smoothstep(.0,.25,raised); s.h = mix(s.h, .5+raised*1.4, on); s.metal = mix(s.metal,1.,on); s.glow *= 1.-on;
      s.col *= 1.-(1.-mask1)*.55*some*edge*uRelief*(1.-on)*smoothstep(.30,.0,de);
    }
    float lip = (1.-smoothstep(.035,.06,vS))*uDoor; s.metal = max(s.metal,lip); s.h = mix(s.h, sqrt(max(1.-vS*vS/.0036,0.)), lip);

    // the walls watch: lids part here and there, and every iris turns to you
    vec3 dx = dFdx(vL), dy = dFdy(vL), tv = v-n*dot(n,v); float xx = dot(dx,dx), yy = dot(dy,dy), xy = dot(dx,dy), det = max(xx*yy-xy*xy,1e-20); vec2 ab = vec2(dot(tv,dx)*yy-dot(tv,dy)*xy, dot(tv,dy)*xx-dot(tv,dx)*xy)/det, look = ab.x*dFdx(u)+ab.y*dFdy(u); look *= .045/max(length(look),.6);
    // each eye roams round its opening, rolls, blinks, glances about and changes its own form: almond, round, slit, star
    float way = mod(vFace,2.)<.5 ? 1. : -1., te = th+way*(t*.15+.25*sin(t*.31+vFace)), sec = mod(floor((te+w*.5)/w),5.), hs = fract(sin(sec*12.99+vFace*78.2+vMood*37.7)*4375.85), along = mod(te+w*.5,w)-w*.5;
    float ew = .105*(1.+.30*sin(t*.61+hs*30.)), blink = 1.-exp(-pow((fract(t*.16+hs*3.)-.5)*26.,2.)), open = uShow*step(mix(.90,.35,riot),hs)*smoothstep(-.35,.35,sin(t*.27+hs*40.))*blink*(1.-smoothstep(.80,.95,vS))*(1.-smoothstep(.0,.3,mask1));
    vec2 ec = vec2(along*r, r-.50-.055*sin(t*.47+hs*20.));
    if (open>.01 && length(ec)<ew*1.7) {
      float cs = cos(th-along), sn = sin(th-along), ro = .75*sin(t*.39+hs*17.), cr = cos(ro), sr = sin(ro); mat2 roll = mat2(cr,sr,-sr,cr); ec = roll*ec;
      vec2 at = roll*vec2(-sn*look.x+cs*look.y, cs*look.x+sn*look.y)+.020*vec2(sin(t*1.1+hs*50.)+sin(t*.43+hs*9.),.6*cos(t*.9+hs*31.));
      float round1 = .5+.5*sin(t*.35+hs*12.), lid = ew*mix(.50,1.0,round1)*open*(1.-pow(abs(ec.x)/(ew*1.2),mix(1.5,2.6,round1)))*(1.+.10*sin(ec.x*70.+t*2.)), e = lid-abs(ec.y), fe = max(fwidth(ec.y),1e-4), in1 = smoothstep(-fe,fe,e);
      vec2 ei = ec-at; float l = length(ei), ea = atan(ei.y,ei.x+1e-6), R = .050*(1.+.22*sin(t*.8+hs*8.)), form = sin(t*.29+hs*26.);
      float slit = length(ei*vec2(1.+2.2*max(form,0.),1.-.35*max(form,0.))), star = l*(1.+.45*max(-form,0.)*cos(ea*5.+t*.7)), pu = .017*(1.+.5*sin(t*1.2+hs*14.));
      vec3 ir = mix(vec3(1.,.28,.03),spec(tone+.1+t*.03+hs),.50)*(.4+.8*(.5+.5*sin(ea*9.+40.*l*sin(t*.3+hs)*3.-t*1.6)))*smoothstep(R*1.25,R*.55,l)*(.75+.5*(.5+.5*sin(l*170.-t*3.)));
      vec3 ey = mix(vec3(.30,.20,.17)*(.4+.6*smoothstep(0.,.05,e))*(.8+.35*sin(ec.x*90.+9.*sin(ec.y*60.+t)-t)),ir,smoothstep(R+fe,R*.88,l)); ey *= smoothstep(pu,pu+fe*2.+.002,max(slit,star*step(form,0.)));
      s.col = mix(s.col,ey,in1); s.glow = mix(s.glow,.75,in1); s.metal *= 1.-in1; s.h = mix(s.h,.8,in1); s.col *= 1.-.85*exp(-e*e/(.00006+fe*fe)); }
    { float lg = log(vS+.015)*1.6+t*.45, g1 = fract(lg)-.5, g2 = fract(lg*.5+.3)-.5, th1 = (1.-smoothstep(.05,.34,vS))*uShow; s.col += spec(tone+.2+vS)*(exp(-g1*g1*170.)*.55+exp(-g2*g2*60.)*.28)*th1*(.35+.65*riot); s.glow = max(s.glow,.6*th1); }
    n = bump(n,vL,s.h,.030*(1.-smoothstep(.01,.05,foot)));
    if (past>0.&&uShow>.5) { float l9 = dot(s.col,vec3(.33)); s.col = mix(s.col,spec(tone+s.h*.35)*(.10+1.25*l9),clamp(.34*past,0.,RAIN9)*(1.-s.metal)); }      // its drawing takes on every colour there is, line by line
    vec3 live = shade(s,n,v,tone);
    // only the creature gives light here: it falls off towards the corners and beats slowly
    float lit = exp(-pow(length(vL)/.66,4.)*1.1)*(.35+.65*max(dot(n,-normalize(vL)),0.))*1.35*(1.+.45*dot(n,vFaceR[1]))+.19+.20*min(past,1.9), body = mix(toneOf(A),toneOf(B),melt)+tide; vec3 glow = mix(vec3(1.,.50,.30),spec(body),.45);
    float con = length(vL)*13.-t*.22, cl = abs(fract(con)-.5), cw = conW+1e-4; vec3 burn = mix(vec3(1.,.30,.08),spec(body+.05),.45)*(exp(-cl*cl/(.0008+cw*cw))*.55+.10*exp(-cl*9.))*smoothstep(.15,.6,vCut)*(1.-smoothstep(.2,.7,cw))*(1.-mask1)*(.75+.5*uPulse)*mix(stray(A,1.),stray(B,1.),melt)*.8*(1.+.5*extra());      // lines of equal distance, like a map: they show what shape the room is
    live = mix(live, burn+live*(lit*(.86+.50*uPulse))*mix(vec3(1.),glow*1.6,.55)+s.col*s.glow*(.14+.22*min(past,2.1)), uShow); if (hem1>0.) { float lw = dot(live,vec3(.33)); live = mix(live,(live*.35+lw*uGlow*4.1)*(1.-.35*hem1),.85*hem1*hem1); mask1 = clamp(mask1+(lum1-lw)*5.*mask1*(1.-mask1),0.,1.); } live = mix(live,seen,mask1);      // near the picture the room takes on its colours, the hoses take on the room's, and the brighter of the two lies on top

    // an ordinary room to begin with
    vec3 toL = uUp*.5-vL; float lamp = max(dot(normalize(vN),normalize(toL)),0.)/(.55+1.6*dot(toL,toL)); vec3 plain = vec3(.74,.70,.63);
    if (vUp<-.9) { float b = fract(u.x*6.5); plain = vec3(.46,.30,.18)*(.82+.18*sin(floor(u.x*6.5)*12.9))*(.45+.55*smoothstep(0.,.04,min(b,1.-b))); }
    plain *= (.20+1.05*lamp)*(.66+.34*smoothstep(0.,.12,1.-vS)); if (vUp>.9) plain = mix(plain,vec3(1.,.95,.84),1.-smoothstep(.17,.175,r));
    float grey = dot(plain,vec3(.3,.6,.1)); plain = mix(mix(vec3(grey),plain,.55)*.72,(plain-.04)*1.28,uSharp);
    float bloom = smoothstep(0.,.25,uPat*1.45-r*.6-.2*(.5+.5*cos(5.*th)));       // it spreads from each wall's centre
    vec3 col = mix(plain,live,bloom);
    gl_FragColor = vec4(uC<.5 ? col : fog(col+hem,vD,vFade),1.);
  }`;

// The edge of hyperbolic space. Every point on it is folded back through the twelve mirrors for ever, so detail never ends.
export const rimVertex = '#define WALLCAP\n' + common + `varying vec3 vB; uniform float uGrowRim; void main(){ vB = position; gl_Position = projectionMatrix*curve(uView*vec4(position*uGrowRim,1.)); }`;
export const rimFragment = '#define WALLCAP\n' + common + rooms + skin + `
  varying vec3 vB; uniform float uFilm, uDev;
  void main(){ uTime = uNow; dev = uDev; vec3 b = normalize(vB); float px = max(length(fwidth(b)),1e-5), size = 1., lum = 1.; vec3 col = vec3(0.); const float g = 1.618034, CH = 1.3449971, SH = .8994537; vec3 wh = who(uMask); float tone = mix(toneOf(int(wh.x)),toneOf(int(wh.y)),wh.z);
    for (int i=0;i<13;i++){ vec3 a = abs(b), sg = sign(b+1e-9), d; float x = a.y+g*a.z, y = a.x+g*a.y, z = a.z+g*a.x; d = x>y&&x>z ? vec3(0.,1.,g) : y>z ? vec3(1.,g,0.) : vec3(g,0.,1.); d = d*sg/1.902113;
      float h = CH*dot(d,b)-SH; float wd = 1.+2.*h*SH; b = (b-2.*h*CH*d)/wd; b = normalize(b); size *= wd; float keep = 1.-smoothstep(.10,.45,px*size); if (keep<=0.) break;
      float ring = exp(-h*h*900.), op1 = .03*sin(uTime*.7+float(i)*2.1), eye = smoothstep(.335+op1,.40+op1,h), slit = smoothstep(.425+op1*.6,.4385+op1*.6,h); vec3 hue = mix(spec(tone+float(i)*.11),vec3(1.,.16,.05),.45);
      col += keep*lum*(hue*ring*.55+hue*eye*(1.-slit)*.35*(.6+.4*sin(uTime*.6+float(i)*1.7))); col *= 1.-slit*keep*.9; lum *= .80; }
    float alpha = uFilm; col *= .55+.5*uPulse; if (alpha<.004) discard; gl_FragColor = vec4(mix(col*.45,col,alpha<1.?1.:.55)+HAZE*.4,alpha); }`;

// Shared by everything that belongs to a being: where it stands, who it is now, who it is becoming.
export const frame = rooms + `
  uniform float uOnly9, uKeep9, uTell9, uHeads9, uCrowdFar9;      // tests: uOnly9 1 draws only the beings of the room you stand in (wallprobe.mjs); ?wallkeep=0 lets heads past the walls as before, to prove the test sees it
  const vec3 FACE[12] = vec3[12](${dirs.map(d => `vec3(${d.map(x => x.toFixed(8)).join(',')})`).join(',')});
` + sheet + `
  const vec3 HEART = vec3(0.,.15,-.05); const float SIZE = .1728;       // the universe it carries sits here; that point is the middle of the room
  uniform vec4 uCast[50];      // which of the 25 sculptures is playing each of the 200 parts; the script in cast.js keeps changing it, but never a part you can see
  float part200(float n){ int i = int(n); return n+200.*uCast[i>>2][i&3]; }
  // How a being behaves in its room (owner, 2026-12-14): some follow you, some avoid you, chase you, run from you; some hang upside down, spin, turn about an axis of their own, float about;
  // some change faster or slower than their room, some come two or three at a time, some are two beings fused. Which: one of twelve, fixed for the room. How much: bell odds (mild common, wild rare),
  // growing with the minutes and the slider (most). The same sums in main.js (ways9): change both. Only where the being stands is eased away as you come to the one in your own room, so going into it stays exact.
  float twin = 0.;      // 0 the being itself, 1 to 69 the crowd round it (rows main.js adds, room.x + k/128)
  struct Ways { vec3 shift; mat3 Q; vec3 morph; float scale; };
  mat3 turn9(vec3 a, float t){ float c = cos(t), s = sin(t), k = 1.-c; return mat3(c+a.x*a.x*k,a.x*a.y*k+a.z*s,a.x*a.z*k-a.y*s, a.x*a.y*k-a.z*s,c+a.y*a.y*k,a.y*a.z*k+a.x*s, a.x*a.z*k+a.y*s,a.y*a.z*k-a.x*s,c+a.z*a.z*k); }
  float crowd9(int m, int k, float amp9){ if (uCrowd>-.5) return uCrowd; float x = float((m*73+(m>>3)*37+(m>>7)*11)%997)/997.; if (k==10) x = .5+.5*x; return 19.49*pow(x,20./(1.+3.*most(1.))); }      // how many others, up to 69 (owner, 2026-12-14: "even at 0%, 20 heads can still be in a room ... the probability of seeing it is low", "change the 20 to like 70"): every room may have a crowd; the stronger, the likelier a big one. The same sum as crowd9 in main.js
  uniform vec4 uShift9;      // where the being of the room you stand in stands, worked out in main.js for the ways that need a memory (in your face, guard, creeps): xyz in that room, w its room plus one
  Ways ways(int m, vec3 eye, float fill){
    Ways w; w.shift = vec3(0.); w.Q = mat3(1.); w.scale = 1.; w.morph = who(m); if (uFall>.5) return w;      // the falling face rooms keep theirs as it is
    int k = uWay>-.5 ? int(uWay) : (m*29+(m>>6)*13+(m>>9)*5)%15; if (uWay<-.5&&k>=12) k += 2;      /* ways 12 (in your face) and 13 (guards the door) are out (owner, 2026-12-15: "for now remove the one thats always in your face", then "remove the entities gaurding doors"); ?way=12 still shows it. The same in main.js */ float s9 = abs(float(step4(m*11+(m>>3)*7)+step4((m*13+(m>>5)*3)>>2))-4.)*.25, amp9 = (.15+s9)*most(1.), lim = .26, n9 = float(m&255), r = length(eye);
    vec3 dir = r>1e-4 ? eye/r : vec3(0.,0.,1.), sd = cross(vec3(0.,1.,0.),dir); sd = length(sd)>1e-3 ? normalize(sd) : vec3(1.,0.,0.); float near9 = smoothstep(.9,.25,r), gate = smoothstep(1.6,2.6,r/(SIZE*max(fill,.05))-.58);
    vec3 sh = vec3(0.);
    if (k==0) sh = dir*clamp(r-.24,0.,min(amp9*.32,lim));                                                    // follows you, keeping a little off
    else if (k==1) sh = sd*min(amp9*.30,lim)*(.5+.5*near9);                                                    // steps aside, out of your way
    else if (k==2) sh = dir*clamp(r-.20,0.,min(amp9*.40,lim))*(.55+.45*sin(uTime*.9+n9));                      // comes at you, lunge after lunge
    else if (k==3) sh = -dir*min(amp9*.32,lim)*(.5+.5*near9);                                                   // runs from you
    else if (k==4) w.Q = turn9(vec3(0.,0.,1.),PI*min(amp9*1.2,1.));                                             // upside down, or on its way there
    else if (k==5) w.Q = turn9(vec3(0.,1.,0.),uSpin*(.4+.8*s9));                                               // spins
    else if (k==6) w.Q = turn9(normalize(vec3(float(m%7)-3.,float((m>>3)%5)-2.,float((m>>6)%7)-3.)+vec3(.01,.02,.03)),uSpin*(.3+.6*s9));      // turns about an axis of its own
    else if (k==7) sh = clamp(vec3(bell(uTime*.23,n9),bell(uTime*.19,n9+3.)*.8,bell(uTime*.17,n9+7.))*2.,-1.,1.)*min(amp9*.30,lim);      // floats about
    else if (k==8) w.morph = who4(m,PACE[step4(m*7+(m>>4)*5+(m>>8)*3)]*(.5+s9)*uMorphUp).xyz;                    // changes faster than its room
    else if (k==9) w.morph = who4(m,-PACE[step4(m*7+(m>>4)*5+(m>>8)*3)]*(.4+.6*s9)*uMorphDown).xyz;              // slower
    float str9 = clamp((.35+s9)*(.7+.6*min(most(1.),3.)),0.,3.); bool mine9 = m==int(uShift9.w+.5)-1 && twin<.5;      /* the new ways (owner, 2026-12-15): how strong by the bell (s9), from the first minute and at 0%, growing with the minutes and the slider. The same sum as str9 in main.js */
    if (k>=12&&k<=14&&mine9) { lim = .58; sh = uShift9.xyz; gate = 1.; }      // in your face, guard, creeps: main.js remembers where it is and steers you into it the same way
    else if (k==12) { lim = .58; sh = dir*min(r*.6,.5)*min(str9,1.); }      // in your face: from next door it already leans at you
    else if (k==13) { lim = .58; sh = (dir+sd*.35*max(1.-str9,0.))*.56*smoothstep(.3,.7,r); gate = 1.; }      // guards its room: stands in the doorway you come to, so coming in takes you into it; a weak guard leaves a gap at one side
    else if (k==14) sh = dir*.08;      // creeps up on you once you are in its room and not looking
    else if (k==15) { lim = .58; vec3 up9 = cross(dir,sd); float a9 = uSpin*(1.2+1.4*s9)+n9; sh = eye+(.20+.12*min(str9,1.))*(cos(a9)*sd+sin(a9)*up9); }      // circles round you
    else if (k==16) { lim = .58; sh = -eye*min(.5+.4*str9,.95); }      // mirrors you: stands where you would be if the room were turned inside out, and moves as you move
    else if (k==11) { vec4 w4 = who4(m,0.); w.morph.z = mix(w.morph.z,.5,(1.-pow(abs(2.*w4.w-1.),6.))*min(amp9*1.5,1.)); }      // two beings fused into one, letting go only as the next comes
    if (k!=10||twin<.5) sh *= gate;
    float c9 = crowd9(m,k,amp9), sM = mix(1.,min(min(1./(1.+.06*c9),.60),.42*.9*sqrt(12.566/max(c9,1.))/.66),smoothstep(0.,1.,c9)); w.scale = sM;      /* a crowd, one to twenty (owner, 2026-12-14: "floating around in the room in different spots", "scale the room up", "force field around them so they can't intersect with each other"): each smaller as more come, so the room feels bigger (big9 in main.js) and none ever touches another */
    if (c9>0.&&!(k>=12&&k<=14&&mine9)) sh *= 1.-smoothstep(0.,1.,c9);      // with others round it, the middle one keeps to the middle
    if (twin>.5) { float y9 = (1.-2.*(twin-.5)/max(c9,1.))*.8, a9 = twin*2.39996+n9*.37; w.scale = sM*smoothstep(twin-.5,twin,c9); sh = vec3(sqrt(1.-y9*y9)*cos(a9),y9,sqrt(1.-y9*y9)*sin(a9))*.42+vec3(bell(uTime*.21,n9+twin*3.),bell(uTime*.17,n9+twin*5.+1.)*.8,bell(uTime*.19,n9+twin*7.+2.))*.03; w.Q = mat3(1.); }      // each its own place on a ball round the middle one, as far apart as they can be, floating a little
    float l = length(sh); if (l>lim&&twin<.5) sh *= lim/l; w.shift = sh; return w; }
  bool tell9 = false;
  vec4 keep9(mat4 E4, vec3 p, int room){ vec4 at = E4*vec4(p,1.); mat4 G = fetch(room), VG = uView*G; vec4 c = VG*vec4(0.,0.,0.,1.); mat4 A = mat4(swirl(away4(c)))*VG; vec4 q = inverse(A)*at; vec3 k = q.xyz/q.w; float l = length(k); vec3 u = l>1e-4 ? k/l : vec3(0.,0.,1.); int f = 0; float d = -1.; for (int i=0;i<12;i++) { float d1 = dot(FACE[i],u); if (d1>d) { d = d1; f = i; } } float reach = dot(shared(u*WALL/max(d,.2),f,0,shapeFar(away4(c))),u); if (uKeep9>.5&&l>reach*.985) { at = A*vec4(u*reach*.985*q.w,q.w); l = reach*.985; } tell9 = l>reach; return at; }      // owner, 2026-12-15: "make sure it can never penetrate the wall EVER": every point of a head (body, limbs, figures, hair, crowns, carvings) is held inside its room's wall sheet, found in that point's own direction; tell9 says it is past (wallprobe.mjs)
  bool stand(int room, int mask, bool turn, out mat4 E, out vec3 eyeB, out vec3 morph, out float fade, out vec3 eyeIn){
    if (uOnly9>1.5||uOnly9>.5&&room!=0) return false; mat4 G = fetch(room); int m = named(mask); float fill = fills(m,roomClock); vec4 e = back(G,uEye), ei = back(G,uEyeIn); if (e.w<.02) return false; vec3 eye = e.xyz/e.w; eyeIn = ei.xyz/ei.w; float away = acosh(max(ei.w,1.)), grow = uShow*(1.-smoothstep(uHeads9-.35,uHeads9,away)); uTime += -1.15*min(away,4.5)*uOdd;
    // it stands upright in your view and faces you, a moment late when you move round it
    vec4 mid = uView*G*vec4(0.,0.,0.,1.); float off = away4(mid); mat3 B = swirl(off); vec4 ue = back(G,uBack*vec4(transpose(B)*uUp9,0.));
    float own1 = alone(who4(m,-7.*twin).xyz); if (own1<.01) return false; Ways w9 = ways(m,eye,fill); if (twin>.5) w9.scale *= 1.-smoothstep(uCrowdFar9-.3,uCrowdFar9,away); if (w9.scale<.01) return false;
    if (uFall<.5&&uKeep9>.5) { float R9 = 2.2*SIZE*fill*own1*w9.scale*max(grow,1e-3)*(1.+.012*uPulse)*(1.+.45*uOdd*clamp(off-1.,0.,1.6)), l9 = length(w9.shift); vec3 u9 = l9>1e-4 ? w9.shift/l9 : vec3(0.,0.,1.); int f9 = 0; float d9 = -1.; for (int i=0;i<12;i++) { float d = dot(FACE[i],u9); if (d>d9) { d9 = d; f9 = i; } } vec3 F9 = u9*WALL/max(d9,.2); float reach9 = dot(shared(F9,f9,m,shapeFar(away)),u9)*.97, room9 = max(reach9-R9,0.); if (l9>room9) w9.shift = u9*room9; if (R9>reach9) w9.scale *= reach9/R9; }
    vec3 rel = eye-w9.shift;      /* owner, 2026-12-15: "the entites are reppelled by wallls - no part of the entity can every cross the wall barrier": where it would reach past its room's wall (the sheet as it bends just then), it is pushed back in; 2.2 sizes is the bust from its middle to its furthest part */      /* nobody floats in a face room: by the room's own beat, also for the others that come with one */
    vec3 f = normalize(rel+uFwd*1e-5), U = ue.xyz*e.w-e.xyz*ue.w; U -= f*dot(U,f); U = length(U)>1e-5 ? normalize(U) : normalize(cross(f,vec3(.31,.2,.9))); vec3 X = cross(U,f); if (!turn) f = f*cos(uLag)-X*sin(uLag);
    mat3 R = mat3(cross(U,f),U,f)*w9.Q; morph = w9.morph; float size = SIZE*fill*own1*w9.scale*max(grow,1e-3)*(1.+.012*uPulse)*(1.+.45*uOdd*clamp(off-1.,0.,1.6));       // reverse perspective: they loom with distance and shrink to their true size as you come
   
    E = mat4(B)*uView*G*mat4(vec4(R[0]*size,0.),vec4(R[1]*size,0.),vec4(R[2]*size,0.),vec4(w9.shift-(R*HEART)*size,1.)); eyeB = transpose(R)*rel/size+HEART; eyeIn = transpose(R)*eyeIn; fade = 1.; morph.x = part200(morph.x); morph.y = part200(morph.y); return grow>.02; }
  vec3 placed(vec3 q){ return (q-HEART)*SIZE; }`;

export const bodyVertex = common + frame + PLAY + `
#ifdef COARSE
  const float WIDER = 1.10;
#else
  const float WIDER = 1.;
#endif
  uniform highp sampler2D uCoats; attribute vec4 room; varying vec3 vPos; flat varying mat4 vE4; flat varying vec3 vEye, vMorph; flat varying float vFade;
  flat varying vec3 vEyeIn; flat varying float vT; flat varying vec4 vHead, vLids, vLift, vLook, vMore, vGaze, vBody, vER, vEL; void main(){ uTime = uNow+room.z; dev = room.w; twin = floor(fract(room.x)*128.+.5); roomClock = room.z; bool ok = stand(int(room.x),int(room.y),false,vE4,vEye,vMorph,vFade,vEyeIn); vT = uTime; if (!ok||texelFetch(uCoats,ivec2(6,int(vMorph.x)/200),0).x>8.5||texelFetch(uCoats,ivec2(6,int(vMorph.y)/200),0).x>8.5) { gl_Position=vec4(2.,2.,2.,1.); return; }      // a moving figure (figures.js) draws itself
  { Act a = playing(vMorph,vT,int(room.x)==0); vHead = a.head; vLids = a.face; vLift = a.lift; vLook = a.look; vMore = a.more; vGaze = a.gaze; vBody = a.body; vBody.z += .95*vEye.x/(length(vEye.xz)+.25)*a.lift.w; vER = reach(vMorph,a.h[0],a.h[1],a.h[2]); vEL = reach(vMorph,a.h[4],a.h[5],a.h[6]); } vPos = position*WIDER; gl_Position = projectionMatrix*keep9(vE4,vPos,int(room.x)); if (uTell9>.5&&uTell9<1.5&&!tell9) gl_Position = vec4(2.,2.,2.,1.); }`;
export const bodyFragment = READ => common + frame + skin + HIDES + `
  flat varying vec4 vHead, vLids, vLift, vLook, vMore, vGaze, vBody, vER, vEL;
  float WIDE = 0.;      // how wide this ray is where the creature stands: a thick ray must not slip past a thin finger
` + READ + `
  uniform mat4 projectionMatrix; uniform sampler2D uThrough; uniform highp sampler2D uAhead; uniform float uRough; uniform vec2 uPixels; uniform float uHole; uniform vec2 uPart;
#ifdef COARSE
  const float WIDER = 1.10;
#else
  const float WIDER = 1.;
#endif
  flat varying vec3 vEyeIn; flat varying float vT;
  varying vec3 vPos; flat varying mat4 vE4; flat varying vec3 vEye, vMorph; flat varying float vFade;
  vec3 gEyeAt;
  float change(vec3 p){ float k = vMorph.z; if (k<=0.) return 0.; if (k>=1.) return 1.; return smoothstep(0.,1.,k*1.9-.45+.42*sin(p.y*2.1+3.*sin(sqrt(p.x*p.x+.02)*1.7+uTime*.3))*sin(3.14159*k)); }   // a tide, not a fade
  vec3 melt(vec3 p){ if (vMorph.z<=0.||vMorph.z>=1.) return p; float w = sin(3.14159*vMorph.z), t = uTime, x = sqrt(p.x*p.x+.02); p.xy += w*.11*vec2(p.x/x*sin(p.y*4.+t*1.1),cos(x*5.-t)); float r = length(p.xy); p *= 1.+w*.07*sin(r*7.-t*2.2); p.z += w*.10*sin(p.y*3.+x*4.+t); return p; }
  vec3 calm(vec3 p){ vec3 q = still(p); float tw = (.62*vEye.x/(length(vEye.xz)+.25)*(1.-gLift.w)+gHead.z)*smoothstep(gMouth.x-.64*gMouth.z,gMouth.x+.1,q.y); if (tw!=0.) { float tc = cos(tw), ts = sin(tw); q.xz = vec2(tc*q.x-ts*q.z,ts*q.x+tc*q.z); } return melt(q); }    // the head follows you; the body does not
  vec4 flesh(vec3 p){ vec3 q = calm(p); float k = change(p); vec4 a, b; if (k<.999) a = readBeing(vMorph.x,q); if (k>.001) b = readBeing(vMorph.y,q); if (k<=.001) return a; if (k>=.999) return b;
    vec4 c = mix(a,b,k); float u = min(a.x+k*.55,b.x+(1.-k)*.55); c.x = min(c.x,u)-.03*sin(3.14159*k); return c; }
  float hole(vec3 p){ if (uHole<=0.) return -9.; float w = .045*sin(p.y*13.+uTime)*sin(p.x*11.-uTime*.7)*sin(p.z*12.); return uHole>0. ? uHole-length(p-gEyeAt)+w*min(uHole,.5) : -9.; }      // the skin parts where you come close
  vec4 whole(vec3 p){ vec4 s = flesh(p); if (gSee0||gSee1) { float d = shoulderA(p); if (d<s.x+.17) { float w = clamp(.5+.5*(d-s.x)/.17,0.,1.); s = vec4(sminA(s.x,d,.17),s.yzw*w); } }
    if (gSeeMouth) { s.x = -sminA(-s.x,mouthA(p),.025); float g = tongueA(p); if (g<s.x) s = vec4(g,0.,0.,0.); } return s; }
  vec4 body(vec3 p){ vec4 s = whole(p); float h = hole(p); if (h>s.x) { s.y = 0.; s.z = 0.; } s.x = max(s.x,h); return s; }
  void main(){ uTime = vT;
    vec3 ro = vEye, rd = normalize(vPos-vEye), inv = 1./(rd+vec3(1e-7)), A = (BLO*WIDER-ro)*inv, B = (BHI*WIDER-ro)*inv, lo = min(A,B), hi = max(A,B);
    float t = max(max(lo.x,max(lo.y,lo.z)),.04), end = min(hi.x,min(hi.y,hi.z)); float face = dot(vPos-ro,rd); if (end<=t || face<.5*(max(max(lo.x,max(lo.y,lo.z)),0.)+end)) discard;  /* every other room is a mirror image, so sides are told apart here, not by winding */ vec4 s4; bool hit = false;
    vec4 c0 = projectionMatrix*vE4*vec4(ro,1.), c1 = projectionMatrix*vE4*vec4(rd,0.); float px = max(length(dFdx(rd)),length(dFdy(rd))); 
#ifndef COARSE
    px = min(px,.02);
#endif
         // px: how wide one pixel is, for each unit of way
#ifndef COARSE
    if (uRough>0.) { float d = texelFetch(uAhead,ivec2(gl_FragCoord.xy/uRough),0).r; if (d>=1.) discard; d = d*2.-1.; float at = (d*c0.w-c0.z)/(c1.z-d*c1.w); if (at>t&&at<1e4) t = at; if (t>end) discard; }
#endif
    act(vMorph); vec3 ro0 = ro, rd0 = rd; { vec3 o = gBase; ro = (ro-o-vec3(0.,vBody.w,0.))*gBody+o; rd = rd*gBody; } gEyeAt = ro; WIDE = px*1.6*min(length(ro),end)+.01; aimed(ro,rd); if (uHole>.1) t = max(t,uHole-.07);      // the opening is round and you are in the middle of it: nothing to meet before its edge. The whole creature leans, sways and bounces: the ray is turned the other way instead
#ifdef COARSE
    
    // rough pass: one thick ray for a whole block of pixels; it stops where anything could begin
    for (int i=0;i<64;i++){ s4 = body(ro+rd*t); if (s4.x*.8<px*1.15*t+.004) { hit = true; break; } t += max((s4.x*.8-px*.9*t)*.9,.02); if (t>end) break; }
    if (!hit&&t>end) discard; t = max(t-px*1.2*t-.03,.0); vec4 cq = c0+c1*t; gl_FragDepth = clamp(.5+.5*cq.z/cq.w,0.,1.); gl_FragColor = vec4(1.); return; }
#else
    // One loop does it all, so the creature is measured at a single place in the program: walk up to the skin (step 0), settle on it (1), then feel round it for the slope (2 to 4)
    float best = 1e3, tb = t, cover = 1.; int stage = 0; float open = 1., lightIn = 1.; const vec3 SUN = vec3(.291,.746,.599); vec3 p = ro, n0 = vec3(0.,0.,1.), slope = vec3(0.); vec2 h = vec2(0.); bool near1 = true;
    for (int i=0;i<84;i++){ vec3 q = stage==0 ? ro+rd*t : stage==1 ? p : stage<5 ? p+(stage==2 ? h.xyy : stage==3 ? h.yxy : h.yyx) : stage==5 ? p+n0*.055 : stage==6 ? p+n0*.19 : p+n0*.035+SUN*(stage==7 ? .085 : stage==8 ? .21 : .46); vec4 s = body(q);
      if (stage==0) { if (s.x<.0015+px*(.6+.03*float(i))*t) { t += s.x*.9; stage = 1; } else { if (s.x/t<best) { best = s.x/t; tb = t; } t += s.x>.16 ? min(s.x*.88,.8) : max(s.x*.74,.004+px*.6*t); if (t>end||i>62) { cover = 1.-(best/max(px,1e-5)-.4)/1.1; if (cover<.12) { near1 = false; break; } t = tb; stage = 1; } } p = ro+rd*t; }
      else if (stage==1) { s4 = s; { vec4 F = uFineAt[int(vMorph.z<.5?vMorph.x:vMorph.y)/200]; h.x = max(F.w>0. ? mix(.045,.008,smoothstep(-1.22,-1.02,(calm(p).y-F.x)/F.z)) : .020,px*t); } stage = 2; } else if (stage==2) { slope.x = s.x; stage = 3; } else if (stage==3) { slope.y = s.x; stage = 4; } else if (stage==4) { slope.z = s.x; n0 = normalize(slope-s4.x+1e-6); stage = 5; if (px*t>.030) break; }
      else if (stage==5) { open = clamp(s.x/.047,0.,1.); stage = 6; } else if (stage==6) { open *= .35+.65*clamp(s.x/.150,0.,1.); stage = dot(n0,SUN)>0. ? 7 : 10; if (stage==10) break; }      // how much of the sky it sees, then whether anything stands in its light
      else if (stage==7) { lightIn = smoothstep(-.010,.040,s.x); stage = 8; } else if (stage==8) { lightIn *= smoothstep(-.015,.075,s.x); stage = 9; } else { lightIn *= smoothstep(-.02,.13,s.x); break; } }
    if (!near1) discard; vec3 n = normalize(slope-s4.x+1e-6), v = -rd; bool inside = false; float skin1 = 9.; if (uHole>0.) { skin1 = whole(p).x; inside = hole(p)>skin1; }
    vec3 pOut = ro0+rd0*t; vec4 vp = vE4*vec4(pOut,1.), cp = projectionMatrix*vp; gl_FragDepth = clamp(.5+.5*cp.z/cp.w,0.,1.);
    vec3 o = calm(p); float lick = smoothstep(.02,.0,tongueA(p));
    float k = change(p), x = sqrt(o.x*o.x+.0025), tA = texelFetch(uCoats,ivec2(6,int(vMorph.x)/200),0).y, tB = texelFetch(uCoats,ivec2(6,int(vMorph.y)/200),0).y, tone = mix(tA,tB,k)+o.y*.12, tt = uTime, a = atan(x,o.z+.45)/PI; vec2 c = vec2(a*17.,o.y*6.5); c += vec2(.45*sin(c.y*.8+tt*.9),-tt*.55+.45*sin(c.x*.7-tt*.7));
    float lean1 = clamp(dot(n,v),.30,1.), away = px*t/lean1; int cA = int(vMorph.x)/200, cB = int(vMorph.y)/200, cN = k<.5 ? cA : cB; vec3 smooth1 = n;
    float bare = 0., smooth2 = 0.; { vec2 u = vec2(abs(o.x)-(gEye.x<.01 ? 0. : gEye.x),o.y-gEye.y)/max(gEye.z,.03), m = vec2(o.x,o.y-gMouth.x)/max(gMouth.z,.1); bare = step(0.,o.z)*max(smoothstep(1.75,1.25,length(u*vec2(1.,1.25))),smoothstep(.27,.19,length(m*vec2(1.,1.5)))); bare = max(bare,step(0.,o.z)*smoothstep(.13,.08,abs(m.x))*smoothstep(.0,.06,m.y)*smoothstep(.40,.30,m.y));  smooth2 = step(0.,o.z)*smoothstep(1.25,.75,length((m-vec2(0.,-.005))/vec2(.17,.075))); }      // the net leaves the eyes, the nose and the mouth free
    if (uFineAt[cN].w>0.) { vec2 f = (o.xy-vec2(0.,mix(gEye.y,gMouth.x,.55)))/(gMouth.z*vec2(.52,.72)); float face1 = step(0.,o.z)*smoothstep(1.15,.45,length(f)); smooth2 = max(smooth2*.75,.52*face1); }      // on a real face the engraving is lighter, so you see the person
    Hide s = hideAt(cN,s4.z,o,n,away,tone,tt,vec2(bare,smooth2)); if (k>.01&&k<.99&&cA!=cB) { Hide o2 = hideAt(k<.5?cB:cA,s4.z,o,n,away,tone,tt,vec2(bare,smooth2)); float u = k<.5?k:1.-k; s.col = mix(s.col,o2.col,u); s.h = mix(s.h,o2.h,u); s.gloss = mix(s.gloss,o2.gloss,u); s.metal = mix(s.metal,o2.metal,u); s.soft = mix(s.soft,o2.soft,u); s.glow = mix(s.glow,o2.glow,u); }
    { vec3 dx = dFdx(rd), dy = dFdy(rd); float nd = min(dot(rd,n),-.12); dx = (dx-rd*dot(dx,n)/nd)*t; dy = (dy-rd*dot(dy,n)/nd)*t; float off = max(length(dFdx(p)-dx)/length(dx),length(dFdy(p)-dy)/length(dy));      // grooves, but only where the pixel next door lies on the same skin
      vec3 r1 = cross(dy,n), r2 = cross(n,dx); float det = dot(dx,r1), lim = away*70.; vec3 g = sign(det)*(clamp(dFdx(s.h),-lim,lim)*r1+clamp(dFdy(s.h),-lim,lim)*r2), k1 = abs(det)*n-.0115*(1.-smoothstep(.03,.12,away*2.))*(1.-smoothstep(.5,1.2,off))*g; if (dot(k1,k1)>0.) n = normalize(k1); }
    float form = (.15+.85*max(dot(smooth1,vec3(.291,.746,.599)),0.)*lightIn)*(.4+.6*open); vec3 col = lit(s,n,v,open,lightIn,tone); if (uFineAt[cN].w>0.) col *= .42+.95*form;      // a real face is read by its light and shadow, not by its pattern
    if (inside) { float lip = smoothstep(-.05,0.,skin1); gl_FragColor = vec4(texture2D(uThrough,min(gl_FragCoord.xy/uPixels*uPart,uPart-.002)).rgb+spec(tone+.1)*lip*lip*lip*(.35+.3*uPulse),cover); return; }      // behind the skin there is only hyperspace
    // lids: the skin comes down over the eye, a fold above it and a dark line where it ends. Happy eyes are pushed up from below.
    float e = s4.y, slit = 0.; { vec2 u = vec2(abs(o.x)-gEye.x,o.y-gEye.y)/gEye.zw; if (gEye.x<.01) u.x = o.x/gEye.z; float shut = o.x>=0. ? gFace.x : gFace.y; if (gEye.x<.01) shut = min(gFace.x,gFace.y); shut = max(shut,0.); vec2 look2 = gGaze.xy*vec2(o.x>=0.||gEye.x<.01 ? 1. : -1.,1.); float on1 = (1.-smoothstep(1.15,1.45,abs(u.x)))*(1.-smoothstep(1.3,1.7,abs(u.y)))*smoothstep(-.15,.1,o.z), low = -.42+.22*u.x*u.x, top = mix(1.35,low,shut)-.35*u.x*u.x*(1.-shut), bot = mix(-1.35,low,max(shut,.0)); bot = max(bot,mix(-1.35,-.62+.3*u.x*u.x,clamp(o.x>=0. ? gLook.x : gLook.y,0.,1.)*(1.-shut))); top -= .30*(max(-gMore.x,0.)*smoothstep(1.2,-.6,u.x)+.8*max(gMore.x,0.)*smoothstep(-.4,1.2,u.x))*(1.-max(shut,0.)); float seen = smoothstep(-.06,.06,top-u.y)*smoothstep(-.06,.06,u.y-bot);
      if (gShut>.5) { float al = smoothstep(1.,.86,length(u*vec2(1.,1.15))), r = length((u-vec2(0.,-.08)-look2*vec2(.42,.34))*vec2(gEye.z/gEye.w,1.)); if (shut<.97) { e = mix(e,max(.06,1.-r*.98),al*seen*on1); s4.w *= 1.-seen*on1; } }      // a sleeper's eye was never sculpted: it is painted when it opens
      else { if (uFineAt[cN].w<=0.&&e>.04&&dot(look2,look2)>.0004) { vec3 at = o-vec3(gGaze.xy*gEye.zw*vec2(.46,.38)*(gEye.x<.01 ? .6 : 1.),0.); float e2 = readBeing(k<.5 ? vMorph.x : vMorph.y,at).y; e = max(e2,.07); } e *= mix(1.,seen,on1); s4.w *= mix(1.,max(seen,.04),on1); }
      slit = on1*step(.02,shut)*exp(-pow((u.y-top)*9.,2.))*smoothstep(1.2,.9,abs(u.x)); col *= 1.-.85*slit*shut; col += s.col*.5*on1*shut*smoothstep(.0,.9,u.y-top)*smoothstep(1.5,.6,u.y); }
    // inside the mouth: dark and wet, two rows of teeth, a glow far down
    float cav = mouthA(p); if (cav<.03&&lick<.5) { vec3 m = (o-vec3(0.,gMouth.xy))/gMouth.z; float J = gMouth.w*gJaw, y0 = (p.y-gMouth.x)/gMouth.z, deep1 = smoothstep(.022,.0,cav)*smoothstep(.17,.11,m.z); vec3 wet = vec3(.16,.012,.016)*(.15+.6*form)+spec(tone+.1)*.22*smoothstep(-.06,-.16,m.z); float down = gFace.z*2.2*m.x*m.x-y0, row = 1.-smoothstep(J*.56+.010,J*.56+.018,down)+.85*smoothstep(J*.88,J*.92,down)*step(.09,J), gap = smoothstep(.0,.16,abs(fract(m.x*19.+.5)-.5)); wet = mix(wet,vec3(.72,.63,.46)*(.18+.75*form)*(.25+.75*gap),clamp(row,0.,1.)); col = mix(col,wet,deep1); col *= 1.-.75*smoothstep(.045,.012,cav)*(1.-deep1); }
    if (e>.015) {                // a real eye, lit from within: the ringed iris of fibres burns and its light spills over the whites
      vec4 E3 = texelFetch(uCoats,ivec2(2,cN),0), E4b = texelFetch(uCoats,ivec2(3,cN),0), E5 = texelFetch(uCoats,ivec2(4,cN),0); float dark = step(3.5,E3.w), kind = E3.w-4.*dark, R = E4b.w, r = 1.-e, ball = uFineAt[cN].w, big1 = clamp(.34+.06*sin(tt*.8+tone*9.)+.10*max(-min(gFace.x,gFace.y),0.),.2,.6);
      vec2 u = (vec2(abs(o.x)-(gEye.x<.01 ? 0. : gEye.x),o.y-gEye.y))/max(gEye.z,1e-3); if (ball>0.) { u -= gGaze.xy*vec2(o.x>=0. ? .30 : -.30,.16)-vec2(0.,.05); r = length(u)*gEye.z/ball; } float an = atan(u.y,u.x), q1 = r/R, fib = noise3(vec3(cos(an)*9.,sin(an)*9.,q1*2.+tone*7.-tt*.2)), fib2 = noise3(vec3(cos(an)*26.,sin(an)*26.,q1*1.5)); float pr = kind<.5 ? q1 : kind<1.5 ? length(vec2(u.x/R*3.6,u.y/R*.80)) : length(vec2(u.x/R*.85,u.y/R*2.7)); float edge = clamp(px*t/max(gEye.z*R,1e-3)*1.5,.03,.5);
      vec3 fire = E5.rgb, white = mix(vec3(.50,.46,.52)*(.15+.8*form),vec3(.012,.010,.014),dark); vec3 ir = fire*(.35+.95*fib+.45*fib2)*mix(1.5,.6,smoothstep(.35,.95,q1)); ir *= 1.-.80*smoothstep(.86,1.,q1); vec3 ey = mix(ir*(.45+.55*form)+fire*(.35+.65*E5.w)*(.5+.6*fib)*smoothstep(1.,.4,q1),white+fire*.30*smoothstep(2.2,1.,q1),smoothstep(1.-edge*.5,1.+edge*.5,q1)); ey = mix(vec3(.002)+fire*.03,ey,smoothstep(big1-edge*.5,big1+edge*.5,pr));
      float under = smoothstep(1.1,-.3,(o.y-gEye.y)/max(gEye.w,1e-3)); ey *= mix(.45,1.,under); vec3 sn = normalize(vec3(u*.9,1.)); float glint = pow(max(dot(reflect(-v,normalize(mix(smooth1,sn,.6))),normalize(vec3(.25,.60,.75))),0.),110.); ey += vec3(1.)*glint*1.2; col = mix(col,ey,ball>0. ? smoothstep(.35,.65,e) : smoothstep(.015,.05,e)); }
    else { vec2 u = (vec2(abs(o.x)-(gEye.x<.01 ? 0. : gEye.x),o.y-gEye.y))/max(gEye.zw,vec2(1e-3)); col += texelFetch(uCoats,ivec2(4,cN),0).rgb*.16*exp(-dot(u,u)*.9)*smoothstep(0.,.2,o.z); }      // and a little over the lids
    // blood in the face, or out of it; tears running from both eyes and shining
    { float fc = smoothstep(gNeck-.1,gNeck+.3,o.y)*smoothstep(-.5,.1,o.z)*(1.-smoothstep(.02,.08,e));
      if (gMore.w>.02) { float u = gEye.x<.01 ? o.x/gEye.z*1.6 : (abs(o.x)-gEye.x)/gEye.z, y = (gEye.y-gEye.w*.75-o.y)/gMouth.z, run = gMore.w*1.15; if (y>-.02&&y<run&&o.z>-.15) { float sd = o.x<0. ? 3. : 0., wob = .35*sin(y*7.+sd)+.18*sin(y*17.+sd*2.), ln = exp(-pow((u-wob)*mix(3.6,2.6,y),2.)), bead = pow(.5+.5*sin(y*23.-tt*5.5+sd),4.); ln *= smoothstep(-.02,.05,y)*smoothstep(run,run-.2,y); col = mix(col,col*.55+vec3(.35,.62,.85)*(.18+.85*form)+vec3(1.)*bead*.55,clamp(ln*(.55+.6*bead),0.,1.)*min(gMore.w*1.6,1.)); } } }
    if (lick>.01) { vec3 q2 = (o-vec3(0.,gMouth.xy))/gMouth.z; col = mix(col,vec3(.85,.12,.20)*(.25+1.05*form)*(1.-.45*exp(-pow(q2.x*28.,2.)))+vec3(1.)*pow(max(dot(reflect(-v,n),normalize(vec3(.2,.8,.5))),0.),24.)*.5,lick); }
    col = mix(col, mix(vec3(1.,.62,.30),spec(tone+.3),.35)*(1.25+.25*sin(tt*1.3)), clamp(s4.w,0.,1.));
    float w = sin(PI*vMorph.z); col += spec(tone+p.y*.3)*w*.35*(1.-smoothstep(.0,.25,abs(k-.5)));        // the seam where one becomes the other
    col *= 1.12; gl_FragColor = vec4(fog(col,apart(vEyeIn,placed(pOut)),vFade),cover);
  }
#endif
`;

// Arms and hands: see limbs.js. Everything is measured in the creature's own space, then leans and sways with its body
export const limbVertex = common + frame + PLAY + BEND + `
  uniform highp sampler2D uCoats; attribute vec4 room; attribute vec3 part; uniform int uFrom; varying vec3 vPos, vN; varying vec3 vOn, vTurn; varying vec2 vWas; varying float vAway; flat varying vec3 vEye, vMorph; flat varying float vFade, vT;
  void main(){ gl_Position = vec4(2.,2.,2.,1.); if (gl_InstanceID<uFrom) return; uTime = uNow+room.z; dev = room.w; twin = floor(fract(room.x)*128.+.5); roomClock = room.z; mat4 E4; vec3 eyeIn; bool ok = stand(int(room.x),int(room.y),false,E4,vEye,vMorph,vFade,eyeIn); vT = uTime; if (!ok||texelFetch(uCoats,ivec2(6,int(vMorph.x)/200),0).x>8.5||texelFetch(uCoats,ivec2(6,int(vMorph.y)/200),0).x>8.5) return;
    int A = (int(vMorph.x)/200)*4, B = (int(vMorph.y)/200)*4; float k = vMorph.z; vec4 a1 = uRig[A+3], b1 = uRig[B+3], m = mix(uRig[A+1],uRig[B+1],k); if (a1.w<.01) a1.xyz = b1.xyz; if (b1.w<.01) b1.xyz = a1.xyz; vec4 arm = mix(a1,b1,k); if (arm.w<.02) return;
    Act a = playing(vMorph,vT,int(room.x)==0); a.body.z += .95*vEye.x/(length(vEye.xz)+.25)*a.lift.w; int q = part.z>0. ? 0 : 4; vec4 h0 = a.h[q], h1 = a.h[q+1], h2 = a.h[q+2]; vec3 E = reach(vMorph,h0,h1,h2).xyz, W = h0.xyz, Y = h1.xyz, Z = h2.xyz, p, n; float sc = m.z, w = arm.w*sc, size = .88*sc*smoothstep(0.,.45,arm.w);
    if (part.x>5.5) { vec3 d, S = arm.xyz, side1 = cross(E-S,W-E); side1 = length(side1)<1e-3 ? vec3(0.,0.,1.) : normalize(side1); p = armAt(part.y,S,E,W,Y,size,d); d = normalize(d); vec3 u = cross(side1,d); u = length(u)<.1 ? normalize(cross(Z,d)) : normalize(u); vec3 v = cross(d,u);
      float t = part.y, r = mix(.150,.172,smoothstep(0.,.18,t))-.048*smoothstep(.20,.44,t)+.030*smoothstep(.46,.62,t)-.066*smoothstep(.62,.90,t); r = mix(r*w,.086*size,smoothstep(.80,.97,t)); n = u*position.x+v*position.y; p += n*r; vOn = vec3(position.x*.17,-t*1.7,position.y*.17); vTurn = vec3(position.x,0.,position.y); vWas = vec2(t*2.1,0.); }
    else { p = position; n = normal; vOn = vec3(p.x*.9,-1.7-p.y*.9,p.z*.9); vTurn = normal; vWas = vec2(2.1+p.y*.9,p.x*.9); bendHand(p,n,part.xy,a.h[q+3],h0.w,h1.w); mat3 M = mat3(cross(Y,Z),Y,Z); p = W+M*p*size; n = M*n; }
    if (part.z<0.) { p.x = -p.x; n.x = -n.x; } vec3 o = vec3(0.,-1.9,-.1); mat3 G = turnAll(a.body.xyz); p = G*(p-o)+o+vec3(0.,a.body.w,0.); n = G*n; vPos = p; vN = n; vec4 at = keep9(E4,p,int(room.x)); vAway = apart(eyeIn,placed(p)); gl_Position = projectionMatrix*at; if (uTell9>.5&&uTell9<1.5&&!tell9) gl_Position = vec4(2.,2.,2.,1.); }`;
export const limbFragment = common + frame + skin + HIDES + `
  uniform float uHole; varying vec3 vPos, vN; varying vec3 vOn, vTurn; varying vec2 vWas; varying float vAway; flat varying vec3 vEye, vMorph; flat varying float vFade, vT;
  void main(){ uTime = vT; vec3 p = vPos, rd = normalize(p-vEye), v = -rd, n = normalize(vN); if (uHole>0.&&length(p-vEye)<uHole) discard; if (dot(n,v)<0.) n = normalize(n-v*dot(n,v)*1.02);
    float k = vMorph.z, tt = uTime, tA = texelFetch(uCoats,ivec2(6,int(vMorph.x)/200),0).y, tB = texelFetch(uCoats,ivec2(6,int(vMorph.y)/200),0).y, tone = mix(tA,tB,smoothstep(0.,1.,k))+(vWas.x-1.4)*.12; int cA = int(vMorph.x)/200, cB = int(vMorph.y)/200; float away = max(length(fwidth(p))*.7,1e-5); Hide s = hideAt(k<.5?cA:cB,0.,vOn,vTurn,away,tone,tt,vec2(0.)); if (k>.01&&k<.99&&cA!=cB) { Hide o2 = hideAt(k<.5?cB:cA,0.,vOn,vTurn,away,tone,tt,vec2(0.)); float u = k<.5?k:1.-k; s.col = mix(s.col,o2.col,u); s.h = mix(s.h,o2.h,u); s.gloss = mix(s.gloss,o2.gloss,u); s.metal = mix(s.metal,o2.metal,u); }
    { vec3 dx = dFdx(p), dy = dFdy(p), r1 = cross(dy,n), r2 = cross(n,dx); float det = dot(dx,r1), lim = length(dx)*70.; vec3 g = sign(det)*(clamp(dFdx(s.h),-lim,lim)*r1+clamp(dFdy(s.h),-lim,lim)*r2), k1 = abs(det)*n-.0115*(1.-smoothstep(.03,.12,away*2.))*smoothstep(.10,.35,dot(n,v))*g; if (dot(k1,k1)>0.) n = normalize(k1); }
    vec3 col = lit(s,n,v,.85,smoothstep(-.1,.3,n.y+.35*n.z+.2),tone);
    gl_FragColor = vec4(fog(col*1.12,vAway,vFade),1.); }`;

export const screenVertex = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
// The broad light of the scene on 24 by 24 points, taken by hand so that a broken pixel counts for nothing (the card's own shrinking spreads one into a whole square)
export const broadFragment = `
  uniform vec2 uWhole; uniform sampler2D uNow; varying vec2 vUv;
  void main(){ vec3 sum = vec3(0.); float n = 0.; for (int y=0;y<8;y++) for (int x=0;x<8;x++){ vec3 c = textureLod(uNow,clamp(vUv+(vec2(float(x),float(y))-3.5)/8./24.*1.5,0.,.998)*uWhole,0.).rgb; if (c.r>=0.&&c.g>=0.&&c.b>=0.&&c.r<50.&&c.g<50.&&c.b<50.) { sum += min(c,vec3(2.)); n += 1.; } } gl_FragColor = vec4(sum/max(n,1.),1.); }`;
// A slow memory of that light (never of what was shown, so it cannot feed on itself)
export const heldFragment = `
  uniform sampler2D uNow, uLast; uniform float uKeep; varying vec2 vUv;
  void main(){ vec3 is = texture2D(uNow,vUv).rgb, was = texture2D(uLast,vUv).rgb; for (int i=0;i<3;i++) if (!(was[i]>=0.&&was[i]<9.)) was[i]=is[i]; gl_FragColor = vec4(mix(is,was,uKeep),1.); }`;
// The light trail is a soft glow, so it is worked out on a picture a sixteenth the size and only added at the very end (2026-12-14: at full size it was one whole extra picture, for something that is soft by nature).
// smallFragment: this picture, small. trailFragment: the same with the glow that bright things leave where it is darker now
export const smallFragment = `
  uniform sampler2D uNow; varying vec2 vUv;
  void main(){ vec2 e = 1./vec2(textureSize(uNow,0)); vec3 sum = vec3(0.); for (int i=0;i<4;i++) { vec3 c = textureLod(uNow,vUv+e*vec2(i<2 ? -1. : 1.,(i&1)<1 ? -1. : 1.),0.).rgb; for (int j=0;j<3;j++) if (!(c[j]>=0.&&c[j]<8.)) c[j] = 0.; sum += c; } gl_FragColor = vec4(sum*.25,1.); }`;
export const trailFragment = `
  uniform sampler2D uNow, uLast; uniform float uKeep, uTime; varying vec2 vUv;
  void main(){ vec2 c = vUv-.5, b = vUv+c*(-.006-.003*sin(uTime*.5))+.0012*vec2(sin(c.y*14.+uTime),cos(c.x*14.-uTime)); vec3 is = textureLod(uNow,vUv,0.).rgb, was = textureLod(uLast,b,0.).rgb; for (int i=0;i<3;i++) if (!(was[i]>=0.&&was[i]<8.)) was[i] = is[i]; was = mix(was,was.gbr,.035); gl_FragColor = vec4(is+max(was-is,0.)*uKeep,1.); }`;
export const copyFragment = `
  uniform sampler2D uNow; void main(){ gl_FragColor = texelFetch(uNow,ivec2(gl_FragCoord.xy),0); }`;
export const growFragment = `
  uniform sampler2D uNow; varying vec2 vUv;
  vec3 tap(ivec2 p, ivec2 top){ vec3 c = max(texelFetch(uNow,clamp(p,ivec2(0),top),0).rgb,0.); return c/(1.+max(c.r,max(c.g,c.b))); }
  float lum(vec3 c){ return c.g+.5*(c.r+c.b); }
  // which way an edge runs near one pixel, and how clear it is
  void lean4(inout vec2 dir, inout float len, float w, float a, float b, float c, float d, float e){ float dc = d-c, cb = c-b, lx = max(abs(dc),abs(cb)), dx = d-b; dir.x += dx*w; lx = clamp(abs(dx)/max(lx,1e-4),0.,1.); len += lx*lx*w; float ec = e-c, ca = c-a, ly = max(abs(ec),abs(ca)), dy = e-a; dir.y += dy*w; ly = clamp(abs(dy)/max(ly,1e-4),0.,1.); len += ly*ly*w; }
  void add(inout vec3 sum, inout float all, vec2 o, vec2 dir, vec2 len, float lob, float clp, vec3 c){ vec2 v = vec2(dot(o,dir),dot(o,vec2(-dir.y,dir.x)))*len; float d2 = min(dot(v,v),clp), wb = .4*d2-1., wa = lob*d2-1.; wb *= wb; wa *= wa; wb = 1.5625*wb-.5625; float w = wb*wa; sum += c*w; all += w; }
  void main(){ ivec2 sz = textureSize(uNow,0), top = sz-1; vec2 pp = vUv*vec2(sz)-.5, fp = floor(pp); ivec2 o = ivec2(fp); pp -= fp;
    vec3 b = tap(o+ivec2(0,-1),top), c = tap(o+ivec2(1,-1),top), e = tap(o+ivec2(-1,0),top), f = tap(o,top), g = tap(o+ivec2(1,0),top), h = tap(o+ivec2(2,0),top), i = tap(o+ivec2(-1,1),top), j = tap(o+ivec2(0,1),top), k = tap(o+ivec2(1,1),top), l = tap(o+ivec2(2,1),top), n = tap(o+ivec2(0,2),top), q = tap(o+ivec2(1,2),top);
    float bL = lum(b), cL = lum(c), eL = lum(e), fL = lum(f), gL = lum(g), hL = lum(h), iL = lum(i), jL = lum(j), kL = lum(k), lL = lum(l), nL = lum(n), qL = lum(q); vec2 dir = vec2(0.); float len = 0.;
    lean4(dir,len,(1.-pp.x)*(1.-pp.y),bL,eL,fL,gL,jL); lean4(dir,len,pp.x*(1.-pp.y),cL,fL,gL,hL,kL); lean4(dir,len,(1.-pp.x)*pp.y,fL,iL,jL,kL,nL); lean4(dir,len,pp.x*pp.y,gL,jL,kL,lL,qL);
    float dr = dot(dir,dir); dir = dr<3e-5 ? vec2(1.,0.) : dir*inversesqrt(dr); len *= .5; len *= len; float st = 1./max(abs(dir.x),abs(dir.y)); vec2 l2 = vec2(1.+(st-1.)*len,1.-.5*len); float lob = .5-.29*len, clp = 1./lob; vec3 sum = vec3(0.); float all = 0.;
    add(sum,all,vec2(0.,-1.)-pp,dir,l2,lob,clp,b); add(sum,all,vec2(1.,-1.)-pp,dir,l2,lob,clp,c); add(sum,all,vec2(-1.,1.)-pp,dir,l2,lob,clp,i); add(sum,all,vec2(0.,1.)-pp,dir,l2,lob,clp,j); add(sum,all,-pp,dir,l2,lob,clp,f); add(sum,all,vec2(-1.,0.)-pp,dir,l2,lob,clp,e);
    add(sum,all,vec2(1.,1.)-pp,dir,l2,lob,clp,k); add(sum,all,vec2(2.,1.)-pp,dir,l2,lob,clp,l); add(sum,all,vec2(2.,0.)-pp,dir,l2,lob,clp,h); add(sum,all,vec2(1.,0.)-pp,dir,l2,lob,clp,g); add(sum,all,vec2(1.,2.)-pp,dir,l2,lob,clp,q); add(sum,all,vec2(0.,2.)-pp,dir,l2,lob,clp,n);
    vec3 r = clamp(sum/all,min(min(f,g),min(j,k)),max(max(f,g),max(j,k))); gl_FragColor = vec4(r/max(1.-max(r.r,max(r.g,r.b)),.02),1.); }`;
export const showFragment = `
  uniform sampler2D uNow, uGlow, uSmall, uThrough, uHeld, uBroad; uniform float uShow, uVivid, uAge, uPush, uInto, uCalm, uTime; uniform vec2 uPart; varying vec2 vUv; vec3 glow; ivec2 e;
  // one pixel of the picture. The last steps to a skin open its inside over everything
  vec3 one(ivec2 q){ vec3 a = texelFetch(uNow,q,0).rgb; if (uInto>0.) { vec2 at = (vec2(q)+.5)/vec2(e+1), c = at-.5; float r = length(c), an = atan(abs(c.x),c.y), edge = r*1.15+.06*sin(an*9.+uTime)+.05*sin(r*40.-uTime*2.+an*4.); a = mix(a,texture2D(uThrough,min(at*uPart,uPart-.002)).rgb,smoothstep(0.,.45,uInto*1.55-edge)); } for (int i=0;i<3;i++) if (!(a[i]>=0.&&a[i]<8.)) a[i] = 0.; return a+glow; }
  void main(){ e = textureSize(uNow,0)-1; glow = max(textureLod(uGlow,vUv,0.).rgb-textureLod(uSmall,vUv,0.).rgb,0.); ivec2 at = ivec2(gl_FragCoord.xy); vec3 c = one(at); vec2 q = vUv-.5;      // one pixel of the picture for one of the screen: never stretched, not even by one
    // crisp: lift what differs from its neighbours, but never past them, so no halos
    { vec3 n = one(min(at+ivec2(0,1),e)), d = one(max(at-ivec2(0,1),0)), l = one(max(at-ivec2(1,0),0)), r = one(min(at+ivec2(1,0),e)), lo = min(c,min(min(n,d),min(l,r))), hi = max(c,max(max(n,d),max(l,r))); c = clamp(c+(c-(n+d+l+r)*.25)*.85,lo*.85,hi*1.12); }
    // When a room surges, its broad light and colour are held steady so nothing strobes, while every line stays as sharp as it is this moment
    if (uCalm>.5) { vec3 is = texture2D(uBroad,vUv).rgb, held = texture2D(uHeld,vUv).rgb; c *= clamp((held+.02)/(is+.02),.2,4.); }
    /* past 100% only paler colours are deepened: one that is already pure would burn flat and lose its detail */ float top9 = max(c.r,max(c.g,c.b)), pale = 1.-smoothstep(.45,.9,1.-min(c.r,min(c.g,c.b))/max(top9,1e-4)); float g = dot(c,vec3(.25,.65,.10)); c = max(mix(vec3(g),c,mix(1.,(.86+.34*(1.-exp(-max(uAge-.35,0.)*.8))*min(uPush,1.)+.32*max(uPush-1.,0.)*pale),uShow)*1.45+2.1*uVivid),0.)*(1.+.25*uVivid); c = c*c*(1.9-.75*min(c,1.5))*.75+c*.42; c *= 1.-.5*dot(q,q); c = mix(c, (c*c*(3.-2.*min(c,1.))*.62+c*.62)*mix(1.,.30,smoothstep(.18,.72,length(q))), uShow); gl_FragColor = vec4(c,1.);
    #include <colorspace_fragment>
  }`;

export const muralVertex = '#define WALLCAP\n' + common + rooms + mural + `
  attribute vec4 room; varying vec3 vL; varying vec2 vP; varying float vD, vOn; flat varying float vFade, vClock; flat varying vec3 vEyeL; flat varying float vWide;
  void main(){ dev = room.w; float plainFar; mat4 G = fetch(int(room.x)); int m = named(int(room.y)); vec4 ei = back(G,uEyeIn); float away = acosh(max(ei.w,1.)); vec3 eye = ei.xyz/ei.w; vEyeL = eye; uTime = tick(room.z,away); plainFar = 1.-smoothstep(2.1,2.75,away); vClock = room.z;
    mat3 R = facing(G); wider = vWide = widen(eye,R[2]); vec2 z = position.xy; float an = length(z)*SPAN/.80; vec3 u = R*vec3(z/max(length(z),1e-5)*sin(an),cos(an)); vec4 W = who4(m,uShow*lapF(eye,u*.6)); float q = clamp(W.z*1.7-.7*.6*1.2,0.,1.); q = q*q*(3.-2.*q);
    float on = mix(visaged(int(W.x)),visaged(int(W.y)),q)*met(length(eye))*plainFar; uTime = tick(room.z,apart(eye,u*.62))+eddy(u*.62); float g0; float h = standsOut(stir(z,uTime,g0),1.)-.16*g0*(1.-uFall); h *= within(z)*(1.-uFall*.5*smoothstep(.52,.66,length(eye))); vec2 b = smoothstep(vec2(1.08),vec2(1.20),abs(z)); float f1 = fills(m,room.z), r = tanh(atanh(min(REAR+.045*max(b.x,b.y)+.05*(1.-on),.72))*f1); vOn = on;
    vec3 foot = u*r, p = mix(foot,R[2]*-.30*f1,OUT*h*on); r = length(p); u = p/r;      // it stands out towards where you stand, so you see the picture as it was made
    { float le = length(eye), edge = uAside>0. ? edgeOf(u) : .66, yield = (1.-smoothstep(mix(.15,.08,roam(eye,R[2])),mix(.50,.30,roam(eye,R[2])),apart(eye,u*min(le,mix(.66,edge*.999,uAside)))))*max(step(dot(eye,R[2]),.6687),step(.01,uAside)), to = tanh(atanh(min(le,.9999))+mix(.26,.15,roam(eye,R[2]))); if (uAside>0.) to = mix(to,min(to,edge*.997),uAside); p = u*mix(r,(r<to ? to-(to-r)*.15 : r),yield); }      // once you are through it, it stands behind you again
    vFade = 1.-smoothstep(uSight-.7,uSight,away); vL = p; vP = z; vD = apart(eye,p); vec4 V = uView*G*vec4(p,1.); if (uBend.w!=0.) V.xyz = swirl(away4(uView*G*vec4(foot,1.)))*V.xyz; gl_Position = projectionMatrix*V; }`;      // bent as the wall behind it is, so nothing slides off its own drawing
// The pieces. Each is moved as a solid thing in the picture's own space, then set into the room like everything else there.
// The heads. Solids in the room's own space: nothing about their shape depends on where you are. They turn on their necks to look at you, and the giant's jaw swings on its hinge.
// What each head and hand is doing this moment, worked out once a picture for all its points together. Across: 14 things to know. Down: the eleven of each of the three rooms
import { glsl as CROWD } from './crowd.js';
// How far a direction is inside this giant's own share of the wall: above nothing is its own, below belongs to the one beside it
const MARGIN = `float margin(vec3 d){ float m = 1.; for (int i=14;i<19;i++) { vec4 a = told(i); if (a.w<.5) break; m = min(m,dot(d,normalize(R[2]-a.xyz))); } return m; }`;
export const stancePass = common + rooms + mural + `
  /*NECKS*/
${CROWD}  uniform vec4 uSlots[64]; uniform vec2 uWhose[64]; out vec4 told;      // uWhose: how many giants that room has, and which of them this is
  mat3 rx(float a){ float c = cos(a), s = sin(a); return mat3(1.,0.,0., 0.,c,s, 0.,-s,c); }  mat3 ry(float a){ float c = cos(a), s = sin(a); return mat3(c,0.,-s, 0.,1.,0., s,0.,c); }  mat3 rz(float a){ float c = cos(a), s = sin(a); return mat3(c,s,0., -s,c,0., 0.,0.,1.); }
  vec3 shift(vec3 k, vec3 a){ float a2 = dot(a,a), ka = dot(k,a); vec3 par = a*(ka/max(a2,1e-9)); return (a+par+sqrt(max(1.-a2,0.))*(k-par))/(1.+ka); }      // carries a place along the straight line to a, as true distances have it
  mat3 pose(vec3 a){ return ry(a.x)*rx(-a.y)*rz(a.z); }
  float soft(float x, float most){ return most*tanh(x/most); }
  float upTo(float x, float k, float most){ float a = abs(x); return sign(x)*(a<k ? a : k+soft(a-k,most-k)); }      // true as far as k, then it can go no further
  // Who stares at you. In every stretch of time three of the eight, now and then more and very rarely all; the next ones have turned to you before the last ones look away
  float picked(int i, int k){ int h = ((k*7919)^(k*k*31))&1023, n = 3+int(5.5*grown()*max(bell(float(k)*1.7,3.),0.)+.35+1.4*extra()); return ((i*(1+2*(h&3))+(h>>2))&7)<n ? 1. : 0.; }
  float stares(int i, float t){ float x = t/7., f = fract(x); int k = int(floor(x)); return max(picked(i,k),max(picked(i,k-1)*(1.-smoothstep(.0,.30,f)),picked(i,k+1)*smoothstep(.70,1.,f))); }
  void main(){ ivec2 at = ivec2(gl_FragCoord.xy); int id = at.y%11; vec4 room = uSlots[at.y/11];
    dev = room.w; mat4 G = fetch(int(room.x)); int m = named(int(room.y)); vec4 ei = back(G,uEyeIn); float away = acosh(max(ei.w,1.)); vec3 eye = ei.xyz/ei.w; float plainFar = 1.-smoothstep(2.1,2.75,away);
    mat3 R = facing(G); R[2] = -R[2]; int many = int(uWhose[at.y/11].x+.5), which = int(uWhose[at.y/11].y+.5); mat3 R0 = R; if (which>0) R = R0*turnOf(many,which); if (at.x>13) { int j = at.x-14; if (j>=which) j++; told = j<many ? vec4(R0*placeOf(many,j),1.) : vec4(0.); return; }      /* where the others of this room hang */ float t = uNow+float(m&255)*3.7+float(which)*37., h = float(id); vec4 W = who4(m,uShow*lapF(eye,-R[2]*.6)); float q = clamp(W.z*1.7-.7*.6*1.2,0.,1.); q = q*q*(3.-2.*q);
    float on = mix(visaged(int(W.x)),visaged(int(W.y)),q)*met(length(eye))*plainFar*nearBack(-R[2],eye), f1 = fills(m,room.z), come = uFall<.5 ? 1. : smoothstep(.66,.40,length(eye)), g = come*uAlive*(.60+.40*uTrip);      // heads and hands move like people: the effect strength never drives them, nor does the room's own racing clock (owner, 2026-12-14: "the effect strength shouldnt make the movements of the head and hands all spaastic")
    vec3 seat = SEAT[id], far = normalize(seat); float big = giantly(many); if (id>0) far = tightBy(far,big);      /* they stand as far off as the giant is big, so nothing meets */ if (id>0&&many>2) for (int i=0;i<3;i++) for (int j=0;j<many;j++) if (j!=which) { vec3 n1 = normalize(vec3(0.,0.,-1.)-transpose(R)*(R0*placeOf(many,j))); far = normalize(far+n1*max((id>8 ? (many>4 ? .36 : .24) : many>4 ? .24 : .16)*(id>8 ? big : uSmall)-dot(far,n1),0.)); }      /* the small ones keep to their own giant's share of the room */ float size = min(id==0||id>8 ? big : uSmall,many<4 ? 1. : many<5 ? .94 : many<6 ? .88 : .84); if (id>8&&many>4) size = min(size,.74); seat = far*tanh((.758-(.758-atanh(length(seat)))*size)*f1+.50*(1.-on));      // it comes out of the wall, and goes back into it
    vec3 d = shift(vec3(dot(eye,R[0]),dot(eye,R[1]),dot(eye,R[2])),-seat); d /= max(length(d),1e-5); float front = smoothstep(-.75,-.10,d.z), yaw = atan(d.x,d.z), pit = asin(clamp(d.y,-1.,1.));
    float wd = id==0 ? max(uFall,uHold9.w*step(.5,uShow))*uAlive*smoothstep(1.38*big,.80*big,apart(eye,-R[2]*.64))*smoothstep(.24*big,.08*big,length(vec2(dot(eye,R[0]),dot(eye,R[1])))) : 0.; float gasp = 0.; if (id==0&&uFall<.5) { float y = t/9.5+.3*sin(t*.11), k = floor(y), f9 = y-k, w9 = clamp((.62+.55*lean(mod(k,997.)+float(which)*31.,44.))*(.35+.65*most(1.))*(1.+.35*extra()),0.,1.25), hold = .36+.10*lean(mod(k,997.),45.); gasp = w9*smoothstep(.04,.17,f9)*(1.-smoothstep(hold,hold+.13,f9)); }      // now and then it opens its mouth, holds it, and shuts it again (owner: "it can still open and close the mouth periodically"); how wide and how long by the bell
    vec3 rest = TURN[id], a = rest;
    float heed = come*min(uAlive,1.)*front, near = smoothstep(.86*big,.56*big,apart(eye,-R[2]*.64));      // how far the giant heeds you; its mouth stays shut until you are close
    if (id==0) { // It looks at you. Two times in three it then glances away for a moment and comes back: left, right, up and down in turn, each once in every four (owner: "it should look at you and if its looking around then left right, up, down but not just down")
      float y = t/6.5, k = floor(y), f9 = (y-k)*6.5, b4 = floor(k/4.); int n4 = int(k-b4*4.), h4 = int(fract(sin(b4*12.9898)*43758.5453)*8.); n4 = ((n4^(h4&3))*(h4>3 ? 3 : 1))&3; float far9 = clamp(.75+.75*lean(mod(k,997.)+float(which)*31.,46.),.35,1.25)*(.6+.4*uTrip), stay = 1.3+.8*lean(mod(k,997.),47.), away9 = smoothstep(0.,.9,f9)*(1.-smoothstep(.9+stay,2.+stay,f9))*(1.-gasp)*step(.33,fract(sin(k*78.233)*43758.5453));
      vec2 to = n4==0 ? vec2(-.55,.03) : n4==1 ? vec2(.55,.03) : n4==2 ? vec2(.06,.34) : vec2(-.06,-.24);
      vec2 you = vec2(soft(yaw,.85),clamp(soft(pit,.60),-.22,.60)); a.xy = mix(rest.xy,you+to*far9*away9,heed); a += g*vec3(.030*bell(t*.31,3.),.022*bell(t*.27,9.),.045*bell(t*.23,5.)); a.z = mix(a.z,a.z-rest.z,heed);      /* and it never holds quite still */ if (dot(PIN,PIN)>0.&&a.y<.10) a.y = .10-.22*tanh((.10-a.y)/.22);      /* one with a neck never drives its chin into it */
      a = mix(a,vec3(0.,.03,0.),wd); }
    else if (id<9) { float s1 = stares(id-1,t)*front*min(uAlive*4.,1.)*(1.-HOLD9);      /* HOLD9: the small heads keep the turn the picture gives them, never stare at you (owner, 2026-12-15, galaxy: two profiles facing each other) */
 a += g*(1.-.8*HOLD9)*vec3(1.5,.75,.30)*vec3(bell(t*.17,h*1.9),bell(t*.15,h*2.7+4.),bell(t*.13,h*3.7+8.)); a.x = mix(a.x,upTo(yaw,1.5,2.1),s1); a.y = mix(a.y,upTo(pit,.9,1.2),s1); a.z = mix(a.z,g*.06*bell(t*.17,h*3.1),s1); }      // the others look about
    float open1 = near*max(wd,min(strong(4.),1.+.22*extra())); open1 = max(open1,gasp); vec3 drift = g*(1.-wd)*(id==0 ? .010 : .024)*vec3(bell(t*.19,h+21.),bell(t*.17,h+22.),bell(t*.15,h+23.)); mat4 VG = uView*G; h = (id==9 ? 1. : -1.)*3.+10.;
    if (at.x==0) told = vec4(a,on); else if (at.x==1) told = vec4(drift,f1); else if (at.x==2) told = vec4(seat,wd); else if (at.x==3) told = vec4(R[0],near); else if (at.x==4) told = vec4(R[1],g*1.7); else if (at.x==5) told = vec4(R[2],1.-smoothstep(uSight-.7,uSight,away)); else if (at.x==6) told = vec4(eye,away4(VG*vec4(R*seat,1.)));
    else if (at.x<11) told = VG[at.x-7]; else if (at.x==11) told = vec4(bell(t*.36,h),bell(t*.36-.05,h),bell(t*.36-.10,h),bell(t*.36-.15,h)); else if (at.x==12) told = vec4(bell(t*.36-.20,h),open1,bell(t*.29,h+50.),bell(t*.25,h+51.)); else told = vec4(bell(t*.27,h+52.),bell(t*.21,h+53.),bell(t*.19,h+54.),size); }`;      // size: the more giants share a room, the smaller each, about the place where it grows out of the wall
export const headVertex = common + rooms + mural + `
  /*NECKS*/
  uniform highp sampler2D uStance;
  attribute float slot;
  #define SLOT int(slot+.5)
  vec4 told(int k, int id){ return texelFetch(uStance,ivec2(k,SLOT*11+id),0); }
  attribute vec4 room, q0, q1, q2; varying vec3 vL, vN, vRest, vOwn; varying vec2 vP; varying float vD, vOn, vS, vDeep; flat varying float vFade, vClock, vKind; flat varying vec3 vEyeL; flat varying int vWhich; flat varying mat3 vFrame; varying vec3 vK; flat varying float vGape, vSize;
  mat3 rx(float a){ float c = cos(a), s = sin(a); return mat3(1.,0.,0., 0.,c,s, 0.,-s,c); }  mat3 ry(float a){ float c = cos(a), s = sin(a); return mat3(c,0.,-s, 0.,1.,0., s,0.,c); }  mat3 rz(float a){ float c = cos(a), s = sin(a); return mat3(c,s,0., -s,c,0., 0.,0.,1.); }
  vec3 shift(vec3 k, vec3 a){ float a2 = dot(a,a), ka = dot(k,a); vec3 par = a*(ka/max(a2,1e-9)); return (a+par+sqrt(max(1.-a2,0.))*(k-par))/(1.+ka); }      // carries a place along the straight line to a, as true distances have it
  mat3 pose(vec3 a){ return ry(a.x)*rx(-a.y)*rz(a.z); }
  mat3 about(vec3 k, float a){ float c = cos(a), s = sin(a), d = 1.-c; return mat3(c+k.x*k.x*d,k.x*k.y*d+k.z*s,k.x*k.z*d-k.y*s, k.x*k.y*d-k.z*s,c+k.y*k.y*d,k.y*k.z*d+k.x*s, k.x*k.z*d+k.y*s,k.y*k.z*d-k.x*s,c+k.z*k.z*d); }
  // The hand: all fingers move together, each round its own hinges; the wrist and the arm follow, slowly
  void act(inout vec3 p, inout vec3 n, int f, float w, float g, float side){
    int id = side>0. ? 9 : 10; vec4 m1 = told(11,id), m2 = told(12,id), m3 = told(13,id); p.x *= side; n.x *= side; float arm = 1.;
    if (f<5) { float x = f<4 ? m1[f] : m2.x;      // one movement for the whole hand, running through the fingers: each bends round the line of the knuckles and stays in its own plane, so they never meet
      for (int k=2;k>=0;k--) { int o = f*5+k; float in1 = smoothstep(REACH[o]-.030,REACH[o]+.030,w), bend = (f==4 ? vec3(.05,.07,.10) : f==0 ? vec3(.10,.15,.10) : vec3(.14,.22,.14))[k]*x; vec3 hinge = FLEX[f];      // knuckle, middle joint and last joint close together, as they do in people
        mat3 M = about(hinge,g*bend*in1); p = KNOT[o]+M*(p-KNOT[o]); n = M*n; } }
    else arm = w;
    mat3 M = rz(g*arm*.15*m2.z)*ry(g*arm*.30*m2.w)*rx(g*arm*.20*m3.x); p = WRIST+M*(p-WRIST); n = M*n; M = rz(g*arm*.08*m3.y)*rx(g*arm*.07*m3.z); p = ELBOW+M*(p-ELBOW); n = M*n;
    p.x *= side; n.x *= side; }
  void main(){
    float put2 = q1.y*32767.; vec3 at0 = q0.xyz*2., skinAt = vec3(q1.zw,abs(put2)-1.), norm = vec3(q0.w,q1.x,0.); norm.z = sign(put2)*sqrt(max(1.-dot(norm,norm),0.)); vec4 more = vec4(q2.xyz,q2.w*32767.);
    int id = int(skinAt.z+.5); vec4 k0 = told(0,id), k1 = told(1,id), k2 = told(2,id), k3 = told(3,id), k4 = told(4,id), k5 = told(5,id), k6 = told(6,id); vOn = k0.w; if (k0.w<.002||k5.w<=0.) { gl_Position = vec4(2.,2.,2.,1.); return; }
    vec3 a = k0.xyz, seat = k2.xyz, eye = k6.xyz, rest = TURN[id]; mat3 R = mat3(k3.xyz,k4.xyz,k5.xyz); float f1 = k1.w, wd = k2.w, near = k3.w, g = k4.w, w = more.y; vEyeL = eye; vFrame = R; vClock = room.z;
    vec3 p = at0, n = norm; float open1 = id==0 ? told(12,0).y : 0., drop = GAPE*open1*more.z; if (id>8) { int f = int(more.z*8.+.5); act(p,n,f,w,g,id==9 ? 1. : -1.); if (f<5) w = 1.; } if (id==0) { mat3 J = rx(drop); vec3 pin = vec3(0.,HINGE); p = pin+J*(p-pin); n = J*n; }
    mat3 A = pose(mix(rest,a,w)); if (id==0) p = A*(p-PIN)+mix(pose(rest)*PIN,A*PIN,wd); else p = A*p; n = A*n;      /* it turns where the skull sits on the neck; as you dive in, round the middle of the head, so that the mouth stays where you aim */
    vRest = pose(rest)*norm; p.y += LIFT*wd*w; if (id<9) p += w*k1.xyz; p *= f1*told(13,id).w;
    float l = length(p); vec3 k = shift(p*(l>1e-5 ? tanh(l)/l : 1.),seat), O = R*k; if (id==0&&w<.3) O *= min(1.,max(.735,edgeOf(normalize(O)))/length(O));
    if (id==0&&w<.0001&&more.z>.01) { vec3 p0 = pose(rest)*at0; float l0 = length(p0); vec3 k9 = shift(p0*(tanh(l0)/max(l0,1e-5)),SEAT[0]); float r9 = length(k9); vec3 d9 = k9/r9; float z9 = told(13,0).w, s9 = finerBy(d9*vec3(1.,1.,-1.),z9); O = R*tightBy(d9,z9)*(tanh(atanh(.64+.05*(1.-vOn))*f1)+(r9-.64+.125)*s9); k = transpose(R)*O; }      // the wheel behind the skull belongs to the wall and breathes with it, as deep as the bowls round it
         /* the foot of the neck goes deep, for the wall draws back when you come near it, but never into the next room */
    { vec3 q9 = p/told(13,id).w; float m9 = length(q9); vK = (id==0 ? shift(q9*(m9>1e-5 ? tanh(m9)/m9 : 1.),SEAT[0]) : k)/f1; }      /* the place it has in the picture's own measure */ vGape = id==0 ? wd*near : 0.; vSize = told(13,id).w; vL = O; vN = R*n; vRest = R*vRest; vOwn = norm; vP = skinAt.xy; vS = more.x; vKind = more.w; vWhich = id; vDeep = at0.z; vD = apart(eye,O); vFade = k5.w;
    vec4 V = mat4(told(7,id),told(8,id),told(9,id),told(10,id))*vec4(O,1.); if (uBend.w!=0.) { float b1 = k6.w, b2 = away4(V); V.xyz = swirl(mix(b2,b1,w))*V.xyz; } gl_Position = projectionMatrix*V; }`;
export const headFragment = '#define SOLID\n' + common + rooms + skin + mural + `
  /*STUFFS*/
  uniform sampler2D uSkin; varying vec3 vL, vN, vRest, vOwn; varying vec2 vP; varying float vD, vOn, vS, vDeep; flat varying float vFade, vClock, vKind; flat varying vec3 vEyeL; flat varying int vWhich; flat varying mat3 vFrame; varying vec3 vK; flat varying float vGape, vSize;
  vec3 crisp(sampler2D s, vec2 u){ vec2 dx = dFdx(u), dy = dFdy(u); vec3 c = textureGrad(s,u,dx*.6,dy*.6).rgb; return max(c+(c-textureGrad(s,u,dx*3.,dy*3.).rgb)*SHARP,c*.5); }
  vec3 bumped(vec3 n, float h, float k){ vec3 px = dFdx(vL), py = dFdy(vL), a = cross(py,n), b = cross(n,px); float d = dot(px,a), z = max(length(px),length(py)); k *= 1.-smoothstep(.002,.006,z); return normalize(max(abs(d),1e-12)*n-k*sign(d)*(dFdx(h)*a+dFdy(h)*b)); }      // the finest lines of the drawing, cut into the skin
  void main(){ if (vOn<.02) discard; int kind = int(vKind+.5); if (kind==5&&uFall>.5) discard; if (vGape>.3&&kind!=2&&kind!=4&&vK.z<-.285&&length(vK.xy)<mix(.046,.064,smoothstep(-.44,-.37,vK.z))&&(vK.z>-.5||length((vEyeL*vFrame).xy)<.10*vSize)) discard;      /* nothing stands in the open throat */
    uTime = tick(vClock,vD)+eddy(vL); float t = uTime; if (vD<.010) discard;
    if (kind==2&&vWhich==0&&uFall>.5&&vDeep<-.30) { vec3 e9 = vEyeL*vFrame; if (e9.z<-tanh(.758-(.758-atanh(.22))*vSize)&&length(e9.xy)>.14*vSize) discard; }      // from beside the head the throat is never seen as a bare pipe behind it
    vec3 n = normalize(vN), v = normalize(vEyeL-vL), c, lit = normalize(vFrame*vec3(.35+.25*sin(t*.23),.60,.72)); float gloss = .13, ao = .42+.58*smoothstep(.04,.58,vS), key = 1.; if (kind==1&&dot(n,v)<-.15) discard; /* from inside an eye you see out */ if (dot(n,v)<0.&&(kind==2||kind==6)) n = -n;
    #if defined(PLAIN) || defined(CLOSE)
    if (kind!=2&&kind!=6&&dot(n,v)<-.10) discard;      // a neighbour's head or neck is never seen from its empty inside: that was a bare red slab through the wall
    #endif
    if (kind>9) { vec2 u = vec2(vP.x,1.-vP.y); vec3 d = crisp(uArt,u), pc = textureLod(uArt,u,1.5).rgb; float h = dot(d,vec3(.33)), hb = dot(textureLod(uArt,u,4.).rgb,vec3(.33)), k = clamp(h/(hb+.08),.25,2.); c = textureLod(uArt,STUFF[kind-10],3.4).rgb; float l = dot(c,vec3(.33)); c *= .34/max(l+.10,.22); if (kind==12) c *= vec3(1.16,.96,.62); c = mix(c*(.58+.50*k),pc,.22); n = bumped(n,k,.0009); gloss = .42; ao *= ao*.25+.75; }      // a part of the hand: of one stuff, engraved as the picture has it there
    else if (kind>6) { bool own = kind==8; vec2 u = vec2(vP.x,1.-vP.y); c = own ? textureLod(uSkin,u,2.2).rgb : textureLod(uArt,u,2.2).rgb; float l = dot(c,vec3(.33)); c = mix(vec3(l),c,1.25)*(.55+.25/max(l+.25,.3)); gloss = .42; float f = fract(dot(vL,vFrame[1])*7.+length(vL)*5.-t*.5)-.5; c *= clamp(1.+strong(6.)*(.5*exp(-f*f*60.)-.06),.14,4.5); }      // a cord: one colour of its own, lit by the room
    else if (kind==0||kind==6) { vec2 u = vP+.0005*strong(5.)*vec2(sin(vP.y*90.+t*1.1),cos(vP.x*80.-t*1.3)); c = crisp(uSkin,vec2(u.x,1.-u.y)); if (kind==6&&texture2D(uSkin,vec2(vP.x,1.-vP.y)).a<.5) discard; vec3 lo = textureLod(uSkin,vec2(u.x,1.-u.y),3.).rgb; n = bumped(n,dot(c,vec3(.33)),.0024); { float big = dot(textureLod(uSkin,vec2(u.x,1.-u.y),5.).rgb,vec3(.33)), l3 = dot(lo,vec3(.33)); c = lo*mix(1.,clamp(big/max(l3,.02),.6,1.5),.45)+(c-lo)*1.05; }      // the painted light is evened out, the drawing itself stays sharp
      c *= clamp(1.+.16*strong(5.)*sin(vP.y*70.-t*1.5+2.*sin(vP.x*45.+t*.6)),.14,4.5); }
    else if (kind==1) { float r = acos(clamp(normalize(vOwn).z,-1.,1.)), an = atan(vOwn.y,vOwn.x), ray = .5+.5*sin(an*22.+3.*sin(an*5.+t*.4)+r*9.-t*.7); c = mix(vec3(.02,.20,.42),vec3(.10,.62,.92),smoothstep(1.15,.50,r)); c = mix(c,vec3(.30,.95,1.15)*(.75+.35*ray),smoothstep(.66,.56,r)); c = mix(c,vec3(.0,.10,.22),smoothstep(.07,.0,abs(r-.62))*.7); c = mix(c,vec3(.95,1.25,1.3),smoothstep(.26,.10,r)); c *= clamp(1.+.30*strong(7.)*sin(t*1.3),.14,4.5); if (EYES.a>.5) { float l = dot(c,vec3(.2,.5,.3)); c = mix(EYES.rgb*l*1.5,vec3(l),smoothstep(.7,1.3,l)*.6); } gloss = .8; ao = .55+.45*ao; key = .35; }      // the burning eyes
    else if (kind==4) { c = vec3(.62,.74,.66)*(.80+.20*sin(vOwn.y*9.+vOwn.x*14.)); gloss = .7; }
    else if (kind==5) c = vec3(.01,.0,.01);
    else if (kind==2) { c = crisp(uArt,vec2(vP.x,1.-vP.y)); float lum = dot(c,vec3(.33)), f = fract(vDeep*9.+t*.35)-.5; c = mix(c,vec3(.46,.07,.20)*(.35+1.5*lum),.62)+uGlow*1.5*exp(-f*f*70.)*(.10+.5*strong(6.))*smoothstep(.10,-.05,vDeep); gloss = .75; ao = max(ao,.42); }      // wet, and light runs down the throat
    else { c = crisp(uArt,vec2(vP.x,1.-vP.y)); float f = fract(dot(vL,vFrame[1])*7.+length(vL)*5.-t*.5)-.5; c *= clamp(1.+strong(6.)*((vWhich>8 ? .35 : .9)*exp(-f*f*60.)-.12),.14,4.5); vec3 lo = textureLod(uArt,vec2(vP.x,1.-vP.y),2.5).rgb; float big = dot(textureLod(uArt,vec2(vP.x,1.-vP.y),5.).rgb,vec3(.33)), l3 = dot(lo,vec3(.33)); n = bumped(n,dot(c,vec3(.33)),.0018); c = lo*mix(1.,clamp(big/max(l3,.02),.6,1.5),.40)+(c-lo)*1.05; }      // less of the painted light, more of the room's
    float lam = .58+.72*max(dot(n,lit),0.), rim = pow(1.-abs(dot(n,v)),3.), shine = pow(max(dot(reflect(-v,n),lit),0.),26.); c = warm(c*mix(1.,lam,key)*ao,key<.5 ? 1.2 : lam*ao)+(uGlow*rim*.6+shine*gloss*(.25+dot(c,vec3(.5))))*ao; c *= .97+.06*uPulse;
    if (vWhich==0&&uFall>.5&&kind!=2&&(vK.z>-.5||length(vK.xy)>.17)) { float root = smoothstep(.655,.725,length(vK)); c = mix(c,uBuilt>3.5 ? c*vec3(.42,.16,.12)+vec3(.15,.012,.004) : c*.25+vec3(.006,.010,.018),.9*root); }      // the neck goes dark where it grows out of the wall, or it looks cut off
    gl_FragColor = vec4(fog(c,vD,vFade),1.); }`;
// A hose of the wall: a half-round cord along the line the drawing has there, carried along by everything that moves the drawing
export const hoseVertex = '#define WALLCAP\n' + common + rooms + sheet + mural + `
  attribute vec4 room, more;
  attribute float slot; varying float vCut;
#ifdef FINE
  attribute vec4 base, run; varying vec4 vRun; flat varying float vStyle;
#endif
  varying vec3 vL, vN; varying vec2 vP, vC; varying float vD, vOn, vTop, vOut9, vDoor9; flat varying float vFade, vClock, vWide; flat varying vec3 vEyeL; flat varying mat3 vFrame;
  uniform highp sampler2D uStance; vec4 told(int k){ return texelFetch(uStance,ivec2(k,int(slot+.5)*11),0); } mat3 R; ${MARGIN} float f1, on1, fallen; 
  vec2 further(vec2 b, float w){ float a0 = atan(b.y,b.x), a = a0, g = min(w*w/(w+.25),.9), t = uNow*.16; for (int i=0;i<5;i++) a = a0-g*(.34*sin(a*4.+w*5.-t)+.17*sin(a*9.-w*9.+t*1.3+1.)+.09*sin(a*19.+w*17.-t*1.7+2.)); vec2 d = vec2(cos(a),sin(a)); return d/max(abs(d.x),abs(d.y))*(.90+w); }      // onward(), backwards
  vec3 onWall(vec2 z, float h){ float an = length(z)*SPAN/.80; vec3 u9 = vec3(z/max(length(z),1e-5)*sin(an),cos(an)), u = R*tight(u9); h *= fallen*finer(u9); vec2 b = smoothstep(vec2(1.08),vec2(1.20),abs(z)); float r = tanh(atanh(min(REAR+.045*max(b.x,b.y)+.05*(1.-on1),.72))*f1); return mix(u*r,R[2]*-.30*f1,OUT*h*on1); }
  bool rigid = false; vec3 atC = vec3(0.);      // a part sits on the wall whole: it takes its depth from its middle and never bends over an edge
  float rOf(vec3 u){ vec2 z = abs(zOf(u)); float m1 = max(z.x,z.y); return tanh(atanh(min(mix(REAR,mix(.660,.616,smoothstep(1.20,1.45,m1)),smoothstep(1.04,1.16,m1))+.05*(1.-on1),.72))*f1); }  vec3 wallAt(vec3 u, float h, float r){ return mix(R*tight(u)*r,R[2]*-.30*f1,OUT*h*fallen*on1*finer(u)); }
  vec3 wall(vec3 u, float h){ vec2 z = abs(zOf(rigid ? atC : u)); float m1 = max(z.x,z.y); h *= fallen; float r = tanh(atanh(min(mix(REAR,mix(.660,.616,smoothstep(1.20,1.45,m1)),smoothstep(1.04,1.16,m1))+.05*(1.-on1),.72))*f1); return mix(R*tight(u)*r,R[2]*-.30*f1,OUT*h*on1*finer(u)); }
  float rise(vec3 u){ vec2 z = zOf(u), b2 = smoothstep(vec2(1.16),vec2(.93),abs(z)); return textureLod(uDeep,onDeep(z),2.5).r*b2.x*b2.y*within(z); }
  void frameAt(vec3 u, vec2 t2, out vec3 t3){ vec3 h1 = vec3(u.xy/max(length(u.xy),1e-5),0.), e = normalize(h1*u.z-vec3(0.,0.,length(u.xy))), f = cross(u,e); t3 = normalize(e*(t2.x*h1.x+t2.y*h1.y)+f*(t2.y*h1.x-t2.x*h1.y)+1e-6); }
  void main(){ dev = room.w; mat4 G = fetch(int(room.x)); int m = named(int(room.y)); vec4 ei = back(G,uEyeIn); float away = acosh(max(ei.w,1.)); vec3 eye = ei.xyz/ei.w; vEyeL = eye; float plainFar = 1.-smoothstep(2.1,2.75,away);
#ifdef FINE
    vRun = run; vStyle = base.w;
#endif
    vClock = room.z; R = mat3(told(3).xyz,told(4).xyz,-told(5).xyz); vFrame = R; wider = vWide = widen(eye,R[2]); f1 = told(1).w; fallen = 1.-uFall*.5*smoothstep(.52,.66,length(eye));
    vec3 p, mid;
    if (uBuilt>.5&&position.z<-1.5) { float wide9 = 0.; vec3 u, t3; vec2 c = position.xy; float k = -position.z-2.; int id = -1; if (k>8388607.) { id = int(k-8388608.); vec4 c0 = cellAt(id,0), c1 = cellAt(id,1); vec3 c2 = cross(c0.xyz,c1.xyz); uTime = tick(room.z,apart(eye,R*c0.xyz*.62))+eddy(R*c0.xyz*.62); float a = uTime*c1.w*.35, cs = cos(a), sn = sin(a); c = mat2(cs,sn,-sn,cs)*c; vec2 g = mat2(cs,sn,-sn,cs)*more.xy; u = normalize(c0.xyz+c0.w*(c.x*c1.xyz+c.y*c2)); t3 = normalize(g.x*c1.xyz+g.y*c2); wide9 = c0.w;
#ifdef FINE
        vC = base.yz; rigid = true; atC = c0.xyz;
#else
        vC = cellAt(id,2).xy;
#endif
      }
      else { u = dirOf(c); frameAt(u,more.xy,t3); vC = vec2(mod(k,1024.),floor(k/1024.))/1023.*2.-1.;
#ifdef FINE
        vC = base.yz;
#endif
      }
      if (uFall>.5) on1 = met(length(eye))*plainFar; else { vec4 W = who4(m,uShow*lapF(eye,R*u*.6)); float q = clamp(W.z*1.7-.7*.6*1.2,0.,1.); q = q*q*(3.-2.*q); on1 = mix(visaged(int(W.x)),visaged(int(W.y)),q)*walled(length(eye))*plainFar*atBack(R[2],eye,R*tight(u)); } vOn = on1; uTime = tick(room.z,apart(eye,R*u*.62))+eddy(R*u*.62);
      float fine9 = finer(rigid ? atC : u); vCut = margin(R*tight(rigid ? atC : u)); if (rigid) { if (vCut<-.45*wide9*fine9) { gl_Position = vec4(2.,2.,2.,1.); return; } vCut = 1.; } else if (vCut<-.10) { vec4 V9 = uView*G*vec4(R*tight(u)*.64,1.); gl_Position = projectionMatrix*V9; return; }
      float h = rise(rigid ? atC : u), lift = more.w*3.6, r1 = length(more.zw), si = more.w/max(r1,1e-6), co = more.z/max(r1,1e-6);
#ifdef FINE
      lift = base.x*3.6;
#endif
      vec3 u1 = sway(u,uTime,1.), s3 = normalize(cross(u,t3)); vTop = si; vP = zOf(u1); float r9 = rOf(rigid ? atC : u1); mid = wallAt(u1,h,r9); vec3 s1 = wallAt(normalize(u1+s3*.004),h,r9), up = normalize(R[2]*-.30-mid); 
#ifdef FINE
      p = wallAt(u1,h+lift,r9)+up*base.x*.55*fine9*(1.-within(vP));
#else
      p = wall(normalize(u1+s3*more.z*SPAN/.80),h+lift)+up*more.w*.55*fine9*(1.-within(vP));
#endif
      vN = normalize(normalize(s1-mid)*co+up*si); }
    else { vCut = 1.;
    vec2 c = position.xy, tn = normalize(more.xy+1e-6); vC = c; if (position.z<-1.5) { float k = -position.z-2.; vC = vec2(mod(k,1024.),floor(k/1024.))/1023.*2.-1.; } bool ext = position.z>=0.; float an = length(c)*SPAN/.80; vec3 u = R*vec3(c/max(length(c),1e-5)*sin(an),cos(an)); vec4 W = who4(m,uShow*lapF(eye,u*.6)); float q = clamp(W.z*1.7-.7*.6*1.2,0.,1.); q = q*q*(3.-2.*q); on1 = mix(visaged(int(W.x)),visaged(int(W.y)),q)*met(length(eye))*plainFar*atBack(R[2],eye,u); vOn = on1; uTime = tick(room.z,apart(eye,u*.62))+eddy(u*.62);
    vec4 d = textureLod(uTurns,onDeep(c),0.); vec2 at1 = c; if (!ext&&d.b>0.) { float a = uTime*d.a*1.5, cs = cos(a), sn = sin(a); mat2 M = mat2(cs,-sn,sn,cs); at1 = d.rg+M*(c-d.rg); tn = M*tn; }      // what turns, turns
    float g0; vec2 z = at1; for (int i=0;i<3;i++) z += at1-stir(z,uTime,g0); float h = textureLod(uDeep,onDeep(at1),1.5).r, r1 = length(more.zw);
    if (ext) { vec2 z0 = z-at1, a = further(c,position.z), b = further(c,position.z+.01); tn = normalize(b-a); z = a+z0; h *= .9; }
    vec2 sd = vec2(tn.y,-tn.x), b2 = smoothstep(vec2(1.16),vec2(.93),abs(z)); h *= b2.x*b2.y*within(z); vP = z; float lift = more.w*3.6, si = sin(atan(more.w,more.z)), co = cos(atan(more.w,more.z)); vTop = si;
    mid = onWall(z,h); vec3 s1 = onWall(z+sd*.004,h), up = normalize(R[2]*-.30-mid); p = onWall(z+sd*more.z,h+lift); if (ext) p += up*more.w*.55*(1.-b2.x*b2.y); vN = normalize(normalize(s1-mid)*co+up*si);
    }
#ifdef LAYERS
    p = mid+(p-mid)*FAT;      /* the cables behind are fatter, so fewer layers fill the gaps */
    { float k9 = float(gl_InstanceID-(gl_InstanceID/LAYERS)*LAYERS+1); vec3 ax = normalize(R*vec3(sin(k9*1.7+.3),cos(k9*2.3),sin(k9*.9+1.))); float a2 = (.05+.05*fract(k9*.618))*(mod(k9,2.)<.5 ? -1. : 1.), c2 = cos(a2), s2 = sin(a2); p = p*c2+cross(ax,p)*s2+ax*dot(ax,p)*(1.-c2); float r2 = length(p); p *= min(r2*(1.+.004*k9),.669)/max(r2,1e-5); }      /* more layers of cables behind the first, each turned another way and set a little deeper, so nothing shows between them (owner, 2026-12-14: "i want the gaps to be fully with cables ... not a dark shell") */
#endif
    if (uFall<.5&&FIT>.5) { vec3 u3 = normalize(p); int f3 = 0; float d3 = -1.; for (int i=0;i<12;i++) { float d = dot(FACE[i],u3); if (d>d3) { d3 = d; f3 = i; } } float e3 = WALL/max(d3,.2); p *= mix(1., e3/WALL*.975, FIT>1.5 ? 1. : OPENW>.5&&OPENW<1.5 ? smoothstep(.62,.72,length(eye)) : 0.);      /* seen from next door the cables reach out into the corners of the room, or its bare corners show round a ball of cables */ vec3 flat3 = u3*e3; if (uShow>0.&&FIT<2.5) p += shared(flat3,f3,m,shapeFar(apart(eye,flat3)))-flat3; }      /* owner, 2026-12-15: "the 3d wall needs to be the actual wall itself - move like a wall - right now it lies on top of an actual wall": the cables move with the sheet the two rooms share, so they are the wall. Pushing them out to the border too (fit=2) left black beside the giant: 5.6 against 2.2 in a hundred */
    { float r = length(p), le = length(eye); vec3 u2 = p/r; float edge = uAside>0. ? edgeOf(u2) : .66; if (uBuilt>2.5&&uAside>0.) r = mix(r,min(r*edge*1.01/tanh(atanh(.635)*f1),edge*.997),uAside*(1.-smoothstep(1.2,2.4,apart(eye,u2*min(le,edge*.999)))));      /* where you push through, the cables fill their room right into its corners */ float yield = (1.-smoothstep(mix(.15,.08,roam(eye,R[2])),mix(.50,.30,roam(eye,R[2])),apart(eye,u2*min(le,mix(.66,edge*.999,uAside)))))*max(step(dot(eye,R[2]),.6687),step(.01,uAside)), to = tanh(atanh(min(le,.9999))+mix(.26,.15,roam(eye,R[2]))); if (uAside>0.) to = mix(to,min(to,edge*.997),uAside); p = u2*mix(r,(r<to ? to-(to-r)*.15 : r),yield); }
    { vec3 u9 = normalize(p); float d9 = -1.; for (int i=0;i<12;i++) d9 = max(d9,dot(FACE[i],u9)); vOut9 = OPENW>.5&&uFall<.5&&length(eye)>.69 ? length(p)*d9/WALL : 0.; vDoor9 = 1.; if (OPENW>1.5&&uFall<.5&&length(eye)>.69) { vec3 ue = normalize(eye); int fe = 0; float be = -1.; for (int i=0;i<12;i++) { float d = dot(FACE[i],ue); if (d>be) { be = d; fe = i; } } vec3 F = FACE[fe]; vDoor9 = step(dot(F,p),WALL*NEAR9); } }      /* option C (owner, 2026-12-15, a recording of cable bits floating in a plain room): from next door a face room is seen only through the doorway of the wall you share with it */      /* owner, 2026-12-15, a recording of cable bits hanging in a plain room: seen from next door, a face room's cables stay inside their own room */
    p *= 1.+.07*(1.-smoothstep(-.03,.07,vCut));      /* where two giants' shares meet, the strands dive into the wall */ vFade = 1.-smoothstep(uSight-.7,uSight,away); vL = p; vD = apart(eye,p); vec4 V = uView*G*vec4(p,1.); if (uBend.w!=0.) V.xyz = swirl(away4(uView*G*vec4(mid,1.)))*V.xyz; gl_Position = projectionMatrix*V; }`;
export const hoseFragment = '#define WALLCAP\n' + common + rooms + skin + mural + `
  varying float vCut;
  varying vec3 vL, vN; varying vec2 vP, vC; varying float vD, vOn, vTop, vOut9, vDoor9; flat varying float vFade, vClock, vWide; flat varying vec3 vEyeL; flat varying mat3 vFrame;
#ifdef FINE
  vec3 bumped(vec3 n, float h, float k){ vec3 px = dFdx(vL), py = dFdy(vL), a = cross(py,n), b = cross(n,px); float d = dot(px,a), z = max(length(px),length(py)); k *= 1.-smoothstep(.002,.006,z); return normalize(max(abs(d),1e-12)*n-k*sign(d)*(dFdx(h)*a+dFdy(h)*b)); }
  varying vec4 vRun; flat varying float vStyle; float fineBy(float f){ return 1.-smoothstep(.5,1.7,fwidth(f)); }
  // the tooling on a part: rings, strands, joints or turned grooves, cut as fine as the screen can show and no finer. Back: how high, how dark
  vec2 tooled(float t, float vStyle){ float x = vRun.x/max(vRun.z*1.075,1e-4), a = vRun.y, g, k, d = 1.;
    if (vStyle>5.5) { float q = vRun.x, f1 = q*46., f2 = a*(q>.7 ? 48. : 30.)+q*6., teeth = vStyle>6.5 ? 1. : .35*smoothstep(.2,.4,.5+.5*sin(q*13.)); g = .6*(.5+.5*sin(f1-t*.25))*fineBy(f1)+.4*teeth*(.5+.5*sin(f2))*fineBy(f2)*smoothstep(.25,.45,q); d = .50+.75*g; k = .010*vRun.z/.05; return vec2(g*k,d); }
    float f0 = a*13.+2.*sin(x*.16+vRun.w*40.)+2.*sin(x*.05-t*.2); g = .5*pow(.5+.5*sin(f0),1.5)*fineBy(f0); d = .74+.80*g;
    if (vStyle>2.5&&vStyle<3.5) { float f = x*3.3-t*.15; float w = fineBy(f), s = pow(.5+.5*sin(f),.6); g += s*w; d *= mix(1.,.45+.65*s,w); }
    else if (vStyle>3.5&&vStyle<4.5) { float f = a*3.+x*1.25; float w = fineBy(f), s = pow(abs(sin(f*.5)),.7); g += s*w; d *= mix(1.,.40+.70*s,w); }
    else if (vStyle>4.5) { float f = x*.34+vRun.w*9., w = fineBy(f*6.28), q = abs(fract(f)-.5)*2., s = smoothstep(.0,.16,q), r = smoothstep(.22,.30,q)*(1.-smoothstep(.36,.44,q)); g += (s+.5*r)*w; d *= mix(1.,(.30+.70*s)*(1.+.25*r),w); }
    return vec2(g*vRun.z*.22,d); }
#endif
  
   void main(){ if (vOn<.5||vCut<-.035||vOut9>1.03||vDoor9<.5) discard; uTime = tick(vClock,vD)+eddy(vL); float t = uTime, part = vD-opens(vEyeL,vFrame[2])-mix(.035,.012,roam(vEyeL,vFrame[2]))*sin(vL.x*31.+t*1.3)*sin(vL.y*27.-t)*sin(vL.z*29.+t*.7); if (part<0.) discard; if (uFall>.5&&length(vP)<.076+1.5*vWide*vWide) discard;
    vec3 n = normalize(vN), v = normalize(vEyeL-vL), lit = normalize(-vFrame[2]*.72+vFrame[0]*(.45+.35*sin(t*.23))+vFrame[1]*.60), c = textureLod(uArt,onArt(vC),2.3).rgb; 
#ifdef FINE
    vec2 cut = vec2(0.,1.); if (vStyle>1.5&&abs(vStyle-20.)>.5&&vStyle<25.5) { cut = tooled(t,vStyle>19.5 ? vStyle-20. : vStyle>9. ? vStyle-10. : vStyle); n = bumped(n,cut.x,1.); } if (vStyle>1.5&&vStyle<9.) { c = textureLod(uArt,onArt(vC),vStyle>5.5 ? 1.2 : 2.).rgb; float m9 = dot(c,vec3(.33)); c = max(mix(vec3(m9),c,1.45),0.)*(.40/max(m9,vStyle>5.5 ? .07 : .15)); c *= mix(.80,1.25,smoothstep(.1,.5,m9))*cut.y; } else {
#endif
    float l = dot(c,vec3(.33)); c = mix(vec3(l),c,1.25)*(.55+.22/max(l+.25,.3));
#ifdef FINE
    c *= cut.y;
    if (uBuilt>3.5) { float lum9 = dot(c,vec3(.33)); c = vStyle<11.8 ? max(mix(vec3(lum9),c,1.3),0.)*.80 : max(mix(vec3(lum9),c,1.12),0.)*1.34; }      // dark red bowls, golden flames and arms, as in the picture
    if (vStyle>19.5) c = textureLod(uArt,onArt(vC),abs(vStyle-20.)<.5 ? .9 : 1.4).rgb*1.25*cut.y;
    if (vStyle>25.5&&vStyle<26.5) { vec2 k6 = floor((vC*.5+.5)*1023.+.5); c = pow(vec3(floor(k6.x/32.),mod(k6.x,32.),floor(k6.y/32.))/31.,vec3(2.2)); }      /* written as the eye sees it, drawn in light as the picture's texture is */
      /* owner, 2026-12-15: "the skin needs to be maade of 3d components": style 26 is a solid piece of one colour of its own, written into the piece (5 bits a colour), the picture is not read */      /* motifs.py: the picture's own colour, as bright or dark as it is there; 20 is a sculpted piece of the picture (no tooling), 21 to 25 cords */
    if (vStyle>17.5&&vStyle<19.5) c = c*(vStyle>18.5 ? max(1.75+1.1*strong(5.)*sin(t*(1.+2.*vRun.w)+vRun.w*40.),.4) : 1.55+.5*strong(6.)*sin(t*.9+vRun.w*40.))/max(cut.y,.4);      // the burning heart of a galaxy, and its stars (bowls.py)
    }
#endif

    float l0 = length(vC), w = length(vP)*5.-t*.75+2.*vC.x/max(l0,.05)+3.*sin(vC.y/max(l0,.05)*4.), f = fract(w)-.5; c *= clamp(1.+strong(6.)*(1.1*exp(-f*f*60.)-.2),.14,4.5); c *= ribs(vP);
    float lam = .50+.80*max(dot(n,lit),0.), shine = pow(max(dot(reflect(-v,n),lit),0.),22.), ao = .40+.60*smoothstep(-.35,.8,vTop); c = warm(c*lam*ao,lam*ao)+(shine*.30*(.25+c)+uGlow*.72*pow(1.-abs(dot(n,v)),3.)*.5)*ao; c *= .97+.06*uPulse; gl_FragColor = vec4(fog(c,vD,vFade),1.); }`;
export const gazeVertex = '#define WALLCAP\n' + common + rooms + mural + `
  attribute vec4 room, at, lie, part; varying vec3 vL, vN; varying vec3 vB; varying vec2 vP; varying float vD, vOn; flat varying vec3 vGaze; flat varying vec4 vKind; flat varying float vFade, vClock, vWide; flat varying vec3 vEyeL; flat varying mat3 vFrame;
  attribute float slot; uniform highp sampler2D uStance; vec4 told(int k){ return texelFetch(uStance,ivec2(k,int(slot+.5)*11),0); } mat3 R; ${MARGIN} float f1, on1, fallen; 
  vec2 further(vec2 b, float w){ float a0 = atan(b.y,b.x), a = a0, g = min(w*w/(w+.25),.9), t = uNow*.16; for (int i=0;i<5;i++) a = a0-g*(.34*sin(a*4.+w*5.-t)+.17*sin(a*9.-w*9.+t*1.3+1.)+.09*sin(a*19.+w*17.-t*1.7+2.)); vec2 d = vec2(cos(a),sin(a)); return d/max(abs(d.x),abs(d.y))*(.90+w); }      // onward(), backwards
  vec3 onWall(vec2 z, float h){ float an = length(z)*SPAN/.80; vec3 u9 = vec3(z/max(length(z),1e-5)*sin(an),cos(an)), u = R*tight(u9); h *= fallen*finer(u9); vec2 b = smoothstep(vec2(1.08),vec2(1.20),abs(z)); float r = tanh(atanh(min(REAR+.045*max(b.x,b.y)+.05*(1.-on1),.72))*f1); return mix(u*r,R[2]*-.30*f1,OUT*h*on1); }
  vec3 wall(vec3 u, float h){ vec2 z = abs(zOf(u)); float m1 = max(z.x,z.y); h *= fallen; float r = tanh(atanh(min(mix(REAR,mix(.660,.616,smoothstep(1.20,1.45,m1)),smoothstep(1.04,1.16,m1))+.05*(1.-on1),.72))*f1); return mix(R*tight(u)*r,R[2]*-.30*f1,OUT*h*on1*finer(u)); }
  float rise(vec3 u){ vec2 z = zOf(u), b2 = smoothstep(vec2(1.16),vec2(.93),abs(z)); return textureLod(uDeep,onDeep(z),2.5).r*b2.x*b2.y*within(z); }
  void frameAt(vec3 u, vec2 t2, out vec3 t3){ vec3 h1 = vec3(u.xy/max(length(u.xy),1e-5),0.), e = normalize(h1*u.z-vec3(0.,0.,length(u.xy))), f = cross(u,e); t3 = normalize(e*(t2.x*h1.x+t2.y*h1.y)+f*(t2.y*h1.x-t2.x*h1.y)+1e-6); }
  float blink9(float x, float hold, float shuts, float opens){ return smoothstep(0.,shuts,x)*(1.-smoothstep(shuts+hold,shuts+hold+opens,x)); }      // seconds: goes shut, stays, opens again
  void main(){ dev = room.w; mat4 G = fetch(int(room.x)); int m = named(int(room.y)); vec4 ei = back(G,uEyeIn); float away = acosh(max(ei.w,1.)); vec3 eye = ei.xyz/ei.w; vEyeL = eye; float plainFar = 1.-smoothstep(2.1,2.75,away); vClock = room.z; R = mat3(told(3).xyz,told(4).xyz,-told(5).xyz); vFrame = R; wider = vWide = widen(eye,R[2]); f1 = told(1).w; fallen = 1.-uFall*.5*smoothstep(.52,.66,length(eye));
    vec3 u = dirOf(at.xy), t3; float id = lie.w; frameAt(u,vec2(cos(lie.x),sin(lie.x)),t3); if (margin(R*tight(u))<.02+at.z*1.3*finer(u)) { gl_Position = vec4(2.,2.,2.,1.); return; } if (uFall>.5) on1 = met(length(eye))*plainFar; else { vec4 W = who4(m,uShow*lapF(eye,R*u*.6)); float q = clamp(W.z*1.7-.7*.6*1.2,0.,1.); q = q*q*(3.-2.*q); on1 = mix(visaged(int(W.x)),visaged(int(W.y)),q)*walled(length(eye))*plainFar*atBack(R[2],eye,R*tight(u)); } vOn = on1; uTime = tick(room.z,apart(eye,R*u*.62))+eddy(R*u*.62); float t = uTime;
    vec3 u1 = sway(u,t,1.), s3 = normalize(cross(u1,t3)); float h = rise(u)+(uBuilt>3.5 ? .115 : .03); vP = zOf(u1); vec3 mid = wall(u1,h), ex = (wall(normalize(u1+t3*.004),h)-mid)/.004*(SPAN/.80), ey = (wall(normalize(u1-s3*.004),h)-mid)/.004*(SPAN/.80), up = normalize(R[2]*-.30-mid), ez = up*(length(ex)+length(ey))*.5; float big = at.z*(1.+.10*sin(t*.7+id*2.1)*min(strong(5.),3.2)), r0 = fract(sin(id*12.99)*43758.5), r2 = fract(sin(id*78.2+3.)*12543.1);
    // its own bell odds, and they grow with the trip: first only a few look at you, at the end most do. The rest look about, each in its own time
    float will = bell(uNow*.045+r0*40.,id), stare = uAlive*smoothstep(-.05,.10,will+mix(-.30,.28,smoothstep(.35,1.,grown()))+.22*extra()); vec3 to = eye-mid; to = normalize(vec3(dot(to,normalize(ex)),dot(to,normalize(ey)),dot(to,up)));
    vec3 idle = normalize(vec3(.55*bell(uNow*.21+r2*30.,id+3.),.45*bell(uNow*.17+r0*30.,id+9.),1.)); vGaze = mix(idle,to,stare); vGaze.z = max(vGaze.z,.45); vGaze = normalize(vGaze);
    // the lids (owner, 2026-12-14: "some eyes never open and i dont see them open and close in sync periodically"). Each eye for itself: every 9 to 17 seconds it blinks, at times twice, at times shut a little longer, never more than about four seconds.
    float g = most(1.), T9 = mix(9.,17.,r0), c9 = uNow/T9+r2, s9 = fract(c9)*T9, k9 = floor(c9)*3.1+id*1.7, own = blink9(s9-2.,.05+min(4.*g*pow(abs(lean(k9,3.)),1.5),3.8),.14,.35)+step(.10,lean(k9,4.)*(.4+g))*blink9(s9-7.3,.05,.14,.35);
    // Every twelve seconds there is a moment for all of them: they shut slowly and open wide, all at once or as a wave running out from the face, once, twice or three times. Bell odds: on arrival half the moments come and most eyes join, at ten minutes nearly every moment comes and every eye joins
    float a9 = fract(uNow/12.)*12., m9 = floor(uNow/12.), th = mix(0.,-.42,uTrip)-.15*(PUSH9-1.), on9 = smoothstep(th-.03,th+.03,lean(m9,5.)), J = uAlive*on9*step(r0,.50+.65*g)*smoothstep(2.2,3.4,a9)*(1.-smoothstep(11.2,11.9,a9)), x9 = a9-4.-step(.15,lean(m9,6.))*acos(clamp(u.z,-1.,1.))*.6-r2*.10, n9 = lean(m9,7.)*(.35+g);
    float all = blink9(x9,.45,.5,.6)+step(.10,n9)*blink9(x9-1.9,.35,.45,.55)+step(.40,n9)*blink9(x9-3.8,.35,.45,.55), shut = uAlive*mix(own,all,J), wide1 = mix(clamp(.95+.30*bell(uNow*.06+r2*20.,id+5.)*g+.12*stare,.75,1.2),1.15,J);
    vKind = vec4(part.x,lie.y,id,shut); vec3 o, n1; if (part.x<.5) { o = part.yzw*vec3(1.20)+vec3(0.,0.,.30); n1 = part.yzw; }
    else { float x = part.y*2.2, s = part.w, v1 = part.z, e = max(1.-part.y*part.y,0.), rim = e*mix(1.02*wide1,-.04,shut), base = 1.30*sqrt(e)+.05; if (s<0.) rim = e*mix(.92*wide1,.10,shut); float w = min(v1*1.2,1.), in1 = max(v1*1.2-1.,0.); float y = mix(base,rim,w); float z1 = .30+1.42*sqrt(max(1.-part.y*part.y*.97-y*y/2.42,0.))*smoothstep(0.,.18,w+.02)-in1*1.6; o = vec3(x,y*s,z1*mix(.75,1.,e)); n1 = normalize(vec3(part.y*.9,y*s/1.3+s*(.15-in1*3.),.75)); }
    vB = part.x<.5 ? part.yzw : vec3(part.y,part.z,part.w); float sz = big; vec3 p = mid+(ex*o.x+ey*o.y+ez*o.z*1.0)*sz; vN = normalize(normalize(ex)*n1.x+normalize(ey)*n1.y+up*n1.z);
    { float r = length(p), le = length(eye); vec3 u2 = p/r; float edge = uAside>0. ? edgeOf(u2) : .66; if (uBuilt>2.5&&uAside>0.) r = mix(r,min(r*edge*1.01/tanh(atanh(.635)*f1),edge*.997),uAside*(1.-smoothstep(1.2,2.4,apart(eye,u2*min(le,edge*.999)))));      /* where you push through, the cables fill their room right into its corners */ float yield = (1.-smoothstep(mix(.15,.08,roam(eye,R[2])),mix(.50,.30,roam(eye,R[2])),apart(eye,u2*min(le,mix(.66,edge*.999,uAside)))))*max(step(dot(eye,R[2]),.6687),step(.01,uAside)), to = tanh(atanh(min(le,.9999))+mix(.26,.15,roam(eye,R[2]))); if (uAside>0.) to = mix(to,min(to,edge*.997),uAside); p = u2*mix(r,(r<to ? to-(to-r)*.15 : r),yield); }
    vFade = 1.-smoothstep(uSight-.7,uSight,away); vL = p; vD = apart(eye,p); vec4 V = uView*G*vec4(p,1.); if (uBend.w!=0.) V.xyz = swirl(away4(uView*G*vec4(mid,1.)))*V.xyz; gl_Position = projectionMatrix*V; }`;
export const gazeFragment = '#define WALLCAP\n' + common + rooms + skin + mural + `
  varying vec3 vL, vN, vB; varying vec2 vP; varying float vD, vOn; flat varying vec3 vGaze; flat varying vec4 vKind; flat varying float vFade, vClock, vWide; flat varying vec3 vEyeL; flat varying mat3 vFrame;
  void main(){ if (vOn<.5) discard; uTime = tick(vClock,vD)+eddy(vL); float t = uTime, part1 = vD-opens(vEyeL,vFrame[2])-mix(.035,.012,roam(vEyeL,vFrame[2]))*sin(vL.x*31.+t*1.3)*sin(vL.y*27.-t)*sin(vL.z*29.+t*.7); if (part1<0.) discard; if (uFall>.5&&length(vP)<.076+1.5*vWide*vWide) discard;
    vec3 n = normalize(vN), v = normalize(vEyeL-vL), lit = normalize(-vFrame[2]*.72+vFrame[0]*(.45+.35*sin(t*.23))+vFrame[1]*.60), c; float lam = .50+.80*max(dot(n,lit),0.), gloss, shine = max(dot(reflect(-v,n),lit),0.), id = vKind.z, ink = vKind.y;
    if (vKind.x<.5) { vec3 b = normalize(vB), g = normalize(vGaze), s1 = normalize(cross(vec3(0.,1.,0.),g)), s2 = cross(g,s1); float a = acos(clamp(dot(b,g),-1.,1.)), an = atan(dot(b,s2),dot(b,s1)), iris = .92, pup = iris*(.34+.10*bell(uNow*.3,id)+.06*uPulse), w1 = max(fwidth(a),.004);
      float ray = .5+.5*sin(an*31.+2.5*sin(an*7.+id)+a*6.), ray2 = .5+.5*sin(an*13.+id+3.*sin(a*9.)), k = (a-pup)/(iris-pup); vec3 dark = ink<.5 ? vec3(.015,.04,.30) : ink<1.5 ? vec3(.22,.0,.01) : vec3(.10,.06,.26), light = ink<.5 ? vec3(.07,.24,.86) : ink<1.5 ? vec3(1.0,.10,.04) : vec3(.50,.40,.95);
      vec3 ring = mix(light*1.25,dark,smoothstep(.05,1.,k))*(.62+.55*ray*(1.-.5*k)+.25*ray2); ring = mix(ring,dark*.5,smoothstep(.78,1.,k)); vec3 white = vec3(.74,.74,.92)*(1.-.35*smoothstep(1.0,1.5,a)); white = mix(white,vec3(.80,.22,.16),.35*smoothstep(.80,1.,sin(an*9.+id*3.+2.*sin(a*14.+id)))*smoothstep(.95,1.4,a));
      c = mix(ring,white,smoothstep(iris-w1,iris+w1,a)); c = mix(vec3(.004,.004,.012),c,smoothstep(pup-w1,pup+w1,a)); c *= mix(.55,1.,smoothstep(-.1,.75,b.z)); gloss = 1.4; shine = pow(shine,60.)*1.6; float hl = length(vec2(dot(b,s1)-.30,dot(b,s2)+.28)); c = mix(c,vec3(1.15),smoothstep(.17+w1,.17-w1,hl)*step(0.,dot(b,g))); c *= clamp(1.+strong(7.)*.25*sin(t*.9+id),.14,4.5); lam = mix(1.,lam,.45); }
    else { float f = vB.y, x = vB.x; float groove = .5+.5*sin(x*9.*vB.z+f*14.+id); c = mix(vec3(.62,.12,.015),vec3(1.0,.52,.07),.45+.40*groove); c = mix(c,vec3(1.1,.80,.26),smoothstep(.55,.80,f)*.8); c = mix(c,vec3(.16,.02,.01),smoothstep(.84,.95,f)); if (ink>1.5) c = mix(c,c.gbr,.15); gloss = .5; shine = pow(shine,24.); float f2 = fract(length(vP)*5.-t*.75+id)-.5; c *= clamp(1.+strong(6.)*(.9*exp(-f2*f2*60.)-.15),.14,4.5); }
    c = c*lam+shine*gloss*(.25+c*.6)+uGlow*.5*pow(1.-abs(dot(n,v)),3.); c *= .97+.06*uPulse; gl_FragColor = vec4(fog(c,vD,vFade),1.); }`;
export const muralFragment = '#define WALLCAP\n' + common + rooms + skin + mural + `
  varying vec3 vL; varying vec2 vP; varying float vD, vOn; flat varying float vFade, vClock; flat varying vec3 vEyeL; flat varying float vWide;
  // one cell: its stuff and its colours come from the picture, its drawing is made here, as fine as the screen
  vec3 part(int i, vec3 u, vec3 ux, vec3 uy, float edge, float t){
    vec4 c0 = cellAt(i,0), c1 = cellAt(i,1), c2 = cellAt(i,2), hot = cellAt(i,3), mid = cellAt(i,4), low = cellAt(i,5); vec3 t2 = cross(c0.xyz,c1.xyz); vec2 q = vec2(dot(u,c1.xyz),dot(u,t2))/c0.w, qx = vec2(dot(ux,c1.xyz),dot(ux,t2))/c0.w, qy = vec2(dot(uy,c1.xyz),dot(uy,t2))/c0.w; float l = length(q), px = max(length(qx),length(qy)), id = float(i);
    float sp = t*c1.w*.35, cs = cos(sp), sn = sin(sp); mat2 M = mat2(cs,-sn,sn,cs); if (c2.w>.5) M = mat2(1.); vec2 o = M*q; vec3 c, flame = mix(mid.rgb,hot.rgb,.22)*vec3(1.08,.88,.6);
    vec3 paint = textureGrad(uArt,onArt(c2.xy+o*c2.z*min(1.,.92/max(l,.01))),M*qx*c2.z*BAND*.7,M*qy*c2.z*BAND*.7).rgb;
    float an = atan(o.y,o.x), n1 = sin(an*3.+l*7.+id)+sin(an*5.-l*11.+id*2.);
    if (c2.w<.5) { float turn = an-4.0/.66*pow(max(l-.10,0.),.91)*1.0-id, arm = .5+.5*cos(turn*2.+.25*n1), thin = .5+.5*cos(turn*6.+l*9.+.8*n1), dust = .5+.5*sin(an*17.+l*38.+3.*n1), fade = 1.-smoothstep(.03,.12,px); c = low.rgb*.55; c = mix(c,mid.rgb,smoothstep(1.15,.25,l)*(.35+.65*arm)); c = mix(c,mid.rgb*1.15,.45*fade*thin*thin*smoothstep(1.,.3,l)); c = mix(c,hot.rgb*1.15,exp(-l*l*5.)*(.55+.45*arm)); c *= 1.-.30*fade*dust*smoothstep(.15,.6,l)*(1.-arm); c = mix(c,paint,.30*smoothstep(1.,.7,l)); c += hot.rgb*exp(-l*l*38.)*(.45+.35*strong(6.)*(1.+sin(t*.9+id)));
      vec2 g = o*13., gi = floor(g), gf = fract(g)-.5; float h = fract(sin(dot(gi,vec2(12.99,78.23))+id)*43758.5), h2 = fract(h*57.3); vec2 at2 = (vec2(h2,fract(h*131.7))-.5)*.6; float w1 = max(px*13.,.02), dot1 = smoothstep(.10+.10*h2+w1,.10+.10*h2-w1,length(gf-at2))*step(.58,h)*(1.-smoothstep(.15,.5,px*13.)); c = mix(c,hot.rgb*1.35,dot1*smoothstep(1.2,.3,l)*(.55+.45*sin(t*(1.+2.*h)+h*40.)*strong(5.))); }      // a galaxy: two arms, dust, stars
    else if (c2.w<1.5) { float w1 = sin(l*15.+2.4*n1-t*.8), w2 = sin(q.y*21.+3.*sin(q.x*7.+t*.4+id)+n1); c = mix(low.rgb,hot.rgb,.42+.22*w1+.18*w2); c = mix(c,paint,.35); c = mix(c,hot.rgb*1.3,smoothstep(.75,.95,.5+.5*sin((q.x+q.y*.6)*5.+n1*.6-t*.5))*.5); c *= .75+.45*smoothstep(0.,.25,edge); flame = cellAt(i<1 ? 1 : 0,4).rgb*1.2; }      // a pane of glass, with slow weather in it
    else if (c2.w>2.5) { vec2 d9 = cellAt(i,6).xy, y9 = vec2(-d9.y,d9.x)*sign(c1.w), k9 = vec2(c0.w/(SPAN/.80)*.62); vec2 b9 = q*k9, bx = qx*k9, by = qy*k9; return warm(textureGrad(uArt,onArt(c2.xy+d9*b9.x+y9*b9.y),(d9*bx.x+y9*bx.y)*BAND*.7,(d9*by.x+y9*by.y)*BAND*.7).rgb*.70*(.45+.55*smoothstep(0.,.14,edge)),.6); }      // a floor of the picture's own machinery, deep in the dark under the parts
    else { float w0 = an+.55*l*sin(id*3.)+.10*sin(l*6.+t*.5+id), N1 = 17.+2.*floor(mod(id,4.)), v = w0/(2.*PI)*N1, k0 = mod(floor(v),N1), f1 = fract(v)*2.-1., h1 = fract(sin(k0*91.7+id*13.)*4375.5), hi1 = sqrt(max(1.-f1*f1,0.)), rib1 = .5+.5*sin(l*(46.+30.*h1)-t*(.5+h1)); vec3 tube = textureLod(uArt,onArt(vec2(-.95+.33*h1,.36-.28*fract(h1*37.7))),3.).rgb; { float g2 = dot(tube,vec3(.33)); tube = max(mix(vec3(g2),tube,1.5),0.)*(.42/max(g2,.16)); } tube *= (.03+1.10*hi1*hi1*(.75+.25*f1))*mix(1.,.72+.28*rib1,1.-smoothstep(.1,.4,px*20.)); tube += tube*.9*pow(max(1.-abs(f1-.25)*2.2,0.),4.); float run = fract(l*.8-t*.22+h1)-.5; tube *= clamp(1.+strong(6.)*.9*exp(-run*run*70.),.14,4.5);      // hoses run from the coil to the edge
      c = mix(tube*(.55+.45*smoothstep(0.,.22,edge)),paint*1.2,smoothstep(1.02,.92,l)); flame = mid.rgb; }      // a coil in its ring
    float tongue = .10+.085*abs(sin(an*9.+1.7*sin(an*4.+id)+t*.22))+.05*abs(sin(an*21.-t*.35)), w3 = max(fwidth(edge),.004), lick = smoothstep(tongue+w3,tongue-w3,edge); if (c2.w<1.5) { c *= 1.-.45*smoothstep(tongue+.16,tongue,edge)*(1.-lick); c = mix(c,flame*(.50+.42*smoothstep(tongue,.02,edge)+.16*sin(an*31.+edge*40.+2.*sin(an*9.))),lick); }      // flames lick into it from the strands
    return c; }
  vec3 built(vec2 p0, vec3 u0, float t, out bool own){ vec3 u = sway(u0,t,-1.), ux = dFdx(u0), uy = dFdy(u0); ivec2 w = whoAt(u); float a = offCell(w.x,u), b = offCell(w.y,u); int i = a<=b ? w.x : w.y; own = i>254; if (own) return vec3(0.); float ra = w.x>254 ? .12 : cellAt(w.x,0).w, rb = w.y>254 ? .12 : cellAt(w.y,0).w, e = abs(b-a)/((w.x>254 ? 2.9 : pow(ra,-.75))+(w.y>254 ? 2.9 : pow(rb,-.75)))/mix(cellAt(i,0).w,.085,.7)*.62; vec3 c = part(i,u,ux,uy,e,t);
    float f = fract(acos(clamp(u.z,-1.,1.))*4.6-t*.75+1.5*sin(atan(u.y,abs(u.x))*4.))-.5; return c*clamp(1.+strong(6.)*(.9*exp(-f*f*60.)-.17),.14,4.5); }
  vec3 picture(vec2 p0, vec3 n, float t){
    if (uBuilt>2.5) { float g9; stir(p0,t,g9); hole = g9; vec3 u9 = dirOf(p0); float m9 = .5+.5*sin(dot(u9,vec3(7.,-5.,6.))+2.*sin(dot(u9,vec3(-4.,8.,5.))+t*.3)); return (uBuilt>3.5 ? (ROOMIS>.5 ? vec3(.30,.06,.02) : vec3(.17,.022,.008)) : (ROOMIS>.5 ? strands9(u9,t) : vec3(.010,.016,.030)))*(.5+m9)*(1.-(ROOMIS>.5 ? .3 : .8)*hole); }      // a woven wall has no picture on it at all: only solid parts, and darkness behind them (owner: "remove the image skin wall")
    if (uBuilt>.5) { bool own; vec3 c9 = built(p0,dirOf(p0),t,own); if (!own) { hole = 0.; if (uBuilt<1.5) { float g9; stir(p0,t,g9); hole = g9; } c9 = warm(c9,.28+1.5*dot(c9,vec3(.33))); return c9*(1.-.8*hole)*(.97+.06*uPulse); } }
    float gap; vec2 p = stir(p0,t,gap); hole = gap; vec2 dx = dFdx(p0), dy = dFdy(p0), u = onArt(p); vec3 c = textureGrad(uArt,u,dx*BAND*.6,dy*BAND*.6).rgb; c = max(c+(c-textureGrad(uArt,u,dx*BAND*3.,dy*BAND*3.).rgb)*SHARP,c*.5); float l0 = length(p), px = max(length(dx),length(dy));
    vec4 d = texture2D(uTurns,onDeep(p)); if (d.b>0.&&max(abs(p.x),abs(p.y))<.995) { vec2 o = p-d.rg; float l = length(o)/d.b, an = t*d.a*1.5, cs = cos(an), sn = sin(an); mat2 M = mat2(cs,sn,-sn,cs); c = mix(textureGrad(uArt,onArt(d.rg+M*o),M*dx*BAND,M*dy*BAND).rgb,c,smoothstep(.82,.99,l)); }      // the round things turn
    vec4 m = texture2D(uDeep,onDeep(p)); vec2 dr = (p-vec2(0.,.12))/max(l0,.05);
    { float w = l0*5.-t*.75+2.*dr.x+3.*sin(dr.y*4.), f = fract(w)-.5; c *= clamp(1.+m.g*strong(6.)*(1.5*exp(-f*f*60.)-.28),.14,4.5); }      // light runs out along the hoses
    { float e = length((vec2(abs(p.x),p.y)-EYE)/vec2(.055,.040)); float blue = smoothstep(.02,.35,c.b-c.r); c *= clamp(1.+blue*exp(-e*e*1.2)*(.05+.30*strong(7.)*(1.+sin(t*1.3))),.14,4.5); c += vec3(.0,.16,.26)*exp(-e*1.6)*(.03+.16*strong(7.)*(.5+.5*sin(t*1.3))); }      // the eyes burn
    { float b = exp(-pow(p.x/.13,2.))*smoothstep(.55,.85,p.y); c *= max(1.+b*strong(8.)*(.35*sin(p.y*26.-t*2.4)+.25*sin(p.y*61.-t*3.7)),.15); }      // the light above it streams up
    { float tip = m.b*m.b*smoothstep(.15,.5,c.r-c.b); c *= max(1.+tip*strong(9.)*.45*sin(t*1.1+atan(abs(p.x)-.36,p.y+.72)*5.),.15); }
    if (uFall>.5) c *= 1.-.8*smoothstep(0.,1.,gap); else if (gap>0.) { float y = (p0.y-LIPS)/.05; c = mix(c,vec3(.10,.01,.06)*(1.+y)+vec3(.0,.30,.42)*exp(-pow((p0.x)/.05,2.)-y*y*3.)*(.5+.5*sin(t*1.3)),gap); }
    const float E = .006; vec2 slope = vec2(textureLod(uDeep,onDeep(p+vec2(E,0.)),1.).r-textureLod(uDeep,onDeep(p-vec2(E,0.)),1.).r,textureLod(uDeep,onDeep(p+vec2(0.,E)),1.).r-textureLod(uDeep,onDeep(p-vec2(0.,E)),1.).r)/(2.*E); vec3 fn = normalize(vec3(-slope*.30,1.)); float s0 = dot(fn,normalize(vec3(.8*sin(t*.31),.5,.8)));      // a light that wanders over it
    return c*clamp(1.+.30*uAlive*(s0-.8),.8,1.15)*(.97+.06*uPulse)*mix(1.,.8,smoothstep(3.5,11.,length(slope))); }      // the picture has its own light in it: ours only plays over that
  void main(){ if (vOn<.02) discard; uTime = tick(vClock,vD)+eddy(vL); float t = uTime, part = vD-opens(vEyeL,uFaceTo)-mix(.035,.012,roam(vEyeL,uFaceTo))*sin(vL.x*31.+t*1.3)*sin(vL.y*27.-t)*sin(vL.z*29.+t*.7); if (part<0.) discard;
    wider = vWide; vec3 c = picture(vP,vec3(0.),t)*ribs(vP); c *= 1.-.15*textureLod(uDeep,onDeep(vP),2.).a; if (uFall>.5&&hole>.5) discard; gl_FragColor = vec4(fog(c+(part<.05 ? spec(part*9.)*pow(1.-part/.05,2.)*.16 : vec3(0.)),vD,vFade),1.); }`;

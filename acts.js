import { MOVES, EMOTIONS, HAND, MOVE, FEEL } from './moods.js'; import { SLOTS } from './slots.js';
// What the creatures do: 100 emotions and over 100 movements, listed in moods.js (owner, 2026-12-13).
// Each one's own clock draws what it feels and what it does; the face, head, body, arms and fingers follow.
// The sculptures themselves never change. A point on screen is carried back to where it was in the still sculpture, so any of them can act.
// Owner's hard rule: every act has bell-curve odds (small ones common, big ones rare) and grows with the time spent here (grown()).
//
// eye:   x, y, half width, half height of the main pair (x 0 = a single eye)   |  mouth: height, depth, size of the face, jaw (0 none, negative = no new opening)
// arm:   shoulder x, y, z, thickness (0 = no arms; it acts with its face, head and body)
// own:   height its limbs turn at, how far they lift, beat (wings), sway (tails, roots, robes)
// shut:  1 = it sleeps, and now and then opens its eyes
const RIG = {
  sleeper:   { eye: [.215,-.03,.125,.085], mouth: [-.45,.60,1,1], arm: [0.84,-1.5,-0.08,1],   own: [0,0,0,0], shut: 1 },
  king:      { eye: [.21,-.01,.15,.14],    mouth: [-.50,.56,1.15,1], arm: [0.9,-0.8,-0.1,0.62],  own: [0,0,0,.03] },
  serpent:   { eye: [.159,-.272,.093,.063],mouth: [-.583,.55,.74,1], arm: [0.6,-1.38,-0.05,1],            own: [.2,.16,.10,.07], shut: 1 },
  listener:  { eye: [.25,1.09,.21,.17],    mouth: [.66,.46,.72,1], arm: [0.34,0.2,-0.02,0.62],            own: [-.02,.42,0,.02] },
  widow:     { eye: [.133,-.118,.078,.053],mouth: [-.379,.55,.62,1], arm: [0.46,-1.02,-0.02,0.9],            own: [.2,.26,.10,.03], shut: 1 },
  many:      { eye: [.215,-.012,.135,.105],mouth: [-.45,.60,1,1], arm: [0.84,-1.5,-0.08,1],   own: [0,0,0,0] },
  maw:       { eye: [0,.10,.28,.28],       mouth: [-.60,.60,1,0], arm: [0,0,0,0],            own: [.1,.08,.08,.12] },
  plague:    { eye: [.22,.20,.12,.12],     mouth: [-.20,.90,1,0], arm: [0.5,-1.02,0.0,1],            own: [-1,.10,0,.04] },
  ram:       { eye: [.245,.12,.112,.112],  mouth: [-.46,.60,1.2,1], arm: [0.62,-1.2,0.02,1],    own: [-1.1,.06,.16,0] },
  deep:      { eye: [.30,.04,.145,.145],   mouth: [-.30,.50,1,0], arm: [0,0,0,0],            own: [-.3,.05,.06,.16] },
  ophanim:   { eye: [0,.15,.36,.36],       mouth: [-1.2,.3,1,0], arm: [0,0,0,0],            own: [.15,.14,.20,0] },
  tower:     { eye: [.192,-.361,.12,.094], mouth: [-.752,.54,.89,1], arm: [0.84,-1.5,-0.08,1],   own: [0,0,0,.04] },
  moth:      { eye: [.24,.50,.18,.21],     mouth: [.20,.30,1,0], arm: [0,0,0,0],            own: [.1,.16,.42,.04] },
  antler:    { eye: [.235,-.06,.10,.13],   mouth: [-.50,.50,1,0], arm: [0.72,-1.42,-0.1,0.9],  own: [0,0,0,.03] },
  weeper:    { eye: [.22,.08,.13,.21],     mouth: [-.42,.50,1.1,-.8], arm: [0.95,-1.58,-0.05,1],   own: [0,0,0,.05] },
  flower:    { eye: [0,.15,.47,.47],       mouth: [-.50,.3,1,0], arm: [0,0,0,0],            own: [.15,.16,.16,.10] },
  grin:      { eye: [.22,.14,.102,.102],   mouth: [-.32,.45,1.7,-.7], arm: [0.6,-1.18,-0.05,0.6], own: [0,0,0,.02] },
  hive:      { eye: [.215,-.03,.125,.085], mouth: [-.45,.60,1,1], arm: [0.5,-1.22,-0.02,0.9], own: [-.9,0,.14,.03], shut: 1 },
  hands:     { eye: [.25,.02,.078,.078],   mouth: [-.45,.60,1,1], arm: [0.84,-1.5,-0.08,1],            own: [.3,.22,.10,0] },
  mantis:    { eye: [.46,.77,.25,.35],     mouth: [.05,.40,1,0], arm: [0,0,0,0],            own: [-.3,.34,.05,.05] },
  split:     { eye: [.142,-.088,.09,.07],  mouth: [-.377,.22,.66,1], arm: [0.84,-1.5,-0.08,1],   own: [0,0,0,0] },
  roots:     { eye: [.129,-.107,.081,.063],mouth: [-.37,.52,.60,1], arm: [0.4,-0.95,0.0,0.9],            own: [.2,.16,.05,.10] },
  centipede: { eye: [.12,-.03,.14,.34],    mouth: [-.50,.40,1,0], arm: [0,0,0,0],            own: [.2,.16,.06,.06] },
  faceless:  { eye: [0,.28,.22,.36],       mouth: [-.15,.30,1,0], arm: [0,0,0,0],            own: [-.35,.44,.05,.04] },
  blacksun:  { eye: [0,.10,.64,.34],       mouth: [-.80,.3,1,0], arm: [0,0,0,0],            own: [.15,.10,.10,0] },
};
export const rigOf = names => names.flatMap(n => { const r = RIG[n]; return [r.eye, r.mouth, r.own, r.arm]; }), shutOf = names => names.map(n => RIG[n].shut ?? 0);

// What a creature is doing right now. Worked out once for each creature, not for each point on it.
export const PLAY = `
  uniform vec4 uRig[${SLOTS*4}]; uniform float uShut[${SLOTS}]; uniform highp sampler2D uMoves, uMoods; uniform vec4 uDirect; uniform float uBreath, uMet;
  // One act: time is cut into turns, every turn draws its size from the bell; below the middle nothing happens, the biggest are rare. x: size, y: left or right
  vec2 drawOf(float t, float len, float who, float k){ float n = floor(t/len+fract(who*.377+k*.21)), x = lean(mod(n,997.)*3.+who*17.,k), y = lean(mod(n,997.)*5.+who*11.,k+30.); return vec2(clamp(2.3*most(1.6)*max(x+.06,0.),0.,1.), y<0. ? -1. : 1.); }
  float partOf(float t, float len, float who, float k){ return fract(t/len+fract(who*.377+k*.21)); }
  // A muscle does not move at one speed: it goes quickly, slows as it arrives, stays a while, and lets go gently.
  float muscle(float f, float go, float stay, float end){ float u = clamp(f/go,0.,1.), d = clamp((f-stay)/(end-stay),0.,1.); return (1.-pow(1.-u,3.))*(1.-d*d*(3.-2.*d)); }
  // An eye shuts in a tenth of a second and takes three times as long to open. s: seconds since it began
  float lidAt(float s){ return s<0.||s>.55 ? 0. : s<.09 ? smoothstep(0.,.09,s) : 1.-smoothstep(.12,.50,s); }
  // Eyes shut at uneven moments, and one time in four twice in a row
  float blinkAt(float t, float who){ float u = t/4.1+who*.31, n = floor(u), r = fract(sin(n*12.9898+who*78.233)*43758.5453), at = (u-n-.08-.70*r)*4.1; return max(lidAt(at), r*7.-floor(r*7.)<.25 ? lidAt(at-.34)*.85 : 0.); }
  struct Act { vec4 head, face, lift, look, more, gaze, body, h[8]; };
  // head: tilt, nod, turn, lump.  face: lids right, lids left, smile, jaw.  look: cheeks, brow, one-sided.  more: worry, purse, tongue, tears.  gaze: x, y, flush, breath.  body: roll, lean, twist, bob
  // h: for each hand: wrist + spread, where the fingers point + thumb, where the palm looks + elbow, four fingers
  vec4 feel(int e, int i){ return texelFetch(uMoods,ivec2(i,e),0); }
  vec4 deed(int m, int i){ return texelFetch(uMoves,ivec2(i,m),0); } vec4 deed2(int a, int b, float f, int i){ return mix(deed(a,i),deed(b,i),f); }
  float unit(float n, float k){ return fract(sin(n*12.9898+k*78.233)*43758.5453); }
  // How far down a list this draw reaches: mild things are common, extreme ones rare, and the reach grows with time
  // The reach grows all the time, so a draw slowly climbs the list: it must never snap from one entry to the next. Feelings flow into their neighbour; a movement ebbs away at the crossing and comes back as the next
  float whichM(){ return 1.*1.62*fair(1.5); }      // how wide the draw of feelings reaches: grows with the trip
  float rankM(float n, float w, float k, int many, float m){ return min(abs(lean(mod(n,997.)*3.+w*17.,k))*m,.9999)*float(many); }
  float rank(float n, float w, float k, int many){ return rankM(n,w,k,many,floor(whichM()*4.)/4.); }      /* owner, 2026-12-17, recordings: "jitters and shakes for no reason": the draw was scaled by how far into the trip you are, a number that creeps every picture, so the same moment drew a different feeling or gesture again and again and faces snapped between them (every picture with the trip sped up). The reach now moves in steps of a quarter, and the feelings blend across each step (see e1b, e2b) */
  vec4 feel(float e, int i){ int a = int(e); return mix(feel(a,i),feel(min(a+1,99),i),smoothstep(.82,1.,e-float(a))); }
  float ebb(float m, float gate){ float f = fract(m); return smoothstep(0.,.08,f)*(1.-smoothstep(.92,.998,f))*smoothstep(0.,.004,gate); }
  Act actOf(int id, float t, bool own){ int a = id/200; float w = float(id%200)*1.37+.5, g = fair(1.9); Act o; float asleep = uShut[a], sc = uRig[a*4+1].z; vec4 arm = uRig[a*4+3];
    // what it feels: a new emotion every nine seconds or so. The face goes there in about a second, then lives a little
    float el = 9.1, eu = t/el+fract(w*.377), en = floor(eu), es = (eu-en)*el; float qM = whichM()*4., q0 = floor(qM)/4., qf = smoothstep(0.,1.,fract(qM)); float e1 = rankM(en-1.,w,11.,${EMOTIONS.length},q0), e2 = rankM(en,w,11.,${EMOTIONS.length},q0), e1b = rankM(en-1.,w,11.,${EMOTIONS.length},q0+.25), e2b = rankM(en,w,11.,${EMOTIONS.length},q0+.25); if (uDirect.z>.5) { e1 = e2 = e1b = e2b = uDirect.x; }
    float a1 = .62+.38*unit(en-1.,w), a2 = .62+.38*unit(en,w); if (uDirect.z>.5) a1 = a2 = 1.; float into = smoothstep(0.,1.1,es); into = 1.-(1.-into)*(1.-into);
    // what it does: every seven seconds it may start something, more often the longer you stay
    float ml = 7.3, mu = t/ml+fract(w*.713), mn = floor(mu), ms = (mu-mn)*ml; float mr = rankM(mn,w,15.,${MOVES.length},q0), mrB = rankM(mn,w,15.,${MOVES.length},q0+.25); int mv = int(mr), mvB = int(mrB); float mq = smoothstep(.75,1.,fract(qM)), oc = (.42+.45*uTrip)*min(uPush,1.)+.12*extra()-unit(mn,w+3.); float on = smoothstep(0.,.85,ms)*(1.-smoothstep(ml-1.15,ml-.1,ms))*mix(ebb(mr,oc),ebb(mrB,oc),mq); if (uDirect.z>.5) { mv = mvB = int(max(uDirect.y,0.)); on = uDirect.y<0. ? 0. : 1.; ms = uDirect.w; }      /* the gesture blends into the next draw over the last quarter of each step, never snaps (owner, 2026-12-17: "the head bends its neck at a weird angle very fast, like the clips are cut and stitched together") */
    on = on*on*(3.-2.*on); vec4 hd = deed2(mv,mvB,mq,14), ho = deed2(mv,mvB,mq,15), bd = deed2(mv,mvB,mq,16), bo = deed2(mv,mvB,mq,17), xt = deed2(mv,mvB,mq,18); float ph = ms*hd.w, sn = sin(ph), cs = cos(ph);
    vec4 F[5]; for (int i=0;i<5;i++) { F[i] = mix(mix(feel(e1,i),feel(e1b,i),qf)*a1,mix(feel(e2,i),feel(e2b,i),qf)*a2,into); vec4 xa = deed(mv,18), xb = deed(mvB,18); if (xa.x>=0.) F[i] = mix(F[i],feel(int(xa.x),i),on*.92*(1.-mq)); if (xb.x>=0.) F[i] = mix(F[i],feel(int(xb.x),i),on*.92*mq); }
    float lid = F[0].x, smile = F[0].y, jaw = F[0].z, brow = F[0].w, worry = F[1].x, cheek = F[1].y, purse = F[1].z, tongue = F[1].w, tears = F[2].x, one = F[2].w*(unit(w,5.)<.5 ? 1. : -1.), shake = F[3].w, slump = F[4].x, laugh = F[4].w;
    tongue = max(tongue,ho.w*on); jaw = max(max(jaw,xt.y*on),.42*tongue);
    // it lives: the face is never quite still, laughter bounces, sobs catch, fear trembles
    float ha = sin(t*5.5+1.5*sin(t*1.1)), tr = shake*(.6*sin(t*6.5+w)+.4*sin(t*9.7));      /* owner, 2026-12-17, recordings: "jitters and shakes for no reason": the tremble ran 5 and 7.5 times a second and the laugh bounced the jaw twice a second, on the figures' clock that runs faster still where a room speeds time up, so in a video (and on a slow screen) heads shook and jaws flapped. Now about once a second each */ smile += .10*g*bell(t*.6,w); brow += .12*g*bell(t*.7,w+3.); jaw = clamp(jaw*(1.+.35*laugh*ha)+.10*laugh*ha,0.,1.);
    vec2 wi = drawOf(t+1.7,6.7,w,13.); float wk = smoothstep(.12,.45,wi.x)*muscle(partOf(t+1.7,6.7,w,13.),.035,.10,.19)*(1.-on)*(1.-smoothstep(.3,.7,abs(lid))); if (uDirect.z>.5) wk = 0.; float blink = blinkAt(t,w)*step(uDirect.z,.5);
    float met = own ? uMet : 0.; lid -= met*.8; brow += met*.6;      // it notices you
    float rR = clamp(lid+blink,-1.,1.), rL = rR; if (wi.y>0.) { rR = max(rR,wk); rL += .25*wk; } else { rL = max(rL,wk); rR += .25*wk; }
    if (asleep>.5) { float up = max(max(on,met),smoothstep(.35,.75,max(abs(smile),max(abs(worry),-lid)))); up = max(up,smoothstep(.10,.70,drawOf(t,8.9,w,16.).x)*muscle(partOf(t,8.9,w,16.),.12,.70,.92)); if (uDirect.z>.5) up = 1.; rR = mix(1.,rR,up); rL = mix(1.,rL,up); }
    float ck = max(cheek,max(smile,0.)*.8); o.face = vec4(rR,rL,clamp(smile+wk*.35,-1.,1.1),jaw); o.look = vec4(ck+(wi.y>0. ? 1. : .2)*wk,ck+(wi.y>0. ? .2 : 1.)*wk,brow,one*.45); o.more = vec4(worry,purse,tongue,tears);
    // the eyes: they jump, rest, wander off into nothing, and come back to you
    float gn = t/1.35+w, gi = floor(gn), gm = smoothstep(0.,.10,fract(gn)); vec2 g0 = vec2(lean(mod(gi-1.,997.)*7.+w,41.),lean(mod(gi-1.,997.)*7.+w,42.)), g1 = vec2(lean(mod(gi,997.)*7.+w,41.),lean(mod(gi,997.)*7.+w,42.)); float away = smoothstep(-.1,.45,bell(t*.23,w+51.))*(1.-met)*(1.-on*.8)*step(uDirect.z,.5);
    o.gaze.xy = clamp(mix(g0,g1,gm)*(.18+1.5*away*g)+vec2(F[2].y,F[2].z)*(1.-met),-1.,1.); o.gaze.z = 0.;      /* a face keeps its own colours: feelings never tint the skin (owner, 2026-12-13) */ o.gaze.w = sin(uBreath*(1.+.25*F[4].z)+w*2.)*(.55+.45*min(1.+F[4].z,2.)*.7)+.35*laugh*ha;
    // head and body
    vec3 drift = vec3(.12*bell(t*.21,w+5.),.10*bell(t*.27,w+7.),.22*bell(t*.19,w+9.))*g*(1.-.6*on); float side = mix(unit(en-1.,w+9.)<.5 ? 1. : -1.,unit(en,w+9.)<.5 ? 1. : -1.,into); vec3 fh = vec3(F[2].w*0.+F[3].x*side,F[3].y,F[3].z*side);
    o.head = vec4(fh*(1.-on*.5*step(.01,abs(hd.x)+abs(hd.y)+abs(hd.z)))+drift+(hd.xyz+ho.xyz*sn)*on+vec3(.02,.02,.03)*tr+vec3(0.,.07,0.)*laugh*ha, .010*sin(t*.9+w));
    vec2 ln = drawOf(t+4.,13.7,w,19.); float near1 = ln.x*muscle(partOf(t+4.,13.7,w,19.),.22,.60,.98)*step(uDirect.z,.5);      // now and then it slowly brings its face close to yours
    o.body = (bd+vec4(bo.xyz*sn,bo.w*abs(bo.w)/max(abs(bo.w),1e-4)*cos(2.*ph)))*on+vec4(.012*tr,.24*near1+.05*slump*step(0.,slump),0.,-.07*slump+.03*laugh*ha+.006*tr);
    o.lift = vec4(.30*g*bell(t*.31,w+31.)+.5*on*sn*step(arm.w,.01), .30*g*bell(t*.28,w+32.)-.5*on*sn*step(arm.w,.01), (.35+g)*sin(t*1.6)*(.6+.4*bell(t*.2,w+33.)), on*step(.01,arm.w));      // the last: how far the whole body has turned to face you, so hands reach its face
    // arms: resting low in front, then the movement
    for (int k=0;k<2;k++) { int r = k*${HAND}, q = k*4; if (arm.w<.01) { for (int i=0;i<4;i++) o.h[q+i] = vec4(0.); continue; }
      vec4 x0 = deed2(mv,mvB,mq,r), x1 = deed2(mv,mvB,mq,r+1), x2 = deed2(mv,mvB,mq,r+2), x3 = deed2(mv,mvB,mq,r+3), x4 = deed2(mv,mvB,mq,r+4), x5 = deed2(mv,mvB,mq,r+5), x6 = deed2(mv,mvB,mq,r+6); float act = step(5.,x6.w)*on, beck = x6.w>5. ? x6.w-10. : x6.w, p1 = ph-x6.z, s1 = sin(p1), c1 = cos(p1); if (x0.w>.5) s1 = clamp(s1*3.,-1.,1.);
      vec3 d1 = vec3(bell(t*.37,w+21.+float(k)),bell(t*.41,w+23.+float(k)),bell(t*.33,w+25.+float(k))), P0 = vec3(.40,-1.85,.20)+d1*vec3(.14,.12,.12), F0 = vec3(-.85,-.15,.45), N0 = vec3(-.15,-.5,-.85);
      vec3 P = mix(P0,x0.xyz+x1.xyz*s1+x2.xyz*c1+d1*.03,act), Y = normalize(mix(F0,x3.xyz,act)), Z = normalize(mix(N0,x4.xyz,act)+1e-4); P += vec3(.30,.10,.25)*4.*act*(1.-act)*step(1.,P.y+1.7);      // on the way up a hand swings out and forward, not through the body
      Z = normalize(Z-Y*dot(Y,Z)); vec3 X = cross(Y,Z); float wg = x1.w*s1*act, fl = x2.w*s1*act; Y = normalize(Y+X*tan(wg)+Z*tan(fl)); Z = normalize(Z-Y*dot(Y,Z));
      vec4 c4 = mix(vec4(.25,.30,.35,.40),vec4(x5.yzw,x6.x),act); for (int i=0;i<4;i++) c4[i] += (x4.w*sin(p1*1.-float(i)*1.05)+beck*(.5+.5*s1)*(i==0||x5.z<.2 ? 1. : 0.))*act+.05*bell(t*.8,w+float(i)*3.+float(k)*7.);
      o.h[q] = vec4(P,mix(.2,x3.w,act)); o.h[q+1] = vec4(Y,mix(.3,x5.x,act)+.04*bell(t*.7,w+61.)); o.h[q+2] = vec4(Z,mix(-.8,x6.y,act)); o.h[q+3] = c4; }
    return o; }
  Act blendAct(Act a, Act b, float k, float aa, float ba){ a.head = mix(a.head,b.head,k); a.face = mix(a.face,b.face,k); a.lift = mix(a.lift,b.lift,k); a.look = mix(a.look,b.look,k); a.more = mix(a.more,b.more,k); a.gaze = mix(a.gaze,b.gaze,k); a.body = mix(a.body,b.body,k); float j = aa<.01 ? 1. : ba<.01 ? 0. : k; for (int i=0;i<8;i++) a.h[i] = mix(a.h[i],b.h[i],j); for (int k=1;k<8;k+=4) a.h[k].xyz = normalize(a.h[k].xyz+1e-4); return a; }
  // where the elbow goes when the wrist is there; an arm never stretches. The wrist comes back in the creature's own measure
  vec4 reach(vec3 mo, inout vec4 h0, vec4 h1, inout vec4 h2){ int A = (int(mo.x)/200)*4, B = (int(mo.y)/200)*4; vec4 a1 = uRig[A+3], b1 = uRig[B+3], m = mix(uRig[A+1],uRig[B+1],mo.z); if (a1.w<.01) a1 = b1; if (b1.w<.01) b1 = a1; vec3 S = mix(a1.xyz,b1.xyz,mo.z);
    h2.xyz = normalize(h2.xyz-h1.xyz*dot(h1.xyz,h2.xyz)); float sc = m.z, l1 = 1.06*sc, l2 = .98*sc, far = (l1+l2)*.985; vec3 W = vec3(0.,m.xy)+h0.xyz*sc, d = W-S; float L = max(length(d),1e-3); if (L>far) { d *= far/L; W = S+d; L = far; }
    vec3 u = d/L, pole = vec3(.9,h2.w,-.35); float a = clamp((L*L+l1*l1-l2*l2)/(2.*L),-l1,l1); pole = normalize(pole-u*dot(pole,u)); h0.xyz = W; return vec4(S+u*a+pole*sqrt(max(l1*l1-a*a,0.)),0.); }
  Act playing(vec3 mo, float t, bool own){ Act a = actOf(int(mo.x),t,own); if (mo.z>.001) a = blendAct(a,actOf(int(mo.y),t,own),mo.z,uRig[(int(mo.x)/200)*4+3].w,uRig[(int(mo.y)/200)*4+3].w); return a; }
`;
export const ACTS = `
  uniform vec4 uRig[${SLOTS*4}]; uniform float uShut[${SLOTS}];
  bool gSeeMouth = true;
  vec4 gEye, gMouth, gOwn, gHead, gFace, gLift, gLook, gPair, gMore, gGaze, gArm; float gShut, gJaw, gNeck; vec3 gS, gE0, gE1, gBase; mat3 gBody; bool gSee0 = false, gSee1 = false, gArms = false;
  float sminA(float a,float b,float k){ float h = max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
  float ellA(vec3 p, vec3 r){ float a = length(p/r), b = length(p/(r*r)); return b<1e-6 ? -min(r.x,min(r.y,r.z)) : a*(a-1.)/b; }
  float capA(vec3 p, vec3 a, vec3 b, float r, float s){ vec3 u = b-a; float t = clamp(dot(p-a,u)/dot(u,u),0.,1.); return length(p-a-u*t)-mix(r,s,t); }
  mat3 turnAll(vec3 r){ vec3 c = cos(r), s = sin(r); return mat3(c.x,-s.x,0., s.x,c.x,0., 0.,0.,1.)*mat3(1.,0.,0., 0.,c.y,s.y, 0.,-s.y,c.y)*mat3(c.z,0.,s.z, 0.,1.,0., -s.z,0.,c.z); }
  void act(vec3 mo){ int A = int(mo.x)/200, B = int(mo.y)/200; float k = mo.z; gPair = mix(uRig[A*4],uRig[B*4],k); vec4 a1 = uRig[A*4+3], b1 = uRig[B*4+3]; if (a1.w<.01) a1.xyz = b1.xyz; if (b1.w<.01) b1.xyz = a1.xyz; gArm = mix(a1,b1,k);
    gEye = k<.5 ? uRig[A*4] : uRig[B*4]; gShut = k<.5 ? uShut[A] : uShut[B]; gMouth = mix(uRig[A*4+1],uRig[B*4+1],k); gOwn = mix(uRig[A*4+2],uRig[B*4+2],k); gHead = vHead*vec4(1.,-1.,1.,1.); gFace = vLids; gLift = vLift; gLook = vLook; gMore = vMore; gGaze = vGaze; gJaw = .30*gFace.w; gNeck = gMouth.x-.34*gMouth.z;
    gBase = vec3(0.,-1.9,-.1); gBody = turnAll(vBody.xyz);
    gArms = gArm.w>.02; if (gArms) { gS = gArm.xyz; gE0 = mix(gS,vER.xyz,.55); gE1 = mix(gS,vEL.xyz,.55); } }
  // the shoulders grow out of the body; arms and hands are skins of their own (limbs.js)
  float shoulderA(vec3 p){ float w = gArm.w*gMouth.z; return min(capA(p,gS,gE0,.200*w,.085*w),capA(vec3(-p.x,p.yz),gS,gE1,.200*w,.085*w)); }
  // does this ray pass near the open mouth at all? If not, it never has to look at it again
  float nearSeg(vec3 ro, vec3 rd, vec3 a, vec3 b){ vec3 u = b-a, w = a-ro; float uu = dot(u,u), ur = dot(u,rd), wr = dot(w,rd), wu = dot(w,u), q = clamp((ur*wr-wu)/max(uu-ur*ur,1e-5),0.,1.); vec3 c = w+u*q; return length(c-rd*max(dot(c,rd),0.)); }
  void aimed(vec3 ro, vec3 rd){ gSee0 = gSee1 = false; if (gArms) { vec3 f = vec3(-1.,1.,1.); float r = .2*gArm.w*gMouth.z+.14+WIDE; gSee0 = nearSeg(ro,rd,gS,gE0)<r; gSee1 = nearSeg(ro*f,rd*f,gS,gE1)<r; }
    gSeeMouth = (gMouth.w*gJaw>.012||abs(gMouth.w)*gMore.z>.02)&&nearSeg(ro,rd,vec3(0.,gMouth.xy),vec3(0.,gMouth.x-.25*gMouth.z*gMore.z,gMouth.y+.1))<.62*gMouth.z+WIDE; }
  // carry a point of the acting creature back into the still sculpture
  // the chest fills and empties
  vec3 breathed(vec3 p){ float a = .045*gGaze.w*smoothstep(gNeck+.1,gNeck-.5,p.y); p.xz /= 1.+a; p.y -= a*.5; return p; }
  vec3 headed(vec3 p){ p = breathed(p); p.y -= gHead.w*smoothstep(-1.8,-.4,p.y); float hw = smoothstep(gNeck-.30,gNeck+.40,p.y); if (hw<=0.) return p; vec2 a = gHead.xy*hw, c = 1.-a*a*.5+a*a*a*a/24., n = a-a*a*a/6.; vec3 o = vec3(0.,gNeck,-.10); p -= o; p.xy = vec2(c.x*p.x-n.x*p.y,n.x*p.x+c.x*p.y); p.yz = vec2(c.y*p.y-n.y*p.z,n.y*p.y+c.y*p.z); return p+o; }
  vec3 still(vec3 p){ p = headed(p); float ax = abs(p.x), side = p.x<0. ? -1. : 1.;
    if (gOwn.y>.004&&ax>.34) { float th = gOwn.y*(side>0. ? gLift.x : gLift.y)*smoothstep(.34,.95,ax), c = cos(th), n = sin(th); vec2 v = vec2(ax-.30,p.y-gOwn.x); v = vec2(c*v.x+n*v.y,c*v.y-n*v.x); p.x = side*max(v.x+.30,0.); p.y = v.y+gOwn.x; }
    p.z -= gOwn.z*gLift.z*ax*ax*.8; if (gOwn.w>.004) { float end = smoothstep(.45,1.7,abs(p.y-.1)); if (end>0.) { p.x += gOwn.w*(.6+most(1.5))*sin(p.y*2.6+uTime*1.3)*end; p.z += gOwn.w*.8*sin(p.y*2.1-uTime*1.1)*end; } }
    float sc = gMouth.z, has = abs(gMouth.w); if (has>.01) { vec3 m = (p-vec3(0.,gMouth.xy))/sc; if (m.z>-.62&&m.y<1.2&&m.y>-1.25) { float front = smoothstep(-.62,-.18,m.z), mx = abs(m.x), J = has*gJaw, yy = m.y*m.y, xx = mx*mx;
      p.y += sc*J*front*smoothstep(0.,-.20-J,m.y)*(1.-smoothstep(-.60,-1.25,m.y));
      float gl = side>0. ? gLook.x : gLook.y, up = gFace.z+side*gLook.w*.55;
      if (yy+xx<.6) { float corner = smoothstep(.03,.30,mx)*exp(-yy*16.-xx*5.); p.y -= sc*up*front*(up>0. ? .19 : .27)*corner; p.z += sc*.05*max(up,0.)*front*corner;      // the corners go up and back, or down
        p.x /= 1.+(.50*max(gFace.z,0.)+.22*min(gFace.z,0.)-.42*max(gMore.y,0.)-.30*min(gMore.y,0.))*front*exp(-yy*22.-xx*4.); p.z -= sc*.09*max(gMore.y,0.)*front*exp(-yy*30.-xx*14.); }      // wider in a smile, narrower in a frown, pushed out in a kiss
      if (gl>.01) { float ball = exp(-pow((m.y-.20)*4.6,2.)-pow((mx-.31)*5.2,2.))*front*gl; p.y -= sc*.055*ball; p.z -= sc*.075*ball; }      // the cheek rises and fills, and pushes the lower lid up
      float by = (p.y-gPair.y-gPair.w*1.55)/sc, brow = front*exp(-pow(by*7.,2.)); if (brow>.01) { float in1 = exp(-mx*mx*22.), w = gMore.x; p.y -= sc*brow*(gLook.z*.085*(1.-.35*in1)*(1.+1.3*side*gLook.w)+(w>0. ? w*(.135*in1-.030) : w*(.045+.135*in1))); if (w<0.) { p.z += sc*.08*w*in1*brow; p.x *= 1.-.22*w*brow*exp(-mx*mx*9.); } } } }      // brows: up, drawn down and together, or lifted in the middle in grief
    { float wr = max(-gFace.x,0.), wl = max(-gFace.y,0.), w = side>0. ? wr : wl; if (gPair.x<.01) w = max(wr,wl); if (w>.01) { vec2 c = vec2(p.x-(gPair.x<.01 ? 0. : side*gPair.x),p.y-gPair.y), u = c/gPair.zw; float k = .20*w*exp(-dot(u,u)*.55); p.xy -= c*k; } }      // eyes open wide
    return p; }
  // the open mouth, measured where the creature is now
  float mouthA(vec3 p){ if (!gSeeMouth) return 9.; float J = gMouth.w*gJaw; vec3 m = (p-vec3(0.,gMouth.xy))/gMouth.z; float far = length(m); if (far>.75) return (far-.55)*gMouth.z; m = (headed(p)-vec3(0.,gMouth.xy))/gMouth.z; m.y += J*.48-gFace.z*2.2*m.x*m.x*(1.-.5*smoothstep(.08,.2,J)); return ellA(m,vec3(max(.135+.10*gFace.z-.07*gMore.y,.05),J*.60+.004,.15))*gMouth.z*.8; }
  // a tongue: out over the lower lip and down
  float tongueA(vec3 p){ float T = gMore.z*smoothstep(.0,.05,abs(gMouth.w)); if (!gSeeMouth||T<.03) return 9.; vec3 m = (headed(p)-vec3(0.,gMouth.xy))/gMouth.z; float J = max(gMouth.w*gJaw,.02), w = .07*sin(uTime*5.)*T; vec3 a = vec3(0.,-J*.75,-.12), b = vec3(0.,-J*.75-.02,.10+.06*T), c = vec3(w,-J*.75-.06-.30*T,.13+.05*T); m.x *= .62; return min(capA(m,a,b,.062,.066),capA(m,b,c*vec3(.62,1.,1.),.066,.048))*gMouth.z*.75; }
`;

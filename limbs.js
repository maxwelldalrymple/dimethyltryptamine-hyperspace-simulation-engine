// Arms and hands as real skin: one sculpted hand, meshed once when the page opens, bent at every joint on the graphics card (owner, 2026-12-13: hands must be smooth, never blocky, and cost nothing).
// The hand lies in its own space: x across (the thumb at minus x), y to the fingertips, z out of the palm; its size and joints match acts.js.
const FX = [-.150,-.050,.050,.150], FY = [.44,.47,.44,.38], FL = [.40,.45,.42,.32], FR = [.054,.054,.054,.046], FAN = [-.255,-.085,.085,.255], TH = .2;
const T0 = [-.12,.12,.04], TD = [[[-.80,.60,.18],[-.35,.62,.72],.23],[[-.60,.80,.10],[.45,.70,.55],.18],[[-.45,.90,.05],[.90,.30,.30],.13]];
const norm = v => { const l = Math.hypot(...v); return v.map(x => x/l); }, thumb = th => { const P = [T0], D = []; for (const [a, b, l] of TD) { const d = norm(a.map((x, i) => x+(b[i]-x)*th)); D.push(d); P.push(P.at(-1).map((x, i) => x+d[i]*l)); } return [P, D]; };
const [TP, TR] = thumb(TH);
const smin = (a, b, k) => { const h = Math.max(k-Math.abs(a-b), 0)/k; return Math.min(a, b)-h*h*k*.25; };
const cap = (p, a, b, r, s) => { let t = 0, u = 0; for (let i = 0; i < 3; i++) { const d = b[i]-a[i]; t += (p[i]-a[i])*d; u += d*d; } t = Math.min(Math.max(t/u, 0), 1); return Math.hypot(p[0]-a[0]-(b[0]-a[0])*t, p[1]-a[1]-(b[1]-a[1])*t, p[2]-a[2]-(b[2]-a[2])*t)-r-(s-r)*t; };
const ell = (p, c, r) => { const q = p.map((x, i) => x-c[i]), a = Math.hypot(...q.map((x, i) => x/r[i])), b = Math.hypot(...q.map((x, i) => x/r[i]**2)); return b < 1e-6 ? -Math.min(...r) : a*(a-1)/b; };
const digit = (p, f) => { const s = Math.sin(FAN[f]), c = Math.cos(FAN[f]), at = l => [FX[f]+s*l, FY[f]+c*l, 0], L = FL[f], r = FR[f], k = .022; return smin(smin(cap(p, at(0), at(L*.46), r*1.14, r), cap(p, at(L*.46), at(L*.77), r*1.06, r*.92), k), cap(p, at(L*.77), at(L), r*.98, r*.78), k); };
function handAt(p) { let d = ell(p, [0,.25,-.005], [.225,.285,.095]); d = smin(d, cap(p, [0,-.08,0], [0,.16,0], .090, .125), .08); d = smin(d, Math.hypot(p[0]+.10, p[1]-.17, p[2]-.05)-.085, .06);
  for (let f = 0; f < 4; f++) d = smin(d, digit(p, f), .035); d = smin(d, smin(smin(cap(p, TP[0], TP[1], .080, .062), cap(p, TP[1], TP[2], .064, .056), .02), cap(p, TP[2], TP[3], .058, .042), .02), .04);
  for (let f = 0; f < 4; f++) { const s = Math.sin(FAN[f]), c = Math.cos(FAN[f]), l = FL[f]*.90, n = [FX[f]+s*l, FY[f]+c*l, -FR[f]*.62]; d = -smin(-d, ell(p, n, [.030,.044,.018])*1.0+.0, .010); d = smin(d, ell(p, [n[0], n[1], n[2]+.006], [.026,.040,.015]), .004); }      // nails
  return d; }
// Smooth skin from a solid: one point in every little cube the surface passes through, set where it crosses
function skin(h) { const lo = [-.64,-.22,-.20], n = [1.16, 1.30, .56].map(x => Math.ceil(x/h)), id = (x, y, z) => x+n[0]*(y+n[1]*z), D = new Float32Array(n[0]*n[1]*n[2]), V = new Int32Array(D.length).fill(-1), P = [], N = [], I = [];
  for (let z = 0; z < n[2]; z++) for (let y = 0; y < n[1]; y++) for (let x = 0; x < n[0]; x++) D[id(x,y,z)] = handAt([lo[0]+x*h, lo[1]+y*h, lo[2]+z*h]);
  for (let z = 0; z < n[2]-1; z++) for (let y = 0; y < n[1]-1; y++) for (let x = 0; x < n[0]-1; x++) { const c = []; for (let k = 0; k < 8; k++) c.push(D[id(x+(k&1), y+(k>>1&1), z+(k>>2))]); let m = 0; const q = [0,0,0];
    for (let a = 0; a < 8; a++) for (const b of [1,2,4]) if (!(a&b) && (c[a] < 0) !== (c[a|b] < 0)) { const t = c[a]/(c[a]-c[a|b]); q[0] += (a&1)+(b === 1 ? t : 0); q[1] += (a>>1&1)+(b === 2 ? t : 0); q[2] += (a>>2)+(b === 4 ? t : 0); m++; }
    if (!m) continue; let p = [lo[0]+(x+q[0]/m)*h, lo[1]+(y+q[1]/m)*h, lo[2]+(z+q[2]/m)*h], g; const e = .004; for (let k = 0; k < 2; k++) { const d = handAt(p); g = norm([0,1,2].map(i => { const s = [...p]; s[i] += e; return handAt(s)-d; })); p = p.map((v, i) => v-g[i]*d*.8); }
    V[id(x,y,z)] = P.length/3; P.push(...p); N.push(...g); }
  for (let z = 1; z < n[2]-1; z++) for (let y = 1; y < n[1]-1; y++) for (let x = 1; x < n[0]-1; x++) { const d0 = D[id(x,y,z)] < 0; [[1,0,0],[0,1,0],[0,0,1]].forEach(([a, b, c]) => { if (d0 === (D[id(x+a,y+b,z+c)] < 0)) return; const u = a ? [0,1,0] : b ? [0,0,1] : [1,0,0], v = a ? [0,0,1] : b ? [1,0,0] : [0,1,0], at = (i, j) => V[id(x-u[0]*i-v[0]*j, y-u[1]*i-v[1]*j, z-u[2]*i-v[2]*j)], q = [at(0,0), at(1,0), at(1,1), at(0,1)]; if (q.some(i => i < 0)) return; I.push(q[0],q[1],q[2],q[0],q[2],q[3]); }); }
  return { P, N, I }; }
// part: 0 palm, 1..4 fingers, 5 thumb (y: how far along it, in bones), 6 arm (position: round it, y: along it). z: which side of the body
export function limbs(h, around, along) { const s = skin(h), P = [], N = [], K = [], I = [];
  for (const side of [1, -1]) { let base = P.length/3; for (let i = 0; i < s.P.length/3; i++) { const p = s.P.slice(i*3, i*3+3); let best = .03, kind = 0, w = 0; const palm = ell(p, [0,.25,-.005], [.225,.285,.095]);
      for (let f = 0; f < 4; f++) { const d = digit(p, f); if (d < best && p[1] > FY[f]-.07) { best = d; kind = f+1; } }
      if (p[0] < -.10) for (let k = 0; k < 3; k++) { const d = cap(p, TP[k], TP[k+1], .06, .05); if (d < best && !(kind && p[1] > .5)) { best = d; kind = 5; const u = TP[k+1].map((x, j) => x-TP[k][j]), l = u[0]**2+u[1]**2+u[2]**2; w = k+Math.min(Math.max(p.reduce((a, x, j) => a+(x-TP[k][j])*u[j], 0)/l, 0), 1); } }
      P.push(...p); N.push(...s.N.slice(i*3, i*3+3)); K.push(kind, w, side); } for (const i of s.I) I.push(base+i);
    base = P.length/3; for (let j = 0; j <= along; j++) for (let i = 0; i < around; i++) { const a = i/around*2*Math.PI; P.push(Math.cos(a), Math.sin(a), 0); N.push(0, 0, 1); K.push(6, j/along, side); if (j < along) { const i2 = (i+1)%around, q = base+j*around; I.push(q+i, q+i2, q+around+i2, q+i, q+around+i2, q+around+i); } } }
  return { P, N, K, I }; }
const v3 = v => `vec3(${v.map(x => x.toFixed(5)).join(',')})`, v4 = v => `vec4(${v.map(x => x.toFixed(5)).join(',')})`;
export const BEND = `
  const vec4 FX = ${v4(FX)}, FY = ${v4(FY)}, FL = ${v4(FL)}, FAN = ${v4(FAN)};
  mat3 turnAll(vec3 r){ vec3 c = cos(r), s = sin(r); return mat3(c.x,-s.x,0., s.x,c.x,0., 0.,0.,1.)*mat3(1.,0.,0., 0.,c.y,s.y, 0.,-s.y,c.y)*mat3(c.z,0.,s.z, 0.,1.,0., -s.z,0.,c.z); }
  vec2 turn2(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x-s*p.y,s*p.x+c*p.y); }
  mat3 swing(vec3 a, vec3 b){ vec3 v = cross(a,b); float c = dot(a,b), k = 1./(1.+max(c,-.98)); return mat3(v.x*v.x*k+c,v.y*v.x*k+v.z,v.z*v.x*k-v.y, v.x*v.y*k-v.z,v.y*v.y*k+c,v.z*v.y*k+v.x, v.x*v.z*k+v.y,v.y*v.z*k-v.x,v.z*v.z*k+c); }
  // one point of the resting hand, carried to where the fingers are now
  void bendHand(inout vec3 p, inout vec3 n, vec2 part, vec4 curl, float spread, float th){
    if (part.x>.5&&part.x<4.5) { int f = int(part.x)-1; float c = curl[f], s0 = sin(FAN[f]), c0 = cos(FAN[f]), L = FL[f], fan = spread<0. ? (f==0 ? .26 : f==1 ? -.16 : 0.) : FAN[f]*spread; vec2 q = p.xy-vec2(FX[f],FY[f]); vec2 v = vec2(q.x*s0+q.y*c0,p.z), m = vec2(n.x*s0+n.y*c0,n.z); float ac = q.x*c0-q.y*s0, mc = n.x*c0-n.y*s0, al = v.x;
      float a1 = 1.5*c, a2 = 1.7*max(c,-.05), a3 = 1.15*max(c,0.), w1 = smoothstep(-.075,.06,al), w2 = smoothstep(L*.46-.05,L*.46+.05,al), w3 = smoothstep(L*.77-.04,L*.77+.04,al);
      v.x -= L*.77; v = turn2(v,a3*w3); v.x += L*.31; v = turn2(v,a2*w2); v.x += L*.46; v = turn2(v,a1*w1); m = turn2(m,a1*w1+a2*w2+a3*w3); fan = mix(FAN[f],fan,w1); float s = sin(fan), k = cos(fan);
      p = vec3(FX[f]+v.x*s+ac*k,FY[f]+v.x*k-ac*s,v.y); n = vec3(m.x*s+mc*k,m.x*k-mc*s,m.y); }
    else if (part.x>4.5) { vec3 d0 = normalize(mix(${v3(TD[0][0])},${v3(TD[0][1])},th)), d1 = normalize(mix(${v3(TD[1][0])},${v3(TD[1][1])},th)), d2 = normalize(mix(${v3(TD[2][0])},${v3(TD[2][1])},th)), q0 = ${v3(T0)}, q1 = q0+d0*.23, q2 = q1+d1*.18;
      mat3 R0 = swing(${v3(TR[0])},d0), R1 = swing(${v3(TR[1])},d1), R2 = swing(${v3(TR[2])},d2); float w0 = smoothstep(-.02,.45,part.y), w1 = smoothstep(.75,1.25,part.y), w2 = smoothstep(1.75,2.25,part.y);
      vec3 a = mix(p,q0+R0*(p-${v3(TP[0])}),w0), b = q1+R1*(p-${v3(TP[1])}), c = q2+R2*(p-${v3(TP[2])}), na = mix(n,R0*n,w0); n = normalize(mix(mix(na,R1*n,w1),R2*n,w2)); p = mix(mix(a,b,w1),c,w2); } }
  // along the arm: shoulder, a round elbow, a wrist that turns into the hand
  vec3 bow(vec3 a, vec3 b, vec3 c, float t, out vec3 dir){ dir = mix(b-a,c-b,t)+1e-5; return mix(mix(a,b,t),mix(b,c,t),t); }
  vec3 armAt(float u, vec3 S, vec3 E, vec3 W, vec3 Y, float size, out vec3 dir){ vec3 e0 = mix(E,S,.30), e1 = mix(E,W,.30), w0 = mix(W,E,.16), w1 = W+Y*.10*size; if (u<.34) { dir = e0-S; return mix(S,e0,u/.34); } if (u<.60) return bow(e0,E,e1,(u-.34)/.26,dir); if (u<.86) { dir = w0-e1; return mix(e1,w0,(u-.60)/.26); } return bow(w0,W,w1,(u-.86)/.14,dir); }
`;

// How many giants hang in a room, and where. Owner, 2026-12-14: "there can be up to 6 faces in one room - like a cube - one on each face",
// "the spacing between them should always be equal as the numbers grow". 1 alone, 2 opposite, 3 in a ring, 4 as a pyramid, 5 a ring of three with one above and one below, 6 a cube.
// Directions are in the first giant's own frame: it hangs on the wall at -z, up is y, z points from it to you.
import * as H from './hyper.js';
const a = Math.sqrt(3)/2, b = Math.sqrt(8)/3, F = [0,0,-1], up = [0,1,0], down = [0,-1,0];
export const PLACES = [[], [F], [F, [0,0,1]], [F, [a,0,.5], [-a,0,.5]], [F, [0,b,1/3], [b*a,-b/2,1/3], [-b*a,-b/2,1/3]], [F, [a,0,.5], [-a,0,.5], up, down], [F, [0,0,1], [1,0,0], [-1,0,0], up, down]];
export const REACH6 = [0, Math.PI, Math.PI/2, Math.PI/2, 1.231, 1.209, .9553];      // how far from its own middle each one's share of the wall reaches
const v3 = v => `vec3(${v.map(x => x.toFixed(6)).join(',')})`, all = PLACES.slice(1).flat();
export const glsl = `const vec3 PLACE[21] = vec3[21](${all.map(v3).join(',')}); vec3 placeOf(int n, int k){ return PLACE[n*(n-1)/2+k]; }
  mat3 turnOf(int n, int k){ vec3 z = -placeOf(n,k), u = abs(z.y)>.99 ? vec3(0.,0.,-z.y) : vec3(0.,1.,0.); u = normalize(u-z*dot(u,z)); return mat3(cross(u,z),u,z); }\n`;
const dot = (p, q) => p[0]*q[0]+p[1]*q[1]+p[2]*q[2], cross = (p, q) => [p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]], norm = v => { const l = Math.hypot(...v); return v.map(x => x/l); };
export const frame = (d, U) => { const f = d.map(x => -x), k = dot(f, U); let u = U.map((x, i) => x-k*f[i]); u = Math.hypot(...u) > 1e-5 ? norm(u) : norm(cross(f, [.31,.2,.9])); return [cross(u, f), u, f]; };      // as facing() in shaders.js
export const axis = (R, n, k) => { const w = PLACES[n][k]; return [0,1,2].map(i => R[0][i]*w[0]+R[1][i]*w[1]+R[2][i]*w[2]); };
// How many: u is the room's own draw, 0 to 1. Even when every effect is low a room may have up to six (owner, 2026-12-14: "rooms should be able to have up to 6 heads when the other efffects are low too"): then one is the rule and six is rare. The stronger it gets (s, 0 to 1), the more often there are many. Shares of 1, 3, 4, 5 and 6 (in the falling rooms every other three is a pair)
const LOW = [.66, .17, .09, .05, .03], HIGH = [.18, .24, .21, .18, .19], AMOUNT = [1, 3, 4, 5, 6]; export const many = (u, s) => { let sum = 0; for (let i = 0; i < 4; i++) { sum += LOW[i]+(HIGH[i]-LOW[i])*s; if (u < sum) return AMOUNT[i]; } return 6; };
// A room of this space cannot be stretched, so with more than three giants everything in it is made smaller and your stride shorter: it feels that much bigger (owner: "should the room size increase as the number of heads do > 3")
export const ROOMY = [1, 1, 1, 1, 1.2, 1.35, 1.5];
export const turned = (R, n, k) => { const z = PLACES[n][k].map(x => -x); let u = Math.abs(z[1]) > .99 ? [0,0,-z[1]] : [0,1,0]; const q = dot(u, z); u = norm(u.map((x, i) => x-q*z[i])); const x = cross(u, z), out = v => [0,1,2].map(i => R[0][i]*v[0]+R[1][i]*v[1]+R[2][i]*v[2]); return [out(x), out(u), out(z).map(a => -a)]; };      // as turnOf(), in the room's own directions; the last is the wall the giant hangs on
// The wall's parts sorted into pieces: seven rings round the face, eight pieces in each. A giant with a small share needs only the inner rings, and what is behind you is not drawn at all
const RINGS = [0, .50, .80, 1.06, 1.34, 1.68, 2.3, Math.PI+.01], AROUND = 8;
export function sorted(I, from, to, P, M, cells, small = 1) { const tight = w => w >= Math.PI ? Math.PI : 2*Math.atan(small*Math.tan(w/2));      // as tight() in shaders.js
  const B = (RINGS.length-1)*AROUND, n = (to-from)/3, bin = new Uint8Array(n), sum = new Uint32Array(B+1), near = new Uint32Array(n*3);
  for (let t = 0; t < n; t++) { const v = I[from+t*3]*3, z = P[v+2]; let x = P[v], y = P[v+1], w; if (z < -1.5 && -z-2 > 8388607) { const id = Math.trunc(-z-2-8388608)*4; w = Math.acos(Math.max(-1, Math.min(1, cells[id+2]))); x = cells[id]; y = cells[id+1]; } else w = (z > 0 ? z+.9 : Math.hypot(x, y))*.86/.80; let r = 0; while (r < RINGS.length-2 && w >= RINGS[r+1]) r++; bin[t] = r*AROUND+Math.min(AROUND-1, Math.floor((Math.atan2(y, x)/Math.PI*.5+.5)*AROUND)); sum[bin[t]+1]++; }
  for (let i = 0; i < B; i++) sum[i+1] += sum[i]; const at = sum.slice(); for (let t = 0; t < n; t++) { const o = at[bin[t]]++*3, f = from+t*3; near[o] = I[f]; near[o+1] = I[f+1]; near[o+2] = I[f+2]; }
  const pieces = []; for (let b = 0; b < B; b++) { if (sum[b+1] === sum[b]) continue; const r = b/AROUND | 0, a0 = ((b%AROUND)/AROUND*2-1)*Math.PI, a1 = a0+2*Math.PI/AROUND, to = (a, w) => [Math.cos(a)*Math.sin(w), Math.sin(a)*Math.sin(w), Math.cos(w)], lo = tight(RINGS[r]), hi = tight(Math.min(RINGS[r+1], Math.PI)); pieces.push({ key: b, start: sum[b]*3, count: (sum[b+1]-sum[b])*3, from: lo, at: [to((a0+a1)/2, (lo+hi)/2), to(a0, lo), to(a1, lo), to(a0, hi), to(a1, hi), to((a0+a1)/2, hi)],
    tune(k) { const q = w => w >= Math.PI ? Math.PI : 2*Math.atan(k*Math.tan(w/2)), l = q(RINGS[r]), g = q(Math.min(RINGS[r+1], Math.PI)); this.from = l; this.at = [to((a0+a1)/2, (l+g)/2), to(a0, l), to(a1, l), to(a0, g), to(a1, g), to((a0+a1)/2, g)]; } }); }      // tune: where the piece lies when the room feels bigger or smaller
  return { I: near, pieces }; }

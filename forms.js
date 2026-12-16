// Organic shapes: the chamber (one room of an endless smooth lattice) and the being.
import { dirs } from './hyper.js';
const RHO = Math.sqrt(1/Math.sqrt(5)), CH = 1/Math.sqrt(1-RHO*RHO), SH = RHO*CH, DISC = Math.sqrt(1-RHO*RHO);
const dt = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const unit = v => { const n = Math.hypot(...v); return v.map(x => x/n); };
const pairs = []; for (let i = 0; i < 12; i++) for (let j = i+1; j < 12; j++) if (dt(dirs[i], dirs[j]) > .4) pairs.push(i, j);
export const LEVELS = [.46, .32, .18];      // wall thickness: doors shut, half open, wide open

// Blended distance to the 30 edges. Walls meet at right angles in this space, so the exact
// distance to an edge is sinh²d = h_i² + h_j², and mirrored rooms join without a seam.
const hs = new Float64Array(12);
export function solidness(x, y, z) {
  const w = 1/Math.sqrt(Math.max(1-x*x-y*y-z*z, 1e-6)); let s = 0;
  for (let i = 0; i < 12; i++) hs[i] = (SH-CH*(dirs[i][0]*x+dirs[i][1]*y+dirs[i][2]*z))*w;
  for (let k = 0; k < 60; k += 2) s += Math.exp(-7*Math.hypot(hs[pairs[k]], hs[pairs[k+1]]));
  return -Math.log(s)/7;
}
export function solidSlope(p) {
  const e = 1e-4, f = (a, b, c) => solidness(p[0]+a, p[1]+b, p[2]+c);
  return unit([f(e,0,0)-f(-e,0,0), f(0,e,0)-f(0,-e,0), f(0,0,e)-f(0,0,-e)]);
}
const bisect = (f, a, b) => { for (let i = 0; i < 26; i++) { const m = (a+b)/2; if (f(m) > 0) a = m; else b = m; } return (a+b)/2; };
export function chamber(around, along) {
  const o = { position: [], p0: [], n0: [], p1: [], n1: [], p2: [], n2: [], polar: [], rims: [], face: [], axis: [], index: [] };
  const inr = RHO*Math.tan(Math.acos(1/Math.sqrt(5))/2)*1.0;   // centre of a wall to the middle of its side
  for (let f = 0; f < 12; f++) {
    const d = dirs[f], c = d.map(x => x*RHO), nb = dirs.find(v => Math.abs(dt(v, d)-1/Math.sqrt(5)) < 1e-6), k = dt(nb, d);
    const e1 = unit(nb.map((x, a) => x-k*d[a])), e2 = cross(d, e1), start = o.face.length;
    const P = (r, th) => c.map((x, a) => x+r*(Math.cos(th)*e1[a]+Math.sin(th)*e2[a]));
    for (let i = 0; i <= around; i++) {
      const th = i/around*2*Math.PI, w = 2*Math.PI/5, fold = ((th+w/2)%w)-w/2, edge = inr/Math.cos(fold);
      const rims = LEVELS.map(T => solidness(...P(1e-5, th)) < T ? 0 : bisect(r => solidness(...P(r, th))-T, 0, edge));
      for (let j = 0; j <= along; j++) {
        const s = j/along;
        o.position.push(...P(edge*s, th)); o.polar.push(th, edge/DISC, s); o.rims.push(rims[1]/DISC, rims[2]/DISC); o.face.push(f); o.axis.push(...e1);
        LEVELS.forEach((T, l) => {
          const q = P(rims[l]+(edge-rims[l])*s, th);
          const r = rims[l] > 0 && j === 0 ? 1 : bisect(v => solidness(q[0]*v, q[1]*v, q[2]*v)-T, .2, 1), p = q.map(x => x*r);
          o['p'+l].push(...p); o['n'+l].push(...solidSlope(p));
        });
        if (i < around && j < along) { const a = start+i*(along+1)+j, b = a+along+1; o.index.push(a, b, a+1, b, b+1, a+1); }
      }
    }
  }
  return o;
}

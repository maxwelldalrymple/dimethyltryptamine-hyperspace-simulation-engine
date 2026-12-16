// Hyperbolic 3-space, hyperboloid model: points (x,y,z,w) with x²+y²+z²-w² = -1.
// Matrices are row-major arrays of 16 that preserve that form.
export const I4 = () => [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];
export function mul(a, b) {
  const o = new Array(16);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++)
    o[r*4+c] = a[r*4]*b[c] + a[r*4+1]*b[4+c] + a[r*4+2]*b[8+c] + a[r*4+3]*b[12+c];
  return o;
}
export const dot = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2] - a[3]*b[3];

// Moving the viewer: both return the matrix to multiply on the LEFT of the view.
// c bends space: c = 0 is ordinary flat space, c = 1 is the hyperbolic world (curvature -c²).
// Points are projective (x,y,z,w); boost(c, p) is the motion that brings point p to the origin.
export function boost(c, p) {
  const q = p[0]*p[0]+p[1]*p[1]+p[2]*p[2], m = I4(); if (q < 1e-24) return m;
  const C = 1/Math.sqrt(1-c*c*q);
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) m[i*4+j] += (C-1)*p[i]*p[j]/q;
    m[i*4+3] = -C*p[i]; m[12+i] = -c*c*C*p[i];
  }
  m[15] = C; return m;
}
export function moveBy(x, y, z, c = 1) {    // travel a true distance along a camera-axes vector
  const d = Math.hypot(x, y, z); if (d < 1e-9) return I4();
  const t = c > 1e-4 ? Math.tanh(c*d)/(c*d) : 1; return boost(c, [x*t, y*t, z*t]);
}
// Split a view into where the viewer is (p) and which way they face (R), for any c.
export function split(v, c) {
  const [a,b,k,tx, d,e,f,ty, g2,h,i2,tz] = v, A = e*i2-f*h, B = f*g2-d*i2, D = d*h-e*g2, det = a*A+b*B+k*D;
  const p = [A*tx+(k*h-b*i2)*ty+(b*f-k*e)*tz, B*tx+(a*i2-k*g2)*ty+(k*d-a*f)*tz, D*tx+(b*g2-a*h)*ty+(a*e-b*d)*tz].map(x => -x/det);
  const m = mul(v, boost(c, p.map(x => -x))), R = [0,1,2].map(r => m.slice(r*4, r*4+3));
  for (let r = 0; r < 3; r++) {              // clear rounding drift
    for (let q = 0; q < r; q++) { const s = R[r][0]*R[q][0]+R[r][1]*R[q][1]+R[r][2]*R[q][2]; R[r] = R[r].map((x, n) => x-s*R[q][n]); }
    const n = Math.hypot(...R[r]); R[r] = R[r].map(x => x/n);
  }
  return { p, R };
}
const rot4 = R => [...R[0],0, ...R[1],0, ...R[2],0, 0,0,0,1];
export const join = ({ p, R }, c) => mul(rot4(R), boost(c, p));
export const joinInverse = ({ p, R }, c) => mul(boost(c, p.map(x => -x)), rot4([0,1,2].map(r => R.map(q => q[r]))));
export function turn(axis, a) {              // 0 = pitch, 1 = yaw, 2 = roll
  const c = Math.cos(a), s = -Math.sin(a), m = I4(), i = (axis+1)%3, j = (axis+2)%3;
  m[i*4+i] = c; m[j*4+j] = c; m[i*4+j] = -s; m[j*4+i] = s; return m;
}
// Free flight. Equation of motion: Dv/dt = DRAG * (want - v), D = covariant derivative.
// With no thrust the path is the exact geodesic x(s) = x cosh(s) + u sinh(s); drag only slows you along it.
// vel and want are in camera axes. Turning the camera does not turn the momentum.
export const DRAG = 2.4;
export function fly(view, vel, want, [pitch, yaw, roll], dt, c = 1) {
  const T = mul(turn(2, roll), mul(turn(0, pitch), turn(1, yaw)));
  let v = [0,1,2].map(r => T[r*4]*vel[0] + T[r*4+1]*vel[1] + T[r*4+2]*vel[2]);
  const f = Math.exp(-DRAG*dt), g = (1-f)/DRAG;             // exact over one step
  const hop = v.map((x, i) => want[i]*dt + (x-want[i])*g);
  v = v.map((x, i) => want[i] + (x-want[i])*f);             // moving along hop carries v parallel
  return { view: mul(moveBy(...hop, c), mul(T, view)), vel: v };
}
export function tidy(m) {                    // remove rounding drift (Lorentz Gram-Schmidt on rows)
  const R = [0,1,2,3].map(r => m.slice(r*4, r*4+4)), done = [];
  for (const r of [3,0,1,2]) {
    const v = R[r];
    for (const q of done) { const k = dot(v, q.v)*q.s; for (let i = 0; i < 4; i++) v[i] -= k*q.v[i]; }
    const n = Math.sqrt(Math.abs(dot(v, v)));
    for (let i = 0; i < 4; i++) v[i] /= n;
    done.push({ v, s: r === 3 ? -1 : 1 });
  }
  return R.flat();
}
// Viewer's own position in world coordinates = inverse(view) * origin
export const viewerPos = v => [-v[12], -v[13], -v[14], v[15]];

// ---- right-angled dodecahedron: tiles space 8 to a corner, 4 to an edge ----
const g = (1+Math.sqrt(5))/2, il = Math.hypot(1, g), rho = Math.sqrt(1/Math.sqrt(5));
export const dirs = [];
for (const a of [1,-1]) for (const b of [g,-g]) dirs.push([0,a,b],[a,b,0],[b,0,a]);
dirs.forEach(d => d.forEach((_, i) => d[i] /= il));
const ch = 1/Math.sqrt(1-rho*rho), sh = rho*ch;
export const normals = dirs.map(d => [d[0]*ch, d[1]*ch, d[2]*ch, sh]);
export const mirrors = normals.map(n => {
  const m = I4(), jn = [n[0], n[1], n[2], -n[3]];
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) m[r*4+c] -= 2*n[r]*jn[c];
  return m;
});

// Colour the 12 walls with 4 colours, no two neighbours alike, and read the colours as 3-bit codes.
// Gluing rooms whose codes cancel turns endless space into a closed one made of just 8 rooms.
export const wallColour = (() => {
  const col = Array(12).fill(-1), touch = (i, j) => dirs[i][0]*dirs[j][0]+dirs[i][1]*dirs[j][1]+dirs[i][2]*dirs[j][2] > .4;
  const go = i => { if (i === 12) return true;
    for (let k = 0; k < 4; k++) { if (col.some((x, j) => j < i && x === k && touch(i, j))) continue; col[i] = k; if (go(i+1)) return true; }
    col[i] = -1; return false; };
  go(0); return col;
})();
export const codeBits = [0,1,2].map(b => wallColour.reduce((m, k, i) => m | ((([1,2,4,7][k] >> b) & 1) << i), 0));
const odd = m => { let n = 0; while (m) { n ^= m & 1; m >>= 1; } return n; };
export const code = mask => odd(mask & codeBits[0]) | odd(mask & codeBits[1]) << 1 | odd(mask & codeBits[2]) << 2;

// The same mirrors for any bend of space, so a viewer can pass through any wall at any stage.
export const mirrorAt = (i, c) => {
  const d = dirs[i], k = 2/(1-c*c*rho*rho), L = [...d, -rho], D = [...d, c*c*rho], m = I4();
  for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) m[r*4+q] -= k*D[r]*L[q];
  return m;
};
export const wallPassed = p => dirs.findIndex(d => d[0]*p[0]+d[1]*p[1]+d[2]*p[2] > rho+1e-7);

// Every room whose centre is within `radius` of the origin, nearest first.
// mask: 12 parity bits, one per wall type crossed; stays consistent on every route.
export function tile(radius) {
  const maxW = Math.cosh(radius), seen = new Set(), cells = [{ m: I4(), mask: 0 }];
  const key = (x, y, z) => Math.round(x*50)+','+Math.round(y*50)+','+Math.round(z*50);
  const near = (x, y, z) => {                // tolerant lookup at rounding boundaries
    const f = v => { const s = v*50, r = Math.round(s); return Math.abs(Math.abs(s-r)-.5) < 1e-4 ? [Math.floor(s), Math.ceil(s)] : [r]; };
    for (const a of f(x)) for (const b of f(y)) for (const c of f(z)) if (seen.has(a+','+b+','+c)) return true;
    return false;
  };
  seen.add(key(0, 0, 0));
  for (let h = 0; h < cells.length; h++) {
    const { m, mask } = cells[h];
    for (let i = 0; i < 12; i++) {
      const R = mirrors[i], c = [0,0,0,0];
      for (let r = 0; r < 4; r++) c[r] = m[r*4]*R[3] + m[r*4+1]*R[7] + m[r*4+2]*R[11] + m[r*4+3]*R[15];
      if (c[3] > maxW || near(c[0], c[1], c[2])) continue;
      seen.add(key(c[0], c[1], c[2]));
      cells.push({ m: mul(m, R), mask: mask ^ (1 << i) });
    }
  }
  return cells.sort((a, b) => a.m[15] - b.m[15]);
}

// Flat (Klein) coordinates, where straight lines and planes stay straight and flat.
const sub = (a, b) => a.map((v, i) => v-b[i]), dt = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
function builder() {
  const pos = [], nor = [], strip = [];
  return { pos, nor, strip, poly(pts, t) {
    let n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0])), e = dt(n, pts[0]);
    const k = 1/Math.sqrt(dt(n, n)-e*e);
    for (let i = 1; i < pts.length-1; i++) for (const q of [0, i, i+1]) {
      pos.push(...pts[q]); nor.push(n[0]*k, n[1]*k, n[2]*k, e*k); strip.push(t[q]);
    }
  } };
}
export function frameGeometry(inset) {       // the beams of one room
  const B = builder(), adj = (i, j) => i !== j && dt(dirs[i], dirs[j]) > .4, verts = [];
  for (let i = 0; i < 12; i++) for (let j = i+1; j < 12; j++) for (let k = j+1; k < 12; k++)
    if (adj(i,j) && adj(j,k) && adj(i,k)) {
      const s = [0,1,2].map(a => dirs[i][a]+dirs[j][a]+dirs[k][a]), f = rho/dt(s, dirs[i]);
      verts.push({ f: [i,j,k], p: s.map(v => v*f) });
    }
  const at = (i, v) => v.p.map((c, a) => c + (dirs[i][a]*rho-c)*inset);
  for (const v of verts) B.poly(v.f.map(i => at(i, v)), [1,1,1]);
  for (let i = 0; i < 12; i++) for (let j = i+1; j < 12; j++) if (adj(i, j)) {
    const [a, b] = verts.filter(v => v.f.includes(i) && v.f.includes(j));
    B.poly([at(i,a), at(i,b), at(j,b), at(j,a)], [-1,-1,1,1]);
  }
  return B;
}
export function gemGeometry(r) {             // small 20-sided lamp at a room's centre
  const B = builder();
  for (let i = 0; i < 12; i++) for (let j = i+1; j < 12; j++) for (let k = j+1; k < 12; k++)
    if (dt(dirs[i],dirs[j]) > .4 && dt(dirs[j],dirs[k]) > .4 && dt(dirs[i],dirs[k]) > .4)
      B.poly([i,j,k].map(q => dirs[q].map(v => v*r)), [1,1,1]);
  return B;
}

export function wallGeometry(steps, inset) { // 12 walls, finely divided so they can buckle
  const o = { pos: [], uv: [], face: [], axis: [] }, adj = (i, j) => i !== j && dt(dirs[i], dirs[j]) > .4, disc = Math.sqrt(1-rho*rho);
  for (let f = 0; f < 12; f++) {
    const d = dirs[f], near = dirs.map((_, j) => j).filter(j => adj(f, j));
    const c0 = d.map(x => x*rho), e1 = (v => { const k = dt(v, d), w = v.map((x, a) => x-k*d[a]), n = Math.hypot(...w); return w.map(x => x/n); })(dirs[near[0]]), e2 = cross(d, e1);
    const R = Math.sqrt(Math.pow(rho*1.2584086, 2)-rho*rho)*(1-inset*.6);
    const corner = k => { const a = (k*2+1)*Math.PI/5; return [R*Math.cos(a), R*Math.sin(a)]; };
    for (let k = 0; k < 5; k++) {
      const A = corner(k), B = corner(k+1), P = (i, j) => [[(A[0]*i+B[0]*j)/steps, (A[1]*i+B[1]*j)/steps], 1-(i+j)/steps];
      const put = ([[x, y], e]) => { o.pos.push(...c0.map((v, a) => v+e1[a]*x+e2[a]*y)); o.uv.push(x/disc, y/disc, e); o.face.push(f); o.axis.push(...e1); };
      for (let i = 0; i < steps; i++) for (let j = 0; i+j < steps; j++) {
        [P(i,j), P(i+1,j), P(i,j+1)].forEach(put);
        if (i+j < steps-1) [P(i+1,j), P(i+1,j+1), P(i,j+1)].forEach(put);
      }
    }
  }
  return o;
}
export function dartGeometry() {             // "you", as seen from elsewhere in looped space
  const B = builder(), n = [0,0,-.34], l = [-.2,-.03,.16], r = [.2,-.03,.16], t = [0,.11,.12], b = [0,-.07,.1];
  for (const q of [[n,l,t],[n,t,r],[n,r,b],[n,b,l],[l,b,t],[r,t,b]]) B.poly(q, [1,1,1]);
  return B;
}

// Two directions square to the first wall's: these measure the way round a room.
export const side1 = (() => { const d = dirs[0], v = [1,0,0].map((x, i) => x-d[0]*d[i]), l = Math.hypot(...v); return v.map(x => x/l); })();
export const side2 = [dirs[0][1]*side1[2]-dirs[0][2]*side1[1], dirs[0][2]*side1[0]-dirs[0][0]*side1[2], dirs[0][0]*side1[1]-dirs[0][1]*side1[0]];

// The original entities as meshes of their own (owner, 2026-12-16: "i only want meshes - make the orgiranls messhes to", "I just want them to be meshes not the same as the fucking gods").
// Each original is a shape formula (sculptor.js). Its slices are drawn into a float picture and read back, and a surface is laid through the stack (surface nets): a mesh with its own shape and its own points, nothing shared with the gods.
// bake(entity, step) -> { pos: Float32Array, nor: Float32Array, col: Float32Array, idx: Uint32Array }. Runs in the page (needs window.hyper.stage).
import * as THREE from 'three';
import { describe, build } from './entities.js';
import { LO, HI } from './beings.js';
export function bake(e, step = .016, only = null) {
  const H = window.hyper, st = H.stage, R = H.renderer, mat = only || st.general, b = build(describe(e.text), e.name, e.family);
  st.G.value.forEach((x, i) => x.fromArray(b.g, i*4));
  const lo0 = [0, LO[1], LO[2]], hi = [HI[0], HI[1], HI[2]], n0 = lo0.map((l, i) => Math.ceil((hi[i]-l)/step)+1), [hx, ny, nz] = n0, nx = 2*hx, lo = [-HI[0], LO[1], LO[2]], n = [nx, ny, nz];      /* the formula draws one side (x from 0); the other is its mirror */
  const rt = new THREE.WebGLRenderTarget(hx, ny, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false });
  const old = R.getRenderTarget(), oldMat = st.quad.material; st.quad.material = mat; mat.uniforms.uLo.value.set(...lo0); mat.uniforms.uHi.value.set(...hi);
  const vol = new Float32Array(nx*ny*nz*4), slice = new Float32Array(hx*ny*4);
  for (let z = 0; z < nz; z++) { mat.uniforms.uZ.value = (z+.5)/nz; R.setRenderTarget(rt); R.render(st.scene, st.cam); R.readRenderTargetPixels(rt, 0, 0, hx, ny, slice); for (let y = 0; y < ny; y++) for (let x = 0; x < hx; x++) for (let c = 0; c < 4; c++) { const v = slice[(y*hx+x)*4+c]; vol[((z*ny+y)*nx+hx+x)*4+c] = v; vol[((z*ny+y)*nx+hx-1-x)*4+c] = v; } }
  R.setRenderTarget(old); st.quad.material = oldMat; rt.dispose();
  // the quad's uv runs over pixel edges: sample k sits at lo + (k+.5)/n of the span
  const at = (x, y, z) => vol[((z*ny+y)*nx+x)*4], P = (i, k) => lo[i]+(k+.5)/n[i]*(hi[i]-lo[i]);
  const vid = new Int32Array(nx*ny*nz).fill(-1), pos = [], nor = [], col = [], idx = [], tag = [];
  const coat = b.coat, skin = coat[0], iris = coat[4];
  for (let z = 0; z < nz-1; z++) for (let y = 0; y < ny-1; y++) for (let x = 0; x < nx-1; x++) {
    let mask = 0, c = [0, 0, 0], m = 0; const d = [];
    for (let k = 0; k < 8; k++) { const v = at(x+(k&1), y+(k>>1&1), z+(k>>2&1)); d.push(v); if (v < 0) mask |= 1 << k; }
    if (mask === 0 || mask === 255) continue;
    for (const [a, b2] of [[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]]) { if ((d[a] < 0) === (d[b2] < 0)) continue; const t = d[a]/(d[a]-d[b2]); for (let i = 0; i < 3; i++) { const ka = [(a&1), (a>>1&1), (a>>2&1)][i], kb = [(b2&1), (b2>>1&1), (b2>>2&1)][i]; c[i] += ka+(kb-ka)*t; } m++; }
    const gx = x+c[0]/m, gy = y+c[1]/m, gz = z+c[2]/m; vid[(z*ny+y)*nx+x] = pos.length/3;
    pos.push(P(0, gx), P(1, gy), P(2, gz));
    const o = ((Math.round(gz)*ny+Math.round(gy))*nx+Math.round(gx))*4; tag.push(vol[o+1], vol[o+2], vol[o+3]);
  }
  // realism (owner, 2026-12-16: "more realistic"): smooth normals from the shape itself, shadow in every crease (ambient occlusion from the shape), skin that varies like skin
  const cl = (v, a) => Math.max(0, Math.min(a-1.001, v)), tri = (X, Y, Z) => { X = cl(X, nx); Y = cl(Y, ny); Z = cl(Z, nz); const x0 = X|0, y0 = Y|0, z0 = Z|0, fx = X-x0, fy = Y-y0, fz = Z-z0; let v = 0; for (let k = 0; k < 8; k++) { const dx = k&1, dy = k>>1&1, dz = k>>2&1; v += at(x0+dx, y0+dy, z0+dz)*(dx ? fx : 1-fx)*(dy ? fy : 1-fy)*(dz ? fz : 1-fz); } return v; };
  const G = i => [(pos[i*3]-lo[0])/(hi[0]-lo[0])*n[0]-.5, (pos[i*3+1]-lo[1])/(hi[1]-lo[1])*n[1]-.5, (pos[i*3+2]-lo[2])/(hi[2]-lo[2])*n[2]-.5], cell = (hi[0]-lo[0])/n[0];
  const hsh = (x, y, z) => { const h = Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453; return h-Math.floor(h); }, vn = (x, y, z) => { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = [x-X, y-Y, z-Z].map(t => t*t*(3-2*t)); let v = 0; for (let k = 0; k < 8; k++) { const dx = k&1, dy = k>>1&1, dz = k>>2&1; v += hsh(X+dx, Y+dy, Z+dz)*(dx ? f[0] : 1-f[0])*(dy ? f[1] : 1-f[1])*(dz ? f[2] : 1-f[2]); } return v; };
  const fbm = (x, y, z) => vn(x, y, z)*.5+vn(x*2.1, y*2.1, z*2.1)*.3+vn(x*4.3, y*4.3, z*4.3)*.2, chrome = [.80, .82, .88], warm = [.55, .12, .10];
  for (let i = 0; i < pos.length/3; i++) {
    const [X, Y, Z] = G(i), g = [tri(X+.6, Y, Z)-tri(X-.6, Y, Z), tri(X, Y+.6, Z)-tri(X, Y-.6, Z), tri(X, Y, Z+.6)-tri(X, Y, Z-.6)], l = Math.hypot(...g) || 1, N = g.map(v => v/l); nor.push(...N);
    let occ = 0, w = 0; for (const d of [1.5, 3, 5, 8]) { const s = Math.max(0, tri(X+N[0]*d, Y+N[1]*d, Z+N[2]*d)/cell); occ += Math.min(1, Math.max(0, d-s)/d)/d**.35; w += 1/d**.35; } const ao = Math.max(.42, 1-.9*occ/w);      /* short rays only, a point found inside never counts more than full: long rays through thin ears and robes drew dark streaks */
    const eye = Math.min(tag[i*3], 1), chr = Math.min(tag[i*3+1], 1), glow = tag[i*3+2], px = pos[i*3], py = pos[i*3+1], pz = pos[i*3+2];
    const mott = fbm(px*9, py*9, pz*9), pore = vn(px*55, py*55, pz*55), cav = 1-ao;
    const sk = skin.slice(0, 3).map((c, k) => { let v = c*(.82+.36*mott)*(.94+.1*pore); v = v*(1-.45*cav)+warm[k]*.35*cav*c*2; return v; });
    const base = sk.map((c, k) => c*(1-chr)+chrome[k]*chr*(.85+.3*mott)), cc = base.map((c, k) => (c*(1-eye)+iris[k]*eye)*ao+glow*.4);
    col.push(...cc); }
  const V = (x, y, z) => vid[(z*ny+y)*nx+x];
  for (let z = 1; z < nz-1; z++) for (let y = 1; y < ny-1; y++) for (let x = 1; x < nx-1; x++) {
    const inside = at(x, y, z) < 0;
    for (const [dx, dy, dz, A, B] of [[1,0,0,[0,-1,0],[0,0,-1]],[0,1,0,[0,0,-1],[-1,0,0]],[0,0,1,[-1,0,0],[0,-1,0]]]) {
      if (x+dx >= nx || y+dy >= ny || z+dz >= nz) continue; if (inside === (at(x+dx, y+dy, z+dz) < 0)) continue;
      const q = [[0,0,0], A, [A[0]+B[0], A[1]+B[1], A[2]+B[2]], B].map(o => V(x+o[0], y+o[1], z+o[2])); if (q.some(v => v < 0)) continue;
      if (inside) idx.push(q[0], q[1], q[2], q[0], q[2], q[3]); else idx.push(q[0], q[2], q[1], q[0], q[3], q[2]);
    }
  }
  return { name: e.name, family: e.family, pos: new Float32Array(pos), nor: new Float32Array(nor), col: new Float32Array(col), idx: new Uint32Array(idx), grid: n };
}
// For looking: these meshes side by side in a plain lit scene, drawn into the page's canvas
export function show(meshes, cols = meshes.length, zoom = 1, ay = 0) {
  const H = window.hyper, R = H.renderer; H.hold(); const sc = new THREE.Scene(); sc.background = new THREE.Color(0x0b0d12);
  sc.add(new THREE.HemisphereLight(0xcfd8ff, 0x1a1410, .55));
  const key = new THREE.DirectionalLight(0xfff1e0, 3.2); key.position.set(3, 4, 5); sc.add(key);
  const fill = new THREE.DirectionalLight(0xbcd0ff, .9); fill.position.set(-5, 1, 3); sc.add(fill);
  const rim = new THREE.DirectionalLight(0xffffff, 2.6); rim.position.set(-1, 3, -6); sc.add(rim);
  meshes.forEach((m, k) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(m.pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(m.nor, 3)); g.setAttribute('color', new THREE.BufferAttribute(m.col, 3)); g.setIndex(new THREE.BufferAttribute(m.idx, 1));
    const o = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .7, metalness: 0, sheen: .35, sheenRoughness: .8, sheenColor: new THREE.Color(0xffd8c8) })); o.rotation.y = -.45; o.position.set((k%cols-(cols-1)/2)*4.2, -Math.floor(k/cols)*4.8, 0); sc.add(o); });
  const rows = Math.ceil(meshes.length/cols), cam = new THREE.PerspectiveCamera(30, R.domElement.width/R.domElement.height, .1, 100); cam.position.set(0, .2+ay-(rows-1)*2.4, (5+cols*4.6)/zoom); cam.lookAt(0, .2+ay-(rows-1)*2.4, 0);
  const tm = R.toneMapping, te = R.toneMappingExposure; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.1; R.setRenderTarget(null); R.render(sc, cam); R.toneMapping = tm; R.toneMappingExposure = te;
}

// Humanlike originals start from the gods' own real 3D model (owner, 2026-12-16: "if your going to make humonoids use the starting 3d models the gods use"):
// the scanned bust of figures.bin with two of the real faces of faces.bin blended in (picked by the entity's name, gaunt and grim ones likelier), then the entity's own horns, crowns, hats and ears baked from its formula and set on that head.
import { FIELDS } from './sculptor.js';
export const HUMAN = new Set([0, 8, 9, 10]);      // heads that are a human face: human, mask, clown, jewel
let REAL9 = null;
async function realData() { if (REAL9) return REAL9; const at = f => new URL('./sculpts/'+f, import.meta.url), json = async f => (await fetch(at(f))).json(), gz = async f => new Response((await fetch(at(f))).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [D, raw, F, rawF] = await Promise.all([json('figures.json'), gz('figures.bin'), json('faces.json'), gz('faces.bin')]), T = { uint8: Uint8Array, int16: Int16Array, uint16: Uint16Array, uint32: Uint32Array }, get = n => { const d = D.arrays[n]; return new T[d.type](raw, d.at, d.shape.reduce((a, b) => a*b)); };
  const ids = get('ids'), index = get('index'), tri = new Uint32Array(index.length); for (let i = 0; i < index.length; i++) tri[i] = ids[index[i]];
  return REAL9 = { NP: D.points, tri, her: get('pos_her'), old: Object.fromEntries(Object.keys(D.people).map(n => [n, get('pos_'+n)])), F, rawF, eye: D.people.her.eye }; }
const POOL = ['grim', 'gaunt', 'oldM', 'oldS', 'grim', 'gaunt', 'northM', 'greekM', 'eastM', 'southM', 'indiaM', 'andesM', 'isleM', 'oldW', 'westW', 'eastW', 'fatM', 'elfin'];
const hs9 = s => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0)/4294967296; };
function headOnly(st) { return st.head9 ??= new THREE.ShaderMaterial({ depthTest: false, uniforms: st.general.uniforms, vertexShader: st.general.vertexShader, fragmentShader: st.general.fragmentShader.replace('s=crownOf(s,q); s.x*=k; if(!is(g_body,0.)', 's.x*=k; if(!is(g_body,0.)') }); }
function extrasOnly(st) { return st.extras9 ??= new THREE.ShaderMaterial({ depthTest: false, uniforms: st.general.uniforms, vertexShader: st.general.vertexShader, fragmentShader: st.general.fragmentShader.replace('vec4 entity(vec3 p){ if(g_real>.5) return realOf(p);', 'vec4 entity(vec3 p){ { float k=g_hs; vec3 q=(p-vec3(0.,g_hy,g_hz))/k; vec4 s=vec4(9.,0.,0.,0.); s=crownOf(s,q); s.x*=k*.86; return s; }').replace('my+.03,mz+.06),vec3(', 'my-.03,mz+.25),vec3(').replace('my-.20*g_fang,mz+.09)', 'my-.06-.20*g_fang,mz+.28)') }); }      /* the real face stands about .2 further forward than the formula's: fangs go to its real mouth */
export async function bakeReal(e, step = .016) {
  const H = window.hyper, st = H.stage, R9 = await realData(), b = build(describe(e.text), e.name, e.family), names = Object.keys(FIELDS), G = k => b.g[names.indexOf(k)] ?? FIELDS[k];
  const a = POOL[Math.floor(hs9(e.name+'a')*POOL.length)], c = POOL[Math.floor(hs9(e.name+'c')*POOL.length)], w = .55+.25*hs9(e.name+'w'), mix = e.family === 'Demons' ? [['demon', .5], [a, .5]] : [[a, w], [c, 1-w]];
  const { NP, tri, her, old, F, rawF } = R9, U = 6/32767, P = new Float32Array(NP*3);
  for (const [n, wt] of mix) { const k = F.names.indexOf(n); if (k < 0) { const q = old[n]; for (let i = 0; i < NP; i++) for (let j = 0; j < 3; j++) P[i*3+j] += wt*q[i*4+j]*U; } else { const d = new Int16Array(rawF, k*NP*8, NP*4); for (let i = 0; i < NP; i++) for (let j = 0; j < 3; j++) P[i*3+j] += wt*(her[i*4+j]+d[j*NP+i])*U; } }
  // into the entity's head space: eyes at height 0, eye to mouth .45 as in the formula, eyes .60 forward; then its own head size and place
  const sc = .818, hsz = G('hs'), hy = G('hy'), hz = G('hz'), ez = .456;
  for (let i = 0; i < NP; i++) { const o = i*3; const x = P[o]*sc, y = P[o+1]*sc, z = (P[o+2]-ez)*sc+.60; P[o] = x*hsz; P[o+1] = y*hsz+hy; P[o+2] = z*hsz+hz; }
  const N = new Float32Array(NP*3); for (let i = 0; i < tri.length; i += 3) { const A = tri[i]*3, B = tri[i+1]*3, C = tri[i+2]*3, x1 = P[B]-P[A], y1 = P[B+1]-P[A+1], z1 = P[B+2]-P[A+2], x2 = P[C]-P[A], y2 = P[C+1]-P[A+1], z2 = P[C+2]-P[A+2], x = y1*z2-z1*y2, y = z1*x2-x1*z2, z = x1*y2-y1*x2; for (const V of [A, B, C]) { N[V] += x; N[V+1] += y; N[V+2] += z; } }
  for (let i = 0; i < NP; i++) { const o = i*3, l = Math.hypot(N[o], N[o+1], N[o+2]) || 1; N[o] /= l; N[o+1] /= l; N[o+2] /= l; }
  const skin = b.coat[0], iris = b.coat[4], ex = .2612*sc*hsz, ey = hy, ezz = .60*hsz+hz, er = .1316*sc*hsz, col = new Float32Array(NP*3);
  const hsh = (x, y, z) => { const h = Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453; return h-Math.floor(h); };
  for (let i = 0; i < NP; i++) { const o = i*3, x = P[o], y = P[o+1], z = P[o+2], de = Math.hypot(Math.abs(x)-ex, y-ey, z-ezz), eye = de < er*1.02 && z > ezz ? 1 : 0, m = .85+.3*(hsh(Math.floor(x*14), Math.floor(y*14), Math.floor(z*14))*.5+hsh(Math.floor(x*40), Math.floor(y*40), Math.floor(z*40))*.5); for (let j = 0; j < 3; j++) col[o+j] = eye ? iris[j] : skin[j]*m; }
  let top = -9; for (let i = 0; i < NP; i++) if (Math.abs(P[i*3]) < .12 && P[i*3+1] > top) top = P[i*3+1];
  const X = bake(e, step, extrasOnly(st)), Hd = bake(e, .03, headOnly(st)); let ftop = -9; for (let i = 0; i < Hd.pos.length; i += 3) if (Math.abs(Hd.pos[i]) < .12 && Hd.pos[i+1] > ftop) ftop = Hd.pos[i+1]; const drop = top-ftop;      /* the formula's own skull top, measured without its crown */ const nv = X.pos.length/3, up = new Int32Array(nv).map((_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }; for (let i = 0; i < X.idx.length; i += 3) { const a1 = root(X.idx[i]); up[root(X.idx[i+1])] = a1; up[root(X.idx[i+2])] = a1; } const low = new Map(); for (let i = 0; i < nv; i++) { const r = root(i); low.set(r, Math.min(low.get(r) ?? 9, X.pos[i*3+1])); } for (let i = 0; i < nv; i++) if (low.get(root(i)) > hy+.15*hsz) X.pos[i*3+1] += drop;      /* whole pieces only: a piece lying wholly above the eyes (hat, crown, horns) sits down on the real skull; ears and fangs stay */      /* hats, crowns and horns sit on the real skull, which is lower than the formula's */
  const n0 = NP, pos = new Float32Array((NP+X.pos.length/3)*3), nor = new Float32Array(pos.length), cc = new Float32Array(pos.length), idx = new Uint32Array(tri.length+X.idx.length);
  pos.set(P); pos.set(X.pos, NP*3); nor.set(N); nor.set(X.nor, NP*3); cc.set(col); cc.set(X.col, NP*3); idx.set(tri); for (let i = 0; i < X.idx.length; i++) idx[tri.length+i] = X.idx[i]+n0;
  return { name: e.name, family: e.family, pos, nor, col: cc, idx, faces: mix };
}

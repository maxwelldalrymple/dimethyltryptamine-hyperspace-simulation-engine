// Test helper (owner, 2026-12-15: "measure the heads against the walls to prove it - make sure it can never penetrate the wall EVER").
// With uTell9 on, every head shader (body, limbs, posed figures, hair, crowns, carvings) draws only the points that lie past their own room's wall,
// worked out from the very point drawn (past9() in shaders.js), in every room on screen, everything else hidden. Pictures: C nothing, T the tell, C again.
// A pixel where T differs from both C pictures is a part of a head past a wall. probe(spots, dirs) -> { views, past, worst }.
// ?wallkeep=0 turns the wall limit off: the test must then find crossings, or it proves nothing.
const DIRS = [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[.7,.7,0],[-.7,.7,0],[.7,-.7,0],[-.7,-.7,0],[0,.7,.7],[0,-.7,.7],[0,.7,-.7],[0,-.7,-.7],[.7,0,.7],[-.7,0,.7],[.7,0,-.7],[-.7,0,-.7],[.58,.58,.58],[-.58,.58,.58],[.58,-.58,.58],[.58,.58,-.58],[-.58,-.58,.58],[-.58,.58,-.58],[.58,-.58,-.58],[-.58,-.58,-.58]];
const wait = () => new Promise(r => requestAnimationFrame(() => setTimeout(r, 30)));
export let last = null;
export const probe = async (spots = [[0,0,.3],[0,0,.45],[.45,.1,0],[.2,.2,.2],[-.35,0,.1],[.1,-.35,.1]], dirs = DIRS, tol = 30, all = 0) => {
  const h = window.hyper, R = h.renderer, gl = R.getContext(), U = h.uniforms; R.setAnimationLoop(null);
  const hidden = new Map(), wall = m => /fetch\(/.test(m.vertexShader || '') && !/bool stand\(/.test(m.vertexShader);      // only the rooms' own walls and parts: the pose passes and the last pass must still draw
  const hide = () => { const scenes = new Set(), real = R.render.bind(R); R.render = (s, c) => { scenes.add(s); return real(s, c); }; try { h.render(); } finally { R.render = real; } for (const s of scenes) s.traverse(o => { if (o.isMesh && o.material) [o.material].flat().forEach(m => { if (wall(m) && !hidden.has(m)) { hidden.set(m, m.visible); m.visible = false; } }); }); };      // again each view: inside a head another set of rooms is drawn
  const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight, n = W*H*4, T = new Uint8Array(n), C = new Uint8Array(n), D = new Uint8Array(n);
  const shot = (buf, tell, only) => { U.uTell9.value = tell; U.uOnly9.value = only; for (let k = 0; k < 3; k++) h.render(); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, buf); };
  let past = 0, views = 0, worst = [null, 0]; const skipped = [], inside = [];
  try {
    for (const s of spots) for (const d of dirs) {
      try { h.look(s, d); h.step(.0001); } catch (e) { skipped.push([s, d, String(e).slice(0, 60)]); continue; } await wait(); hide();
      shot(C, 0, 2); shot(T, all ? 2 : 1, 0); shot(D, 0, 2);
      let lit = 0; for (let p = 0; p < n; p += 64) if (C[p]+C[p+1]+C[p+2] > 90) lit++; if (lit > n/64*.05) { inside.push([s, d]); await wait(); continue; }      // walls still showing with every wall hidden: you are inside a head, where another set of rooms is drawn; not a wall test
      const g = 4, w = W/g|0, hh = H/g|0, lum = (X, x, y) => { let t = 0; for (let b = 0; b < g; b++) for (let a = 0; a < g; a++) { const p = ((y*g+b)*W+x*g+a)*4; t += X[p]*.3+X[p+1]*.59+X[p+2]*.11; } return t/(g*g); };
      const rest = Y => { const d = new Float32Array(w*hh); for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) d[y*w+x] = lum(T, x, y)-lum(Y, x, y); const S = new Float64Array((w+1)*(hh+1)); for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) S[(y+1)*(w+1)+x+1] = d[y*w+x]+S[y*(w+1)+x+1]+S[(y+1)*(w+1)+x]-S[y*(w+1)+x]; const r = 10, o = new Float32Array(w*hh); for (let y = 0; y < hh; y++) for (let x = 0; x < w; x++) { const x0 = Math.max(x-r, 0), x1 = Math.min(x+r+1, w), y0 = Math.max(y-r, 0), y1 = Math.min(y+r+1, hh), m = (S[y1*(w+1)+x1]-S[y0*(w+1)+x1]-S[y1*(w+1)+x0]+S[y0*(w+1)+x0])/((x1-x0)*(y1-y0)); o[y*w+x] = Math.abs(d[y*w+x]-m); } return o; };      // what is left of the difference once its smooth part (a glow, a flash, the darkening at the edges) is taken off: a head has edges and grain
      const rc = rest(C), rd = rest(D), hit = new Uint8Array(w*hh); for (let i = 0; i < w*hh; i++) if (rc[i] > tol/3 && rd[i] > tol/3) hit[i] = 1;
      let c = 0; for (let y = 1; y < hh-1; y++) for (let x = 1; x < w-1; x++) { const i = y*w+x; if (hit[i] && hit[i-1] && hit[i+1] && hit[i-w] && hit[i+w]) c += g*g; }      // only with all four neighbours: a lone speck is not a part of a head
      views++; past += c; (probe.each ??= []).push(c); if (c > worst[1]) { worst = [[s, d], c]; last = { W, H, T: T.slice(), C: C.slice() }; }
      await wait();
    }
  } finally { U.uTell9.value = 0; U.uOnly9.value = 0; hidden.forEach((v, m) => m.visible = v); }
  return { views, past, worst, skipped: skipped.length, inside: inside.length };
};

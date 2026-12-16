// Test helper: how the giant, the small heads and the hands move. Open with ?face
const h = window.hyper, DEG = 57.3, buf = new Float32Array(19*11*4), at = (r, c) => [...buf.slice((r*19+c)*4, (r*19+c)*4+4)], dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
// p: the slider (1 is 100%). out: where the giant looks, measured from you, in degrees (share of time on you, and glancing left, right, up, down), fastest turn of the giant, the small heads and the hands in degrees a second [middle, fastest hundredth, most]
export const calm = (p = 1, secs = 80, d = .4, y = .4, fps = 30) => {
  h.renderer.setAnimationLoop(null); h.feel.power = p; h.faceAt = 20.6; h.stand(d, y); for (let i = 0; i < 90; i++) h.step(1/30); const S = { giant: [], small: [], hands: [] }, look = { you: 0, left: 0, right: 0, up: 0, down: 0 }, off = [], mouth = []; let was = null, n = 0;
  for (let i = 0; i < secs*fps; i++) { h.step(1/fps); if (i%30 === 0) h.faceAt = 20.6; h.render(); h.renderer.readRenderTargetPixels(h.stance, 0, 0, 19, 11, buf);
    const now = []; for (let r = 0; r < 11; r++) now.push(r < 9 ? at(r, 0).slice(0, 3) : [at(r, 11)[0]*.5, at(r, 12)[2]*.3, at(r, 12)[3]*.3, at(r, 13)[0]*.2].map(x => x*at(r, 4)[3]));
    const R = [3, 4, 5].map(c => at(0, c)), e = at(0, 6), seat = at(0, 2).map(x => -x), k = R.map(q => dot(q, e)), a2 = dot(seat, seat), ka = dot(k, seat), v = [0, 1, 2].map(j => { const par = seat[j]*ka/a2; return seat[j]+par+Math.sqrt(1-a2)*(k[j]-par); }), L = Math.hypot(...v), yaw = Math.atan2(v[0], v[2])*DEG, pit = Math.asin(v[1]/L)*DEG, a = now[0].map(x => x*DEG), o = [a[0]-yaw, a[1]-pit];
    n++; off.push([...o, yaw, pit, ...a]); mouth.push(at(0, 12)[1]); look[Math.hypot(...o) < 9 ? 'you' : Math.abs(o[0]) > Math.abs(o[1]) ? o[0] < 0 ? 'left' : 'right' : o[1] > 0 ? 'up' : 'down']++;
    if (was) for (let r = 0; r < 11; r++) S[r === 0 ? 'giant' : r < 9 ? 'small' : 'hands'].push(Math.max(...now[r].map((x, j) => Math.abs(x-was[r][j])))*DEG*fps); was = now; }
  const q = (a, f) => +a.sort((x, z) => x-z)[Math.min(a.length-1, Math.floor(a.length*f))].toFixed(1), mid = j => q(off.map(o => o[j]), .5); for (const k in look) look[k] = Math.round(look[k]/n*100);
  return { look, offYou: [mid(0), mid(1)], you: [mid(2), mid(3)], mouthOpen: +Math.max(...mouth).toFixed(2), speed: Object.fromEntries(Object.entries(S).map(([k, a]) => [k, [q(a, .5), q(a, .99), q(a, 1)]])) }; };

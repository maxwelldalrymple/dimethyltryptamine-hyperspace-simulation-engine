// Is the picture as sharp as this screen can show, and if not, why? Then put it right.
// On screen: add &sharpness to the address.   From code: const S = await import('./sharpness.mjs'); await S.check(); await S.fix();
// It compares what you are shown with the very same moment drawn with every pixel, in 64 places. It never moves you.
const TILES = 8, wait = ms => new Promise(r => setTimeout(r, ms)), h = () => hyper;
const c2 = document.createElement('canvas'), g2 = c2.getContext('2d', { willReadFrequently: true });
function shot(keep) {      // the detail in each of the 64 places: fine (one pixel) and broad (six pixels)
  const s = h().renderer.domElement, W = c2.width = s.width, H = c2.height = s.height; g2.drawImage(s, 0, 0); const d = g2.getImageData(0, 0, W, H).data, L = new Float32Array(W*H); for (let i = 0; i < L.length; i++) L[i] = d[i*4]*.25+d[i*4+1]*.65+d[i*4+2]*.1;
  const E = keep ? new Float32Array(L.length) : null, fineOf = new Float64Array(64), broadOf = new Float64Array(64), n = new Float64Array(64);
  for (let y = 6; y < H-6; y += 2) for (let x = 6; x < W-6; x += 2) { const i = y*W+x, q = Math.floor(y/H*TILES)*TILES+Math.floor(x/W*TILES); const e = (4*L[i]-L[i-1]-L[i+1]-L[i-W]-L[i+W])/4; if (E) E[i] = e; fineOf[q] += Math.abs(e); broadOf[q] += (Math.abs(L[i]-L[i+6])+Math.abs(L[i]-L[i+6*W]))/2; n[q]++; }
  return { E, W, H, fine: [...fineOf].map((v, q) => v/n[q]), broad: [...broadOf].map((v, q) => v/n[q]) };
}
const still = (frames = 10) => { for (let i = 0; i < frames; i++) { h().step(1e-5); h().render(); } return shot(true); };
function cost(frames = 24) { const gl = h().renderer.getContext(), px = new Uint8Array(4), t = []; for (let i = 0; i < frames; i++) { const a = performance.now(); h().step(1e-5); h().render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); if (i > 5) t.push(performance.now()-a); } return t.sort((a, b) => a-b)[Math.floor(t.length*.7)]; }
const sum = a => a.reduce((s, x) => s+x, 0), where = q => ['top', 'upper', 'middle', 'lower'][Math.floor(q/TILES/2)]+' '+['far left', 'left', 'right', 'far right'][Math.floor(q%TILES/2)];
const kept = (a, b) => sum(a.fine)/Math.max(sum(b.fine), 1e-6);

// how much of the true detail is there, place by place: detail in the wrong place counts as lost
const less = (v, all) => 1-Math.max(0, Math.min(v/Math.max(all, 1e-6), 1));
function lost(a, b) { const W = a.W, H = a.H, off = new Float64Array(64), all = new Float64Array(64); for (let y = 6; y < H-6; y += 2) for (let x = 6; x < W-6; x += 2) { const i = y*W+x, q = Math.floor(y/H*TILES)*TILES+Math.floor(x/W*TILES); off[q] += a.E[i]*b.E[i]; all[q] += b.E[i]*b.E[i]; } return { whole: less(sum([...off]), sum([...all])), at: [...off].map((v, q) => less(v, all[q])) }; }

export async function check() { const H = h(), r = H.renderer, top = r.getPixelRatio(), home = { p: H.state.pose.p.slice(), R: H.state.pose.R.map(a => a.slice()) }, was = H.fine, el = r.domElement, out = { problems: [] }; H.hold();
  try {
    const now = still(); H.fine = top; const best = still(), ms = cost(), gone = lost(now, best);
    out.sharpness = Math.round((1-gone.whole)*100); out.pixels = `${was.toFixed(2)} of ${top.toFixed(2)} a point`; out.frameMs = +ms.toFixed(1);
    if (was < top-.02) out.problems.push(`drawn with only ${Math.round(was*was/top/top*100)}% of your screen's pixels`);
    const want = Math.min(devicePixelRatio, 2), box = el.getBoundingClientRect(); if (Math.abs(el.width-box.width*want) > 2 || Math.abs(el.height-box.height*want) > 2) out.problems.push('the picture is stretched to fit the window');
    const worst = gone.at.map((v, q) => [best.fine[q] > 1.5 ? v : 0, q]).sort((a, b) => b[0]-a[0]).filter(x => x[0] > .12).slice(0, 3); out.softest = worst.map(([v, q]) => `${where(q)}: ${Math.round(v*100)}% of the detail lost`);
    // how much the light trail smears while you turn: the same turn, with and without it
    const turn = t => { H.trailBy = t; H.step(1/60); const p = H.state.pose; const R0 = p.R.map(a => a.slice()), p0 = p.p.slice(); for (let i = 0; i < 12; i++) { const a = (i-11)*.012, cs = Math.cos(a), sn = Math.sin(a); H.put({ p: p0, R: [R0[0].map((x, k) => x*cs+R0[2][k]*sn), R0[1].slice(), R0[2].map((x, k) => x*cs-R0[0][k]*sn)] }); H.render(); } const s = shot(); H.put({ p: p0, R: R0 }); return s; };
    const trail = H.trailBy; out.moving = Math.round(Math.min(kept(turn(trail), turn(0)), 1)*100); H.trailBy = trail; if (out.moving < 92) out.problems.push(`smeared while you turn: ${100-out.moving}% of the detail lost`);
    // places that stay soft even with every pixel: the picture itself is stretched there. Pixels cannot cure that
    const soft = best.fine.map((v, q) => [v/Math.max(best.broad[q], .1), q]).filter(x => best.broad[x[1]] > 4 && x[0] < SOFT).sort((a, b) => a[0]-b[0]); out.stretched = `${Math.round(soft.length/64*100)}% of the screen`; out.stretchedAt = [...new Set(soft.map(x => where(x[1])))].slice(0, 4); out.ratios = best.fine.map((v, q) => +(v/Math.max(best.broad[q], .1)).toFixed(2));
    if (ms > 16) out.problems.push(`this room is too heavy for full sharpness: ${ms.toFixed(0)} ms a picture, and smooth needs 16`);
  } finally { H.fine = was; H.put(home); H.go1(); }
  out.sharp = out.sharpness >= 95 && out.moving >= 92 && !out.problems.some(p => p.includes('stretched to fit')); return out; }
const SOFT = .10;

export async function fix() { const H = h(), top = H.renderer.getPixelRatio(), did = [], before = await check(); H.hold();
  try {
    H.renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); try { if (localStorage.sharp && +localStorage.sharp < top) { delete localStorage.sharp; did.push('forgot the soft setting kept from last time'); } } catch {}
    const was = H.fine; let f = H.renderer.getPixelRatio(); H.fine = f; while (f > was && cost() > 16) { f = Math.max(f*.94, was); H.fine = f; }      // never softer than it was
    if (f > was+.01) did.push(`drawing ${was.toFixed(2)} → ${f.toFixed(2)} pixels a point`);
    
  } finally { H.go1(); }
  let after = await check(); for (let k = 0; k < 4 && after.moving < 92; k++) { H.trailBy *= .4; after = await check(); if (!k) did.push('shortened the light trail'); } return { before, did: did.length ? did : ['nothing needed fixing'], after }; }

export async function show() { const d = document.createElement('pre'); d.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:99;margin:0;padding:12px 14px;max-width:min(420px,80vw);white-space:pre-wrap;background:#000c;color:#fff;font:13px/1.5 ui-monospace,monospace;border-radius:8px;cursor:pointer'; d.onclick = () => d.remove(); document.body.append(d);
  d.textContent = 'Checking sharpness…'; await wait(9000); while (document.visibilityState !== 'visible') await wait(500); const { before: b, did, after: a } = await fix();
  d.textContent = [`Sharpness ${a.sharpness}%   (was ${b.sharpness}%)`, `While turning ${a.moving}%   (was ${b.moving}%)`, `At full sharpness a picture takes ${a.frameMs} ms (smooth needs 16)`, '', 'Fixed: '+did.join('; '), ...(a.problems.length ? ['Left: '+a.problems.join('; ')] : []), ...(a.stretchedAt.length ? [`Stretched picture on ${a.stretched}: ${a.stretchedAt.join(', ')}`] : []), '', 'Click to close'].join('\n'); return a; }

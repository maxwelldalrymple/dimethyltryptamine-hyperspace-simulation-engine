// Test helper, loaded by hand in the browser: how long each part of the picture takes.
const h = window.hyper, gl = h.renderer.getContext(), px = new Uint8Array(4), w = h.world;
export const parts = { body: w.here[0], rim: w.rim }; w.rooms.forEach((r, i) => { parts[['full', 'next', 'mid', 'far', 'edge'][i]] = r; });
const all = Object.values(parts), show = (o, on) => on ? o.layers.enable(0) : o.layers.disableAll();
export async function T(n = 16) { const a = []; for (let i = 0; i < n; i++) { const t = performance.now(); h.render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); a.push(performance.now()-t); if (i%4 === 3) await new Promise(r => setTimeout(r, 15)); } a.sort((x, y) => x-y); return +a[Math.floor(n*.35)].toFixed(1); }
export async function profile() { const out = { all: await T() }; for (const k in parts) { all.forEach(o => show(o, false)); show(parts[k], true); out['only '+k] = await T(); } all.forEach(o => show(o, false)); out.none = await T(); all.forEach(o => show(o, true)); out.again = await T(); out.drawn = h.state.drawn; return out; }

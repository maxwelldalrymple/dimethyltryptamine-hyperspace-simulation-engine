// Test helper (owner, 2026-12-14: beings that follow, avoid, chase, flee, hang upside down, spin, turn, float, change faster or slower, come a crowd round the room at once, fuse).
// sheet(power): all twelve ways in one picture, each forced in every room (uWay), standing .55 from the being in a room that is no face. odds(): how the rooms share the twelve, and how strong.
const NAMES = ['follows', 'avoids', 'chases', 'runs away', 'upside down', 'spins', 'turns on an axis', 'floats', 'changes faster', 'changes slower', 'a crowd round the room', 'fused'];
const plain = h => { const S = h.state, id = S.mask ^ S.names[0]; for (let d = 0; d < 200; d += .1) { const b = S.beatOf(id, d), a = Math.floor(b); if (![a-1, a, a+1, a+2].some(n => h.visaged(((n%200)+200)%200) > 0) && b-a > .2 && b-a < .5) { S.devs[0] = d; return; } } };
export async function sheet(power = 2, dist = .55, spin = 2) { const L = await import('./look.mjs'), h = window.hyper; h.feel.power = power;
  return L.sheet(NAMES.map((n, k) => [k+' '+n, () => { h.uniforms.uWay.value = k; h.uniforms.uSpin.value = spin; h.uniforms.uMorphUp.value = 0; h.uniforms.uMorphDown.value = 0; h.stand(dist, .5); plain(h); }, 6]), 4, 420); }
export const off = () => { const h = window.hyper; h.uniforms.uWay.value = -1; };
// how many rooms of a thousand take each way, and how strong it is on average at this minute and slider (ways9 in main.js)
export const odds = () => { const h = window.hyper, n = Array(12).fill(0); for (let id = 0; id < 4096; id++) n[(id*29+(id >> 6)*13+(id >> 9)*5)%12]++; const s = id => Math.abs([0,1,2,3].reduce((a, b) => a, 0)); return n; };

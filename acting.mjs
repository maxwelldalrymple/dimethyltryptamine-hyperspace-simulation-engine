// Test helper, loaded by hand in the browser: puts a chosen creature in front of you and tells it what to feel and do, so each can be looked at on its own.
import { BEINGS } from './beings.js'; import { EMOTIONS, MOVES } from './moods.js'; import { sheet } from './look.mjs';
const h = window.hyper, direct = h.uniforms.uDirect.value; h.renderer.setAnimationLoop(null);
export { EMOTIONS, MOVES }; export const free = () => direct.set(0, 0, 0, 0), who = n => BEINGS.findIndex(b => b.name === n);
// n: creature, feeling and movement by name (null: none), at: seconds into the movement
export function show(n, feeling = 'calm', move = null, at = .5, dist = .42) { h.stand(dist); const s = h.state, id = s.mask ^ s.names[0], b = s.beatOf(id, 0); s.devs[0] = (((n-b)%200)+200)%200+.1; const e = EMOTIONS.indexOf(feeling), m = move ? MOVES.indexOf(move) : -1; if (e < 0 || (move && m < 0)) throw Error('no '+feeling+' '+move); direct.set(e, m, 1, at); }
const tile = (name, n, e, m, at, d) => [name, () => show(n, e, m, at, d), 3, .0001];
export const feelings = (from, to, n = 0, d = .26, cols = 5, sz = 400) => sheet(EMOTIONS.slice(from, to).map((e, i) => tile((from+i)+' '+e, n, e, null, 0, d)), cols, sz);
export const moves = (from, to, n = 0, at = .5, d = .42, cols = 5, sz = 400) => sheet(MOVES.slice(from, to).map((m, i) => tile((from+i)+' '+m, n, 'calm', m, at, d)), cols, sz);
export const film = (move, n = 0, d = .42, step = .12, count = 10, cols = 5, sz = 400) => sheet(Array.from({ length: count }, (_, i) => tile(move+' '+(i*step).toFixed(2), n, 'calm', move, i*step, d)), cols, sz);
export const all = (feeling, move, at = .5, d = .42, cols = 5, sz = 320) => sheet(BEINGS.map((b, i) => tile(b.name, i, feeling, move, at, d)), cols, sz);

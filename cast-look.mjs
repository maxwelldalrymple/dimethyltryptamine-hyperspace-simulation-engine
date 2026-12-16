// Test helper: sheets of entities, each held on stage in turn.
import { EVERYONE } from './cast.js'; import { sheet } from './look.mjs'; import { show } from './acting.mjs'; const h = window.hyper;
export { EVERYONE }; export const names = (list, cols = 6, sz = 300, d = .42, feeling = 'calm', move = null) => sheet(list.map(n => [n, () => { h.stage.hold(n); show(0, feeling, move, .5, d); }, 9, .05]), cols, sz);
export const family = (f, from = 0, to = 99, ...a) => names(EVERYONE.filter(e => e.family === f).slice(from, to).map(e => e.name), ...a);

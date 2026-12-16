// Test helper: the face room beside the picture it is made from, and the same room moving
import * as A from './acting.mjs?x'; import * as L from './look.mjs';
export async function film(n = 20, d = .5, count = 6, gap = 60, cols = 3, sz = 520) { return JSON.stringify(await L.sheet(Array.from({ length: count }, (_, i) => [String(i), () => i ? null : A.show(n, 'calm', null, .1, d), i ? gap : 20, .0167]), cols, sz))+JSON.stringify(L.bad()).slice(0, 900); }
export async function views(list, cols = 3, sz = 520) { await L.sheet(list.map(([n, d, a = 0, h = 0]) => [[n, d, a, h].join(' '), () => { A.show(n, 'calm', null, .1, d); hyper.stand(d, a, h); }, 20, .0167]), cols, sz); return JSON.stringify(L.bad()).slice(0, 900); }
export function near(x, y, w) { const s = document.getElementById('sh'), k = innerWidth/w; s.style.width = s.width*k+'px'; s.style.height = s.height*k+'px'; s.style.inset = 'auto'; s.style.left = -x*k+'px'; s.style.top = -y*k+'px'; }

// Test helper: one creature, one feeling, one distance and height each
import { sheet, bad } from './look.mjs'; import './cast-look.mjs'; import * as A from './acting.mjs';
export async function look(l, c = 3, sz = 800) { const S = hyper.stage; await sheet(l.map(([n, f, d, hi]) => [n+' '+f, () => { S.hold(n); A.show(0, f, null, .5, d ?? .23); if (hi) hyper.stand(d ?? .23, 0, hi); }, 9, .0001]), c, sz); const s = document.getElementById('sh').style; s.width = '1600px'; await new Promise(r => setTimeout(r, 1200)); return JSON.stringify(bad()); }

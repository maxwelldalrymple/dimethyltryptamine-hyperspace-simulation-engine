// Test helper: the same person, different identities and times
import { sheet, bad } from './look.mjs'; import './cast-look.mjs'; import * as A from './acting.mjs';
export async function ids(list, name, feeling, c = 3, sz = 800, d = .24) { const S = hyper.stage, h = hyper; await sheet(list.map(n => ['id '+n+' '+(name ?? '')+' '+feeling, () => { if (name) S.hold(name); A.show(n, feeling, null, .5, d); return h.state.who; }, 9, .0001]), c, sz); const s = document.getElementById('sh').style; s.width = '1600px'; await new Promise(r => setTimeout(r, 1200)); return JSON.stringify(bad()); }

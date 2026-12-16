// Test helper: an open mouth from several distances
import { sheet, bad } from './look.mjs'; import './cast-look.mjs'; import * as A from './acting.mjs';
export async function mouth(list, c = 3, sz = 800) { const S = hyper.stage; await sheet(list.map(([n, f, d, y = 0, hi = -.02]) => [n+' '+f+' '+d, () => { S.hold(n); A.show(0, f, null, .5, d); hyper.stand(d, y, hi); }, 9, .0001]), c, sz); document.getElementById('sh').style.width = '1600px'; await new Promise(r => setTimeout(r, 1200)); return JSON.stringify(bad()); }

export async function live(n, f, d, hi = .03) { const h = hyper; h.renderer.setAnimationLoop(null); h.stage.hold(n); A.show(0, f, null, .5, d); h.stand(d, 0, hi); for (let i = 0; i < 30; i++) { h.step(.0001); h.render(); await new Promise(r => setTimeout(r, 12)); } return JSON.stringify({ gap: h.state.gap.toFixed(2), jaw: h.jaw[2].toFixed(2), door: h.door.toFixed(2), bad: bad() }); }

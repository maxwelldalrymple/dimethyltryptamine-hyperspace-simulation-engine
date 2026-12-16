// The engine deck (owner, 2026-12-16: "make it very intutive UI not just sliders and lables - remeber this is an engine that people will make videos and games from").
// Tabs (Trip, Effects, Camera, Presets, Capture, Keys), a trip timeline you can scrub, effect cards with on/off and group dials, presets you can save, share as a link or file, and photo/video capture.
// main.js stays in charge of every value: this file only moves its inputs (and dispatches 'input') or calls window.hyper.
import { FX9, K9, setK9 } from './knobs.js';
const $ = id => document.getElementById(id), wait = () => new Promise(r => requestAnimationFrame(r));
while (!window.hyper) await wait();
const H = window.hyper, LONG = H.TOTAL9;
const put = (el, v) => { if (!el) return; el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); };
const fill = el => { const a = +el.min, b = +el.max; el.style.setProperty('--p', (100*((+el.value)-a)/((b-a) || 1))+'%'); };
document.addEventListener('input', e => { if (e.target.type === 'range') fill(e.target); });
const blurSoon = el => el.addEventListener('pointerup', () => setTimeout(() => el.blur()));

// --- panel, tabs, keys ---
const deck = $('keys'), open = on => { deck.hidden = !on; $('info').setAttribute('aria-expanded', on); };
$('dk-close').addEventListener('click', () => open(false));
const tabs = [...document.querySelectorAll('.dk-tabs [role=tab]')], show = name => { tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.tab === name)); document.querySelectorAll('.pane').forEach(p => p.hidden = p.dataset.pane !== name); try { localStorage.tab9 = name; } catch {} };
tabs.forEach(t => { t.addEventListener('click', () => show(t.dataset.tab)); blurSoon(t); });
try { if (localStorage.tab9) show(localStorage.tab9); } catch {}
const cine = on => { document.body.classList.toggle('cine', on); };
addEventListener('keydown', e => { if (e.repeat || e.metaKey || e.ctrlKey || e.altKey || e.target.matches?.('input[type=text], input[type=search]')) return;
  if (e.code === 'KeyM') open(deck.hidden); if (e.code === 'KeyH') cine(!document.body.classList.contains('cine')); });

// --- Trip: strength chips, stage chips, timeline ---
const power = $('s-power');
document.querySelectorAll('[data-chips] button').forEach(b => { b.addEventListener('click', () => { put($(b.parentNode.dataset.chips), b.dataset.v); b.blur(); }); });
const STAGES = H.stages9.map(([at, n]) => [n, at]), COLORS = ['#c9c2b4', '#e8dfc8', '#b36bff', '#ff6ec7', '#7c5cff', '#4fd3e4', '#2fb5c9', '#ff9f43', '#f59f00', '#5c7cfa'];
const stageEl = $('s-stage'), jump = secs => { stageEl.dispatchEvent(new Event('pointerdown')); put(stageEl, secs/LONG); stageEl.dispatchEvent(new Event('pointerup')); };
const stagesBox = $('stages'), segs = $('tl-segs');
const drawStages = () => { const list = STAGES.filter(([n]) => H.ctl9.down || (n !== 'Come-down' && n !== 'Afterglow')); stagesBox.innerHTML = ''; segs.innerHTML = '';
  list.forEach(([n, at], i) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = n+'<small>'+(at < 100 ? at+'s' : Math.round((at-100)/60)+'m')+'</small>'; b.addEventListener('click', () => { jump(at+1); b.blur(); }); stagesBox.append(b);
    const end = H.ctl9.down ? (list[i+1]?.[1] ?? LONG) : (list[i+1]?.[1] ?? LONG), s = document.createElement('i'); s.style.width = (100*(end-at)/LONG)+'%'; s.style.background = COLORS[STAGES.findIndex(x => x[0] === n)]; s.title = n; segs.append(s); }); };
drawStages(); $('c-down').addEventListener('change', drawStages);
const bar = $('tl-bar'), head = $('tl-head'), clock = s => Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2, '0');
const scrub = e => { const r = bar.getBoundingClientRect(); jump(Math.max(0, Math.min(1, (e.clientX-r.left)/r.width))*LONG); };
bar.addEventListener('pointerdown', e => { bar.setPointerCapture(e.pointerId); scrub(e); bar.onpointermove = scrub; });
bar.addEventListener('pointerup', () => { bar.onpointermove = null; bar.blur(); });
bar.addEventListener('keydown', e => { if (e.code === 'ArrowRight' || e.code === 'ArrowLeft') { e.preventDefault(); jump(Math.max(0, Math.min(LONG, H.pos+(e.code === 'ArrowRight' ? 10 : -10)))); } });
$('tl-play').addEventListener('click', e => { H.pause9(); e.currentTarget.blur(); });
// the timeline and every readout follow the engine, also while paused
(function tick() { const s = Math.min(H.pos, LONG), name = $('s-stage-now').textContent; head.style.left = (100*s/LONG)+'%'; $('tl-time').textContent = clock(H.pos); $('tl-stage').textContent = name; bar.setAttribute('aria-valuenow', (s/60).toFixed(1)); bar.setAttribute('aria-valuetext', clock(s)+', '+name);
  for (const b of stagesBox.children) b.classList.toggle('on', b.firstChild.textContent === name);
  for (const b of document.querySelectorAll('[data-chips="s-power"] button')) b.classList.toggle('on', Math.abs(+b.dataset.v-(+power.value)) < .01);
  $('tl-play').textContent = H.ctl9.paused ? '▶' : '❚❚'; $('tl-play').setAttribute('aria-label', H.ctl9.paused ? 'Play' : 'Pause');
  setTimeout(() => requestAnimationFrame(tick), 120); })();

// --- Effects: group cards, on/off, find, surprise ---
const ICON = { Walls: '▦', Doors: '⌂', Space: '🌀', Beings: '☺', 'Face rooms': '◉' }, ABOUT = { Walls: 'Shape, colour and drawings of the rooms', Doors: 'The openings between rooms', Space: 'How space moves you', Beings: 'The floating heads', 'Face rooms': 'The giant faces' };
const SAYS = { shapes: 'how far rooms leave the plain shape', breathe: 'walls swell in and out', ripple: 'waves run over the walls', tides: 'colour washes and glow', loose: 'patterns break free', swirl: 'patterns turn round', lines: 'glowing veins', deepen: 'colours grow richer', clocks: 'parts of a room run at their own speed', slowfar: 'far things move slower', doorshape: 'odd door outlines', doorsize: 'doors grow and shrink', heal: 'doors close up and open', bend: 'paths curve, circles do not close', turn: 'turning tilts you into other rooms', laws: 'each room its own speed and lean', gravity: 'rooms pull you in or push you on', trail: 'a glow behind movement', crowd: 'from one head to twenty', ways: 'how they behave in each room', often: 'how often they move', far: 'how big their movements are', feel: 'how strongly they show it', which: 'from calm to wild feelings', sway: 'what they wear moves', wear: 'colours of their pieces', hair: 'beards and hair in the wind', skins: 'old patterns washing over the skin', eyepat: 'patterns in their eyes', molecules: 'molecules flowing over them', fsway: 'the face room wall moves', fheads: 'small heads coming out', fwide: 'how wide the mouth opens', fmouth: 'the giant opens its mouth', stare: 'wall eyes look at you', blink: 'wall eyes blink', shut: 'wall eyes close together', swell: 'eyes grow', cords: 'light running along cords', burn: 'eyes glow hot', glitter: 'sparkle on gold and fur' };
const box = $('fx9'), rows = [], groups = {}, last = k => { try { return +(localStorage['fxlast-'+k] ?? 1) || 1; } catch { return 1; } };
const setFx = (r, v) => { setK9(r.key, v); r.s.value = v; fill(r.s); r.o.textContent = Math.round(v*100)+'%'; r.sw.checked = v > 0; r.el.classList.toggle('off', v <= 0); if (v > 0) try { localStorage['fxlast-'+r.key] = v; } catch {} groupShow(r.g); };
const groupShow = g => { const G = groups[g], avg = G.rows.reduce((a, r) => a+(+r.s.value), 0)/G.rows.length; G.s.value = avg; fill(G.s); G.o.textContent = Math.round(avg*100)+'%'; };
FX9.forEach(([key, g, name]) => { let G = groups[g]; if (!G) { const d = document.createElement('div'); d.className = 'fxg'; d.innerHTML = `<div class="fxg-h"><span class="gi">${ICON[g] ?? '•'}</span><b>${g}<small>${ABOUT[g] ?? ''}</small></b><input type="range" min="0" max="3" step="0.05" aria-label="${g}: all at once"><output></output><span class="car">›</span></div><div class="fxg-b"></div>`; box.append(d);
    G = groups[g] = { d, s: d.querySelector('input'), o: d.querySelector('output'), body: d.querySelector('.fxg-b'), rows: [] }; d.querySelector('.fxg-h').addEventListener('click', e => { if (e.target !== G.s) d.classList.toggle('open'); });
    G.s.addEventListener('input', () => { for (const r of G.rows) setFx(r, +G.s.value); }); blurSoon(G.s); }
  const el = document.createElement('div'); el.className = 'fx'; el.innerHTML = `<input class="sw" type="checkbox" aria-label="${name} on"><span class="nm">${name}<small>${SAYS[key] ?? ''}</small></span><output></output><input type="range" min="0" max="3" step="0.05" aria-label="${name}">`;
  const r = { key, g, el, sw: el.querySelector('.sw'), s: el.querySelector('input[type=range]'), o: el.querySelector('output') }; rows.push(r); G.rows.push(r); G.body.append(el);
  r.s.addEventListener('input', () => setFx(r, +r.s.value)); r.s.addEventListener('dblclick', () => setFx(r, 1)); blurSoon(r.s);
  r.sw.addEventListener('change', () => { setFx(r, r.sw.checked ? last(key) : 0); r.sw.blur(); }); });
const fxAll = () => rows.forEach(r => setFx(r, K9(r.key))); fxAll(); groups.Walls?.d.classList.add('open');
$('fx-find').addEventListener('input', e => { const q = e.target.value.trim().toLowerCase(); for (const r of rows) r.el.hidden = !!q && !r.el.textContent.toLowerCase().includes(q); for (const G of Object.values(groups)) { const any = G.rows.some(r => !r.el.hidden); G.d.hidden = !any; G.d.classList.toggle('open', !!q && any || (!q && G.d.classList.contains('open'))); } });
const bellish = () => { const u = (Math.random()+Math.random()+Math.random())/3; return Math.max(0, Math.min(3, Math.round((1+(u-.5)*3.2)*20)/20)); };      // mild common, wild rare, like the effects themselves
$('fx-rand').addEventListener('click', e => { rows.forEach(r => setFx(r, bellish())); e.currentTarget.blur(); });
$('c-fxreset').addEventListener('click', e => { rows.forEach(r => setFx(r, 1)); e.currentTarget.blur(); });

// --- Presets: built in, your own, link and file ---
const PRESETS = [
  ['🌱', 'Gentle', 'Soft, slow, easy to watch', { p: .5 }], ['✨', 'Classic', 'Everything as designed', { p: 1 }],
  ['🎨', 'Visionary', 'Rich walls, calm space', { p: 1.3, f: { tides: 1.6, swirl: 1.5, lines: 1.6, loose: 1.4, deepen: 1.3, bend: .6, turn: .4, gravity: .4, laws: .5 } }],
  ['🎥', 'Steady cam', 'For filming: space holds still', { p: 1, f: { turn: 0, laws: 0, gravity: 0, bend: .3, trail: .4 } }],
  ['🚀', 'Breakthrough', 'Straight to the big moment', { p: 2, s: 345, f: Object.fromEntries(FX9.map(([k]) => [k, 1.2])) }],
  ['👥', 'Crowds', 'Rooms full of heads', { p: 1.2, f: { crowd: 3, ways: 1.5, often: 1.3 } }],
  ['🗿', 'Face hunter', 'Rooms turn into faces often', { p: 1.2, m: 15, f: { fsway: 1.5, fheads: 1.6, fmouth: 1.5, swell: 1.4, cords: 1.6, burn: 1.4 } }],
  ['🌪', 'Chaos', 'Everything to the limit', { p: 3, f: Object.fromEntries(FX9.map(([k]) => [k, 2])) }],
];
const now = () => { const f = {}; for (const r of rows) if (Math.abs(+r.s.value-1) > .001) f[r.key] = +r.s.value; return { p: +power.value, f, m: H.morph, d: H.ctl9.down, v: H.ctl9.speed }; };
const apply = (x, msg) => { if (x.p != null) put(power, x.p); rows.forEach(r => setFx(r, x.f?.[r.key] ?? 1)); put($('c-morph'), x.m ?? 60); if (x.d != null) { $('c-down').checked = x.d; $('c-down').dispatchEvent(new Event('change')); } put($('c-speed'), x.v ?? 4); if (x.s != null) jump(x.s); say(msg); };
const say = t => { if (t) $('pr-msg').textContent = t; };
PRESETS.forEach(([i, n, about, x]) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'pr'; b.innerHTML = `<i>${i}</i>${n}<small>${about}</small>`; b.addEventListener('click', () => { apply(x, n+' is on.'); b.blur(); }); $('pr-built').append(b); });
const mine = () => { try { return JSON.parse(localStorage.presets9 || '[]'); } catch { return []; } }, keepMine = l => { try { localStorage.presets9 = JSON.stringify(l); } catch {} drawMine(); };
const drawMine = () => { const box = $('pr-mine'); box.innerHTML = ''; const l = mine(); if (!l.length) box.innerHTML = '<p class="hint">Save a look to come back to it.</p>';
  l.forEach((x, k) => { const d = document.createElement('div'); d.className = 'pr-item'; d.innerHTML = '<span></span><button type="button">Use</button><button type="button" aria-label="Delete">✕</button>'; d.firstChild.textContent = x.name; const [use, del] = d.querySelectorAll('button'); use.addEventListener('click', () => apply(x, x.name+' is on.')); del.addEventListener('click', () => { const l2 = mine(); l2.splice(k, 1); keepMine(l2); }); box.append(d); }); };
drawMine();
$('pr-add').addEventListener('click', () => { const name = $('pr-name').value.trim() || 'My look '+(mine().length+1); keepMine([...mine(), { name, ...now() }]); $('pr-name').value = ''; say('Saved "'+name+'".'); });
const code = x => btoa(unescape(encodeURIComponent(JSON.stringify(x)))), uncode = s => JSON.parse(decodeURIComponent(escape(atob(s))));
$('pr-link').addEventListener('click', async () => { const url = location.href.split('#')[0]+'#engine='+code(now()); try { await navigator.clipboard.writeText(url); say('Link copied: anyone who opens it gets this look.'); } catch { prompt('Copy this link', url); } });
$('pr-export').addEventListener('click', () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ engine: 'hyperbolic', ...now() }, null, 1)], { type: 'application/json' })); a.download = 'hyperbolic-look.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); say('Saved to your downloads.'); });
$('pr-import').addEventListener('change', async e => { const f = e.target.files[0]; if (!f) return; try { const x = JSON.parse(await f.text()); apply(x, 'Loaded "'+f.name+'".'); } catch { say('That file is not a saved look.'); } e.target.value = ''; });
{ const m = location.hash.match(/engine=([^&]+)/); if (m) try { apply(uncode(m[1]), 'Loaded the shared look.'); } catch {} }

// --- Capture: photo, video, cinema, timeline ---
const cv = H.renderer.domElement, capMsg = t => $('cap-msg').textContent = t, stamp = () => new Date().toISOString().slice(0, 19).replace(/[T:]/g, '-');
const save = (blob, name) => { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); };
$('cap-photo').addEventListener('click', e => { H.render(); cv.toBlob(b => { if (b) { save(b, 'hyperbolic-'+stamp()+'.png'); capMsg('Photo saved ('+cv.width+' × '+cv.height+').'); } }, 'image/png'); e.currentTarget.blur(); });
let rec = null, recAt = 0;
const recType = () => ['video/mp4;codecs=avc1', 'video/webm;codecs=vp9', 'video/webm'].find(t => window.MediaRecorder?.isTypeSupported?.(t));
$('cap-rec').addEventListener('click', e => { const b = e.currentTarget; b.blur();
  if (rec) { rec.stop(); return; }
  const type = recType(); if (!type || !cv.captureStream) { capMsg('This browser cannot record video.'); return; }
  const parts = []; rec = new MediaRecorder(cv.captureStream(60), { mimeType: type, videoBitsPerSecond: 40e6 }); rec.ondataavailable = d => d.data.size && parts.push(d.data);
  rec.onstop = () => { save(new Blob(parts, { type }), 'hyperbolic-'+stamp()+(type.includes('mp4') ? '.mp4' : '.webm')); capMsg('Video saved ('+clock((performance.now()-recAt)/1000)+').'); rec = null; b.classList.remove('recording'); b.querySelector('span').textContent = 'Record'; $('rec-dot').hidden = true; };
  rec.start(1000); recAt = performance.now(); b.classList.add('recording'); b.querySelector('span').textContent = 'Stop'; $('rec-dot').hidden = false; capMsg('Recording. Press H to hide the controls from the shot.');
  (function count() { if (!rec) return; $('rec-dot').querySelector('span').textContent = clock((performance.now()-recAt)/1000); setTimeout(count, 500); })(); });
$('cap-cine').addEventListener('click', e => { cine(true); e.currentTarget.blur(); });
$('cap-tl').addEventListener('change', e => { document.body.classList.toggle('notl', !e.target.checked); try { localStorage.tl9 = e.target.checked ? '1' : '0'; } catch {} e.target.blur(); });
try { if (localStorage.tl9 === '0') { $('cap-tl').checked = false; document.body.classList.add('notl'); } } catch {}
document.querySelectorAll('#keys input[type=range]').forEach(fill);
new MutationObserver(() => document.body.classList.toggle('dk', !deck.hidden)).observe(deck, { attributes: true, attributeFilter: ['hidden'] }); document.body.classList.toggle('dk', !deck.hidden);      // the timeline steps aside while the panel is open
window.ui9 = { show, open, cine, apply, now, PRESETS, jump, fx: (k, v) => { const r = rows.find(r => r.key === k); if (r) setFx(r, v); return !!r; }, fxOf: () => Object.fromEntries(rows.map(r => [r.key, +r.s.value])) };      /* engine.js (the agent API and address settings) works through these */

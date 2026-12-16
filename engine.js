// The engine's front door, for people and AI agents (owner, 2026-12-16: "add a lengend that shows all the url parms and values you can set so people can go to exactly where they want. Make this all AI friendly so any AI agent can connect to the engine and know how to operate it right away").
// 1. Applies the address settings of params.js once the page is up (?t=7:00&strength=250...).
// 2. window.engine: a small, stable API. engine.help() says everything an agent needs; AGENTS.md says the same in the repo.
// 3. Draws the Links tab: the legend of every setting and a "copy a link to right here" button.
// It only moves the deck's inputs (ui9) and window.hyper; main.js keeps every value.
import { NAME, PARAMS } from './params.js';
import { FX9 } from './knobs.js';
const $ = id => document.getElementById(id), frame = () => new Promise(r => requestAnimationFrame(r)), sleep = ms => new Promise(r => setTimeout(r, ms));
while (!window.hyper || !window.ui9) await frame();
const H = window.hyper, U = window.ui9, Q = new URLSearchParams(location.search);
const put = (el, v) => { if (!el) return; el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); };
const tick = (id, on) => { const el = $(id); if (!el || el.checked === !!on) return; el.checked = !!on; el.dispatchEvent(new Event('change', { bubbles: true })); };
const flat = s => String(s).toLowerCase().replace(/[\s_-]+/g, '');
const STAGES = H.stages9.map(([at, name]) => ({ name, at }));
const secs = v => { v = String(v).trim(); if (v.includes(':')) { const [m, s] = v.split(':'); return 60*(+m || 0)+(+s || 0); } return +v || 0; };
const clock = s => Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2, '0');
const stageAt = s => [...STAGES].reverse().find(x => s >= x.at)?.name ?? STAGES[0].name;
const EFFECTS = FX9.map(([key, group, name]) => ({ key, group, name }));
const KEYS = { forward: 'KeyW', back: 'KeyS', left: 'KeyA', right: 'KeyD', up: 'Space', down: 'KeyC', zoomIn: 'KeyZ', zoomOut: 'KeyX', lookUp: 'KeyI', lookDown: 'KeyK', lookLeft: 'KeyJ', lookRight: 'KeyL', rollLeft: 'KeyQ', rollRight: 'KeyE', fast: 'ShiftLeft' };

const engine = {
  name: NAME,
  help() {
    return {
      name: NAME,
      what: 'A real-time DMT-like journey through hyperbolic space (three.js, WebGL). The trip opens in an ordinary room, goes through five phases, breaks through into hyperspace, peaks and comes down. Every effect has a strength from 0 to 300%.',
      start: 'Wait for window.engine (it appears once the page has loaded), then call engine.state().',
      commands: {
        'state()': 'Where you are: timeline seconds, stage, paused, speed, strength, effects, settings, and link (an address that reopens this moment).',
        'go(where)': 'Jump on the timeline: seconds (345), "m:ss" ("7:00") or a stage name ("Peak").',
        'pause(on = true)': 'Hold the trip at its current point; the world keeps moving and you can still look and fly.',
        'speed(x)': 'Trip speed, 0.25 to 20 (default 4).',
        'strength(percent)': 'Effect strength for everything, 0 to 300.',
        'effect(key, percent)': 'One effect, 0 to 300 (0 = off). Keys: engine.effects().',
        'effects()': 'Every effect: key, group, name, current percent.',
        'preset(name)': 'Apply a built-in look: ' + U.PRESETS.map(p => p[1]).join(', ') + '.',
        'set({...})': 'Several at once, same names as the address settings: {t, stage, strength, speed, cap, pause, preset, fx, comedown, morph, ways, fov, invert, quality, cinema, panel}.',
        'look(right, up)': 'Turn the view (radians; small numbers like 0.2).',
        'press(action, ms = 400)': 'Hold a key for ms: ' + Object.keys(KEYS).join(', ') + ' (or any KeyboardEvent code). Await it.',
        'photo({max = 1280, type = "image/jpeg"})': 'Returns a data URL of the current picture, scaled to at most max pixels wide.',
        'link()': 'An address that reopens the current moment and settings.',
        'params()': 'Every address setting with its values and default (the same list as the Links tab).',
      },
      address: 'Settings can also be put in the address: ' + location.origin + location.pathname + '?stage=peak&strength=250&pause. See params().',
      stages: STAGES.map(s => ({ name: s.name, starts: s.at, clock: clock(s.at) })),
      keys: { 'W S A D / arrows': 'fly', 'Space C': 'up, down', 'I K J L': 'look', 'Q E': 'roll', 'Z X / scroll': 'zoom (no end)', 'Shift': 'faster', P: 'pause', M: 'panel', H: 'hide controls' },
      notes: ['Zooming into a floating head takes you into its inner world (another hyperbolic space).', 'Nothing in the world is solid: you pass through walls and heads.', 'The page asks the graphics card for a lot: wait a frame between pictures when automating.'],
      effects: EFFECTS.map(e => e.key),
    };
  },
  params: () => PARAMS.map(([name, values, def, what, example, group]) => ({ name, values, default: def, what, example: example ? '?' + example : '', group })),
  effects: () => { const v = U.fxOf(); return EFFECTS.map(e => ({ ...e, percent: Math.round(100*(v[e.key] ?? 1)) })); },
  state() {
    const v = U.fxOf(), changed = Object.fromEntries(Object.entries(v).filter(([, x]) => Math.abs(x-1) > .001).map(([k, x]) => [k, Math.round(100*x)]));
    return { t: +H.pos.toFixed(1), clock: clock(H.pos), stage: stageAt(H.pos), inHyperspace: H.pos >= H.JOURNEY9, paused: H.ctl9.paused, speed: H.ctl9.speed, strength: Math.round(100*(+$('s-power').value)),
      effectsChanged: changed, comedown: H.ctl9.down, morph: H.morph, ways: H.ctl9.ways, fov: 84+(+H.ctl9.fov), invert: H.ctl9.invert, quality: $('s-quality')?.value ?? null, cap: H.ctl9.cap, length: H.TOTAL9, link: engine.link() };
  },
  go(where) { const n = STAGES.find(s => flat(s.name) === flat(where)); const t = n ? n.at+1 : secs(where); H.pos = Math.max(0, Math.min(H.TOTAL9, t)); return engine.state(); },
  pause(on = true) { if (!!on !== H.ctl9.paused) H.pause9(!!on); return H.ctl9.paused; },
  speed(x) { put($('c-speed'), Math.max(.25, Math.min(20, +x))); return H.ctl9.speed; },
  strength(p) { put($('s-power'), Math.max(0, Math.min(300, +p))/100); return Math.round(100*(+$('s-power').value)); },
  effect(key, p) { if (!U.fx(key, Math.max(0, Math.min(300, +p))/100)) throw new Error('No effect "'+key+'". Keys: '+EFFECTS.map(e => e.key).join(', ')); return Math.round(100*U.fxOf()[key]); },
  preset(name) { const p = U.PRESETS.find(p => flat(p[1]) === flat(name)); if (!p) throw new Error('No preset "'+name+'". Presets: '+U.PRESETS.map(p => p[1]).join(', ')); U.apply(p[3], p[1]+' is on.'); return p[1]; },
  look(x = 0, y = 0) { H.look1(+x, +y); },
  async press(action, ms = 400) { const code = KEYS[action] ?? action; dispatchEvent(new KeyboardEvent('keydown', { code, key: code, bubbles: true })); await sleep(ms); dispatchEvent(new KeyboardEvent('keyup', { code, key: code, bubbles: true })); },
  async photo({ max = 1280, type = 'image/jpeg', quality = .85 } = {}) { await frame(); H.render(); const c = H.renderer.domElement, k = Math.min(1, max/c.width), o = document.createElement('canvas'); o.width = Math.round(c.width*k); o.height = Math.round(c.height*k); o.getContext('2d').drawImage(c, 0, 0, o.width, o.height); return o.toDataURL(type, quality); },
  link() {
    const q = new URLSearchParams(); for (const k of ['god', 'wall', 'face', 'fall', 'faces', 'crowd', 'way', 'grav']) if (Q.has(k)) q.set(k, Q.get(k));
    q.set('t', clock(H.pos)); q.set('strength', Math.round(100*(+$('s-power').value))); q.set('speed', H.ctl9.speed);
    const fx = Object.entries(U.fxOf()).filter(([, x]) => Math.abs(x-1) > .001).map(([k, x]) => k+':'+Math.round(100*x)).join(','); if (fx) q.set('fx', fx);
    if (!H.ctl9.down) q.set('comedown', '0'); if (H.morph !== 60) q.set('morph', H.morph); if (H.ctl9.ways) q.set('ways', '1'); if (H.ctl9.paused) q.set('pause', '');
    return location.origin+location.pathname+'?'+[...q].map(([k, v]) => v === '' ? k : k+'='+encodeURIComponent(v).replace(/%3A/g, ':').replace(/%2C/g, ',')).join('&');
  },
  set(o = {}) {
    const on = v => v === '' || v === true || v === 1 || v === '1' || v === 'true';
    if (o.preset != null) engine.preset(o.preset);
    if (o.fx != null) for (const [k, p] of typeof o.fx === 'string' ? o.fx.split(',').map(x => x.split(':')) : Object.entries(o.fx)) engine.effect(k.trim(), p);
    if (o.strength != null) engine.strength(o.strength);
    if (o.speed != null) engine.speed(o.speed);
    if (o.comedown != null) tick('c-down', on(o.comedown));
    if (o.morph != null) put($('c-morph'), Math.max(0, Math.min(240, +o.morph)));
    if (o.ways != null) tick('c-ways', on(o.ways));
    if (o.fov != null) put($('c-fov'), Math.max(-24, Math.min(36, +o.fov-84)));
    if (o.invert != null) tick('c-invert', on(o.invert));
    if (o.quality != null && $('s-quality')) put($('s-quality'), o.quality);
    if (o.cap != null) put($('c-cap'), Math.max(10, Math.min(100, +o.cap)));
    if (o.stage != null) engine.go(o.stage);
    if (o.t != null) engine.go(o.t);
    if (o.pause != null) engine.pause(on(o.pause));
    if (o.cinema != null) U.cine(on(o.cinema));
    if (o.panel != null) { U.open(true); U.show(o.panel); }
    return engine.state();
  },
};
window.engine = engine;

// the address settings, once the world is up (main.js reads its own ones, such as quality, wall, god, face, at start)
{ const o = {}; for (const k of ['preset', 'fx', 'strength', 'speed', 'cap', 'comedown', 'morph', 'ways', 'fov', 'invert', 'stage', 't', 'pause', 'cinema', 'panel']) if (Q.has(k)) o[k] = Q.get(k);
  if (Object.keys(o).length) { for (let i = 0; i < 30 && !(H.pictures > 2); i++) await sleep(100); try { engine.set(o); } catch (e) { console.warn('engine: '+e.message); } } }

// the Links tab: every setting, and a link to right here
{ const box = $('url9'); if (box) {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const row = ([name, values, def, what, example]) => `<tr><td><code>${esc(name)}</code></td><td>${esc(what)}<small>${esc(values)}${def ? ' · default '+esc(def) : ''}</small>${example ? `<a href="?${esc(example)}">?${esc(example)}</a>` : ''}</td></tr>`;
  const table = g => `<table class="lg">${PARAMS.filter(p => p[5] === g).map(row).join('')}</table>`;
  box.innerHTML = `<p class="hint">Add these to the address to open the engine exactly where you want, e.g. <code>?stage=peak&amp;strength=250&amp;pause</code>. Join several with &amp;.</p>
    <div class="row2"><button id="url-copy" type="button">Copy a link to right here</button></div><p id="url-msg" class="hint" aria-live="polite"></p>
    <h4>Trip and controls</h4>${table('play')}<h4>What you meet</h4>${table('look')}
    <details><summary>Effect keys for fx</summary><p class="hint">${EFFECTS.map(e => `<code>${e.key}</code> ${esc(e.name)}`).join(' · ')}</p></details>
    <details><summary>Tuning and tests</summary>${table('dev')}</details>
    <h4>For AI agents</h4><p class="hint">Everything here can be driven from code: call <code>engine.help()</code> in this page for the full list of commands (go, pause, speed, strength, effect, preset, look, press, photo, link). The repo's AGENTS.md says the same.</p>`;
  $('url-copy').addEventListener('click', async e => { const url = engine.link(); try { await navigator.clipboard.writeText(url); $('url-msg').textContent = 'Copied: '+url; } catch { prompt('Copy this link', url); } e.currentTarget.blur(); });
} }

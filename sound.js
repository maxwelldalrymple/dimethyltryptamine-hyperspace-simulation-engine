// Sound: a binaural bed and the beings' voices (owner, 2026-12-17: "add the music and elf voices to the .io", after the LinkedIn video
// where both moved with the picture). Files in sound/, made by democlip/audio/sim_sounds.py from a real recording and local voices.
//
// - Starts at the first click, tap or key (browsers allow no sound before that). N turns it on and off; ?sound=0 starts it off.
// - The bed is 10 minutes of a binaural recording: two copies crossfade over the last 6 s (a looped AAC file clicks at its seam).
//   Left and right are never touched (their difference is the binaural beat); only level and tone move, the same on both ears.
// - It follows the picture: louder and brighter as you move and as the trip climbs, dark and low before hyperspace; when a face room
//   begins to form it dips, then blooms with it.
// - The voices are lines people report the beings saying (sources: democlip/audio/VOICES.md). Only in hyperspace and only while no face
//   room is forming or in sight, so it is the floating heads that speak (owner: "only voices when floating heads on screen"). They come
//   at bell-curve gaps that shorten as the trip climbs; "welcome" first, "let go" in the come-down. The bed ducks under them.
const Q = new URLSearchParams(location.search);
const DIR = new URL('./sound/', import.meta.url);
const LINES = ['look1', 'come', 'game', 'welcome', 'here', 'look2', 'letgo'];
let on = Q.get('sound') !== '0' && (() => { try { return localStorage.sound9 !== '0'; } catch { return true; } })();
let ctx = null, A = null;

const bell = () => { let u = 0, v = 0; while (!u) u = Math.random(); while (!v) v = Math.random(); return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v); };
const db = x => 10**(x/20);

function build() {
  ctx = new AudioContext();
  const master = ctx.createGain(); master.gain.value = 0; master.connect(ctx.destination);
  const duck = ctx.createGain(); duck.connect(master);
  const level = ctx.createGain(); level.gain.value = db(-12); level.connect(duck);
  const tone = ctx.createBiquadFilter(); tone.type = 'lowpass'; tone.frequency.value = 900; tone.Q.value = .5; tone.connect(level);
  const decks = [0, 1].map(() => { const el = new Audio(); el.preload = 'auto';
    const g = ctx.createGain(); g.gain.value = 0; ctx.createMediaElementSource(el).connect(g); g.connect(tone); return { el, g }; });
  // fetched once, both copies play from that one download: two players streaming one file stalled the second (and some servers cannot seek)
  fetch(new URL('binaural.m4a', DIR)).then(r => r.blob()).then(b => { const u = URL.createObjectURL(b); for (const d of decks) d.el.src = u;
    if (on) decks[A.cur].el.play().then(() => decks[A.cur].g.gain.setTargetAtTime(1, ctx.currentTime, .5)).catch(() => {}); }).catch(err => console.warn('sound: music', err));
  const voiceBus = ctx.createGain(); voiceBus.gain.value = db(-2); voiceBus.connect(master);
  const voices = {};
  for (const n of LINES) fetch(new URL(`voice-${n}.m4a`, DIR)).then(r => r.arrayBuffer()).then(b => ctx.decodeAudioData(b)).then(buf => { voices[n] = buf; }).catch(() => {});
  A = { master, duck, level, tone, decks, cur: 0, voiceBus, voices, last: [], next: 0, speaking: 0, mo: 0, moMax: 1e-3, prev: null, face: 0, bloom: -99, inHyper: false, stage: '', stateAt: 0, hyperAt: -1 };
}

function crossfade() {      // the playing copy nears its end: start the other from the top and swap over 6 s, equal power
  const a = A.decks[A.cur], b = A.decks[1-A.cur], t = ctx.currentTime;
  const end = A.testEnd ?? a.el.duration;      // testEnd: tests pretend the file is shorter (a plain local server cannot seek)
  if (!end || a.el.currentTime < end-6.2 || b.el.currentTime > 0 && !b.el.paused) return;
  b.el.currentTime = 0; b.el.play().catch(err => console.warn('sound: next copy', err));
  const up = new Float32Array(32).map((_, i) => Math.sin(i/31*Math.PI/2)), down = up.map((_, i) => up[31-i]);
  b.g.gain.cancelScheduledValues(t); b.g.gain.setValueCurveAtTime(up, t, 6); a.g.gain.cancelScheduledValues(t); a.g.gain.setValueCurveAtTime(down, t, 6);
  setTimeout(() => a.el.pause(), 6500); A.cur = 1-A.cur;
}

function say(now) {
  const h = window.hyper, comedown = /Come-down|Afterglow/.test(A.stage);
  let pick;
  if (!A.last.includes('welcome') && !A.last.length) pick = 'welcome';
  else if (comedown && Math.random() < .5) pick = 'letgo';
  else { const pool = LINES.filter(n => n !== 'letgo' && !A.last.slice(-2).includes(n)); pick = pool[Math.floor(Math.random()*pool.length)]; }
  const buf = A.voices[pick]; if (!buf || !h) return;
  const s = ctx.createBufferSource(); s.buffer = buf; s.connect(A.voiceBus); s.start();
  A.last.push(pick); if (A.last.length > 6) A.last.shift();
  A.speaking = now + buf.duration;
  const t = ctx.currentTime; A.duck.gain.cancelScheduledValues(t); A.duck.gain.setTargetAtTime(db(-5), t, .05); A.duck.gain.setTargetAtTime(1, t+buf.duration, .25);
}

function tick() {
  requestAnimationFrame(tick);
  if (!A || !on) return;
  const h = window.hyper, e = window.engine; if (!h || !e) return;
  const now = performance.now()/1000, t = ctx.currentTime;
  if (now-A.stateAt > .5) { A.stateAt = now; const s = e.state(); A.inHyper = s.inHyperspace; A.stage = s.stage; }
  crossfade();
  // how much you move: the change of your pose in the room, a 1 s average, against the most of the last half minute
  const p = h.pose9; let d = 0;
  if (p && A.prev) { for (let i = 0; i < 3; i++) d += Math.abs(p.p[i]-A.prev.p[i]); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) d += Math.abs(p.R[i][j]-A.prev.R[i][j]); }
  if (p) A.prev = { p: [...p.p], R: p.R.map(r => [...r]) };
  if (d > .5) d = 0;      // a step through a doorway re-writes the pose: not a movement
  A.mo += (d*60-A.mo)*.05; A.moMax = Math.max(A.mo, A.moMax*.9995, .05);
  const mv = Math.min(1, A.mo/A.moMax), trip = Math.min(1, h.uniforms.uTrip?.value ?? 0);
  // a face room starting to form: dip for 0.6 s, then bloom with it
  const f = h.face ?? 0; if (f > .05 && A.face <= .05) A.bloom = now+.6; A.face = f;
  const since = now-A.bloom, ev = since < 0 ? -4*(1-Math.cos(Math.PI*(since+.6)/.6))/2 : 5*Math.exp(-since/3)*Math.min(1, since/.12);
  const lift = A.inHyper ? -9+4*mv+3*trip : -16+6*trip;
  A.level.gain.setTargetAtTime(db(lift+ev), t, .08);
  const bright = A.inHyper ? Math.min(1, Math.max(.3+.35*trip+.45*mv, since > 0 ? Math.exp(-since/3) : 0)) : .1+.3*trip;      // the world moves even when you stand still, so the trip opens it too
  A.tone.frequency.setTargetAtTime(700*28**bright, t, .1);      // 700 Hz (dark) to about 20 kHz (open)
  // the floating heads speak: in hyperspace, no face room forming here or in sight, at bell-curve gaps that shorten as the trip climbs
  const heads = A.inHyper && f < .02 && !(h.faceNear?.() > 0) && now > A.speaking+1.5;
  if (!A.inHyper) A.hyperAt = -1; else if (A.hyperAt < 0) { A.hyperAt = now; A.next = now+6+4*Math.random(); }
  if (heads && now > A.next) { say(now); A.next = now+Math.min(45, Math.max(10, 30-12*trip+7*bell())); }
  else if (!heads && A.next < now+2) A.next = now+2+Math.random()*3;      // missed its moment: try again soon, not at once
}

function start() {
  if (!on) return;
  if (!ctx) build();
  if (ctx.state === 'suspended') ctx.resume();
  A.master.gain.setTargetAtTime(1, ctx.currentTime, .4);
  const d = A.decks[A.cur]; if (d.el.src && d.el.paused) d.el.play().then(() => d.g.gain.setTargetAtTime(1, ctx.currentTime, .5)).catch(() => {});
}
function stop() { if (!ctx) return; A.master.gain.setTargetAtTime(0, ctx.currentTime, .2); setTimeout(() => { if (!on) { A.decks.forEach(d => d.el.pause()); ctx.suspend(); } }, 900); }

for (const ev of ['pointerdown', 'keydown', 'touchstart']) addEventListener(ev, e => { if (!(ev === 'keydown' && e.code === 'KeyN')) start(); }, { passive: true });
addEventListener('keydown', e => { if (e.code !== 'KeyN' || e.repeat || e.metaKey || e.ctrlKey || e.altKey || e.target.matches?.('input[type=text], input[type=search]')) return;
  on = !on; try { localStorage.sound9 = on ? '1' : '0'; } catch {} if (on) start(); else stop(); });
document.addEventListener('visibilitychange', () => { if (!ctx || !on) return; if (document.hidden) ctx.suspend(); else ctx.resume(); });
requestAnimationFrame(tick);
export const sound9 = { seek(x) { if (A) A.decks[A.cur].el.currentTime = x; }, set testEnd(x) { if (A) A.testEnd = x; }, get on() { return on; },      // seek: for tests of the crossfade
 set on(v) { on = !!v; if (on) start(); else stop(); }, get state() { return A && { ctx: ctx.state, cur: A.cur, time: +A.decks[A.cur].el.currentTime.toFixed(1), decks: A.decks.map(d => ({ paused: d.el.paused, ready: d.el.readyState, net: d.el.networkState, err: d.el.error?.code ?? 0, t: +d.el.currentTime.toFixed(1) })), level: +A.level.gain.value.toFixed(3), tone: Math.round(A.tone.frequency.value), duck: +A.duck.gain.value.toFixed(2), mv: +(A.mo/A.moMax).toFixed(2), inHyper: A.inHyper, last: A.last.slice(-3), next: +(A.next-performance.now()/1000).toFixed(1), loaded: Object.keys(A.voices).length }; } };
window.sound9 = sound9;

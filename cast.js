import * as THREE from 'three';
import { BEINGS, COUNT, DEEP, SIZE, FINE, FLO, FSIZE, byHand, byParts } from './beings.js'; import { rigOf, shutOf } from './acts.js'; import { SLOTS } from './slots.js'; import { movements, feelings } from './moods.js';
import { CATALOGUE, FAMILY_NAMES, describe, build, IRIS } from './entities.js'; import { ROWS, pack } from './sculptor.js'; import { LO, HI } from './beings.js'; import { DATA, K, HY, HZ, GUESTS, layerOf } from './figures.js'; import { PANTHEON, FAMILIES as PEOPLES, recipe } from './pantheon.js'; import { invite, seatGuest, awake } from './guests.js';
// Who is on stage. There are 200 parts (a room goes through them one after another) and room on the graphics card for 25 sculptures.
// Everyone in the catalogue waits in the wings. When a sculpture has been seen and nobody is looking at it any more, another is sculpted in its place, a few slices per picture.
// A part that is on screen is never recast, so nothing ever jumps.
const PARTS = 200, AHEAD = 11, mod = n => ((n%PARTS)+PARTS)%PARTS;      // AHEAD: how many sculptures should be ready that nobody has seen yet
const FIRST = BEINGS.map((b, i) => ({ name: b.name, family: 'The first twenty-five', wild: .12+.72*((i*7)%25)/25, hand: b.shader, skin: b.skin, tone: b.tone }));
// Real sculpts: the owner's scanned head (Ten24, private use), reshaped into other people by sculpts/scan.py. Five to begin with, for the owner to judge (2026-12-13).
// They are moving figures (figures.js), not sculptures: nothing is carved for them.
const REAL = [['The Engraved Woman', 'her', 'human bust', 'violet', [.62,.58,.68], .62], ['Zeus', 'zeus', 'human bust', 'ice', [.66,.62,.58], .05], ['Isis', 'isis', 'human bust', 'gold', [.60,.46,.30], .18], ['Shango', 'shango', 'human bust', 'red', [.40,.30,.30], .95], ['The Horned One', 'demon', 'human bust goathorns', 'amber', [.42,.34,.40], 1.15]].map(([name, real, text, iris, skin2, tone], i) => ({ name, real, text, iris, skin2, tone, skin: 0, family: 'Real sculpts', wild: .1+.2*i }));
// Owner, 2026-12-14: "when I say entities I mean floating heads ... Delete the old monster entities". Only the floating heads are cast now (the real sculpts and the gods), with or without &five;
// the old monsters (CATALOGUE in entities.js, the first twenty-five in beings.js) never come on stage. Their skins still wash softly over the heads (wornAt): those are skins, not entities.
const five = true;
export const EVERYONE = [...REAL, ...PANTHEON], FAMILIES = ['Real sculpts', ...PEOPLES];
// With the gods (owner, 2026-12-14: "do all 319 gods, also add the 1000+ you missed"): GUESTS places, of which READY hold somebody nobody has seen yet. They are made apart from the picture (guests.js)
const PLACES = five ? GUESTS : COUNT, READY = five ? 8 : AHEAD, BY = new Map(FAMILIES.map(f => [f, EVERYONE.filter(e => e.family === f)])), ASKED = new URLSearchParams(location.search).get('god');      // ?god=Anubis: that one first
const gauss = () => { let s = 0; for (let i = 0; i < 6; i++) s += Math.random(); return (s-3)*1.414; };      // a bell: mostly near 0, standard deviation 1

// The first few are made before the curtain goes up
const FIRSTCOME = []; if (five) { await awake; let met = new Set(); try { met = new Set(JSON.parse(localStorage.met || '[]')); } catch {} const left = EVERYONE.filter(e => !met.has(e.name) && e.wild < .75), one = () => { const f = FAMILIES[Math.floor(Math.random()*FAMILIES.length)], l = left.filter(e => e.family === f); return l[Math.floor(Math.random()*l.length)]; }, first = new Map(); const asked = ASKED && EVERYONE.find(e => e.name.toLowerCase() === ASKED.toLowerCase()); if (asked) first.set(asked.name, asked); for (let i = 0; first.size < 6 && i < 400; i++) { const e = one() ?? EVERYONE[Math.floor(Math.random()*EVERYONE.length)]; first.set(e.name, e); }
  for (const e of first.values()) { const g = e.god ? await invite(e) : null; if (g || !e.god) FIRSTCOME.push([e, g]); } }
export class Stage {
  constructor(renderer) {
    const [w, h, d] = SIZE; this.renderer = renderer;
    this.rt = new THREE.WebGL3DRenderTarget(w*2, h, d*DEEP, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false });
    for (const k of ['minFilter', 'magFilter']) this.rt.texture[k] = THREE.LinearFilter; this.rt.scissorTest = true;
    const [fw, fh, fd] = FINE; this.fine = new THREE.WebGL3DRenderTarget(fw*5, fh*5, fd, { type: THREE.HalfFloatType, format: THREE.RGFormat, depthBuffer: false }); for (const k of ['minFilter', 'magFilter']) this.fine.texture[k] = THREE.LinearFilter; this.fine.scissorTest = true;
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.cam = new THREE.Camera(); this.scene = new THREE.Scene(); this.scene.add(this.quad);
    const v4 = n => ({ value: Array.from({ length: n }, () => new THREE.Vector4()) }); this.G = v4(ROWS); this.general = byParts(this.G); this.hands = {};
    this.coats = new THREE.DataTexture(new Float32Array(7*SLOTS*4), 7, SLOTS, THREE.RGBAFormat, THREE.FloatType); this.coats.needsUpdate = true;
    this.uniforms = { uBeings: { value: this.rt.texture }, uFine: { value: this.fine.texture }, uFineAt: v4(SLOTS), uKin: v4(COUNT), uDen: v4(COUNT), uRig: v4(SLOTS*4), uShut: { value: new Array(SLOTS).fill(0) }, uCast: v4(PARTS/4), uCoats: { value: this.coats }, uMoves: { value: movements() }, uMoods: { value: feelings() }, uDirect: { value: new THREE.Vector4() }, uBreath: { value: 0 }, uMet: { value: 0 } };
    BEINGS.forEach((k, i) => { this.uniforms.uKin.value[i].set(k.skin, k.tone, 0, 0); this.uniforms.uDen.value[i].set(k.shape, k.wall, 0, 0); });
    this.slots = Array.from({ length: PLACES }, () => ({ who: null, state: 'empty', at: 0 })); this.part = new Uint8Array(PARTS); this.on = new Uint8Array(PARTS); this.next = new Set(); this.bake = null; this.born = 0; this.held = null;
    this.met = new Set(); try { for (const n of JSON.parse(localStorage.met || '[]')) this.met.add(n); } catch {}
  }
  warm() {}
  // Draw somebody: gentle kinds are common, extreme ones rare, and how far it reaches grows with the time you have been here. Nobody comes back until everyone has been.
  draw(trip) { const on = new Set(this.slots.map(s => s.who?.name)), reach = Math.abs(gauss())*.62*(.35+.65*trip); let fam, best = 9;
    for (const f of FAMILIES) { const all = BY.get(f).filter(e => !on.has(e.name) && !this.met.has(e.name)); if (!all.length) continue; const one = all[Math.floor(Math.random()*all.length)], off = Math.abs(Math.min(one.wild, 1)-Math.min(reach, 1))+.16*Math.abs(gauss()); if (off < best) { best = off; fam = one; } }
    if (!fam) { if (EVERYONE.every(e => on.has(e.name))) return null; this.met.clear(); return this.draw(trip); } return fam; }
  remember(e) { this.met.add(e.name); try { localStorage.met = JSON.stringify([...this.met]); } catch {} }
  // A god: ask for it, and go on when it has come. `g`: it is here already
  begin(slot, e, g = null) { if (e.god && !g) { const s = this.slots[slot], job = this.bake = { slot, wait: true }; s.who = null; s.state = 'making'; const t0 = performance.now(); return this.coming = invite(e).then(g => { const c = window.cap9 ?? .4; this.restUntil = performance.now()+(performance.now()-t0)*(c < 1 ? 1/c-1 : 0); if (this.bake !== job) { if (s.state === 'making' && !s.who) s.state = 'empty'; return; } this.bake = null; if (!g) { s.state = 'empty'; return; } this.begin(slot, e, g); this.carve(SIZE[2]); }); }
    if (g) { seatGuest(slot, g); e = { ...e, real: 'g'+slot, text: 'human bust', iris: g.r.iris, skin2: g.r.skin2, tone: g.r.tone, skin: 0, worn: g.r.worn }; }
    const s = this.slots[slot]; s.who = e; s.state = 'making'; let rig, shut, mat, coat, fine = null;
    if (e.hand) { [rig, shut, mat] = [rigOf([e.hand]), shutOf([e.hand])[0], this.hands[e.hand] ??= byHand(e.hand)]; coat = [[.2,.15,.12,0],[.1,.08,.06,0],[.2,.17,.12,0],[.9,.6,.2,.6],[.8,.5,.06,0],[.1,.1,.1,0],[0,0,0,0]].map(r => [...r]); }
    else if (e.real) { const P = DATA.people[e.real], b = build({ ...describe(e.text), wear: 0 }, e.name, e.family), up = v => [v[0]*K, v[1]*K+HY, v[2]*K+HZ]; mat = this.general; coat = b.coat; shut = 0; const [x, y, z] = up(P.eye[0]), r = P.r*K, m = up(P.mouth);
      rig = [[x, y, r, r*.5], [m[1], m[2]-.07, K, .55], [HY-1.4*K, 0, 0, 0], [...up(P.shoulder), 0]]      /* head and neck only: no arms */; coat[0] = [...e.skin2, 0]; coat[2][3] = 0; coat[3] = [.86,.85,.92,.50]; coat[4] = [...IRIS[e.iris], .7]; coat[6] = [9+layerOf(e.real), e.tone, 0, 0]; }
    else { const b = build(describe(e.text), e.name, e.family); coat = b.coat; [rig, shut, mat] = [b.rig, b.shut, this.general]; this.G.value.forEach((x, i) => x.fromArray(b.g, i*4)); }
    if (!e.real) coat[6][0] = e.skin; coat[6][1] = e.tone;
    this.bake = { slot, mat, rig, shut, coat, z: e.real ? SIZE[2] : 0, fine }; this.uniforms.uFineAt.value[slot].w = 0; }
  carve(n) {      // the next n slices of the one being made
    const b = this.bake; if (b.wait) return; const [w, h, d] = SIZE, old = this.renderer.getRenderTarget(), x = Math.floor(b.slot/DEEP)*w; this.quad.material = b.mat; this.rt.viewport.set(x, 0, w, h); this.rt.scissor.set(x, 0, w, h);
    const U0 = b.mat.uniforms; if (b.z === 0) { U0.uLo.value.set(...LO); U0.uHi.value.set(...HI); }
    for (const to = Math.min(b.z+n, d); b.z < to; b.z++) { b.mat.uniforms.uZ.value = (b.z+.5)/d; this.renderer.setRenderTarget(this.rt, (b.slot%DEEP)*d+b.z); this.renderer.render(this.scene, this.cam); }
    if (b.z >= d && b.fine && n > 0) { const [fw, fh, fd] = FINE, [y, z, k] = b.fine, o = [0, y, z], u = b.slot%5*fw, v = Math.floor(b.slot/5)*fh; U0.uLo.value.set(...FLO.map((q, i) => o[i]+q*k)); U0.uHi.value.set(...FLO.map((q, i) => o[i]+(q+FSIZE[i])*k)); this.fine.viewport.set(u, v, fw, fh); this.fine.scissor.set(u, v, fw, fh); b.f ??= 0;      // then its head again, finer
      for (const to = Math.min(b.f+n*2, fd); b.f < to; b.f++) { U0.uZ.value = (b.f+.5)/fd; this.renderer.setRenderTarget(this.fine, b.f); this.renderer.render(this.scene, this.cam); } }
    this.renderer.setRenderTarget(old); if (b.z < d || b.fine && b.f < FINE[2]) return; if (b.fine) this.uniforms.uFineAt.value[b.slot].set(...b.fine); const U = this.uniforms, s = this.slots[b.slot]; b.rig.forEach((r, i) => U.uRig.value[b.slot*4+i].set(...r)); U.uShut.value[b.slot] = b.shut; this.coats.image.data.set(b.coat.flat(), b.slot*28); this.coats.needsUpdate = true; s.state = 'new'; s.at = this.born++; this.bake = null; }
  give(part, slot) { this.part[part] = slot; this.uniforms.uCast.value[part >> 2].setComponent(part & 3, slot); }
  plays(n) { this.on[mod(n)] = 1; } soon(n) { this.next.add(mod(n)); }
  carved() { for (let p = 0; p < PARTS; p++) if ((this.held || this.on[p]) && !this.slots[this.part[p]].who?.real) return true; return false; }      // is anyone in this picture not a real sculpt?
  people() { const all = new Set(); for (let p = 0; p < PARTS; p++) if (this.held || this.on[p]) { const r = this.slots[this.part[p]].who?.real; if (r) all.add(r); } return all; }      // the real sculpts in this picture
  nameOf(n) { return this.slots[this.part[mod(n)]].who?.name; }
  follow(trip = 1) {      // once per picture, before it is drawn. `on` still holds the parts of the last one.
    const S = this.slots, on = this.on, some = st => S.map((s, i) => i).filter(i => S[i].state === st);
    if (!this.born) { const t = performance.now(); for (let i = 0; i < Math.min(14, EVERYONE.length) && (i < 4 || performance.now()-t < 1500); i++) { if (five && i >= FIRSTCOME.length) break; if (five) this.begin(i, ...FIRSTCOME[i]); else this.begin(i, this.draw(trip)); this.carve(SIZE[2]); } const made = some('new'); for (let p = 0; p < PARTS; p++) this.give(p, made[p%made.length]); return; }
    if (this.held) { on.fill(0); this.next.clear(); return; }      // a test is holding the stage
    const busy = new Uint8Array(SLOTS); for (let p = 0; p < PARTS; p++) if (on[p]) { const s = S[this.part[p]]; busy[this.part[p]] = 1; if (s.state === 'new') { s.state = 'seen'; this.remember(s.who); } }
    // whoever is needed next comes from those nobody has seen; after that from the ones seen longest ago
    const fresh = some('new').sort((a, b) => S[a].at-S[b].at), taken = new Set(); for (const p of this.next) if (!on[p]) { if (S[this.part[p]].state === 'new' && !taken.has(this.part[p])) { taken.add(this.part[p]); continue; } const k = fresh.find(i => !taken.has(i)); if (k !== undefined) { this.give(p, k); taken.add(k); } }
    { const use = new Uint16Array(PLACES), ok = i => S[i].state === 'seen' || S[i].state === 'new'; for (let p = 0; p < PARTS; p++) use[this.part[p]]++; const live = [...Array(PLACES).keys()].filter(ok); if (live.length > 1) for (let n = 0; n < 6; n++) { let lo = live[0], hi = live[0]; for (const i of live) { if (use[i] < use[lo]) lo = i; if (use[i] > use[hi]) hi = i; } if (use[hi]-use[lo] < 2) break; let moved = false; for (let p = 0; p < PARTS && !moved; p++) if (this.part[p] === hi && !on[p] && !this.next.has(p)) { this.give(p, lo); use[hi]--; use[lo]++; moved = true; } if (!moved) break; } }      /* owner, 2026-12-16: "it seems to be using the same few": parts nobody sees just now move from the god who plays the most of them to the one who plays the fewest, a few a picture, so every god that is ready gets its share */
    if (!this.bake) { const rest9 = performance.now() < (this.restUntil ?? 0); let slot = rest9 ? undefined : some('empty')[0]; if (slot === undefined && !rest9 && fresh.length < READY) slot = some('seen').filter(i => !busy[i]).sort((a, b) => S[a].at-S[b].at)[0];
      const who = slot === undefined ? null : this.draw(trip); if (who) { const rest = [...Array(PLACES).keys()].filter(i => i !== slot && (S[i].state === 'seen' || S[i].state === 'new')); { const use = new Uint16Array(PLACES); for (let p = 0; p < PARTS; p++) use[this.part[p]]++; for (let p = 0; p < PARTS; p++) if (this.part[p] === slot) { const lo = rest.reduce((b, i) => use[i] < use[b] ? i : b, rest[0]); this.give(p, lo); use[lo]++; } } this.begin(slot, who); } }
    else this.carve(this.pace ?? 2);
    on.fill(0); this.next.clear(); }
  // for tests: put one entity in slot 0 and let it play every part
  hold(e) { e = typeof e === 'string' ? EVERYONE.find(x => x.name === e) : e; this.held = e; const come = this.begin(0, e); if (come) { for (let p = 0; p < PARTS; p++) this.give(p, 0); return come; } this.carve(SIZE[2]); for (let p = 0; p < PARTS; p++) this.give(p, 0); }
  free() { this.held = null; }
}

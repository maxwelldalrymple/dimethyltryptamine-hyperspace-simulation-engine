// The gods come in as guests: there is room for GUESTS of them at a time, each with a layer of its own among the figures. guests-worker.js makes them, pantheon.js says what each looks like.
import * as THREE from 'three'; import { recipe } from './pantheon.js'; import { house, GUESTS } from './figures.js';
const KINDS = { put: [THREE.BufferAttribute, true], root: [THREE.BufferAttribute, true], ids: [THREE.BufferAttribute, false], lie: [THREE.BufferAttribute, true], axis: [THREE.BufferAttribute, true], tint: [THREE.BufferAttribute, true], hold: [THREE.BufferAttribute, true] };
const worker = GUESTS ? new Worker(new URL('./guests-worker.js', import.meta.url), { type: 'module' }) : null, waiting = new Map(); let count = 0, wake; export const awake = new Promise(ok => { wake = ok; });
if (worker) { worker.onmessage = ({ data: { n, g, bad } }) => { if (n < 0) return wake(); const w = waiting.get(n); waiting.delete(n); if (bad) console.error('guests:', bad); w(g ?? null); }; worker.onerror = e => console.error('guests:', e.message); worker.onmessageerror = () => console.error('guests: no message'); }
export const invite = e => { const r = recipe(e), n = count++; return new Promise(ok => { waiting.set(n, ok); worker.postMessage({ n, r }); }).then(g => g && { ...g, r }); };
// What guest k wears, for every set of rooms that draws it (main.js). Each time somebody else comes its meshes get other points
export const wardrobe = Array.from({ length: GUESTS }, () => ({ meshes: [], levels: null }));
const wearing = (mesh, level) => { const g = mesh.geometry, l = level; g.dispose(); for (const k in KINDS) g.setAttribute(k, l.attrs[k]); g.setIndex(l.I); };
export const worn = (k, lv, mesh) => { const w = wardrobe[k]; w.meshes.push([mesh, lv]); if (w.levels) wearing(mesh, w.levels[lv]); };
export function seatGuest(k, g) {      // the guest takes the place: points, bones and clothes at once
  house(k, g, g.r.base); const free = a => a.onUpload(function () { this.array = null; }); const w = wardrobe[k]; w.levels = g.levels.map(l => ({ attrs: Object.fromEntries(Object.entries(KINDS).map(([n, [A, norm]]) => [n, free(new A(l[n], 4, norm))])), I: free(new THREE.BufferAttribute(l.I, 1)) })); for (const [m, lv] of w.meshes) wearing(m, w.levels[lv]); }

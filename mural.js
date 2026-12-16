// The face rooms: the far wall is the owner's picture, pushed out into real depth (sculpts/relief.py), and all of it moves.
import * as THREE from 'three';
const asked = new URLSearchParams(location.search).get('wall');      // ?wall=name pins one design (sculpts/rooms/name; ?wall=main is the first, teal one) and nothing swaps
export const pinned = asked !== null, list = pinned ? [asked === 'main' ? '' : asked.replace(/[^a-z0-9-]/gi, '')] : await fetch(new URL('./sculpts/rooms/list.json', import.meta.url)).then(r => r.json()).catch(() => ['']);
export const first = pinned ? list[0] : (() => { const n = +(localStorage.getItem('wall9') ?? 0) || 0; localStorage.setItem('wall9', (n+1) % list.length); return list[n % list.length] ?? ''; })();      /* owner, 2026-12-15: "you need to use all the face rooms - we are creating more", then "Yes, switch in-game": each visit starts at the next design, and main.js swaps to the next one in sculpts/rooms/list.json whenever no face is in sight (the picture-to-wall skill's install.sh adds new rooms to the list) */
// One design, everything built from it: design(name) loads sculpts/rooms/name ("" is sculpts itself)
export async function design(wall) {
const at = f => new URL('./sculpts/'+(wall ? `rooms/${wall}/` : '')+f, import.meta.url), N = (await (await fetch(at('relief.json'))).json()).size;
const raw = await new Response((await fetch(at('relief.bin'))).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const art = await new THREE.TextureLoader().loadAsync(at('art.webp').href); art.colorSpace = THREE.SRGBColorSpace; art.wrapS = art.wrapT = THREE.MirroredRepeatWrapping; art.anisotropy = 8;
const half = (k, smooth, from = raw) => { const t = new THREE.DataTexture(new Uint16Array(from, k*N*N*8, N*N*4), N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.magFilter = smooth ? THREE.LinearFilter : THREE.NearestFilter; t.minFilter = smooth ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter; t.generateMipmaps = smooth; t.needsUpdate = true; return t; };
const load = async f => new Response((await fetch(at(f))).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), tex = async f => { const t = await new THREE.TextureLoader().loadAsync(at(f).href); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.anisotropy = 8; return t; };
const [back, rawBack] = await Promise.all([tex('back.webp'), load('back.bin')]);
const uniforms = { uArt: { value: art }, uDeep: { value: half(0, true) }, uTurns: { value: half(1, false) } };
// A net over the picture, a little wider than it, so that its rim sinks into the wall behind
const K = 300, WIDE = 1.22, P = [], I = []; for (let y = 0; y <= K; y++) for (let x = 0; x <= K; x++) P.push((x/K*2-1)*WIDE, (y/K*2-1)*WIDE, 0);
for (let y = 0; y < K; y++) for (let x = 0; x < K; x++) { const q = y*(K+1)+x; I.push(q, q+1, q+K+2, q, q+K+2, q+K+1); }
const net = { P, I };

// What is left when the giant's head, the small heads and the hands are taken out (sculpts/pieces.py), and those pieces: solid things with a front and a back, moved by their own joints
const behind = { uArt: { value: back }, uDeep: { value: half(0, true, rawBack) }, uTurns: { value: half(1, false, rawBack) } };
// The wall's hoses and rings as cords of their own (sculpts/pieces.py)
const [rawHoses, hs] = await Promise.all([load('hoses.bin'), fetch(at('hoses.json')).then(r => r.json())]);
const hoses = { P: new Float32Array(rawHoses, 0, hs.points*3), M: new Float32Array(rawHoses, hs.points*12, hs.points*4), F: hs.fine ? new Float32Array(rawHoses, hs.points*28, hs.points*4) : null, plain: hs.plain ?? 0, skip: hs.skip ?? 0, S: hs.fine ? new Float32Array(rawHoses, hs.points*44, hs.points*4) : null, I: new Uint32Array(rawHoses, hs.points*(hs.fine ? 60 : 28), hs.triangles*3) };
// The wall as parts: which two cells share a place, and what each is made of (cells.py)
const cells = hs.cells ? await (async () => { const { side, mode } = hs.cells, n = hs.cells.all ?? hs.cells.n, b = await load('cells.bin'), D = new Float32Array(b, 0, n*8*4), w = new Uint8Array(b, n*8*16, side*side*12), q = new Uint8Array(side*side*24); for (let k = 0; k < side*side*6; k++) { q[k*4] = w[k*2]; q[k*4+1] = w[k*2+1]; } const who = new THREE.DataTexture(q, side*6, side, THREE.RGBAFormat, THREE.UnsignedByteType), all = new THREE.DataTexture(D, n, 8, THREE.RGBAFormat, THREE.FloatType); for (const t of [who, all]) { t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; } return { who, all, mode, D }; })() : null;
// Eyes that stand on the wall, where the picture has them (fire.py in the picture-to-wall skill)
const gaze = hs.eyes ? await (async () => { const b = await load('eyes.bin'), n = hs.eyes.points, V = new Float32Array(b, 0, n*11), at = new Float32Array(n*4), lie = new Float32Array(n*4), part = new Float32Array(n*4); for (let i = 0; i < n; i++) { const o = i*11; at.set([V[o], V[o+1], V[o+2], 0], i*4); lie.set([V[o+3], V[o+4], V[o+5], V[o+6]], i*4); part.set([V[o+7], V[o+8], V[o+9], V[o+10]], i*4); } return { P: new Float32Array(n*3), at, lie, part, I: new Uint32Array(b, n*44, hs.eyes.triangles*3) }; })() : null;
// The heads: true solids with a skin of their own all the way round (sculpts/heads.py), each in its own frame, in true lengths
const [rawHeads, set, skin, rawMid] = await Promise.all([load('heads.bin'), fetch(at('heads.json')).then(r => r.json()), tex('skin.webp'), load('middle.bin')]); const hn = set.points;
const heads = { Q: new Int16Array(rawHeads, 0, hn*12), I: new Uint32Array(rawHeads, hn*24, set.triangles*3), mid: new Uint32Array(rawMid), lower: new Uint32Array(await load('lower.bin').catch(() => rawMid)), far: new Uint32Array(rawHeads, hn*24+set.triangles*12, set.plain*3) };
const skins = { uSkin: { value: skin }, uArt: { value: art } };
const pad = a => [...a, ...Array(5-a.length).fill(a.at(-1))], g3 = a => `vec3(${a.map(x => x.toFixed(5)).join(',')})`;
const stuffs = `const vec4 EYES = vec4(${(set.eyes ?? [0, 0, 0]).map(x => x.toFixed(4)).join(',')},${set.eyes ? 1 : 0}.);      // the colour the eyes burn in, if the picture has its own
const vec2 STUFF[11] = vec2[11](${set.stuff.map(p => `vec2(${p.map(x => x.toFixed(5)).join(',')})`).join(',')});\n`;
const necks = `const float HOLD9 = ${set.hold ? 1 : 0}.; const vec3 SEAT[11] = vec3[11](${set.at.map(g3).join(',')}); const vec3 TURN[11] = vec3[11](${set.turn.map(g3).join(',')}); const float LIFT = ${set.lift.toFixed(5)}, GAPE = ${set.gape.toFixed(5)}; const vec3 PIN = ${g3((set.pin ?? [0, 0, 0]))}; const vec2 HINGE = vec2(${set.hinge.map(x => x.toFixed(5)).join(',')}); const vec3 KNOT[25] = vec3[25](${set.bones.flatMap(pad).map(g3).join(',')}), FLEX[5] = vec3[5](${set.flex.map(g3).join(',')}), ELBOW = ${g3(set.elbow)}, WRIST = ${g3(set.wrist)}; const float REACH[25] = float[25](${set.reach.flatMap(pad).map(x => x.toFixed(5)).join(',')}); const int KNOTS[5] = int[5](${set.bones.map(b => b.length-1).join(',')});\n`;
const glow = set.glow ?? [.03, .20, .26];      // the light along the edges
const shade = set.shade ?? [1, 1, 1, 1];
return { name: wall, pal9: hs.pal ?? null, world: !!hs.motifs, uniforms, net, behind, hoses, cells, gaze, heads, skins, stuffs, necks, glow, shade };
}

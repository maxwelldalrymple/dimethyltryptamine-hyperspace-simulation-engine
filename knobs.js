// DMT engine: every effect has its own knob (owner, 2026-12-16: "I want this to be a dmt engine so I want ever controll and effect we have put in to be adjustable by the user").
// A knob multiplies that one effect's share of the "Effect strength" slider (0 off, 100% as it was, 300%); the bell, the minutes and every limit stay. Walls still stop at 100% of slider times knob.
// Shader effects are found by the same texts slider.mjs uses, and renamed only in the copy the graphics card compiles (material.vertexShader stays as written, so slider.mjs still works).
import * as THREE from 'three';
export const FX9 = [      // [key, group, name, texts in the shaders (none: worked out on the CPU in main.js)]
  ['shapes', 'Walls', 'Room shapes', ['float w = stray(a,1.)*pf; limb = 0.']], ['breathe', 'Walls', 'Walls breathe', ['.0103*most(1.)']], ['ripple', 'Walls', 'Walls ripple', ['.0227*most(1.)']],
  ['tides', 'Walls', 'Colour tides and glow', ['strength = most(3.5)']], ['loose', 'Walls', 'Wall drawings let loose', ['float riot = mix(stray(A,2.),stray(B,2.),melt)']], ['swirl', 'Walls', 'Wall drawings swirl', ['(.92+.50*most(5.))']],
  ['lines', 'Walls', 'Glowing map lines', ['mix(stray(A,1.),stray(B,1.),melt)*.8*(1.+.5*extra())']], ['deepen', 'Walls', 'Colour deepens', ['(.86+.34*(1.-exp(-max(uAge-.35,0.)*.8))*min(uPush,1.)+.32*max(uPush-1.,0.)*pale)']],
  ['clocks', 'Walls', 'Clocks differ inside a room', ['uOdd*fair(2.5)*']], ['slowfar', 'Walls', 'Time slower with distance', ['uOdd*fair(2.2)']],
  ['doorshape', 'Doors', 'Door shapes', ['float odd = stray(id,3.)']], ['doorsize', 'Doors', 'Door sizes', ['exp2(.7*most(1.5)*']], ['heal', 'Doors', 'Doors heal and open', ['grown()*bell(uNow*(.035']],
  ['bend', 'Space', 'Space bends (paths, doors, zoom)', []], ['turn', 'Space', 'Turning and walking warp you', []], ['laws', 'Space', 'Rooms change speed, time, view', []],
  ['gravity', 'Space', 'Rooms pull, push and spin you', []], ['trail', 'Space', 'Light trail', []],
  ['crowd', 'Beings', 'How many heads in a room', ['return 19.49*pow(x,20./(1.+3.*most(1.)))']], ['ways', 'Beings', 'Follow, flee, spin, float, fuse', ['amp9 = (.15+s9)*most(1.)']],
  ['often', 'Beings', 'How often they move', ['(.42+.45*uTrip)*min(uPush,1.)+.12*extra()']], ['far', 'Beings', 'How far head and body move', ['g = fair(1.9); Act o;']],
  ['feel', 'Beings', 'How strong a feeling is', ['*min(uPush+.25,1.+.2*extra())', '1.15+.12*extra()']], ['which', 'Beings', 'Which feelings come up', ['*1.62*fair(1.5)']],
  ['sway', 'Beings', 'Feathers, scales and cords sway', ['id = hold.w, strong = most(1.7)']], ['wear', 'Beings', 'Colours of what they wear', ['vec2 piece){ float g = most(2.2)']], ['hair', 'Beings', 'Beard and hair blow', ['strong = min(most(1.8),2.9)']],
  ['skins', 'Beings', "The old monsters' skins", ['clamp(.32*most(1.)*(1.+.60*lean(idW+lap1,84.)),0.,.46+.14*extra())']], ['eyepat', 'Beings', 'Patterns in the eyes', ['*most(3.)+tt*.07']], ['molecules', 'Beings', 'Molecules stream over the skin', []],
  ['fsway', 'Face rooms', 'The wall sways', ['.65*uAlive*most(2.)']], ['fheads', 'Face rooms', 'How many small heads come out', ['.35+1.4*extra())']], ['fwide', 'Face rooms', 'How wide the giant opens its mouth', ['(.35+.65*most(1.))*(1.+.35*extra())']],
  ['fmouth', 'Face rooms', 'The giant opens its mouth', ['min(strong(4.),1.+.22*extra())']], ['stare', 'Face rooms', 'Eyes stare at you', ['smoothstep(.35,1.,grown()))+.22*extra()']], ['blink', 'Face rooms', 'Eyes blink', ['float g = most(1.), T9']],
  ['shut', 'Face rooms', 'Eyes shut together', ['-.15*(uPush-1.)', 'n9 = lean(m9,7.)*(.35+g)']], ['swell', 'Face rooms', 'Eyes swell', ['min(strong(5.),3.2)']], ['cords', 'Face rooms', 'Light runs along the cords', ['strong(6.)']],
  ['burn', 'Face rooms', 'Eyes burn', ['strong(7.)']], ['glitter', 'Face rooms', 'Gold and fur glitter', ['strong(5.)*sin(t*(1.+2.*vRun.w)', '.16*strong(5.)', '.0005*strong(5.)']],
];
const AT = Object.fromEntries(FX9.map(([k], i) => [k, i]));
export const fxU9 = { value: FX9.map(([k]) => { try { const v = +localStorage['fx-'+k]; return Number.isFinite(v) && localStorage['fx-'+k] != null ? v : 1; } catch { return 1; } }) };
export const K9 = key => fxU9.value[AT[key]];
export const setK9 = (key, v) => { fxU9.value[AT[key]] = v; try { localStorage['fx-'+key] = v; } catch {} };
const rename = (t, i) => { const k = `uFx9[${i}]`; return t.replace(/\bmost\(/g, `mostK(${k},`).replace(/\bfair\(/g, `fairK(${k},`).replace(/\bextra\(\)/g, `extraK(${k})`).replace(/\bgrown\(\)/g, `grownK(${k})`).replace(/\bstray\(/g, `strayK(${k},`).replace(/\bstrong\(/g, `strongK(${k},`).replace(/\buPush\b/g, `(uPush*${k})`); };
const BLOCK = '#define MIGHT9 uMight\n#endif', DEFS = `
uniform float uFx9[${FX9.length}];
#ifdef WALLCAP
  #define PUSHK(k) min(uPush*(k),1.)
  #define MIGHTK(k) (uAge*min(uPush*(k),1.))
#else
  #define PUSHK(k) (uPush*(k))
  #define MIGHTK(k) (uMight*(k))
#endif
`;
const patch = src => { if (!src) return src; let s = src; FX9.forEach(([, , , texts], i) => { for (const t of texts) if (s.includes(t)) s = s.split(t).join(rename(t, i)); });
  if (!s.includes(BLOCK)) return s === src ? src : `uniform float uFx9[${FX9.length}];\n`+s;      /* a pass without the shared part (the last pass): only plain uPush texts can be hooked there */
  s = s.replace(BLOCK, BLOCK+DEFS);
  s = s.replace('float extra(){ return max(PUSH9-1.,0.); }', m => m+' float grownK(float k){ return MIGHTK(k); } float mostK(float k, float m){ return m*(1.-exp(-uAge/m))*PUSHK(k); } float fairK(float k, float m){ float p = PUSHK(k); return m*(1.-exp(-uAge/m))*min(p,1.+.4*(p-1.)); } float extraK(float k){ return max(PUSHK(k)-1.,0.); }');
  s = s.replace('float stray(int a, float k){ return min(abs(lean(float(a),k))*.86*MIGHT9,1.); }', m => m+' float strayK(float q, int a, float k){ return min(abs(lean(float(a),k))*.86*MIGHTK(q),1.); }');
  s = s.replace('float strong(float k){ return uAlive*most(1.9)*(.55+.75*max(bell(uNow*.05,k),0.)); }', m => m+' float strongK(float q, float k){ return uAlive*mostK(q,1.9)*(.55+.75*max(bell(uNow*.05,k),0.)); }');
  return s; };
THREE.Material.prototype.onBeforeCompile = function (shader) { const v = patch(shader.vertexShader), f = patch(shader.fragmentShader); if (v !== shader.vertexShader || f !== shader.fragmentShader) { shader.vertexShader = v; shader.fragmentShader = f; shader.uniforms.uFx9 = fxU9; } };
export const fxPatch9 = patch;

// Test helper: the true cost of a picture in face rooms and creature rooms, in a row as in play: least of three. race(power). Run it on the last version and on this one, back to back
const { run } = await import('./cost.mjs'), h = window.hyper;
export const race = async (power = 1) => { h.feel.power = power; const o = []; for (const y of [.4, 1.7, 3]) { h.stand(.45, y); h.step(.1); const t = []; for (let k = 0; k < 3; k++) t.push(await run(12)); o.push(Math.min(...t)); } return o; };

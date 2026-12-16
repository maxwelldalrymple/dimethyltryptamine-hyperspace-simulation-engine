// Test helper: page k of everyone, 48 to a sheet.
import { names, EVERYONE } from './cast-look.mjs'; import { COUNT } from './beings.js';
export const page = async (k, per = 48, d = .30) => { await names(EVERYONE.slice(k*per, k*per+per).map(e => e.name), 8, 400, d); document.getElementById('sh').style.width = '1600px'; return k; };

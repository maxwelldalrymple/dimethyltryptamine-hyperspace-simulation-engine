import { names } from './cast-look.mjs'; export const big = async (l, c = 4, d = .24, sz = 400*4/c) => { await names(l, c, sz, d); document.getElementById('sh').style.width = '1600px'; return 1; };

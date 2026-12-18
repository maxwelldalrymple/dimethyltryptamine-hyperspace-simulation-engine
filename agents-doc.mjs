// Writes AGENTS.md and llms.txt from params.js, so the guide for AI agents always matches the Links tab and engine.help().
// node agents-doc.mjs <folder>   (default: this folder)
import { writeFileSync } from 'node:fs';
import { NAME, PARAMS } from './params.js';
const out = process.argv[2] ?? '.', SITE = 'https://maxwelldalrymple.github.io/dimethyltryptamine-hyperspace-simulation-engine/';
const FX = [...(await import('node:fs')).readFileSync(new URL('./knobs.js', import.meta.url), 'utf8').matchAll(/\['([a-z]+)', '([^']+)', (?:'([^']+)'|"([^"]+)")/g)].map(m => [m[1], m[2], m[3] ?? m[4]]);
const table = g => '| setting | values | default | what it does | example |\n|---|---|---|---|---|\n' + PARAMS.filter(p => p[5] === g).map(([n, v, d, w, e]) => `| \`${n}\` | ${v} | ${d} | ${w} | ${e ? '`?' + e + '`' : ''} |`).join('\n');
const md = `# ${NAME}: guide for AI agents

A real-time DMT-like journey through hyperbolic space, in the browser (three.js, WebGL 2). Open it at ${SITE}

The trip opens in an ordinary room, goes through five phases (Threshold, Chrysanthemum, Magic eye, Waiting room), breaks through into hyperspace at 1:40 on the timeline, peaks and comes down. Rooms are cells of a hyperbolic tiling; floating heads (3789 gods of 42 peoples) hang in them; zooming into a head takes you into its inner world; some rooms turn into giant faces. Every effect has a strength from 0 to 300%.

## Two ways to drive it

1. **The address.** Put settings after \`?\`, joined by \`&\`: \`${SITE}?stage=peak&strength=250&pause\`. Full list below.
2. **JavaScript in the page.** Once loaded, the page has \`window.engine\`. Start with \`engine.help()\` and \`engine.state()\`.

\`\`\`js
await new Promise(r => { const w = () => window.engine ? r() : setTimeout(w, 200); w(); });
engine.help();                 // everything below, as an object
engine.state();                // { t, clock, stage, paused, speed, strength, effectsChanged, ..., link }
engine.go('Peak');             // or engine.go(345) or engine.go('5:45')
engine.pause(true);            // holds the trip; the world still moves and you can still look and fly
engine.speed(1);               // trip speed 0.25 to 20 (default 4)
engine.strength(250);          // all effects, percent 0 to 300
engine.effect('gravity', 0);   // one effect, percent 0 to 300; keys: engine.effects()
engine.preset('Visionary');    // Gentle, Classic, Visionary, Steady cam, Breakthrough, Crowds, Face hunter, Chaos
engine.set({ stage: 'peak', strength: 200, fx: 'crowd:300,gravity:0', pause: true });
engine.look(0.3, 0);           // turn right a little (radians)
await engine.press('forward', 800);   // forward back left right up down zoomIn zoomOut lookUp lookDown lookLeft lookRight rollLeft rollRight fast
const jpeg = await engine.photo({ max: 1280 });   // data URL of the picture
engine.link();                 // an address that reopens this exact moment
engine.params();               // the address settings below, as objects
\`\`\`

## Stages (timeline seconds)

${[['Ordinary room', 0], ['Threshold', 20], ['Chrysanthemum', 40], ['Magic eye', 60], ['Waiting room', 80], ['Breakthrough', 100], ['Deep hyperspace', 340], ['Peak', 520], ['Come-down', 940], ['Afterglow', 1270]].map(([n, s]) => `- ${n}: ${s} s (${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')})`).join('\n')}

The timeline is 1300 s long at speed 1; at the default speed 4 it runs four times faster.

## Address settings

### Trip and controls
${table('play')}

### What you meet
${table('look')}

### Tuning and tests
${table('dev')}

## Effects (keys for \`fx\` and \`engine.effect\`)

${FX.map(([k, g, n]) => `- \`${k}\` (${g}): ${n}`).join('\n')}

## Keys

W S A D or arrows fly, Space and C up and down, I K J L look, Q E roll, Z X or scroll zoom (without end), Shift faster, P pause, N sound on/off, M panel, H hide every control.

## Sound

Binaural music and the beings' voices (sound.js, files in sound/). Browsers allow no sound before a click, tap or key, so it starts at the first one; N or \`?sound=0\` turns it off (remembered). The music follows the picture: louder and brighter as you move and as the trip climbs, darker before hyperspace, a dip then a bloom when a face room forms; left and right are never changed, so the binaural beat stays. The voices are short lines people report the beings saying; they speak only in hyperspace while no face room is forming or in sight, at gaps that shorten as the trip climbs, and the music ducks under them. \`window.sound9.state\` shows what it is doing; \`sound9.on = false\` mutes it.

## Good to know

- Nothing is solid: you pass through walls and heads. Zooming into a head goes into its inner world.
- In a face room the giants hold still once you move, so you can reach them. Fly at a giant's mouth and it opens: you go down its throat into the next room. \`hyper.hold9\` shows the hold (w 0 to 1).
- The page draws at full screen resolution and asks a lot of the graphics card. When automating, wait a frame or more between pictures; a hundred pictures in a row without waiting can make the browser drop the page.
- Settings changed from the address or the API are remembered by the browser like the panel's own (localStorage).
- A shared look from the panel's Presets tab travels in the hash: \`#engine=<base64 JSON>\` with \`{p: strength 0-3, f: {effect: 0-3}, m: morph seconds, d: come-down, v: speed, s: timeline seconds}\`.
`;
writeFileSync(out + '/AGENTS.md', md);
writeFileSync(out + '/llms.txt', `# ${NAME}

> A real-time DMT-like journey through hyperbolic space in the browser. Drive it by address settings (?stage=peak&strength=250&pause) or by window.engine in the page (engine.help()).

- [Play](${SITE})
- [Guide for AI agents](${SITE}AGENTS.md): every address setting, the window.engine API, stages, effects, keys
`);
console.log('wrote', out + '/AGENTS.md', out + '/llms.txt', PARAMS.length, 'settings', FX.length, 'effects');

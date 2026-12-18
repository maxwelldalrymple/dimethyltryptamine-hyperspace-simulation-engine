# Dimethyltryptamine Hyperspace Simulation Engine: guide for AI agents

A real-time DMT-like journey through hyperbolic space, in the browser (three.js, WebGL 2). Open it at https://maxwelldalrymple.github.io/dimethyltryptamine-hyperspace-simulation-engine/

The trip opens in an ordinary room, goes through five phases (Threshold, Chrysanthemum, Magic eye, Waiting room), breaks through into hyperspace at 1:40 on the timeline, peaks and comes down. Rooms are cells of a hyperbolic tiling; floating heads (3789 gods of 42 peoples) hang in them; zooming into a head takes you into its inner world; some rooms turn into giant faces. Every effect has a strength from 0 to 300%.

## Two ways to drive it

1. **The address.** Put settings after `?`, joined by `&`: `https://maxwelldalrymple.github.io/dimethyltryptamine-hyperspace-simulation-engine/?stage=peak&strength=250&pause`. Full list below.
2. **JavaScript in the page.** Once loaded, the page has `window.engine`. Start with `engine.help()` and `engine.state()`.

```js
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
```

## Stages (timeline seconds)

- Ordinary room: 0 s (0:00)
- Threshold: 20 s (0:20)
- Chrysanthemum: 40 s (0:40)
- Magic eye: 60 s (1:00)
- Waiting room: 80 s (1:20)
- Breakthrough: 100 s (1:40)
- Deep hyperspace: 340 s (5:40)
- Peak: 520 s (8:40)
- Come-down: 940 s (15:40)
- Afterglow: 1270 s (21:10)

The timeline is 1300 s long at speed 1; at the default speed 4 it runs four times faster.

## Address settings

### Trip and controls
| setting | values | default | what it does | example |
|---|---|---|---|---|
| `t` | seconds or m:ss on the timeline (0 to 1300) | 0 | Start at this exact point of the trip. 0 to 100 s are the opening phases, hyperspace begins at 100 s (1:40). | `?t=7:00` |
| `stage` | Ordinary room, Threshold, Chrysanthemum, Magic eye, Waiting room, Breakthrough, Deep hyperspace, Peak, Come-down, Afterglow | Ordinary room | Start at the beginning of a stage (spaces may be left out or written as - or _). | `?stage=peak` |
| `strength` | percent, 0 to 300 | 100 | Effect strength for everything at once. | `?strength=250` |
| `speed` | 0.25 to 20 | 4 | Trip speed: how fast the trip moves on through its stages. | `?speed=1` |
| `pause` | (no value), 1 or 0 | off | Hold the trip where it is. The world still moves and you can still look and fly around. | `?pause` |
| `preset` | Gentle, Classic, Visionary, Steady cam, Breakthrough, Crowds, Face hunter, Chaos |  | Start from a built-in look. Other settings in the address are applied on top of it. | `?preset=visionary` |
| `fx` | key:percent pairs, comma separated (keys: see the effect list) | every effect 100 | Set single effects, 0 to 300 each. 0 turns one off. | `?fx=gravity:0,crowd:300` |
| `comedown` | 1 or 0 | 1 | Whether the trip comes down after the peak (Come-down, Afterglow). | `?comedown=0` |
| `morph` | seconds, 0 to 240 (0 = never) | 60 | How long until the room you stand in turns into a giant face. | `?morph=15` |
| `ways` | 1 or 0 | 0 | Head behaviours: heads follow, flee, spin, circle... (off: every head floats in the middle facing you). | `?ways=1` |
| `fov` | degrees, 60 to 120 | 84 | Field of view. | `?fov=100` |
| `invert` | 1 or 0 | 0 | Invert looking up and down. | `?invert=1` |
| `quality` | auto, high, medium, low | auto | Picture quality. Low and medium draw fewer pixels for weaker computers. | `?quality=high` |
| `cap` | percent, 10 to 100 | 70 | Computer use limit: the most of the graphics card and processor the engine may keep busy. Lower is gentler on weak computers (fewer pictures a second, Auto quality drops pixels); 100 = no limit. | `?cap=25` |
| `sound` | 1 or 0 | 1 | Binaural music and the beings' voices. They start at your first click, tap or key (browsers allow no sound before that); N turns them on and off. | `?sound=0` |
| `cinema` | (no value) | off | Hide every control (press H to bring them back). | `?cinema` |
| `panel` | trip, fx, cam, pre, cap, keys, url | closed | Open the control panel on this tab. | `?panel=url` |

### What you meet
| setting | values | default | what it does | example |
|---|---|---|---|---|
| `skip` | (no value) | off | Skip the opening phases and start in hyperspace. | `?skip` |
| `minutes` | minutes, 0 to 20 | 0 | How far into hyperspace you are when it begins (every effect grows over the first 10 minutes). | `?skip&minutes=6` |
| `god` | a god name from gods.js (3789 of 42 peoples) | random | Put this god first among the floating heads. | `?god=Anubis` |
| `wall` | a face room design: main, fire, melt, veins, horns, violet, ivory, mushroom, goddess, thirdeye, chrome, eyecrown, crystal, bluemask, redface, fractal, cosmic, smoke, tribal, tentacle, stripes, spiral, openeye, galaxy, chakra, potion, kali, lace, tunnel, lotus | takes turns | Use only this face room design (otherwise the designs take turns). | `?wall=fire` |
| `face` | (no value) | off | Start inside a face room. | `?face&wall=main` |
| `fall` | (no value) | off | Falling face rooms. | `?face&fall` |
| `faces` | 1 to 6 | by chance | Giants in a face room (2 opposite, up to 6 like a cube). | `?face&faces=6` |
| `crowd` | 1 to 20 | by chance | Floating heads in every room. | `?crowd=20` |
| `way` | 0 to 16 | by chance | One head behaviour in every room: 0 follows, 1 avoids, 2 chases, 3 runs away, 4 upside down, 5 spins, 6 own axis, 7 floats, 8 faster change, 9 slower change, 10 crowd, 11 fused, 12 in your face, 13 guards the door, 14 creeps up, 15 circles, 16 mirrors you. | `?way=15` |
| `grav` | number (0 = off, 1 normal, 2 double) | 1 | Room gravity: rooms pull you in, push you on or spin you. | `?grav=0` |

### Tuning and tests
| setting | values | default | what it does | example |
|---|---|---|---|---|
| `guests` | 1 to 64 | 25 | Gods built at once. | `?guests=40` |
| `heads` | distance | 2.8 | How far away floating heads are still drawn. | `?heads=2.3` |
| `near` | 0, 1, 2 | 2 | Rooms drawn: within this many doorways (0 = as far as you see). | `?near=1` |
| `room` | number | 1.5 | How much bigger face rooms feel (1 = old size). | `?room=1` |
| `giant` | number | 1.25 | Size of the giant face and its hands. | `?giant=1` |
| `floor` | 0 to 1 | 0.35 | How strong effects still are at 0% strength. | `?floor=0` |
| `gate` | number | 40 | Only one room in this many can be a face room by itself. | `?gate=1` |
| `layers` | 0 to 12 | 4 | Layers of cables in a face room wall (more costs speed). | `?layers=8` |
| `fat` | number | 1.5 | Thickness of face room cables. | `?fat=2` |
| `open` | c, a, off | c | Face rooms seen from next door: c open doorways, a no wall between, off closed. | `?open=a` |
| `rainbow` | 1 | off | The old rainbow look at high strength. | `?rainbow=1` |
| `wallkeep` | 0 | 1 | 0 lets heads cross room walls (test only). | `?wallkeep=0` |
| `rows` | number | 256 | Most figures drawn at once. | `?rows=128` |
| `crowdfar` | distance | 1.35 | How far away a crowd of heads is still drawn. | `?crowdfar=1` |
| `sharpness` | (no value) | off | Show the sharpness meter. | `?sharpness` |
| `roomis, kcalm, lap, tuck, fit, near9, dbgw` | numbers |  | Internal test switches; leave them out. |  |

## Effects (keys for `fx` and `engine.effect`)

- `shapes` (Walls): Room shapes
- `breathe` (Walls): Walls breathe
- `ripple` (Walls): Walls ripple
- `tides` (Walls): Colour tides and glow
- `loose` (Walls): Wall drawings let loose
- `swirl` (Walls): Wall drawings swirl
- `lines` (Walls): Glowing map lines
- `deepen` (Walls): Colour deepens
- `clocks` (Walls): Clocks differ inside a room
- `slowfar` (Walls): Time slower with distance
- `doorshape` (Doors): Door shapes
- `doorsize` (Doors): Door sizes
- `heal` (Doors): Doors heal and open
- `bend` (Space): Space bends (paths, doors, zoom)
- `turn` (Space): Turning and walking warp you
- `laws` (Space): Rooms change speed, time, view
- `gravity` (Space): Rooms pull, push and spin you
- `trail` (Space): Light trail
- `crowd` (Beings): How many heads in a room
- `ways` (Beings): Follow, flee, spin, float, fuse
- `often` (Beings): How often they move
- `far` (Beings): How far head and body move
- `feel` (Beings): How strong a feeling is
- `which` (Beings): Which feelings come up
- `sway` (Beings): Feathers, scales and cords sway
- `wear` (Beings): Colours of what they wear
- `hair` (Beings): Beard and hair blow
- `skins` (Beings): The old monsters' skins
- `eyepat` (Beings): Patterns in the eyes
- `molecules` (Beings): Molecules stream over the skin
- `fsway` (Face rooms): The wall sways
- `fheads` (Face rooms): How many small heads come out
- `fwide` (Face rooms): How wide the giant opens its mouth
- `fmouth` (Face rooms): The giant opens its mouth
- `stare` (Face rooms): Eyes stare at you
- `blink` (Face rooms): Eyes blink
- `shut` (Face rooms): Eyes shut together
- `swell` (Face rooms): Eyes swell
- `cords` (Face rooms): Light runs along the cords
- `burn` (Face rooms): Eyes burn
- `glitter` (Face rooms): Gold and fur glitter

## Keys

W S A D or arrows fly, Space and C up and down, I K J L look, Q E roll, Z X or scroll zoom (without end), Shift faster, P pause, N sound on/off, M panel, H hide every control.

## Sound

Binaural music and the beings' voices (sound.js, files in sound/). Browsers allow no sound before a click, tap or key, so it starts at the first one; N or `?sound=0` turns it off (remembered). The music follows the picture: louder and brighter as you move and as the trip climbs, darker before hyperspace, a dip then a bloom when a face room forms; left and right are never changed, so the binaural beat stays. The voices are short lines people report the beings saying; they speak only in hyperspace while no face room is forming or in sight, at gaps that shorten as the trip climbs, and the music ducks under them. `window.sound9.state` shows what it is doing; `sound9.on = false` mutes it.

## Good to know

- Nothing is solid: you pass through walls and heads. Zooming into a head goes into its inner world.
- In a face room the giants hold still once you move, so you can reach them. Fly at a giant's mouth and it opens: you go down its throat into the next room. `hyper.hold9` shows the hold (w 0 to 1).
- The page draws at full screen resolution and asks a lot of the graphics card. When automating, wait a frame or more between pictures; a hundred pictures in a row without waiting can make the browser drop the page.
- Settings changed from the address or the API are remembered by the browser like the panel's own (localStorage).
- A shared look from the panel's Presets tab travels in the hash: `#engine=<base64 JSON>` with `{p: strength 0-3, f: {effect: 0-3}, m: morph seconds, d: come-down, v: speed, s: timeline seconds}`.

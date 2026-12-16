// Test runner outside the owner's browser (owner, 2026-12-15: "i dont want to keep restarting the fucking app").
// My tests crashed the graphics card in the Claude app's browser pane, which took the owner's game down with it and needed an app restart.
// Tests now run in a separate hidden Chrome with its own graphics process, started in the tmux session hyp-tests:
//   tmux new-session -d -s hyp-tests '"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --remote-debugging-port=9333 --user-data-dir=/tmp/hyp-tests-chrome --window-size=1402,1402 --force-device-scale-factor=2 --use-angle=metal --enable-gpu --ignore-gpu-blocklist about:blank'
// Several at once: each its own Chrome with --remote-debugging-port=<p> and --user-data-dir=/tmp/hyp-tests-chrome-<p> in its own tmux session, then PORT=<p> node side.mjs ...
// Then: node side.mjs '<page>' '<script>' [picture.png]
//   tests start in hyperspace (&skip is added; JOURNEY=1 keeps the opening phases)
//   page: a path under http://127.0.0.1:5330/versions/wip/ (e.g. 'index.html?minutes=6&face'), or '-' to stay on the page already open
//   script: run in the page like the browser tools do (await works; the last expression is printed as JSON)
// A crash there never reaches the owner's tab; the runner reloads that Chrome's page and says so.
const [, , page, script = 'document.title', shot] = process.argv;
const PORT = +(process.env.PORT ?? 9333), BASE = 'http://127.0.0.1:5330/versions/' + (process.env.VER ?? 'wip') + '/';
const list = await (await fetch(`http://127.0.0.1:${PORT}/json`)).json();
let tab = list.find(t => t.type === 'page');
if (!tab) tab = await (await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: 'PUT' })).json();
const ws = new WebSocket(tab.webSocketDebuggerUrl); let id = 0; const wait = new Map(), events = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && wait.has(d.id)) { wait.get(d.id)(d); wait.delete(d.id); } else events.push(d); };
await new Promise(r => ws.onopen = r);
const send = (method, params = {}) => new Promise(r => { const n = ++id; wait.set(n, r); ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async (expression, ms = 600000) => { const r = await Promise.race([send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, replMode: true }), new Promise(r => setTimeout(() => r({ timeout: true }), ms))]); return r; };
await send('Runtime.enable'); await send('Page.enable');
if (page && page !== '-') { await send('Page.navigate', { url: (u => process.env.JOURNEY || /[?&]skip\b/.test(u) ? u : u+(u.includes('?') ? '&' : '?')+'skip')(page.startsWith('http') ? page : BASE + page) }); await new Promise(r => setTimeout(r, 2000)); for (let i = 0; i < 60; i++) { const r = await evaluate('!!window.hyper', 5000); if (r.result?.result?.value) break; await new Promise(r => setTimeout(r, 1000)); } }
const r = await evaluate(script);
if (r.timeout) console.log('TIMEOUT');
else if (r.result?.exceptionDetails) console.log('ERROR', r.result.exceptionDetails.exception?.description ?? r.result.exceptionDetails.text);
else console.log(JSON.stringify(r.result?.result?.value ?? null));
const lost = await evaluate('window.hyper ? window.hyper.renderer.getContext().isContextLost() : "no page"', 5000);
if (lost.result?.result?.value === true || lost.result?.result?.value === 'no page') console.log('NOTE: the test Chrome lost its graphics; reload it before the next test');
if (shot) { const s = await send('Page.captureScreenshot', { format: 'png' }); (await import('node:fs')).writeFileSync(shot, Buffer.from(s.result.data, 'base64')); console.log('picture', shot); }
ws.close(); process.exit(0);

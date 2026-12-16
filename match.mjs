// Test helper: the picture itself beside what the room shows of it, everything at rest.  pairs: [x, y, w in the picture, then x, y, w on the screen in picture points at scale s]
export async function match(list, d = .3, s = .44, alive = 0, adv = 0) {
  const h = hyper, src = h.renderer.domElement, img = await createImageBitmap(await (await fetch('./sculpts/face-room.png')).blob()); h.renderer.setAnimationLoop(null); h.uniforms.uAlive.value = alive;
  h.look([0,0,d],[0,0,-.6]); h.uniforms.uNow.value += adv; for (let i = 0; i < 14; i++) { h.step(.0001); h.uniforms.uPulse.value = .5; h.render(); }
  document.getElementById('sh')?.remove(); const c = document.createElement('canvas'), B = list.length < 3 ? 800 : 600; c.id = 'sh'; c.width = 1600; c.height = 1200; c.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;z-index:99;background:#000'; document.body.append(c); const g = c.getContext('2d'), H = src.height, u = s*H/800;
  list.forEach(([x, y, w, X = x, Y = y, w2 = w], i) => { const S = list.length === 1 ? 800 : 600, oy = i*S; g.drawImage(img, x, y, w, w, 0, oy, S, S); g.drawImage(src, src.width/2+(X-800)*u, H/2+(Y-800)*u, w2*u, w2*u, S, oy, S, S); }); }

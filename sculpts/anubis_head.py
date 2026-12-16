# Anubis's head, modelled from nothing (owner, 2026-12-14: "try again from scratch"), to the owner's pictures:
# ~/.claude/skills/animal-head/references/anubis (SPEC.md + three pictures). Not the shared human head bent: its own mesh.
# A cage of cross-sections from the back of the skull to the nose, smoothed (Catmull-Clark), ears and neck their own cages.
#   blender -b --python anubis_head.py -- look      (env OUT)   front, side, three-quarter, alone, black and gold
import bpy, bmesh, math, os, sys, numpy as np

def ring(z, top, bot, w, brow=0., flat=1.):
    """One cross-section, right half from the top middle round to the bottom middle (x, y), mirrored. Head units: y up, z forward."""
    h = top-bot
    R = [(0, top), (.40*w, top-.015*flat), (.74*w, top-.12*h), (.95*w, top-.34*h), (1.0*w, top-.55*h), (.88*w, top-.72*h), (.62*w, bot+.10*h), (.32*w, bot+.01*h), (0, bot)]      # a wedge: narrow over the brow, widest at the cheeks
    if brow: R[1] = (.45*w, top+brow*.4); R[2] = (.85*w, top-.06*h+brow)      # the brow ridge stands up over each eye
    half = [(x, y, z) for x, y in R]
    return half+[(-x, y, z) for x, y, _ in half[-2:0:-1]]      # 16 points round

# Stations along the head: z, top, bottom, half width, brow
ST = [(-.58, .26, -.05, .20, 0), (-.46, .40, -.22, .31, 0), (-.28, .49, -.38, .38, 0), (-.05, .52, -.50, .44, 0), (.16, .51, -.53, .44, 0),
      (.34, .47, -.50, .38, .07), (.48, .37, -.46, .31, .04), (.62, .31, -.44, .27, 0), (.86, .27, -.40, .235, 0), (1.10, .23, -.36, .205, 0),
      (1.28, .20, -.31, .18, 0), (1.40, .17, -.25, .16, 0), (1.48, .12, -.17, .13, 0)]

def loft(rings, cap0=True, cap1=True):
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rings]; n = len(rings[0])
    for a, b in zip(V, V[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
    if cap0: bm.faces.new(V[0][::-1])
    if cap1: bm.faces.new(V[-1])
    return bm

def obj(name, bm, col, gloss=.5, level=3, crease=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = level
    for p in me.polygons: p.use_smooth = True
    mat = bpy.data.materials.new(name); mat.diffuse_color = (*col, 1); mat.roughness = 1-gloss; mat.metallic = .0; me.materials.append(mat)
    return o

def head():
    rings = [ring(*s[:4], brow=s[4]) for s in ST]
    o = obj('head', loft(rings), (.035, .035, .05), .6)
    return o

def neck():      # thick and long, from under the skull down into the chest
    rings = []
    for k, (y, z, w, d) in enumerate([(-.10, -.25, .30, .30), (-.45, -.18, .40, .42), (-.85, -.12, .44, .46), (-1.25, -.10, .50, .48), (-1.60, -.08, .70, .52)]):
        rings.append([(w*math.cos(a), y, z+d*math.sin(a)) for a in np.linspace(0, 2*math.pi, 17)[:-1]])
    return obj('neck', loft(rings, False, True), (.035, .035, .05), .6)

def ear(sx):      # very tall, pointed, wide at the base, cupped open to the front, turned a little outward
    rings = []; yaw = math.radians(32)*sx
    for f in np.linspace(0, 1, 8):
        w = .30*(1-f)**.85+.012; t = .045*(1-f)+.01; cup = .11*(1-f)**.7
        cx, cy, cz = sx*(.22+.24*f), .40+1.0*f, .0-.10*f; r = []
        for a in np.linspace(0, 2*math.pi, 15)[:-1]:
            u, v = math.cos(a), math.sin(a); dz = -cup*(1-u*u)+(t*.4*v if v > 0 else -t*(-v)-.35*cup*(1-u*u)*(-v))      # front hollowed, back rounded
            x, z = w*u, dz; r.append((cx+x*math.cos(yaw)+z*math.sin(yaw), cy, cz-x*math.sin(yaw)+z*math.cos(yaw)))
        rings.append(r)
    return obj('ear%d' % sx, loft(rings, True, True), (.035, .035, .05), .5, 2)

def blob(name, c, r, col, gloss=.8, rot=(0, 0, 0), level=2):      # a smooth egg: eyes, nose, beads
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.)
    for v in bm.verts: v.co = (v.co.x*r[0], v.co.y*r[1], v.co.z*r[2])
    o = obj(name, bm, col, gloss, 1); o['at'] = c; o['rot'] = rot; return o
def tube(name, pts, r, col, gloss=.9):      # a thin bar along points
    bm = bmesh.new(); rings = []
    P = np.array(pts, float)
    for i, p in enumerate(P):
        t = P[min(i+1, len(P)-1)]-P[max(i-1, 0)]; t /= np.linalg.norm(t); a = np.cross(t, [0, 1, 0.01]); a /= np.linalg.norm(a); b = np.cross(t, a)
        rings.append([tuple(p+r*(a*math.cos(k)+b*math.sin(k))) for k in np.linspace(0, 2*math.pi, 9)[:-1]])
    return obj(name, loft(rings), col, gloss, 1)
BLACK = (.035, .035, .05); GOLD = (.85, .62, .12); TEAL = (.05, .45, .45); EYE = (1., .78, .10)
def face():      # nose leather, eyes, the line of the mouth, the gold lines and jewel
    P = []
    nose = blob('nose', (0, .07, 1.445), (.155, .10, .065), (.01, .01, .012), .9); P.append(nose)
    for sx in (1, -1):
        P.append(blob('nostril', (sx*.068, .045, 1.505), (.035, .022, .02), (0, 0, 0), .2))
        P.append(blob('socket', (sx*.262, .31, .45), (.14, .062, .045), (0, 0, 0), .1, rot=(0, sx*45, sx*-18)))      # dark round the eye
        P.append(blob('eye', (sx*.278, .315, .46), (.11, .040, .035), EYE, 1., rot=(0, sx*40, sx*-20)))      # almond, slanted up toward the ears, glowing
        P.append(tube('mouth', [(sx*.30, -.28, .48), (sx*.24, -.25, .80), (sx*.17, -.22, 1.10), (sx*.10, -.19, 1.36)], .012, (0, 0, 0), .2))
        P.append(tube('kohl', [(sx*.33, .29, .47), (sx*.38, .33, .34), (sx*.43, .38, .16)], .018, GOLD))
        P.append(tube('kohlb', [(sx*.20, .26, .49), (sx*.33, .34, .45)], .014, GOLD))
    P.append(blob('jewel', (0, .52, .30), (.05, .03, .09), GOLD, .95)); P.append(blob('stone', (0, .55, .32), (.03, .02, .05), TEAL, 1.))
    for o in P:
        if 'at' in o.keys(): o.location = o['at']; o.rotation_euler = [math.radians(a) for a in o['rot']]
    return P

def nemes():      # striped headcloth: from behind the ears over the back of the head, falling beside the face to the shoulders, flaring out; gold and blue bands
    P = []; ys = np.linspace(.42, -1.55, 27)
    def rr(y):      # the cloth's shape at height y: a U open to the front round the back of the head and neck
        g = min(max((.42-y)/1.97, 0), 1); R = .44+.40*g**1.1; zc = -.16+.04*g; tmax = math.radians(118+30*g)      # opens wider in front as it falls: the neck shows between the lappets
        return [(R*math.sin(t), y, zc-R*math.cos(t)*.9) for t in np.linspace(-tmax, tmax, 19)]
    for i in range(len(ys)-1):
        y0, y1 = ys[i], ys[i+1]; ra, rb = rr(y0), rr(y1)
        bm = bmesh.new(); A = [bm.verts.new(p) for p in ra]; Bv = [bm.verts.new(p) for p in rb]; n = len(A)
        for k in range(n-1): bm.faces.new((A[k], A[k+1], Bv[k+1], Bv[k]))
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.03)
        P.append(obj('band', bm, GOLD if i % 2 == 0 else (.06, .10, .30), .85, 1))
    return P
def collar():      # broad collar: rings of gold and teal on the chest round the neck, with a pendant
    P = []
    for i in range(6):
        R0 = .52+.10*i; y = -1.30-.05*i; rings = []
        for t, dr in ((0, 0), (1, .09)):
            rings.append([((R0+dr)*math.cos(a), y-.04*t, -.10+(R0+dr)*.95*math.sin(a)) for a in np.linspace(0, 2*math.pi, 33)[:-1]])
        bm = loft(rings, False, False); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.04)
        P.append(obj('col', bm, (GOLD, TEAL, GOLD, (.06, .10, .30), GOLD, TEAL)[i], .85, 1))
    o = blob('pendant', (0, -1.62, .82), (.09, .14, .05), GOLD, .95); P.append(o)
    return P

def look():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    parts = [head(), neck(), ear(1), ear(-1)]+face()+nemes()+collar()
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_specular_highlight = True
    sh.background_type = 'VIEWPORT'; sh.background_color = (.24, .23, .28); sc.view_settings.view_transform = 'Standard'
    out = os.environ.get('OUT', '/tmp/anubis.png'); W = int(os.environ.get('W9', 1500))
    # three cameras side by side: copies of the parts turned (front, side, three-quarter)
    root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
    for o in parts: o.parent = root
    root.rotation_euler = (math.pi/2, 0, 0)
    for j, turn in enumerate((0, 90, 35)):
        r2 = bpy.data.objects.new('r%d' % j, None); sc.collection.objects.link(r2); r2.location = (j*3.2, 0, 0); r2.rotation_euler = (math.pi/2, 0, math.radians(turn))
        for o in parts: c = o.copy(); c.data = o.data; sc.collection.objects.link(c); c.parent = r2
    for o in parts: o.hide_render = True
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 9.8; c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; c.location = (3.2, -30, .05); c.rotation_euler = (math.pi/2, 0, 0)
    sc.render.resolution_x = W; sc.render.resolution_y = int(W*3.6/9.8); sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('LOOK', out)

if __name__ == '__main__' and 'look' in sys.argv: look()

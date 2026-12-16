# Real animal heads for the animal gods (owner, 2026-12-14: "give the animal gods real animal heads"). Skill: ~/.claude/skills/animal-head.
# The head of the one scan is reshaped, point for point, so every figure keeps the same points: the middle of the face is pulled out along a curved line
# into a snout, beak or trunk. Out: extra faces 'b_<animal>' in faces.bin (how far each point moves), which a god adds on top of its own face (pantheon.js BEASTS).
#   blender -b --python beasts.py -- look jackal,falcon   picture of the bare heads, front and side (env OUT)
#   blender -b --python beasts.py -- save                 writes them into faces.bin / faces.json
import sys, os, json, gzip, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); U = 6/32767
D = json.load(open(HERE+'/figures.json')); raw = gzip.decompress(open(HERE+'/figures.bin','rb').read())
get = lambda n: np.frombuffer(raw, D['arrays'][n]['type'], int(np.prod(D['arrays'][n]['shape'])), D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
HER = get('pos_her').astype(np.float64); P0 = HER[:, :3]*U; KIND = get('stat')[:, 0]; NP = len(P0)
EYES = np.array(D['people']['her']['eye']); MOUTH = np.array(D['people']['her']['mouth'])
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
# The lower face, cheek to cheek and from under the eyes to under the chin (an oval patch seen from the front), is rolled out into the snout ring by ring:
# its rim stays where it is, each ring further in lies further out along the snout and narrower, the middle (nose and lips) becomes the tip.
# Eyes are outside the patch and never move. An animal (head units; the face is about 1.5 wide):
#   cy, ax, ay: middle, half width and half height of the patch; L length; tx/ty half width and height of the tip; plate: share of the patch that is the tip's face;
#   bend/k: how the snout curls down (radians at the tip, k higher bends later); drop: how far the tip sinks; box: 2 round, 3 to 4 boxy;
#   brow: the forehead runs forward into the snout; flat/wide: crown pressed down, sides of the skull wider
BEASTS = {
 'jackal':   dict(bridge=1.1, taper=.9, cy=-.46, ax=.60, ay=.37, L=.85, tx=0.14, ty=0.13, plate=0.36, bend=.10, k=2., drop=.08, box=2.6, brow=.22, flat=.0, wide=-.04),      # owner, 2026-12-14: "scratch all this": try 1
 'falcon':   dict(jaw=.95, bridge=.9, taper=1.0, lip=.0, cy=-.40, ax=.42, ay=.32, L=.45, tx=.03, ty=.07, plate=.25, bend=1.6, k=2.2, drop=.05, box=2.2, brow=.12, flat=.0, wide=.04),
 'croc':     dict(jaw=1.25, bridge=0.45, taper=.35, lip=.04, cy=-.48, ax=.62, ay=.36, L=1.40, tx=.22, ty=0.06, plate=.35, bend=.0, k=1., drop=.10, box=4.0, brow=.14, flat=.12, wide=.02),
 'elephant': dict(bridge=1.0, taper=2.6, lip=.0, jaw=.9, cy=-.30, ax=0.27, ay=.26, L=1.7, tx=0.085, ty=0.085, plate=.30, bend=2.5, k=0.75, drop=.0, box=2., brow=.0, flat=-.12, wide=.10),
 'lion':     dict(bridge=1.2, taper=0.6, cy=-.46, ax=0.68, ay=.38, L=0.48, tx=0.36, ty=0.27, plate=0.45, bend=.10, k=1., drop=.04, box=2.9, brow=.08, flat=.02, wide=.08),
}
def shape(a):
    x, y, z = P0[:, 0].copy(), P0[:, 1].copy(), P0[:, 2].copy(); front = (z > .25)&(KIND != 2)&(KIND != 1)
    AT = lambda X: a['ay']*(1+a.get('bridge', 1.)*np.exp(-(X/.24)**2))      # the top edge rises between the eyes, so the snout runs up into the forehead
    u, w = x/a['ax'], (y-a['cy'])/np.where(y > a['cy'], AT(x), a['ay']*a.get('jaw', 1.45)); v = np.hypot(u, w); th = np.arctan2(w, u); go = front&(v < 1)
    G = go&(v > .05); A9 = np.c_[np.ones(G.sum()), x[G]**2, (y[G]-a['cy']), (y[G]-a['cy'])**2]; c9 = np.linalg.lstsq(A9, z[G], rcond=None)[0]      # the face as a smooth bowl
    zfit = lambda X, Y: c9[0]+c9[1]*X**2+c9[2]*(Y-a['cy'])+c9[3]*(Y-a['cy'])**2; relief = np.clip(z-zfit(x, y), -.15, .25)
    fl = a.get('flatlip', 0)      # owner, 2026-12-14: "pursed lips at tip": her lips are laid flat into the snout, leaving only the line of the mouth
    if fl: relief = relief*(1-fl*np.exp(-(((x)/.30)**2+((y-MOUTH[1])/.10)**2)))
    pl = a['plate']; h = np.where(v < pl, 1., ((1-v)/(1-pl))**.85)      # how far out along the snout: 1 at the tip
    T = np.linspace(0, 1, 80); ang = a['bend']*T**a['k']; cz = np.r_[0, np.cumsum(np.cos(ang[:-1]))]*a['L']/79; cyl = np.r_[0, np.cumsum(-np.sin(ang[:-1]))]*a['L']/79
    Cz, Cy, An = np.interp(h, T, cz), np.interp(h, T, cyl)-a['drop']*h**1.5, np.interp(h, T, ang)
    bx = a['ax']*np.cos(th); by = np.sin(th)*np.where(np.sin(th) < 0, a['ay']*a.get('jaw', 1.45), AT(bx)); n = a['box']
    sup = lambda c, s9: 1/((np.abs(c))**n+(np.abs(s9))**n)**(1/n); ring = sup(np.cos(th), np.sin(th))      # a boxy ring instead of the oval
    k = (1-h)**a.get('taper', 1.2); rx = np.where(v < pl, v/pl*a['tx'], a['tx']+(a['ax']*ring-a['tx'])*k); ry = np.where(v < pl, v/pl*a['ty'], a['ty']+(np.abs(by)*ring-a['ty'])*k)
    rx = np.where(v < pl, rx, rx*np.where(h < .02, 1., 1.)); ox, oy = np.cos(th)*rx, np.sin(th)*ry
    base = zfit(bx, by+a['cy'])      # where this ring leaves the face
    zb = base*(1-h)+zfit(0, a['cy'])*h; lip = -a.get('lip', .025)*np.exp(-((np.sin(th)+.30)/.07)**2)*sm(.08, .3, h)*(np.abs(np.cos(th)) > .2); relief = relief+lip; dome = np.where(v < pl, .05*(1-(v/pl)**2), 0)
    nx = ox*(1+relief*0); ny = a['cy']+Cy+oy*np.cos(An)-(relief+dome)*np.sin(An); nz = zb+Cz+oy*np.sin(An)+(relief+dome)*np.cos(An)
    out = np.c_[x, y, z]; t = sm(.80, 1., v)[:, None]; out[go] = (np.c_[nx, ny, nz]*(1-t)+np.c_[x, y, z]*t)[go]      # the rim melts into the face: no seam
    top = sm(.25, .95, y)*(KIND != 2); out[:, 1] -= a['flat']*top*(y-.25); out[:, 0] *= 1+a['wide']*sm(-.3, .3, y)*(z < .4)
    sm9 = a.get('seam', 0)      # owner, 2026-12-14: "pursed lips at tip": her lips pressed to a thin line under the nose, tucked back into the snout
    if sm9:
        g = sm9*np.exp(-((x/.30)**2+((y-MOUTH[1])/.09)**2+((z-MOUTH[2])/.20)**2))[:, None]; c = out[np.argmin(np.linalg.norm(P0-MOUTH, axis=1))]
        d = out-c; nn = np.array([0, -np.sin(a['bend']), np.cos(a['bend'])]); out = out-g*(np.outer(d[:, 1], [0, .7, 0])+.05*nn)
    pd = a.get('pad', 0)      # "tip too pointed": the nose made a big pad, wider than tall, filling the end of the snout
    if pd:
        NT = np.array([0, -.251, .896]); i9 = np.argmin(np.linalg.norm(P0-NT, axis=1)); c = out[i9]
        g = np.exp(-((x/.16)**2+((y-NT[1])/.12)**2+((z-NT[2])/.18)**2))*(KIND != 2); out = out+(g[:, None]*(out-c))*[pd*1.3, pd*.8, pd*.5]
    r9 = a.get('ridge', 0)      # heavy brows over the eyes, as in the owner's 3D render
    if r9:
        for sx in (-1, 1):
            g = np.exp(-(((x-sx*.27)/.17)**2+((y-.15)/.07)**2+((z-.45)/.25)**2))*(KIND != 2)*(z > .2); out[:, 2] += r9*g; out[:, 1] += .4*r9*g
    e9 = a.get('earsin', 0)      # her ears laid flat against the skull: the jackal's own ears stand on top
    if e9:
        for sx in (-1, 1):
            g = np.exp(-(((x-sx*.75)/.12)**2+((y+.06)/.2)**2+((z+.27)/.2)**2)); out[:, 0] -= sx*e9*g*np.maximum(sx*x-.62, 0)
    return out
# ---- Anatomy (round four, owner 2026-12-14: still a human head, snout stretched, no animal detail, wrong overall shape).
# The whole head is moved, not just the lower face: a warp carries her landmarks (eyes, nose, mouth, chin, ears, crown, back) to the animal's,
# the skin is then pressed onto a sculpted animal head (smooth solids measured to the animal's proportions) and relaxed over it.
# Her ears sink into the skull; eyes move whole into the animal's sockets, with their lids; teeth and tongue go along inside the mouth.
def _ell(p, c, r): c = np.asarray(c, float); r = np.asarray(r, float); q = (p-c)/r; return (np.linalg.norm(q, axis=1)-1)*r.min()
def _cone(p, a, b, ra, rb, sq=(1, 1, 1)):
    sq = np.asarray(sq, float); p = p/sq; a = np.asarray(a, float)/sq; b = np.asarray(b, float)/sq; ba = b-a; pa = p-a; t = np.clip(pa@ba/(ba@ba), 0, 1); return (np.linalg.norm(pa-t[:, None]*ba, axis=1)-(ra+(rb-ra)*t))*sq.min()
def _smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def _smax(a, b, k): return -_smin(-a, -b, k)
def _mir(L): return [(s9, d9) for s9, d9 in L]+[((-s9[0], s9[1], s9[2]), (-d9[0], d9[1], d9[2])) for s9, d9 in L if abs(s9[0]) > 1e-3]
HUMAN = dict(eye=(.261, 0, .456), nose=(0, -.25, .896), mouthc=(0, -.55, .766), corner=(.22, -.55, .66), chin=(0, -.82, .70), under=(0, -.945, .537), jaw=(.50, -.75, .15),
             brow=(0, .40, .66), bridge=(0, .05, .62), top=(0, .866, -.19), back=(0, .10, -1.01), ear=(.754, -.063, -.273), cheek=(.581, -.309, .008), temple=(.60, .30, .05), crown=(.45, .62, -.40), nape=(0, -.55, -.80))
def jackal_head(p):      # to SPEC.md in the skill's references/anubis: a Doberman-like jackal, straight top line, deep muzzle, big nose, heavy brows
    s = _ell(p, (0, .14, -.02), (.37, .34, .40))      # cranium: small, narrow, flat on top; the head is mostly muzzle
    s = _smin(s, _ell(p, (0, .12, .22), (.30, .25, .36)), .20)      # forehead down to the stop
    s = _smin(s, _cone(p, (0, -.08, .50), (0, -.07, 1.40), .30, .125, (1, .95, 1)), .16)      # muzzle: deep at the root, even taper, straight top
    s = _smin(s, _cone(p, (0, -.27, .52), (0, -.20, 1.24), .24, .08), .08)      # upper lips down the sides
    s = _smin(s, _cone(p, (0, -.46, .12), (0, -.31, 1.22), .26, .07, (1, .7, 1)), .06)      # lower jaw, slim, sloping up to the nose
    s = _smin(s, _ell(p, (0, -.03, 1.47), (.11, .07, .055)), .06)      # nose leather, wider than tall
    for x9 in (-1, 1):
        s = _smin(s, _ell(p, (x9*.21, .19, .47), (.15, .075, .13)), .07)      # heavy brow ridge
        s = _smin(s, _ell(p, (x9*.29, -.20, .24), (.14, .16, .28)), .12)      # cheek muscle
        s = _smin(s, _ell(p, (x9*.31, .02, -.04), (.09, .08, .26)), .10)      # cheekbone arch
        s = _smax(s, -_ell(p, (x9*.065, -.06, 1.565), (.038, .028, .03)), .012)      # nostrils
        s = _smax(s, -_cone(p, (x9*.24, -.34, .62), (x9*.02, -.29, 1.38), .016, .010), .02)      # the line of the mouth
        s = _smax(s, -_cone(p, (x9*.31, -.04, .40), (x9*.25, -.30, .62), .018, .010), .03)      # groove from the eye down to the mouth corner
        s = _smax(s, -_cone(p, (x9*.05, .15, .60), (x9*.07, .30, .52), .014, .008), .02)      # frown furrows between the brows
        for k9 in range(3):
            for j9 in range(4): s = _smax(s, -_ell(p, (x9*(.20-.025*j9), -.12-.035*k9, .95+.10*j9), (.012, .012, .012)), .006)      # whisker spots
    s = _smin(s, _ell(p, (0, -.40, -.20), (.42, .40, .42)), .25)      # back of the head straight into a thick neck
    for x9 in (-1, 1):      # almond eye openings, slanted up toward the ears, facing side-front
        c = np.array([x9*.262, .07, .515]); yaw = x9*math.radians(38); roll = x9*math.radians(-18); q9 = p-c
        q9 = np.c_[q9[:, 0]*math.cos(yaw)-q9[:, 2]*math.sin(yaw), q9[:, 1], q9[:, 0]*math.sin(yaw)+q9[:, 2]*math.cos(yaw)]
        q9 = np.c_[q9[:, 0]*math.cos(roll)-q9[:, 1]*math.sin(roll), q9[:, 0]*math.sin(roll)+q9[:, 1]*math.cos(roll), q9[:, 2]]
        s = _smax(s, -_ell(q9, (0, 0, 0), (.105, .038, .06)), .02)
    s = _smin(s, _ell(p, (0, -.62, -.05), (.40, .32, .45)), .20)      # throat, thick
    s = _smin(s, _ell(p, (0, -.98, -.08), (.45, .30, .52)), .20)      # into her neck
    return s
ANAT = {'jackal': (dict(eye=(.25, .07, .50), nose=(0, -.04, 1.58), mouthc=(0, -.24, 1.38), corner=(.24, -.36, .62), chin=(0, -.36, 1.20), under=(0, -.58, .80), jaw=(.34, -.58, .12),
                        brow=(0, .30, .42), bridge=(0, .14, .72), top=(0, .47, -.05), back=(0, .02, -.50), ear=(.34, .14, -.12), cheek=(.44, -.22, .06), temple=(.40, .27, -.05), crown=(.26, .42, -.30), nape=(0, -.40, -.60)), jackal_head)}
# Round six (owner, 2026-12-14: "from scratch using the human model"): the target is the Anubis model built from nothing to the owner's pictures
# (anubis_head.py); her head is warped and pressed onto its surface, so the god keeps the shared points.
_MODEL = {}
def model_head(name='anubis'):
    if name in _MODEL: return _MODEL[name]
    import bpy, bmesh
    from mathutils.bvhtree import BVHTree
    g = {'__name__': 'anubis_head', '__file__': HERE+'/anubis_head.py'}; exec(open(HERE+'/anubis_head.py').read(), g)
    parts = [g['head'](), g['neck']()]; dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new()
    for o in parts: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm.from_mesh(me)
    me = bpy.data.meshes.new('u'); bm.to_mesh(me); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .012      # one closed skin: head and neck as one
    dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); V = np.array([v.co[:] for v in ev.vertices]); F = [list(p.vertices) for p in ev.polygons]
    for o9 in parts+[o]: bpy.data.objects.remove(o9)
    T = BVHTree.FromPolygons(V.tolist(), F); h9 = .025; lo = V.min(0)-.3; n9 = np.ceil((V.max(0)+.3-lo)/h9).astype(int)+1      # signed distance on a grid, once
    G = np.empty(n9[0]*n9[1]*n9[2]); k = 0
    for gx in lo[0]+h9*np.arange(n9[0]):
        for gy in lo[1]+h9*np.arange(n9[1]):
            for gz in lo[2]+h9*np.arange(n9[2]):
                c, nn, _, d = T.find_nearest((gx, gy, gz)); G[k] = d if (gx-c[0])*nn[0]+(gy-c[1])*nn[1]+(gz-c[2])*nn[2] > 0 else -d; k += 1
    G = G.reshape(n9)
    def f(p):      # trilinear; outside the grid: far
        u = (np.asarray(p)-lo)/h9; i0 = np.clip(np.floor(u).astype(int), 0, n9-2); t = np.clip(u-i0, 0, 1); r = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): r = r+G[i0[:, 0]+dx, i0[:, 1]+dy, i0[:, 2]+dz]*np.where(dx, t[:, 0], 1-t[:, 0])*np.where(dy, t[:, 1], 1-t[:, 1])*np.where(dz, t[:, 2], 1-t[:, 2])
        return r
    _MODEL[name] = f; return f
def anubis_model(p):      # the model, with its nose leather, nostrils and the line of the mouth cut in
    s = _smin(model_head()(p), _ell(p, (0, .07, 1.445), (.155, .10, .065)), .04)
    for x9 in (-1, 1):
        s = _smax(s, -_ell(p, (x9*.068, .045, 1.505), (.035, .022, .02)), .01)
        s = _smax(s, -_cone(p, (x9*.30, -.28, .48), (x9*.24, -.25, .80), .016, .014), .015)
        s = _smax(s, -_cone(p, (x9*.24, -.25, .80), (x9*.10, -.19, 1.36), .014, .010), .015)
    return s
ANAT['anubis'] = (dict(eye=(.278, .315, .46), nose=(0, .07, 1.51), mouthc=(0, -.24, 1.42), corner=(.30, -.28, .48), chin=(0, -.30, 1.28), under=(0, -.40, .80), jaw=(.36, -.45, .16),
                       brow=(0, .47, .40), bridge=(0, .29, .75), top=(0, .52, .0), back=(0, .12, -.58), ear=(.40, .10, -.20), cheek=(.44, -.10, .16), temple=(.36, .35, .05), crown=(.22, .45, -.35), nape=(0, -.45, -.58)), anubis_model)
def _tps(src, dst, q):      # a smooth warp in space through the landmarks (r: the biharmonic kernel)
    n = len(src); K = np.linalg.norm(src[:, None]-src[None], axis=2); Pm = np.c_[np.ones(n), src]; A = np.zeros((n+4, n+4)); A[:n, :n] = K; A[:n, n:] = Pm; A[n:, :n] = Pm.T
    W = np.linalg.solve(A, np.r_[dst-src, np.zeros((4, 3))]); return q+np.linalg.norm(q[:, None]-src[None], axis=2)@W[:n]+np.c_[np.ones(len(q)), q]@W[n:]
_E9 = None
def _edges():
    global _E9, _DEG
    if _E9 is None:
        T = get('ids')[get('index')].reshape(-1, 3).astype(np.int64); E = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]; _E9 = np.unique(np.sort(E, 1), axis=0); _DEG = np.bincount(_E9.ravel(), minlength=NP)
    return _E9
def anatomy(b):
    to, f = ANAT[b]; x, y, z = P0.T
    src = np.array([s9 for s9, _ in _mir([(HUMAN[k], to[k]) for k in HUMAN])]); dst = np.array([d9 for _, d9 in _mir([(HUMAN[k], to[k]) for k in HUMAN])])
    neck = P0[(KIND == 0)&(np.abs(y+1.12) < .02)][::25]; neck = np.r_[neck, P0[(KIND == 1)][::60]]; src = np.r_[src, neck]; dst = np.r_[dst, neck]      # the neck and body stay
    hold = sm(-1.10, -.95, y); q = P0+(_tps(src, dst, P0)-P0)*hold[:, None]
    for e in EYES:      # each eye whole, with its lids, to where the warp takes its middle
        c = _tps(src, dst, e[None]); g9 = np.stack([(f(c+1e-3*np.eye(3)[k])-f(c-1e-3*np.eye(3)[k]))/2e-3 for k in range(3)], 1)[0]; g9 /= np.linalg.norm(g9)
        for _ in range(3): c = c-(f(c)[0]+(.015 if b == 'anubis' else .06))*g9      # its middle under the skin: the eye shows only through the almond opening
        k9 = .72; d = c[0]-e; sc = lambda X: e+d+(X-e)*k9      # smaller than hers, as an animal's eye is
        if b == 'anubis':      # an almond inlay lying in the skin, slanted up toward the ears, as in the pictures
            nn = g9; hz = np.cross([0, 1, 0], nn); hz /= np.linalg.norm(hz); hz = -hz if hz[0]*e[0] < 0 else hz; vt = np.cross(nn, hz); ang = math.radians(18); hz, vt = hz*math.cos(ang)+vt*math.sin(ang), vt*math.cos(ang)-hz*math.sin(ang)
            def sc(X, e=e, c=c[0], nn=nn, hz=hz, vt=vt):
                R = X-e; return c+np.outer(R@[1, 0, 0], hz)*1.0*np.sign(e[0])+np.outer(R@[0, 1, 0], vt)*.42+np.outer(R@[0, 0, 1], nn)*.30
        m = (np.linalg.norm(P0-e, axis=1) < .16)&(KIND == 2); q[m] = sc(P0[m])
        lid = np.linalg.norm(P0-e, axis=1); t = (1-sm(.12, .22, lid))*(KIND == 0); q = q*(1-t[:, None])+sc(P0)*t[:, None]      # lids go with the eye, then are pressed onto the almond opening
    eye = np.min([np.linalg.norm(P0-e, axis=1) for e in EYES], 0); w = (KIND == 0)*sm(-1.0, -.85, y)
    e9 = 1e-3
    def onto(q, n):
        for _ in range(n):
            d = f(q); g = np.stack([(f(q+e9*np.eye(3)[k])-f(q-e9*np.eye(3)[k]))/(2*e9) for k in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]; q = q-(d*w)[:, None]*g
        return q
    deep = sm(-.30, -.22, f(q)); mouthin = (KIND == 0)*(1-deep)*(np.linalg.norm(P0-MOUTH, axis=1) < .35)      # the inside of her lips stays inside the mouth
    w = w*(1-mouthin); q = onto(q, 6); E = _edges()
    for it in range(80):      # Taubin: in, out, so nothing creeps; pressed on again every other step
        S9 = np.zeros_like(q); np.add.at(S9, E[:, 0], q[E[:, 1]]); np.add.at(S9, E[:, 1], q[E[:, 0]]); avg = S9/np.maximum(_DEG, 1)[:, None]
        q = q+(avg-q)*((.5 if it % 2 == 0 else -.53)*w)[:, None]; q = onto(q, 2) if it % 2 else q
    earz = w*(1-sm(.18, .30, np.linalg.norm(np.abs(P0)*[1, 1, 1]-np.array(HUMAN['ear']), axis=1)))      # her ear, folded flat: smoothed out plainly, then pressed on
    earz = np.maximum(earz, w*(1-sm(.28, .40, np.linalg.norm(P0-MOUTH, axis=1))))      # her lips, bunched into the mouth line: the same
    for it in range(60):
        S9 = np.zeros_like(q); np.add.at(S9, E[:, 0], q[E[:, 1]]); np.add.at(S9, E[:, 1], q[E[:, 0]]); avg = S9/np.maximum(_DEG, 1)[:, None]; q = q+(avg-q)*(.7*earz)[:, None]; q = onto(q, 1)
    T9 = get('ids')[get('index')].reshape(-1, 3).astype(np.int64); a9, b9, c9 = q[T9[:, 0]], q[T9[:, 1]], q[T9[:, 2]]; fn = np.cross(b9-a9, c9-a9)      # skin folded onto itself (ear, lips): the layer facing inward goes under, or the two flicker
    g = np.stack([(f(q+1e-3*np.eye(3)[k])-f(q-1e-3*np.eye(3)[k]))/2e-3 for k in range(3)], 1); vn = np.zeros_like(q)
    for k in range(3): np.add.at(vn, T9[:, k], fn)
    back = ((vn*g).sum(1) < 0)&(w > .5); q[back] -= g[back]/np.maximum(np.linalg.norm(g[back], axis=1), 1e-6)[:, None]*.02
    inside = np.isin(KIND, (3, 4))|(mouthin > .5); r9 = q[inside]      # teeth and tongue: inside the mouth, never through the lips
    for _ in range(4):
        d = f(r9); g = np.stack([(f(r9+1e-3*np.eye(3)[k])-f(r9-1e-3*np.eye(3)[k]))/2e-3 for k in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]; r9 = r9-(np.maximum(d+.05, 0))[:, None]*g
    q[inside] = r9
    return q
def shapeb(b): return shape(BEASTS[b])      # owner, 2026-12-14: "start these": back to the try-1 roll-out for all five; the anatomy and model warps stay above, unused
def mouth(b):
    i = np.argmin(np.linalg.norm(P0-MOUTH, axis=1)); return (shapeb(b)[i]-P0[i]+MOUTH).tolist()
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['save']
if args[0] == 'save':
    J = json.load(open(HERE+'/faces.json')); FB = gzip.decompress(open(HERE+'/faces.bin','rb').read()); n0 = len(J['names']); N = J['points']
    dd = [FB[k*N*8:(k+1)*N*8] for k in range(n0)]; ll = [FB[n0*N*8+k*N*2:n0*N*8+(k+1)*N*2] for k in range(n0)]; keepn = [k for k, nm in enumerate(J['names']) if not nm.startswith('b_')]
    names = [J['names'][k] for k in keepn]; dd = [dd[k] for k in keepn]; ll = [ll[k] for k in keepn]; lit = get('lit_her')
    for b, a in BEASTS.items():
        d = np.zeros((4, N), np.int16); d[:3] = np.clip(np.round((shapeb(b)-P0)/U), -32767, 32767).astype(np.int16).T; dd.append(d.tobytes()); ll.append(np.ascontiguousarray(lit.T).tobytes()); names.append('b_'+b)
        J['people']['b_'+b] = dict(J['people'].get('her', D['people']['her']), mouth=mouth(b))
    J['names'] = names; open(HERE+'/faces.bin','wb').write(gzip.compress(b''.join(dd+ll), 7)); json.dump(J, open(HERE+'/faces.json','w')); print('BEASTS', [n for n in names if n.startswith('b_')])
else:
    import bpy
    show = args[1].split(',') if len(args) > 1 else list(BEASTS); TRI = []
    ids = get('ids'); idx = get('index'); TRI = ids[idx].reshape(-1, 3).astype(int)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.background_type = 'VIEWPORT'; sh.background_color = (.06, .055, .07)
    TRI = TRI[(P0[TRI][:, :, 1] > -.95).all(1)]
    for k, b in enumerate(show):
        b, _, vn = b.partition('@'); V = shapeb(b) if not vn else shape(dict(BEASTS[b], **json.loads(os.environ.get('VARS', '{}')).get(vn, {})))      # jackal@B: a variant (env VARS) to compare
        for j, turn in enumerate((0, 90, 30)):
            q = np.c_[V[:, 0], -V[:, 2], V[:, 1]]; c, s9 = math.cos(math.radians(turn)), math.sin(math.radians(turn)); q = np.c_[q[:, 0]*c-q[:, 1]*s9, q[:, 0]*s9+q[:, 1]*c, q[:, 2]] + [j*3.4, 0, -k*2.7]
            me = bpy.data.meshes.new(b); me.from_pydata(q.tolist(), [], TRI.tolist()); me.shade_smooth(); o = bpy.data.objects.new(b, me); sc.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(3.4*3, 2.7*len(show)); c = bpy.data.objects.new('c', cam); sc.collection.objects.link(c); sc.camera = c; c.location = (3.4, -40, -(len(show)-1)*1.35+.2); c.rotation_euler = (math.pi/2, 0, 0)
    W9 = int(os.environ.get('W9', 1200)); sc.render.resolution_x = W9; sc.render.resolution_y = int(W9*len(show)*2.7/(3.4*3)); sc.render.filepath = os.environ.get('OUT', '/tmp/beasts.png'); bpy.ops.render.render(write_still=True); print('LOOK', sc.render.filepath)

# Blender: real human sculpts (MakeHuman, CC0) for the entities. blender -b --python bust.py -- look|bake
import bpy, sys, os, gzip, math, numpy as np
from mathutils import Vector
import importlib
HS = None
for n in ('bl_ext.blender_org.mpfb.services.humanservice',):
    HS = importlib.import_module(n).HumanService
TD = os.path.expanduser('~/Library/Application Support/Blender/5.3/extensions/blender_org/mpfb/data/targets/')
def target(co, path, w):
    with gzip.open(TD+path+'.target.gz','rt') as f:
        for l in f:
            if l[0] in '#\n': continue
            i,x,y,z = l.split()[:4]; i = int(i)
            if i < len(co): co[i] += w*S*np.array([float(x),-float(z),float(y)])
S = .1
def person(name, macro, face):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    race = macro.pop('race',{'asian':.33,'caucasian':.33,'african':.34})
    m = {'gender':.5,'age':.5,'muscle':.5,'weight':.5,'proportions':.5,'height':.5,'cupsize':.5,'firmness':.5,'race':race}; m.update(macro)
    h = HS.create_human(macro_detail_dict=m, feet_on_ground=False, scale=S)
    dg = bpy.context.evaluated_depsgraph_get(); kb = h.data.shape_keys
    co = np.zeros(len(h.data.vertices)*3); h.data.vertices.foreach_get('co',co); co = co.reshape(-1,3)
    if kb:
        b = kb.key_blocks; base = np.zeros(co.size); b[0].data.foreach_get('co',base); out = base.copy()
        for k in b[1:]:
            a = np.zeros(co.size); k.data.foreach_get('co',a); out += k.value*(a-base)
        co = out.reshape(-1,3)
    for t,w in face.items():
        p = t.split('/'); both = [t]
        if p[-1].startswith('l-'): both.append('/'.join(p[:-1]+['r-'+p[-1][2:]]))
        if 'left' in p[-1]: both.append(t.replace('left','right'))
        for q in both: target(co,q,w)
    g = h.vertex_groups; names = {x.index:x.name for x in g}
    keep = {i for i,n in names.items() if n in ('body','helper-l-eye','helper-r-eye')}; eye = {i for i,n in names.items() if n in ('helper-l-eye','helper-r-eye')}
    tag = np.array([2 if any(x.group in eye for x in v.groups) else 1 if any(x.group in keep for x in v.groups) else 0 for v in h.data.vertices])
    faces = [tuple(p.vertices) for p in h.data.polygons]; res = []
    for k in (1,2):
        f = [p for p in faces if all(tag[i]==k for i in p)]; me = bpy.data.meshes.new(name+str(k)); me.from_pydata(co.tolist(),[],f); me.validate(); ob = bpy.data.objects.new(name+str(k),me); bpy.context.collection.objects.link(ob)
        for p in me.polygons: p.use_smooth = True
        mod = ob.modifiers.new('s','SUBSURF'); mod.levels = mod.render_levels = 2; res.append(ob)
    bpy.data.objects.remove(h); return res
U = 'expression/units/caucasian/'
def R(w=0.,b=0.,a=0.): return {'caucasian':w,'african':b,'asian':a}
SHORT = {'cheek':('cheek/l-cheek-bones-','decr','incr'),'hollow':('cheek/l-cheek-volume-','incr','decr'),'inner':('cheek/l-cheek-inner-','decr','incr'),'oval':('head/head-','square','oval'),'long':('head/head-scale-vert-','decr','incr'),'narrow':('head/head-scale-horiz-','incr','decr'),'lined':('head/head-age-','decr','incr'),'tri':('head/head-','round','invertedtriangular'),
 'hump':('nose/nose-hump-','decr','incr'),'greek':('nose/nose-greek-','decr','incr'),'nwide':('nose/nose-scale-horiz-','decr','incr'),'nlong':('nose/nose-scale-vert-','decr','incr'),'flare':('nose/nose-flaring-','decr','incr'),
 'lip':('mouth/mouth-lowerlip-volume-','decr','incr'),'ulip':('mouth/mouth-upperlip-volume-','decr','incr'),'bow':('mouth/mouth-cupidsbow-','decr','incr'),'corners':('mouth/mouth-angles-','down','up'),'chin':('chin/chin-prominent-','decr','incr'),'cwide':('chin/chin-width-','decr','incr'),'jaw':('chin/chin-bones-','decr','incr'),
 'brow':('eyebrows/eyebrows-trans-','up','down'),'browf':('eyebrows/eyebrows-trans-','backward','forward'),'bangle':('eyebrows/eyebrows-angle-','down','up'),'eyes':('eyes/l-eye-scale-','decr','incr'),'slant':('eyes/l-eye-corner2-','down','up'),'ears':('ears/l-ear-scale-','decr','incr'),'elf':('ears/l-ear-shape-','round','pointed')}
def mix(sex, age, race, lid=.36, **f):      # short names: cheek=.8 pushes the control one way, a minus the other
    m = {'gender':sex,'age':age,'weight':f.pop('weight',.38),'muscle':f.pop('muscle',.68 if sex>.5 else .52),'proportions':.8,'cupsize':.02,'firmness':.9,'race':race}
    t = {U+'eye-left-closure':lid,'neck/neck-scale-vert-incr':f.pop('neck',.25)}
    for k,v in f.items(): base,neg,pos = SHORT[k]; t[base+(pos if v>0 else neg)] = abs(v)
    return (m,t)
PEOPLE = {
 'her':    mix(.10,.50,R(.45,.2,.35),.30,cheek=.8,inner=-.5,oval=.5,nwide=-.4,lip=.6,ulip=.6,bow=.5,elf=.7,cwide=-.3,neck=.4),
 'zeus':   mix(.95,.80,R(1.),.26,greek=.6,cheek=.8,hollow=.6,brow=.7,browf=.4,lined=.4,nlong=.2,jaw=.4),
 'isis':   mix(.08,.50,R(.35,.6,.05),.28,cheek=1.,long=.3,narrow=.3,lip=.6,ulip=.5,slant=.5,neck=.8,hollow=.4),
 'shango': mix(.95,.52,R(0.,1.),.28,cheek=.9,jaw=.5,lip=-.5,brow=.3,chin=.3),
 'demon':  mix(.97,.66,R(.6,.3,.1),.10,cheek=1.,hollow=1.,browf=.25,brow=.8,bangle=1.,slant=.8,elf=1.,ears=.5,jaw=.9,chin=.9,tri=.4,nwide=.3,flare=1.,corners=-.4),
}
def grid(quads, pts, lo, n, vox, reach):      # distance to the sculpt on a regular grid
    import openvdb as vdb
    g = vdb.FloatGrid.createLevelSetFromPolygons(((pts-np.array(lo))/vox-.5).astype(np.float32), quads=quads.astype(np.uint32), halfWidth=reach/vox)
    a = np.zeros(n,np.float32); g.copyToArray(a,(0,0,0)); return np.clip(a*vox,-reach,reach)
HG = dict(lo=(0,-1.15,-.95), n=(60,176,148), vox=.0125, reach=.10); BG = dict(lo=(0,-3.2,-1.3), n=(54,134,74), vox=.0325, reach=.50)
def ready(name):
    m,f = PEOPLE[name]; a,b = person(name,dict(m),dict(f)); me = a.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',P); P = P.reshape(-1,3); Q = np.array([tuple(p.vertices) for p in me.polygons])
    E = np.array([v.co for v in b.data.vertices])[np.unique([i for p in b.data.polygons for i in p.vertices])]; E = E[E[:,0]>0]; return P,Q,(E.min(0)+E.max(0))/2,(E[:,2].max()-E[:,2].min())/2
def bake(out):
    import json; info = {}
    for name in PEOPLE:
        P,Q,c,r = ready(name); k = .95/(P[:,2].max()-c[2]); V = np.stack([P[:,0]*k,(P[:,2]-c[2])*k,-(P[:,1]-c[1])*k+.455],1)
        # the profile, from the nose down: the mouth is the deepest notch between the lips
        mid = V[(np.abs(V[:,0])<.03)&(V[:,2]>.2)]; ys = np.arange(-.12,-1.,-.008); zs = np.array([mid[np.abs(mid[:,1]-y)<.014][:,2].max(initial=-1) for y in ys]); n0 = int(np.argmax(zs[:45])); best,at = 0,n0
        for i in range(n0+9,len(ys)-6):
            dep = min(zs[i-8:i].max(),zs[i+1:i+9].max())-zs[i]
            if dep>best and ys[n0]-.24<ys[i]: best,at = dep,i
        # below the neck it is drawn in a little: a bust, the face the biggest thing in it
        y0 = -.95; t = np.clip((y0-V[:,1])/.5,0,1); t = t*t*(3-2*t); V2 = V.copy(); V2[:,0] *= 1-.24*t; V2[:,1] = np.where(V[:,1]<y0,y0+(V[:,1]-y0)*.80,V[:,1]); V2[:,2] = -.15+(V[:,2]+.15)*(1-.12*t)
        h = grid(Q,V,**HG); b = grid(Q,V2,**BG); raw = b''.join(np.round(g/R0*127).astype(np.int8).transpose(2,1,0).tobytes() for g,R0 in ((h,HG['reach']),(b,BG['reach']))); open(f'{out}/{name}.bin','wb').write(gzip.compress(raw,9))
        info[name] = dict(ball=[round(float(x),4) for x in (c[0]*k,0.,.455,r*k)],mouth=[round(float(ys[at]),4),round(float(zs[at]),4)],nose=round(float(ys[n0]),3))
        prof = [(round(float(b.shape[0] and (i+.5)*.0325-3.2),2), round(float(((b[:,i,:].min(1)<0).sum())*.0325),2)) for i in range(0,134,8)]; print('BAKED',name,info[name],'kB',os.path.getsize(f'{out}/{name}.bin')//1024,'inside',round(float((h<0).mean()),3),round(float((b<0).mean()),3),'WIDTHS',prof,flush=True)
    json.dump(info,open(f'{out}/people.json','w'))
def look(out):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light='MATCAP'; s.color_type='SINGLE'; s.single_color=(.8,.8,.8); s.show_cavity=True; s.cavity_type='BOTH'; sc.render.resolution_x=600; sc.render.resolution_y=760
    for n,(m,f) in PEOPLE.items():
        a,b = person(n,dict(m),f); P = np.array([v.co for v in a.data.vertices]); used = np.unique([i for p in a.data.polygons for i in p.vertices]); top = P[used,2].max(); E = np.array([v.co for v in b.data.vertices])[np.unique([i for p in b.data.polygons for i in p.vertices])]
        print('SIZE',n,'top',top,'bottom',P[used,2].min(),'eyes',E.min(0),E.max(0))
        cam = bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; H = top-E[:,2].mean(); z = E[:,2].mean()-H*.75
        for k,ang in (('front',0),('three',40)):
            r = H*13; an = math.radians(ang); cam.location = (r*math.sin(an),-r*math.cos(an),z+H*.4); cam.rotation_euler = (Vector((0,0,z))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath = f'{out}/{n}_{k}.png'; bpy.ops.render.render(write_still=True)
if 'look' in sys.argv: look(sys.argv[-1])
if 'bake' in sys.argv: bake(os.path.dirname(os.path.abspath(__file__)))

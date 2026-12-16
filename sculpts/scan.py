# From one real scanned head to many people. Run inside Blender: blender -b --python scan.py -- fit | look DIR | bake
# The scan (Ten24, scans/ten24-woman, private use) keeps every fold it has. What differs between people (sex, age, descent, single features) comes from
# MakeHuman as smooth movements of the skin, carried over to the scan point by point.
import bpy, sys, os, math, gzip, json, numpy as np
from mathutils import Vector, kdtree
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; keep = sys.argv; sys.argv = ['x']; sys.path.insert(0,HERE); import bust as M; sys.argv = keep
SCAN = os.path.abspath(HERE+'/../../../scans/ten24-woman'); CACHE = SCAN+'/fit.npz'; K = 8.8
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def obj(f):
    V,F,T,FT = [],[],[],[]
    for l in open(f'{SCAN}/{f}.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '): p = [q.split('/') for q in l.split()[1:]]; F.append([int(q[0])-1 for q in p]); FT.append([int(q[1])-1 for q in p])
    return np.array(V),F,np.array(T),FT
def normals(V,F):
    N = np.zeros_like(V); Q = np.array([f if len(f)==4 else f+[f[-1]] for f in F]); n = np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]); n[np.linalg.norm(n,axis=1)==0] += 1e-9
    for i in range(4): np.add.at(N,Q[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def tree(P):
    t = kdtree.KDTree(len(P))
    for i,p in enumerate(P): t.insert(p,i)
    t.balance(); return t
def scan():
    V,F,T,FT = obj('Head'); L = obj('Realtime Eyeball Left')[0]; R = obj('Realtime Eyeball Right')[0]
    up = 1 if np.ptp(V[:,1])>np.ptp(V[:,2]) else 2      # which way is up in the file
    to = (lambda P: P.copy()) if up==1 else (lambda P: np.stack([P[:,0],P[:,2],-P[:,1]],1)); V,L,R = to(V),to(L),to(R); s = .34/np.ptp(V[:,1])
    cl,cr = (L.min(0)+L.max(0))/2,(R.min(0)+R.max(0))/2; mid = (cl+cr)/2; r = np.ptp(L[:,1])/2; f = lambda P: (P-mid)*s*K+np.array([0,0,.455]); return f(V),F,T,FT,f(np.stack([cl,cr])),r*s*K
def mh(cfg):      # a MakeHuman person in the same space: the midpoint between its eyes at height 0
    clear(); m,f = cfg; h = M.person('t',dict(m),dict(f)); a,b = h; V = np.array([v.co for v in a.data.vertices]); F = [list(p.vertices) for p in a.data.polygons]; e = np.unique([i for p in b.data.polygons for i in p.vertices]); E = np.array([b.data.vertices[i].co for i in e]); E = E[E[:,0]>0]; c = (E.min(0)+E.max(0))/2; return np.stack([V[:,0],V[:,2]-c[2],-(V[:,1]-c[1])],1),F,np.array([c[0],(E[:,2].max()-E[:,2].min())/2])
R = M.R; U = M.U
def mix(sex, age, race, lid=0., k=1., **f):
    c = M.mix(sex,age,race,0.,**f); return c,lid,k
BASE = M.mix(.08,.48,R(.75,.10,.15),0.)
PEOPLE = {      # who, how far the lids are lowered, how strongly the difference is applied
 'her':    (None,.50,0.),
 'zeus':   mix(.98,.78,R(1.),.22,1.05,cheek=.5,hollow=.5,brow=.12,browf=.10,lined=.5,nlong=.2,jaw=.5,chin=.15,hump=.3),
 'isis':   mix(.08,.48,R(.1,.85,.05),.36,1.3,cheek=.8,narrow=.3,lip=.3,slant=.5,neck=.5,hollow=.3),
 'shango': mix(.97,.52,R(0.,1.),.25,1.05,cheek=.6,jaw=.5,brow=.1,lip=-.3),
 'demon':  mix(1.,.70,R(.7,.2,.1),.14,1.15,cheek=1.,hollow=1.,browf=.15,brow=.35,bangle=1.,slant=.8,jaw=.8,chin=.3,nwide=.2,flare=.8,corners=-.4),
}
def marks(V):      # nose tip, mouth, chin, crown, back of the head, ears: the same places on two heads
    mid = V[np.abs(V[:,0])<.035]; f = mid[mid[:,2]>.15]; prof = lambda y: f[np.abs(f[:,1]-y)<.018][:,2].max(initial=-1); ys = np.arange(-.15,-1.15,-.008); z = np.array([prof(y) for y in ys]); n = int(np.argmax(z[:50])); best,at = 0,n
    for i in range(n+10,len(ys)-9):
        d = min(z[i-8:i].max(),z[i+1:i+9].max())-z[i]
        if d>best and ys[n]-.34<ys[i]: best,at = d,i
    c = at+14+int(np.argmax(z[at+14:at+50])); H = V[V[:,1]>-.4]; ear = V[(V[:,1]>-.6)&(V[:,1]<.4)&(V[:,0]>0)]; e = ear[ear[:,0]>ear[:,0].max()-.03].mean(0); side = H[(np.abs(H[:,1]-.35)<.05)]; w = side[np.argmax(side[:,0])]
    P = [[0,ys[n],z[n]],[0,ys[at],z[at]],[0,ys[c],z[c]],H[np.argmax(H[:,1])]*[0,1,1],H[np.argmin(H[:,2])]*[0,1,1],e,e*[-1,1,1],w,w*[-1,1,1],[0,.42,prof(.42)],[0,.05,prof(.05)]]; return np.array(P,float)
def rbf(A,B,X):
    d = np.linalg.norm(A[:,None]-A[None],axis=2); n = len(A); P = np.c_[np.ones(n),A]; G = np.block([[d+1e-4*np.eye(n),P],[P.T,np.zeros((4,4))]]); w = np.linalg.solve(G+1e-9*np.eye(n+4),np.r_[B-A,np.zeros((4,3))]); return X+np.linalg.norm(X[:,None]-A[None],axis=2)@w[:n]+np.c_[np.ones(len(X)),X]@w[n:]
def fit():
    S,F,T,FT,eyes,r = scan(); B,BF,(ex,er) = mh(BASE); k = eyes[0][0]/ex if eyes[0][0]>0 else -eyes[0][0]/ex; k = (k+K)/2; B *= k; B[:,2] += .455
    a,b = marks(B),marks(S); a = np.r_[a,[[ex*k,0,.455],[-ex*k,0,.455]]]; b = np.r_[b,eyes]; print('MARKS template',a[:5].round(2).tolist(),'scan',b[:5].round(2).tolist(),'k',round(k,2),'eye',eyes.round(3).tolist(),'r',round(r,3)); used = np.unique([i for f in BF for i in f]); D = rbf(a,b,B[used]); D[B[used][:,1]<-2.] = D[B[used][:,1]<-2.]
    low = B[used][:,1]<-1.4; sh = (D-B[used])[(~low)&(B[used][:,1]<-1.2)].mean(0); t = np.clip((-1.2-B[used][:,1])/.5,0,1)[:,None]; D = D*(1-t)+(B[used]+sh)*t
    rm = np.full(len(B),-1); rm[used] = np.arange(len(used)); Bf = [[int(rm[i]) for i in f] for f in BF]; Sn = normals(S,F); st = tree(S)
    for it in range(36):
        n = normals(D,Bf); sig = .34*(.12/.34)**(it/35); reach = .30*(.10/.30)**(it/35); idx = np.where(D[:,1]>-1.45)[0]; src,dst = [],[]
        for i in idx:
            for co,j,dist in st.find_n(D[i],6):
                if dist<reach and n[i]@Sn[j]>.45: g = Sn[j]*((S[j]-D[i])@Sn[j])*.8+(S[j]-D[i])*.2; src.append(i); dst.append(g); break
        src = np.array(src); dst = np.array(dst); tt = tree(D[src]); new = np.zeros_like(D)
        for i in range(len(D)):
            q = tt.find_n(D[i],14); dd = np.array([x[2] for x in q]); w = np.exp(-(dd/sig)**2)+1e-6; new[i] = (w[:,None]*dst[[x[1] for x in q]]).sum(0)/w.sum()
        far = np.clip((D[:,1]+2.3)/.8,.0,1.)[:,None]; D += .6*new*far
    tt = tree(S); err = np.array([tt.find(p)[2] for p in D[D[:,1]>-1.2]]); print('FIT mean',err.mean().round(4),'p95',np.percentile(err,95).round(4))
    # every point of the scan hangs on the nearest points of the fitted person
    n = normals(D,Bf); dt = tree(D); I = np.zeros((len(S),8),int); W = np.zeros((len(S),8))
    for i,p in enumerate(S):
        q = [(x[1],x[2]) for x in dt.find_n(p,24) if n[x[1]]@Sn[i]>.2][:8] or [(x[1],x[2]) for x in dt.find_n(p,8)]; q += [q[-1]]*(8-len(q)); d = np.array([x[1] for x in q]); w = 1/(d**2+.0012); I[i] = [x[0] for x in q]; W[i] = w/w.sum()
    img = bpy.data.images.load(f'{SCAN}/Face_Displacement.tif'); w,h = img.size; px = np.empty(w*h*4,np.float32); img.pixels.foreach_get(px); px = px.reshape(h,w,4)[:,:,0].copy(); px = px.reshape(h//2,2,w//2,2).mean((1,3)); print('DISPLACEMENT',px.min(),np.median(px),px.max()); np.savez(CACHE,D=D,used=used,I=I,W=W,k=k,px=px.astype(np.float16))
def make(name):      # vertices of the scan, of the body under it, and the eyes, for one person
    z = np.load(CACHE); S,F,T,FT,eyes,r = scan(); D,used,k = z['D'],z['used'],float(z['k']); cfg,lid,amt = PEOPLE[name]; B0,BF,e0 = mh(BASE); dl = np.zeros_like(D); sc = 1.
    if cfg:
        B1,_,e1 = mh(cfg); dl = (B1-B0)[used]*k*amt; e = np.array([(e1[0]-e0[0])*k*amt,0,0]); eyes = eyes+np.array([e*np.sign(eyes[0][0]),e*np.sign(eyes[1][0])]); sc = 1+(e1[1]/e0[1]-1)*amt
        ring = dl[(D[:,1]<-1.45)&(D[:,1]>-1.75)&(np.abs(D[:,0])<.7)].mean(0)*[0,1,1]; t = np.clip((-.70-D[:,1])/.75,0,1); dl = dl-ring*(t*t*(3-2*t))[:,None]      # men and women hold their shoulders at other heights: that difference is spread along the neck, then left out
        q = tree(D); sm = np.zeros_like(dl); wide = np.where(D[:,1]<-.75,.16,.050)
        for i,p in enumerate(D): g = [x for x in q.find_n(p,40 if D[i,1]<-.75 else 16)]; w = np.exp(-(np.array([x[2] for x in g])/wide[i])**2); sm[i] = (w[:,None]*dl[[x[1] for x in g]]).sum(0)/w.sum()
        dl = sm
    V = S+(z['W'][:,:,None]*dl[z['I']]).sum(1); body = D+dl
    # the skin round each eye moves as one with its ball, so the lids keep fitting; then the upper lid slides down over the ball
    S0 = scan()[4]
    for s in (0,1):
        d = np.linalg.norm(S-S0[s],axis=1)/r; w = np.clip((1.75-d)/.65,0,1); w = (w*w*(3-2*w))[:,None]; V = V*(1-w)+(eyes[s]+(S-S0[s])*sc)*w
        q = (V-eyes[s])/(r*sc); rad = np.linalg.norm(q,axis=1); el = np.arctan2(q[:,1],q[:,2]); side = np.clip(1-(np.abs(q[:,0])/1.05)**2,0,1); up = np.clip((el+.05)/.18,0,1)*np.clip((1.5-el)/1.0,0,1); on = (q[:,2]>-.2)*np.clip((1.55-rad)/.35,0,1); a = -lid*.62*side*up*on; c,sn = np.cos(a),np.sin(a); y,zz = q[:,1].copy(),q[:,2].copy(); q[:,1] = c*y+sn*zz; q[:,2] = -sn*y+c*zz; V = np.where((on*up*side>0)[:,None],eyes[s]+q*r*sc,V)
    rm = np.full(int(used.max())+1,-1); rm[used] = np.arange(len(used)); return V,F,T,FT,body,[[int(rm[i]) for i in f] for f in BF],eyes,r*sc,z['px']
def mesh(name,V,F,T=None,FT=None,px=None,levels=3,amount=0.):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); o = bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if T is not None: u = me.uv_layers.new(name='u'); u.data.foreach_set('uv',T[[j for f in FT for j in f]].astype(np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    s = o.modifiers.new('s','SUBSURF'); s.levels = s.render_levels = levels
    if amount:      # the folds and lines of the real skin
        h = px.shape[0]; im = bpy.data.images.get('disp') or bpy.data.images.new('disp',h,h,float_buffer=True,is_data=True); q = np.ones((h,h,4),np.float32); q[:,:,:3] = (px.astype(np.float32)-np.median(px))[:,:,None]+.5; im.pixels.foreach_set(q.ravel()); im.update(); tx = bpy.data.textures.new('d','IMAGE'); tx.image = im; tx.use_clamp = False; m = o.modifiers.new('d','DISPLACE'); m.texture = tx; m.texture_coords = 'UV'; m.uv_layer = 'u'; m.mid_level = .5; m.strength = amount
    return o
def look(out):
    sc = bpy.context.scene
    for n in PEOPLE:
        V,F,T,FT,body,BF,eyes,r,px = make(n); clear(); flip = lambda P: np.stack([P[:,0],-P[:,2],P[:,1]],1); o = mesh(n,flip(V),F,T,FT,px,4,DISP[n]); bb = flip(body); hide = mesh(n+'b',bb,[f for f in BF if bb[f][:,2].max()<-1.30],levels=1)
        for e in eyes: bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=flip(e[None])[0],segments=64,ring_count=32); bpy.ops.object.shade_smooth()
        sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='MATCAP'; sh.color_type='SINGLE'; sh.show_cavity=True; sh.cavity_type='BOTH'; sc.render.resolution_x=600; sc.render.resolution_y=720; cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; c=Vector((0,0,-.45))
        for q,a in (('a',0),('b',42)): t=math.radians(a); cam.location=(10*math.sin(t),-10*math.cos(t),-.3); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}/{n}_{q}.png'; bpy.ops.render.render(write_still=True)
DISP = {'her':.016,'isis':.016,'zeus':.040,'shango':.026,'demon':.040}
HG = dict(lo=(0,-1.25,-.80), n=(60,176,148), vox=.0125, reach=.10); BG = dict(lo=(0,-3.2,-1.3), n=(54,134,74), vox=.0325, reach=.50); MW,MH = 512,1024
def closed(P,Q):      # the scan is an open shell: the neck runs on downwards, the eye holes and nostrils get a bottom
    from collections import Counter
    E = np.concatenate([np.sort(Q[:,[i,(i+1)%4]],1) for i in range(4)]); E = E[E[:,0]!=E[:,1]]; key,cnt = np.unique(E,axis=0,return_counts=True); bd = {tuple(e) for e in key[cnt==1]}; nx = {}
    for q in Q[np.isin(Q,np.unique(np.array(list(bd)))).any(1)] if bd else []:
        for i in range(4):
            a,b = int(q[i]),int(q[(i+1)%4])
            if tuple(sorted((a,b))) in bd: nx[b] = a
    P = list(map(tuple,P)); new = []; seen = set()
    for st in list(nx):
        if st in seen: continue
        loop = [st]; seen.add(st); c = nx[st]
        while c!=st and c not in seen and c in nx: loop.append(c); seen.add(c); c = nx[c]
        L = np.array([P[i] for i in loop]); low = L[:,1].mean()<-1.2; print('   loop',len(loop),L.mean(0).round(2).tolist())
        if low: base = len(P); P += [(x*.9,-2.9,z*.9-.03) for x,y,z in L]; ring = list(range(base,base+len(loop))); new += [[loop[i],loop[(i+1)%len(loop)],ring[(i+1)%len(loop)],ring[i]] for i in range(len(loop))]; mid = (0,-2.95,float(L[:,2].mean()))
        else: ring = loop; mid = tuple(L.mean(0)-np.array([0,0,.10]))
        P.append(mid); new += [[ring[i],ring[(i+1)%len(ring)],len(P)-1,len(P)-1] for i in range(len(ring))]
    return np.array(P),np.concatenate([Q,np.array(new,int)]) if new else Q
def grid(P,Q,g):
    import openvdb as vdb
    t = Q[:,2]==Q[:,3]; f = vdb.FloatGrid.createLevelSetFromPolygons(((P-np.array(g['lo']))/g['vox']-.5).astype(np.float32),triangles=Q[t][:,:3].astype(np.uint32),quads=Q[~t].astype(np.uint32),halfWidth=g['reach']/g['vox']); a = np.zeros(g['n'],np.float32); f.copyToArray(a,(0,0,0)); return np.clip(a*g['vox'],-g['reach'],g['reach'])
def follow(V):      # where the scan's own nose tip and mouth have gone
    S = scan()[0]; m = marks(S); out = []
    for p in m[:2]: d = np.linalg.norm(S-p,axis=1); i = np.argsort(d)[:6]; out.append(p+(V[i]-S[i]).mean(0))
    return out
def remark():
    info = json.load(open(HERE+'/people.json'))
    for n in PEOPLE: m = follow(make(n)[0]); info[n]['mouth'] = [round(float(m[1][1]),4),round(float(m[1][2]),4)]; info[n]['nose'] = round(float(m[0][1]),3); print('MARK',n,info[n])
    json.dump(info,open(HERE+'/people.json','w'))
def bake():
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as Vec
    info = {}
    for n in PEOPLE:
        V,F,T,FT,body,BF,eyes,rad,px = make(n); clear(); o = mesh(n,V,F,T,FT,px,3,DISP[n]); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',P); P = P.reshape(-1,3); Q = np.empty(len(me.polygons)*4,np.int32); me.loops.foreach_get('vertex_index',Q); Q = Q.reshape(-1,4)
        bo = mesh(n+'b',body,BF,levels=2); bm = bo.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); B = np.zeros(len(bm.vertices)*3); bm.vertices.foreach_get('co',B); B = B.reshape(-1,3); BQ = np.empty(len(bm.polygons)*4,np.int32); bm.loops.foreach_get('vertex_index',BQ); BQ = BQ.reshape(-1,4)
        C,CQ = closed(P,Q); y0 = -1.15
        def bust(V): t = np.clip((y0-V[:,1])/.5,0,1); t = t*t*(3-2*t); W = V.copy(); W[:,0] *= 1-.22*t; W[:,1] = np.where(V[:,1]<y0,y0+(V[:,1]-y0)*.82,V[:,1]); W[:,2] = -.15+(V[:,2]+.15)*(1-.12*t); return W
        h = grid(C,CQ,HG); b1 = grid(bust(C),CQ,BG); b2 = grid(bust(B),BQ,BG); ys = BG['lo'][1]+(np.arange(BG['n'][1])+.5)*BG['vox']; w = np.clip((-1.12-ys)/.34,0,1); w = (w*w*(3-2*w))[None,:,None]
        gx,gz = [BG['lo'][i]+(np.arange(BG['n'][i])+.5)*BG['vox'] for i in (0,2)]; out = np.clip((np.hypot(gx[:,None],gz[None]+.38)-.58)/.22,0,1)[:,None,:]*np.clip((-.86-ys)/.16,0,1)[None,:,None]; w = np.maximum(w,out*out*(3-2*out))      # the cut edge of the scan's collar never shows
        b = b1*(1-w)+b2*w
        # the skin's own relief, as the difference between the true slope and the slope the grid can hold, unrolled round the head
        tr = BVHTree.FromPolygons(P.tolist(),Q.tolist()); g = np.stack(np.gradient(h),-1); D = np.full((MH,MW,3),128,np.uint8); lo = np.array(HG['lo']); hit = 0
        for j in range(MH):
            y = -1.25+(j+.5)/MH*2.2
            for i in range(MW):
                a = (i+.5)/MW*math.pi; d = Vec((-math.sin(a),0,-math.cos(a))); c = tr.ray_cast(Vec((0,y,-.15))-d*2.2,d,2.2)
                if c[0] is None: continue
                q = (np.array(c[0])-lo)/HG['vox']-.5; k = np.floor(q).astype(int)
                if (k<1).any() or (k>np.array(HG['n'])-3).any(): continue
                f = q-k; G = np.zeros(3)
                for e in range(8): z = ((e>>2)&1,(e>>1)&1,e&1); G += g[k[0]+z[0],k[1]+z[1],k[2]+z[2]]*np.prod([f[u] if z[u] else 1-f[u] for u in range(3)])
                L = np.linalg.norm(G); N = np.array(c[1]); N = N if N@np.array(d)<0 else -N
                if L<1e-6 or (G/L)@N<.55: continue
                D[j,i] = np.clip(np.round((N-G/L)*127+128),0,255); hit += 1
        raw = b''.join(np.round(x/R0*127).astype(np.int8).transpose(2,1,0).tobytes() for x,R0 in ((h,HG['reach']),(b,BG['reach'])))+D.tobytes(); open(f'{HERE}/{n}.bin','wb').write(gzip.compress(raw,9))
        m = follow(V); e = np.abs(eyes).mean(0); s0 = np.sign(eyes[:,0]); info[n] = dict(ball=[round(float(x),4) for x in (e[0],eyes[:,1].mean(),eyes[:,2].mean(),rad*.985)],mouth=[round(float(m[1][1]),4),round(float(m[1][2]),4)],nose=round(float(m[0][1]),3))
        print('BAKED',n,info[n],'kB',os.path.getsize(f'{HERE}/{n}.bin')//1024,'inside',round(float((h<0).mean()),3),round(float((b<0).mean()),3),'relief',round(hit/MW/MH,2),flush=True)
    json.dump(info,open(HERE+'/people.json','w'))
if ARGS[:1]==['bake']: bake()
if ARGS[:1]==['marks']: remark()
if ARGS[:1]==['fit']: fit()
if ARGS[:1]==['look']: look(ARGS[1])

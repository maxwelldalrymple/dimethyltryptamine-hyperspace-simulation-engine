# The heads of the face rooms: true solids. Scanned human heads (figures.bin) at their real proportions, turned as the heads in the picture are turned and set at the size and place
# from which, seen from the middle of the room, they cover the picture's own heads. Their shape never depends on where you stand. The giant's jaw hangs on its hinge, with teeth, tongue and a throat
# that runs through to the next room; crown, coils and jaw piece are built of tubes, rings, balls and an openwork band that goes all the way round.
# Skin: an atlas of each head laid out round it (skin.webp). Where the picture shows the skin it is the picture; everywhere else (sides, crown of the skull, back, behind ornaments) it is grown from the picture's own pattern.
# Every head is given in its own frame (x right, y up, z out of its face), in true hyperbolic lengths, with its anchor and its turn: pieces.json.
import numpy as np, json, gzip, os, sys, bpy, bmesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import carve
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read()); get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
ids, kind = get('ids'), get('stat')[:,0]; TRI = ids[get('index')[:D['near']]].reshape(-1,3).astype(int)
ss = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1)); unit = lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def normals(P,T): n = np.zeros_like(P); f = np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(n,T[:,k],f) for k in range(3)]; return unit(n)
def mesh(P,T): me = bpy.data.meshes.new('m'); me.from_pydata(P.tolist(),[],T.tolist()); return me
def change(P,T,kindof,**kw):      # through one of Blender's modifiers
    o = bpy.data.objects.new('o',mesh(P,T)); bpy.context.collection.objects.link(o); m = o.modifiers.new('x',kindof); [setattr(m,a,b) for a,b in kw.items()]; tri = o.modifiers.new('t','TRIANGULATE'); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg).to_mesh(); V = np.array([v.co[:] for v in e.vertices]); F = np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o); return V,F
def person(n,low,detail,lean=0.):      # the head alone, cut across the neck and closed there
    P = get('pos_'+n)[:,:3]/32767*6.; ok = kind<3; T = TRI[(ok[TRI]).all(1)&(P[TRI][:,:,1]>low-.25-lean).any(1)]; used = np.unique(T); m = -np.ones(len(P),int); m[used] = np.arange(len(used)); P,T = P[used],m[T]
    bm = bmesh.new(); bm.from_mesh(mesh(P,T)); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,low,0),plane_no=(0,1,lean),clear_inner=True); edges = [e for e in bm.edges if e.is_boundary and all(v.co.y+lean*v.co.z<low+.01 for v in e.verts)]
    if edges: bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return change(P,T,'SUBSURF',levels=1,render_levels=1) if detail>1 else change(P,T,'DECIMATE',ratio=detail) if detail<1 else (P,T)
ry = lambda a: np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); rx = lambda a: np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
# --- small parts
def tube(path,r,n=10,fine=3,cap=True,ribs=0,flat=1.):
    path = np.array(path,float); r = np.broadcast_to(np.asarray(r,float),len(path)); t = np.linspace(0,len(path)-1,(len(path)-1)*fine+1); i = np.clip(t.astype(int),0,len(path)-2); f = (t-i)[:,None]; p = np.r_[2*path[:1]-path[1:2],path,2*path[-1:]-path[-2:-1]]; a,b,c,d = p[i],p[i+1],p[i+2],p[i+3]; C = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3); rr = np.interp(t,np.arange(len(path)),r)
    if ribs: L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; rr = rr*(1+.13*np.cos(L/ribs*2*np.pi))
    if cap: rr = rr.copy(); rr[0] *= .25; rr[-1] *= .25
    tan = unit(np.gradient(C,axis=0)); up = np.array([0,0,1.]); u = unit(np.cross(tan,up)+1e-6); u = unit(u); v = np.cross(tan,u); th = np.arange(n)/n*2*np.pi; P = (C[:,None]+rr[:,None,None]*(np.cos(th)[None,:,None]*u[:,None]+flat*np.sin(th)[None,:,None]*v[:,None])).reshape(-1,3); T = []
    for k in range(len(C)-1):
        for j in range(n): q,w = k*n+j,k*n+(j+1)%n; T += [[q,w,w+n],[q,w+n,q+n]]
    for e,s in ((0,1),(len(C)-1,-1)): P = np.r_[P,C[e:e+1]]; T += [[len(P)-1,e*n+(j if s<0 else (j+1)%n),e*n+((j+1)%n if s<0 else j)] for j in range(n)]
    return out_(P,np.array(T))
def out_(P,T):      # every skin looks outward
    P = P.astype(float); v = (P[T[:,0]]*np.cross(P[T[:,1]],P[T[:,2]])).sum(); return (P,T) if v>0 else (P,T[:,::-1])
def ball(c,r,flat=1.,n=14):
    th,ph = np.meshgrid(np.linspace(.03,np.pi-.03,n//2+2),np.arange(n)/n*2*np.pi,indexing='ij'); P = np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)*flat],-1).reshape(-1,3)*r; T = [[0,j,j+1] for j in range(1,n-1)]+[[a*n+j,(a+1)*n+j,(a+1)*n+(j+1)%n] for a in range(n//2+1) for j in range(n)]+[[a*n+j,(a+1)*n+(j+1)%n,a*n+(j+1)%n] for a in range(n//2+1) for j in range(n)]; P,T = out_(P,np.array(T)); return P+np.array(c),T
def ring(c,R,r,lean=(0,0),n=34,m=9): a = np.linspace(0,2*np.pi,n,endpoint=False); b = np.arange(m)/m*2*np.pi; P = np.stack([np.outer(np.cos(a),R+r*np.cos(b)),np.outer(np.sin(a),R+r*np.cos(b)),np.outer(np.ones(n),r*np.sin(b))],-1).reshape(-1,3); P[:,2] += P[:,0]*lean[0]+P[:,1]*lean[1]; T = np.array([t for i in range(n) for j in range(m) for t in ([i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m],[i*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m])]); P,T = out_(P,T); return P+np.array(c),T
def turned(c,prof,n=20): return tube([(c[0],y,c[2]) for y,r in prof],[r for y,r in prof],n=n,fine=3)
# --- what the picture draws, built: each traced line becomes a cord lying half sunk in the skin. It has one colour across, the light does the rest
def runs(P,r,hit,split):      # hit(x,y) -> (place, way out, anything) or None; a cord stops where the ground drops away
    P = np.array(P,float)
    for _ in range(2): P[1:-1] = P[:-2]*.25+P[1:-1]*.5+P[2:]*.25
    out,cur = [],[]
    for p in P:
        h = hit(p[0],p[1])
        if h is None or (cur and np.linalg.norm(h[0]-cur[-1][1][0])>split(h)): out.append(cur); cur = []
        if h is not None: cur.append((p,h))
    return [c for c in out+[cur] if len(c)>3]
def cord(c,r,n):      # -> part, the picture's place at the middle of each ring of it
    c = c if len(c)<9 else c[:1]+c[1:-1:2]+c[-1:]; p = np.array([h[0]+h[1]*(r*.22) for _,h in c]); m = len(c); taper = np.r_[.45,.8,np.ones(m-4),.8,.45] if m>4 else np.full(m,.8); part = tube(p,r*taper,n=n,fine=1); q = np.array([a for a,_ in c]); return part,np.r_[np.repeat(q,n,0),q[:1],q[-1:]]
flip = lambda part: (part[0]*np.array([-1,1,1]),part[1][:,::-1])
# --- the room: a place in Klein's picture of space, a thing's own frame carried out along the straight line to its anchor
SPAN,WALL,E0 = .86,.64,np.array([0,0,.30])      # E0: from here the picture is seen as it was painted
def add(k,A): a = np.linalg.norm(A); n = A/a; par = (k@n)[:,None]*n; return (A+par+np.sqrt(1-a*a)*(k-par))/(1+(k@A))[:,None]
flat = lambda X: X*(np.tanh(np.linalg.norm(X,axis=-1,keepdims=True)+1e-12)/(np.linalg.norm(X,axis=-1,keepdims=True)+1e-12)); true = lambda k: k*(np.arctanh(np.minimum(np.linalg.norm(k,axis=-1,keepdims=True),.9999)+1e-12)/(np.linalg.norm(k,axis=-1,keepdims=True)+1e-12))
def pic(K): d = K-E0; a = (d*d).sum(-1); b = d@E0; t = (-b+np.sqrt(b*b-a*(E0@E0-WALL**2)))/a; F = E0+d*t[:,None]; an = np.arccos(np.clip(-F[:,2]/WALL,-1,1)); p = F[:,:2]/(np.linalg.norm(F[:,:2],axis=1)+1e-9)[:,None]*(an*.80/SPAN)[:,None]; return np.c_[800+800*p[:,0],800-800*p[:,1]]
def foot(xy): p = np.c_[np.asarray(xy,float)[:,0]/800-1,1-np.asarray(xy,float)[:,1]/800]; l = np.linalg.norm(p,axis=1)+1e-9; an = l*SPAN/.80; return WALL*np.c_[p/l[:,None]*np.sin(an)[:,None],-np.cos(an)]
rz = lambda a: np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
class Pose:      # own frame (scan units round PIV, times s) -> the room
    def __init__(p,turn,s,A): p.turn,p.s,p.A = np.array(turn,float),s,np.array(A,float); p.R = ry(turn[0])@rx(-turn[1])@rz(turn[2]); p.eye = p.inn(E0[None])[0]
    def out(p,U): return add(flat(U*p.s)@p.R.T,p.A)
    def inn(p,K): return add(K,-p.A)@p.R      # in the own frame, still Klein's
    def see(p,U): return pic(p.out(U))
PIV = np.array([0,-.15,-.15])
def fit(S,G,q,free,make,it=90):
    q = np.array(q,float); lam = 1e-2; f = lambda q: (make(q).see(S)-G).ravel(); r = f(q); H0 = np.eye(len(q))*1e-5
    for _ in range(it):
        J = np.stack([(f(q+H0[k])-r)/1e-5 for k in free],1); H = J.T@J; q2 = q.copy(); q2[free] -= np.linalg.solve(H+lam*np.diag(np.diag(H))+1e-9*np.eye(len(free)),J.T@r); r2 = f(q2)
        if np.isfinite(r2).all() and r2@r2<r@r: q,r,lam = q2,r2,lam*.3
        else: lam = min(lam*5,1e9)
    return make(q),np.abs(r).mean()
def ease(V,S,G,pose,soft,reach):      # what a stiff head still misses is taken up by small sideways pushes, smooth over the whole skull; depths stay as they were scanned
    side,up = np.array([1.,0,0])@pose.R,np.array([0,1.,0])@pose.R; S = S.copy()
    for _ in range(4):
        e = G-pose.see(S); h = 1e-3; jx,jy = (pose.see(S+side*h)-pose.see(S))/h,(pose.see(S+up*h)-pose.see(S))/h; J = np.stack([jx,jy],-1); w = np.linalg.solve(J,e[...,None])[...,0]; k = lambda a: np.exp(-((a[:,None]-S[None])**2).sum(-1)/(2*reach[None]**2)); M = k(S)+np.eye(len(S))*soft; c = np.linalg.solve(M,w); c = np.clip(c,-.5,.5); dV = k(V)@c; dS = k(S)@c; V = V+dV[:,:1]*side+dV[:,1:]*up; S = S+dS[:,:1]*side+dS[:,1:]*up
    return V,np.abs(pose.see(S)-G).mean()
class Net:      # a thing to aim at: where the line of sight through a point of the picture meets it
    def __init__(n,U,T,pose): n.pose = pose; n.k = flat(U*pose.s); n.tree = BVHTree.FromPolygons(n.k.tolist(),T.tolist())
    def way(n,x,y): f = n.pose.inn(foot([(x,y)]))[0]; return n.pose.eye,unit(f-n.pose.eye)
    def on(n,x,y,up=0.):
        e,d = n.way(x,y); h = n.tree.ray_cast(e.tolist(),d.tolist()); q = np.array(h[0]) if h[0] is not None else None
        if q is None: q = np.array(n.tree.find_nearest((e+d*np.linalg.norm(e)).tolist())[0]); q = e+d*((q-e)@d)
        return true((q-d*up*n.pose.s)[None])[0]/n.pose.s
    def at(n,x,y,z):      # on that line at depth z of the own frame
        e,d = n.way(x,y); t = np.linspace(0,1.6,1600); U = true(e+d*t[:,None]*1.)/n.pose.s; return U[np.argmin(np.abs(U[:,2]-z))]
class Pile:      # kind: 0 skin or openwork (atlas), 1 eye, 2 wet flesh, 3 painted by the picture itself, 4 tooth
    def __init__(s): s.P,s.T,s.U,s.N,s.I,s.W,s.J,s.K,s.n = [],[],[],[],[],[],[],[],0
    def add(s,part,ident,uv,kind=3,w=1.,j=0.,n=None):
        P,T = part; one = lambda v: np.broadcast_to(np.asarray(v,float),len(P)); s.P.append(P); s.T.append(T+s.n); s.U.append(uv); s.N.append(normals(P,T) if n is None else n); s.I.append(np.full(len(P),ident)); s.W.append(one(w)); s.J.append(one(j)); s.K.append(one(kind)); s.n += len(P)
# --- the atlas: round the head, 0 in front to 1 behind, from under the neck to the crown
MID = np.array([0,.05,-.05]); LOW,HIGH = -82.,88.
def spot(U): d = unit(U-MID); return np.c_[np.arctan2(np.abs(d[:,0]),d[:,2])/np.pi,(np.degrees(np.arcsin(np.clip(d[:,1],-1,1)))-LOW)/(HIGH-LOW)]
def take(A,xy): x,y = np.clip(xy[:,0],0,1598.9),np.clip(xy[:,1],0,1598.9); i,j = y.astype(int),x.astype(int); u,v = (y-i)[:,None],(x-j)[:,None]; return A[i,j]*(1-u)*(1-v)+A[i+1,j]*u*(1-v)+A[i,j+1]*(1-u)*v+A[i+1,j+1]*u*v
def lay(A,U,T,pose,w,h,barred):      # what the picture shows of this head, laid out; known: where it truly shows it
    tree = BVHTree.FromPolygons(U.tolist(),T.tolist()); th = (np.arange(w)+.5)/w*np.pi; ph = np.radians(LOW+(np.arange(h)+.5)/h*(HIGH-LOW)); th,ph = np.meshgrid(th,ph); d = np.stack([-np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)],-1).reshape(-1,3); O = MID+d*4; P = np.zeros_like(d); N = np.zeros_like(d); ok = np.zeros(len(d),bool); eye = true(pose.eye[None])[0]/pose.s; free = np.zeros(len(d),bool)
    for i,(o,x) in enumerate(zip(O.tolist(),(-d).tolist())):
        q = tree.ray_cast(o,x)
        if q[0] is None: continue
        P[i] = q[0]; N[i] = q[1]; ok[i] = True
    V = unit(eye-P); face = (N*V).sum(1)
    for i in np.where(ok&(face>.2))[0]: free[i] = tree.ray_cast((P[i]+N[i]*.006+V[i]*.004).tolist(),V[i].tolist())[0] is None
    xy = pose.see(P); known = ok&free&(face>.22)&~barred(xy,P); return take(A,xy).reshape(h,w,3),known.reshape(h,w),xy.reshape(h,w,2)
box = lambda a,r: __import__('functools').reduce(lambda a,ax: (lambda c,n: (np.take(c,range(2*r+1,n+2*r+1),ax)-np.take(c,range(0,n),ax))/(2*r+1))(np.cumsum(np.concatenate([np.take(a,[0]*(r+1),ax),a,np.take(a,[-1]*r,ax)],ax),ax),a.shape[ax]),(0,1),a)
blur = lambda a,r: box(box(box(a,r),r),r); rng = np.random.default_rng(5)
def skin(A,img,known,crops,B,O):      # the whole skin of a head: what the picture shows; the rest is laid in pieces cut from its own ornament, each chosen so that its lines run on from those beside it
    h,w = known.shape; pool = []
    for x0,y0,x1,y1 in crops: c = A[y0:y1,x0:x1]; pool += [c,c[:,::-1],c.transpose(1,0,2),c[::-1]]
    pool = [c for c in pool if min(c.shape[:2])>B+2]; k = box(known.astype(float),2)>.995; out = np.where(k[...,None],img,0); full = k.copy(); used = [np.zeros(c.shape[:2]) for c in pool]; st = B-O; d1 = np.minimum(np.arange(B)+1,O)/O; ramp = np.clip((np.minimum.outer(d1,d1)-.35)/.3,0,1)
    for x in range(0,w+st,st):
        for y in range(0,h+st,st):
            x0,y0 = min(x,w-B),min(y,h-B); f = full[y0:y0+B,x0:x0+B]
            if f.all(): continue
            T = out[y0:y0+B,x0:x0+B]; best = None
            for _ in range(420): c = rng.integers(len(pool)); a,b = rng.integers(pool[c].shape[0]-B),rng.integers(pool[c].shape[1]-B); p = pool[c][a:a+B:3,b:b+B:3]; m = f[::3,::3]; e = (((p-T[::3,::3])**2).sum(-1)*m).sum()/max(m.sum(),1)*(1+.0)+used[c][a+B//2,b+B//2]*.10+(0 if m.any() else rng.random()); best = min(best,(e,c,a,b)) if best else (e,c,a,b)
            e,c,a,b = best; used[c][max(a-10,0):a+B+10,max(b-10,0):b+B+10] += .5; p = pool[c][a:a+B,b:b+B]; kk = k[y0:y0+B,x0:x0+B]; al = np.where(f,ramp,1.); near = box(np.pad(kk.astype(float),8,'edge'),5)[8:-8,8:-8]; al = np.where(kk,0.,al)*(1 if not kk.any() else 1.); al = al[...,None]; out[y0:y0+B,x0:x0+B] = T*(1-al)+p*al; full[y0:y0+B,x0:x0+B] = True
    soft = np.clip(blur(k.astype(float),5)*2-1,0,1)[...,None]*k[...,None]; e = out.copy()
    e = np.where(k[...,None],0,out); wt = (~k).astype(float); e1 = blur(e,4)/np.maximum(blur(wt,4),1e-3)[...,None]; return np.where(k[...,None],out*soft+(out*.5+np.clip(e1,0,1)*.5)*(1-soft),out)
def inside(P,xy):      # within an outline traced on the left half of the picture
    x = np.where(xy[...,0]<800,xy[...,0],1600-xy[...,0]); y = xy[...,1]; r = np.zeros(x.shape,bool)
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
        if y0!=y1: r ^= ((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
def twin(P,T):      # the same on both sides: its left half and that half mirrored
    bm = bmesh.new(); bm.from_mesh(mesh(P,T)); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(1,0,0),dist=1e-5,clear_outer=True); bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); mid = np.abs(P[:,0])<1e-4; P[mid,0] = 0; m = np.where(mid,np.arange(len(P)),len(P)+np.cumsum(~mid)-1); Q = np.r_[P,P[~mid]*np.array([-1,1,1])]; return Q,np.r_[T,m[T][:,::-1]]
def aim(P,T): t = BVHTree.FromPolygons(P.tolist(),T.tolist()); return (lambda x,y: np.array(t.ray_cast((x,y,5),(0,0,-1))[0])),(lambda *v: np.array(t.find_nearest(v)[0]))
FACE = [(566,640),(572,565),(606,512),(680,494),(742,508),(800,534),(800,1030),(700,1010),(600,962),(566,900),(548,800),(556,715)]; EAR = [(452,770),(480,752),(515,775),(542,850),(556,922),(530,947),(500,930),(470,875),(450,815)]; CHIN = [(596,918),(690,922),(742,896),(772,866),(800,872),(800,1150),(760,1140),(740,1030),(690,1004),(600,998)]
PX = 1/455.      # one point of the picture, at the giant's head
HOSE = lambda along,around: np.c_[30+np.abs(np.mod(along/PX*.9,760)-380),737+13*np.cos(around)]
def hose(pile,path,r,ident,w,ribs=0,n=9,fine=4,mirror=True,strip=HOSE,j=0.):      # a cable, wearing the skin of the picture's own hoses along its length
    P,T = tube(path,r,n=n,ribs=ribs,fine=fine); k = (len(P)-2)//n; c = P[:k*n].reshape(k,n,3).mean(1); l = np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; along = np.r_[np.repeat(l,n),l[0],l[-1]]; uv = strip(along,np.r_[np.tile(np.arange(n)/n*2*np.pi,k),0,0]); f = along/l[-1]; ww = w(f,P) if callable(w) else w; pile.add((P,T),ident,uv,3,ww,j)
    if mirror: pile.add(flip((P,T)),ident,uv,3,ww,j)
def giant(pile,A):
    P,T = person('zeus',-1.34,2,.45); P,T = twin(P,T); at,cl = aim(P,T); U = P-PIV
    L = [(at(-.2678,.045),(676,580)),(at(-.2678,-.035),(678,629)),(at(-.15,-.02),(725,620)),(at(-.40,-.01),(632,618)),(at(0,-.40),(800,668)),(at(0,-.475),(800,742)),(at(-.145,-.40),(744,704)),(at(0,-.555),(800,774)),(at(0,-.64),(800,823)),(at(0,-.77),(800,858)),(at(-.23,-.655),(700,838)),(at(0,-.93),(800,925)),(cl(-.775,0,-.36),(486,757)),(cl(-.80,-.12,-.42),(454,800)),(cl(-.66,-.55,-.24),(535,947)),(at(-.28,.17),(672,538)),(at(-.40,-.35),(618,715)),(cl(-.66,.15,0),(562,600)),(cl(-.60,-.70,.10),(566,905))]; reach = np.array([.16]*12+[.26]*3+[.3]*4)
    S = np.array([a for a,b in L])-PIV; G = np.array([b for a,b in L],float); off = np.abs(S[:,0])>.01; S = np.r_[S,S[off]*np.array([-1,1,1])]; G = np.r_[G,np.c_[1600-G[off,0],G[off,1]]]; reach = np.r_[reach,reach[off]]
    pose,e0 = fit(S,G,(.42,.257,-.012),[0,1,2],lambda q: Pose((0,q[0],0),q[1],(0,q[2],-.45))); U,e1 = ease(U,S,G,pose,.15,reach); print('HEADS giant turn',np.degrees(pose.turn).round(1),'size',round(pose.s,3),'missed by',e0.round(1),'then',e1.round(1),'points')
    # the lips: parted along their crease; the jaw hangs on its hinge before the ears
    xs = np.linspace(0,.23,9); t0 = BVHTree.FromPolygons(U.tolist(),T.tolist()); crease = []
    for x in xs: ys = np.linspace(-.56,-.42,57); zz = np.array([t0.ray_cast((-x,y,5),(0,0,-1))[0][2] for y in ys]); zz = zz-np.interp(ys,[ys[0],ys[-1]],[zz[0],zz[-1]]); crease.append(ys[np.argmin(zz)])
    c2 = np.polyfit(np.r_[xs,-xs],np.r_[crease,crease],4); CX = .225; lip = lambda x: np.polyval(c2,np.minimum(np.abs(x),.25)); HY,HZ = -.18,-.15; ang = lambda y,z: np.degrees(np.arctan2(HY-y,np.maximum(z-HZ,.02))); print('HEADS lips at',np.round(crease,3).tolist())
    bm = bmesh.new(); bm.from_mesh(mesh(np.c_[U[:,0],U[:,1]-lip(U[:,0]),U[:,2]],T)); bm.faces.ensure_lookup_table(); f = [f for f in bm.faces if f.calc_center_median().z>.45 and abs(f.calc_center_median().x)<.27 and abs(f.calc_center_median().y)<.08]; q = set(f); [(q.update(x.edges),q.update(x.verts)) for x in f]; bmesh.ops.bisect_plane(bm,geom=list(q),plane_co=(0,0,0),plane_no=(0,1,0),dist=1e-4); bmesh.ops.triangulate(bm,faces=bm.faces); bm.verts.index_update(); U = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in x.verts] for x in bm.faces]); line = (np.abs(U[:,1])<2e-4)&(np.abs(U[:,0])<CX)&(U[:,2]>.45); U[:,1] += lip(U[:,0]); bm.free()
    def hang(U,low): a = np.abs(U[:,0]); d = ang(U[:,1],U[:,2])-ang(lip(a),np.full(len(U),np.nan_to_num(.62))); c = ss(0,.09,CX-a); soft = .5+.5*np.tanh(d/7); w = np.where(U[:,2]>.35,soft*(1-c)+low*c,soft); return w*(1-ss(48,92,ang(U[:,1],U[:,2])))*ss(-.25,.15,U[:,2])
    low = U[:,1]<lip(U[:,0]); mid = (U[T][:,:,1]-lip(U[T][:,:,0])).mean(1)<0; m = np.arange(len(U)); up1 = np.where(line)[0]; m[up1] = len(U)+np.arange(len(up1)); T = np.where(mid[:,None],m[T],T); low = np.r_[np.where(line,False,low),np.ones(len(up1),bool)]; U = np.r_[U,U[up1]]
    # where the throat leaves the nape there is no skin
    OPEN = np.array([0,.03,0.]); GAPE = np.radians(27); wide = Pose(OPEN,pose.s,pose.A); yl = lip(0); r1 = lambda y,z: (HY+(y-HY)*np.cos(GAPE)-(z-HZ)*np.sin(GAPE)); mouth = np.array([0,(yl+r1(yl-.02,.72))/2,.72]); lift = -wide.out(mouth[None])[0,1]*1.02; print('HEADS lip',yl.round(3),'open middle',mouth.round(3),'lift',lift.round(4))
    zs = np.r_[.80,.74,.66,.56,.44,.30,.14,-.02,-.2,-.4,-.6,-.8,-1.0]; path = np.array([mouth+np.array([0,0,z-.72]) for z in zs]); 
    n = normals(U,T); n[up1] = n[m[up1]] = unit(n[up1]+n[m[up1]]); away = np.hypot(U[:,0],U[:,1]-mouth[1]); hole = (away[T]<.24).all(1)&(U[T][:,:,2]<-.1).all(1); T = T[~hole]; J = hang(U,low)
    net = Net(U,T,pose); bad = lambda xy,P: ~(inside(FACE,xy)|inside(EAR,xy))|inside(CHIN,xy)|(xy[:,1]>1020); img,known,_ = lay(A,U,T,pose,1280,1180,bad); print('HEADS giant: the picture shows',round(known.mean(),2),'of its skin'); sk = skin(A,img,known,[(352,288,520,432),(380,436,560,566),(4,540,300,745),(566,1110,790,1590),(10,1240,215,1590),(0,90,170,340),(566,690,700,920),(380,1440,690,1596)],124,30)
    uv = spot(U); lum = sk.mean(-1); rel = np.clip((lum-blur(lum,9))*2.4,-.7,1); rel = blur(rel,1); val = rel[np.clip((uv[:,1]*1180).astype(int),0,1179),np.clip((uv[:,0]*1280).astype(int),0,1279)]; eyes = np.hypot((np.abs(U[:,0])-.268)/.15,(U[:,1]-.155)/.09); U2 = U+n*(val*.011*ss(0,.03,np.abs(U[:,1]-lip(U[:,0])))*ss(.9,1.5,eyes))[:,None]
    neck = lambda U: .04+.96*ss(-1.22,-.80,U[:,1]); nn = normals(U2,T); nn[up1] = nn[m[up1]] = unit(nn[up1]+nn[m[up1]]); pile.add((U2,T),0,uv,0,neck(U2),J,nn); pile.atlas.append(sk); on = net.on
    jw = lambda P: hang(P,P[:,1]<lip(P[:,0]))
    def put(part,kind=3,w=1.,j=0.,both=True,uv=None):
        u = pose.see(part[0]) if uv is None else uv; jj = j(part[0]) if callable(j) else j; pile.add(part,0,u,kind,w,jj)
        if both: pile.add(flip(part),0,u,kind,w,jj)
    def hoop(f,cx,cy,R,r,n=26,m=8): a = np.linspace(0,2*np.pi,n+1); p = [f(cx+R*np.cos(t),cy+R*np.sin(t)) for t in a]; return tube(p,[r*PX]*(n+1),n=m,fine=2,cap=False)
    # eyes, teeth, gums, tongue and the throat
    for e in (-1,1): c = np.array([e*.268,.155,.585]); p,t = ball((0,0,0),.135,1.,30); put((p+c,t),1,both=False,uv=np.c_[p[:,0],p[:,1]]/.135*400+800)
    arc = lambda x,k=0.: .775-k-3.1*x*x; LIPUV = lambda p,a=(745,812,850,842): np.c_[np.interp(np.abs(np.mod(p[:,0]*3+p[:,2]+50,2)-1),[0,1],[a[0],a[2]]),np.interp(np.abs(np.mod(p[:,1]*3+p[:,2]*.8+50,2)-1),[0,1],[a[1],a[3]])]
    for up in (1,0):
        x = .0
        for k in range(7):
            wd = ([.046,.040,.044,.048,.05,.05,.05] if up else [.034,.036,.042,.046,.05,.05,.05])[k]; x += wd/2*(1 if k else 1); z = arc(x,0 if up else .03); sl = np.arctan(6.2*x); p,t = ball((0,0,0),1.,1.,12); long = ([.060,.054,.070,.052,.046,.044,.04] if up else [.05,.05,.058,.05,.046,.044,.04])[k]; p = np.sign(p)*np.abs(p)**.72; p = p*np.array([wd*.50,long,.022+.02*(k>3)]); p[:,0] *= 1-.25*np.clip((-p[:,1] if up else p[:,1])/long,0,1)*(1.6 if k==2 else 1); p = p@ry(sl).T+np.array([x,(yl+.030) if up else (yl-.085),z-.03]); put((p,t),4,j=0. if up else 1.,uv=np.tile([[640.,800.]],(len(p),1))); x += wd/2*np.cos(sl)
        g = tube([(x,(yl+.085) if up else (yl-.14),arc(x,.03 if up else .06)-.03) for x in np.linspace(-.27,.27,15)],[.045]*15,n=10,fine=2); put(g,2,j=0. if up else 1.,both=False,uv=LIPUV(g[0]))
    p,t = ball((0,0,0),1.,1.,28); p = p*np.array([.125,.045,.30]); p[:,1] += .05*(p[:,2]/.3)**2*-1-.02*np.exp(-(p[:,0]/.02)**2); put((p+np.array([0,yl-.16,.42]),t),2,j=ss(-.1,.25,p[:,2]+.42),both=False,uv=LIPUV(p))
    R = 34; ring1 = []; jj = []; ww = []; th = np.arange(R)/R*2*np.pi
    for k,z in enumerate(np.r_[np.linspace(.70,-.75,60)]):
        s = ss(.70,.10,z); lower = np.sin(th)<0; rx1 = .235*(1-s)+.215*s; y = np.where(lower,yl-.02-(.10)*(1-s)*-np.sin(th)*1.3,yl+.02+.12*(1-s)*np.sin(th)); rib = 1-.07*(.5+.5*np.cos(z*58))*ss(.55,.3,z); y = y*(1-s)+(mouth[1]+.215*np.sin(th)*rib)*s; ring1.append(np.c_[rx1*np.cos(th)*rib,y,np.full(R,z)]); jj.append(np.where(lower,1.,0.)*(1-ss(.60,.12,z))); ww.append(np.ones(R))
    zw = wide.inn(np.array([[0,0,-.70]]))[0]; hold = Pose((0,pose.turn[1],0),pose.s,pose.A); last = ring1[-1]; K0 = wide.out(last)
    K0[:,1] += lift
    for k in range(1,25):      # from the nape on it is held by the wall
        f = k/24; w = 1-ss(0,1,f); ph = np.array([0,OPEN[1]*w+pose.turn[1]*(1-w),0]); Pq = Pose(ph,pose.s,pose.A); tgt = K0.copy(); zt = K0[:,2].mean()*(1-f)+-.695*f; rr = np.hypot(K0[:,0],K0[:,1]).mean()*(1-.08*(.5+.5*np.cos(f*24)))*(1+.12*f*f); tgt = np.c_[rr*np.cos(th),rr*np.sin(th),np.full(R,zt)]; tgt[:,1] -= lift*w; ring1.append(true(Pq.inn(tgt))/pose.s); jj.append(np.zeros(R)); ww.append(np.full(R,w))
    V = np.concatenate(ring1); t = np.array([x for a in range(len(ring1)-1) for b in range(R) for x in ([a*R+b,a*R+(b+1)%R,(a+1)*R+(b+1)%R],[a*R+b,(a+1)*R+(b+1)%R,(a+1)*R+b])]); nt = normals(V,t); c = np.repeat(np.array([r.mean(0) for r in ring1]),R,0); inward = ((c-V)*nt).sum()>0; t = t if inward else t[:,::-1]; nt = nt if inward else -nt; along = np.repeat(np.arange(len(ring1)),R); uvt = np.c_[620+np.abs(np.mod(along*7,360)-180)*.9,1140+np.abs(np.tile(np.arange(R),len(ring1))-R/2)*9.]
    pile.add((V,t),0,uvt,2,np.concatenate(ww),np.concatenate(jj),nt); q = V[30*R:31*R]; cap = np.r_[q,q.mean(0)[None]]; pile.add((cap,np.array([[b,(b+1)%R,R] for b in range(R)])),0,np.tile([[700.,1200.]],(R+1,1)),5)
    # cheeks: coils, scrolls, the bared strands between cheekbone and jaw, the beads at the temple
    f = lambda k: (lambda x,y: on(x,y,k*PX)); [put(hoop(f(k),606,744,R1,r),j=0.) for R1,r,k in ((40,6.5,2),(27,6,7),(14,5,10))]; put(ball(on(606,744,7*PX),9*PX))
    for pth,r in (([(566,678),(604,684),(640,674),(680,668),(714,656)],5),([(628,700),(650,690),(680,688),(706,700),(700,722),(688,744),(682,780),(690,806),(704,826)],5.5),([(632,770),(650,800),(664,830),(668,862),(690,900)],4.5),([(575,540),(610,512),(660,497),(720,505),(756,530)],4)): put(tube([on(x,y,r*.6*PX) for x,y in pth],np.array([r*.5]+[r]*(len(pth)-2)+[r*.4])*PX,n=9),j=jw)
    for k in range(8): x0,x1 = 574+k*9.5,588+k*13; r = (5.5,7,4.5,8,5,6.5,5,6)[k]; put(tube([on(x0,772+k*3,-2*PX),on(x0+3,812,r*.9*PX),on((x0+x1)/2,862,r*1.2*PX),on(x1,920,r*.4*PX)],np.array([r*.7,r,r*1.1,r*.6])*PX,n=9,ribs=(0,.022,0,.028)[k%4]),j=jw)
    for x,y,R1 in ((520,738,15),(565,820,12),(532,918,12),(590,650,9),(583,600,7)): put(hoop(f(3),x,y,R1*.75,R1*.3,18,7),j=jw); put(ball(on(x,y,3*PX),R1*.42*PX,1.,10),j=jw)
    for y,R1 in ((517,20),(605,20)): put(hoop(f(4),800,y,R1*.8,R1*.32),both=False); put(ball(on(800,y,3*PX),R1*.5*PX,.8),both=False)
    # the engraving of the skin, all the way round
    tr = BVHTree.FromPolygons(U2.tolist(),T.tolist()); ph0 = LOW+(np.arange(1180)+.5)/1180*(HIGH-LOW); room = np.broadcast_to(((ph0>-72)&(ph0<58))[:,None],(1180,1280)); count = 0
    def hit(x,y):
        th,ph = x/1280*np.pi,np.radians(LOW+y/1180*(HIGH-LOW)); d = np.array([-np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)]); h = tr.ray_cast((MID+d*4).tolist(),(-d).tolist())
        if h[0] is None: return None
        q = np.array(h[0]); a = abs(q[0])
        if np.hypot((a-.268)/.165,(q[1]-.155)/.098)<1 or (a<CX+.03 and abs(q[1]-lip(q[0]))<.022 and q[2]>.4) or (a<.10 and -.56<q[1]<-.40 and q[2]>.5): return None      # not over the eyes, the lips, the nostrils
        return q,np.array(h[1])
    for p,r,s1,_ in carve.trace(blur(lum,1)*.5+lum*.5,room,(4.6,2.9,1.8),hi=.034):
        for c in runs(p,r,hit,lambda h: r*.0025*9): R0 = r*.0025*np.linalg.norm(c[len(c)//2][1][0]-MID)*1.1; part,q = cord(c,R0,6 if r>2.5 else 5); u = q/np.array([1280.,1180.]); put(part,8,neck(part[0]),jw,uv=u); count += len(part[1])*2
    print('HEADS giant engraving',count,'triangles')
    # strands over the sides and the back of the skull, so that it is rich from everywhere
    tr = BVHTree.FromPolygons(U2.tolist(),T.tolist()); sph = lambda th,ph,up: (lambda d: (lambda h: np.array(h[0])+d*up)(tr.ray_cast((MID+d*4).tolist(),(-d).tolist())) if True else 0)(np.array([-np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)])); D2 = np.radians
    for k,a0 in enumerate([118,122,126,132,138,144,150,156,162,168,174]): r = (6,9,5,11,7)[k%5]; pts = [sph(D2(a0+6*np.sin(k*1.7+i*.9)+(i*(3-k*.35))),D2(ph1),r*.35*PX) for i,ph1 in enumerate(range(30,-46,-9))]; hose(pile,pts,[r*.5*PX]+[r*PX]*(len(pts)-2)+[r*.6*PX],0,lambda f,P: neck(P),ribs=(.03,0,.024)[k%3],n=8,fine=3)
    for th1,ph1,R1 in ((72,12,24),(124,20,32),(146,-12,36),(168,14,28),(76,-30,20),(128,-32,24)):
        c = sph(D2(th1),D2(ph1),0.); d = unit(c-MID); u = unit(np.cross([0,1,0],d)); v = np.cross(d,u)
        for R2,r in ((1.,.17),(.62,.15),(.3,.13)): p = tube([c+(u*np.cos(t)+v*np.sin(t))*R1*R2*PX+d*(.012+.008*(1-R2)) for t in np.linspace(0,2*np.pi,23)],[R1*r*PX]*23,n=8,fine=2,cap=False); q = p[0]-c; put(p,uv=np.c_[606+(q@u)/PX*40/R1,744-(q@v)/PX*40/R1])
        p = ball(c+d*.012,R1*.2*PX); put(p,uv=np.tile([[606.,744.]],(len(p[0]),1)))
    # the jaw piece, hung on the chin: ribbed arms, two eyes, a red ring, flames and a trunk; all of it goes with the jaw
    z0 = on(800,915)[2]; B = lambda x,y,dz=0.: net.at(x,y,z0+dz*PX); JB = lambda part,both=True: put(part,j=1.,both=both)
    JB(tube([on(598,956,6*PX),on(630,944,9*PX),on(676,938,14*PX),B(722,946,-14),B(756,944,6)],np.array([16,25,29,31,22])*PX,n=18,ribs=.029)); JB(tube([on(600,984,4*PX),on(640,996,7*PX),B(700,1014,-30),B(752,1020,-10)],np.array([8,13,15,12])*PX,n=12,ribs=.025)); ringB = lambda cx,cy,R1,r,dz: hoop(lambda x,y: B(x,y,dz),cx,cy,R1,r)
    JB(ringB(770,936,19,9,22)); JB(ball(B(770,936,18),13*PX)); JB(ball(B(748,950,-2),26*PX)); JB(ringB(800,994,29,13,26),False); JB(ringB(800,994,15,5,32),False); JB(ball(B(800,994,22),13*PX),False); JB(ball(B(800,985,-10),38*PX),False); JB(tube([B(792,925,14),B(783,905,12),B(782,885,14),B(788,866,20)],np.array([9,7,4,1])*PX,n=8)); JB(tube([B(800,925,14),B(800,905,14),B(800,888,16)],np.array([8,5,1])*PX,n=8),False); JB(tube([B(800,1018,4),B(800,1050,16),B(800,1085,12),B(800,1118,-2),B(800,1142,-20)],np.array([30,33,30,23,12])*PX,n=18,ribs=.033),False)
    # the crown stands on a band round the whole skull
    ell = lambda h: (.755*(1+.10*(h-.4)),1.0*(1+.06*(h-.4)),-.10); skull = lambda h: ell(h)
    def C(x,y,up=0.):
        e,d = net.way(x,y); t = np.linspace(.2,1.5,2600)[:,None]; Q = true(e+d*t)/pose.s; a,b,zc = ell(Q[:,1]); g = (Q[:,0]/a)**2+((Q[:,2]-zc)/b)**2-1; k = np.argmax(g<0) if (g<0).any() else np.argmin(g); q = Q[k]; m1 = unit(np.array([q[0]/a[k]**2,-.08,(q[2]-zc)/b[k]**2])); return q+m1*up*PX
    top,bot,wing = C(800,176),C(800,520),C(596,400); print('HEADS crown from',bot.round(2),'to',top.round(2),'wing',wing.round(2)); hs = np.linspace(bot[1]-.04,top[1]+.03,170); ths = np.linspace(0,.98,560); TH,HH = np.meshgrid(ths,hs); thm = np.arctan2(abs(wing[0])/.755,(wing[2]+.10)/1.0)
    CP = [(596,488),(597,262),(655,225),(722,240),(745,185),(800,165),(800,512),(742,500),(680,484),(606,494)]; wp = lambda th: np.where(th<thm,th,thm-np.abs(np.mod(th-thm,2*thm*.50)-0)*1.0); fold = np.mod(TH-thm,thm); tq = TH; a,b,zc = ell(HH); Q = np.stack([-a*np.sin(tq),HH,zc+b*np.cos(tq)],-1).reshape(-1,3); xy = pose.see(Q); col = take(A,xy).reshape(170,560,3); l = col.mean(-1); l1 = blur(l,1); hub = np.hypot(xy[:,0]-800,xy[:,1]-268).reshape(l.shape); drop = (np.abs(xy[:,0]-800)<np.interp(xy[:,1],[280,330,350,392,430,440],[8,14,22,40,26,0])).reshape(l.shape); alpha = np.clip((l1-np.maximum(blur(l,8)*.82,.15))*9+.5,0,1)*inside(CP,xy).reshape(l.shape)*(hub>96)*~drop; pile.atlas.append(np.concatenate([col,alpha[...,None]],-1))
    gh,gt = 36,104; hi = np.linspace(0,169,gh).astype(int); ti = np.linspace(0,559,gt).astype(int); mask = box((alpha>.05).astype(float),4)[np.ix_(hi,ti)]>0; qd = mask[:-1,:-1]|mask[1:,:-1]|mask[:-1,1:]|mask[1:,1:]; i,j = np.where(qd); q = np.arange(gh*gt).reshape(gh,gt); TT = np.stack([q[i,j],q[i,j+1],q[i+1,j+1],q[i,j],q[i+1,j+1],q[i+1,j]],-1).reshape(-1,3); H1,A1 = hs[hi][:,None]*np.ones(gt),np.ones(gh)[:,None]*ths[ti]; uvl = np.c_[(A1/.98).ravel(),np.repeat(np.linspace(0,1,gh),gt)]; l2 = np.clip((l1-blur(l,7))*3,-.4,1)[np.ix_(hi,ti)]
    for k in range(4): a,b,zc = ell(H1); o = .022-k*.0135+(l2*.022 if k==0 else 0); pile.add((np.stack([-(a+o)*np.sin(A1),H1,zc+(b+o)*np.cos(A1)],-1).reshape(-1,3),TT[:,::-1] if k<3 else TT),0,uvl,6); pile.add(flip((pile.P[-1],pile.T[-1]-pile.n+gh*gt)),0,uvl,6)
    cr = lambda L,k=7: [C(x,y,k) for x,y in L]; one = lambda part: put(part,both=False); c = lambda k: (lambda x,y: C(x,y,k))
    xyc = np.stack(np.meshgrid(np.arange(800)+.5,np.arange(1600)+.5),-1); count = 0
    for p,r,s1,_ in carve.trace(A.mean(-1)[:,:800],inside(CP,xyc),(3.4,2.2,1.5),hi=.040):
        def hc(x,y): a,b = C(x,y,r*.2),C(x,y,r*.2+2); return a,unit(b-a)
        for c1 in runs(p,r,hc,lambda h: 12*PX): part,q = cord(c1,r*PX*1.1,5); put(part,7,uv=q); count += len(part[1])*2
    print('HEADS crown filigree',count,'triangles')
    one(hoop(c(16),800,268,92,5,60)); one(hoop(c(22),800,268,40,6,36)); one(hoop(c(18),800,268,66,2.6,48)); [one(tube([C(800+40*np.cos(t),268+40*np.sin(t),21),C(800+66*np.cos(t),268+66*np.sin(t),18),C(800+91*np.cos(t),268+91*np.sin(t),15)],[2.2*PX]*3,n=6,fine=2)) for t in np.arange(26)/26*2*np.pi]; one(ball(C(800,272,26),17*PX))
    one(tube([C(800,y,30) for y in (280,300,325,350,372,392,408,422,430)],np.array([5,9,13,20,30,37,33,18,4])*PX,n=22,fine=3)); one(hoop(c(66),799,394,16,6)); one(ball(C(799,394,62),9*PX)); one(hoop(c(16),799,455,17,7)); one(hoop(c(21),799,455,8,3.5)); one(ball(C(799,455,17),6*PX))
    put(tube(cr([(760,262),(744,238),(716,226),(676,226),(640,240),(620,262),(606,300),(604,340),(618,380),(640,414)],9),np.array([4,5.5,6,6,6,6,6,6,5,3])*PX,n=9)); put(tube(cr([(700,262),(716,300),(742,330),(752,370)]),np.array([3,4,4,3])*PX,n=8)); put(tube(cr([(652,330),(664,370),(668,420),(676,470)]),np.array([4,5,5,3])*PX,n=8))
    for x,y,R1 in ((632,360,26),(606,282,16),(700,300,13),(676,262,12),(650,440,13),(735,470,17)): put(hoop(c(8),x,y,R1*.8,R1*.24)); put(hoop(c(12),x,y,R1*.42,R1*.16,16,7)); put(ball(C(x,y,10),R1*.24*PX,1.,10))
    r3 = np.random.default_rng(3)
    for k in range(26): a = (k+.5)/26; x0 = 800-10-185*a; x1 = 800-(22+235*a)*(.75+.3*r3.random()); y1 = 350+60*r3.random()+30*a; mm = r3.normal(0,7); put(tube([C(x0,512+10*a,2),C(x0+(x1-x0)*.35+mm,462,12),C(x0+(x1-x0)*.7-mm,408,16),C(max(x1,600),y1,12)],np.array([3.6,3.2,2.6,.9])*PX,n=6,fine=4))
    gold = lambda al,ar: np.c_[628+np.abs(np.mod(al/PX,120)-60),672+5*np.cos(ar)]
    for dy,r1,rb,st in ((0,9,.026,HOSE),(-13,5,0,gold)): rim = [C(x,y+dy,5) for x,y in ((800,514),(772,508),(742,500),(712,491),(680,485),(645,486),(606,496))]; q0 = rim[-1]; a0 = np.arctan2(-q0[0],q0[2]+.10); e = [(lambda h,t: np.array([-(ell(h)[0]+.02)*np.sin(t),h,-.10+(ell(h)[1]+.02)*np.cos(t)]))(q0[1]+(.30-q0[1])*ss(a0,2.2,t),t) for t in np.linspace(a0+.14,np.pi,16)]; hose(pile,rim+e,[r1*PX]*(len(rim)+len(e)),0,1.,ribs=rb,n=10,fine=4,strip=st)
    # arches and beads of the crown go on round the head
    for k in range(5):
        t1 = thm+k*(np.pi-thm)/5; t2 = t1+(np.pi-thm)/5; E = lambda t,h,o=.03: (lambda e: np.array([-(e[0]+o)*np.sin(t),h,e[2]+(e[1]+o)*np.cos(t)]))(ell(h)); hb = bot[1]+.02; ht = hb+.46-.04*k; pts = [E(t1,hb),E(t1+(t2-t1)*.06,hb+.28),E(t1+(t2-t1)*.25,ht-.02),E((t1+t2)/2,ht+.03),E(t1+(t2-t1)*.75,ht-.02),E(t1+(t2-t1)*.94,hb+.28),E(t2,hb)]; teal = lambda al,ar: np.c_[640+np.abs(np.mod(al/PX,150)-75),231+6*np.cos(ar)]; hose(pile,pts,np.array([7,6,6,6.5,6,6,7])*PX,0,1.,n=9,strip=teal); cc = E((t1+t2)/2,hb+.24,.02); d = unit(cc*np.array([1,0,1])+np.array([0,0,.1])); u = np.array([d[2],0,-d[0]]); v = np.array([0,1.,0])
        for R2,r in ((24,6),(13,4)): p = tube([cc+(u*np.cos(t)+v*np.sin(t))*R2*PX+d*.01 for t in np.linspace(0,2*np.pi,23)],[r*PX]*23,n=8,fine=2,cap=False); q = p[0]-cc; put(p,uv=np.c_[632+(q@u)/PX,360-(q@v)/PX])
        p = ball(cc+d*.01,6*PX); put(p,uv=np.tile([[632.,360.]],(len(p[0]),1)))
    # the neck: cables down into the wall, the trunk in the middle, and more from behind the skull. They hold it there and bend as it turns
    hit = lambda a: (lambda h: np.array(h[0]) if h[0] is not None else None)(tr.ray_cast((np.sin(a)*3,-1.06+.40*(-.25)*np.cos(a),-.25+np.cos(a)*3),(-np.sin(a),0,-np.cos(a)))); col1 = [q for q in (hit(a) for a in np.linspace(0,2*np.pi,41)) if q is not None]
    for dy,r1,rb in ((-.02,15,.036),(.055,9,.022),(-.10,17,0)): hose(pile,[q*np.array([1.02,1,1.02])+np.array([0,dy-.10*(q[2]+.25),0]) for q in col1],[r1*PX]*len(col1),0,lambda f,P: neck(P),ribs=rb,n=10,fine=2,mirror=False)
    W1 = lambda x,y,up=0.: true(pose.inn(foot([(x,y)])*(1-up)))[0]/pose.s; held = lambda f,P: neck(P)*(1-ss(.05,.8,f))
    for k in range(10): x = -.06-k*.052; z = .28-.05*k-.02*(k%3); s = np.array([x,-1.02,z]); e = W1(800-22-k*23-8*np.sin(k*2.3),1290+18*(k%4),-.03); hose(pile,[s,s+np.array([-.01,-.22,-.02]),s*.45+e*.55+np.array([0,.06,.13]),s*.15+e*.85+np.array([0,0,.06]),e],np.array([11,17,17,16,13])*PX,0,held,ribs=(.034,0,.03)[k%3],n=11)
    s = np.array([0,-.98,.34]); e = W1(800,1420,-.03); hose(pile,[s,s+np.array([0,-.25,0]),(s+e)/2+np.array([0,0,.12]),e],np.array([15,20,20,16])*PX,0,held,ribs=.055,n=16,mirror=False,strip=lambda al,ar: np.c_[800+10*np.cos(ar),1180+np.abs(np.mod(al/PX,760)-380)])
    for k in range(12): a = D2(-58+k*13.5); d = np.array([-np.cos(a),np.sin(a)]); s = np.array([d[0]*.50,d[1]*.55+.1,-.62]); e = W1(800+d[0]*(300+40*(k%2)),690-d[1]*(300+30*(k%3)),-.03); hose(pile,[s,s*.75+e*.25+np.array([0,0,-.06]),s*.35+e*.65,e],np.array([17,18,16,12])*PX,0,lambda f,P: 1-ss(.1,.9,f),ribs=(0,.03,0,.04)[k%4],n=10)
    return pose,lift,(HY,HZ),GAPE
HEADP = [[(268,118),(300,98),(360,97),(400,118),(428,133),(430,155),(456,172),(468,190),(460,210),(430,222),(395,245),(340,245),(315,205),(275,185),(262,150)],[(350,330),(375,295),(420,278),(500,282),(552,320),(573,410),(540,427),(480,425),(430,440),(380,420),(352,380)],[(75,382),(100,365),(190,345),(260,350),(300,385),(326,380),(329,405),(345,410),(350,430),(376,450),(368,480),(330,505),(290,508),(230,500),(180,500),(120,470),(90,420)],[(300,600),(320,550),(365,527),(420,525),(452,550),(466,555),(507,585),(508,602),(480,625),(450,640),(430,690),(380,700),(330,680),(305,640)]]
SMALL = [('shango',74,[('top',345,97),('back',270,127),('fore',383,108),('eye',360,135),('nose',424,135),('base',417,152),('lips',443,170),('chin',462,190),('under',444,221),('corner',372,245),('ear',307,209)]),
         ('zeus',52,[('top',430,277),('back',350,335),('fore',497,291),('eye',457,367),('nose',518,349),('base',514,367),('lips',532,391),('chin',568,411),('under',530,425),('corner',440,432),('ear',392,402)]),
         ('her',80,[('top',170,352),('back',70,400),('fore',250,352),('eye',283,400),('nose',323,386),('base',320,406),('lips',346,426),('chin',372,462),('under',330,505),('corner',262,508),('ear',182,450)]),
         ('isis',78,[('top',392,525),('back',298,598),('fore',438,546),('eye',405,581),('nose',458,556),('base',460,569),('lips',489,588),('chin',507,598),('under',466,635),('corner',418,672),('ear',408,662)])]
def small(pile,A,detail):
    poses = []
    for k,(who,yaw,marks) in enumerate(SMALL):
        P,T = person(who,-1.02,detail); P,T = twin(P,T); p = D['people'][who]; m = p['mouth'][1]; at,cl = aim(P,T); mid = P[np.abs(P[:,0])<.04]; front = lambda y: np.array([0,y,mid[np.abs(mid[:,1]-y)<.05][:,2].max()]); tip = mid[(mid[:,1]<-.15)&(mid[:,1]>m+.08)]; tip = tip[tip[:,2].argmax()]*np.array([0,1,1])
        S3 = dict(top=mid[mid[:,1].argmax()]*np.array([0,1,1]),back=mid[mid[:,2].argmin()]*np.array([0,1,1]),fore=front(.45),eye=np.array([-p['eye'][0][0],0,.5]),nose=tip,base=front(m+.10),lips=front(m),chin=front(m-.33),under=np.array([0,m-.42,.45]),corner=np.array([-.50,-.80,.05]),ear=np.array([-.68,-.27,-.28])); S = np.array([S3[a] for a,_,_ in marks])-PIV; G = np.array([(x,y) for _,x,y in marks],float); U = P-PIV; c = np.mean([G[0],G[1],G[2],G[7]],0)
        def make(q): f = foot([(q[4],q[5])])[0]; d = f-E0; t = np.linspace(.3,1,400)[:,None]; Q = E0+d*t; return Pose((q[0],q[1],q[2]),q[3],Q[np.argmin(np.abs(np.linalg.norm(Q,axis=1)-.565))])
        best = min((fit(S,G,(np.radians(yaw),p0,r0,.06,c[0],c[1]),[1,2,3,4,5],make) for p0 in (-.1,.2) for r0 in (-.3,0.,.3)),key=lambda b: b[1]); pose,e0 = best; U,e1 = ease(U,S,G,pose,6.,np.full(len(S),.55)); print('HEADS small',k,who,'turn',np.degrees(pose.turn).round(),'size',round(pose.s,3),'missed by',e0.round(1),'then',e1.round(1))
        bad = lambda xy,P: ~inside(HEADP[k],xy)|(xy[:,0]>800); img,known,_ = lay(A,U,T,pose,440,420,bad); x0,y0,x1,y1 = [(300,100,460,240),(360,285,565,430),(100,350,365,500),(310,530,500,690)][k]; sk = skin(A,img,known,[(310,110,430,235),(372,292,505,425),(130,350,330,495),(330,535,450,690),(380,436,560,566)],64,18); pile.atlas.append(sk); print('HEADS   shown',round(known.mean(),2)); uv = spot(U); lum = sk.mean(-1); rel = blur(np.clip((lum-blur(lum,6))*2.2,-.6,1),1); n = normals(U,T); U2 = U+n*(rel[np.clip((uv[:,1]*420).astype(int),0,419),np.clip((uv[:,0]*440).astype(int),0,439)]*.016)[:,None]; tr = BVHTree.FromPolygons(U2.tolist(),T.tolist())
        lines = []; room = np.broadcast_to((lambda a: (a>-66)&(a<66))(LOW+(np.arange(420)+.5)/420*(HIGH-LOW))[:,None],(420,440)); eye0 = np.array([abs(p['eye'][0][0]),0.])-PIV[:2]
        def hit(x,y):
            th,ph = x/440*np.pi,np.radians(LOW+y/420*(HIGH-LOW)); d = np.array([-np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)]); h = tr.ray_cast((MID+d*4).tolist(),(-d).tolist())
            if h[0] is None: return None
            q = np.array(h[0]); return None if np.hypot((abs(q[0])-eye0[0])/.17,(q[1]-eye0[1])/.11)<1 and q[2]>0 else (q,np.array(h[1]))
        for pa,r,s1,_ in carve.trace(lum,room,(2.6,1.7),hi=.030): lines += [cord(c1,r*.0071*np.linalg.norm(c1[len(c1)//2][1][0]-MID),5) for c1 in runs(pa,r,hit,lambda h: r*.0071*9)]
        print('HEADS   engraving',sum(len(a[1]) for a,_ in lines)*2,'triangles'); back = [np.array([(j-2)*.20,-.25+.22*((j*2)%3),-.80]) for j in range(5)]; path = []
        for j,s in enumerate(back): a = np.array([G[1][0]-G[7][0],G[1][1]-G[7][1]]); a /= np.linalg.norm(a); o = np.array([-a[1],a[0]]); r = np.linalg.norm(G[1]-G[7])*.5; e2 = G[1]+a*r*(.8+.35*(j%2))+o*r*(j-2)*.5; e = true(pose.inn(foot([e2])*1.03))[0]/pose.s; path.append((s,e))
        for e in (0,1):
            fl = (lambda p: p) if e==0 else flip; ps = pose if e==0 else Pose((-pose.turn[0],pose.turn[1],-pose.turn[2]),pose.s,pose.A*np.array([-1,1,1])); poses.append(ps); i = 1+2*k+e; pile.add((U2,T),i,uv,0,1.,0.); [(pile.add(a,i,b/np.array([440.,420.]),8),pile.add(flip(a),i,b/np.array([440.,420.]),8)) for a,b in lines]
            for s1 in (-1,1): c1 = np.array([s1*abs(p['eye'][0][0]),0,p['eye'][0][2]])-PIV; b,t = ball((0,0,0),.125,1.,16); h = [tr.ray_cast((c1[0]+dx,c1[1]+dy,5),(0,0,-1))[0] for dx in (-.09,0,.09) for dy in (-.07,.07)]; c1 = np.array([c1[0],c1[1],np.mean([q[2] for q in h if q is not None])-.112]); pile.add((b+c1,t),i,np.c_[b[:,0],b[:,1]]/.125*400+800,1)
            for s1 in (-1,1):
                for th1,ph1,R1 in ((100,6,.17),(128,-12,.13)):
                    d = np.array([s1*np.sin(np.radians(th1))*np.cos(np.radians(ph1)),np.sin(np.radians(ph1)),np.cos(np.radians(th1))*np.cos(np.radians(ph1))]); c1 = np.array(tr.ray_cast((MID+d*4).tolist(),(-d).tolist())[0]); u = unit(np.cross([0,1,0],d)); v = np.cross(d,u)
                    for R2,r in ((1.,.17),(.6,.15),(.28,.2)): q = tube([c1+(u*np.cos(t)+v*np.sin(t))*R1*R2+d*.02 for t in np.linspace(0,2*np.pi,19)],[R1*r]*19,n=7,fine=1,cap=False); w = q[0]-c1; pile.add(q,i,np.c_[606+(w@u)/R1*38,744-(w@v)/R1*38])
            for j,(s,q) in enumerate(path): s,q = (s,q) if e==0 else (s*np.array([-1,1,1]),q*np.array([-1,1,1])); hose(pile,[s,s*.7+q*.3+np.array([0,0,-.05]),s*.3+q*.7,q],[.085,.08,.07,.05],i,lambda f,P: 1-ss(.08,.95,f),ribs=.09 if j%2 else 0,n=8,fine=4,mirror=False,strip=lambda al,ar: HOSE(al*.25,ar))
    return poses
# --- the hands: human ones. Four fingers of three bones and a thumb, in the lengths and thicknesses people have, on a palm as long as it should be; one skin over all of it. Then nails, knuckle folds, sinews,
# and the picture's own metalwork let into that skin. The fingers stand side by side along the line of the knuckles and every one bends round that line, so each keeps to a plane of its own and none can meet another
TURNS = [(8,12,8,-5),(24,32,16,-1),(34,38,18,3),(44,34,16,9)]      # how far each joint is bent as it rests, in degrees, and how far the finger is spread
def hand(pile,A,outline):
    f0 = foot([(400,1190)])[0]; d = f0-E0; t = np.linspace(.3,1,2000)[:,None]; Q = E0+d*t; A0 = Q[np.argmin(np.abs(np.linalg.norm(Q,axis=1)-.545))]; s0 = 5e-4
    for _ in range(4): p = Pose((0,0,0),s0,A0); s0 *= 100/np.linalg.norm(p.see(np.array([[50.,0,0]]))-p.see(np.array([[-50.,0,0]])))
    pose = Pose((0,0,0),s0,A0); eye = true(pose.eye[None])[0]/pose.s
    def B(x,y,z=0.): f = pose.inn(foot([(x,y)]))[0]; e = pose.eye; d = unit(f-e); t = np.linspace(0,1.4,4000)[:,None]; U = true(e+d*t)/pose.s; k = np.argmin(np.abs(U[:,2]-z)); return U[k]
    RED,ORANGE,AMBER,GOLD,STEEL,NAVY,CYAN,WOOD,CREAM,TIP,DARK = range(11); pile.stuff = ((186,1050),(155,800),(360,870),(455,972),(345,965),(312,1196),(318,1282),(440,1312),(536,1204),(474,1040),(470,1480))
    up = unit(np.array([-.28,.96,0.])); a0 = np.array([.80,-.10,.60]); a0 = unit(a0-up*(a0@up)); pal = np.cross(up,a0)      # along the palm; from the first finger to the little one; out of the palm
    mix3 = lambda u,a,n: up*u+a0*a+pal*n; M0 = B(172,1080,95); M = [M0+mix3(h,g,n) for h,g,n in ((0,0,0),(12,69,-5),(0,137,-3),(-30,200,4))]; wrist = M[1]-up*360+a0*26
    LEN = np.array([159,97,76.]); size = (.93,1.,.95,.77); knots,axes,sides = [],[],[]
    for f,(m,(b0,b1,b2,sp)) in enumerate(zip(M,TURNS)):
        sp = np.radians(sp); u1 = up*np.cos(sp)+a0*np.sin(sp); a1 = a0*np.cos(sp)-up*np.sin(sp); K = [m]; th = 0
        for l,b in zip(LEN*size[f],(b0,b1,b2)): th += np.radians(b); K.append(K[-1]+(u1*np.cos(th)+pal*np.sin(th))*l)
        knots.append(np.array(K)); axes.append(-a1); sides.append(a1)
    c = wrist+mix3(44,-50,42); K = [c]
    for (u,a,n),l in (((.50,.10,.84),158),((.66,.30,.70),112),((.80,.42,.45),92)): K.append(K[-1]+unit(mix3(u,a,n))*l)
    knots.append(np.array(K)); ax = unit(np.cross(K[1]-K[0],K[3]-K[2])); axes.append(ax); sides.append(-ax)
    reach = [np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))] for K in knots]
    # the middle line of a finger: straight bones, joints rounded off
    def line(f,s):
        K,R = knots[f],reach[f]; s = np.atleast_1d(np.asarray(s,float)); g = lambda x: np.stack([np.interp(x,R,K[:,i]) for i in range(3)],-1)+np.minimum(x,0)[:,None]*unit(K[1]-K[0])+np.maximum(x-R[-1],0)[:,None]*unit(K[-1]-K[-2])
        return sum(g(s+o)*q for o,q in ((-18,.15),(-9,.2),(0,.3),(9,.2),(18,.15)))
    def frame(f,s): c = line(f,s); t = unit(line(f,np.atleast_1d(s)+2)-line(f,np.atleast_1d(s)-2)); a = sides[f]-(t@sides[f])[:,None]*t; a = unit(a); return c,t,a,np.cross(t,a)      # place, along, sideways, towards the palm
    THICK = (32.,33.,31.5,27.,38.)
    def girth(f,s):      # half as wide, half as deep to the back, half as deep to the palm. Wide at the joints, waisted between them, full at the pads
        R = reach[f]; k = THICK[f]; x = np.interp(s,[-60,0,R[1]*.5,R[1],(R[1]+R[2])/2,R[2],R[2]+.45*(R[3]-R[2]),R[3]],[0,1,2,3,4,5,6,7]); at = lambda v: np.interp(x,range(8),v)*k
        wide,back,front = at((1.08,1.03,.93,.99,.88,.90,.87,.70)),at((1.,.98,.80,.93,.76,.78,.70,.50)),at((1.05,1.0,.99,.84,.90,.76,.88,.62)); 
        e = R[3]+6; q = np.clip((s-(e-k*.95))/(k*.95),0,1); r = np.sqrt(np.maximum(1-q**2.3,0)); return wide*r,back*r,front*r
    def finger(f,lo,n=30):
        R = reach[f]; e = R[3]+6; s = np.r_[np.arange(lo,e-34,7.),e-34*(1-np.linspace(0,.995,14)**.6)]; c,t,a,p = frame(f,s); w,b,q = girth(f,s); th = np.arange(n)/n*2*np.pi; cs,sn = np.cos(th),np.sin(th); P = c[:,None]+a[:,None]*(w[:,None]*cs)[...,None]+p[:,None]*(np.where(sn>0,q[:,None],b[:,None])*sn)[...,None]; m = len(s); T = [[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n] for i in range(m-1) for j in range(n)]+[[i*n+j,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(m-1) for j in range(n)]; P = np.r_[P.reshape(-1,3),c[:1],c[-1:]+t[-1:]*.3]; T += [[m*n,(j+1)%n,j] for j in range(n)]+[[m*n+1,(m-1)*n+j,(m-1)*n+(j+1)%n] for j in range(n)]; T = np.array(T); o = P.mean(0); return (P,out_(P-o,T)[1])
    end = true(pose.inn(foot([(700,1700)])*1.05))[0]/pose.s; e1 = wrist-up*150+a0*10; arm = np.array([end,end*.62+e1*.38+np.array([0,-30,20.]),e1,wrist-up*40,wrist+up*30]); la = np.r_[0,np.cumsum(np.linalg.norm(np.diff(arm,axis=0),axis=1))]
    def along(P,L):      # nearest place on a line of points: how far along it
        best = np.full(len(P),1e9); w = np.zeros(len(P)); acc = 0.
        for u,v in zip(L[:-1],L[1:]): d = v-u; l = np.linalg.norm(d); t = np.clip(((P-u)@d)/(l*l),0,1); q = np.linalg.norm(P-u-t[:,None]*d,axis=1); m = q<best; best[m] = q[m]; w[m] = acc+t[m]*l; acc += l
        return w,best
    high = lambda P: ss(0,.70,along(P,arm)[0]/la[-1])      # 0 where it grows out of the wall, 1 at the wrist
    flatt = lambda L,r,fl: tube(L,r,n=24,fine=4,flat=fl); parts = [finger(f,-46) for f in range(5)]
    for f in range(4): m = M[f]; w0 = wrist+a0*(f-1.5)*25+up*18; parts += [tube([w0,w0*.5+m*.5-pal*5,m-pal*2],[33,33,32][:3] if f<3 else [33,32,28],n=20,fine=5)]+([tube([w0*.8+m*.2+a0*14+pal*8,w0*.3+m*.7+a0*33+pal*5,m*.93+M[f+1]*.07+a0*28-up*6+pal*3],[26,25,19],n=16,fine=4)] if f<3 else [])
    parts += [tube([wrist+mix3(30,34,18),wrist+mix3(120,72,24),wrist+mix3(230,106,16)],[34,40,30],n=20,fine=5),tube([wrist+mix3(26,-30,18),knots[4][0]*.45+knots[4][1]*.55+mix3(6,6,-14),knots[4][1]-mix3(4,0,10)],[40,54,36],n=22,fine=5),tube([wrist+mix3(130,-20,10),wrist+mix3(230,-14,10),M[0]-up*30+pal*6],[38,34,28],n=18,fine=4)]      # the heel of the hand, the ball of the thumb, the flesh between
    parts += [ball(M[f]-pal*9,THICK[f]*.93,1.,20) for f in range(4)]; parts += [tube([wrist-up*34,wrist-up*6,wrist+up*30],[40,49,50],n=28,fine=6)]      # no arm: only the hand, as in the picture (owner, 2026-12-13)
    P = np.concatenate([p for p,_ in parts]); o = np.cumsum([0]+[len(p) for p,_ in parts[:-1]]); T = np.concatenate([t+k for (_,t),k in zip(parts,o)]); V,F = change(P,T,'REMESH',mode='VOXEL',voxel_size=4.6); V,F = change(V,F,'SMOOTH',factor=.55,iterations=7); F = out_(V-V.mean(0),F)[1]; tree = BVHTree.FromPolygons(V.tolist(),F.tolist()); skinN = normals(V,F); out = []
    # which bone each point of the skin hangs on, and how far along it: below the knuckles that runs on into the palm, where nothing bends
    def hang(P):
        w = np.full((5,len(P)),-99.); q = np.full((5,len(P)),1e9)
        for f in range(5): L = np.concatenate([line(f,np.array([-130.,-60,-20])),line(f,np.linspace(0,reach[f][-1],26))]); v,b = along(P,L); w[f] = v-np.linalg.norm(L[0]-line(f,0.)[0]) if f<9 else v; q[f] = b/THICK[f]
        j = q.argmin(0); w1 = w[j,np.arange(len(P))]; return j,np.where(w1<-58,-58,w1)
    def place(P): j,w = hang(P); wr = (P-wrist)@up; low = wr<10; return np.where(low,5,j),np.where(low,high(P),w)
    MIDL = [np.concatenate([line(f,np.linspace(-60,reach[f][-1],14))]) for f in range(5)]+[arm]
    def add(part,col,N=None,j=None,w=None):
        P,T = part
        if j is None: j,w = place(P); g = int(np.bincount(j.astype(int)).argmax()); w = np.where(j==g,w,np.where(g==5,1.,-58.) if g==5 or (w[j==g].min()<-30) else np.median(w[j==g])); j = np.full(len(P),g)
        # its grain comes from the spot in the picture its stuff was taken from, never from whatever lies behind it there
        o = pile.stuff[col]; n1 = normals(P,T) if N is None else N; wave = lambda x: np.arcsin(np.sin(x))/1.5708; up1 = (P-wrist)@up; x1 = (P-wrist)@a0+.6*((P-wrist)@pal); out.append((P,T,np.c_[o[0]+15*wave(x1*.035),o[1]+15*wave(up1*.035)],10+col,w,np.asarray(j)/8,N))
    def split(V,F,g):      # cuts the net cleanly where g passes through nothing
        new,ix = [],{}; T = []
        def cross1(a,b):
            k = (min(a,b),max(a,b))
            if k not in ix: t = g[a]/(g[a]-g[b]); ix[k] = len(V)+len(new); new.append(V[a]+(V[b]-V[a])*t)
            return ix[k]
        pos = g>0; n = pos[F].sum(1); keep1 = F[(n==0)|(n==3)].tolist()
        for a,b,c in F[(n==1)|(n==2)]:
            while pos[a]==pos[b] or pos[a]==pos[c]: a,b,c = b,c,a
            p,q = cross1(a,b),cross1(a,c); T += [[a,p,q],[p,b,c],[p,c,q]]
        return np.r_[V,np.array(new).reshape(-1,3)],np.array(keep1+T)
    cuff = lambda P: high(P)-.93
    skinN = normals(V,F)
    # one skin, cut into the stuffs the picture has there
    cen = V[F].mean(1); cj,cw = place(cen); R = reach; mat = np.full(len(F),NAVY)
    for f in range(5):
        m = cj==f; w = cw; r = R[f]
        if f<4: mat[m&(w>14)] = NAVY if f else ORANGE; mat[m&(w>r[1]-24)] = (RED,RED,ORANGE,WOOD)[f]; mat[m&(w>r[1]+20)] = (ORANGE,AMBER,AMBER,AMBER)[f]
        else: mat[m] = AMBER
    palmy = (cj<4)&(cw<12)|(cj==4)&(cw<20); mat[palmy] = AMBER; mat[(cj==5)] = ORANGE; 
    vj,vw = place(V)
    for c in np.unique(mat): t = F[mat==c]; used = np.unique(t); ix = np.full(len(V),-1); ix[used] = np.arange(len(used)); add((V[used],ix[t]),int(c),skinN[used],vj[used],vw[used])
    def on(c,d,lift=0.):      # from inside, outwards, to the skin
        h = tree.ray_cast(list(c),list(unit(d))); return None if h[0] is None else np.array(h[0])+unit(d)*lift
    def lay(pts,r,col,n=6,fine=2,taper=True,**kw):
        p = [q for q in pts if q is not None]
        if len(p)<3: return
        p = np.array(p); rr = np.full(len(p),float(r)); 
        if taper: rr[0] *= .35; rr[-1] *= .35
        add(tube(p,rr,n=n,fine=fine),col,**kw)
    def spotf(f,s,ph,lift=0.): c,t,a,p = frame(f,s); d = a[0]*np.sin(ph)-p[0]*np.cos(ph); return on(c[0],d,lift)      # ph 0: the back of the finger; +-pi: its pad
    def hoop(f,s,r,col,lean=0.,k=30): add(tube([spotf(f,s+lean*np.cos(x),x,r*.15) for x in np.linspace(0,2*np.pi,k+1)],[r]*(k+1),n=8,fine=1,cap=False),col)
    def disc(c,d,R1,col1=GOLD,col2=CYAN):      # a ring and a boss let into the skin
        d = unit(d); u = unit(np.cross([0,1,0.1],d)); v = np.cross(d,u)
        for R2,r2,up1,col in ((1.,.17,.04,col1),(.58,.13,.10,STEEL)): add(tube([c+(u*np.cos(x)+v*np.sin(x))*R1*R2+d*up1*R1 for x in np.linspace(0,2*np.pi,25)],[R1*r2]*25,n=8,fine=1,cap=False),col)
        q = ball((0,0,0),R1*.40,.55,12); add((c+d*R1*.05+q[0]@np.stack([u,v,d]),q[1]),col2)
    for f in range(5):
        r = R[f]; k = THICK[f]; first = f==0; J1,J2 = r[1],r[2]; e = r[3]+6; nail = (e-k*.98,e-k*.02); W1 = .98
        # the nail: a curved plate, rooted in a fold of skin
        S0,S1 = e-k*1.28,e+1.; G = np.linspace(0,1,13); H1 = np.linspace(-1,1,15); P1 = []; L0 = []
        c9,t9,a9,p9 = frame(f,e-k*.75); wi,ba,_ = girth(f,np.array([e-k*.95])); wi,ba = wi[0],ba[0]
        for g in G:
            s1 = S0+(S1-S0)*g; wid = .74*wi*np.sqrt(max(1-max(0,(.30-g)/.30)**2.2,.06))*np.sqrt(max(1-max(0,(g-.80)/.215)**2.4,.05)); c1 = c9[0]+t9[0]*(s1-(e-k*.75))
            for h in H1: x = h*wid; y = ba*np.sqrt(max(1-(x/(wi*1.06))**2,0))*(1-.10*max(g-.2,0))+2.6-1.2*h*h-2.2*(1-ss(0,.2,g)); P1.append(c1+a9[0]*x-p9[0]*y)
        P1 = np.array(P1); nh = len(H1); under = P1+p9[0]*5; T1 = []
        for i in range(len(G)-1):
            for j in range(nh-1): q = i*nh+j; T1 += [[q,q+1,q+nh+1],[q,q+nh+1,q+nh]]
        T1 = np.array(T1); nn = normals(P1,T1); T1 = T1 if (nn.mean(0)@-p9[0])>0 else T1[:,::-1]; edge = [j for j in range(nh)]+[i*nh+nh-1 for i in range(1,len(G))]+[(len(G)-1)*nh+j for j in range(nh-2,-1,-1)]+[i*nh for i in range(len(G)-2,0,-1)]; n0 = len(P1); ne = len(edge); skirt = P1[edge]+p9[0]*6; Pn = np.r_[P1,P1[edge],skirt]; Ts = np.array([t for i in range(ne) for t in ([n0+i,n0+(i+1)%ne,n0+ne+(i+1)%ne],[n0+i,n0+ne+(i+1)%ne,n0+ne+i])]); ns = normals(Pn,Ts)[n0:n0+ne]; cen1 = P1.mean(0); Ts = Ts if ((P1[edge]-cen1)*ns).sum()>0 else Ts[:,::-1]; add((Pn,np.r_[T1,Ts]),CREAM)
        rim = [P1[i*nh]-a9[0]*1.5 for i in range(9,-1,-1)]+[P1[j]-t9[0]*1.5 for j in range(1,nh-1)]+[P1[i*nh+nh-1]+a9[0]*1.5 for i in range(0,10)]; lay([q+p9[0]*1. for q in rim],2.3,(ORANGE,AMBER,AMBER,AMBER,AMBER)[f],n=7)
        # folds over the knuckles, and the fine grain of the skin
        for J,w1 in ((J1,1.),(J2,.8)):
            for o1 in (-13,-6.5,0,6.5,13): lay([spotf(f,J+o1*w1+(4*np.sign(o1)+o1*.28)*np.cos(x*1.25)*w1-o1*.3,x,.1) for x in np.linspace(-1.05,1.05,11)*(1-.015*abs(o1))],1.9*w1,(RED if f<2 else WOOD) if f else RED)
            for o1 in (-5,5): lay([spotf(f,J+o1,np.pi+x,-.2) for x in np.linspace(-.95,.95,9)],1.3,WOOD)
        for x in np.linspace(-np.pi,np.pi,17)[:-1]:
            if abs(x)<.75: lo1,hi1 = J2+13,S0-6
            else: lo1,hi1 = J2+9,e-k*(.42-.10*np.cos(x))
            if hi1-lo1>12: lay([spotf(f,s1,x+.05*np.sin(s1*.09+f),.0) for s1 in np.linspace(lo1,hi1,7)],1.15,WOOD,n=5)
            if f!=0 and f<4 or f==4: lay([spotf(f,s1,x+.05*np.sin(s1*.08+f),.0) for s1 in np.linspace(J1+24,J2-18,7)],1.15,WOOD,n=5)
        # metalwork on the first bone: slim rods let into the skin between two bands
        if f<4:
            hoop(f,13,4.2,RED); s0,s9 = (34,J1-32); hoop(f,s0,2.6,GOLD); hoop(f,s9,2.6,GOLD); hoop(f,J1+22,1.9,GOLD); hoop(f,J1-25,1.6,WOOD)
            for q,x in enumerate(np.linspace(-np.pi,np.pi,17)[:-1]): lay([spotf(f,s1,x,.3) for s1 in np.linspace(s0+3,s9-3,8)],(3.4,2.3)[q%2],(STEEL,AMBER if q%4==1 else STEEL)[q%2] if f else (AMBER,WOOD)[q%2],n=7)
            disc(spotf(f,J1,0,-.6),-frame(f,J1)[3][0],k*.30); disc(on(M[f],-pal,-.8),-pal,k*.50)
        else: hoop(4,J1+14,2.2,GOLD); hoop(4,J1-16,2.2,GOLD); disc(spotf(4,J1,0,-.6),-frame(4,J1)[3][0],k*.28)
    # the back of the hand: a sinew to every knuckle, fine cables between
    for f in range(4):
        for o1,r1,col in ((0,6.,NAVY),(-11,2.6,RED),(11,2.6,RED),(22,2.2,WOOD),(-22,2.2,WOOD)):
            pts = []
            for q in np.linspace(.0,.90,15): c = (wrist+a0*(f-1.5)*21)*(1-q)+M[f]*q+a0*o1*(.45+.55*q)*(1+.25*np.sin(q*9+o1+f)); pts.append(on(c,-pal,r1*.1))
            lay(pts,r1,col,n=8)
    # the palm and the sides of the hand: carved lines that flow from the wrist to the fingers and part round the ball of the thumb
    for k in range(34):
        x = -1.35+2.7*k/33; pts = []
        for q in np.linspace(.03,.93,20):
            c = wrist*(1-q)+(M[1]*.5+M[2]*.5)*q+a0*(58+52*q)*x+a0*9*np.sin(q*7+k*.55)-a0*26*np.exp(-((q-.35)/.2)**2)*np.sign(x+.35)*np.exp(-abs(x+.35)*1.6); h1 = tree.ray_cast(list(c+pal*150),list(-pal)); pts.append(None if h1[0] is None or np.array(h1[1])@pal<.12 or place(np.array(h1[0])[None])[0][0]==4 else np.array(h1[0]))
        run = []
        for p1 in pts+[None]:
            if p1 is not None and (not run or np.linalg.norm(p1-run[-1])<48): run.append(p1)
            else: lay(run,(1.9,1.3)[k%2],(WOOD,RED)[k%3==0],n=5); run = [p1] if p1 is not None else []
    # the outer edge of the hand, below the little finger: rings that widen from its middle, like the grain round a knot in wood
    hc = wrist+mix3(125,75,12)
    for side in (unit(a0*.9-pal*.45),unit(a0*.75+pal*.65)):
        u = unit(up-(up@side)*side); v = np.cross(side,u)
        for q in range(9):
            R1 = 9+q*12.5; pts = []
            for x in np.linspace(0,2*np.pi,45):
                h1 = tree.ray_cast(list(hc+side*120+(u*np.cos(x)*1.75+v*np.sin(x)*.62)*R1*(1+.05*np.sin(x*3+q))),list(-side)); pts.append(None if h1[0] is None or np.array(h1[1])@side<.30 or place(np.array(h1[0])[None])[0][0]==4 else np.array(h1[0]))
            run = []
            for p1 in pts+[None]:
                if p1 is not None and (not run or np.linalg.norm(p1-run[-1])<40): run.append(p1)
                else: lay(run,(1.9,1.3)[q%2],(WOOD,RED)[q%2],n=5); run = [p1] if p1 is not None else []
    # the ball of the thumb: rings round its middle, as in the picture
    tc = knots[4][0]*.5+knots[4][1]*.5; td = unit(pal*.35+a0*.75-up*.25); u = unit(np.cross(up,td)); v = np.cross(td,u)
    for side in (td,unit(-a0*.8+pal*.3)):
        u = unit(np.cross(up,side)); v = np.cross(side,u)
        for q,R1 in enumerate((10,19,29,40,52)):
            pts = [on(tc,side*60+(u*np.cos(x)*.9+v*np.sin(x)*1.25)*R1*1.15,.2) for x in np.linspace(0,2*np.pi,29)]; add(tube(pts,[(2.6,1.7)[q%2]]*29,n=7,fine=1,cap=False),(WOOD,RED)[q%2]) if all(p is not None for p in pts) else None
        disc(on(tc,side,-.5),side,8)
    for o1,r1,col in ((18,6,RED),(5,9,WOOD),(-9,6,GOLD),(-22,7,RED)):      # the cuff
        c = wrist+up*o1; pts = [on(c,a0*np.cos(x)+pal*np.sin(x),r1*.2) for x in np.linspace(0,2*np.pi,37)]; P1,T1 = tube(pts,[r1]*37,n=10,fine=1,cap=False); add((P1,T1),col,None,np.full(len(P1),5),high(P1))
    for k in range(17):      # thin strands that trail from the wrist and lose themselves among the hoses of the wall
        an = (k*7%17)/17*2*np.pi; side1 = a0*np.cos(an)+pal*np.sin(an); st = wrist-up*20+side1*(34 if k%3 else 22); x1 = 330+np.cos(an)*190+45*np.sin(k*2.3); e2 = true(pose.inn(foot([(x1,1505+120*abs(np.sin(k*1.7)))])*1.04))[0]/pose.s; m1 = st-up*(62+18*np.sin(k*3.1))+side1*(16+10*np.sin(k)); pts = [st,st-up*26+side1*4,m1,m1*.5+e2*.5-up*22*np.sin(k*1.3),e2]; P1,T1 = tube(pts,np.array([8.5,8,6.5,5.5,4.5])*(1.,.72,.86)[k%3],n=8,fine=7,ribs=(0,13,0)[k%3]); f1 = along(P1,np.array(pts)); f1 = f1[0]/np.linalg.norm(np.diff(pts,axis=0),axis=1).sum(); add((P1,T1),(NAVY,CYAN,STEEL,DARK,WOOD)[k%5],None,np.full(len(P1),5),float(high(st[None])[0])*(1-ss(.02,1,f1)))
    print('HANDS triangles each',sum(len(o[1]) for o in out)); pile.hand = out
    for i in (9,10):
        for P,T,u,kind,w,j,N in out: part = (P,T) if i==9 else flip((P,T)); N1 = None if N is None else N*(1 if i==9 else np.array([-1,1,1])); j = np.broadcast_to(np.asarray(j,float),len(P)); pile.add(part,i,u,kind,np.where(j>4.5/8,w,w*pose.s),j,N1)
    m = Pose((0,0,0),pose.s,pose.A*np.array([-1,1,1])); pile.bones = [(L*pose.s).tolist() for L in knots]; pile.reach = [(q*pose.s).tolist() for q in reach]; pile.flex = [a.tolist() for a in axes]; pile.elbow,pile.wrist = (arm[0]*pose.s).tolist(),(wrist*pose.s).tolist(); print('HANDS size',round(pose.s*1000,3),'points',sum(len(o[0]) for o in out)); return [pose,m]
def shade(P,T,N):      # how much of the open each point sees
    tree = BVHTree.FromPolygons(P.tolist(),T.tolist()); g = (np.arange(16)+.5)/16; th = np.arccos(1-g*.92); ph = np.arange(16)*2.39996; d = np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],-1); u = unit(np.cross(N,np.array([.31,.83,.46]))); v = np.cross(N,u); out = np.zeros(len(P)); O = P+N*.008; cast = tree.ray_cast
    for i in range(len(P)): D1 = d[:,:1]*u[i]+d[:,1:2]*v[i]+d[:,2:]*N[i]; o = O[i].tolist(); out[i] = sum(1. if (h:=cast(o,x,.38))[0] is None else h[3]/.38*.8 for x in D1.tolist())/16
    return out
def build(A,outline,ao=True):      # A: the picture
    pile = Pile(); pile.atlas = []; g,lift,hinge,gape = giant(pile,A); poses = [g]+small(pile,A,.5)+hand(pile,A,outline); P,N,T,U,I,W,J,K = [np.concatenate(v) for v in (pile.P,pile.N,pile.T,pile.U,pile.I,pile.W,pile.J,pile.K)]; S = np.ones(len(P)); lid = (K==0)|(K==2)|(K==3)|(K==4)
    if ao:
        for i in range(11): m = (I==i); solid = m&(K!=5)&((K<6)|(K>9)); t = T[solid[T].all(1)]; ix = -np.ones(len(P),int); ix[m] = np.arange(m.sum()); k1 = poses[i].s/g.s*1.6 if i>8 else 1.; own = m&((K<7)|(K>9)); S[own] = shade(P[own]*k1,(np.cumsum(own)-1)[T[solid[T].all(1)]],N[own]); kd = KDTree(int(own.sum())); io = np.where(own)[0]; [kd.insert(P[q],n1) for n1,q in enumerate(io)]; kd.balance(); ic = np.where(m&((K==7)|(K==8)))[0]; nb = io[[kd.find(P[q])[1] for q in ic]] if len(ic) else ic; S[ic] = S[nb]*(.42+.58*ss(-.35,.75,(N[ic]*N[nb]).sum(1)))      # a cord lies in its own shadow below
    # one sheet for all the skins: the giant's, the openwork under it (with holes), the four small ones beside it
    H2 = 1180+4+170; sheet = np.zeros((H2,1280+4+440,4)); sheet[...,3] = 1; sheet[:1180,:1280,:3] = pile.atlas[0]; sheet[1184:1354,:560] = pile.atlas[1]; box4 = [(0,0,1280,1180),(0,1184,560,170)]+[(1284,k*(1180//4)+k*0,440,290) for k in range(4)]
    for k in range(4): a = pile.atlas[2+k]; y = np.linspace(0,419,290); i = y.astype(int); f = (y-i)[:,None,None]; a = a[i]*(1-f)+a[np.minimum(i+1,419)]*f; x,y,w,h = box4[2+k]; sheet[y:y+h,x:x+w,:3] = a
    uv = np.zeros((len(P),2)); pic1 = (K==3)|(K==2)|(K==1)|(K==4)|(K==5)|(K==7)|(K>9); uv[pic1] = np.c_[U[pic1,0]/1600,U[pic1,1]/1600]
    for q,(x,y,w,h) in enumerate(box4): m = (((K==0)|(K==8))&((I==0) if q==0 else ((I+1)//2==q-1)&(I>0)&(I<9))) if q!=1 else K==6; uv[m] = np.c_[(x+1+U[m,0]*(w-2))/sheet.shape[1],(y+1+U[m,1]*(h-2))/H2]
    s = np.array([p.s for p in poses])[I]; return dict(P=P*s[:,None],N=N,T=T,U=uv,I=I,W=W,J=J,K=K,S=S,sheet=sheet,poses=poses,lift=lift,hinge=[h*g.s for h in hinge],gape=gape,bones=pile.bones,reach=pile.reach,flex=pile.flex,elbow=pile.elbow,wrist=pile.wrist,stuff=pile.stuff)

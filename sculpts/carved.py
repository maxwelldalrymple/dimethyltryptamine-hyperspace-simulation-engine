# What the five are carved with: solid parts on their skin and heads (owner, 2026-12-14: "upgrade these five"). blender -b --python carved.py [-- look her,isis]
# Every part is a real solid with a root on the skin; three skin points carry it, so it goes along with every muscle (carved.js).
import numpy as np, json, gzip, os, sys
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read())
get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
stat = get('stat'); kind = stat[:,0]; TRI = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); TRI = TRI[((kind[TRI]==0)|(kind[TRI]==1)).all(1)&(stat[TRI][:,:,2]<128).all(1)]; TRI = TRI[(TRI[:,0]!=TRI[:,1])&(TRI[:,1]!=TRI[:,2])&(TRI[:,0]!=TRI[:,2])]
unit = lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); ss = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); A3 = np.array; MV = D['moving']; MOVES = np.zeros(D['points'],bool); MOVES[:MV] = np.linalg.norm(get('muscle').reshape(-1,MV,3)/32767*.5,axis=2).max(0)>.012
def rgb(h): return (A3([int(h[i:i+2],16) for i in (0,2,4)])/255.)**2.2

class Body:
    def __init__(s,who,lv):
        s.who,s.lv,s.fine = who,lv,lv==0; s.P = get('pos_'+who)[:,:3]/32767*6.; s.tree = BVHTree.FromPolygons(s.P.tolist(),TRI.tolist()); s.rng = np.random.default_rng(7); s.out = []; s.n = 0; s.F = []; p = D['people'][who]; s.eye = A3(p['eye'][0]); s.mouth = A3(p['mouth'])
        a,b,c = (s.P[TRI[:,i]] for i in range(3)); s.cr = np.cross(b-a,c-a); s.ar = np.linalg.norm(s.cr,axis=1)
    def near(s,q): c,n,i,d = s.tree.find_nearest(q.tolist()); n = A3(n); c = A3(c); return c,(n if n@(c-A3([0,min(max(c[1],-.4),.2) if c[1]>-1 else -2.2,-.2]))>0 else -n),i
    def ray(s,o,d): h = s.tree.ray_cast((o).tolist(),unit(d).tolist()); return (A3(h[0]),A3(h[1])) if h[0] else (None,None)
    def face(s,x,y,h=0.): q,n = s.ray(A3([x,y,3.]),A3([0,0,-1.])); n = n if n[2]>0 else -n; return q+n*h,n      # the skin as seen from the front
    def round(s,a,y,h=0.): d = A3([np.sin(a),0,np.cos(a)]); c = A3([0,y,-.25]); q,n = s.ray(c+d*4,-d); n = n if n@d>0 else -n; return q+n*h,n      # at this angle from the front, at this height
    def top(s,a,e,h=0.):      # over the skull: a round it from the front, e up from level
        d = A3([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); c = A3([0,.12,-.2]); q,n = s.ray(c+d*4,-d); n = n if n@d>0 else -n; return q+n*h,n
    def slope(s,a,m=90):      # from the neck out over the shoulder, in even steps: the line of a collar
        L = []; d = A3([np.sin(a),0,np.cos(a)]); c = A3([0,-1.72,-.18])
        for e in np.linspace(1.25,-.35,m):
            v = d*np.cos(e)+A3([0,np.sin(e),0]); q,n = s.ray(c+v*4,-v)
            if q is not None: L.append(np.r_[q,n if n@v>0 else -n])
        L = A3(L); return L
    # --- putting a part down
    def add(s,V,T,root,col,gloss=.6,h=1.,u=0.,ph=None,sway=0.,axis=None,glow=0.,rigid=False,mirror=True,ribs=0.):
        V = np.asarray(V,float); T = np.asarray(T,int).reshape(-1,3); m = len(V); full = lambda x,k=None: np.broadcast_to(np.asarray(x,float),(m,) if k is None else (m,k)).copy()
        root = full(root,3); col = full(col,3); gloss,h,u,sway,glow,ribs = map(full,(gloss,h,u,sway,glow,ribs)); ph = s.rng.random() if ph is None else ph; ax = full([0,1,0] if axis is None else axis,3)
        N = np.zeros((m,3)); c = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); [np.add.at(N,T[:,i],c) for i in range(3)]; N = unit(N)
        ids = np.zeros((m,3),int); W = np.zeros((m,3)); jaw = np.zeros(m); mv = np.zeros(m); seen = {}
        for i in range(m):
            k = tuple(np.round(root[i],4))
            if k not in seen:
                q,n,f = s.tree.find_nearest(list(k))[:3]; t = TRI[f]; a,b,c1 = s.P[t]; w = np.linalg.lstsq(np.r_[A3([a,b,c1]).T,[[1,1,1]]],np.r_[A3(q),1],rcond=None)[0]; w = np.clip(w,0,1); w /= w.sum(); seen[k] = (t,w,(stat[t][:,1]/255.)@w,1. if MOVES[t].any() else 0.)
            ids[i],W[i],jaw[i],mv[i] = seen[k]
        if rigid: mv[:] = 0; jaw[:] = 0
        row = np.c_[V,root,N,unit(ax),col,gloss,h,u,np.full(m,ph),sway,glow,ids,W[:,:2],jaw,mv,np.full(m,1. if rigid else 0.),ribs]; s.out.append(row); s.F.append(T+s.n); s.n += m
        if mirror:
            M = row.copy(); M[:,[0,3,6,9]] *= -1; M[:,9:12] *= -1; s.mirrored(M); s.out.append(M); s.F.append(T[:,::-1]+s.n); s.n += m
    def mirrored(s,M):      # the other side hangs on its own skin points
        seen = {}
        for i in range(len(M)):
            k = tuple(np.round(M[i,3:6],4))
            if k not in seen:
                q,n,f = s.tree.find_nearest(list(k))[:3]; t = TRI[f]; w = np.linalg.lstsq(np.r_[A3(s.P[t]).T,[[1,1,1]]],np.r_[A3(q),1],rcond=None)[0]; w = np.clip(w,0,1); seen[k] = (t,w/w.sum())
            M[i,21:24],w = seen[k]; M[i,24:26] = w[:2]
    # --- the parts
    def tube(s,Q,N,r,col,sides=6,flat=.8,sink=.25,step=.02,ribs=0.,twist=0.,ends=(.25,.25),root=None,col2=None,**k):
        Q = np.asarray(Q,float); N = np.broadcast_to(np.asarray(N,float),Q.shape); L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; step = max(step,.02)*((1,3.2,9.)[s.lv]) if s.lv else step; n = max(3,int(L[-1]/step)+1); g = np.linspace(0,L[-1],n); it = lambda X: np.stack([np.interp(g,L,X[:,j]) for j in range(X.shape[1])],1)
        R = np.interp(g,L,np.broadcast_to(np.asarray(r,float),L.shape) if np.ndim(r) else np.full(len(L),float(r))); f = g/L[-1]; R = R*np.clip(np.sqrt(np.clip(f/max(ends[0],1e-3),0,1)),.05,1)*np.clip(np.sqrt(np.clip((1-f)/max(ends[1],1e-3),0,1)),.05,1)
        Q1,N1 = it(Q),unit(it(N)); T = unit(np.gradient(Q1,axis=0)); N1 = unit(N1-T*(N1*T).sum(1)[:,None]); B = np.cross(T,N1); rt = Q1 if root is None else it(np.broadcast_to(root,Q.shape)); sides = sides if s.fine else 3 if sides<9 else 6-s.lv; V = []; C = []; Hh = []
        for j in range(sides):
            a = j/sides*2*np.pi+twist*g*(1 if s.fine else 0)+(np.pi/6 if sides==3 else 0); ca,sa = np.cos(a),np.sin(a); V.append(Q1+(B*(R*sa)[...,None] if np.ndim(sa) else B*(R*sa)[:,None])+N1*((R*flat*ca+R*flat*(1-2*sink)))[:,None]); Hh.append(np.broadcast_to((ca+1)/2,(n,))); c0 = np.broadcast_to(col,(n,3)) if np.ndim(col)==1 else it(np.asarray(col)); C.append(c0 if col2 is None else np.where((np.floor(g/(abs(ribs) or .06)).astype(int)%2)[:,None]==0,c0,col2))
        V = np.stack(V,1).reshape(-1,3); C = np.stack(C,1).reshape(-1,3); Hh = np.stack(Hh,1).reshape(-1); i = np.arange(n-1)[:,None]*sides+np.arange(sides)[None]; i2 = np.arange(n-1)[:,None]*sides+(np.arange(sides)[None]+1)%sides; Tt = np.concatenate([np.stack([i,i2,i+sides],-1).reshape(-1,3),np.stack([i2,i2+sides,i+sides],-1).reshape(-1,3)])
        c = Tt[0]; nn = np.cross(V[c[1]]-V[c[0]],V[c[2]]-V[c[0]]); mid = V[:sides].mean(0)
        e = V[Tt].mean(1)-np.repeat(Q1,sides,0).reshape(-1,3)[Tt[:,0]]-np.repeat(N1*(R*flat*(1-2*sink))[:,None],sides,0)[Tt[:,0]]; cr = np.cross(V[Tt[:,1]]-V[Tt[:,0]],V[Tt[:,2]]-V[Tt[:,0]])
        if (cr*e).sum()<0: Tt = Tt[:,::-1]
        s.add(V,Tt,np.repeat(rt,sides,0),C,h=Hh,u=np.repeat(g,sides),axis=np.repeat(T,sides,0),ribs=(1./abs(ribs) if ribs else 0.),**{**k,'sway':np.repeat(np.interp(f,np.linspace(0,1,len(k['sway'])),k['sway']),sides) if np.ndim(k.get('sway',0.)) else k.get('sway',0.)})
    def bead(s,q,n,r,col,tall=.8,long=1.,along=None,**k):      # a ball, drop or shell; tall: how far it stands out; long: how long it is
        if s.lv==2 and r*max(long,1)<.045: return
        n = unit(A3(n)); t = unit((A3([0,1,0]) if along is None else A3(along))-n*(n@(A3([0,1,0]) if along is None else A3(along)))); b = np.cross(t,n); nu,nv = (((9,5) if r>.019 else (7,4)) if s.fine else (5,3) if s.lv==1 else (4,2)); V = [q+n*r*tall]; hh = [1.]
        for i in range(1,nv):
            e = np.pi/2*(1-i/(nv-1)*1.25)
            for j in range(nu): a = j/nu*2*np.pi; V.append(q+(t*np.cos(a)*long+b*np.sin(a))*r*np.cos(e)+n*r*tall*np.sin(e)); hh.append(max(np.sin(e),0))
        T = [[0,1+j,1+(j+1)%nu] for j in range(nu)]
        for i in range(nv-2):
            for j in range(nu): a = 1+i*nu+j; c = 1+i*nu+(j+1)%nu; T += [[a,a+nu,c],[c,a+nu,c+nu]]
        V = A3(V); T = A3(T); cr = np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]])
        if cr@n<0: T = T[:,::-1]
        s.add(V,T,q,col,h=hh,axis=t,**k)
    def plate(s,q,n,d,L,wide,col,lift=.2,curl=.15,tip=.9,keel=.25,edge=None,nu=9,nv=5,root=None,point=.8,**k):      # a scale, a feather, a petal: from its root it lies along d
        n = unit(A3(n)); d = unit(A3(d)-n*(n@A3(d))); d = unit(d*np.cos(lift)+n*np.sin(lift)); n = unit(n-d*(n@d)); b = np.cross(d,n); nu,nv = (nu,nv) if s.fine else (4,3) if s.lv==1 else (3,2); V = []; C = []; U = []; hh = []
        for i in range(nu):
            f = i/(nu-1); w = wide*(np.sin(np.pi*min(f**point*tip+.12*(1-f),1))**.7) if f<1 else wide*.05
            for j in range(nv): v = j/(nv-1)*2-1; V.append(q+d*f*L+b*v*w+n*(-abs(v)**1.5*w*keel+curl*L*np.sin(np.pi*f*.9)*.4-curl*L*f*f*.5)); e = max(abs(v),0)**3 if s.lv==0 else .35*abs(v); C.append(A3(col)*(1-e)+A3(edge)*e if edge is not None else A3(col)); U.append(f); hh.append(.25+.75*f*(1-.4*abs(v)))
        T = [];
        for i in range(nu-1):
            for j in range(nv-1): a = i*nv+j; T += [[a,a+1,a+nv],[a+1,a+nv+1,a+nv]]
        V = A3(V); T = A3(T); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]).sum(0)
        if cr@n<0: T = T[:,::-1]
        s.add(V,T,q if root is None else root,C,h=hh,u=A3(U)*L,axis=b,**{'sway':A3(U)**2*.5,**k})
    # --- lines that wind over the skin: rings and spirals round many middles, meeting one another like the grain in agate
    def agate(s,keep,mids,pitch,r,col,arms=1,h=.0,least=.14,mirror=True,col2=None,**k):
        X = s.P; T = TRI[keep(X[TRI].mean(1))]
        for _ in range(2):      # finer triangles, so the lines run smoothly
            a,b,c = T[:,0],T[:,1],T[:,2]; n0 = len(X); E = np.sort(np.concatenate([np.c_[a,b],np.c_[b,c],np.c_[c,a]]),1); U,inv = np.unique(E,axis=0,return_inverse=True); inv = inv.reshape(-1); X = np.r_[X,(X[U[:,0]]+X[U[:,1]])/2]; m = len(T); ab,bc,ca = n0+inv[:m],n0+inv[m:2*m],n0+inv[2*m:]; T = np.concatenate([np.c_[a,ab,ca],np.c_[ab,b,bc],np.c_[ca,bc,c],np.c_[ab,bc,ca]])
        M = A3([m[0] for m in mids]); Nn = A3([unit(A3(m[1])) for m in mids]); big = A3([m[2] if len(m)>2 else 1. for m in mids]); ce = X[T].mean(1); dd = np.linalg.norm(ce[:,None]-M[None],axis=2)/big[None]; own = dd.argmin(1); V = X[T]-M[own][:,None]; n = Nn[own]; t = unit(np.cross(n,A3([.3,1,.2]))); b = np.cross(n,t); rr = np.linalg.norm(V,axis=2); th = np.arctan2((V*b[:,None]).sum(2),(V*t[:,None]).sum(2)); th = th-np.round((th-th[:,:1])/(2*np.pi))*2*np.pi; hand = np.where(own%2==0,1,-1); f = rr/pitch+hand[:,None]*arms*th/(2*np.pi)
        seg = {}; pts = {}
        for q in range(len(T)):
            lo,hi = f[q].min(),f[q].max(); lv = np.ceil(lo)
            if lv>=hi or hi-lo>1.5: continue
            e = []
            for i in range(3):
                a,b1 = f[q,i],f[q,(i+1)%3]
                if (a<lv)!=(b1<lv): u = (lv-a)/(b1-a); key = (min(T[q,i],T[q,(i+1)%3]),max(T[q,i],T[q,(i+1)%3]),own[q]); pts[key] = X[T[q,i]]*(1-u)+X[T[q,(i+1)%3]]*u; e.append(key)
            if len(e)==2: seg.setdefault(e[0],[]).append(e[1]); seg.setdefault(e[1],[]).append(e[0])
        used = set(); lines = []
        for st in sorted(seg,key=lambda x: len(seg[x])):
            if st in used: continue
            path = [st]; used.add(st)
            while True:
                nx = [y for y in seg[path[-1]] if y not in used]
                if not nx: break
                path.append(nx[0]); used.add(nx[0])
            if len(path)>4: lines.append(A3([pts[p] for p in path]))
        tot = 0.
        for Q in lines:
            L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
            if L[-1]<least or (mirror and Q[:,0].mean()<0): continue
            g = np.linspace(0,L[-1],max(4,int(L[-1]/.018))); Q = np.stack([np.interp(g,L,Q[:,j]) for j in range(3)],1)
            for _ in range(5): Q[1:-1] = .5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
            R = [s.near(q) for q in Q]; Q = A3([x[0] for x in R]); N = A3([x[1] for x in R])
            for _ in range(3): N[1:-1] = .5*N[1:-1]+.25*(N[:-2]+N[2:])
            tot += L[-1]; e = min(.5,.06/L[-1]); i = len(used)+int(1000*Q[0,1]); c = col if col2 is None or (i%3) else col2; s.tube(Q+N*h,N,r*(1.+.25*np.sin(g*9+Q[0,0]*40)),c,ends=(e,e),root=Q,mirror=mirror,**k)
        return tot
    def spread(s,keep,gap,most=4000):      # places evenly over a part of the skin
        M = 40000; r = s.rng; t = r.choice(len(TRI),M,p=s.ar/s.ar.sum()); u = r.random((M,2)); u = np.where(u.sum(1,keepdims=True)>1,1-u,u); X = np.einsum('ij,ijk->ik',np.c_[1-u.sum(1),u],s.P[TRI[t]]); X = X[keep(X)]; got = []
        for x in X:
            if len(got)>=most: break
            if not got or (np.linalg.norm(A3(got)-x,axis=1)>(gap(x) if callable(gap) else gap)).all(): got.append(x)
        return got

def flow(B,q,d): c,n,i = B.near(q); return c,n,unit(A3(d)-n*(n@A3(d)))
def along(B,pts,h=0.,smooth=4,n=60):      # a line through these points, laid on the skin
    P = A3(pts,float); t = np.linspace(0,len(P)-1,n); i = np.clip(t.astype(int),0,len(P)-2); f = (t-i)[:,None]; a = P[np.clip(i-1,0,None)]; b = P[i]; c = P[i+1]; d = P[np.clip(i+2,None,len(P)-1)]; Q = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3); R = [B.near(q) for q in Q]; Q = A3([r[0] for r in R]); N = A3([r[1] for r in R])
    for _ in range(smooth): N[1:-1] = .5*N[1:-1]+.25*(N[:-2]+N[2:]); Q[1:-1] = .5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    return Q+unit(N)*h,unit(N),Q
def faceline(B,xy,h=0.,**k): return along(B,[B.face(x,y)[0] for x,y in xy],h,**k)
def loop(B,f,h=0.,n=220,a0=0.,a1=np.pi):      # round the head or the neck on one half; the other is its mirror
    R = [B.near(x) if len(x)==3 else x for x in (f(a) for a in np.linspace(a0,a1,n))]; Q = A3([r[0] for r in R]); N = A3([r[1] for r in R])
    for _ in range(6): N[1:-1] = .5*N[1:-1]+.25*(N[:-2]+N[2:]); Q[1:-1] = .5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    return Q+unit(N)*h,unit(N),Q
def collar(B,rows,start=.02,a1=np.pi):      # rows: (how far on, what): what(q,n,out,k,a)
    m = 121; As = np.linspace(0,a1,m); S = [B.slope(a) for a in As]; arc = [np.r_[0,np.cumsum(np.linalg.norm(np.diff(x[:,:3],axis=0),axis=1))] for x in S]
    ds = np.arange(-.16,1.2,.02); G = np.zeros((len(ds),m,3)); kk = np.exp(-.5*(np.arange(-12,13)/4.5)**2); kk /= kk.sum()
    for j,(x,t) in enumerate(zip(S,arc)):
        low = np.where(x[:,1]>-1.27)[0]; k0 = low[-1]+1 if len(low) else 0; x = x[k0:]; t = t[k0:]-t[k0]+.06*(x[0,1]+1.27)/-.2-.10; G[:,j] = np.stack([np.interp(ds,t,x[:,c]) for c in range(3)],1)      # from the foot of the neck on: never the chin above it
    for i in range(len(ds)):      # round under the throat, no notch
        L = G[i]; E = np.r_[(L[1:13]*[-1,1,1])[::-1],L,(L[-13:-1]*[-1,1,1])[::-1]]; G[i] = np.stack([np.convolve(E[:,c],kk,'valid') for c in range(3)],1)
    GN = np.zeros_like(G)
    for i in range(len(ds)):
        for j in range(m): G[i,j],GN[i,j],_ = B.near(G[i,j])
    def at(a,d):
        u = np.clip(a/a1*(m-1),0,m-1.001); v = np.clip((d-ds[0])/.02,0,len(ds)-1.001); i,j = int(v),int(u); f,g = v-i,u-j; mix = lambda X,i=i,f=f: (X[i,j]*(1-g)+X[i,j+1]*g)*(1-f)+(X[i+1,j]*(1-g)+X[i+1,j+1]*g)*f; i2 = min(i+2,len(ds)-2); q = mix(G); return q,unit(mix(GN)),unit(mix(G,i2)-q)
    for d,gap,what in rows:
        line = A3([at(a,d)[0] for a in np.linspace(0,a1,240)]); L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; n = max(2,int(round(L[-1]/gap)))
        for k in range(n): a = np.interp((k+.5)/n*L[-1],L,np.linspace(0,a1,240)); q,nn,o = at(a,d); what(q,nn,o,k,a)
    return at
def ring(B,at,d,r,col,h=0.,**k): R = [at(a,d) for a in np.linspace(0,np.pi,200)]; Q = A3([x[0] for x in R]); N = A3([x[1] for x in R]); Q[0,0] = Q[-1,0] = 0; B.tube(Q+N*h,N,r,col,root=Q,ends=(.001,.001),**k)
exec(open(H+'/carved_five.py').read())

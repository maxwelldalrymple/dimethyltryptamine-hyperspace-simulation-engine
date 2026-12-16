# The molecules on the skin. Run after the figures are baked: blender -b --python net.py
# Six designs for every person (owner, 2026-12-13: "two characters don't look anything alike but they're still using molecules; connected or unconnected"):
# 0 the first net the owner liked, half its rods left out (picked most often) | 1 real molecules, each on its own (DMT, serotonin, mescaline, caffeine, benzene) | 2 long zigzag chains | 3 loose atoms, pairs and bent threes | 4 double helices | 5 a small tight lattice with double bonds
# Stored as rods in space that follow the surface, with a coarse grid telling which rods are near a place, so they never thin out or sink where the body turns.
import numpy as np, json, gzip, os
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read())
get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
ids, stat = get('ids'), get('stat'); T0 = ids[get('index')[:D['near']]].reshape(-1,3).astype(int); kind = stat[:,0]; her = get('pos_her')[:,:3]/32767*6
CELL, LO, N, SLOTS, STYLES = .08, np.array([0,-2.80,-1.65]), (21,62,38), 8, 6
EX, ER = D['eye'][0], D['eyeR']; mir = np.array([-1,1,1])
def bare(q): x = np.abs(q[:,0]); f = q[:,2]>.1; return f&((np.hypot((x-EX)/ER*.9,(q[:,1])/ER*1.15)<1.85)|(np.hypot(x/.30,(q[:,1]+.555)/.135)<1)|((x<.185)&(q[:,1]>-.47)&(q[:,1]<.04)))
def tree(P):
    t = KDTree(len(P))
    for i,p in enumerate(P): t.insert(p,i)
    t.balance(); return t
def label(P,Q): return np.concatenate([np.argmin(((Q[i:i+400,None]-P[None])**2).sum(2),1) for i in range(0,len(Q),400)])
h3 = 3**.5/2; ring = [(h3,.5),(0,1),(-h3,.5),(-h3,-.5),(0,-1),(h3,-.5)]; rb = [(0,1,1),(1,2,0),(2,3,1),(3,4,0),(4,5,1),(5,0,0)]; pent = [(1.817,.809),(2.405,0),(1.817,-.809)]; pb = [(0,6,0),(6,7,1),(7,8,0),(8,5,0)]
def mol(extra,bonds,two=True): return np.array(ring+(pent if two else [])+extra,float), rb+(pb if two else [])+bonds
MOLS = [mol([(2.127,1.76),(3.105,1.968),(3.414,2.919),(4.392,3.127),(2.671,3.588)],[(6,9,0),(9,10,0),(10,11,0),(11,12,0),(11,13,0)]),                                   # DMT
        mol([(2.127,1.76),(3.105,1.968),(3.414,2.919),(0,2)],[(6,9,0),(9,10,0),(10,11,0),(1,12,0)]),                                                                       # serotonin
        mol([(0,2),(h3,2.5),(-2*h3,1),(-2*h3,2),(-2*h3,-1),(-3*h3,-.5),(2*h3,-1),(3*h3,-.5),(4*h3,-1)],[(1,6,0),(6,7,0),(2,8,0),(8,9,0),(3,10,0),(10,11,0),(5,12,0),(12,13,0),(13,14,0)],False),      # mescaline
        mol([(0,2),(-2*h3,1),(-2*h3,-1),(0,-2),(2.127,-1.76)],[(1,9,1),(2,10,0),(3,11,1),(4,12,0),(8,13,0)]),                                                                # caffeine
        mol([(2*h3,1)],[(0,6,0)],False), mol([],[],False)]
def place(w,n):
    P = get('pos_'+n)[:,:3]/32767*6; rng = np.random.default_rng(40+w); ok = (kind[T0]==0).all(1)&(stat[T0][:,:,2]<128).all(1)|(kind[T0]==1).all(1)|((kind[T0]==5).all(1) if n=='demon' else False); T = T0[ok]
    a,b,c = (P[T[:,i]] for i in range(3)); cr = np.cross(b-a,c-a); ln = np.linalg.norm(cr,axis=1); area = ln/2; M = 90000; t = rng.choice(len(T),M,p=area/area.sum()); u = rng.random((M,2)); u = np.where(u.sum(1,keepdims=True)>1,1-u,u); L = np.c_[1-u.sum(1),u]
    X = np.einsum('ij,ijk->ik',L,P[T[t]]); XH = np.einsum('ij,ijk->ik',L,her[T[t]]); NX = (cr/np.maximum(ln,1e-9)[:,None])[t]; off = bare(XH)&(kind[T[t][:,0]]==0); flip = X[:,0]<0; X = np.where(flip[:,None],X*mir,X); NX = np.where(flip[:,None],NX*mir,NX); KT = tree(X); half = X[rng.choice(M,16000,replace=False)]
    def on(p): _,i,d = KT.find(p); nn = NX[i]; return X[i]+(np.asarray(p)-X[i])-nn*((np.asarray(p)-X[i])@nn), nn, off[i], d      # straight down onto the skin
    def rod(out,a,b,fa,fb,g,wd=1.,two=0.):      # one bond, bent to the skin; nothing over the eyes and the lips
        q = a+(b-a)*np.linspace(0,1,5)[:,None]; s = [on(x) for x in q]
        if any(x[2] for x in s) or max(x[3] for x in s)>.10 or q[:,0].min()<-.002: return False
        S = np.array([x[0] for x in s]); dv = np.linalg.norm(S-q,axis=1).max(); k = [0,4] if dv<.014 else [0,2,4] if dv<.04 else [0,1,2,3,4]
        for i in range(len(k)-1): out.append([*S[k[i]],fa if i==0 else 0,*S[k[i+1]],fb if i==len(k)-2 else 0,g,two,wd,rng.random()])
        return True
    def lattice(S,keep,doubles):
        out = []; K = int(area.sum()/2/(.866*S*S)); C = [half[0]]; d = ((half-C[0])**2).sum(1)
        for _ in range(K-1): q = half[d.argmax()]; C.append(q); d = np.minimum(d,((half-q)**2).sum(1))
        C = np.array(C)
        for _ in range(18): l = label(np.r_[C,C*mir],half)%K; C = np.array([half[l==k].mean(0) if (l==k).any() else C[k] for k in range(K)])
        G = np.r_[C,C*mir]; V = P; F = T; fine = S*.15
        for _ in range(4):
            e = np.stack([np.linalg.norm(V[F[:,i]]-V[F[:,(i+1)%3]],axis=1) for i in range(3)],1).max(1); big = e>fine
            if not big.any(): break
            B = F[big]; m = [len(V)+np.arange(len(B))+i*len(B) for i in range(3)]; V = np.concatenate([V]+[(V[B[:,i]]+V[B[:,(i+1)%3]])/2 for i in range(3)]); F = np.concatenate([F[~big],np.stack([B[:,0],m[0],m[2]],1),np.stack([m[0],B[:,1],m[1]],1),np.stack([m[2],m[1],B[:,2]],1),np.stack(m,1)])
        GT = tree(G); lab = np.zeros(len(V),int); uv = np.unique(F); uv = uv[V[uv][:,0]>-.2]; lab[uv] = [GT.find(p)[1] for p in V[uv]]; F = F[(V[F][:,:,0]>-.2).all(1)]; f = np.sort(lab[F],1); tri = (f[:,0]!=f[:,1])&(f[:,1]!=f[:,2]); nodes = {}
        for q,k in zip(V[F[tri]].mean(1),map(tuple,f[tri])): nodes.setdefault(k,[]).append(q)
        nodes = {k:np.mean(v,0) for k,v in nodes.items()}; pair = {}
        for k in nodes:
            for e in ((k[0],k[1]),(k[1],k[2]),(k[0],k[2])): pair.setdefault(e,[]).append(k)
        for e,k in pair.items():
            if len(k)!=2: continue
            a,b = nodes[k[0]],nodes[k[1]]
            if np.linalg.norm(a-b)<S*.2: continue
            if a[0]>b[0]: a,b = b,a
            if b[0]<.012 or (a[0]<0 and -a[0]>b[0]+.02) or rng.random()>keep+np.sin(b@[3.1,2.3,1.7]+w*2.)*.14: continue
            fa = 1
            if a[0]<0: a = a+(b-a)*(-a[0]/(b[0]-a[0])); fa = 0
            rod(out,a,b,fa,1,rng.random(),1.,.40 if rng.random()<doubles else 0.)
        return out
    def frame(p,nn,ang): up = np.array([0,1.,0]) if abs(nn[1])<.85 else np.array([0,0,1.]); x = np.cross(up,nn); x /= np.linalg.norm(x); y = np.cross(nn,x); return x*np.cos(ang)+y*np.sin(ang), y*np.cos(ang)-x*np.sin(ang)
    def scatter(items,tries,gap):      # each on its own, with clear skin round it
        out = []; taken = np.zeros((0,3))
        for _ in range(tries):
            i = rng.integers(M); at,bo,bond,sizes,wd = items(rng,_/tries); e1,e2 = frame(X[i],NX[i],rng.random()*6.283); c = at.mean(0); Q = [on(X[i]+((p-c)[0]*e1+(p-c)[1]*e2)*bond) for p in at]; S = np.array([q[0] for q in Q])
            if any(q[2] or q[3]>.07 for q in Q) or S[:,0].min()<.035 or (len(taken) and min(((taken-s)**2).sum(1).min() for s in S)<gap*gap): continue
            if len(S)>2 and min(Q[j][1]@NX[i] for j in range(len(Q)))<.15: continue
            part = []; g = rng.random(); good = True; used = set()
            for a,b,two in bo:
                good &= rod(part,S[a],S[b],sizes[a] if a not in used else 0,sizes[b] if b not in used else 0,g,wd,.40*two); used |= {a,b}
            if not bo: part.append([*S[0],sizes[0],*(S[0]+np.array([0,1e-3,0])),0,g,0,.2,rng.random()])
            if good: out += part; taken = np.r_[taken,S]
        return out
    def real(rng,f): m = MOLS[rng.integers(4) if f<.45 else 4+rng.integers(2)] if f<.8 else MOLS[5]; return m[0],m[1],.115 if f<.8 else .085,np.where(rng.random(len(m[0]))<.25,1.25,.85),.95
    def loose(rng,f):
        z = rng.choice([.8,1.1,1.5,2.1,2.8],p=[.25,.3,.25,.14,.06]); k = rng.random()
        if f<.25: return np.array([[0,0],[1,0],[-.5,.87],[-.5,-.87]]),[(0,1,0),(0,2,0),(0,3,0)],.17,np.array([2.1,1.,1.,1.]),1.2
        return (np.zeros((1,2)),[],.1,np.array([z]),1.) if k<.45 else (np.array([[0,0],[1,0]]),[(0,1,int(k<.6))],.10+.05*z,np.array([z,z*.7]),1.1) if k<.75 else (np.array([[0,0],[.8,.55],[-.8,.55]]),[(0,1,0),(0,2,0)],.13,np.array([1.9,.9,.9]),1.1)
    def lines(helix):      # they run down over the skin, side by side, wandering
        out = []; taken = np.zeros((0,3)); gap = .30 if helix else .155; step = .05 if helix else .105
        for k in range(260):
            i = rng.integers(M) if k>25 else int(np.argmax(X[:,1]-8*np.abs(X[:,0]-.1-.06*k)-((len(taken)>0)*0))); paths = []
            for sgn in (1,-1):
                p,nn,bad,_ = on(X[i]); path = [(p,nn)]; v = None
                for j in range(120):
                    if bad: break
                    turn = .9*np.sin(p[1]*2.6+p[2]*3.1+w)+.5*np.sin(p[1]*5.+k); e1,e2 = frame(p,nn,0.); d = (-e2*np.cos(turn)+e1*np.sin(turn))*sgn; d = d if v is None else d*.5+v*.5; d -= nn*(d@nn); d /= np.linalg.norm(d)+1e-9; q,n2,bad,far = on(p+d*step)
                    if bad or far>.06 or q[0]<.06 or (len(taken) and ((taken-q)**2).sum(1).min()<gap*gap) or any(((q-o[0])**2).sum()<(gap*.8)**2 for o in path[:-int(gap/step)-2]): break
                    v = d; p,nn = q,n2; path.append((p,nn))
                paths.append(path)
            path = paths[1][::-1][:-1]+paths[0]
            if len(path)<(12 if helix else 5): continue
            if len(taken) and ((taken-path[0][0])**2).sum(1).min()<gap*gap: continue
            taken = np.r_[taken,np.array([p[0] for p in path])]; pts = np.array([p[0] for p in path]); nn = np.array([p[1] for p in path]); tg = np.gradient(pts,axis=0); sd = np.cross(nn,tg); sd /= np.linalg.norm(sd,axis=1)[:,None]+1e-9; g = rng.random()
            if helix:
                ph = np.arange(len(path))*step*9.; A,B = pts+sd*(.088*np.cos(ph))[:,None],pts-sd*(.088*np.cos(ph))[:,None]
                for j in range(0,len(path)-2,2):
                    for S in (A,B): rod(out,S[j],S[j+2],0,0,g,1.15)
                    if abs(np.cos(ph[j]))>.35: rod(out,A[j],B[j],1.05,1.05,g,.7)
            else:
                Z = pts+sd*(np.where(np.arange(len(path))%2,1,-1)*.034)[:,None]
                for j in range(len(path)-1): rod(out,Z[j],Z[j+1],.9 if j==0 else 0,.9,g,1.05,.40 if rng.random()<.16 else 0)
                for j in range(1,len(path)-1):
                    if rng.random()<.30: rod(out,Z[j],Z[j]+sd[j]*(.085 if j%2 else -.085),0,1.35,g,.85)
        return out
    return [lattice(.25,.60,0.), scatter(real,5200,.125), lines(False), scatter(loose,4200,.11), lines(True), lattice(.165,.93,.28)]
grid = np.zeros((len(D['people'])*STYLES,N[2],N[1],N[0],SLOTS),np.uint16); rods = []; cx = [LO[i]+(np.arange(N[i])+.5)*CELL for i in range(3)]; Z,Y,Xg = np.meshgrid(cx[2],cx[1],cx[0],indexing='ij'); Q = np.stack([Xg,Y,Z],-1).reshape(-1,3).astype(np.float32)
for w,n in enumerate(D['people']):
    for s,A in enumerate(place(w,n)):
        A = np.array(A,np.float32); rods.append(A); near = np.full((len(Q),SLOTS+1),9.,np.float32); who = np.zeros((len(Q),SLOTS+1),int)
        for j,r in enumerate(A):      # how far each place is from each rod's outer edge
            a,b = r[:3],r[4:7]; m = np.where((np.abs(Q-(a+b)/2)<.26+np.abs(b-a)/2).all(1))[0]; q = Q[m]; t = np.clip((q-a)@(b-a)/((b-a)@(b-a)+1e-12),0,1); e = np.linalg.norm(q-a-t[:,None]*(b-a),axis=1)-.016*r[10]-(.10/3.96 if r[9]>0 else 0)
            for c,f in ((a,r[3]),(b,r[7])):
                if f>0: e = np.minimum(e,np.linalg.norm(q-c,axis=1)-.0303*f)
            worse = near[m].argmax(1); hit = e<near[m,worse]; near[m[hit],worse[hit]] = e[hit]; who[m[hit],worse[hit]] = j+1
        o = np.argsort(near,1); near = np.take_along_axis(near,o,1); who = np.take_along_axis(who,o,1); g = np.where(near[:,:SLOTS]<.112,who[:,:SLOTS],0); grid[w*STYLES+s] = g.reshape(N[2],N[1],N[0],SLOTS); print('NET',n,'style',s,'rods',len(A),'crowded',int((near[:,SLOTS]<.08).sum()),'x',A[:,[0,4]].max().round(2),'y',A[:,1].min().round(2),A[:,1].max().round(2),'z',A[:,2].min().round(2),A[:,2].max().round(2),flush=True)
most = max(map(len,rods)); out = np.zeros((len(rods),most,12),np.float32)
for i,A in enumerate(rods): m = (A[:,:3]+A[:,4:7])/2; A[:,11] = .22*np.sin(m[:,0]*1.5+m[:,1]*1.15+.6)+.20*np.sin(m[:,2]*1.4-m[:,1]*1.7+2.1); out[i,:len(A)] = A      # the same wave() as in figures.js
open(H+'/net.bin','wb').write(gzip.compress(out.tobytes()+grid.tobytes(),7)); json.dump(dict(most=most,lo=LO.tolist(),n=N,cell=CELL,slots=SLOTS,styles=STYLES),open(H+'/net.json','w')); print('NET saved',most,os.path.getsize(H+'/net.bin')//1024,'kB')

# The gold laurel crown of Zeus, fitted to his head. blender -b --python crown.py
# After the owner's picture (2026-12-13): two thin branches that meet in a peak over the forehead, run down to the temples and round to the back; toothed leaves with a middle rib, a seventh of the head wide, standing off the branch both ways.
import numpy as np, json, gzip, os
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read()); rng = np.random.default_rng(5)
get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
P = get('pos_zeus')[:,:3]/32767*6; kind = get('stat')[:,0]; T = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); T = T[(kind[T]==0).all(1)]; tree = BVHTree.FromPolygons(P.tolist(),T.tolist())
unit = lambda v: v/(np.linalg.norm(v)+1e-9); C = np.array([0,0,-.30])
def skin(a,y):      # the skin at this angle from the front, at this height
    d = np.array([np.sin(a),0,np.cos(a)]); h = tree.ray_cast((C+d*3+[0,y,0]).tolist(),(-d).tolist()); return np.array(h[0]),unit(np.array(h[1]))
def branch(sx):      # low on the brow: you look up at him from the height of his chest, and higher than this the brow would hide it
    A = np.linspace(0,3.02,140); Q = []; N = []
    for a in A:
        q,n = skin(sx*a,.385-.245*(1-np.exp(-(a/.62)**1.15))+.22*np.clip((a-1.0)/1.8,0,1)) ; Q.append(q); N.append(n if n@(q-C)>0 else -n)
    Q = np.array(Q); N = np.array(N)
    for _ in range(10): Q[1:-1] = .5*Q[1:-1]+.25*(Q[:-2]+Q[2:]); N[1:-1] = .5*N[1:-1]+.25*(N[:-2]+N[2:])
    N /= np.linalg.norm(N,axis=1)[:,None]; s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n = int(s[-1]/.03); g = np.linspace(0,s[-1],n); Q = np.stack([np.interp(g,s,Q[:,i]) for i in range(3)],1); N = np.stack([np.interp(g,s,N[:,i]) for i in range(3)],1); Tn = np.gradient(Q,axis=0); Tn /= np.linalg.norm(Tn,axis=1)[:,None]
    U = np.cross(Tn,N); U /= np.linalg.norm(U,axis=1)[:,None]; U *= np.sign(U[:,1:2]); N = N/np.linalg.norm(N,axis=1)[:,None]; w = np.sin(g*9+sx)*.006; return g,Q+N*.050+U*w[:,None],N,Tn,U
def leaf(V,I,root,d,n,L,phase,s,fine):      # root, the way it points, its upper side
    d = unit(d); n = unit(n-d*(n@d)); b = np.cross(d,n); nu,nv = (19,5) if fine else (4,3); o = len(V); curl = rng.uniform(.10,.34); twist = rng.uniform(-.25,.25); G = np.zeros((nu,nv,3)); width = L*rng.uniform(.25,.29)
    for i in range(nu):
        u = i/(nu-1); w = width*(np.sin(np.pi*u**.86)**.78)*(1-.10*u) if 0<u<1 else .004
        if fine and 2<i<nu-1: w *= 1.055 if i%2 else .945      # its teeth
        for j in range(nv):
            v = j/(nv-1)*2-1; a = twist*u; G[i,j] = root+d*(u*L*(1-.10*u)+(.004 if not i else 0))+(b*np.cos(a)+n*np.sin(a))*v*w+n*(abs(v)*w*.34-curl*L*(u*u)*.55+.10*L*np.sin(np.pi*u))
    Nn = np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1)); Nn /= np.linalg.norm(Nn,axis=2)[:,:,None]+1e-9; Nn *= np.sign((Nn*n).sum(2).mean() or 1)
    for i in range(nu):
        for j in range(nv): V.append(np.r_[G[i,j],Nn[i,j],root,b,i/(nu-1),j/(nv-1)*2-1,phase,s])
    for i in range(nu-1):
        for j in range(nv-1): a = o+i*nv+j; I += [a,a+1,a+nv,a+1,a+nv+1,a+nv]
def build(fine):
    global rng
    rng = np.random.default_rng(5); V,I = [],[]; count = 0
    for sx in (-1,1):
        g,Q,N,Tn,U = branch(sx); sides = 7 if fine else 3; st = range(0,len(g),1 if fine else 5); o = len(V)
        for k,i in enumerate(st):
            r = .0175*(1-.35*g[i]/g[-1])*(1+.12*np.sin(i*1.7))
            for j in range(sides): a = j/sides*2*np.pi; nn = N[i]*np.cos(a)+U[i]*np.sin(a); V.append(np.r_[Q[i]+nn*r,nn,Q[i],Tn[i],-1.,a/np.pi-1,0.,g[i]*sx])
            if k:
                for j in range(sides): a = o+(k-1)*sides+j; b = o+(k-1)*sides+(j+1)%sides; I += [a,b,a+sides,b,b+sides,a+sides]
        at = .035; k = 0
        while at<g[-1]-.05:
            i = int(np.argmin(abs(g-at))); up = 1 if k%2 else -1; big = 1-.25*at/g[-1]; open1 = rng.uniform(.70,1.0)
            if at<.09: up = 1; open1 = 1.25-.9*at      # at the peak they stand up
            d = Tn[i]*np.cos(open1)+U[i]*up*np.sin(open1)+N[i]*(rng.uniform(.15,.45) if up>0 else rng.uniform(-.06,.06)); leaf(V,I,Q[i]+N[i]*.006,d,N[i]+U[i]*up*-.15,rng.uniform(.195,.250)*big*(1 if up>0 else 1.12),rng.random(),g[i]*sx,fine); count += 1
            if k%3==2: leaf(V,I,Q[i]+N[i]*.012,Tn[i]*.75+N[i]*.65+U[i]*rng.uniform(-.35,.35),N[i]*.6+U[i]*.5,rng.uniform(.14,.19)*big,rng.random(),g[i]*sx,fine); count += 1
            at += rng.uniform(.050,.068); k += 1
    return np.array(V,np.float32),np.array(I,np.uint32),count
out = b''; info = []
for fine in (True,False): V,I,n = build(fine); info.append([len(V),len(I)]); out += V.tobytes()+I.tobytes(); print('CROWN leaves',n,'points',len(V),'triangles',len(I)//3,'box',V[:,:3].min(0).round(2),V[:,:3].max(0).round(2),'nan',np.isnan(V).any())
open(H+'/crown.bin','wb').write(gzip.compress(out,7)); json.dump(info,open(H+'/crown.json','w')); print('CROWN kB',os.path.getsize(H+'/crown.bin')//1024)

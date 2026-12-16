# The hundred real molecules laid on the skin. blender -b --python skins.py -- <person 0..4>, all five, then -- join
# For every person and every molecule: where copies of it fit on the surface, whole, side by side, big ones first and small ones in the gaps, none over the eyes, the nose or the lips.
# A copy is a place, the way the skin faces there and a turn; its atoms are found by unrolling the skin around that place, so it always lies on the surface.
import numpy as np, json, gzip, os, sys
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)); TMP = os.environ.get('OUT',H); D = json.load(open(H+'/figures.json')); MOL = json.load(open(H+'/molecules.json')); WHO = list(D['people'])
CELL, LO, N = .12, np.array([0,-2.80,-1.65]), (14,42,26); G2, PR = 24, 8; mir = np.array([-1,1,1])
BIG = dict(C=0.,N=1.12,O=1.12,F=1.,S=1.32,P=1.36,Cl=1.35,Br=1.5,I=1.62)
def shape(m):      # the rods of one molecule, in bonds: a, b, how big the ball at each end is, how thick, how far out from the middle
    A = np.array([a[:2] for a in m['atoms']],float); el = [a[2] for a in m['atoms']]; n = len(A); deg = np.zeros(n,int); adj = [[] for _ in range(n)]
    for a,b,_ in m['bonds']: deg[a] += 1; deg[b] += 1; adj[a].append(b); adj[b].append(a)
    mid = int(np.argmin(np.linalg.norm(A,axis=1))); far = {mid:0}; q = [mid]
    for u in q:
        for v in adj[u]:
            if v not in far: far[v] = far[u]+1; q.append(v)
    top = max(far.values()) or 1; ball = [BIG[e] if e!='C' else .95 if deg[i]==1 else 0. for i,e in enumerate(el)]; out = []; rings = [r for r in m['rings'] if len(r)<9]
    for a,b,o in m['bonds']:
        d = (A[b]-A[a])/np.linalg.norm(A[b]-A[a]); s = np.array([-d[1],d[0]]); f = (far[a]+far[b])/2/top; R = [r for r in rings if a in r and b in r]
        if o==1: out.append([*A[a],*A[b],ball[a],ball[b],1.,f])
        elif R:      # in a ring: the full rod, and a thin one inside, as chemists draw it
            c = min((A[r].mean(0) for r in R),key=lambda c:abs(np.linalg.norm(c-(A[a]+A[b])/2)-.86)); s = s if (c-A[a])@s>0 else -s; out += [[*A[a],*A[b],ball[a],ball[b],1.,f],[*(A[a]+d*.20+s*.27),*(A[b]-d*.20+s*.27),0,0,.48,f]]
        else: out += [[*(A[a]+s*.125),*(A[b]+s*.125),0,0,.60,f],[*(A[a]-s*.125),*(A[b]-s*.125),0,0,.60,f],[*(A[a]),*(A[a]+d*.02),max(ball[a],.62),0,.01,f],[*(A[b]),*(A[b]-d*.02),max(ball[b],.62),0,.01,f]]
    half = np.abs(A).max(0); E = max(np.linalg.norm(A[:,None]-A[None],axis=2).max(),1.); return A,np.array(out),half,float(np.clip(1.0/E,.050,.125))
def bare(q): EX,ER = D['eye'][0],D['eyeR']; x = np.abs(q[:,0]); f = q[:,2]>.1; return f&((np.hypot((x-EX)/ER*.9,(q[:,1])/ER*1.15)<1.85)|(np.hypot(x/.30,(q[:,1]+.555)/.135)<1)|((x<.185)&(q[:,1]>-.47)&(q[:,1]<.04)))
def place(w):
    raw = gzip.decompress(open(H+'/figures.bin','rb').read()); get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
    n = WHO[w]; stat = get('stat'); kind = stat[:,0]; T = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); her = get('pos_her')[:,:3]/32767*6; P = get('pos_'+n)[:,:3]/32767*6; rng = np.random.default_rng(7+w)
    T = T[(kind[T]==0).all(1)&(stat[T][:,:,2]<128).all(1)|(kind[T]==1).all(1)|((kind[T]==5).all(1) if n=='demon' else False)]; a,b,c = (P[T[:,i]] for i in range(3)); cr = np.cross(b-a,c-a); area = np.linalg.norm(cr,axis=1)/2; VN = np.zeros_like(P); [np.add.at(VN,T[:,i],cr) for i in range(3)]; VN /= np.linalg.norm(VN,axis=1)[:,None]+1e-12
    M = 80000; t = rng.choice(len(T),M,p=area/area.sum()); u = rng.random((M,2)); u = np.where(u.sum(1,keepdims=True)>1,1-u,u); L = np.c_[1-u.sum(1),u]; X = np.einsum('ij,ijk->ik',L,P[T[t]]); XH = np.einsum('ij,ijk->ik',L,her[T[t]]); NX = np.einsum('ij,ijk->ik',L,VN[T[t]]); NX /= np.linalg.norm(NX,axis=1)[:,None]; off = bare(XH)&(kind[T[t][:,0]]==0); fl = X[:,0]<0; X[fl] *= mir; NX[fl] *= mir
    KT = KDTree(M); [KT.insert(p,i) for i,p in enumerate(X.tolist())]; KT.balance(); find = lambda Q: np.array([KT.find(q)[1] for q in Q.tolist()]); seeds = np.where(~off&(X[:,0]>.03))[0]; seeds = rng.choice(seeds,9000,replace=False); cx = [LO[i]+(np.arange(N[i])+.5)*CELL for i in range(3)]; Z,Y,Xg = np.meshgrid(cx[2],cx[1],cx[0],indexing='ij'); C = np.stack([Xg,Y,Z],-1).reshape(-1,3).astype(np.float32)
    grid = np.zeros((len(MOL),len(C),4),np.uint8); allS = []; cover = []; crowd = 0
    only = os.environ.get('ONLY'); old = np.load(TMP+'/skin%d.npz'%w) if only else None      # ONLY=name: lay just that one again
    for k,m in enumerate(MOL):
        if only and m['name']!=only: at = int(old['n'][:k].sum()); allS.append(old['sites'][at:at+int(old['n'][k])]); grid[k] = old['grid'][k]; cover.append(1); continue
        A,rods,half,bond = shape(m); B = np.array([b[:2] for b in m['bonds']]); pts = np.r_[A,(A[B[:,0]]+A[B[:,1]])/2]; ext = np.argsort(-np.abs(pts@np.array([[1,0],[0,1],[.7,.7],[.7,-.7]]).T),axis=0)[0]; free = np.ones(len(seeds),bool); sites = []; feet = []; taken = np.zeros((0,3)); miss = 0
        for size in (.92,.74,.58,.46,.37):
            if bond*size<.034 and size<.9: continue
            fails = 0; most = 90 if size>.7 else 110
            while fails<most and len(sites)<250:
                F = np.where(free)[0]
                if not len(F): break
                i = seeds[rng.choice(F)]; p = X[i]; sc = bond*size; nn = NX[i]; r = np.linalg.norm(pts,axis=1).max()*sc; near = np.linalg.norm(X[::16]-p,axis=1)<r*.8; nn = nn+NX[::16][near&(NX[::16]@nn>.2)].sum(0)/max(near.sum(),1)*2; nn /= np.linalg.norm(nn); up = np.array([0,1.,0]) if abs(nn[1])<.85 else np.array([0,0,1.]); x0 = np.cross(up,nn); x0 /= np.linalg.norm(x0); y0 = np.cross(nn,x0); good = False
                for ang in rng.random(6)*6.2832:
                    e1 = x0*np.cos(ang)+y0*np.sin(ang); e2 = np.cross(nn,e1)
                    def lay(q2,rounds):
                        W = q2.copy()
                        for _ in range(rounds):
                            j = find(p+W[:,:1]*e1+W[:,1:]*e2+hh[:len(W),None]*nn if _ else p+W[:,:1]*e1+W[:,1:]*e2); d = X[j]-p; h = d@nn; dt = np.c_[d@e1,d@e2]; l = np.linalg.norm(dt,axis=1); hh[:len(W)] = h; loc = dt*np.minimum(np.sqrt(1+(h/np.maximum(l,1e-4))**2),1.6)[:,None]; res = q2-loc; W = dt+res*.8
                        return j,np.linalg.norm(res,axis=1),h
                    hh = np.zeros(len(pts)); j,res,h = lay(pts[ext]*sc,3)
                    if off[j].any() or X[j][:,0].min()<.030 or res.max()>.05 or (NX[j]@nn).min()<.15: continue
                    j,res,h = lay(pts*sc,4)
                    if off[j].any() or X[j][:,0].min()<.026 or res.max()>.028 or (NX[j]@nn).min()<.12: continue
                    if len(taken) and np.sqrt(((taken[:,None]-X[j][None])**2).sum(2).min())<.064: continue
                    good = True; break
                if not good: fails += 1; continue
                fails = 0; foot = X[j]; sites.append([*p,sc,*nn,float(np.abs(h).max())+.045,*e1,.22*np.sin(p[0]*1.5+p[1]*1.15+.6)+.20*np.sin(p[2]*1.4-p[1]*1.7+2.1)]); feet.append(foot); taken = np.r_[taken,foot]; free &= ((X[seeds][:,None]-foot[None])**2).sum(2).min(1)>.058**2
        sites = np.array(sites,np.float32); allS.append(sites); best = np.full((len(C),len(sites)),9.,np.float32)
        for s,foot in enumerate(feet): z = np.where((np.abs(C-foot.mean(0))<np.ptp(foot,axis=0)/2+.35).all(1))[0]; best[z,s] = np.sqrt(((C[z][:,None]-foot[None])**2).sum(2).min(1)) if len(z) else 9
        o = np.argsort(best,1)[:,:5]; v = np.take_along_axis(best,o,1); v = np.c_[v,np.full((len(C),5-v.shape[1]),9.)] if v.shape[1]<5 else v; o = np.c_[o,np.zeros((len(C),5-o.shape[1]),int)] if o.shape[1]<5 else o; grid[k] = np.where(v[:,:4]<.104+.052,o[:,:4]+1,0); crowd += int((v[:,4]<.104+.03).sum()); cover.append(1-free.mean())
    np.savez(TMP+'/skin%d.npz'%w,grid=grid,n=[len(s) for s in allS],sites=np.concatenate(allS)); print('SKIN',n,'copies',sum(map(len,allS)),'fewest',min(map(len,allS)),'most',max(map(len,allS)),'covered',np.percentile(cover,[0,10,50,90]).round(2),'thin',[(MOL[i]['name'],len(allS[i]),round(cover[i],2)) for i in np.argsort(cover)[:6]],'crowded',crowd,flush=True)
def join():
    R = [np.load(TMP+'/skin%d.npz'%w) for w in range(len(WHO))]; K = len(MOL); most = max(int(r['n'].max()) for r in R); S = np.zeros((len(WHO)*K,most*3,4),np.float32)
    for w,r in enumerate(R):
        at = 0
        for k,n in enumerate(r['n']): S[w*K+k,:n*3] = r['sites'][at:at+n].reshape(-1,4); at += n
    COLS = 25; rows = -(-len(WHO)*K//COLS); G = np.zeros((N[2],N[1]*rows,N[0]*COLS,4),np.uint8)
    for w,r in enumerate(R):
        g = r['grid'].reshape(K,N[2],N[1],N[0],4)
        for k in range(K): l = w*K+k; x,y = l%COLS*N[0],l//COLS*N[1]; G[:,y:y+N[1],x:x+N[0]] = g[k]
    Q = [shape(m) for m in MOL]; mr = max(len(q[1]) for q in Q); P = np.zeros((K,1+mr*2,4),np.float32); U = np.zeros((K*G2,G2*2,4),np.uint8); full = 0
    for k,(A,rods,half,bond) in enumerate(Q):
        half = half+.55; P[k,0] = [*half,bond,len(rods)]; P[k,1:1+len(rods)*2] = rods.reshape(-1,4); gx,gy = np.meshgrid((np.arange(G2)+.5)/G2*2-1,(np.arange(G2)+.5)/G2*2-1); c = np.stack([gx*half[0],gy*half[1]],-1).reshape(-1,2); a,b = rods[:,:2],rods[:,2:4]; ba = b-a; t = np.clip(((c[:,None]-a)*ba).sum(2)/(ba*ba).sum(1),0,1); e = np.linalg.norm(c[:,None]-a-t[:,:,None]*ba,axis=2)-.22*rods[:,4:6].max(1)*.8; reach = np.linalg.norm(half)/G2+.52; o = np.argsort(e,1)[:,:PR+1]; v = np.take_along_axis(e,o,1)
        if v.shape[1]<PR+1: v = np.c_[v,np.full((len(v),PR+1-v.shape[1]),9.)]; o = np.c_[o,np.zeros((len(o),PR+1-o.shape[1]),int)]
        full += int((v[:,PR]<reach-.3).sum()); U[k*G2:(k+1)*G2] = np.where(v[:,:PR]<reach,o[:,:PR]+1,0).reshape(G2,G2*2,4)
    open(H+'/skins.bin','wb').write(gzip.compress(S.tobytes()+P.tobytes()+G.tobytes()+U.tobytes(),7)); moods = {}
    for k,m in enumerate(MOL): a = moods.setdefault(m['mood'],[k,0]); a[1] += 1; assert a[0]+a[1]-1==k
    json.dump(dict(sites=most,rods=mr,n=N,cell=CELL,lo=LO.tolist(),cols=COLS,rows=rows,g2=G2,count=K,moods=moods,names=[m['name'] for m in MOL],meaning=[m['why'] for m in MOL]),open(H+'/skins.json','w')); print('SKINS saved MB',round(os.path.getsize(H+'/skins.bin')/1e6,2),'most copies',most,'rods',mr,'crowded cells in drawings',full,moods)
a = sys.argv[-1]; join() if a=='join' else place(int(a))

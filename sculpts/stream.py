# The currents the molecules ride. blender -b --python stream.py -- <person 0..4>, all five, then -- join
# They run over the skin in every direction (owner, 2026-12-13: not only down), never back and forth: eddies, streams up, down and sideways, different in every part of the body, and the whole weather turns slowly into another.
# A current follows the contour lines of a wandering landscape, so it cannot bunch up, and it goes round the eyes, the nose and the mouth by itself. Who rides, where and when, is worked out here so that no two riders touch; it repeats after PERIOD steps.
import numpy as np, json, gzip, os, sys
from mathutils.kdtree import KDTree
H = os.path.dirname(os.path.abspath(__file__)); TMP = os.environ.get('OUT',H); D = json.load(open(H+'/figures.json')); WHO = list(D['people']); mir = np.array([-1,1,1])
STEP, PERIOD, HALF, WEATHERS = .04, 330, 44, 6
SIZES = [(.34,.17),(.30,.21),(.36,.12),(.25,.15),(.22,.18),(.28,.095),(.19,.115),(.17,.14),(.20,.075),(.135,.09),(.12,.105)]      # half the length and half the width a rider may take
def bare(q): EX,ER = D['eye'][0],D['eyeR']; x = np.abs(q[:,0]); f = q[:,2]>.1; return f&((np.hypot((x-EX)/ER*.9,(q[:,1])/ER*1.15)<1.85)|(np.hypot(x/.30,(q[:,1]+.555)/.135)<1)|((x<.185)&(q[:,1]>-.47)&(q[:,1]<.04)))
def tree(X):
    K = KDTree(len(X)); [K.insert(p,i) for i,p in enumerate(X.tolist())]; K.balance(); return K
def many(K,Q,k): r = [K.find_n(q,k) for q in Q.tolist()]; return np.array([[a[1] for a in z] for z in r]),np.array([[a[2] for a in z] for z in r])
unit = lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def place(w):
    raw = gzip.decompress(open(H+'/figures.bin','rb').read()); get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
    n = WHO[w]; stat = get('stat'); kind = stat[:,0]; T = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); her = get('pos_her')[:,:3]/32767*6; P = get('pos_'+n)[:,:3]/32767*6; rng = np.random.default_rng(7+w)
    T = T[(kind[T]==0).all(1)&(stat[T][:,:,2]<128).all(1)|(kind[T]==1).all(1)]; a,b,c = (P[T[:,i]] for i in range(3)); cr = np.cross(b-a,c-a); area = np.linalg.norm(cr,axis=1)/2; VN = np.zeros_like(P); [np.add.at(VN,T[:,i],cr) for i in range(3)]; VN = unit(VN)
    M = 18000; t = rng.choice(len(T),M,p=area/area.sum()); u = rng.random((M,2)); u = np.where(u.sum(1,keepdims=True)>1,1-u,u); L = np.c_[1-u.sum(1),u]; mix = lambda V: np.einsum('ij,ijk->ik',L,V[T[t]]); X = mix(P); XH = mix(her); NX = unit(mix(VN)); horn = kind[T[t][:,0]]==5; off = bare(XH)&(kind[T[t][:,0]]==0); fl = X[:,0]<0; X[fl] *= mir; NX[fl] *= mir
    offX = X[off]; ok = ~off; X,NX,horn = X[ok],NX[ok],horn[ok]; M = len(X); KT = tree(X); KO = tree(offX); clear = np.array([KO.find(q)[2] for q in X.tolist()])
    I,R = many(KT,X,13); I,R = I[:,1:],R[:,1:]; good = np.einsum('ijk,ik->ij',NX[I],NX)>.1; good[:,:2] = True; W = np.where(good,1/(R+.01)**2,0); i = np.repeat(np.arange(M),12); j = I.ravel(); ww = W.ravel(); i,j,ww = np.r_[i,j],np.r_[j,i],np.r_[ww,ww]; deg = np.bincount(i,ww,M)+1e-9
    top = X[:,1]>X[~horn][:,1].max()-.05; top &= ~horn; rim = np.zeros(M,bool); sides = np.floor((np.arctan2(X[:,0],X[:,2])+4)*6).astype(int); low = X[:,1]<-1.2
    for s in np.unique(sides[low]): z = np.where(low&(sides==s))[0]; rim[z[X[z,1]<X[z,1].min()+.06]] = True
    if horn.any(): tip = X[horn]; far = np.linalg.norm(tip-tip[np.argmin(tip[:,0])],axis=1); hi = np.where(horn)[0][far>far.max()-.10]; top[hi] = True
    f = (X[:,1]-X[:,1].min())/np.ptp(X[:,1]); f[top] = 1; f[rim] = 0; fix = top|rim      # the heat: conjugate gradients on what is free
    def A(v): v = np.where(fix,0,v); return np.where(fix,0,deg*v-np.bincount(i,ww*v[j],M))
    r = np.where(fix,0,-(deg*f-np.bincount(i,ww*f[j],M))); z = r/deg; p = z.copy(); x = np.zeros(M); rz = r@z
    for turn in range(1500):
        q = A(p); al = rz/(p@q); x += al*p; r -= al*q; z = r/deg; new = r@z; p = z+new/rz*p; rz = new
        if np.abs(r).max()<1e-7*deg.mean(): break
    f += x; DX = X[I]-X[:,None]; DF = f[I]-f[:,None]; C = np.einsum('ij,ijk,ijl->ikl',W,DX,DX)+np.einsum('i,ij,ik->ijk',W.sum(1)*.02**2,NX,NX)+np.eye(3)*(1e-5*W.sum(1)+1e-3)[:,None,None]; G = -np.linalg.solve(C,np.einsum('ij,ijk,ij->ik',W,DX,DF)[:,:,None])[:,:,0]; G -= NX*np.einsum('ij,ij->i',G,NX)[:,None]; G = unit(G); SN = NX.copy()
    for _ in range(10): G = G+(G[I]*good[:,:,None]).mean(1); G -= NX*np.einsum('ij,ij->i',G,NX)[:,None]; G = unit(G)
    for _ in range(24): SN = unit(SN+(SN[I]*good[:,:,None]).mean(1))      # the way the skin faces, over the breadth of a molecule
    def at(q): z = KT.find_n(q.tolist(),9); k = np.array([a[1] for a in z]); d = np.array([a[2] for a in z]); g = 1/(d+.012)**2*(NX[k]@NX[k[0]]>.2); g /= g.sum(); return k[0],g@X[k],unit(g@NX[k]),unit(g@SN[k]),unit(g@G[k])
    edge = np.minimum(clear/.17,X[:,0]/.17).clip(0,1); edge = edge*edge*(3-2*edge); V = []      # nothing crosses the middle line or the eyes, the nose and the lips
    for k in range(WEATHERS):
        land = np.zeros(M)
        for _ in range(7): d = unit(rng.normal(size=3)); land += np.sin(X@d*rng.uniform(2.2,4.6)+rng.random()*6.2832)
        land = land*edge; DL = land[I]-land[:,None]; g = np.linalg.solve(C,np.einsum('ij,ijk,ij->ik',W,DX,DL)[:,:,None])[:,:,0]
        for _ in range(6): g = .5*g+.5*(g[I]*good[:,:,None]).sum(1)/np.maximum(good.sum(1),1)[:,None]
        v = np.cross(SN,g); v /= np.median(np.linalg.norm(v,axis=1)); V.append(v+(-1)**k*.55*G*edge[:,None])      # and a steady draught, up in one weather, down in the next
    V = np.array(V); ss = lambda a,b,x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); slow = 1-.64*ss(-1.20,-.95,X[:,1])*ss(.52,.36,X[:,1])*ss(.02,.26,X[:,2])      # over the face the current runs slowly: a cheek is short, and they raced past it along the jaw (2026-12-14)
    def wind(k,g,T1):
        x = (T1%PERIOD)/PERIOD*WEATHERS; a = int(x); u = x-a; u = u*u*(3-2*u); v = g@((1-u)*V[a%WEATHERS][k]+u*V[(a+1)%WEATHERS][k]); l = np.linalg.norm(v)+1e-6; return v/l*np.clip(l/1.1,.55,1.25)*(g@slow[k])
    def walk(q,T1,sign):
        out = []
        for s in range(HALF+1):
            z = KT.find_n(q.tolist(),9); k = np.array([a[1] for a in z]); d = np.array([a[2] for a in z]); g = 1/(d+.02)**2*(NX[k]@NX[k[0]]>.2); g /= g.sum(); nn = unit(g@NX[k]); q = q-nn*((q-g@X[k])@nn); q[0] = max(q[0],0); out.append(np.r_[q,unit(g@SN[k])])
            if rim[k[0]]: break
            v = wind(k,g,T1+sign*s); q = q+sign*STEP*(v-nn*(v@nn))
        return out
    def path(p,T1):      # where one comes from and goes to who is at p at that time, and how it turns on the way
        a = walk(p.copy(),T1,-1); b = walk(p.copy(),T1,1); P1 = np.array(a[::-1]+b[1:]); e = np.zeros((len(P1),3)); v = unit(rng.normal(size=3)); sp = rng.normal()*.022
        for s in range(len(P1)): n1 = P1[s,3:6]; v = unit(v-n1*(v@n1)); v = v*np.cos(sp)+np.cross(n1,v)*np.sin(sp); e[s] = v
        return np.c_[P1,e],T1-(len(a)-1),len(a)-1
    # who rides
    occ = np.zeros((PERIOD,900,4),np.float32); cnt = np.zeros(PERIOD,int); riders = []; got = []
    steep = np.einsum('ij,ij->i',NX,SN)      # how well the skin agrees with its surroundings; the worst within a molecule's reach: on edges it would be stretched
    for _ in range(2): steep = np.minimum(steep,np.where(R<.07,steep[I],1).min(1))
    print(n,'lies flat',round(float((steep>.56).mean()),2),flush=True)
    def discs(ln,ang,Lh,Wh):
        S,N1,G1 = ln[:,:3],ln[:,3:6],ln[:,6:]; e1 = G1*np.cos(ang)+np.cross(N1,G1)*np.sin(ang); k = max(1,int(np.ceil((Lh-Wh)/Wh*1.2))); o = np.linspace(-(Lh-Wh),Lh-Wh,2*((k+1)//2)+1); Q = S[:,None]+o[None,:,None]*e1[:,None]; fq = Q.reshape(-1,3); near = [KT.find(q) for q in fq.tolist()]; idx = np.array([a[1] for a in near]); h = np.einsum('ij,ij->i',fq-X[idx],NX[idx])
        fq = fq-NX[idx]*h[:,None]; s = Q.shape[:2]; return fq.reshape(*s,3),((clear[idx]>Wh*.72)&(fq[:,0]>Wh*.86)&(np.einsum('ij,ij->i',NX[idx],np.repeat(N1,s[1],0))>.66)&(steep[idx]>.56)).reshape(s).all(1)
    def run(Q,okk,Wh,t0,through):      # the stretch of this path that is free for it
        if not okk[through]: return 0,0
        tt = (t0+np.arange(len(Q)))%PERIOD; m = cnt[tt].max(); free = okk.copy()
        if m: O = occ[tt,:m]; d2 = ((Q[:,:,None]-O[:,None,:,:3])**2).sum(-1); free &= (d2>(.80*(O[:,None,:,3]+Wh))**2).all((1,2))
        if not free[through]: return 0,0
        a = through; b = through
        while a>0 and free[a-1]: a -= 1
        while b<len(free)-1 and free[b+1]: b += 1
        return a,b+1
    paths = []; face = (X[:,1]>-1.1)&(X[:,2]>-.2)&~horn; front = (X[:,1]>-1.15)&(X[:,1]<.42)&(X[:,2]>.18); under = (X[:,1]>.44)|(X[:,1]<-1.30)&(X[:,1]>-1.95); weigh = np.where(front,14.,np.where(under,.25,1.))*(clear>.05)*(X[:,0]>.06); weigh /= weigh.sum()
    def take(ln,ang,size,t0,s0,s1,Q):
        k = Q.shape[1]; Lh,Wh = SIZES[size]; S = ln[s0:s1].copy(); n1,e = S[:,3:6],S[:,6:9].copy(); S[:,6:9] = e*np.cos(ang)+np.cross(n1,e)*np.sin(ang); riders.append([sum(map(len,paths)) if not paths else riders[-1][0]+len(paths[-1]),s1-s0,(t0+s0)%PERIOD,Lh,Wh,rng.random()]); paths.append(S)
        for s in range(s0,s1):
            T1 = (t0+s)%PERIOD; c1 = cnt[T1]
            if c1+k<=900: occ[T1,c1:c1+k] = np.c_[Q[s],np.full(k,Wh)]; cnt[T1] += k
    for turn2 in range(13000):      # the empty places, the face first: whoever can ride through them, the long rides first
        early = turn2<2600; T1 = int(rng.integers(PERIOD)); c = rng.choice(M,24,p=weigh); O = occ[T1,:cnt[T1]]; gap = (np.linalg.norm(X[c][:,None]-O[None,:,:3],axis=2)-O[None,:,3]).min(1) if len(O) else np.full(24,9.); k = int(np.argmax(gap))
        if gap[k]<.035: continue
        ln,t0,mid = path(X[c[k]],T1); best = None
        if len(ln)<20: continue
        for size in range(len(SIZES)-4 if early else len(SIZES)):
            if best and best[0]>1: break
            Lh,Wh = SIZES[size]
            if Wh>gap[k]+.09: continue
            for ang in rng.random(2 if early else 3)*6.2832:
                Q,okk = discs(ln,ang,Lh,Wh); s0,s1 = run(Q,okk,Wh,t0,mid); n1 = s1-s0
                if n1<(40 if early else 20): continue
                score = min(n1/40,1)*(.3+Lh*Wh*14)+(1 if n1>=38 else 0)
                if best is None or score>best[0]: best = (score,ang,size,s0,s1,Q)
        if best: _,ang,size,s0,s1,Q = best; take(ln,ang,size,t0,s0,s1,Q)
        if turn2==2599: print(n,'long',len(riders),flush=True)
    riders = np.array(riders,np.float32); alive = np.zeros(PERIOD,int)
    for r in riders: alive[(int(r[2])+np.arange(int(r[1])))%PERIOD] += 1
    cov = []
    for T1 in range(0,PERIOD,20): O = occ[T1,:cnt[T1]]; hit = (np.linalg.norm(X[::7,None]-O[None,:,:3],axis=2)<O[None,:,3]).any(1); cov.append((hit.mean(),hit[face[::7]&(clear[::7]>.05)].mean()))
    Z = np.concatenate(paths).astype(np.float32); mv = np.concatenate([np.diff(q[:,:3],axis=0) for q in paths])/STEP
    np.savez(TMP+'/stream%d.npz'%w,lines=Z,riders=riders); print('STREAM',n,'heat',turn,'riders',len(riders),'alive',alive.min(),alive.max(),'ride',np.percentile(riders[:,1],[10,50,90]),'down/up/out/in/still',np.round([(mv[:,1]<-.5).mean(),(mv[:,1]>.5).mean(),(mv[:,0]>.5).mean(),(mv[:,0]<-.5).mean(),(np.linalg.norm(mv,axis=1)<.3).mean()],2),'covered',np.round(np.mean(cov,0),2),'face',np.round(np.mean([(np.linalg.norm(X[front&(clear>.05)][::5,None]-occ[T1,:cnt[T1]][None,:,:3],axis=2)<occ[T1,:cnt[T1]][None,:,3]).any(1).mean() for T1 in range(0,PERIOD,20)]),2),'free',np.round([(clear[front]>z).mean() for z in (.05,.08,.12)],2),flush=True)
def even(Z,R):      # every path drawn round: no corners, no change of pace, no jerk in how the skin tilts under it
    Z = Z.copy(); k = np.exp(-.5*(np.arange(-7,8)/2.6)**2); k /= k.sum()
    for q in R:
        a,n = int(q[0]),int(q[1]); p = Z[a:a+n]; w = min(7,n-1); pad = np.r_[2*p[0]-p[w:0:-1],p,2*p[-1]-p[-2:-w-2:-1]]; ks = k[7-w:8+w]/k[7-w:8+w].sum(); o = np.stack([np.convolve(pad[:,c],ks,'valid') for c in range(9)],1); d = np.r_[0,np.cumsum(np.linalg.norm(np.diff(o[:,:3],axis=0),axis=1))]
        if d[-1]>1e-3: u = np.linspace(0,1,n)*.75+(d/d[-1])*.25; t = np.interp(np.linspace(0,1,n),u,np.arange(n)); o = np.stack([np.interp(t,np.arange(n),o[:,c]) for c in range(9)],1)
        o[:,3:6] = unit(o[:,3:6]); e = o[:,6:9]; e = unit(e-o[:,3:6]*np.einsum('ij,ij->i',e,o[:,3:6])[:,None]); o[:,6:9] = e; o[:,0] = np.maximum(o[:,0],0); Z[a:a+n] = o
    return Z
def join():
    R = [np.load(TMP+'/stream%d.npz'%w) for w in range(len(WHO))]; out = b''; count = []; steps = []
    for r in R: Z = even(r['lines'],r['riders']); Z[:,:3] /= 3.; out += np.round(np.clip(Z,-1,1)*32767).astype(np.int16).tobytes(); count.append(len(r['riders'])); steps.append(len(Z))
    if len(out)%4: out += b'\0\0'
    for r in R: out += r['riders'].astype(np.float32).tobytes()
    open(H+'/stream.bin','wb').write(gzip.compress(out,7)); json.dump(dict(step=STEP,period=PERIOD,steps=steps,riders=count),open(H+'/stream.json','w')); print('STREAM saved MB',round(os.path.getsize(H+'/stream.bin')/1e6,2),count)
a = sys.argv[-1]; join() if a=='join' else place(int(a))

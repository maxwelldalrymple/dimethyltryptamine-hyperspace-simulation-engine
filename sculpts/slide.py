# The paths the molecules glide along. Run after the figures are baked: blender -b --python slide.py
# From every point of skin: where you come out after gliding REACH heads up or down over the surface. The shader goes smoothly between the two, so a molecule can travel far and never leave the skin.
import numpy as np, json, gzip, os
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read())
get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
kind = get('stat')[:,0]; T = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); out = []; REACH, STEPS = .46, 8
her = get('pos_her')[:,:3]/32767*6; EX, ER = D['eye'][0], D['eyeR']; hx = np.abs(her[:,0]); clear = np.minimum(np.minimum(np.hypot((hx-EX)/ER*.9,her[:,1]/ER*1.15)/1.85,np.hypot(hx/.30,(her[:,1]+.555)/.135)),np.maximum(hx/.185,np.abs(her[:,1]+.215)/.255)); free = np.where((kind==0)&(her[:,2]>.1),np.clip((clear-1.02)/.75,0,1),1.); free = free*free*(3-2*free)      # nothing glides over the eyes, the nose and the lips: the molecules go round them
for w,n in enumerate(D['people']):
    P = (get('pos_'+n)[:,:3]/32767*6).astype(float); F = T[(kind[T]==0).all(1)|(kind[T]==1).all(1)|(kind[T]==5).all(1)]; tr = BVHTree.FromPolygons(P.tolist(),F.tolist()); use = np.unique(F); side = np.where(P[:,0]<0,-1.,1.); E = np.zeros((len(F),2),int); edges = np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); deg = np.bincount(edges.ravel(),minlength=len(P))
    for sign in (1,-1):
        Q = P.copy(); Q[:,0] = np.abs(Q[:,0])
        for _ in range(STEPS):
            for i in use:
                q = Q[i]; _,nn,_,_ = tr.find_nearest(q); nn = np.array(nn); d = np.array([.75*np.sin(q[1]*1.9+w)*min(q[0]/.28,1.),-1.,.35*np.sin(q[0]*2.3+w*1.7)]); d -= nn*(d@nn); d /= max(np.linalg.norm(d),.45); c,_,_,_ = tr.find_nearest(q+d*sign*REACH/STEPS); c = np.array(c); c[0] = max(c[0],0.); Q[i] = c
        S = Q-np.c_[np.abs(P[:,0]),P[:,1:]]      # neighbours agree, so the glide is smooth
        base = np.c_[np.abs(P[:,0]),P[:,1:]]; m = deg>0; area = lambda X: np.linalg.norm(np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]),axis=1)+1e-9; A0 = area(base); A0w = np.bincount(F.ravel(),np.repeat(A0,3),len(P))+1e-9
        def mean(X,k):
            for _ in range(k): a = np.zeros_like(X); np.add.at(a,edges[:,0],X[edges[:,1]]); np.add.at(a,edges[:,1],X[edges[:,0]]); X[m] = X[m]*.5+.5*(a[m].T/deg[m]).T
            return X
        S = mean(S*free[:,None],30)*free[:,None]
        for turn in range(14):      # where the paths bunch or spread (chin, rim) the glide is made shorter, until the skin's grain stays even
            for i in use: S[i] = np.array(tr.find_nearest(base[i]+S[i])[0])-base[i]
            r = np.sqrt(np.bincount(F.ravel(),np.repeat(area(base+S),3),len(P))/A0w); r = mean(r.copy(),6); worst = np.minimum(r,1/np.maximum(r,.05)); hold1 = np.where(worst<.72,.72,1.); hold1 = mean(hold1.copy(),25)
            if turn<13: S = mean(S*hold1[:,None],8)*np.minimum(1,free*4)[:,None]
        r[~m] = 1
        S[:,0] *= side; out.append(np.round(np.clip(np.c_[S,np.clip(r,.3,1.6)-1],-1,1)*32767).astype(np.int16)); print('SLIDE',n,sign,'far',round(float(np.linalg.norm(S[use],axis=1).mean()),3),'grain',np.percentile(r[use],[1,10,50,90,99]).round(2),flush=True)
open(H+'/slide.bin','wb').write(gzip.compress(np.array(out).tobytes(),7)); print('SLIDE saved',os.path.getsize(H+'/slide.bin')//1024,'kB')

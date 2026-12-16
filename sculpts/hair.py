# The beard of Zeus, lock by lock. blender -b --python hair.py
# After the marble Zeus the owner sent (2026-12-13), measured with the eye-to-mouth distance as the ruler: hair .44 above the skull, parted in the middle and rising off the brow, half a head out at each side, waves .42 long, down to the shoulders, ends rolled into curls;
# a moustache that falls round the mouth; a beard as wide as the face, down to the collar bones, all snail curls. Every lock is a line with a root on the skin. How it waves, rolls and flows is worked out live (hair.js).
import numpy as np, json, gzip, os
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+'/figures.json')); raw = gzip.decompress(open(H+'/figures.bin','rb').read()); rng = np.random.default_rng(12)
get = lambda n: np.frombuffer(raw,D['arrays'][n]['type'],int(np.prod(D['arrays'][n]['shape'])),D['arrays'][n]['at']).reshape(D['arrays'][n]['shape'])
P = get('pos_zeus')[:,:3]/32767*6; stat = get('stat'); kind = stat[:,0]; T = get('ids')[get('index')[:D['near']]].reshape(-1,3).astype(int); T = T[((kind[T]==0)|(kind[T]==1)).all(1)&(stat[T][:,:,2]<128).all(1)]
tree = BVHTree.FromPolygons(P.tolist(),T.tolist()); unit = lambda v: v/(np.linalg.norm(v)+1e-9); RINGS = 30
def near(q): c,n,i,d = tree.find_nearest(q.tolist()); c = np.array(c); n = np.array(n); s = (q-c)@n; return c,n,np.sign(s)*d if abs(s)>1e-6 else 0.
a,b,c = (P[T[:,i]] for i in range(3)); cr = np.cross(b-a,c-a); ar = np.linalg.norm(cr,axis=1); M = 60000; t = rng.choice(len(T),M,p=ar/ar.sum()); u = rng.random((M,2)); u = np.where(u.sum(1,keepdims=True)>1,1-u,u); L3 = np.c_[1-u.sum(1),u]; X = np.einsum('ij,ijk->ik',L3,P[T[t]]); NX = cr[t]/ar[t][:,None]; JW = np.einsum('ij,ij->i',L3,stat[T[t]][:,:,1]/255.)
x,y,z = np.abs(X[:,0]),X[:,1],X[:,2]
line = .56-.50*np.clip(x/.60,0,1)**3.0      # the hairline: high in the middle, falling at the temples
scalp = np.where(z>.05,y>line,(y>-.62-.25*np.clip(-z,0,1)))&(y<1)&~((z>-.35)&(z<=.05)&(y<-.18))&~((x>.69)&(z>-.62)&(z<-.1)&(y<.1)&(y>-.5))
cheek = -.12-.56*np.clip((.74-x)/.36,0,1)**.8
beard = (z>-.12)&(y<np.where(x<.36,-.745+.035*np.clip(x/.3,0,1)**2,cheek))&(y>-1.12)&(z>.02+.0*x)
heavy = 1+1.6*np.clip((z+.15)/.35,0,1)*np.clip((y-.0)/.3,0,1)      # thickest where it frames the face
def spread(mask,count,lay):      # roots evenly over a region
    I = np.where(mask)[0]; got = [rng.choice(I)]; d = np.linalg.norm(X[I]-X[got[0]],axis=1)
    while len(got)<count: k = int(np.argmax(d*heavy[I]*(.85+.3*rng.random(len(I))))); got.append(I[k]); d = np.minimum(d,np.linalg.norm(X[I]-X[I[k]],axis=1))
    return got
locks = []
def finish(pts,jaw,kind1,w,th,R,turns,beta,amp,lam,layer,off=0.):      # thirty even steps; the last ones roll up
    pts = np.array(pts); s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; roll = int(round(RINGS*(.0 if turns<.1 else .34 if kind1 else .24))); m = RINGS-roll; g = np.linspace(0,s[-1],m); Q = np.stack([np.interp(g,s,pts[:,i]) for i in range(3)],1)
    for _ in range(3): Q[1:-1] = Q[1:-1]*.5+.25*(Q[:-2]+Q[2:])
    Tn = np.gradient(Q,axis=0); Tn /= np.linalg.norm(Tn,axis=1)[:,None]+1e-9; N = np.array([near(q)[1] for q in Q]); out = Q*np.array([1,0,1])-np.array([0,0,-.15]); out /= np.linalg.norm(out,axis=1)[:,None]+1e-9; N = N*.5+out*.8
    for _ in range(4): N[1:-1] = N[1:-1]*.5+.25*(N[:-2]+N[2:])
    N -= Tn*np.einsum('ij,ij->i',N,Tn)[:,None]; N /= np.linalg.norm(N,axis=1)[:,None]+1e-9; ext = s[-1]+np.linspace(0,1,roll+1)[1:]*turns*6.28*R*.7
    Q = np.r_[Q,np.repeat(Q[-1:],roll,0)]; Tn = np.r_[Tn,np.repeat(Tn[-1:],roll,0)]; N = np.r_[N,np.repeat(N[-1:],roll,0)]; arc = np.r_[g,ext]+off; uu = np.r_[np.zeros(m),np.linspace(0,1,roll+1)[1:]]; f = np.linspace(0,1,RINGS); wide = w*np.minimum(1,.16+f*5)*np.clip((1-f)/.16,.12,1)**.6*(1-.42*uu)
    locks.append((np.c_[Q,arc,Tn,wide,N,uu],[rng.random(),R,turns,beta,kind1,jaw,amp,lam,th/w,layer,s[-1],0])); 
def grow(i,h,length,d0,keep,drop,kind1,face=True):      # falls from its root, stays h off the skin, beside the face
    q = X[i].copy(); n = NX[i]; d = unit(d0); pts = [q-n*.03]; ds = .05; q = q+n*.02; gone = 0
    while gone<length:
        c1,n1,dist = near(q); want = h*min(1,.25+gone/.28); push = (want-dist)*(1.6 if dist<want else .55); down = np.array([0,-1.,0]); tgt = down*drop+n1*np.clip(push*5,-.8,1.6); d = unit(d*keep+(1-keep)*unit(tgt-.0*n1)); q = q+d*ds; gone += ds
        c1,n1,dist = near(q)
        if dist<want*.55: q = q+n1*(want*.55-dist)
        if face and q[2]>.05 and -1.1<q[1]<.55:
            lim = .57+.04*np.sin(q[1]*3)+h*.45
            if abs(q[0])<lim: q[0] += (np.sign(q[0]) or 1)*(lim-abs(q[0]))*.5
        pts.append(q.copy())
    return pts
# beard: three layers with ends at every height, so snail curls cover it; up the cheeks to the ears (no hair on the head: owner, 2026-12-13)
for lay,(count,h0,lo,hi) in enumerate([(120,.035,.30,.80),(150,.10,.18,.90),(330,.17,.12,1.02)]):
    for i in spread(beard,count,lay)+(spread(beard&(x<.07)&(y>-.80),9,lay) if lay<2 else []):
        p = X[i]; mid = np.clip(1-abs(p[0])/.70,0,1); side = np.clip((p[1]+.75)/.5,0,1); d0 = NX[i]*(.8+.4*lay/2)+np.array([p[0]*.1,-.8,.15]); length = rng.uniform(lo,hi)*(.42+.56*mid); w = rng.uniform(.024,.036)+.004*(lay==2); pts = grow(i,h0*rng.uniform(.8,1.2)*(.55+.6*mid)*(1-.45*side),length,d0,.70,1.,1,False); off = 0.
        if lay==2 and len(pts)>6:      # the outer layer shows only its last stretch and comes out from between the others, so rows of curls lie over each other
            cut = len(pts)-int(rng.integers(4,7)); off = cut*.05; pts = pts[cut:]; n0 = near(pts[0])[1]; pts = [q-n0*.07*(1-k/len(pts))**2 for k,q in enumerate(pts)]
        finish(pts,float(JW[i])*.6+.4*float(p[1]<-.6),1,w,w*.80,rng.uniform(.040,.066)*(1-.25*side),rng.uniform(1.3,2.1),rng.normal()*.5+(0 if rng.random()<.5 else 3.1416),rng.uniform(.016,.028),rng.uniform(.16,.23),lay/2,off)
# moustache: two wings in three layers from under the nose, out and down round the mouth, each lock ending in a curl somewhere along the way
for sx in (-1,1):
    for k in range(54):
        f = rng.random(); lay = k%3; stop = rng.uniform(2.0,5.); start = 0 if k%2 else rng.uniform(0,1.6); way = np.array([[.015+.05*f,-.455-.065*f],[.15+.06*f,-.465-.075*f],[.29+.08*f,-.525-.085*f],[.385+.10*f,-.675-.05*f],[.42+.13*f,-.84],[.40+.17*f,-.97]]); way[:,1] -= .02*lay*np.array([0,0,.5,1,1,1]); g = np.linspace(start,max(stop,start+1.3),26); pts = []
        for e in g: xx = np.interp(e,range(6),way[:,0]); yy = np.interp(e,range(6),way[:,1]); hit = tree.ray_cast([sx*xx,yy,2.],[0,0,-1]); zz = hit[0][2] if hit[0] else .5; pts.append([sx*xx,yy,zz+.004+(.018+.034*lay)*min(1,.15+(e-start)/.9)+.03*max(0,e-3)])
        finish(pts,.15,2,.022+.010*rng.random(),.021,rng.uniform(.030,.048),1.2+.8*rng.random(),(0 if sx>0 else 3.1416)+.4*rng.normal(),rng.uniform(.013,.022),rng.uniform(.16,.22),lay/2,.12)
# a lock that hangs alone in the air, away from all the others, goes
E = np.array([l[0][9:,:3] for l in locks]); O = E[:,::3].reshape(-1,3); who = np.repeat(np.arange(len(E)),E[:,::3].shape[1]); lone = []
for i,e in enumerate(E): dd = np.sort(np.linalg.norm(O[who!=i][None]-e[::4,None],axis=2),axis=1)[:,6]; lone.append(dd.max())
lone = np.array(lone); keepers = [i for i in range(len(locks)) if lone[i]<.11]; print('HAIR strays gone',len(locks)-len(keepers),'farthest',np.sort(lone)[-6:].round(2)); locks = [locks[i] for i in keepers]
order = np.argsort([-l[1][9]*2-l[0][:,7].max()+(1 if i%3 else -1) for i,l in enumerate(locks)]); locks = [locks[i] for i in order]      # far away only the first of them are drawn: the outer and the widest
A = np.array([l[0] for l in locks],np.float32).reshape(len(locks),RINGS*3,4); B = np.array([l[1] for l in locks],np.float32).reshape(len(locks),3,4); open(H+'/hair.bin','wb').write(gzip.compress(np.concatenate([B,A],1).astype(np.float32).tobytes(),7)); json.dump(dict(locks=len(locks),rings=RINGS),open(H+'/hair.json','w'))
k = np.array([l[1][4] for l in locks]); Q = np.concatenate([l[0][:,:3] for l in locks]); print('HAIR locks',len(locks),[int((k==i).sum()) for i in range(3)],'box',Q.min(0).round(2),Q.max(0).round(2),'kB',os.path.getsize(H+'/hair.bin')//1024,'nan',np.isnan(A).any())

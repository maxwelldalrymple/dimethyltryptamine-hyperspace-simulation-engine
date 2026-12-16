# The solid pieces of the face rooms that can move by themselves: the giant's head and the eight small heads and both hands with every finger: all modelled, heads.py.
# What was behind them is painted in from the rest of the picture (back.webp, back.bin). heads.bin: the solids.
# Run after relief.py: blender -b --python pieces.py -- sculpts/face-room.png
import os; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE+'/relief.py').read(); exec(src[:src.index("out = np.stack(")].replace("H = os.path.dirname(os.path.abspath(__file__))","H = HERE")); T = os.environ.get('LOOK','/private/tmp/claude-503/s/154346197987/scratchpad/mural')+'/'
TURNS = R.copy()
def cut(m,r=6): a = np.mean([guided(m.astype(float),col[...,i],r,.0012) for i in range(3)],0); a = box(a,1)>.5; return (a&wider(m.astype(float),5).astype(bool))|(wider((~m).astype(float),6)<.5)      # an outline, drawn to the edge the picture has there
def deep(m,n=135):      # how far inside, in points of the picture
    d = np.zeros(m.shape); a = m.copy()
    for k in range(n):
        if not a.any(): break
        d += a; p = np.pad(a,1); b = p[1:-1,1:-1]&p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]
        if k%5 in (1,3): b &= p[:-2,:-2]&p[:-2,2:]&p[2:,:-2]&p[2:,2:]
        a = b
    return box(d,1)*2
crownP = inside([(600,492),(597,262),(655,225),(722,240),(745,185),(800,165),(800,530),(600,530)]); snout = inside([(762,1030),(800,1030),(800,1146),(782,1140),(764,1090)]); giant = cut(face|ear|jaw|snout)|crownP; H1 = [cut(h) for h in heads]; HAND = cut(hand|arm); HAND &= ~giant; x,y = half[...,0],half[...,1]
# --- the giant's head and the small ones are modelled: heads.py
SKIN = HAND&~inside([(491.0, 1005.0), (494.0, 1115.0), (504.0, 1159.0), (555.0, 1176.0), (607.5, 1222.5), (626.0, 1265.0), (710.0, 1265.0), (710.0, 980.0), (510.0, 980.0)])&~inside([(276.0, 1061.0), (312.5, 1048.5), (380.0, 987.0), (410.0, 966.0), (460.0, 944.0), (512.5, 940.0), (410.0, 898.0), (370.0, 914.0), (330.0, 949.0), (295.0, 994.0), (266.0, 1050.0)])      # the hand's own colours, without the wall that shows between the fingers
import sys; sys.path.insert(0,H); import heads as HE; B3 = HE.build(A,SKIN); k = B3['sheet']; k = np.concatenate([undo(k[...,:3]),k[...,3:]],-1); i = bpy.data.images.new('skin',k.shape[1],k.shape[0],alpha=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(np.clip(k,0,1)[::-1].astype(np.float32).ravel()); i.filepath_raw = H+'/skin.webp'; i.file_format = 'WEBP'; i.save(quality=92)
q = np.zeros((len(B3['P']),12),np.int16); q[:,:3] = np.clip(B3['P']/2,-1,1)*32767; q[:,3:5] = B3['N'][:,:2]*32767; q[:,5] = np.where(B3['N'][:,2]<0,-1,1)*(B3['I']+1); q[:,6:8] = np.clip(B3['U'],0,1)*32767; q[:,8] = np.clip(B3['S'],0,1)*32767; q[:,9] = B3['W']*32767; q[:,10] = B3['J']*32767; q[:,11] = B3['K']
K = B3['K'].astype(int); cell = np.where(B3['I']>8,.0085,np.where(K==3,.0042,np.where(B3['I']==0,.0075,.0060)))[:,None]; key = np.c_[np.floor(B3['P']/cell).astype(int),B3['I'],K,np.round(B3['J']*2).astype(int)]; _,first,inv = np.unique(key,axis=0,return_index=True,return_inverse=True); far = first[inv.ravel()][B3['T'][(K[B3['T'][:,0]]<7)|(K[B3['T'][:,0]]>9)]]; far = far[(far[:,0]!=far[:,1])&(far[:,1]!=far[:,2])&(far[:,0]!=far[:,2])]; far = far[np.unique(np.sort(far,1),axis=0,return_index=True)[1]]      # the same heads, plainly, for the rooms ahead and behind
open(H+'/heads.bin','wb').write(gzip.compress(q.tobytes()+B3['T'].astype(np.uint32).tobytes()+far.astype(np.uint32).tobytes(),7)); print('PIECES plain heads',len(far)); json.dump(dict(points=len(q),triangles=len(B3['T']),plain=len(far),at=[np.round(p.A,5).tolist() for p in B3['poses']],turn=[np.round(p.turn,5).tolist() for p in B3['poses']],lift=round(float(B3['lift']),5),hinge=np.round(B3['hinge'],5).tolist(),bones=B3['bones'],reach=B3['reach'],flex=B3['flex'],elbow=B3['elbow'],wrist=B3['wrist'],stuff=[[x/1600,1-y/1600] for x,y in B3['stuff']],gape=float(B3['gape'])),open(H+'/heads.json','w')); print('PIECES heads',len(q),len(B3['T']),os.path.getsize(H+'/heads.bin')//1024,os.path.getsize(H+'/skin.webp')//1024)
# --- what is behind them
gone = giant; gone = wider((gone|HAND|np.any(H1,0)).astype(float),5)>.5; rng = np.random.default_rng(5); PR = 3
def down(a): return a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,*a.shape[2:]).mean((1,3))
levels = [(col,gone)]
while levels[-1][0].shape[0]>100: c0,g0 = levels[-1]; levels.append((down(c0),down(g0.astype(float))>.2))
off = [(a,b) for a in range(-PR,PR+1) for b in range(-PR,PR+1)]; oy,ox = np.array(off).T
def solve(im,g,nn,rounds,sweeps):
    n = im.shape[0]; ty,tx = np.where(wider(g.astype(float),PR)>.5); ok = (ty>=PR)&(ty<n-PR)&(tx>=PR)&(tx<n-PR); ty,tx = ty[ok],tx[ok]; good = wider(g.astype(float),PR)<.5; good[:PR] = good[-PR:] = False; e1 = n/1600; good[int(1030*e1):int(1115*e1)+1,int(470*e1):int(1130*e1)+1] = False; b1 = int(26*e1)+PR; good[:b1] = good[-b1:] = False; good[:,:b1] = good[:,-b1:] = False; good[:,:PR] = good[:,-PR:] = False; sy,sx = np.where(good); idx = -np.ones((n,n),int); idx[ty,tx] = np.arange(len(ty))
    if nn is None: k = rng.integers(len(sy),size=len(ty)); ny,nx = sy[k],sx[k]
    else:
        ny = np.clip(nn[0][ty//2,tx//2]*2+ty%2,PR,n-PR-1); nx = np.clip(nn[1][ty//2,tx//2]*2+tx%2,PR,n-PR-1); bad = ~good[ny,nx]; k = rng.integers(len(sy),size=len(ty)); ny = np.where(bad,sy[k],ny); nx = np.where(bad,sx[k],nx)
    for it in range(rounds):
        Tp = im[ty[:,None]+oy,tx[:,None]+ox].reshape(len(ty),-1).astype(np.float32); cost = lambda a,b: ((im[a[:,None]+oy,b[:,None]+ox].reshape(len(ty),-1).astype(np.float32)-Tp)**2).sum(1); best = cost(ny,nx)
        def tryit(a,b):
            global_ok = (a>=PR)&(a<n-PR)&(b>=PR)&(b<n-PR); a,b = np.clip(a,PR,n-PR-1),np.clip(b,PR,n-PR-1); u = global_ok&good[a,b]; c = np.where(u,cost(a,b),1e9); w = c<best; ny[w],nx[w],best[w] = a[w],b[w],c[w]
        for sw in range(sweeps):
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)): j = idx[np.clip(ty+dy,0,n-1),np.clip(tx+dx,0,n-1)]; h = j>=0; tryit(np.where(h,ny[j]-dy,ny),np.where(h,nx[j]-dx,nx))
            r = n//2
            while r>=1: tryit(ny+rng.integers(-r,r+1,len(ty)),nx+rng.integers(-r,r+1,len(ty))); r //= 3
        acc = np.zeros((n*n,3)); ww = np.zeros(n*n); wt = np.exp(-best/(2*np.percentile(best,60)+1e-6))+1e-3
        for a,b in off: t = (ty+a)*n+tx+b; v = im[ny+a,nx+b]; ww += np.bincount(t,wt,n*n); acc += np.stack([np.bincount(t,wt*v[:,c],n*n) for c in range(3)],-1)
        im = np.where(g[...,None]&(ww.reshape(n,n,1)>0),acc.reshape(n,n,3)/np.maximum(ww,1e-9).reshape(n,n,1),im)
    Ny,Nx = np.mgrid[0:n,0:n]; Ny[ty,tx] = ny; Nx[ty,tx] = nx; return im,(Ny,Nx)
im,g = levels[-1]; f = im*~g[...,None]; w = (~g).astype(float)      # first guess: the colours round about, spread in
for r in (1,2,4,8,16,30): a = box(box(f,r),r); b = box(box(w,r),r); h = (w<.5)&(b>.02); f = np.where(h[...,None],a/np.maximum(b,1e-6)[...,None],f); w = np.where(h,1,w)
im = np.where(g[...,None],f,im); nn = None
for k in range(len(levels)-1,-1,-1):
    c0,g0 = levels[k]
    if nn is not None: im = np.where(g0[...,None],np.repeat(np.repeat(im,2,0),2,1),c0)
    im,nn = solve(im,g0,nn,[3,6,10,14,14][min(k,4)],2); print('PIECES filled at',im.shape[0])
big = np.repeat(np.repeat(im,2,0),2,1); Y,X = np.mgrid[0:W,0:W]; sharp = A[np.clip(nn[0][Y//2,X//2]*2+Y%2,0,W-1),np.clip(nn[1][Y//2,X//2]*2+X%2,0,W-1)]; soft = blur(np.repeat(np.repeat(gone.astype(float),2,0),2,1),2)[...,None]; fill = big+(sharp-blur(sharp,2))*.9; back = A*(1-soft)+np.clip(.35*fill+.65*sharp,0,1)*soft
save(undo(back),H+'/back.webp'); lum2 = back.mean(-1).reshape(N,2,N,2).mean((1,3)); fine2 = np.clip((blur(lum2,1)-blur(lum2,9))*2.2,-.6,1); zb = Z*(1-blur(gone.astype(float),3)); zb = np.clip(np.minimum(zb,.30)+.10*fine2*blur(gone.astype(float),3)+.03*blur(lum2,4),0,1)
# --- the wall's own hoses and rings, built: half-round cords along every line of it. Those that reach the picture's edge run on past it
import carve; lb = back.mean(-1); turn1 = TURNS*(~gone)[...,None]; own = np.where(turn1[...,2]>0,np.round(turn1[...,0]*977)*4099+np.round(turn1[...,1]*983)+9e6,0); big2 = lambda a: np.repeat(np.repeat(a,2,0),2,1); ow = big2(own); yy,xx = np.mgrid[0:1600,0:1600]; px1,py1 = (xx+.5)/800-1,1-(yy+.5)/800; frame = np.maximum(abs(px1),abs(py1))<.900; hidden = blur(big2(np.clip(deep(gone,40)/40,0,1)),2)>.6; VP,VM,VI,nv = [],[],[],0; th5 = np.radians([-25,32,90,148,205])
def lay1(C,Tn,r,ext):
    global nv
    m = len(C); tp = np.r_[.3,.75,np.ones(max(m-4,0)),.75,.3][:m] if ext is None else np.ones(m)*(1+np.array(ext)/.9)*np.r_[np.ones(m-3),.85,.6,.2]; rr = r*tp
    for i in range(m): VP.append(np.c_[np.tile(C[i],(5,1)),np.full(5,-1. if ext is None else ext[i])]); VM.append(np.c_[np.tile(Tn[i],(5,1)),np.cos(th5)*rr[i],np.sin(th5)*rr[i]])
    for i in range(m-1):
        for j in range(4): q = nv+i*5+j; VI.extend([[q,q+1,q+6],[q,q+6,q+5]])
    nv += m*5
found = []
for o in [0.]+[v for v in np.unique(own) if v>0]:
    mk = (ow==o)&frame&~hidden
    if o and mk.sum()<150: continue
    found += carve.trace(lb,mk,(7.5,4.6,2.8) if o==0 else (4.,2.5,1.7),hi=.030 if o==0 else .022)
for p,r,s1,shut in found:
    P = p.copy(); [P.__setitem__(slice(1,-1),P[:-2]*.25+P[1:-1]*.5+P[2:]*.25) for _ in range(2)]
    if len(P)<4: continue
    C = np.c_[P[:,0]/800-1,1-P[:,1]/800]; Tn = np.gradient(C,axis=0); Tn /= np.linalg.norm(Tn,axis=1,keepdims=True)+1e-9
    if len(C)>14 and r<6: k = np.r_[0:len(C)-1:2,len(C)-1] if r>4 else np.arange(len(C)); C,Tn = C[k],Tn[k]
    lay1(C,Tn,r/800,None)
    for e,t1 in ((C[-1],Tn[-1]),(C[0],-Tn[0])):
        m1 = np.abs(e).max(); out1 = np.where(np.abs(e)==m1,np.sign(e),0)
        if m1>.880 and r>2.5 and t1@out1>.25: b = e*(.9/m1); w1 = np.linspace(0,.42,22); lay1(np.tile(b,(22,1)),np.tile(t1 if e is C[-1] else t1,(22,1)),r/800,w1.tolist())
VP,VM,VI = np.concatenate(VP).astype(np.float32),np.concatenate(VM).astype(np.float32),np.array(VI,np.uint32); open(H+'/hoses.bin','wb').write(gzip.compress(VP.tobytes()+VM.tobytes()+VI.tobytes(),7)); json.dump(dict(points=len(VP),triangles=len(VI)),open(H+'/hoses.json','w')); print('PIECES hoses',len(found),'lines',len(VP),'points',len(VI),'triangles')
shade = blur((giant|HAND|np.any(H1,0)).astype(float),12); rest = np.stack([zb,np.maximum(blur(bg.astype(float),5),blur(gone.astype(float),5)),np.zeros((N,N)),shade],-1); keep = TURNS*(~gone)[...,None]
open(H+'/back.bin','wb').write(gzip.compress(rest.astype(np.float16).tobytes()+keep.astype(np.float16).tobytes(),7)); print('PIECES',[(n,os.path.getsize(H+'/'+n)//1024) for n in ('heads.bin','back.bin','back.webp')])
m3 = np.stack([giant,HAND,np.any(H1,0)],-1).astype(float); save(back,T+'back.png'); save(np.repeat(np.repeat(m3,2,0),2,1)*.45+A*.55,T+'cuts.png')

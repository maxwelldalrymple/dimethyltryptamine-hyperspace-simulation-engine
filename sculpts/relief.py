# The owner's picture as a wall with real depth: art.webp (the picture, its colours set so that they come out of the sim's own colouring as they are)
# and relief.bin: how far each point stands out, what moves with what, and which round things turn. Run: blender -b --python relief.py -- sculpts/face-room.png
import bpy,numpy as np,sys,gzip,os,json
H = os.path.dirname(os.path.abspath(__file__)); im = bpy.data.images.load(sys.argv[sys.argv.index('--')+1]); W = im.size[0]; A = np.array(im.pixels[:],np.float32).reshape(W,W,4)[::-1,:,:3].astype(float)
B = 13; A[:B] = A[2*B-1:B-1:-1]; A[-B:] = A[-B-1:-2*B-1:-1]; A[:,:B] = A[:,2*B-1:B-1:-1]; A[:,-B:] = A[:,-B-1:-2*B-1:-1]      # its black frame
def box(a,r):
    for ax in (0,1):
        n = a.shape[ax]; p = np.concatenate([np.take(a,[0]*(r+1),ax),a,np.take(a,[-1]*r,ax)],ax); c = np.cumsum(p,ax); a = (np.take(c,range(2*r+1,n+2*r+1),ax)-np.take(c,range(0,n),ax))/(2*r+1)
    return a
blur = lambda a,r: box(box(box(a,r),r),r)
def save(a,n,q=92): i = bpy.data.images.new(n,a.shape[1],a.shape[0]); i.pixels.foreach_set(np.concatenate([np.clip(a,0,1),np.ones(a.shape[:2]+(1,))],-1)[::-1].astype(np.float32).ravel()); i.filepath_raw = n; i.file_format = 'WEBP' if n.endswith('webp') else 'PNG'; i.save(quality=q) if n.endswith('webp') else i.save()
# --- colour: undo what the last step of the sim does to it
def undo(a):
    lin = np.where(a<=.04045,a/12.92,((np.maximum(a,0)+.055)/1.055)**2.4); X = np.linspace(0,1.2,4001); f = X*X*(1.9-.75*X)*.75+X*.42; g = f*f*(3-2*np.minimum(f,1))*.62+f*.62; c = np.interp(lin,g,X); grey = (c@np.array([.25,.65,.10]))[...,None]; c = grey+(c-grey)/1.47
    return np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
save(undo(A),H+'/art.webp')
# --- depth, traced part by part on the left half, in the picture's own points
N = 800; gx,gy = np.meshgrid((np.arange(N)+.5)*1600/N,(np.arange(N)+.5)*1600/N); half = np.stack([np.where(gx<800,gx,1599-gx),gy],-1); Z = np.zeros((N,N)); ss = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def seg(a,b): a,b = np.array(a,float),np.array(b,float); d = b-a; t = np.clip(((half-a)@d)/(d@d+1e-9),0,1); return np.linalg.norm(half-a-t[...,None]*d,axis=-1),t
def inside(P):
    r = np.zeros((N,N),bool); x,y = half[...,0],half[...,1]
    for (x0,y0),(x1,y1) in zip(P,P[1:]+P[:1]):
        if y0!=y1: r ^= ((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
dome = lambda d,R: np.sqrt(np.clip(1-(1-np.clip(d/R,0,1))**2,0,1))
def poly(P,base,amp,R,close=True):
    global Z; e = list(zip(P,P[1:]+P[:1])); d = np.min([seg(a,b)[0] for a,b in e if not (a[0]>=799 and b[0]>=799)],0); m = inside(P); Z = np.where(m,np.maximum(Z,base+amp*dome(d,R)),Z); return m
def limb(J,base,amp):      # x,y,radius,extra height
    global Z; M = np.zeros((N,N),bool); L = np.zeros((N,N)); tot = sum(np.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(J,J[1:])); at = 0
    for a,b in zip(J,J[1:]): d,t = seg(a[:2],b[:2]); r = a[2]*(1-t)+b[2]*t; z = a[3]*(1-t)+b[3]*t; m = d<r; l = np.hypot(b[0]-a[0],b[1]-a[1]); Z = np.where(m,np.maximum(Z,base+z+amp*dome(r-d,r)),Z); L = np.where(m,np.maximum(L,1-(at+t*l)/tot),L); at += l; M |= m
    return M,L
bump = lambda x,y,sx,sy: np.exp(-((half[...,0]-x)/sx)**2-((half[...,1]-y)/sy)**2)
poly([(585,950),(800,950),(800,1600),(690,1600),(640,1300),(590,1200)],.08,.12,90); poly([(600,492),(597,262),(655,225),(722,240),(745,185),(800,165),(800,500)],.11,.09,110)
face = poly([(566,640),(572,565),(606,512),(680,494),(742,512),(800,500),(800,1030),(700,1010),(600,962),(566,900),(548,800),(556,715)],.26,.26,210); ear = poly([(452,770),(480,752),(515,775),(542,850),(556,922),(530,947),(500,930),(470,875),(450,815)],.20,.10,38)
Z += face*(.13*np.exp(-(half[...,0]-800)**2/34**2)*ss(540,690,gy)*ss(738,705,gy)+.05*bump(800,690,62,30)+.07*bump(740,545,70,24)-.10*bump(675,606,62,42)+.06*bump(677,604,34,30)+.055*bump(800,800,90,26)+.06*bump(800,852,80,22)-.03*bump(800,826,90,7)+.05*bump(650,690,60,40)-.03*bump(800,760,16,22)); 
jaw = poly([(604,925),(690,930),(745,905),(778,872),(800,892),(800,1032),(740,1016),(690,990),(612,985)],.50,.12,48); poly([(762,1030),(800,1030),(800,1146),(782,1140),(764,1090)],.40,.10,30); limb([(800,272,28,.04),(800,330,18,.06),(800,410,34,.02)],.36,.10); limb([(800,1150,13,0),(800,1600,13,0)],.22,.06)
heads = [poly([(268,118),(300,98),(360,97),(400,118),(428,133),(430,155),(456,172),(468,190),(460,210),(430,222),(395,245),(340,245),(315,205),(275,185),(262,150)],.20,.18,58),poly([(350,330),(375,295),(420,278),(500,282),(552,320),(573,410),(540,427),(480,425),(430,440),(380,420),(352,380)],.22,.20,75),poly([(75,382),(100,365),(190,345),(260,350),(300,385),(326,380),(329,405),(345,410),(350,430),(376,450),(368,480),(330,505),(290,508),(230,500),(180,500),(120,470),(90,420)],.20,.18,65),poly([(300,600),(320,550),(365,527),(420,525),(452,550),(466,555),(507,585),(508,602),(480,625),(450,640),(430,690),(380,700),(330,680),(305,640)],.24,.17,60)]
arm = poly([(250,1310),(420,1380),(560,1430),(690,1600),(430,1600),(330,1450)],.24,.14,90); palm = poly([(180,1100),(262,1225),(360,1250),(430,1290),(540,1300),(640,1380),(690,1460),(696,1552),(640,1540),(560,1430),(480,1400),(400,1385),(330,1365),(262,1320),(222,1240)],.40,.15,62)
F = [limb(J,.34,.17) for J in ([(150,780,33,.16),(155,900,36,.14),(150,1010,42,.10),(180,1090,46,.06),(225,1200,46,.02)],[(370,862,29,.24),(290,918,34,.20),(205,1032,42,.16),(235,1190,46,.05)],[(468,962,25,.30),(400,992,32,.27),(300,1088,40,.20),(306,1225,44,.08)],[(396,1108,36,.32),(402,1215,44,.26),(405,1300,48,.16)],[(470,1036,25,.22),(476,1120,30,.20),(512,1200,58,.16),(545,1255,72,.10)])]
HX = np.max([np.where(m,.25+.75*l,0) for m,l in F],0); HX = np.maximum(HX,palm*.22); hand = (HX>0)|palm
poly([(335,1450),(310,1385),(237,1352),(165,1385),(138,1450),(165,1515),(237,1556),(310,1515)],.14,.06,20)
# the round things: found by eye, centred by turning each on itself until it fits best
D = [(216,136,48,1),(284,52,26,-1),(84,26,22,1),(312,208,22,-1),(530,268,28,1),(35,383,24,-1),(109,409,12,1),(186,446,40,-1),(140,478,18,1),(418,453,28,1),(480,468,34,-1),(632,362,22,1),(530,556,22,-1),(411,664,18,1),(513,739,12,-1),(606,745,30,1),(189,764,10,-1),(247,770,32,1),(96,828,42,-1),(535,918,22,1),(768,934,20,1),(800,993,28,1),(160,980,11,-1),(512,1200,24,1),(307,1286,18,-1),(126,1382,15,1),(237,1450,30,1),(102,1518,22,-1),(510,1377,20,1),(534,1345,9,-1),(800,395,18,-1),(800,450,15,1),(800,517,20,-1),(800,605,18,1),(225,1340,16,-1)]
L = A.mean(-1)
def lookup(a,x,y): x,y = np.clip(x,0,W-1.01),np.clip(y,0,W-1.01); i,j = y.astype(int),x.astype(int); u,v = y-i,x-j; return a[i,j]*(1-u)*(1-v)+a[i+1,j]*u*(1-v)+a[i,j+1]*(1-u)*v+a[i+1,j+1]*u*v
def centre(x,y,r):
    q = (np.arange(0,1,.12)+.12)*r; t = np.arange(0,2*np.pi,np.pi/16); best = (9,x,y)
    for dx in range(-6,7):
        for dy in range(-6,7): v = lookup(L,x+dx+q[:,None]*np.cos(t),y+dy+q[:,None]*np.sin(t)); e = v.std(1).mean()+.0006*np.hypot(dx,dy); best = min(best,(e,x+dx,y+dy))
    return best
R = np.zeros((N,N,4)); disc1 = np.zeros((N,N))
for x,y,r,s in D:
    for side in ((0,1) if x<790 else (0,)):
        e,cx,cy = centre(1598-x if side else x,y,r); d = np.hypot(gx-cx,gy-cy); m = d<r; R[m] = (cx/800-1,1-cy/800,r/800,s*(-1 if side else 1)*(.35+.65*(abs(hash((x,y)))%97)/97)); disc1 = np.maximum(disc1,dome(r-d,r)*m)
Z += .035*disc1
bg = 1-((Z>.18)&~(disc1>0)|hand|face|ear|jaw); lum = L.reshape(N,2,N,2).mean((1,3)); fine = np.clip((blur(lum,1)-blur(lum,9))*2.2,-.6,1)
def wider(a,r):      # what moves takes a margin round it along
    for ax in (0,1): a = np.max([np.roll(a,k,ax) for k in range(-r,r+1)],0)
    return a
# keep the edges where the picture has them
def guided(p,I,r,eps): mI,mp = box(I,r),box(p,r); a = (box(I*p,r)-mI*mp)/(box(I*I,r)-mI**2+eps); b = mp-a*mI; return box(a,r)*I+box(b,r)
col = A.reshape(N,2,N,2,3).mean((1,3)); snap = np.mean([guided(Z,col[...,i],5,.0015) for i in range(3)],0); Z = .5*box(Z,1)+.5*snap; Z = box(box(box(wider(Z,4),2),2),2);      # every slope lies just outside the thing it belongs to
Z = Z+(.05+.05*bg)*fine+.03*bg*blur(lum,4); Z = np.clip(box(box(Z,1),1),0,1)
out = np.stack([Z,blur(bg.astype(float),5),blur(wider(HX,20),6),blur(wider(np.max(heads,0).astype(float),9),6)],-1)
open(H+'/relief.bin','wb').write(gzip.compress(out.astype(np.float16).tobytes()+R.astype(np.float16).tobytes(),7)); json.dump(dict(size=N),open(H+'/relief.json','w')); print('RELIEF',round(Z.min(),2),round(Z.max(),2),os.path.getsize(H+'/relief.bin')//1024,'kB',os.path.getsize(H+'/art.webp')//1024,'kB')
gy1,gx1 = np.gradient(Z*260); n = np.stack([-gx1,gy1,np.ones_like(Z)],-1); n /= np.linalg.norm(n,axis=-1,keepdims=True); lit = np.clip(n@np.array([-.5,.55,.67]),0,1); T = '/private/tmp/claude-503/s/154346197987/scratchpad/mural/'
save(np.concatenate([np.repeat(lit[...,None],3,-1),np.repeat(Z[...,None],3,-1)],1),T+'relief.png'); save(np.concatenate([out[...,1:],np.abs(R[...,[0,1,3]])],1),T+'masks.png')

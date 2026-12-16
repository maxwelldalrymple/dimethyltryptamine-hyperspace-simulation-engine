# The gods' wardrobe: crowns, horns, beards, collars, marks. Every piece is a solid rooted in the skin, made once on one person and fitted to each god's own face by guests.js.
# blender -b --python worn.py            makes worn/<piece>.bin and worn.json
# blender -b --python worn.py -- look a,b,c   draws them (OUT=file.png)
# Colours are parts, not colours: M main, S second, A accent, D dark, L light. Each god brings its own.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE+'/carved.py').read(); five = open(HERE+'/carved_five.py').read(); CARVED = {'__file__':HERE+'/carved.py','__name__':'carved'}      # its own names stay its own
exec(src[:src.rindex('exec(open(')],CARVED); exec(five[:five.index('def her(B)')],CARVED); globals().update({k:v for k,v in CARVED.items() if not k.startswith('__')})
M,S,A,D,L = A3([1.,0,0]),A3([0,1.,0]),A3([0,0,1.]),A3([0.,0,0]),A3([1.,1,1]); P = {}; ON = {}
class Body(Body):      # a bead may hang on another place than where it lies
    rooted = None; flat = False
    def plate(s,*a,**k): s.flat = True; CARVED['Body'].plate(s,*a,**k); s.flat = False
    def bead(s,*a,root=None,**k): s.rooted = root; CARVED['Body'].bead(s,*a,**k); s.rooted = None
    hat = 0.
    def add(s,V,T,root,col,**k):
        root = root if s.rooted is None else s.rooted
        if s.hat and np.allclose(root,seat(s)):      # a hat was turned small, on the crown of the head: here it is drawn down to the brow
            c = seat(s); v = np.asarray(V,float)-c; h = (v[:,1]+.12)*s.hat; w = 1.+.46*(1-ss(.30,.95,h)); z = -.15+(v[:,2]*w*1.13); V = np.c_[v[:,0]*w,.20+h+.24*z*(1-ss(.5,1.1,h)),z]; cen = A3([0,.12,-.2])
            for i,x in enumerate(V):      # never under the skin
                r = np.linalg.norm(x-cen); e = (x-cen)/max(r,1e-6); q,_ = s.ray(cen+e*4,-e); R = np.linalg.norm(q-cen) if q is not None else 0.
                if r<R+.06: V[i] = cen+e*(R+.02+.04*r/(R+.06))
        if np.ndim(k.get('sway',0.)) and not s.flat: k['axis'] = unit(np.cross(UP,A3(root,float).reshape(-1,3).mean(0)*[1,0,1]+A3([1e-3,0,.02]))); k['sway'] = -np.asarray(k['sway'])      # a lock swings as a whole round one line: each bit round its own tore it into sheets
        CARVED['Body'].add(s,V,T,root,col,**k)
HAT = dict(polos=1.5,mural=1.35,whitecrown=1.12,doublecrown=1.15,twoplumes=1.25,hornedcap=1.3,conecap=1.1,globecrown=1.25,kirita=1.15,chada=1.1,mian=1.6,eboshi=1.2,beadcone=1.1,stonehat=1.5)
def piece(base='her'):
    def put(f): P[f.__name__] = lambda B: (setattr(B,'hat',HAT.get(f.__name__,0.)),f(B)); ON[f.__name__] = base; return f
    return put
UP = A3([0,1.,0]); FRONT = A3([0,0,1.])
def rim(B,N,what,y0=.385,y1=-.30,a0=0.,a1=PI):      # places round the brow line
    for k in range(N+1):
        a = a0+(a1-a0)*k/N; q,n = brow(a,B,y0,y1); m = 1e-3<a<PI-1e-3
        if not m: q = q*[0,1,1]; n = unit(n*[0,1,1])
        what(q,n,k,a,m)
def seat(B): q,n = B.top(0,1.28); return q*[0,1,1]+A3([0,-.04,.0])
def curve(pts,n=40,soft=6):
    X = A3(pts,float); t = np.linspace(0,len(X)-1,n); Q = np.stack([np.interp(t,np.arange(len(X)),X[:,i]) for i in range(X.shape[1])],1)
    for _ in range(soft*max(1,n//40)*2): Q[1:-1] = .5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    return Q
def rod(B,pts,r,col,root,sides=8,n=None,soft=6,rigid=True,**k):      # a solid bent bar in the air
    Q = curve(pts,n or (40 if B.fine else 16),soft); T = unit(np.gradient(Q,axis=0)); s = unit(np.cross(T.mean(0)+A3([.01,.02,.03]),A3([.3,.2,1.]))); N = unit(np.cross(s,T)); r = np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r)); col = np.asarray(col,float); col = col if col.ndim==1 else np.stack([np.interp(np.linspace(0,1,len(Q)),np.linspace(0,1,len(col)),col[:,i]) for i in range(3)],1)
    B.tube(Q,N,r,col,root=root,sides=sides,flat=k.pop('flat',1.),sink=.5,ends=k.pop('ends',(.001,.06)),step=k.pop('step',.02),rigid=rigid,**k); return Q
def lathe(B,c,prof,root,m=48,rx=1.,rz=1.,lean=0.,flutes=0,depth=.0,**k):      # turned on a wheel: (radius, height, colour) from below up
    m = m if B.fine else 18 if B.lv==1 else 9; prof = prof if B.lv<2 else prof[::2]+([prof[-1]] if len(prof)%2==0 else []); V = []; C = []; u = []
    for r,y,col in prof:
        for j in range(m): a = j/m*TAU; q = r*(1+depth*np.cos(a*flutes) if flutes and B.fine else r/r if r else 1) if r else 0.; q = r*(1+depth*np.cos(a*flutes)) if flutes and B.fine else r; V.append(c+A3([np.sin(a)*q*rx,y,np.cos(a)*q*rz-lean*y])); C.append(col); u.append(y)
    T = [];
    for i in range(len(prof)-1):
        for j in range(m): a = i*m+j; b = i*m+(j+1)%m; T += [[a,b,a+m],[b,b+m,a+m]]
    B.add(V,T,root,C,h=1.,u=u,rigid=True,mirror=False,gloss=k.pop('gloss',.8),**k)
    if B.lv==2: return
    ys = np.array([p[1] for p in prof]); up = np.r_[True,ys[1:]>ys[:-1]-1e-6]; end = len(prof) if up.all() else int(np.argmin(up)); R0 = [p[0] for p in prof[:end]]; Y0 = ys[:end]; rm = max(R0)
    if rm<.16: return
    at = lambda a,y,out=0.: c+A3([np.sin(a)*(np.interp(y,Y0,R0)+out)*rx,y,np.cos(a)*(np.interp(y,Y0,R0)+out)*rz-lean*y]); y = Y0[0]+.10; j = 0      # never a bare smooth cone: rows of little shields, beads and cords, each with a colour of its own
    while y<Y0[-1]-.03:
        r = np.interp(y,Y0,R0)
        if r<.07: break
        if j%2==0:
            n = max(5,int(PI*r*(rx+rz)/2/.125)); w = PI*r/n*.46
            for i in range(n+1): a = PI*i/n; m1 = 0<i<n; q = at(a,y,.004); q = q if m1 else q*[0,1,1]; nn = unit(A3([np.sin(a),.25,np.cos(a)])); up1 = unit(at(a,y+.05)-at(a,y)); B.plate(q-up1*.045,nn,up1,.105,w,(S,A,M)[(i+j)%3],lift=.10,curl=.10,edge=L if i%2 else D,keel=.25,root=root,rigid=True,mirror=m1,gloss=.85,nu=6); B.bead(q+nn*.022,nn,w*.34,(A,L)[i%2],root=root,rigid=True,mirror=m1,gloss=1.,glow=.15)
        else: B.tube(A3([at(a,y,.006)*([1,1,1] if 1e-3<a<PI-1e-3 else [0,1,1]) for a in np.linspace(0,PI,40)]),A3([[np.sin(a),0,np.cos(a)] for a in np.linspace(0,PI,40)]),.016,M if j%4==1 else A,root=np.tile(root,(40,1)),ribs=.024,col2=L,sides=6,rigid=True,gloss=.9,ends=(.001,.001))
        y += .088 if j%2==0 else .082; j += 1
def ball(B,c,r,col,root,mirror=False,nu=14,nv=9,rot=0.,**k):      # an egg: r may be three numbers
    r = np.broadcast_to(A3(r,float),3); nu,nv = (nu,nv) if B.fine else (7,5) if B.lv==1 else (5,4); V = []; T = []
    for i in range(nv):
        e = -PI/2+PI*i/(nv-1)
        for j in range(nu): a = j/nu*TAU; x,y,z = np.cos(a)*np.cos(e)*r[0],np.sin(e)*r[1],np.sin(a)*np.cos(e)*r[2]; V.append(A3(c)+A3([x*np.cos(rot)-y*np.sin(rot),x*np.sin(rot)+y*np.cos(rot),z]))
    for i in range(nv-1):
        for j in range(nu): a = i*nu+j; b = i*nu+(j+1)%nu; T += [[a,a+nu,b],[b,a+nu,b+nu]]
    B.add(V,T,root,col,h=1.,rigid=k.pop('rigid',True),mirror=mirror,gloss=k.pop('gloss',.85),**k)
def feather(B,q,n,d,Ln,w,col,edge,root,tip=None,rigid=True,mirror=True,curl=.10,lift=0.,shaft=True,**k):
    B.plate(q,n,d,Ln,w,col,lift=lift,curl=curl,keel=.16,edge=edge,root=root,rigid=rigid,mirror=mirror,nu=k.pop('nu',11),nv=5,gloss=k.pop('gloss',.55),**k)
    if shaft and B.lv<2: d1 = unit(A3(d)); n1 = unit(A3(n)-d1*(A3(n)@d1)); f = np.linspace(0,1,8)[:,None]; B.tube(q+d1*Ln*f*.93+n1*(.008+curl*Ln*(np.sin(PI*f*.9)*.4-f*f*.5)),n1,w*.10+.003,L,root=root,sides=4,ends=(.01,.3),rigid=rigid,mirror=mirror,gloss=.7,step=.05)
    if tip is not None: B.bead(q+unit(A3(d))*Ln*.80+unit(A3(n))*(.012+curl*Ln*.03),n,w*.46,tip,tall=.25,long=1.25,along=d,root=root,rigid=rigid,mirror=mirror,gloss=.9) if 0 else ball(B,q+unit(A3(d))*Ln*.80+unit(A3(n))*(.004-curl*Ln*.0),[w*.42,w*.5,.016],tip,root,mirror=mirror,rigid=rigid,nu=9,nv=5,rot=-np.arctan2(A3(d)[0],A3(d)[1]))
def shell(B,h,col,y0=.40,y1=-.36,rows=16,cols=40,col2=None,every=2,gloss=.7,cords=17,**k):      # a cap that follows the skull
    rows,cols = (rows,cols) if B.fine else (7,16) if B.lv==1 else (4,9); V = []; C = []; R = []; top,nt = B.top(0,PI/2-.02); cen = A3([0,.12,-.2])
    for i in range(rows+1):
        for j in range(cols+1):
            a = j/cols*PI; q0,n0 = brow(a,B,y0,y1); f = i/rows; d0 = unit(q0-cen); d = unit(d0*np.cos(f*PI/2)*1.+UP*np.sin(f*PI/2)*1.05-A3([0,0,.18])*np.sin(f*PI)*.5); q,n = B.ray(cen+d*4,-d); q,n = (q,n if n@d>0 else -n) if q is not None else (q0,n0); hh = h(f,a) if callable(h) else h; V.append(q+n*hh); R.append(q); C.append(col if col2 is None or (int(j*k.get('st',24)/cols)%every) else col2)
    k.pop('st',0); T = [[i*(cols+1)+j,i*(cols+1)+j+1,(i+1)*(cols+1)+j] for i in range(rows) for j in range(cols)]+[[i*(cols+1)+j+1,(i+1)*(cols+1)+j+1,(i+1)*(cols+1)+j] for i in range(rows) for j in range(cols)]; V = A3(V); T = A3(T); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); out = (cr*(V[T].mean(1)-cen)).sum(); T = T if out>0 else T[:,::-1]; B.add(V,T,R,C,h=1.,gloss=gloss,**k)
    if B.lv==2 or not cords: return
    G = V.reshape(rows+1,cols+1,3); K = A3(R).reshape(rows+1,cols+1,3); cen9 = cen
    for j in range(cords):      # cords from the rim to the crown, and beads between them
        x = j/(cords-1)*cols; j0 = min(int(x),cols-1); f = x-j0; line = G[:,j0]*(1-f)+G[:,j0+1]*f; rt = K[:,j0]*(1-f)+K[:,j0+1]*f; m1 = 0<j<cords-1; line = line if m1 else line*[0,1,1]; nn = unit(line-cen9); e = rows if j%4==0 else int(rows*(.86 if j%2==0 else .70)); B.tube(line[:e]+nn[:e]*.004,nn[:e],.022,(col,M,S,A)[j%4] if col2 is None else (M,L,S,A)[j%4],root=rt[:e],ribs=.030,col2=L if j%3 else D,sides=6,mirror=m1,gloss=.8,ends=(.001,.2),step=.02)
        if j<cords-1:
            x = (j+.5)/(cords-1)*cols; j0 = min(int(x),cols-1); f = x-j0; line = G[:,j0]*(1-f)+G[:,j0+1]*f; rt = K[:,j0]*(1-f)+K[:,j0+1]*f; L9 = np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
            for i,g in enumerate(np.arange(.07,L9[-1]*(.80 if j%2 else .60),.085)): q = A3([np.interp(g,L9,line[:,c]) for c in range(3)]); r9 = A3([np.interp(g,L9,rt[:,c]) for c in range(3)]); B.bead(q,unit(q-cen9),.026 if i%3 else .034,(A,L,S,M)[(i+j)%4],root=r9,long=1.35,gloss=.95,glow=.10)
def bandof(B,c=M,c2=None,y0=.385,y1=-.30,r=.030,h=.016,**k): return band(B,lambda a: brow(a,B,y0,y1),h,r,c,ribs=.04,col2=c2,gloss=.85,sides=8,**k)
def gem(B,q,n,r,c=A,root=None,mirror=True,long=1.2,**k): B.bead(q,n,r,c,long=long,gloss=1.,glow=k.pop('glow',.55),mirror=mirror,**k)
def wing(B,q,out,up,size,root,n=FRONT,c=M,e=S,count=9,rigid=True):      # three rows of feathers that open like a hand
    out = unit(A3(out)); up = unit(A3(up))
    for row,(Lf,w,cc,ee,z) in enumerate(((1.,.085,c,e,-.02),(.62,.075,e,A,.012),(.34,.06,c,L,.04))):
        for k in range(count-row*2):
            f = k/(count-row*2-1); d = unit(out*np.sin(1.75*f+.0)+up*np.cos(1.75*f)); B.plate(A3(q)+d*.03+A3(n)*z*size,n,d,size*Lf*(1-.42*f),size*w*1.25,cc,lift=0.,curl=.10,keel=.2,edge=ee,root=root,rigid=rigid,gloss=.55,nu=9)
def disc(B,C,R,c,edge,root,**k):
    for sg in (1,-1): pass
    ball(B,C,[R,R,.085*R/.3],c,root,nu=32,nv=13,glow=.55,**k); a = np.linspace(0,PI,30); B.tube(C+np.c_[np.sin(a)*R,np.cos(a)*R,0*a],np.c_[np.sin(a),np.cos(a),0*a],.026,edge,root=root,rigid=True,sides=8,flat=1.,sink=.5,ends=(.001,.001),gloss=.9)
def cobra(B,q,s=1.,c=M,root=None):
    Q = curve([q+s*A3([0,y,z]) for y,z in ((-.02,.015),(.05,.075),(.12,.085),(.19,.055),(.26,.065),(.315,.115),(.318,.165))],30); r0 = q if root is None else root
    B.tube(Q,FRONT,np.interp(np.linspace(0,1,30),[0,.3,.75,.9,1],A3([.030,.034,.028,.038,.018])*s),c,root=r0,ribs=.018,ends=(.01,.12),sink=.5,sides=9,flat=1.,rigid=True,mirror=False,gloss=.9); B.plate(q+s*A3([0,.315,.10]),FRONT,A3([0,-1,.0]),.26*s,.098*s,S,lift=0.,edge=c,keel=-.25,root=r0,rigid=True,mirror=False,gloss=.85,nu=12,nv=7)

# --- crowns of leaves, grain and flowers ---
def block(B,V8,col,root,mirror,studs=None):      # a box from eight corners (x, y, z low then high): flat sides, each with a raised field
    V8 = A3(V8); mid = V8.mean(0)
    for f,(a,b,c,d) in enumerate(((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))):
        q = V8[[a,b,c,d]]; n = unit(np.cross(q[1]-q[0],q[2]-q[0])); n = n if n@(q.mean(0)-mid)>0 else -n; g = 5 if B.fine else 3; U,W = np.meshgrid(np.linspace(0,1,g),np.linspace(0,1,g)); U = U.ravel(); W = W.ravel(); P9 = (q[0]*(1-U[:,None])+q[1]*U[:,None])*(1-W[:,None])+(q[3]*(1-U[:,None])+q[2]*U[:,None])*W[:,None]; rim9 = (abs(U-.5)>.49)|(abs(W-.5)>.49); T = [x for i in range(g-1) for j in range(g-1) for x in ([i*g+j,i*g+j+1,(i+1)*g+j],[i*g+j+1,(i+1)*g+j+1,(i+1)*g+j])]; T = A3(T); cr = np.cross(P9[T[:,1]]-P9[T[:,0]],P9[T[:,2]]-P9[T[:,0]]).sum(0); T = T if cr@n>0 else T[:,::-1]; B.add(P9+n*np.where(rim9,0,.008)[:,None],T,root,np.where(rim9[:,None],M if studs else L,col),rigid=True,mirror=mirror,gloss=.85)
        if studs and B.lv<2 and f in studs:
            for u in np.linspace(.08,.92,9):
                for w in np.linspace(.05,.95,13): e = (q[0]*(1-u)+q[1]*u)*(1-w)+(q[3]*(1-u)+q[2]*u)*w; k = int(u*40+w*40)%4; B.bead(e+n*.006,n,.024,(A,L,S,M)[k],root=root,rigid=True,mirror=False,gloss=.95,glow=.12)
@piece()
def laurel(B):
    bandof(B,D,r=.014)
    for row in range(2):
        for k in range(17): a = .10+k*.168; q,n = brow(a,B,.385,-.30); q2,_ = brow(a-.05,B,.385,-.30); d = unit(q2-q)+UP*(.75 if row else -.35); B.plate(q+n*(.012+.012*row),n,d,.215,.052,M if k%3 else S,lift=.30,curl=.22,edge=L if row else None,keel=.4,gloss=.7,nu=9)
    for k in range(6): q,n = brow(.18+.42*k,B,.40,-.28); B.bead(q+n*.05,n,.026,A,gloss=.9,glow=.2)
    q,n = B.face(0,.40); gem(B,q+n*.03,n,.045,mirror=False)
@piece()
def wheat(B):
    bandof(B,S,M,r=.022)
    def ear(q,n,k,a,m):
        h = .42+.12*np.cos(a*2)+.05*(k%2); d = unit(UP+n*.22); tip = q+d*h; rod(B,[q,q+d*h*.5+n*.03,tip],[.012,.009],M,q,sides=5,mirror=m,step=.04)
        for j in range(9):
            for sd in (-1,1): c = q+d*h*(.42+.065*j)+np.cross(n,d)*sd*.020+n*.02; B.bead(c,n+np.cross(n,d)*sd*.6,.024,M if j%2 else L,long=1.7,tall=.9,along=d+np.cross(n,d)*sd*.35,root=q,rigid=True,mirror=m,gloss=.6)
        for j in range(3): B.tube(np.stack([tip,tip+d*.14+np.cross(n,d)*(j-1)*.06]),n,.004,M,root=q,rigid=True,mirror=m,sides=3,ends=(.01,.9))
    rim(B,13,ear)
def flower(B,q,n,R,c,c2,m=True,petals=7,**k):
    t = unit(np.cross(n,UP+A3([.01,0,0]))); b = np.cross(n,t)
    for j in range(petals): a = j/petals*TAU; d = t*np.cos(a)+b*np.sin(a); B.plate(q+d*R*.12,n,d,R,R*.36,c,lift=.45,curl=.35,edge=c2,keel=.25,gloss=.5,nu=6,root=q,mirror=m,**k)
    B.bead(q+n*R*.12,n,R*.26,A,gloss=.8,glow=.3,root=q,mirror=m)
@piece()
def flowers(B):
    bandof(B,D,r=.02)
    rim(B,11,lambda q,n,k,a,m: flower(B,q+n*.03,n,.135 if k%2==0 else .10,(M,S,L)[k%3],(L,A,M)[k%3],m))
    rim(B,12,lambda q,n,k,a,m: B.plate(q+n*.02,n,UP*(1 if k%2 else -.5)+A3([.3,0,0]),.19,.05,S,lift=.35,curl=.3,edge=D,gloss=.55,mirror=m),a0=.14)
    rim(B,8,lambda q,n,k,a,m: flower(B,q+n*.05,n,.085,L,M,m,petals=5),y0=.58,y1=.0)
@piece()
def grapes(B):
    bandof(B,S,D,r=.022); R = B.rng
    def leaf(q,n,k,a,m):
        for j in (-1,0,1): B.plate(q+n*.02,n,UP*(1.-.5*abs(j))+np.cross(n,UP)*j*.9,.20,.07,M if k%2 else S,lift=.35,curl=.3,edge=L,keel=.35,gloss=.6,nu=8,mirror=m or j>0) if (m or j>=0) else None
    rim(B,12,leaf)
    for a,y in ((.95,.20),(1.25,.10)):
        q,n = brow(a,B,.40,-.25)
        for j in range(26): f = j/25; w = .085*(1-f)**.7; c = q+n*.07+A3([0,-.36*f+.05,0])+np.cross(n,UP)*w*np.cos(j*2.4)+n*w*np.sin(j*2.4)*.7; ball(B,c,.034,A if j%4 else M,q,mirror=True,rigid=False,nu=8,nv=6,glow=.12)
@piece()
def leaves(B):      # a head grown over with leaves
    sc = lambda q: (q[:,1]>.40-.25*ss(.40,.0,q[:,2])-1.2*ss(.0,-.55,q[:,2]))&(q[:,1]>-.95)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    for x in B.spread(sc,.092):
        if x[0]<-.01: continue
        c,n,i = B.near(x); v = B.rng.random(); d = unit(A3([.6*np.sign(x[0]),.5-ss(.3,-.5,x[2])*1.2,-.5]))+A3([v-.5,v*.3,0]); B.plate(c+n*.012,n,d,.17+.11*v,.058,(M,M,S,A)[int(v*3.99)],lift=.45,curl=.28,edge=L if v>.5 else D,keel=.4,gloss=.6,nu=8,mirror=x[0]>.015)
    for k in range(9): q,n = B.face(.07+.062*k,.36-.10*(k/8)**2); B.plate(q+n*.01,n,A3([.5,-.8 if k%2 else .9,0]),.13,.042,S if k%2 else M,lift=.3,curl=.2,edge=L,keel=.4,gloss=.6,nu=8)
def bough(B,q,d,Ln,r,root,depth,seed,leafy=.5,c=S,mirror=True):
    R = np.random.default_rng(seed); d = unit(A3(d)); p = [q]; x = A3(q); e = d
    for _ in range(5): e = unit(e+A3(R.normal(0,.22,3))+UP*.06); x = x+e*Ln/5; p.append(x)
    Q = rod(B,p,[r,r*.45],[c,c,M],root,sides=6,mirror=mirror,gloss=.45,ribs=.03,step=.035)
    if depth:
        for j in (2,3,4): s = unit(e+A3(R.normal(0,.75,3))*[1,.6,.6]); bough(B,A3(p[j]),s,Ln*.55,r*.55,root,depth-1,seed*7+j,leafy,c,mirror)
    if depth<2 and B.lv<2:
        for j in range(5): s = unit(A3(R.normal(0,1,3))+UP*.3); B.plate(A3(p[1+j%5]),unit(A3(R.normal(0,1,3))+FRONT*1.5),s,.10+.05*R.random(),.030,M if j%2 else A,lift=0.,curl=.3,edge=L,keel=.3,root=root,rigid=True,mirror=mirror,gloss=.6,nu=6)
@piece()
def boughs(B):
    bandof(B,S,D,r=.026)
    for k,(a,x,z) in enumerate(((.35,.25,.15),(.85,.55,.0),(1.5,.7,-.2),(2.3,.5,-.5))): q,n = brow(a,B,.42,-.2); bough(B,q,A3([x,1.,z]),.62-.07*k,.038,q,2,11+k)
# --- crowns of metal ---
@piece()
def diadem(B):
    bandof(B,M,r=.034); bandof(B,S,M,y0=.445,y1=-.24,r=.016); bandof(B,S,M,y0=.325,y1=-.36,r=.016)
    for k in range(6):
        a = .0+.20*k; q,n = brow(a,B,.43,-.25); h = .36-.052*k; m = k>0; q = q if m else q*[0,1,1]; B.plate(q+n*.02,n,UP+n*.10,h,.095,M,lift=0.,curl=.04,edge=S,keel=.2,gloss=.95,nu=10,nv=7,root=q,rigid=True,mirror=m); ball(B,q+n*.045+UP*h*.42,[.030,.045,.02],A,q,mirror=m,glow=.5,nu=10,nv=7); ball(B,q+n*.03+UP*(h+.01),.022,L,q,mirror=m,nu=8,nv=6)
    rim(B,15,lambda q,n,k,a,m: B.bead(q+n*.045,n,.022,A if k%2 else L,gloss=1.,glow=.25,mirror=m))
@piece()
def rays(B):      # the sun's crown
    bandof(B,M,r=.040); bandof(B,S,L,y0=.33,y1=-.35,r=.016)
    for k in range(9):
        a = .185*k; q,n = brow(a,B,.41,-.26); m = k>0; q = q if m else q*[0,1,1]; h = (.66 if k%2==0 else .40)*(1-.045*k); d = unit(UP+n*(.10+.05*k)+A3([.07*k,0,0])); x = unit(np.cross(d,n)); P0 = q+n*.02
        if k%2==0: rod(B,[P0,P0+d*h*.5,P0+d*h],[.048,.034,.003],[M,M,L],q,sides=4,soft=0,mirror=m,glow=.15,flat=.5)
        else: rod(B,[P0]+[P0+d*h*f+x*.035*np.sin(f*9) for f in np.linspace(.15,1,9)],[.034,.028,.003],[S,M,L],q,sides=6,soft=1,mirror=m,glow=.25)
    q,n = B.face(0,.40); gem(B,q+n*.03,n,.065,mirror=False,long=1.); [gem(B,*[x+(y*.03 if i==0 else 0) for i,(x,y) in enumerate(zip(B.face(.17*k,.395-.02*k),B.face(.17*k,.395-.02*k)[::-1]))],.028,L,glow=.2) for k in (1,2)]
@piece()
def stars(B):
    bandof(B,M,r=.026); bandof(B,D,y0=.335,y1=-.34,r=.012)
    def star(q,n,k,a,m):
        R = .17 if k%2==0 else .105; c = q+UP*(.17 if k%2==0 else .09)+n*.05; t = unit(np.cross(UP,n)+A3([1e-3,0,0])); rod(B,[q,c],[.010,.007],M,q,sides=5,mirror=m,n=6)
        for j in range(8): b = j/8*TAU; d = UP*np.cos(b)+t*np.sin(b); rod(B,[c,c+d*R*(1 if j%2==0 else .5)],[.026,.002],[A,L],q,sides=4,n=5,mirror=m,glow=.5,soft=0)
        ball(B,c+n*.012,.034,L,q,mirror=m,glow=.8,nu=9,nv=6)
    rim(B,10,star)
@piece()
def mural(B):      # the wall of a city
    c = seat(B); lathe(B,c,[(.46,-.10,S),(.52,-.08,M),(.50,-.03,M),(.485,.02,S),(.485,.20,S),(.52,.22,M),(.52,.27,M),(.46,.27,D),(.43,.10,D),(0.,.08,D)],c,rz=1.12)
    for k in range(9):
        a = k/8*PI; m = 0<k<8; d = A3([np.sin(a),0,np.cos(a)*1.12]); q = c+d*.49
        if k%2==0: lathe_at(B,q,[(.085,-.07,M),(.085,.30,S),(.105,.32,M),(.105,.42,M),(.07,.42,D),(.06,.33,D),(0,.33,D)],c,m); ball(B,q+unit(d)*.083+UP*.12,[.024,.05,.02],A,c,mirror=m,glow=.5,nu=8,nv=6)
        else: lathe_at(B,q+UP*.27,[(.052,-.02,M),(.052,.09,L),(0,.09,L)],c,m,4)
def lathe_at(B,c,prof,root,mirror,m=14,**k):
    m = m if B.fine else min(m,7) if B.lv==1 else 4; V = []; C = []
    for r,y,col in prof:
        for j in range(m): a = (j+.5)/m*TAU; V.append(c+A3([np.sin(a)*r,y,np.cos(a)*r])); C.append(col)
    T = [x for i in range(len(prof)-1) for j in range(m) for x in ([i*m+j,i*m+(j+1)%m,(i+1)*m+j],[i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j])]; B.add(V,T,root,C,h=1.,rigid=True,mirror=mirror,gloss=k.pop('gloss',.75),**k)
@piece()
def polos(B):      # a tall drum with figures round it
    c = seat(B); lathe(B,c,[(.44,-.14,M),(.47,-.11,M),(.47,-.06,M),(.43,-.04,S),(.45,.30,S),(.50,.33,M),(.51,.38,M),(.46,.40,M),(.40,.36,D),(0,.36,D)],c,rz=1.12,flutes=32,depth=.010)
    for k in range(13):
        a = k/12*PI; m = 0<k<12; d = A3([np.sin(a),0,np.cos(a)*1.12]); q = c+d*.445; ball(B,q+UP*.13,[.030,.07,.03],(A,L)[k%2],c,mirror=m,glow=.15,nu=9,nv=7); ball(B,q+UP*.04+unit(d)*.01,.024,M,c,mirror=m,nu=8,nv=6); ball(B,q+UP*.23+unit(d)*.01,.024,M,c,mirror=m,nu=8,nv=6)
def combcrest(B,c=A,e=M,h=.34,a0=.30,a1=3.0,w=.06,lift=.06):      # a brush from brow to nape
    for k in range(34 if B.lv<2 else 12):
        f = k/(33. if B.lv<2 else 11.); e0 = a0+(a1-a0)*f; q,n = B.top(0,e0) if e0<PI/2 else B.top(PI,PI-e0); q = q*[0,1,1]; n = unit(n*[0,1,1]); hh = h*(.65+.45*np.sin(PI*min(f*1.2,1)))*(1.-.25*f)
        for s in (0,1): B.plate(q+n*lift+A3([.012,0,0]),A3([1.,0,0]),n+A3([0,0,-.25]),hh*(1-.1*s),w,c if k%4 else e,lift=.10+.10*s,curl=.12,edge=L if k%2 else None,keel=.2,root=q,rigid=True,gloss=.45,nu=7)
    pts = [B.top(0,e) if e<PI/2 else B.top(PI,PI-e) for e in np.linspace(a0-.05,a1+.05,30)]; B.tube(A3([p[0]*[0,1,1]+p[1]*lift*.8 for p in pts]),A3([p[1]*[0,1,1] for p in pts]),.045,e,root=A3([p[0] for p in pts]),ribs=.04,sides=8,rigid=True,mirror=False,gloss=.9,ends=(.05,.05))
def helm(B,c=M,c2=None): shell(B,lambda f,a: .045+.02*np.sin(f*PI),c,y0=.39,y1=-.62,col2=c2,st=12,gloss=.95); bandof(B,S,M,y0=.385,y1=-.63,r=.034,h=.05)
def cheeks(B,c=M):      # plates of scales down over the jaw
    for j in range(6):
        for k in range(4-(j>3)): q,n = B.round(.98+.13*k-.02*j,.10-.115*j); B.plate(q+n*.004,n,A3([-.10,-1.,.18]),.185,.066,(c,S,M,A)[(j+k)%4],lift=.10,curl=.10,edge=L if (j+k)%2 else D,keel=.3,gloss=.95,nu=8); B.bead(q+n*.03,n,.018,A if j%2 else L,gloss=1.)
@piece()
def crested(B): helm(B); cheeks(B); combcrest(B); [gem(B,*B.face(.0,.46),.05,mirror=False)]; rim(B,14,lambda q,n,k,a,m: B.bead(q+n*.075,n,.018,A if k%2 else L,mirror=m,gloss=1.),y0=.46,y1=-.52)
@piece()
def spangen(B):      # a northern helmet: ribs of iron, rivets, a bar down the nose
    helm(B,S); c = seat(B)
    for k in range(5):
        a = k/4*PI; pts = [B.top(a,e) for e in np.linspace(.28 if k<2 else -.1 if k<4 else -.35,1.5,26)]; Q = A3([p[0]+p[1]*.075 for p in pts]); B.tube(Q,A3([p[1] for p in pts]),.035,M,root=A3([p[0] for p in pts]),flat=.5,mirror=0<k<4,gloss=.9,sides=8)
        for p in pts[2:-2:3]: B.bead(p[0]+p[1]*.085,p[1],.016,L,mirror=0<k<4,gloss=.95)
    q,n = B.face(0,.40); rod(B,[q+n*.07,B.face(0,.18)[0]+FRONT*.09,B.face(0,.02)[0]+FRONT*.07],[.045,.032,.04],M,q,mirror=False,flat=.5); lathe(B,c+UP*.12,[(.09,-.06,M),(.05,0,M),(.02,.10,S),(0,.17,L)],c,m=14); cheeks(B,S)
@piece()
def wingcap(B): helm(B,S,M); q,n = B.round(1.35,.22); wing(B,q+n*.10,A3([.55,.1,-.85]),UP+A3([.25,0,-.1]),.78,q,n=unit(A3([1.,0,.45])),c=L,e=M); gem(B,*B.face(0,.44),.05,mirror=False)
@piece()
def templewings(B): bandof(B,M,S,r=.026); q,n = B.round(1.30,.24); wing(B,q+n*.05,A3([.65,.0,-.75]),UP+A3([.35,0,.0]),.72,q,n=unit(A3([.8,0,.6])),c=M,e=L); gem(B,*B.face(0,.39),.04,mirror=False)
@piece()
def greatwings(B): bandof(B,M,r=.022); q,n = B.round(1.9,-.10); wing(B,q+n*.05,A3([1.,-.1,-.15]),UP+A3([.35,0,-.1]),1.25,q,n=FRONT,c=M,e=S,count=13)
# --- the Nile ---
@piece()
def nemes(B):
    shell(B,lambda f,a: .055+.05*np.sin(a)**2*(1-f),M,y0=.40,y1=-1.0,col2=S,st=34,cols=68,gloss=.75); bandof(B,M,y0=.385,y1=-.95,r=.038,h=.05)
    q,n = B.round(1.28,.0)
    for j in range(3): p = q+A3([-.02-.085*j,0,.02+.10*j]); B.plate(p+A3([.05,-.12,.0]),unit(A3([.45,0,1.])),A3([-.02,-1.,.30-.02*j]),1.22,.085,(M,S,M)[j],lift=0.,curl=.10,edge=(S,M,S)[j],keel=.15,tip=.97,root=B.round(1.2,-1.1)[0],gloss=.75,nu=16)
    for k in range(13): y = -.15-.085*k; p = q+A3([.0,y,.10+.02*k]); rod(B,[p+A3([.10,0,-.05]),p+A3([0,0,.05]),p+A3([-.20,0,.12])],[.014,.014],S if k%2 else M,B.round(1.2,-1.1)[0],sides=5,n=8,ends=(.1,.1)) if 0 else None
    cobra(B,B.face(0,.42)[0]); 
@piece()
def whitecrown(B):      # white crown between two plumes, on ram's horns
    c = seat(B); lathe(B,c,[(.43,-.12,M),(.46,-.07,M),(.44,-.03,M),(.40,.02,L),(.37,.20,L),(.33,.45,L),(.25,.66,L),(.14,.78,L),(.10,.84,L),(.13,.91,M),(.12,.98,M),(.05,1.03,M),(0.,1.04,M)],c,rz=1.1,lean=.12,gloss=.6)
    feather(B,c+A3([.40,.0,-.02]),unit(A3([.25,0,1.])),A3([.20,1.,-.1]),.92,.15,S,M,c,tip=A); rod(B,[c+A3([0,.02,.1]),c+A3([.30,.03,.12]),c+A3([.55,.10,.10]),c+A3([.75,.02,.10]),c+A3([.93,.08,.10])],[.05,.045,.012],M,c,ribs=.04); cobra(B,B.face(0,.42)[0],.9)
@piece()
def doublecrown(B):
    c = seat(B); lathe(B,c,[(.44,-.12,M),(.47,-.07,M),(.45,-.03,A),(.47,.15,A),(.52,.30,A),(.50,.30,A),(.40,.16,D),(.33,.14,L),(.31,.40,L),(.24,.62,L),(.12,.75,L),(.10,.80,L),(.12,.86,L),(.09,.93,L),(0.,.95,L)],c,rz=1.1,lean=.08,gloss=.65)
    B.plate(c+A3([0,.12,-.50]),FRONT,A3([0,1.,-.18]),.95,.17,A,lift=0.,curl=-.05,edge=M,keel=.1,root=c,rigid=True,mirror=False,nu=14,nv=7); t = np.linspace(0,2.1*TAU,60); R = .17*(1-.85*t/t[-1]); rod(B,[c+A3([0,.22,-.38]),c+A3([0,.5,-.10])]+[c+A3([0,.62+R[i]*np.sin(t[i]-1.2),.16+R[i]*np.cos(t[i]-1.2)]) for i in range(0,60,2)],[.020,.018,.010],M,c,sides=7,n=70,soft=2,mirror=False); cobra(B,B.face(0,.42)[0])
@piece()
def twoplumes(B): c = seat(B); lathe(B,c,[(.42,-.12,M),(.46,-.08,M),(.44,-.02,S),(.46,.12,S),(.49,.16,M),(.42,.17,M),(0,.15,M)],c,rz=1.1); feather(B,c+A3([.155,.12,.0]),FRONT,A3([.10,1.,-.03]),1.12,.17,S,M,c,nu=16); [B.plate(c+A3([.155+.010*k,.22+.1*k,.030]),FRONT,A3([.10,1.,0]),.10,.11,A if k%2 else M,lift=0.,curl=0.,root=c,rigid=True,nu=5,gloss=.8) for k in range(8)]; disc(B,c+A3([0,.30,.10]),.16,A,M,c); cobra(B,B.face(0,.42)[0],.85)
@piece()
def oneplume(B): bandof(B,M,A,r=.034); q,n = B.face(0,.41); q = q*[0,1,1]; feather(B,q+A3([0,-.02,.0]),FRONT,A3([.0,1.,-.10]),1.05,.15,L,S,q,tip=A,mirror=False,nu=16); gem(B,q+n*.03,n,.05,mirror=False); [B.plate(brow(2.9,B,.385,-.30)[0]+A3([.02*k,0,-.04]),A3([0,0,-1.]),A3([.15*k,-1,-.1]),.8,.05,M,lift=.05,curl=.1,edge=A,nu=10) for k in (1,2)]
@piece()
def sundisc(B): c = seat(B); lathe(B,c,[(.40,-.12,M),(.43,-.08,M),(.40,-.02,S),(.30,.04,M),(.20,.10,M),(0,.12,M)],c,rz=1.1); disc(B,c+A3([0,.52,0]),.43,A,M,c); cobra(B,c+A3([0,.14,.12]),1.1,root=c)
@piece()
def hornsdisc(B):
    c = seat(B); lathe(B,c,[(.40,-.12,M),(.43,-.08,M),(.40,-.02,S),(.25,.05,M),(.17,.14,M),(0,.15,M)],c,rz=1.1); rod(B,[c+A3([x,y,0]) for x,y in ((.04,.13),(.26,.15),(.44,.28),(.50,.52),(.44,.76),(.34,.95))],[.068,.07,.05,.008],[M,L,L,M],c,ribs=.05,sides=10,n=50); disc(B,c+A3([0,.50,0]),.31,A,M,c); cobra(B,B.face(0,.42)[0],.9)
@piece()
def vulture(B):      # the vulture lies over the head, her wings beside the face
    sc = lambda q: (q[:,1]>.40-.28*ss(.35,-.10,q[:,2])-1.65*ss(.02,-.40,q[:,2]))&(q[:,1]>-1.05)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    for x in sorted(B.spread(sc,.085),key=lambda x: x[1]-x[2]*.5):
        if x[0]<-.01: continue
        c,n,i = B.near(x); B.plate(c+n*.02,n,A3([.6*ss(0,.35,x[0]),-.15-ss(.35,-.45,x[2]),-ss(-.9,.1,x[2])-.05]),.21,.062,(M,S,A)[int(x[1]*31)%3],lift=.18,curl=.12,edge=M,keel=.2,gloss=.7,mirror=x[0]>.012,nu=7)
    for k in range(7): q,n = B.round(1.62+.16*k,-.10-.05*k); B.plate(q+n*.04,n,A3([.15,-1.,.1]),.95,.085,S if k%2 else A,lift=.14,curl=.15,edge=M,gloss=.7,nu=12)
    bandof(B,M,r=.03,h=.03); q,n = B.face(0,.44); ball(B,q+A3([0,.10,.10]),[.055,.06,.075],M,q); rod(B,[q,q+A3([0,.06,.05]),q+A3([0,.10,.10])],[.06,.045],M,q,mirror=False); rod(B,[q+A3([0,.11,.16]),q+A3([0,.10,.23]),q+A3([0,.04,.25])],[.03,.004],D,q,mirror=False,n=10); ball(B,q+A3([.045,.12,.13]),.016,A,q,mirror=True,glow=.8)
@piece()
def scarab(B):
    bandof(B,M,S,r=.03); c = seat(B)+UP*.16; ball(B,c,[.30,.17,.38],A,c,nu=26,nv=14); ball(B,c+A3([0,.02,.36]),[.20,.11,.12],S,c); ball(B,c+A3([0,.0,.47]),[.12,.06,.07],D,c); rod(B,[c+A3([0,.175,-.30]),c+A3([0,.185,0]),c+A3([0,.13,.28])],.010,M,c,mirror=False)
    for k in range(3): z = .28-.28*k; rod(B,[c+A3([.22,.0,z]),c+A3([.45,.10,z+.06*(1-k)]),c+A3([.58,-.08,z+.12*(1-k)]),c+A3([.64,-.16,z+.18*(1-k)])],[.028,.022,.008],M,c,ribs=.03)
    disc(B,c+A3([0,.38,.42]),.20,A,M,c); rod(B,[c+A3([.10,.02,.46]),c+A3([.18,.14,.50]),c+A3([.17,.28,.46])],[.026,.012],M,c)
# --- the two rivers, Syria, Persia ---
@piece()
def hornedcap(B):
    c = seat(B); lathe(B,c,[(.44,-.16,S),(.47,-.10,M),(.46,.0,S),(.42,.18,S),(.34,.36,S),(.22,.50,S),(.10,.57,M),(.09,.63,M),(.06,.69,M),(0,.71,M)],c,rz=1.12,flutes=24,depth=.012)
    for k in range(4): y = -.06+.135*k; R = .475-.055*k; a = np.linspace(2.5,.10,14); lift = np.linspace(0,1,14)**3*.13; rod(B,[c+A3([np.sin(x)*R,y+l,np.cos(x)*R*1.12+.02]) for x,l in zip(a,lift)],[.010,.052,.050,.006],[M,L,M],c,ribs=.035,sides=9,n=44)
    rim(B,15,lambda q,n,k,a,m: B.bead(q+n*.03,n,.024,A if k%2 else L,mirror=m,gloss=1.))
@piece()
def conecap(B):      # a tall cap of the mountain gods, with one pair of horns
    c = seat(B); lathe(B,c,[(.44,-.14,M),(.47,-.10,M),(.45,-.04,M),(.41,.05,S),(.33,.35,S),(.22,.66,S),(.12,.88,M),(.07,.93,M),(.10,1.,M),(.06,1.07,L),(0,1.09,L)],c,rz=1.1,flutes=12,depth=.05); rod(B,[c+A3([.20,.02,.44]),c+A3([.46,.06,.40]),c+A3([.62,.22,.42]),c+A3([.60,.42,.50])],[.07,.06,.008],[M,L],c,ribs=.04,sides=10)
    for j in range(3):
        for k in range(8): a = k/7*PI; m = 0<k<7; r = .40-.085*j; ball(B,c+A3([np.sin(a)*r,.12+.24*j,np.cos(a)*r*1.1]),.030,A if (k+j)%2 else M,c,mirror=m,nu=8,nv=6)
@piece()
def crescent(B): bandof(B,M,r=.030); c = seat(B); rod(B,[c+UP*-.02,c+UP*.14],[.09,.05],M,c,mirror=False,n=6,sides=10); a = np.linspace(0,2.25,20); rod(B,[c+A3([np.sin(x)*.44,.56-np.cos(x)*.44,0]) for x in a],[.085,.075,.045,.004],[L,L,M],c,sides=10,n=44,glow=.35); ball(B,c+UP*.56,.10,A,c,glow=.8); rim(B,13,lambda q,n,k,a,m: B.bead(q+n*.045,n,.020,A if k%2 else L,mirror=m,gloss=1.)); gem(B,*B.face(0,.40),.045,mirror=False)
@piece()
def globecrown(B):      # kings of Iran: steps of a tower, wings, and a globe
    c = seat(B); lathe(B,c,[(.44,-.14,M),(.47,-.10,M),(.45,-.04,S),(.43,.14,S),(.44,.17,M),(.38,.18,M),(.18,.20,S),(.10,.26,S),(0,.27,S)],c,rz=1.1,flutes=20,depth=.015); ball(B,c+UP*.52,[.27,.28,.27],A,c,nu=24,nv=15,glow=.12); [rod(B,[c+UP*.52+A3([np.sin(a)*.285*np.cos(e),.29*np.sin(e),np.cos(a)*.285*np.cos(e)]) for e in np.linspace(-1.3,1.3,9)],.010,M,c,sides=5,mirror=0<a<3) for a in np.linspace(0,PI,6)]
    for k in range(5):
        a = k/4*PI*.95; m = k>0; d = A3([np.sin(a),0,np.cos(a)*1.1]); q = c+d*.43
        for s,(w,h) in enumerate(((.115,.13),(.075,.22),(.036,.31))): t = unit(np.cross(UP,d)); block(B,[q+t*x*w+UP*(.12+y*h)+unit(d)*z*.03 for x in (-1,1) for y in (0,1) for z in (-1,1)],(M,A,S)[s],c,m)
# --- feathers ---
def featherfan(B,c,rows,n=FRONT,root=None,span=1.75):
    for cnt,Ln,w,cc,ee,tt,z,r0 in rows:
        for k in range(cnt+1): b = span*k/cnt; d = A3([np.sin(b),np.cos(b),0]); feather(B,c+d*r0+A3([0,0,z]),n,d+A3([0,0,-.10]),Ln*(1-.18*(b/span)**2),w,cc,ee,root,tip=tt,mirror=k>0,curl=.14,nu=13)
@piece()
def quetzal(B):
    c = seat(B)+A3([0,-.16,-.06]); featherfan(B,c,[(13,1.12,.085,M,S,A,-.10,.20),(11,.78,.085,S,M,L,-.04,.22),(9,.50,.075,A,L,None,.02,.24)],root=seat(B)); bandof(B,S,M,r=.045,h=.03); bandof(B,M,y0=.465,y1=-.2,r=.022,h=.03); rim(B,11,lambda q,n,k,a,m: (B.bead(q+n*.07,n,.036,A if k%2 else L,mirror=m,gloss=1.,glow=.2),B.bead(q+n*.095,n,.015,D,mirror=m)))
@piece()
def plumes(B): bandof(B,M,A,r=.040,h=.02); bandof(B,S,y0=.315,y1=-.36,r=.018); rim(B,12,lambda q,n,k,a,m: feather(B,q+n*.01,n,UP+n*.22,.66-.10*(a/PI)+.06*(k%2),.085,(M,L,S)[k%3],(S,A,L)[k%3],q,tip=A if k%2 else D,mirror=m,curl=.16),y0=.42,y1=-.26)
@piece()
def eaglefeathers(B): bandof(B,M,A,r=.040,h=.02); rim(B,8,lambda q,n,k,a,m: B.bead(q+n*.05,n,.028,L if k%2 else A,mirror=m,gloss=.9)); q,n = brow(2.75,B,.40,-.20); [feather(B,q*[0,1,1]+A3([.06*k,.1,0]),A3([0,0,1.]),A3([.28*k,1.-.12*k*k,-.35]),.86-.07*k,.075,L,D,q,tip=None,mirror=k>0,curl=.10) for k in range(4)]; q,n = B.round(1.45,.16); [feather(B,q+n*.05+A3([0,0,.05*k]),n,A3([.12*k,-1.,.1]),.52-.06*k,.055,S,M,q,mirror=True) for k in range(3)]
@piece()
def mahiole(B):      # the feather helmet of the islands
    shell(B,.06,M,y0=.40,y1=-.40,gloss=.4); bandof(B,S,y0=.39,y1=-.41,r=.036,h=.05); pts = [B.top(0,e) if e<PI/2 else B.top(PI,PI-e) for e in np.linspace(.42,2.75,34)]; f = np.linspace(0,1,34); R = A3([p[0]*[0,1,1] for p in pts]); N = A3([unit(p[1]*[0,1,1]) for p in pts]); Q = R+N*(.10+.16*np.sin(PI*np.clip(f*1.1,0,1)))[:,None]; B.tube(Q,N,.02+.085*np.sin(PI*np.clip(f*.94+.03,0,1)),np.stack([S]*34),root=R,sides=12,flat=1.5,rigid=True,mirror=False,ribs=.05,col2=A,gloss=.45)
    for x in B.spread(lambda q: (q[:,1]>.46-.2*ss(.4,.0,q[:,2])-.9*ss(.0,-.55,q[:,2]))&(abs(q[:,0])>.10),.072): c,n,i = B.near(x); x[0]>0 and B.plate(c+n*.055,n,A3([.3,-.4,-1.]),.12,.042,M if B.rng.random()<.8 else S,lift=.2,curl=.1,edge=L,gloss=.35,nu=6)
@piece()
def skybird(B):      # a bird with open wings sits on the head
    bandof(B,M,S,r=.028); c = seat(B)+UP*.16; ball(B,c+A3([0,.03,0]),[.13,.14,.25],M,c,nu=18,nv=11); ball(B,c+A3([0,.17,.24]),[.085,.085,.10],L,c); rod(B,[c+A3([0,.08,.14]),c+A3([0,.17,.22])],[.10,.07],M,c,mirror=False,n=8); rod(B,[c+A3([0,.17,.31]),c+A3([0,.17,.42]),c+A3([0,.10,.46])],[.040,.004],A,c,mirror=False,n=10); ball(B,c+A3([.065,.195,.28]),.020,A,c,mirror=True,glow=.9); wing(B,c+A3([.08,.06,.0]),A3([1.,-.15,-.1]),UP+A3([.45,0,0]),.86,c,c=M,e=S,count=10); [B.plate(c+A3([0,.02,-.2]),UP,A3([.16*k,-.15,-1.]),.5,.06,S,edge=L,root=c,rigid=True,mirror=k>0,nu=8) for k in range(3)]; rod(B,[c+A3([.06,-.08,.02]),c+A3([.07,-.18,.05])],.02,A,c)
# --- India, Tibet, the islands ---
@piece()
def kirita(B):
    c = seat(B); pr = [(.43,-.14,M),(.47,-.09,M),(.45,-.04,S)]; 
    for j in range(6): r = .43-.062*j; y = .0+.145*j; pr += [(r,y,M),(r+.03,y+.03,M),(r+.02,y+.07,A if j%2 else S),(r-.03,y+.12,S)]
    pr += [(.09,.90,M),(.11,.96,M),(.07,1.02,M),(.035,1.10,L),(0,1.16,L)]; lathe(B,c,pr,c,rz=1.1,m=60,flutes=20,depth=.02)
    for j in range(5):
        r = .455-.062*j; y = .05+.145*j
        for k in range(9): a = k/8*PI; m = 0<k<8; ball(B,c+A3([np.sin(a)*r,y,np.cos(a)*r*1.1]),[.026,.034,.026],(A,L,S)[(k+j)%3],c,mirror=m,glow=.3,nu=8,nv=6)
    for k in range(4): q,n = B.face(.0+.16*k,.40-.015*k); h = .34-.05*k; B.plate(q+n*.03+(0 if k else 0),n,UP+n*.1,h,.085,M,lift=0.,curl=.03,edge=S,nu=10,nv=7,root=q,rigid=True,mirror=k>0,gloss=.95); ball(B,q+n*.06+UP*h*.4,[.026,.045,.018],A,q,mirror=k>0,glow=.6)
    q,n = B.round(1.45,.20); flower(B,q+n*.06,unit(n+A3([0,0,.6])),.15,M,A)
@piece()
def chada(B):      # the spire of Siam and Java
    c = seat(B); pr = [(.43,-.14,M),(.47,-.09,M),(.45,-.03,S),(.46,.04,M),(.40,.08,S),(.41,.14,M),(.34,.19,S),(.35,.24,M),(.27,.30,S),(.28,.35,M),(.19,.42,S),(.20,.46,M),(.11,.55,M),(.12,.60,M),(.06,.70,M),(.065,.74,L),(.03,.90,M),(.012,1.15,L),(0,1.30,L)]; lathe(B,c,pr,c,rz=1.1,m=60,flutes=16,depth=.02)
    q,n = B.round(1.42,.16)
    for k in range(6): rod(B,[q+n*.05+A3([0,.04*k,0]),q+A3([.16+.03*k,.02+.12*k,-.02]),q+A3([.22+.02*k,.16+.16*k,.0]),q+A3([.15,.30+.17*k,.02])],[.032,.026,.003],M if k%2 else S,q,sides=7,n=24,flat=.6)
    flower(B,q+n*.07,unit(n+A3([0,0,.5])),.12,L,A); rim(B,15,lambda q,n,k,a,m: B.plate(q+n*.03,n,UP+n*.1,.13,.045,M,lift=0.,curl=.0,edge=A,nu=6,root=q,rigid=True,mirror=m,gloss=.95))
@piece()
def jata(B):      # the coiled hair of the one who sits on the mountain, with the moon in it
    c = seat(B); n = 5
    for j in range(n): R = .36-.052*j; y = -.02+.125*j; a = np.linspace(0,PI,20); rod(B,[c+A3([np.sin(x)*R,y+.02*np.sin(x*5+j),np.cos(x)*R*1.05]) for x in a],.078-.006*j,S if j%2 else D,c,ribs=.026,sides=10,n=60,ends=(.001,.001))
    sc = [(.0,.45),(.35,.45),(.7,.40),(1.1,.30),(1.6,.15),(2.1,.05),(2.6,.0),(PI,.0)]
    for a,e in sc: pts = [B.top(a,x) for x in np.linspace(e,1.25,14)]; B.tube(A3([p[0]+p[1]*.03 for p in pts]),A3([p[1] for p in pts]),.055,D if a%.7<.4 else S,root=A3([p[0] for p in pts]),ribs=.03,sides=8,mirror=0<a<3.1,gloss=.5)
    bandof(B,M,A,r=.022); rod(B,[c+A3([.30+.17*np.sin(x)*1.-.04,.33-.17*np.cos(x),.26]) for x in np.linspace(-2.3,2.3,20)],[.004,.035,.004],L,c,mirror=False,glow=.6); rod(B,[c+A3([0,.62,0]),c+A3([0,.72,.02])],[.16,.05],D,c,mirror=False,n=8,sides=12); q,n1 = B.round(2.2,-.55); [rod(B,[B.round(1.75+.22*k,-.15)[0],B.round(1.75+.22*k,-.6)[0]+B.round(1.75+.22*k,-.6)[1]*.06,B.round(1.5+.2*k,-1.25)[0]+B.round(1.5+.2*k,-1.25)[1]*.05],[.05,.045,.02],D if k%2 else S,[B.round(1.75+.22*k,-.6)[0]],ribs=.03,rigid=False) for k in range(5)]
@piece()
def snailcurls(B):      # the curls of one who is awake
    sc = lambda q: (q[:,1]>.42-.22*ss(.40,.05,q[:,2])-1.1*ss(.0,-.55,q[:,2]))&(q[:,1]>-.75)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.05)&(q[:,1]>-.72)); c = seat(B)
    def curl(q,n,m,root,rg=False):
        if B.lv==2: B.bead(q,n,.06,M,tall=.9,mirror=m,root=root,rigid=rg); return
        t = unit(np.cross(n,UP+A3([.01,0,.02]))); b = np.cross(n,t); th = np.linspace(0,2.3*TAU,18 if B.fine else 9); rr = .042*(1-.9*th/th[-1]); B.tube(q+t*(rr*np.cos(th))[:,None]+b*(rr*np.sin(th))[:,None]+n*(.012+.060*th/th[-1])[:,None],n,np.linspace(.020,.014,len(th)),M,root=root,sides=5,ends=(.05,.2),step=.02,mirror=m,rigid=rg,gloss=.6)
    for x in B.spread(sc,.096):
        if x[0]>-.01: q,n,i = B.near(x); curl(q,n,x[0]>.02,q)
    ball(B,c+UP*.10,[.25,.22,.26],D,c); 
    for e in (.1,.55,1.0,1.45): 
        for a in np.linspace(0,PI,max(2,int(9*np.cos(e)))): d = A3([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); curl(c+UP*.10+d*[.25,.22,.26],d,.01<a<3.1,c,True)
    ball(B,c+UP*.38,[.055,.11,.055],A,c,glow=.8)
def skullon(B,q,n,R,root,m):
    up = UP; t = unit(np.cross(up,n)+A3([1e-3,0,0])); ball(B,q+n*R*.3,[R,R*1.02,R*.95],L,root,mirror=m,gloss=.5,nu=14,nv=10); ball(B,q+n*R*.55-up*R*.72,[R*.58,R*.42,R*.6],L,root,mirror=m,gloss=.5,nu=10,nv=7)
    for s in (1,-1): ball(B,q+n*R*1.02+t*s*R*.40-up*R*.08,[R*.27,R*.30,R*.2],D,root,mirror=m,nu=9,nv=7,gloss=.3); ball(B,q+n*R*1.10+t*s*R*.40-up*R*.08,R*.11,A,root,mirror=m,nu=6,nv=5,glow=1.)
    ball(B,q+n*R*1.18-up*R*.42,[R*.10,R*.16,R*.08],D,root,mirror=m,nu=6,nv=5)
    if B.lv<2:
        for j in range(5): ball(B,q+n*R*1.12-up*R*.78+t*(j-2)*R*.19,[R*.085,R*.16,R*.07],L,root,mirror=m,nu=5,nv=4,gloss=.7)
@piece()
def skullcrown(B):
    bandof(B,M,r=.034); bandof(B,S,M,y0=.33,y1=-.35,r=.016)
    for k in range(5): a = .40*k; q,n = brow(a,B,.46,-.2); q = q if k else q*[0,1,1]; skullon(B,q+UP*.10+n*.05,unit(n*[1,.1,1]),.125 if k else .15,q,k>0); rod(B,[q+UP*(.23 if k else .27)+n*.04,q+UP*(.40 if k else .5)+n*.05],[.040,.004],A,q,mirror=k>0,n=10,glow=.5); ball(B,q+UP*(.29 if k else .34)+n*.05,.030,M,q,mirror=k>0)
    for k in range(4): a = .2+.40*k; q,n = brow(a,B,.43,-.22); B.plate(q+n*.02,n,UP+n*.1,.26,.07,M,lift=0.,edge=A,root=q,rigid=True,gloss=.9)
# --- China, Japan, Korea ---
@piece()
def mian(B):      # the emperor's board with its strings of jade
    c = seat(B); lathe(B,c,[(.42,-.14,M),(.46,-.10,M),(.43,-.02,D),(.41,.26,D),(.43,.29,M),(0,.30,M)],c,rz=1.1); x,z = .40,.78; block(B,[c+A3([sx*x,.33+dy-(.04 if sz>0 else 0),sz*z]) for dy in (0,.05) for sz in (-1,1) for sx in (-1,1)],S,c,False,studs=(0,1)); rod(B,[c+A3([0,.36,z]),c+A3([x,.36,z]),c+A3([x,.38,0]),c+A3([x,.40,-z]),c+A3([0,.40,-z])],.026,M,c,soft=0,n=40)
    for sg in (1,-1):
        for k in range(5):
            for j in range(7 if sg<0 else 6): ball(B,c+A3([.035+.082*k,.29-.052*j,sg*z]),.023,(A,L,M)[(j+k)%3],c,mirror=True,nu=7,nv=5,rigid=True,glow=.1)
    rod(B,[c+A3([-.55,.10,0]),c+A3([.55,.10,0])],.018,M,c,mirror=False,n=8); ball(B,c+A3([.57,.10,0]),.045,A,c,mirror=True)
    q,n = B.round(1.42,.12); [ball(B,q+n*.06+A3([0,-.07*k,.0]),.026,L if k%2 else A,q,mirror=True,nu=8,nv=6) for k in range(11)]
@piece()
def phoenix(B):      # the bride of heaven's crown
    shell(B,lambda f,a: .06+.12*np.sin(min(f*1.4,1)*PI/2),S,y0=.41,y1=-.35,gloss=.85); bandof(B,M,A,y0=.40,y1=-.36,r=.036,h=.06); c = seat(B)
    for j,(y,r,m1) in enumerate(((.50,.10,9),(.68,.12,8),(.84,.13,6))): rim(B,m1,lambda q,n,k,a,m: flower(B,q+n*(.12+.02*j),n,.10,(M,L,A)[(k+j)%3],M,m,petals=6),y0=y,y1=y-.55)
    for sx in (0,1): p = c+A3([.30*sx,.22-.04*sx,.28]); ball(B,p,[.05,.05,.09],M,c,mirror=sx>0); ball(B,p+A3([0,.07,.08]),.034,M,c,mirror=sx>0); rod(B,[p+A3([0,.07,.11]),p+A3([0,.05,.17])],[.015,.003],A,c,mirror=sx>0,n=5); [B.plate(p+A3([0,0,-.05]),FRONT,A3([np.sin(b),np.cos(b),-.2]),.30,.045,(S,A,M)[j%3],edge=M,root=c,rigid=True,mirror=sx>0 or b>0,nu=8) for j,b in enumerate(np.linspace(-.8,.8,7) if sx else np.linspace(0,.9,4))]; [ball(B,p+A3([0,.05-.05*i,.18]),.016,L if i%2 else A,c,mirror=sx>0,nu=6,nv=5) for i in range(5)]
    for k in range(4): q,n = B.round(1.28+.16*k,.10); [ball(B,q+n*.08+A3([0,-.062*i,.0]),.022 if i%4 else .034,(L,A,M)[i%3],q,mirror=True,nu=7,nv=5) for i in range(15)]
@piece()
def topknot(B):
    c = seat(B); bandof(B,M,r=.026); [B.tube(A3([p[0]+p[1]*.02 for p in pts]),A3([p[1] for p in pts]),.050,D if k%2 else S,root=A3([p[0] for p in pts]),ribs=.0,sides=8,mirror=0<k<12,gloss=.75) for k,pts in enumerate([[B.top(a,x) for x in np.linspace(.36 if a<.8 else .2-.12*a,1.35,14)] for a in np.linspace(0,PI,13)])]
    ball(B,c+UP*.18,[.17,.17,.17],D,c,nu=18,nv=11); lathe(B,c,[(.14,.0,M),(.17,.04,M),(.15,.09,A),(.16,.13,M),(.11,.16,M)],c); B.plate(c+A3([0,.10,.15]),FRONT,UP,.36,.11,M,edge=A,lift=0.,root=c,rigid=True,mirror=False,nu=10,nv=7,gloss=.95); rod(B,[c+A3([-.50,.20,0]),c+A3([.50,.20,0])],[.012,.018],M,c,mirror=False,n=8); ball(B,c+A3([.52,.20,0]),[.05,.07,.05],L,c,mirror=True,glow=.3); ball(B,c+A3([0,.24,.18]),.034,A,c,glow=.6)
@piece()
def eboshi(B): c = seat(B); lathe(B,c,[(.42,-.14,M),(.455,-.10,M),(.43,-.05,D),(.40,.10,D),(.33,.35,D),(.25,.60,D),(.15,.76,D),(.04,.82,D),(0,.82,D)],c,rz=1.05,lean=.25,flutes=9,depth=.02,gloss=.85); bandof(B,L,r=.03); [rod(B,[c+A3([.05,.75-.1*k,-.15]),c+A3([.12,.95-.1*k,-.35]),c+A3([.12,.7-.2*k,-.65]),c+A3([.10,.0-.2*k,-.75])],[.035,.03,.02],D,c,flat=.3) for k in (0,1)]; disc(B,c+A3([0,.22,.42]),.12,A,M,c)
# --- Africa ---
@piece()
def beadcone(B):      # the great crown of Ile-Ife: beads all over, birds round it
    c = seat(B); lathe(B,c,[(.44,-.14,M),(.46,-.08,M),(.40,.10,S),(.32,.35,S),(.22,.60,S),(.12,.80,M),(.06,.88,M),(0,.9,M)],c,rz=1.1)
    for j in range(13): y = -.06+.068*j; r = np.interp(y,[-.1,.1,.35,.6,.8,.9],[.47,.41,.33,.23,.13,.06]); a = np.linspace(0,PI,24); rod(B,[c+A3([np.sin(x)*r,y+.035*np.sin(x*8+j),np.cos(x)*r*1.1]) for x in a],.027,(M,A,L,S)[j%4],c,sides=7,n=64,ribs=.020,col2=(L,M,S,A)[j%4],soft=1,ends=(.001,.001)) 
    def bird(p,s,m): ball(B,p,A3([.05,.06,.09])*s,L,c,mirror=m); ball(B,p+A3([0,.075,.06])*s,.04*s,L,c,mirror=m,nu=9,nv=7); rod(B,[p+A3([0,.075,.09])*s,p+A3([0,.06,.17])*s],[.014*s,.003],A,c,mirror=m,n=5); B.plate(p+A3([0,0,-.06])*s,UP,A3([0,.3,-1.]),.16*s,.04*s,M,root=c,rigid=True,mirror=m,nu=6)
    bird(c+UP*.95,1.5,False); [bird(c+A3([np.sin(a)*r,y,np.cos(a)*r*1.1]),1.,0<a) for a,r,y in ((.6,.42,.18),(1.6,.42,.18),(1.1,.30,.48))]
    for k in range(6): q,n = B.round(1.15+.10*k,.18); [ball(B,q+n*.07+A3([0,-.055*i,.0]),.022,(M,L,A,S)[(i//2+k)%4],q,mirror=True,nu=7,nv=5) for i in range(16-abs(k-3))]
@piece()
def coralcap(B):      # a net of red beads, and the rods that stand up
    sc = lambda q: (q[:,1]>.40-.22*ss(.40,.05,q[:,2])-1.0*ss(.0,-.55,q[:,2]))&(q[:,1]>-.70)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.08)&(q[:,1]>-.72))
    for i,x in enumerate(B.spread(sc,.060)):
        if x[0]>-.01: q,n,_ = B.near(x); B.bead(q,n,.037,M if i%7 else L,tall=1.,mirror=x[0]>.02,gloss=.9)
    for dy in (0,.07,-.07): bandof(B,M,A if dy==0 else None,y0=.385+dy,y1=-.35+dy,r=.034)
    for k in range(5): q,n = brow(1.1+.2*k,B,.45,-.2); rod(B,[q,q+UP*.35+n*.10,q+UP*.62+n*.04],[.024,.018],M,q,ribs=.03,col2=A); ball(B,q+UP*.64+n*.04,.034,L,q,mirror=True)
    for k in range(7): q,n = B.round(1.2+.13*k,.0); [ball(B,q+n*.06+A3([0,-.058*i,.0]),.023,M if i%6 else L,q,mirror=True,nu=7,nv=5) for i in range(15)]
@piece()
def cowries(B):
    bandof(B,M,S,r=.030)
    for j in range(7):
        a = j/6*PI; pts = [B.top(a,x) for x in np.linspace(.42-.16*a,1.42,9 if B.lv<2 else 5)]; B.tube(A3([p[0]+p[1]*.012 for p in pts]),A3([p[1] for p in pts]),.052,D,root=A3([p[0] for p in pts]),ribs=.03,mirror=0<j<6,gloss=.5)
        for p in pts: B.bead(p[0]+p[1]*.035,p[1],.044,L,long=1.45,tall=.6,mirror=0<j<6,gloss=.85,along=UP+A3([.1,0,-.3])); B.bead(p[0]+p[1]*.056,p[1],.012,D,long=2.6,tall=.5,mirror=0<j<6,along=UP+A3([.1,0,-.3]))
    c = seat(B); [B.bead(c+A3([0,.02+.0*k,0]),UP,.07,L,mirror=False) for k in (0,)]; rim(B,12,lambda q,n,k,a,m: (B.bead(q+n*.04,n,.036,L,long=1.4,tall=.6,mirror=m,gloss=.85),B.bead(q+n*.058,n,.010,D,long=2.4,mirror=m)))
    for k in range(7): q,n = B.round(1.5+.17*k,-.08); rod(B,[q+n*.02,q+n*.05+A3([0,-.45,.02]),q+n*.02+A3([0,-.95,.08])],[.036,.034,.028],D,q,ribs=.035,rigid=False); [B.bead(q+n*.07+A3([0,-.2-.25*i,.02]),n,.032,(L,M,A)[(i+k)%3],long=1.4,root=q) for i in range(3)]
# --- horns ---
@piece()
def ramhorns(B):
    q,n = B.round(1.12,.34); t = np.linspace(0,1,70); th = 2.2-t*1.35*TAU; R = .34*(1-.62*t); c = q+A3([.20,-.22,-.06]); pts = np.c_[c[0]+.05+.16*t+R*np.cos(th)*.55,c[1]+R*np.sin(th),c[2]+R*np.cos(th)*-.75+.10*t]; pts = np.r_[[q-n*.02],pts]; rod(B,pts,[.13,.135,.11,.06,.012],[S,L,L,M],q,sides=14,n=80,soft=2,ribs=.055,gloss=.6); bandof(B,M,r=.026)
@piece()
def bullhorns(B): q,n = B.round(1.05,.36); rod(B,[q,q+A3([.26,.04,.02]),q+A3([.48,.16,.08]),q+A3([.58,.42,.14]),q+A3([.50,.70,.18])],[.12,.11,.075,.008],[S,L,L,D],q,sides=14,n=60,ribs=.06,gloss=.7); bandof(B,M,A,r=.030); gem(B,*B.face(0,.40),.05,mirror=False); [B.tube(*(lambda p: (A3([x[0]+x[1]*.02 for x in p]),A3([x[1] for x in p])))([B.top(a,e) for e in np.linspace(.3,1.4,12)]),.045,D,root=A3([B.top(a,e)[0] for e in np.linspace(.3,1.4,12)]),ribs=.03,mirror=a>0) for a in (0,.35,.7,1.2)]
@piece()
def goathorns(B): q,n = B.face(.22,.43); rod(B,[q,q+A3([.05,.24,.06]),q+A3([.13,.52,-.06]),q+A3([.22,.76,-.32]),q+A3([.27,.86,-.64])],[.10,.095,.065,.008],[S,M,L],q,sides=12,n=64,ribs=.045,gloss=.55); bandof(B,S,D,r=.022)
def antler(B,q,s,c=(S,L)):
    beam = curve([q,q+s*A3([.16,.18,-.06]),q+s*A3([.42,.42,-.12]),q+s*A3([.56,.74,-.06]),q+s*A3([.50,1.06,.06])],50); rod(B,beam[::5],[.062*s,.05*s,.034*s,.008],[c[0],c[1],L],q,sides=9,n=60,soft=1,ribs=.05,gloss=.5)
    for i,d,Ln in ((7,[-.05,.5,.85],.34),(18,[.1,.75,.55],.36),(28,[-.45,.9,.2],.36),(36,[.8,.55,.1],.34),(42,[-.4,1.,-.1],.26)): p = beam[i]; d = unit(A3(d)); rod(B,[p,p+d*Ln*s*.5+UP*.02,p+d*Ln*s+UP*.08*s],[.034*s,.024*s,.004],[c[1],L],q,sides=7,n=16,gloss=.5)
@piece()
def antlers(B): antler(B,B.face(.25,.44)[0],1.); bandof(B,S,M,r=.026); rim(B,9,lambda q,n,k,a,m: B.plate(q+n*.02,n,UP*.8+np.cross(n,UP)*(.5 if k%2 else -.5),.17,.045,M if k%2 else A,lift=.3,curl=.25,edge=L,mirror=m,nu=7))
@piece()
def ironantlers(B): shell(B,.05,S,y0=.39,y1=-.45,gloss=.4); bandof(B,M,y0=.385,y1=-.46,r=.045,h=.04); antler(B,B.face(.25,.50)[0],.85,(D,M)); rim(B,12,lambda q,n,k,a,m: [ball(B,q+n*.07+A3([0,-.05*i,.0]),.016,M if i%2 else A,q,mirror=m,nu=6,nv=5,rigid=False) for i in range(5 if abs(a)>1. else 1)]); [B.plate(q+n*.05,n,-UP,.6,.05,(M,S,A)[k%3],edge=L,lift=.05,nu=9) for k,(q,n) in enumerate([B.round(1.5+.15*k,-.1) for k in range(9)])]
@piece()
def demonhorns(B): q,n = B.face(.34,.42); t = np.linspace(0,1,50); th = PI-.5-t*1.05*TAU; R0 = .36*(1-.55*t); rod(B,np.c_[q[0]+.30+R0*np.cos(th)+.10*t,q[1]+.05+R0*np.sin(th)-.02*t,q[2]-.06-.15*np.sin(t*PI)+.42*t**1.5],[.11,.12,.08,.01],[D,S,L,D],q,sides=14,n=90,soft=2,ribs=.05,gloss=.6); [rod(B,[B.top(0,.7+.28*k)[0]*[0,1,1],B.top(0,.7+.28*k)[0]*[0,1,1]+A3([0,.24-.02*k,-.04])],[.045,.003],[S,L],B.top(0,.7+.28*k)[0],mirror=False,n=8) for k in range(3)]
@piece()
def eyehorn(B): bandof(B,D,S,r=.026); [rod(B,[q,q+n*.10+UP*.12,q+n*.06+UP*(.36-.05*k)],[.055-.006*k,.04,.004],[D,M,L],q,mirror=k>0,ribs=.03,n=20) for k,(q,n) in enumerate([tuple(x*([0,1,1] if k==0 else 1) for x in B.face(.155*k,.43-.02*k)) for k in range(4)])]
# --- living things ---
def snake(B,p,r,root,c=M,c2=S,mirror=True,rigid=True,head=1.5,n=44,eyes=True):
    Q = rod(B,p,[r*.8,r,r,r*.75],c,root,sides=8,n=n,soft=2,ribs=r*1.1,col2=c2,mirror=mirror,rigid=rigid,gloss=.8,ends=(.2,.02)); d = unit(Q[-1]-Q[-3]); e = Q[-1]+d*r*1.3; s = unit(np.cross(UP+A3([.02,0,.05]),d)); u = np.cross(d,s)
    V = [];  nu,nv = (9,7) if B.fine else (6,4)
    for i in range(nv):
        f = i/(nv-1); w = r*head*(.55+.75*np.sin(PI*min(f*1.25,1)*.9))*(1-.55*f**3) if 0<i<nv-1 else r*.1
        for j in range(nu): a = j/nu*TAU; V.append(Q[-1]+d*(f*r*4.4-r*.6)+s*np.cos(a)*w+u*np.sin(a)*w*.62)
    T = [x for i in range(nv-1) for j in range(nu) for x in ([i*nu+j,(i+1)*nu+j,i*nu+(j+1)%nu],[i*nu+(j+1)%nu,(i+1)*nu+j,(i+1)*nu+(j+1)%nu])]; V = A3(V); T = A3(T); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T = T if (cr*(V[T].mean(1)-V.mean(0))).sum()>0 else T[:,::-1]; B.add(V,T,root,c,h=1.,rigid=rigid,mirror=mirror,gloss=.85)
    if eyes and B.lv<2: [ball(B,e+d*r*.4+s*sg*r*head*.85+u*r*.45,r*.36,A,root,mirror=mirror,rigid=rigid,nu=7,nv=5,glow=1.) for sg in (1,-1)]
@piece()
def snakehair(B):
    R = np.random.default_rng(5)
    for k in range(15):
        a = (.15+k*.195); e = (.62,1.05,.35)[k%3]-.12*a; q,n = B.top(a,e); s = 1 if k%2 else -1; side = np.cross(n,UP+A3([.01,0,.1])); side = unit(side); h = .36+.22*R.random(); p = [q-n*.02,q+n*.12,q+n*.22+side*.10*s+UP*.06,q+n*(h*.75)-side*.08*s+UP*(.16-.05*a),q+n*h+side*.10*s+UP*(.20-.13*a)+FRONT*.06,q+n*(h+.04)+side*.06*s+UP*(.14-.13*a)+FRONT*.20]; snake(B,p,.034+.010*R.random(),q,(M,S,D)[k%3],(S,A,M)[k%3])
    for a,e in ((0,.75),(0,1.2)): q,n = B.top(a,e); q = q*[0,1,1]; snake(B,[q,q+n*.14,q+n*.26+A3([.07,.05,0]),q+n*.36+A3([-.06,.12,.04]),q+n*.40+A3([.02,.13,.18])],.044,q,mirror=False)
@piece()
def flames(B):
    sc = lambda q: (q[:,1]>.42-.20*ss(.40,.05,q[:,2])-.9*ss(.0,-.55,q[:,2]))&(q[:,1]>-.6)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.1)&(q[:,1]>-.72)); bandof(B,M,r=.024)
    for x in B.spread(sc,.145):
        if x[0]<-.02: continue
        q,n,_ = B.near(x); v = B.rng.random(); h = .34+.42*v+.28*ss(.2,.9,x[1]); d = unit(n*.55+UP*1.); s = unit(np.cross(d,FRONT+A3([.1,0,0]))); rod(B,[q-n*.02]+[q+d*h*f+s*.045*np.sin(f*8+v*9)*f for f in (.2,.4,.6,.8,1.)],[.075,.07,.045,.003],[S,M,A,L],q,sides=7,n=26,soft=2,mirror=x[0]>.02,glow=.75,gloss=.4,flat=.6)
@piece()
def crystals(B):
    bandof(B,M,r=.024); R = np.random.default_rng(8)
    for k in range(26): a = (k*.61)%PI; e = .55+.85*((k*.37)%1); q,n = B.top(a,e); d = unit(n+UP*.6+A3(R.normal(0,.16,3))); h = (.24+.42*R.random())*(1-.12*a); r = .040+.035*R.random(); rod(B,[q-d*.04,q+d*h*.78,q+d*h],[r*.85,r,.002],(M,A,L)[k%3],q,sides=6,n=14 if B.fine else 6,soft=0,mirror=.06<a<3.08,gloss=1.,glow=.22,ends=(.001,.001))
    rim(B,10,lambda q,n,k,a,m: rod(B,[q,q+UP*(.20 if k%2 else .12)+n*.05],[.035,.002],L if k%2 else A,q,sides=6,n=5,soft=0,mirror=m,gloss=1.,glow=.2))
@piece()
def corals(B):
    bandof(B,M,S,r=.026); [bough(B,q,A3([.5*np.sin(a)+.0,1.,.2*np.cos(a)]),.50,.040,q,2,31+k,c=M,mirror=k>0) for k,(a,(q,n)) in enumerate([(a,brow(a,B,.43,-.22)) for a in (.5,1.1,1.8)])]
    rim(B,9,lambda q,n,k,a,m: [B.plate(q+n*.04-UP*.02,n,UP*np.cos(b)+np.cross(n,UP)*np.sin(b),.15,.035,L if k%2 else A,lift=.15,curl=.15,edge=M,nu=5,mirror=m or b>0) for b in np.linspace(-.9,.9,5) if m or b>=0]); gem(B,*B.face(0,.40),.05,L,mirror=False)
@piece()
def fins(B):
    for k in range(15): e = .42+.165*k; q,n = B.top(0,e) if e<PI/2 else B.top(PI,PI-e); q = q*[0,1,1]; n = unit(n*[0,1,1]); h = .30+.34*np.sin(PI*k/14); rod(B,[q,q+n*h*.6-FRONT*.04,q+n*h-FRONT*.12],[.022,.004],M,q,mirror=False,n=10,sides=6); k<14 and B.plate(q+n*.0,A3([1.,0,0]),n-FRONT*.22,h*.86,.10,S if k%2 else A,lift=0.,curl=.0,edge=M,root=q,rigid=True,mirror=False,nu=8)
    q,n = B.round(1.5,-.12)
    for k in range(7): b = -.7+.33*k; d = unit(A3([.75,np.sin(b),-.55])); rod(B,[q,q+d*.28,q+d*(.50-.03*abs(k-3))],[.020,.004],M,q,n=10,sides=6); B.plate(q,unit(A3([.6,0,.8])),d+A3([0,.15,0]),.44,.075,S if k%2 else A,lift=0.,curl=0.,edge=M,root=q,rigid=True,nu=8)
    sc = lambda q: (q[:,1]>.44-.20*ss(.40,.05,q[:,2])-1.2*ss(.0,-.55,q[:,2]))&(q[:,1]>-.9)&(abs(q[:,0])>.06)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.1)&(q[:,1]>-.72))
    for x in B.spread(sc,.085): q,n,_ = B.near(x); x[0]>0 and B.plate(q,n,A3([.2,-.4-ss(.3,-.5,x[2]),-1.]),.135,.062,M if B.rng.random()<.6 else S,lift=.15,curl=.12,edge=L,gloss=.8,nu=6)
@piece()
def maw(B):      # looking out of the mouth of a beast
    shell(B,lambda f,a: .09+.10*np.sin(f*PI)*max(np.cos(a),0)**.5,M,y0=.46,y1=-.75,gloss=.5); sc = lambda q: (q[:,1]>.50-.22*ss(.40,.05,q[:,2])-1.5*ss(.0,-.55,q[:,2]))&(q[:,1]>-.95)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.1)&(q[:,1]>-.72))
    for i,x in enumerate(B.spread(sc,.085)): q,n,_ = B.near(x); x[0]>0 and B.plate(q+n*.09,n,A3([.2,-.3-ss(.3,-.5,x[2]),-1.]),.18,.060,(M,M,S)[i%3],lift=.25,curl=.12,edge=D,gloss=.45,nu=6)
    bandof(B,A,y0=.45,y1=-.74,r=.05,h=.10); q0 = B.face(0,.62)[0]; ball(B,q0+A3([0,.06,.10]),[.20,.10,.17],M,q0); ball(B,q0+A3([.09,.07,.24]),.030,D,q0,mirror=True); ball(B,q0+A3([.25,.17,-.02]),.080,A,q0,mirror=True,glow=.9); ball(B,q0+A3([.265,.175,.045]),[.018,.050,.02],D,q0,mirror=True); rod(B,[q0+A3([.10,.22,.04]),q0+A3([.26,.28,.02]),q0+A3([.38,.20,-.08])],[.04,.045,.02],S,q0)
    for k in range(8): q,n = brow(.10+.15*k,B,.45,-.1); h = .17 if k in (1,2) else .10; rod(B,[q+n*.14,q+n*.15-UP*h*.6,q+n*.11-UP*h],[.030,.022,.002],L,q,n=10)
    q,n = B.round(1.35,.45); B.plate(q+n*.08,unit(n+FRONT),A3([.45,1.,-.2]),.30,.10,M,edge=S,curl=.2,keel=-.3,root=q,rigid=True)
@piece()
def hood(B,h0=.15):
    hem = 30 if B.fine else 12; back = 16 if B.fine else 6; V = []; R = []; C = []; cen = A3([0,-.12,-.16])
    for i in range(hem+1):
        f = i/hem*2.02; e = B.round(.02+.95*np.sin(min(f,PI/2)),.55-.45*f**1.2 if f<2. else -.45-.9*(f-2.))[0] if f>.35 else B.top(f*.9,.62)[0]; d0 = unit(e-cen)
        for j in range(back+1): g = j/back; b = unit(A3([.0,-.15-.22*max(f-1.2,0),-1.])); w = np.arccos(np.clip(d0@b,-1,1)); d = (np.sin((1-g)*w)*d0+np.sin(g*w)*b)/max(np.sin(w),1e-3); q,n = B.ray(cen+d*4,-d); n = n if n@d>0 else -n; hh = h0+.05*(1-g)**4+.035*np.sin(f*9+g*3)*np.sin(g*PI)+.05*g; V.append(q+unit(n+d)*hh); R.append(q); C.append(M if g>.10 else S)
    W = back+1; T = [x for i in range(hem) for j in range(back) for x in ([i*W+j,i*W+j+1,(i+1)*W+j],[i*W+j+1,(i+1)*W+j+1,(i+1)*W+j])]; V = A3(V); dd = np.linalg.norm(V-cen,axis=1).reshape(hem+1,W); pad = lambda x: np.pad(x,1,mode='edge'); near8 = lambda x: np.stack([pad(x)[1+i:hem+2+i,1+j:W+1+j] for i in (-1,0,1) for j in (-1,0,1)]); wide = near8(near8(near8(dd).max(0)).max(0)).max(0) if B.fine else near8(dd).max(0); [wide := near8(wide).mean(0) for _ in range(8 if B.fine else 2)]; V = cen+unit(V-cen)*np.maximum(wide,dd-.02).reshape(-1,1); T = A3(T); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); T = T if (cr*(V[T].mean(1)-cen)).sum()>0 else T[:,::-1]; B.add(V,T,R,C,h=1.,gloss=.35); B.tube(V[::W],unit(V[::W]-cen),.030,S,root=A3(R)[::W],ribs=.04,col2=A,ends=(.001,.05),gloss=.8); [B.bead(V[i*W]+FRONT*.02,FRONT,.022,A,root=R[i*W],gloss=1.,glow=.4) for i in range(1,hem,3)]
    if B.lv==2: return
    G = V.reshape(hem+1,W,3); K = A3(R).reshape(hem+1,W,3)
    for j in range(1,W-1,1 if not B.fine else 2): nn = unit(G[:,j]-cen); B.tube(G[:,j]*np.where((np.arange(hem+1)>0)[:,None],1,[0,1,1])+nn*.006,nn,.022,(S,A,M,L)[(j//2)%4],root=K[:,j],ribs=.034,col2=L if j%4==1 else D,sides=6,gloss=.75,ends=(.001,.1))
    for j in range(2,W-1,2):
        for i in range(0,hem,2 if B.fine else 4): q = G[i,j]; i and B.bead(q+unit(q-cen)*.004,unit(q-cen),.034 if i%4 else .046,(A,L,M)[(i//2+j)%3],root=K[i,j],long=1.2,gloss=.95,glow=.12)
@piece()
def furhat(B):
    shell(B,lambda f,a: .07+.08*np.sin(f*PI/2),S,y0=.42,y1=-.35,gloss=.35); c = seat(B)
    for j,(y,d) in enumerate(((.40,.0),(.47,.04),(.54,.03),(.60,.0))): rim(B,32 if B.lv<2 else 14,lambda q,n,k,a,m: B.plate(q+n*(.05+d),n,UP*((-1.,-.3,.4,1.)[j])+n*.9+A3([(k*7%3-1)*.2,0,0]),.18,.040,M if (k+j)%3 else L,lift=.1,curl=.25,edge=D if k%2 else None,gloss=.3,nu=5,mirror=m),y0=y,y1=y-.72)
    ball(B,c+UP*.22,.06,A,c,glow=.3); q,n = B.round(1.6,-.2); [B.plate(q+n*.03+A3([0,0,-.05*k]),n,-UP+A3([.1,0,.1]),.75,.07,M,edge=L,curl=.2,nu=10,gloss=.3) for k in range(3)]
@piece()
def turban(B):
    c = seat(B)
    for j in range(6):
        y = .46+.095*j; R = .075+.006*j; a = np.linspace(0,PI,24); pts = [B.top(x,.42+.13*j-(1.02-.10*j)*(.5-.5*np.cos(x))**1.6+.06*np.sin(x*1.5+j)) for x in a]; Q = A3([p[0]+p[1]*(.07+.015*np.sin(x*3+j*2)) for p,x in zip(pts,a)]); Q[0,0] = Q[-1,0] = 0; B.tube(Q,A3([p[1] for p in pts]),R,M if j%2 else S,root=A3([p[0] for p in pts]),sides=9,flat=1.,ends=(.001,.001),ribs=.0,gloss=.45)
    ball(B,c+UP*.12,[.30,.14,.30],S,c); q,n = B.face(0,.52); gem(B,q+n*.15,n,.07,mirror=False,root=None); feather(B,q+n*.14,n,UP-FRONT*.15,.62,.085,L,A,q,tip=A,mirror=False); rod(B,[q+n*.17+A3([.0,-.02,0]),q+n*.18+A3([.16,-.05,-.02]),q+n*.12+A3([.34,.0,-.10])],.012,M,q)
@piece()
def stonehat(B): c = seat(B); lathe(B,c,[(.40,-.10,M),(.50,-.06,M),(.52,.0,M),(.52,.28,M),(.49,.33,M),(.30,.34,S),(.27,.36,S),(.26,.46,S),(.20,.49,S),(0,.50,S)],c,rz=1.08,flutes=7,depth=.012,gloss=.15); bandof(B,S,r=.035)
@piece()
def shells(B):
    bandof(B,M,r=.028)
    rim(B,10,lambda q,n,k,a,m: [B.plate(q+n*.03,n,UP*np.cos(b)+np.cross(n,UP)*np.sin(b),(.24 if k%2==0 else .16),.045,(L,M,S)[k%3],lift=.12,curl=.25,edge=A,nu=8,root=q,mirror=m or b>0) for b in np.linspace(-.8,.8,7) if m or b>=0]+[B.bead(q+n*.06,n,.034,L,mirror=m,gloss=1.,glow=.2)]); rim(B,12,lambda q,n,k,a,m: B.bead(q+n*.02,n,.028,L if k%2 else A,mirror=m,gloss=1.),y0=.33,y1=-.36); c = seat(B); t = np.linspace(0,3*TAU,90); rod(B,[c+A3([np.cos(x)*.17*(1-x/t[-1]*.95),.02+.42*x/t[-1],np.sin(x)*.17*(1-x/t[-1]*.95)]) for x in t],[.10,.07,.012],L,c,mirror=False,n=110,soft=0,ribs=.05,col2=M,step=.015)
@piece()
def reeds(B):      # grass and palm: the islands and the forest
    bandof(B,S,M,r=.034); R = np.random.default_rng(2)
    rim(B,16,lambda q,n,k,a,m: [B.plate(q+n*.02,n,UP+n*(.15+.35*j)+np.cross(n,UP)*R.normal(0,.25),.50+.22*R.random()-.1*j,.040,(M,S,L)[(k+j)%3],lift=.05,curl=.45,edge=L,keel=.4,nu=10,root=q,rigid=True,mirror=m) for j in range(3)]); rim(B,8,lambda q,n,k,a,m: flower(B,q+n*.05,n,.085,A,L,m,petals=5))
@piece()
def spiderweb(B):
    c = seat(B)+UP*.13; bandof(B,D,L,r=.022); ball(B,c+A3([0,.06,-.16]),[.20,.18,.25],M,c,nu=20,nv=12); ball(B,c+A3([0,.03,.14]),[.12,.10,.13],S,c); [ball(B,c+A3([.035+.03*k,.07-.02*k,.24-.02*k]),.020,A,c,mirror=True,glow=1.,nu=7,nv=5) for k in range(3)]
    for k in range(4): z = .20-.13*k; rod(B,[c+A3([.09,.02,z*.7]),c+A3([.30,.24,z+.10*(1.5-k)]),c+A3([.52,.02,z+.22*(1.5-k)]),c+A3([.58,-.34,z+.30*(1.5-k)])],[.026,.024,.006],M,c,ribs=.05,col2=D,n=34,soft=2)
    [B.plate(c+A3([0,.245-.015*k,-.10-.07*k]),UP,A3([0,0,-1.]),.10,.05,A,root=c,rigid=True,mirror=False,nu=5) for k in range(3)]
@piece()
def scorpion(B):
    c = seat(B)+UP*.08; bandof(B,M,S,r=.028); [ball(B,c+A3([0,.02+.02*np.sin(k),.22-.10*k]),[.15-.012*k,.07,.075],M if k%2 else S,c) for k in range(6)]; rod(B,[c+A3([0,.04,-.32]),c+A3([0,.16,-.52]),c+A3([0,.46,-.60]),c+A3([0,.72,-.42]),c+A3([0,.74,-.18])],[.065,.055,.045,.04],M,c,mirror=False,ribs=.09,col2=S,n=50,sides=9); rod(B,[c+A3([0,.74,-.18]),c+A3([0,.70,-.08]),c+A3([0,.60,-.06])],[.05,.004],A,c,mirror=False,n=10,glow=.5)
    rod(B,[c+A3([.10,.03,.24]),c+A3([.32,.08,.32]),c+A3([.36,.05,.52])],[.035,.03],M,c,ribs=.06); [rod(B,[c+A3([.36,.05,.50]),c+A3([.36+s*.09,.06,.62]),c+A3([.35+s*.01,.05,.76])],[.05,.03,.004],S,c,n=14) for s in (1,-1)]; [rod(B,[c+A3([.12,.02,.16-.11*k]),c+A3([.36,.12,.16-.13*k]),c+A3([.50,-.14,.18-.16*k])],[.018,.005],M,c,n=16) for k in range(4)]

# --- beards: rooted along the jaw, and they go with it ---
def jawline(B,n): return [(t,B.round(a,y)) for t,a,y in ((i/(n-1),1.30*(i/(n-1)),-.93+.62*(i/(n-1))**1.6) for i in range(n))]
def strands(B,n,Ln,r,put,rows=2):
    for j in range(rows):
        for i,(t,(q,nn)) in enumerate(jawline(B,n-j)): put(q+UP*(-.05*j if t<.6 else .0),nn,t,i,j,t>1e-3)
    for i in range(5): x = .035+.052*i; q,nn = B.face(x,-.435-.02*i*i*.35); B.tube(A3([q+nn*.02,q+nn*.045+A3([.05,-.03,0]),B.face(min(x+.12,.36),-.56-.03*i)[0]+nn*.03]),nn,.020,S if i%2 else M,root=A3([q,q,B.face(min(x+.12,.36),-.56-.03*i)[0]]),ends=(.2,.5),gloss=.5)      # the upper lip
@piece('zeus')
def curledbeard(B):      # rows of rolled locks, as kings wore it between the two rivers
    def put(q,n,t,i,j,m):
        H = (.98-.45*t)*(1-.10*j); 
        for k in range(int(H/.105)): p = q+A3([0,-.02-.105*k,.0])+n*(.055+.045*np.sin(min(k*.45,PI)))+A3([0,0,.03*k*(1-t)-.01*k*k*.3]); th = np.linspace(0,1.7*TAU,16 if B.fine else 7); rr = .046*(1-.8*th/th[-1]); s = 1 if (i+k)%2 else -1; tt = unit(np.cross(UP,n)); B.tube(p+tt*(rr*np.cos(th)*s)[:,None]+UP*(rr*np.sin(th))[:,None]+n*(.02*th/th[-1])[:,None],n,.020,(M,S)[k%2],root=q,sides=5,ends=(.05,.2),step=.02,mirror=m,gloss=.55)
    strands(B,11,1.,.03,put,2)
@piece('zeus')
def longbeard(B):
    def put(q,n,t,i,j,m): H = (1.15-.65*t)*(1-.12*j); w = .05; f = np.linspace(0,1,9); pts = [q+n*(.03+.10*np.sin(min(x*2.2,PI/2))+.02*j)+A3([-q[0]*.45*x,-H*x,.05*(1-x)])+A3([1,0,0])*w*x*np.sin(x*9+i*2.1+j)*(1 if m else .6) for x in f]; B.tube(A3(pts),n,np.interp(f,[0,.2,.8,1],[.034,.046,.030,.006]),(M,S,M,L)[(i+j)%4],root=q,sides=7,ends=(.1,.2),step=.035,mirror=m,sway=[0,.1,.3,.5],gloss=.5)
    strands(B,12,1.,.03,put,3)
@piece('zeus')
def braidbeard(B):
    def put(q,n,t,i,j,m):
        H = .75-.35*t
        for s in (0,1): f = np.linspace(0,1,40 if B.fine else 14); ph = f*H/.13*TAU+s*PI; B.tube(q+n*(.06+.03*np.sin(f*2))[:,None]+A3([1.,0,0])*(.022*np.sin(ph)-q[0]*.35*f)[:,None]+A3([0,0,1.])*(.022*np.cos(ph))[:,None]-UP*(H*f)[:,None],n,np.interp(f,[0,.9,1],[.032,.028,.010]),M if s else S,root=q,sides=6,ends=(.05,.1),step=.02,mirror=m,gloss=.45)
        for k in (.45,.92): B.bead(q+n*.10+A3([-q[0]*.35*k,-H*k,.0]),n,.040,A if k<.6 else L,tall=.9,root=q,mirror=m,gloss=.9)
    strands(B,6,1.,.03,put,1); 
    def short(q,n,t,i,j,m): B.plate(q+n*.01,n,-UP+A3([.1,0,.2]),.22,.05,S if i%2 else M,lift=.3,curl=.2,keel=.4,edge=D,mirror=m,gloss=.4)
    strands(B,13,1.,.03,short,2)
@piece('zeus')
def shortbeard(B):
    for i,x in enumerate(B.spread(lambda q: (q[:,1]<-.50+.55*ss(.28,.52,abs(q[:,0])))&(q[:,1]>-1.02)&(q[:,2]>-.15)&~((abs(q[:,0])<.27)&(q[:,1]>-.76)),.055)):
        if x[0]>-.01: q,n,_ = B.near(x); s = 1 if i%2 else -1; t = unit(np.cross(UP+A3([.01,0,0]),n)); B.tube(A3([q,q+n*.035-UP*.03+t*.02*s,q+n*.05-UP*.075-t*.01*s,q+n*.03-UP*.095-t*.04*s]),n,[.022,.024,.018,.010],(M,S,M,D)[i%4],root=q,sides=5,ends=(.1,.2),mirror=x[0]>.02,gloss=.5)
    strands(B,2,0,0,lambda *a: None,0)
@piece('zeus')
def falsebeard(B): q,n = B.face(0,-.93); f = np.linspace(0,1,30); B.tube(np.stack([q+A3([0,-.72*x,.03+.16*x**3]) for x in f]),FRONT,np.interp(f,[0,.8,1],[.052,.085,.06]),M,root=q,ribs=.05,col2=S,sides=10,flat=.9,sink=.5,ends=(.01,.10),mirror=False,gloss=.8); B.tube(A3([B.face(.05,-.90)[0],B.round(.9,-.62)[0],B.round(1.35,-.15)[0]]),FRONT,.012,M,gloss=.9)
@piece('zeus')
def thinbeard(B):      # three long locks and a hanging moustache
    for x,y,H,w in ((.0,-.92,1.15,.045),(.07,-.90,.95,.030)): q,n = B.face(x,y); f = np.linspace(0,1,12); B.tube(np.stack([q+n*.02+A3([x*.6*u+.03*np.sin(u*7+x*20)*u,-H*u,.10*np.sin(u*2.4)]) for u in f]),FRONT,np.interp(f,[0,.3,1],[w*.8,w,.004]),M if x else L,root=q,sides=8,sway=[0,.1,.3,.6],mirror=x>0,ribs=.0,gloss=.6)
    q,n = B.face(.045,-.42); f = np.linspace(0,1,14); B.tube(np.stack([q+n*.03+A3([.34*np.sin(min(u*2.2,1.5)),-.95*u**1.5,-.05*u+.06*np.sin(u*3)]) for u in f]),FRONT,np.interp(f,[0,.2,1],[.022,.032,.004]),L,root=q,sides=7,sway=[0,.1,.4,.7],gloss=.6); q,n = B.face(.17,.17); B.tube(np.stack([q+n*.02+A3([.40*u,.03*np.sin(u*3)-.35*u*u,-.06*u]) for u in f]),FRONT,np.interp(f,[0,.3,1],[.016,.024,.003]),L,root=q,sides=6,gloss=.6)
@piece('zeus')
def leafbeard(B):
    for i,x in enumerate(sorted(B.spread(lambda q: (q[:,1]<-.46+.60*ss(.26,.52,abs(q[:,0])))&(q[:,1]>-1.08)&(q[:,2]>-.15)&~((abs(q[:,0])<.27)&(q[:,1]>-.76)),.075),key=lambda x: x[1])):
        if x[0]>-.01: q,n,_ = B.near(x); B.plate(q,n,A3([.5*x[0]+(i%3-1)*.2,-1.,.25]),.26+.16*(x[1]<-.8),.065,(M,S,M,A)[i%4],lift=.40,curl=.3,edge=L,keel=.4,mirror=x[0]>.02,gloss=.6,nu=8)
    strands(B,2,0,0,lambda *a: None,0)
@piece('zeus')
def firebeard(B):
    for i,x in enumerate(B.spread(lambda q: (q[:,1]<-.50+.55*ss(.28,.52,abs(q[:,0])))&(q[:,1]>-1.02)&(q[:,2]>-.05)&~((abs(q[:,0])<.27)&(q[:,1]>-.76)),.10)):
        if x[0]>-.01: q,n,_ = B.near(x); H = .30+.40*(1-min(abs(x[0])*1.6,1)); f = np.linspace(0,1,9); B.tube(np.stack([q+n*(.02+.14*u)+A3([.05*np.sin(u*8+i)*u,-H*u,.0]) for u in f]),n,np.interp(f,[0,.3,1],[.045,.055,.003]),np.stack([M*(1-u)+A*u for u in f]),root=q,sides=6,mirror=x[0]>.02,glow=.6,sway=[0,.2,.5],gloss=.4)
# --- what lies on the shoulders ---
def rings_(B,at,L0): [ring(B,at,d,r,c,ribs=k.get('ribs',.04) if (k:={}) is not None else 0,col2=c2,gloss=.85,sides=8) for d,r,c,c2 in L0]
@piece()
def broadcollar(B):
    dr = lambda c,r,Ln: lambda q,n,o,k,a: B.bead(q+n*.012,n,r,c[k%len(c)],long=Ln,tall=.75,along=o,gloss=.85,glow=.06)
    at = collar(B,[(.085,.048,dr((M,),.021,1.)),(.155,.054,dr((S,A),.024,1.8)),(.235,.048,dr((M,L),.021,1.)),(.315,.060,dr((A,M,S),.026,1.8)),(.40,.050,dr((M,),.022,1.)),(.50,.085,lambda q,n,o,k,a: (B.plate(q,n,o,.20,.044,(S,A,M)[k%3],lift=.12,curl=.25,edge=M,gloss=.75,nu=8),B.bead(q+n*.02,n,.022,L,gloss=.9)))]); rings_(B,at,[(.03,.028,M,S),(.12,.012,M,None),(.195,.012,M,None),(.275,.012,M,None),(.36,.012,M,None),(.445,.016,M,None)])
@piece()
def torc(B): at = collar(B,[(.46,.20,lambda q,n,o,k,a: (B.bead(q+n*.02,n,.040,A if k%2 else L,long=1.4,along=o,gloss=.95,glow=.3),))]); R = [at(a,.10) for a in np.linspace(.17,PI,120)]; Q = A3([x[0]+x[1]*.045 for x in R]); Q[-1,0] = 0; N = A3([x[1] for x in R]); T = unit(np.gradient(Q,axis=0)); X = np.cross(T,N); g = np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; [B.tube(Q+X*(np.sin(g*TAU/.24+j*TAU/3)*.034)[:,None]+N*(np.cos(g*TAU/.24+j*TAU/3)*.034)[:,None],N,.040,(M,S,M)[j],root=A3([x[0] for x in R]),sides=7,gloss=.95,ends=(.001,.001),step=.018) for j in range(3)]; q,n,o = at(.15,.10); ball(B,q+n*.05,[.085,.085,.085],M,q,mirror=True,rigid=False,nu=16,nv=11); ball(B,q+n*.13,.032,A,q,mirror=True,rigid=False,glow=.7); rings_(B,at,[(.34,.030,M,S),(-.05,.020,S,None)])
@piece()
def beadrows(B): at = collar(B,[(.50,.11,lambda q,n,o,k,a: [B.bead(q+n*.02+o*.06*j,n,.026-.004*j,(M,L,A)[(j+k)%3],along=o,long=1.3,gloss=.9) for j in range(4)])]); rings_(B,at,[(-.12,.028,M,L),(-.055,.030,A,None),(.01,.034,L,M),(.08,.036,M,S),(.155,.038,S,None),(.235,.038,L,A),(.31,.036,M,None),(.385,.036,A,L),(.45,.026,M,S)])
@piece()
def neckrings(B): at = collar(B,[(.40,.13,lambda q,n,o,k,a: (B.plate(q,n,o,.24,.055,M if k%2 else S,lift=.1,curl=.15,edge=L,nu=9,gloss=.9),B.bead(q+n*.03,n,.026,A,gloss=1.,glow=.3)))]); rings_(B,at,[(-.15+.052*k,.032,M if k%3 else S,None) for k in range(8)]+[(.30,.045,M,A)])
@piece()
def feathercape(B): at = collar(B,[(d,g,(lambda Ln,w,cs: lambda q,n,o,k,a: B.plate(q-o*.02,n,o,Ln,w,cs[k%len(cs)],lift=.14,curl=.22,edge=L,keel=.25,gloss=.45,nu=10))(Ln,w,cs)) for d,g,Ln,w,cs in ((.66,.115,.34,.070,(M,S)),(.50,.11,.32,.068,(A,M)),(.34,.10,.30,.062,(S,M)),(.18,.085,.26,.054,(M,L)),(.05,.07,.20,.045,(A,)))]); rings_(B,at,[(-.02,.032,M,A),(-.085,.018,S,None)])
@piece()
def scales(B): at = collar(B,[(d,.118,(lambda j: lambda q,n,o,k,a: (B.plate(q-o*.02+n*.005,n,o,.215,.072,(M,S,M,D)[j%4],lift=.13,curl=.12,edge=L,keel=.35,gloss=.9,nu=8),B.bead(q+o*.05+n*.035,n,.015,A,gloss=1.)))(j)) for j,d in enumerate((.64,.52,.40,.28,.16,.05))]); rings_(B,at,[(-.04,.040,M,S),(-.11,.022,S,None)])
@piece()
def petals(B): pet = lambda c,Ln,w,lift: lambda q,n,o,k,a: (B.plate(q-o*.02,n,o,Ln,w,c if k%2 else L,lift=lift,curl=.35,edge=A,keel=.3,gloss=.6,nu=11),B.bead(q+n*.02,n,.017,A,gloss=.95,glow=.4)); at = collar(B,[(.52,.150,pet(M,.38,.084,.16)),(.34,.135,pet(S,.32,.076,.26)),(.17,.115,pet(M,.26,.064,.38))]); rings_(B,at,[(-.05,.026,S,M),(.04,.032,M,None)])
@piece()
def teeth(B): at = collar(B,[(.22,.085,lambda q,n,o,k,a: B.tube(np.stack([q+n*.02,q+o*.12+n*.05,q+o*(.26+.05*(k%2))+n*.02]),n,[.034,.026,.003],np.stack([L,L,S]),root=q,sides=7,gloss=.8,ends=(.02,.1))),(.46,.14,lambda q,n,o,k,a: (B.bead(q+n*.02,n,.036,A,long=1.2,along=o,gloss=.9),B.tube(np.stack([q+o*.04,q+o*.2+n*.04,q+o*.34]),n,[.040,.028,.003],np.stack([L,L,M]),root=q,sides=7,gloss=.8)))]); rings_(B,at,[(-.04,.026,M,D),(.04,.032,D,M),(.13,.030,M,A),(.38,.032,S,M)])
@piece()
def furs(B): at = collar(B,[(d,.085,(lambda j: lambda q,n,o,k,a: B.plate(q-o*.02,n,o+np.cross(n,o)*((k*13%7)/7-.5)*.7,.28+.07*((k*5)%3),.048,(M,M,S,L)[(k+j)%4],lift=.28,curl=.22,edge=D if k%2 else L,keel=.4,gloss=.25,nu=7))(j)) for j,d in enumerate((.60,.45,.30,.15,.02))]); rings_(B,at,[(-.10,.030,A,M)]); R = [at(a,.20) for a in (.0,)]; q,n,o = R[0]; B.bead(q*[0,1,1]+n*.07,n,.080,A,gloss=.95,glow=.2,mirror=False); rings_(B,at,[(.20,.016,A,None)])
@piece()
def clouds(B):
    def cl(size,c,c2,hand):
        def put(q,n,o,k,a):
            if B.lv==2: B.bead(q,n,size*.95,c,tall=.55,gloss=.35); return
            side = np.cross(n,o); m = 30 if B.fine else 12; th = np.linspace(0,1.9*TAU,m); rr = size*(1-.93*(th/th[-1])**.9); hd = hand*(1 if k%2 else -1); R = [B.near(q+(o*np.cos(t)*w+side*np.sin(t)*hd*w)) for t,w in zip(th,rr)]; Q = A3([x[0] for x in R]); N = A3([x[1] for x in R]); f = np.linspace(0,1,m); B.tube(Q+N*(.018+size*.42*f[:,None]),N,size*(.30-.14*f),c if k%3 else c2,root=Q,ends=(.12,.08),step=.026,flat=1.,sink=.2,gloss=.4,sides=6); B.bead(Q[-1]+N[-1]*size*.46,N[-1],size*.16,A,gloss=.9,glow=.5)
        return put
    at = collar(B,[(.60,.215,cl(.125,M,L,1)),(.41,.185,cl(.105,S,M,-1)),(.25,.155,cl(.085,M,L,1)),(.12,.125,cl(.064,L,S,-1))]); rings_(B,at,[(.03,.028,S,M),(-.04,.018,A,None)])
@piece()
def vines(B): at = collar(B,[(d,.13,(lambda j: lambda q,n,o,k,a: (B.plate(q,n,o+np.cross(n,o)*(.8 if k%2 else -.8),.24,.066,(M,S,M)[(k+j)%3],lift=.32,curl=.3,edge=L,keel=.4,gloss=.6,nu=9),B.bead(q+n*.03,n,.024,A,gloss=.9) if k%4==0 else None))(j)) for j,d in enumerate((.58,.44,.30,.16,.04))]); R = [at(a,.20+.16*np.sin(a*7)) for a in np.linspace(0,PI,200)]; Q = A3([x[0]+x[1]*.03 for x in R]); Q[0,0] = Q[-1,0] = 0; B.tube(Q,A3([x[1] for x in R]),.024,D,root=A3([x[0] for x in R]),ribs=.04,sides=6,gloss=.4); rings_(B,at,[(-.06,.026,S,D)])
@piece()
def jadeplates(B):
    def pl(q,n,o,k,a): s = np.cross(n,o); w,h,t = .070,.090,.03; V = [q+s*x*w+o*(y*h)+n*(.02+z*t) for x in (-1,1) for y in (-1,1) for z in (0,1)]+[q+n*(.04+t)]; B.add(V,[[0,1,3],[0,3,2],[4,7,5],[4,6,7],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[1,5,8],[5,7,8],[7,3,8],[3,1,8]],q,(M,S,M,A)[k%4],gloss=.95,glow=.04)
    at = collar(B,[(.60,.165,pl),(.39,.160,pl),(.18,.150,pl),(.71,.09,lambda q,n,o,k,a: B.bead(q+n*.02,n,.034,L if k%2 else A,along=o,long=1.6,gloss=.9))]); rings_(B,at,[(.0,.034,M,A),(.285,.018,A,None),(.495,.018,A,None),(-.07,.02,S,None)])
@piece()
def skullchain(B): at = collar(B,[(.42,.30,lambda q,n,o,k,a: skullon(B,q+n*.05,unit(n*[1,.5,1]+FRONT*.15*np.cos(a)),.105,q,True)),(.17,.075,lambda q,n,o,k,a: B.bead(q+n*.02,n,.034,L if k%3 else A,gloss=.8))]); rings_(B,at,[(.05,.028,D,M),(.28,.024,M,D),(-.04,.022,A,None)])
@piece()
def snakecollar(B): at = collar(B,[(.56,.12,lambda q,n,o,k,a: B.plate(q,n,o,.22,.066,S if k%2 else M,lift=.12,curl=.2,edge=L,nu=8,gloss=.7))]); f = np.linspace(0,1,90); Q = []; R = []; \
    [(lambda s: (Q.append(s[0]+s[1]*.07),R.append(s[0])))(tuple(x*([np.sign(np.sin(TAU*1.5*u-.6)) if abs(np.sin(TAU*1.5*u-.6))>1e-6 else 1.,1,1] if i<2 else 1) for i,x in enumerate(at(min(abs(((1.5*u*2-.19)%2+2)%2-(2 if ((1.5*u*2-.19)%2+2)%2>1 else 0))*PI,PI),.36-.40*u)))) for u in f]; Q = A3(Q); \
    [Q.__setitem__(slice(1,-1),.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])) for _ in range(6)]; T = unit(np.gradient(Q,axis=0)); r = np.interp(f,[0,.15,.8,1],[.015,.075,.085,.055]); N = unit(Q-A3([0,-1.3,-.2])); B.tube(Q,N,r,M,root=A3(R),ribs=.075,col2=S,sides=9,flat=1.,sink=.5,mirror=False,gloss=.85,ends=(.05,.02),step=.025); d = T[-1]; p0 = Q[-1]; snake(B,[p0-d*.02,p0+d*.06+N[-1]*.08,p0+d*.12+N[-1]*.16+UP*.03],.058,A3(R[-1]),M,S,mirror=False,rigid=False,n=10); rings_(B,at,[(-.08,.022,A,None)])
@piece()
def flameplates(B): fl = lambda Ln,lift: lambda q,n,o,k,a: B.tube(np.stack([q,q+o*Ln*.4+n*lift*.5+np.cross(n,o)*.03,q+o*Ln*.75+n*lift-np.cross(n,o)*.03,q+o*Ln+n*lift*1.3]),n,[.055,.060,.035,.003],np.stack([S,M,A,L]),root=q,sides=7,flat=.6,glow=.5,gloss=.4,sway=[0,.2,.5]); at = collar(B,[(.56,.125,fl(.34,.06)),(.40,.12,fl(.32,.09)),(.24,.11,fl(.28,.12)),(.09,.10,fl(.22,.13))]); rings_(B,at,[(.02,.034,M,D),(-.05,.02,S,None)])
@piece()
def icecollar(B): R = np.random.default_rng(4); cr = lambda Ln: lambda q,n,o,k,a: (lambda d,h,r: rod(B,[q-n*.02,q+d*h*.8,q+d*h],[r*.9,r,.002],(M,A,L)[k%3],q,sides=6,n=8,soft=0,rigid=False,gloss=1.,glow=.2,ends=(.001,.001)))(unit(o+n*(.4+.5*R.random())),Ln*(.6+.7*R.random()),.030+.025*R.random()); at = collar(B,[(.52,.11,cr(.28)),(.36,.10,cr(.26)),(.20,.09,cr(.22)),(.06,.08,cr(.17))]); rings_(B,at,[(-.01,.030,L,M)])
# --- marks on the face ---
@piece()
def browgem(B): q,n = B.face(0,.235); gem(B,q,n,.052,mirror=False,long=1.5,glow=.8); [B.bead(*B.face(0,.335+.052*k),.018-.003*k,M,mirror=False,gloss=.9) for k in range(2)]; [B.bead(*B.face(.075+.07*k,.205+.03*np.sin(k)),.020-.002*k,L if k%2 else M,gloss=.9) for k in range(6)]
@piece()
def thirdeye(B):
    q,n = B.face(0,.24); ball(B,q+n*.0,[.066,.095,.045],L,q,rigid=False,nu=18,nv=12,gloss=1.); ball(B,q+n*.022,[.036,.040,.034],A,q,rigid=False,glow=1.,nu=14,nv=9); ball(B,q+n*.044,[.013,.026,.016],D,q,rigid=False,nu=9,nv=7,gloss=1.); a = np.linspace(0,PI,24); Q = [B.face(.075*np.sin(x),.24+.125*np.cos(x))[0] for x in a]; B.tube(A3(Q)+n*.016,n,.020,M,root=A3(Q),ends=(.001,.001),gloss=.7); [B.tube(A3([B.face(.0+.04*k,.385)[0],B.face(.05+.06*k,.44)[0]]),n,.010,S,ends=(.1,.6)) for k in range(1,3)]
@piece()
def cheeklines(B): [(lambda R: B.tube(R[0],R[1],.0155,(M,S,M)[k],root=R[2],ends=(.3,.4),gloss=.75,ribs=.03))(faceline(B,[(.335,-.19-.075*k),(.45,-.21-.075*k),(.565-.02*k,-.185-.07*k)],.0)) for k in range(3)]; [B.bead(*B.face(0,.30-.055*k),.020-.002*k,(A,L)[k%2],glow=.3*(k%2==0),mirror=False,gloss=.9) for k in range(4)]; (lambda R: B.tube(R[0],R[1],.013,S,root=R[2],ends=(.3,.4)))(faceline(B,[(.06,-.82),(.07,-.90),(.06,-.97)]))
@piece()
def spirals(B): spiral(B,.455,-.235,.092,2.4,.002,.0185,M,hand=1,a0=.4,tail=[(.50,-.07),(.565,.02),(.60,.12)],gem=A,gloss=.8); spiral(B,.395,-.405,.056,1.8,.002,.0145,S,hand=-1,a0=2.2,tail=[(.36,-.50),(.36,-.62),(.30,-.74)],gem=L,gloss=.8); spiral(B,.17,.335,.058,1.8,.002,.0145,M,hand=-1,a0=1.,tail=[(.08,.26),(.035,.16)],gem=A); spiral(B,.085,-.84,.050,1.6,.002,.0125,S,hand=1,a0=1.5)
@piece()
def dots(B): [B.bead(*B.face(.05+.066*k,.222+.018*np.sin(k*.75)-.0022*k*k),.029-.001*k,L if k%2 else M,gloss=.85) for k in range(8)]; [B.bead(*B.face(.30+.065*k,-.20-.02*k*(k-3)*.5-.07*j),.025-.003*j,(M,A,L)[(k+j)%3],gloss=.85) for k in range(5) for j in range(3)]; [B.bead(*B.face(0,-.83-.045*k),.017,M if k%2 else A,mirror=False,gloss=.9) for k in range(3)]
@piece()
def eyepaint(B): ex,ey = B.eye[0],B.eye[1]; [(lambda R: B.tube(R[0],R[1],r,c,root=R[2],ends=(.25,.45),gloss=.9))(faceline(B,p,.001)) for p,r,c in (([(ex+.155,ey-.005),(ex+.23,ey-.005),(ex+.33,ey+.012)],.013,D),([(ex-.16,ey+.165),(ex-.03,ey+.20),(ex+.14,ey+.185),(ex+.31,ey+.10)],.016,S),([(ex-.02,ey-.165),(ex+.03,ey-.25),(ex+.13,ey-.315),(ex+.205,ey-.27),(ex+.185,ey-.215),(ex+.14,ey-.235)],.0115,M))]; gem(B,*B.face(0,.24),.034,mirror=False)
@piece()
def lightning(B): [(lambda R: (B.tube(R[0],R[1],r,M,root=R[2],ends=(.1,.5),gloss=.85,glow=.35),B.tube(R[0]+R[1]*r*.8,R[1],r*.4,L,root=R[2],ends=(.1,.5),glow=.9)))(along(B,[B.face(*x)[0] for x in p],.0,smooth=1)) for p,r in (([(.30,-.19),(.37,-.30),(.34,-.36),(.42,-.50),(.39,-.55),(.43,-.68)],.016),([(.03,.14),(.07,.24),(.045,.29),(.11,.42)],.015),([(.58,.02),(.52,-.08),(.565,-.14),(.50,-.26)],.013),([(.20,.28),(.31,.35),(.35,.31),(.50,.36)],.013))]
@piece()
def facescales(B): [B.plate(*[(lambda q,n: (q,n))(*B.near(x)[:2])[i] for i in (0,1)],A3([.8,.1,-.3]),.085,.038,M if B.rng.random()<.6 else S,lift=.18,curl=.12,edge=L,keel=.3,gloss=.9,nu=6) for x in B.spread(lambda q: (q[:,2]>.0)&(q[:,0]>.40)&(q[:,1]>-.50+.0*q[:,0])&(q[:,1]<.30)&~((q[:,0]<.50)&(q[:,1]>-.17)&(q[:,1]<.20)),.048)]; [B.plate(*B.face(.03+.0*k,.18+.055*k),UP,.075,.034,S if k%2 else M,lift=.15,edge=L,gloss=.9,nu=6) for k in range(5)]; gem(B,*B.face(0,.40),.03,mirror=False)
@piece()
def thorns(B): [rod(B,[q,q+(n*.6+A3([.06*k,.7,0]))*.07,q+(n*.8+A3([.05*k,.9,0]))*.14],[.026,.018,.002],[D,S,L],q,rigid=False,n=8) for k,(q,n) in enumerate([B.face(.075+.083*k,.175+.04*np.sin(k*.62)) for k in range(6)])]; [rod(B,[q,q+(n+A3([.3,-.3,-.2]))*(.11-.012*k)],[.026,.002],[D,L],q,rigid=False,n=6) for k,(q,n) in enumerate([B.round(1.02,-.12-.14*k) for k in range(5)])]
@piece()
def bonelines(B): [(lambda R: B.tube(R[0],R[1],r,c,root=R[2],ends=(.3,.4),gloss=.55,flat=.9))(faceline(B,p,.0)) for p,r,c in (([(.33,-.17),(.46,-.145),(.57,-.05),(.60,.10)],.024,L),([(.31,-.26),(.40,-.36),(.44,-.50),(.42,-.66),(.30,-.80)],.018,L),([(.04,.16),(.14,.225),(.28,.245),(.43,.20),(.53,.08)],.022,L),([(.025,.05),(.03,-.12),(.055,-.26)],.013,S))]; [B.bead(*B.face(.50-.028*k,-.60-.045*k),.019,L,long=1.6,gloss=.6) for k in range(5)]
@piece()
def tears_(B): [B.bead(*B.face(.262+.02*np.sin(k*1.3),-.20-.075*k),.026-.003*k,A if k%2 else L,long=1.7,gloss=1.,glow=.35) for k in range(5)]; [B.bead(*B.face(.10+.09*k,.27+.02*k-.012*k*k),.016,M,gloss=.9) for k in range(5)]; gem(B,*B.face(0,.25),.036,L,mirror=False)
@piece()
def nosering(B): q,n = B.face(0,-.335); a = np.linspace(-2.5,2.5,24); rod(B,[q+A3([.075*np.sin(x),-.055+.075*np.cos(x)*-1.+.02,.02]) for x in a],.014,M,q,mirror=False,rigid=False,n=30); q,n = B.face(.0,-.76); B.bead(q,n,.030,A,long=1.3,mirror=False,gloss=1.); [B.bead(*B.face(.34+.07*k,-.25+.02*k),.020,M if k%2 else L,gloss=.9) for k in range(4)]
@piece()
def goggles(B): ex,ey = B.eye[0],B.eye[1]; a = np.linspace(0,TAU,50); Q = [B.face(ex+.185*np.cos(x),ey+.165*np.sin(x)) for x in a]; [B.tube(A3([q[0]+q[1]*h for q in Q]),A3([q[1] for q in Q]),r,c,root=A3([q[0] for q in Q]),ends=(.001,.001),gloss=.85,ribs=.03) for r,c,h in ((.036,M,.02),(.017,S,.055))]; [rod(B,[B.face(.06+.085*k,-.46)[0]+FRONT*.02,B.face(.06+.085*k,-.60)[0]+FRONT*.07,B.face(.06+.085*k,-.60)[0]+FRONT*.04-UP*.14],[.026,.022,.003],L,B.face(.06+.085*k,-.44)[0],rigid=False,n=12) for k in range(3)]; spiral(B,.10,-.40,.0+.045,1.4,.004,.016,S,hand=-1)
@piece()
def stardust(B): R = np.random.default_rng(6); [(lambda q,n,s: [B.tube(A3([q+n*.004,q+n*.006+(unit(np.cross(n,UP))*np.cos(b)+np.cross(n,unit(np.cross(n,UP)))*np.sin(b))*s]),n,[.009,.002],L if k%2 else A,root=q,sides=4,glow=.6,ends=(.01,.8)) for b in np.arange(4)*PI/2])(*B.face(x,y),.030+.02*R.random()) for k,(x,y) in enumerate(((.34,-.22),(.45,-.33),(.52,-.16),(.40,-.47),(.12,.30),(.26,.36),(.42,.30),(.56,.12)))]; gem(B,*B.face(0,.25),.034,L,mirror=False)
# --- ears ---
@piece()
def hoops(B): q,n = B.round(1.55,-.40); c = q+A3([.06,-.20,.0]); rod(B,[c+A3([.02*np.cos(x),.19*np.cos(x),.19*np.sin(x)]) for x in np.linspace(0,TAU,30)],.022,M,q,n=44,ribs=.04,ends=(.001,.001)); [ball(B,c+A3([.0,-.22-.06*k,0]),.030-.004*k,(A,L,M)[k],q,mirror=True,nu=9,nv=7) for k in range(3)]
@piece()
def earspools(B): q,n = B.round(1.48,-.28); n = unit(A3([.8,0,.6])); c = q+n*.07; [ball(B,c+n*z,[r,r,r] if z else [r,r,r],cc,q,mirror=True,nu=16,nv=9) for r,z,cc in ((.085,.0,M),)]; t = unit(np.cross(n,UP)); a = np.linspace(0,TAU,36); B.tube(np.stack([c+n*.03+(t*np.cos(x)+UP*np.sin(x))*.125 for x in a]),n,.034,S,root=q,rigid=True,ribs=.04,col2=M,ends=(.001,.001),gloss=.9); ball(B,c+n*.085,.034,A,q,mirror=True,glow=.5); [ball(B,c+A3([0,-.19-.065*k,.0]),.030,(A,M,L)[k%3],q,mirror=True,nu=8,nv=6) for k in range(5)]
@piece()
def eardrops(B): q,n = B.round(1.52,-.42); [ball(B,q+n*.05+A3([0,-.02-.075*k,0]),[.026,.034,.026] if k<5 else [.055,.09,.055],(M,L,M,A,M,A)[k] if k<6 else M,q,mirror=True,nu=10,nv=7,glow=.3*(k==5)) for k in range(6)]; [ball(B,q+n*.05+A3([.05*np.cos(b),-.55,.05*np.sin(b)]),.016,M,q,mirror=True,nu=6,nv=5) for b in np.arange(5)*TAU/5]
def ear(B,a,y,d,Ln,w,c,e,inner,curl=.1): q,n = B.round(a,y); nn = unit(FRONT+A3([.35,0,0])); d = unit(A3(d)); B.plate(q,nn,d,Ln,w,c,lift=0.,curl=curl,keel=-.55,edge=e,root=q,rigid=True,nu=14,nv=9,gloss=.4,tip=.93); B.plate(q+nn*.018+d*Ln*.06,nn,d,Ln*.82,w*.62,inner,lift=0.,curl=curl,keel=-.5,root=q,rigid=True,nu=10,nv=5,gloss=.4); B.lv<2 and [B.plate(q+nn*.02+d*Ln*(.05+.05*k)+np.cross(d,nn)*w*(.1*(k%3-1)),nn,d+np.cross(d,nn)*(.3*(k%3-1)),Ln*.28,.014,L,lift=.15,root=q,rigid=True,nu=5,gloss=.3) for k in range(6)]
@piece()
def jackalears(B): ear(B,.75,.60,[.28,1.,-.10],.80,.145,D,M,S)
@piece()
def catears(B): ear(B,.80,.58,[.42,1.,-.10],.42,.165,M,D,S); [(lambda q,n: [rod(B,[q,q+n*.10+A3([.20,.02-.05*k,.0]),q+n*.06+A3([.50,.08-.11*k,-.05])],[.007,.002],L,q,rigid=False,n=14,sides=4) for k in range(3)])(*B.face(.20,-.42))]
@piece()
def roundears(B): q,n = B.round(.95,.62); [ball(B,q+A3([.04,.08,z]),[r,r,.06],c,q,mirror=True,nu=16,nv=11,gloss=.3) for r,z,c in ((.18,0,M),(.11,.045,S))]
@piece()
def longears(B): ear(B,.45,.75,[.16,1.,-.14],1.05,.125,M,L,S,.18)
@piece()
def cowears(B): ear(B,1.35,.16,[1.,.16,-.10],.50,.125,M,D,S,.2)
@piece()
def elephantears(B): q,n = B.round(1.45,.02); [B.plate(q+A3([0,.05,-.02]),FRONT,A3([np.cos(b),np.sin(b),-.25]),.95-.12*abs(k-3),.20,M if k%2 else S,lift=0.,curl=.14,edge=L if k%2 else A,keel=.1,root=q,rigid=True,nu=13,nv=7,gloss=.35) for k,b in enumerate(np.linspace(.75,-1.15,7))]
@piece()
def trunk(B):
    q,n = B.face(0,-.20); f = np.linspace(0,1,60); Q = np.stack([q*[0,1,1]+A3([.0+.28*np.sin(max(u-.45,0)*3.4),.06-1.25*u+.55*max(u-.72,0)**1.2,-.03+.34*np.sin(u*2.5)]) for u in f]); B.tube(Q,FRONT,np.interp(f,[0,.12,.7,1],[.10,.135,.085,.055]),np.stack([M*(1-.5*u)+S*.5*u for u in f]),root=q,ribs=.042,sides=14,flat=1.,sink=.5,mirror=False,gloss=.35,ends=(.01,.04),step=.016); ball(B,Q[-1],[.05,.05,.05],D,q,rigid=False); rod(B,[B.face(.20,-.52)[0],B.face(.22,-.60)[0]+A3([.06,-.06,.16]),B.face(.22,-.60)[0]+A3([.16,-.02,.38])],[.052,.045,.006],[M,L,L],B.face(.20,-.52)[0],rigid=False,sides=10,ribs=.0); [B.tube(Q[4+k*7:9+k*7]+FRONT*.11,FRONT,.016,A if k%2 else L,root=q,mirror=False,gloss=.9) for k in range(4)]
def beak(B,pts,r,w,c,low=True):
    q = B.face(0,-.12)[0]*[0,1,1]; P0 = [q+A3(p) for p in pts]; rod(B,P0,r,[c[0],c[0],c[1]],q,sides=14,n=44 if B.fine else 16,mirror=False,rigid=False,gloss=.85,flat=w,ribs=.0); [ball(B,A3(P0[1])+A3([.052,.03,.03]),[.012,.024,.03],D,q,mirror=True,rigid=False,nu=7,nv=5)]; [B.plate(*[x+(0 if i else 0) for i,x in enumerate(B.face(.06+.045*k,.10-.05*k))],A3([.8,.4,0]),.13,.034,M if k%2 else S,lift=.2,edge=L,nu=7,gloss=.5) for k in range(5)]
@piece()
def hookbeak(B): beak(B,[(0,.30,-.10),(0,.16,.05),(0,-.0,.20),(0,-.19,.29),(0,-.40,.22)],[.10,.165,.165,.095,.006],1.,(A,D))
@piece()
def ibisbeak(B): beak(B,[(0,.28,-.10),(0,.12,.06),(0,-.03,.32),(0,-.26,.58),(0,-.56,.70),(0,-.76,.64)],[.09,.15,.085,.055,.042,.008],1.,(D,D))
@piece()
def duckbill(B): beak(B,[(0,.28,-.10),(0,.10,.05),(0,-.12,.22),(0,-.20,.46)],[.09,.15,.21,.12],.45,(A,A))
@piece()
def longnose(B): q = B.face(0,-.20)[0]*[0,1,1]; rod(B,[q+A3([0,.20,-.10]),q+A3([0,.05,.03]),q+A3([0,-.06,.26]),q+A3([0,-.02,.54])],[.07,.125,.085,.045],[M,M,A],q,sides=14,n=44,mirror=False,rigid=False,gloss=.5,ribs=.0); [(lambda R: B.tube(R[0],R[1],.030,L,root=R[2],ends=(.2,.5),gloss=.4))(faceline(B,[(.06,.19),(.22,.27),(.42,.30),(.56,.36)],.015))]
@piece()
def tusks(B): q = B.face(.20,-.62)[0]; rod(B,[q,q+A3([.05,.03,.11]),q+A3([.09,.18,.16]),q+A3([.07,.34,.14])],[.044,.04,.028,.003],[S,L,L],q,rigid=False,sides=9,n=26); [B.bead(*B.face(.12+.07*k,-.40-.02*k),.020,M,gloss=.8) for k in range(3)]
@piece()
def barbels(B): q,n = B.face(.17,-.40); f = np.linspace(0,1,20); [B.tube(np.stack([p+nn*.02+A3([.55*u*s,-.12*np.sin(u*5+k)-.45*u*u*k,.16*np.sin(u*3)]) for u in f]),FRONT,np.interp(f,[0,.2,1],[.026,.024,.003]),(A,M)[k],root=p,sides=7,ribs=.03,sway=[0,.2,.5,.8],gloss=.7) for k,(p,nn,s) in enumerate(((q,n,1.),(*B.face(.12,-.78),.25)))]; [rod(B,[a,a+b*.10+UP*.16,a+b*.04+UP*.36],[.04,.03,.003],[S,L],a,n=18,ribs=.03) for a,b in (B.face(.26,.42),)]
@piece()
def foureyes(B): [ (ball(B,q,[.088,.048,.05],L,q,rigid=False,mirror=True,nu=16,nv=11,gloss=1.),ball(B,q+n*.026,[.034,.034,.034],A,q,rigid=False,mirror=True,glow=1.),ball(B,q+n*.050,[.014,.016,.014],D,q,rigid=False,mirror=True,nu=8,nv=6)) for q,n in (B.face(.24,.285),)]; a = np.linspace(0,TAU,30); R = [B.face(.24+.115*np.cos(x),.285+.068*np.sin(x)) for x in a]; B.tube(A3([x[0]+x[1]*.012 for x in R]),A3([x[1] for x in R]),.018,M,root=A3([x[0] for x in R]),ends=(.001,.001))
@piece()
def eyepatch(B): ex,ey = B.eye[0],B.eye[1]; a = np.linspace(0,TAU,40); [B.tube(A3([x[0]+x[1]*h for x in R]),A3([x[1] for x in R]),r,c,root=A3([x[0] for x in R]),ends=(.001,.001),mirror=False,gloss=.8) for rr,h,r,c in ((.165,.02,.026,M),(.11,.05,.024,S),(.06,.075,.022,M)) for R in ([B.face(ex+rr*np.cos(x),ey+rr*.9*np.sin(x)) for x in a],)]; V = []; q,n = B.face(ex,ey); ball(B,q+A3([0,0,.015]),[.165,.15,.065],D,q,rigid=False,nu=22,nv=12); ball(B,q+A3([0,0,.085]),.030,A,q,rigid=False,glow=.9); [B.tube(*(lambda R: (R[0]+R[1]*.015,R[1]))(along(B,[B.face(*x)[0] for x in p],.0)),.016,D,mirror=False) for p in ([(ex+.13,ey+.10),(.50,.27),(.40,.44)],[(ex-.12,ey+.10),(.04,.28),(-.14,.42)])]

# ---- Whole animal heads, sculpted from scratch (owner, 2026-12-14: "from scratch": a new sculpted head worn over the god's own, which shrinks away inside it; skill animal-head)
_NB = [0]
def blobs(B,parts,res,stiff=2.):      # a smooth sculpture from soft solids (Blender metaballs): parts = [(centre, half sizes)] in head units (y up, z toward you); out: points and triangles
    import bpy, bmesh
    _NB[0] += 1; nm = 'blob'+'abcdefghijklmnopqrstuvwxyz'[_NB[0]%26]+'q'*(_NB[0]//26)      # each its own family: metaballs of one name melt into one
    mb = bpy.data.metaballs.new(nm); mb.resolution = res; mb.threshold = .6; o = bpy.data.objects.new(nm,mb); bpy.context.scene.collection.objects.link(o)
    for c,h in parts:
        h = A3(h); r = h.max()/.571; e = mb.elements.new(type='ELLIPSOID'); e.co = (c[0],-c[2],c[1]); e.radius = r; e.stiffness = stiff; e.size_x,e.size_y,e.size_z = h[0]/(.571*r),h[2]/(.571*r),h[1]/(.571*r)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces)
    for _ in range(2): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.verts.index_update(); V = A3([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); bpy.data.objects.remove(o); bpy.data.metaballs.remove(mb); bpy.data.meshes.remove(me)
    assert len(V), 'empty sculpture'
    return np.c_[V[:,0],V[:,2],-V[:,1]], T[:,::-1]      # Blender has z up
import math
CEN = A3([0,.05,-.10])
def headroots(B,V,jaw=False):      # what each point hangs on: the skin under it, seen from the middle of the head; the lower jaw on the chin, so it opens with the mouth
    if jaw: q = B.face(0,-.80)[0]; return np.tile(q,(len(V),1))
    return A3([B.near(CEN+(v-CEN)*.55)[0] for v in V])
# ---- Anubis, to the owner's pictures (skill animal-head, references/anubis/SPEC.md). Placed on her head where the jackal warp carries them (beasts.py, where.py)
@piece()
def anubisears(B):      # very tall, pointed, upright, wide at the base, straight sides to the tip, cupped and open to the front, a little outward
    q,_,_ = B.near(A3([.424,.697,-.095])); fwd = unit(A3([.30,.05,1.])); up = unit(A3([.18,1.,-.06])); up = unit(up-fwd*(fwd@up)); side = np.cross(up,fwd)
    nu,nv = (18,11) if B.fine else (6,4)
    for shell,(Ln,W,cup,off,col,gl) in enumerate(((1.1,.40,.16,0.,D,.55),(.95,.29,.12,.022,D*.6+M*.25+L*.15,.3))):      # outer ear; inside, warm
        V = []
        for a in range(nu):
            f = a/(nu-1); w = W*(1-f)**.95*min(1.,.55+f*5)      # straight sides to a sharp point, the base rounded into the skull
            for b in range(nv):
                v = b/(nv-1)*2-1; V.append(q+up*(f*Ln+off*2)+side*v*w-fwd*(cup*(1-v*v)*(1-f*.7)-off)+fwd*.05*f*f)      # the middle of the ear hollowed back: an open cup
        T = []
        for a in range(nu-1):
            for b in range(nv-1): k = a*nv+b; T += [[k,k+nv,k+1],[k+1,k+nv,k+nv+1]]
        V = A3(V); T = A3(T)
        if np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]).sum(0)@fwd < 0: T = T[:,::-1]
        col9 = A3([col*(1-.5*abs(b/(nv-1)*2-1)**4)+M*.5*abs(b/(nv-1)*2-1)**4 if shell==0 else col for a in range(nu) for b in range(nv)])      # a gold rim on the outer ear
        B.add(V,T,q,col9,gloss=gl,rigid=True)
        B.add(V-fwd*.012,T[:,::-1],q,col9*.6,gloss=gl,rigid=True)      # its back
@piece()
def stripednemes(B):      # the nemes of the pictures: horizontal gold and dark bands over the crown behind the brow, falling beside the face to the shoulders, flaring out
    R = 46 if B.fine else 16; C = 22 if B.fine else 8; V = []; RT = []; COL = []
    ys = np.linspace(.80,-1.30,R+1)
    for i,y in enumerate(ys):
        a0 = 1.05 if y < .50 else 1.05-.75*ss(.50,.80,y); h = .05+.22*ss(.25,-1.0,y)      # front edge behind the eye; the crown covered behind the brow; flares out going down
        for j in range(C+1):
            a = a0+(PI-a0)*j/C
            q,n = B.round(a,y) if y > -.95 else B.round(a,-.95)
            if y <= -.95: q = q+A3([0,y+.95,0])+A3([np.sin(a),0,np.cos(a)])*(-y-.95)*.55      # below the jaw: hangs down onto the chest and shoulders
            V.append(q+n*h); RT.append(q if y > -.95 else B.round(a,-.95)[0])
            band = int((ys[0]-y)/.075)%4; COL.append((M,D,M,S)[band] if y < .55 else (M if band%2 else D))
    V = A3(V); T = []
    for i in range(R):
        for j in range(C): k = i*(C+1)+j; T += [[k,k+C+1,k+1],[k+1,k+C+1,k+C+2]]
    B.add(V,T,A3(RT),A3(COL),gloss=.8,ribs=.03)
@piece()
def browjewel(B):      # a gold jewel set in the middle of the forehead, a teal stone in it
    q,n,_ = B.near(A3([0,.479,.623])); up = unit(A3([0,1.,-.35]))
    B.bead(q+n*.01,n,.055,M,root=q,tall=.55,long=1.8,along=up,gloss=.95,rigid=True,mirror=False)
    B.bead(q+n*.035+up*.01,n,.033,S,root=q,tall=.5,long=1.6,along=up,gloss=1.,rigid=True,mirror=False)
@piece()
def kohl(B):      # a gold line from the outer corner of each eye sweeping back toward the ear
    pts = [B.near(A3(p))[0] for p in ([.43,-.005,.47],[.47,.006,.449],[.539,.14,.261],[.576,.229,.131])]
    rod(B,[pts[0]+(pts[0]-pts[1])*0]+[p+B.near(p)[1]*.012 for p in pts],[.026,.014],M,pts[1],sides=6,n=24,rigid=False,gloss=.95)
@piece()
def jacknose(B):      # the jackal's big black nose leather on the tip of the snout, wider than tall, with two nostrils (owner's 3D render)
    q,n,_ = B.near(A3([0,-.20,.905])); D9 = (.02,.02,.025)
    ball(B,q+n*.01,[.13,.085,.075],D9,q,gloss=.95,rigid=True)
    for sx in (-1,1): ball(B,q+n*.06+A3([sx*.05,-.035,0]),[.03,.018,.02],(0,0,0),q,gloss=.2,rigid=True)
# ---- Anubis's kit, taken whole from the model built to the owner's pictures (anubis_head.py), in the jackal's own place:
# each point hangs on the skin point nearest it on the finished jackal head (beasts.py faces b_jackal), shifted back to where that skin point starts.
def _beastskin(name):
    J9 = json.load(open(HERE+'/faces.json')); FB = gzip.decompress(open(HERE+'/faces.bin','rb').read()); N9 = J9['points']; k = J9['names'].index(name)
    d = np.frombuffer(FB, np.int16, N9*4, k*N9*8).reshape(4, N9)[:3].T*(6/32767); return d
@piece()
def anubiskit(B):
    import bpy
    from mathutils.kdtree import KDTree
    g = {'__name__': 'anubis_head', '__file__': HERE+'/anubis_head.py'}; exec(open(HERE+'/anubis_head.py').read(), g)
    P = B.P; Jp = P+_beastskin('b_jackal'); keep = np.where(np.isin(stat[:,0],(0,1)))[0]; kd = KDTree(len(keep))
    for j,i in enumerate(keep): kd.insert(Jp[i].tolist(), j)
    kd.balance()
    objs = [g['ear'](1), g['ear'](-1)]+[o for o in g['face']() if o.name.split('.')[0] in ('kohl','kohlb','jewel','stone')]+g['nemes']()+g['collar']()
    dg = bpy.context.evaluated_depsgraph_get(); slot = lambda c: M if c[0] > .5 else A if c[1] > .3 else S if c[2] > .2 else D
    for o in objs:
        if 'at' in o.keys(): o.location = o['at']; o.rotation_euler = [np.radians(a) for a in o['rot']]
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); W = np.array(o.matrix_world); V = np.array([v.co[:] for v in me.vertices]); V = V@W[:3,:3].T+W[:3,3]
        T = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 3]+[t for p in me.polygons if len(p.vertices) == 4 for t in ([p.vertices[0],p.vertices[1],p.vertices[2]],[p.vertices[0],p.vertices[2],p.vertices[3]])])
        col = slot(o.active_material.diffuse_color[:3] if o.active_material else (0,0,0)); ev.to_mesh_clear()
        idx = np.array([keep[kd.find(v.tolist())[1]] for v in V]); Vh = V-(Jp[idx]-P[idx])
        B.add(Vh,T,P[idx],np.tile(col,(len(V),1)),gloss=.85 if col is not D else .55,mirror=False)
    for o in objs: bpy.data.objects.remove(o)
@piece()
def mane(B):      # a lion's mane: a thick ring of locks round the face, standing out, from the crown down the cheeks to under the chin; the face stays free
    cs = (M,S,M,L,M,D); k = 0; nu = 10 if B.fine else 6
    def lock(q,n,o,Ln,w):
        nonlocal k; k += 1; B.plate(q-n*.03,n,o,Ln*(1+.15*((k*7)%3-1)),w,cs[k%6],lift=.45,curl=.30,edge=D,keel=.35,gloss=.4,nu=nu,root=q)
    for e in np.linspace(.35,1.40,7 if B.fine else 4):      # the crown
        for a in np.linspace(0,2.8,12 if B.fine else 6):
            q,n = B.top(a,e)
            if q[2] > .30 and q[1] < .75: continue      # not over the brow
            lock(q,n,unit(n+A3([0,-.2,-.5])),.62,.17)
    for y in np.linspace(-.95,.30,8 if B.fine else 4):      # the sides, framing the face like a ruff
        for a in (1.05,1.45,1.9,2.4,2.85):
            q,n = B.round(a,y); lock(q,n,unit(n*1.2+A3([0,-.25,-.15])),.66,.18)
    for x in (.0,.18,.34):      # under the chin
        q,n = B.face(x,-.92); lock(q,n,unit(A3([x,-1.,.08])),.42,.16)
@piece()
def jackalhead(B):      # Anubis: a black jackal with gold
    r = {0:.022,1:.04,2:.07}[B.lv]
    up = [((0,.02,-.24),(.40,.40,.56)),      # skull, long and low
          ((0,-.02,.26),(.34,.32,.40)),      # forehead, sloping straight down the muzzle: a wedge
          ((0,-.06,.70),(.25,.24,.38)),((0,-.11,1.06),(.18,.17,.34)),((0,-.14,1.40),(.12,.115,.22)),      # muzzle, narrowing
          ((0,-.13,1.60),(.08,.07,.065)),      # nose
          ((.25,-.14,.36),(.14,.13,.24)),((-.25,-.14,.36),(.14,.13,.24)),      # cheeks
          ((.21,.12,.48),(.12,.06,.11)),((-.21,.12,.48),(.12,.06,.11)),      # brows
          ((0,-.42,-.14),(.38,.38,.48)),((0,-.52,.12),(.26,.26,.28)),((0,-.80,-.10),(.42,.38,.46)),((0,-1.10,-.12),(.48,.22,.48))]      # throat and a thick neck down into the shoulders, over the god's own
    V,T = blobs(B,up,r)
    eye = lambda v: min(np.linalg.norm((v-A3([s9*.25,.02,.60]))*[1,1.6,1]) for s9 in (-1,1))
    col = A3([D if eye(v) > .13 else M for v in V]); col[V[:,2] > 1.58] = D*.0+A3([0,0,0])      # black, the nose black too
    B.add(V,T,headroots(B,V),col,gloss=.75,mirror=False)
    jaw = [((0,-.27,.40),(.23,.16,.34)),((0,-.24,.85),(.14,.09,.40)),((0,-.21,1.25),(.085,.06,.28))]      # the lower jaw, apart, so the mouth can open
    V,T = blobs(B,jaw,r); B.add(V,T,headroots(B,V,True),D,gloss=.6,mirror=False)
    for s9 in (-1,1):      # glowing eyes, almond, set at the side of the muzzle's root
        q = A3([s9*.25,.03,.60]); B.bead(q,unit(A3([s9*.55,.05,1.])),.07,A,root=B.near(q*[1,1,.8])[0],tall=.5,long=1.6,along=unit(A3([s9*.3,.25,1.])),glow=.9,gloss=1.,mirror=False)
    for s9 in (-1,1):      # tall ears
        q = A3([s9*.26,.34,-.20]); B.plate(q,unit(A3([s9*.2,.1,1.])),unit(A3([s9*.25,1.,-.15])),.78,.30,D,lift=.0,curl=.35,tip=1.,keel=.1,edge=M,root=B.near(q*.9)[0],mirror=False,gloss=.7,nu=12 if B.fine else 6,nv=6)
        B.plate(q+A3([0,.05,.03]),unit(A3([s9*.2,.1,1.])),unit(A3([s9*.25,1.,-.15])),.62,.20,M,lift=.0,curl=.35,tip=1.,keel=.0,root=B.near(q*.9)[0],mirror=False,gloss=.9,nu=10 if B.fine else 5,nv=4)      # gold inside
only = sys.argv[sys.argv.index('look')+1].split(',') if 'look' in sys.argv else list(P); only = list(P)[int(only[0].split('-')[0]):int(only[0].split('-')[1])] if only[0][0].isdigit() else only
if 'look' in sys.argv:
    import bpy, math
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; nx = int(os.environ.get('NX','4')); SHOW = A3([rgb('e3a92f'),rgb('1f6fa8'),rgb('d03a2a'),rgb('2a1a2c'),rgb('efe6d4')])
    for k,w in enumerate(only):
        B = Body(ON[w],int('far' in sys.argv)+2*int('few' in sys.argv))
        try: P[w](B)
        except Exception as e: import traceback; t = [x for x in traceback.extract_tb(e.__traceback__) if 'worn' in x.filename][1:]; print('PIECE',w,'ERROR',repr(e)[:140],[(x.lineno,x.name) for x in t][:5]); continue
        R = np.concatenate(B.out); F = np.concatenate(B.F); print('PIECE',w,len(R),'points',len(F),'triangles','nan',np.isnan(R).any(),'box',R[:,:3].min(0).round(2),R[:,:3].max(0).round(2)); c = np.clip(R[:,12:15],0,1); lo = c.min(1); W = np.c_[c-lo[:,None],1-c.max(1),lo]; W /= W.sum(1)[:,None]; col = W@SHOW
        for j,a in enumerate((0,.85)):
            cc,s = math.cos(a),math.sin(a); turn = lambda X: np.c_[cc*X[:,0]+s*X[:,2]+j*2.9+(k%nx)*6.2,-(-s*X[:,0]+cc*X[:,2]),X[:,1]-(k//nx)*4.]
            m = bpy.data.meshes.new(w); m.from_pydata(turn(B.P).tolist(),[],TRI.tolist()); m.shade_smooth(); o = bpy.data.objects.new(w,m); sc.collection.objects.link(o); at0 = m.attributes.new('Col','FLOAT_COLOR','POINT'); at0.data.foreach_set('color',np.tile([.30,.26,.34,1.],len(B.P))); m.color_attributes.active_color = at0
            m = bpy.data.meshes.new(w+'c'); m.from_pydata(turn(R[:,:3]).tolist(),[],F.tolist()); m.shade_smooth(); at1 = m.attributes.new('Col','FLOAT_COLOR','POINT'); at1.data.foreach_set('color',np.c_[col,np.ones(len(R))].ravel()); m.color_attributes.active_color = at1; o = bpy.data.objects.new(w+'c',m); sc.collection.objects.link(o)
    ny = (len(only)+nx-1)//nx; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(nx*6.2,ny*4.); c = bpy.data.objects.new('c',cam); c.location = ((nx-1)*3.1+1.45,-40,.05-(ny-1)*2.); c.rotation_euler = (PI/2,0,0); sc.collection.objects.link(c); sc.camera = c
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'VERTEX'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.show_specular_highlight = True; sh.show_backface_culling = 'cull' in sys.argv; sc.render.resolution_x = nx*460; sc.render.resolution_y = ny*300; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.environ.get('OUT','/tmp/worn.png'); bpy.ops.render.render(write_still=True)
else:
    os.makedirs(HERE+'/worn',exist_ok=True); info = {}; job = sys.argv[-1] if 'part' in sys.argv else '0-999'; a0,a1 = map(int,job.split('-')) if '-' in job else (0,999); only = job.split(',') if '-' not in job else list(P)[a0:a1]
    def fits(B,R):      # where on the skin each point of a stiff piece lies nearest: that is what it goes by on another head
        ids = np.zeros((len(R),4),np.uint16); seen = {}
        for i in range(len(R)):
            stiff = R[i,28]>.5; k = tuple(np.round(R[i,0:3] if stiff else R[i,3:6],3))
            if k not in seen: q,n,f = B.tree.find_nearest(list(k))[:3]; t = TRI[f]; w = np.linalg.lstsq(np.r_[A3(B.P[t]).T,[[1,1,1]]],np.r_[A3(q),1],rcond=None)[0]; w = np.clip(w,0,1); w = np.round(w/w.sum()*255); seen[k] = (*t,int(w[0])+256*int(min(w[1],255-w[0])))
            ids[i] = seen[k]
        return ids
    for w in only:
        out = b''; sizes = []
        for lv in (0,1,2):
            B = Body(ON[w],lv); P[w](B); B.n or B.add([[0,0,0]]*3,[[0,1,2]],B.face(0,.2)[0],M,mirror=False); R = np.concatenate(B.out); F = np.concatenate(B.F).astype(np.uint32); m = len(R); q = lambda X,k,t,top: np.clip(np.round(X/k*top),np.iinfo(t).min+(t in (np.int16,np.int8)),np.iinfo(t).max).astype(t); assert not np.isnan(R).any(),w
            parts = [q(np.c_[R[:,0:3],R[:,16]*4],4,np.int16,32767),q(np.c_[R[:,3:6],R[:,17]/3],4,np.int16,32767),np.c_[R[:,21:24],R[:,28]+2*R[:,27]+4*np.round(R[:,29])].astype(np.uint16),fits(B,R),q(np.c_[R[:,6:9],R[:,20]],1,np.int8,127),q(np.c_[R[:,9:12],R[:,19]],1,np.int8,127),q(np.c_[np.clip(R[:,12:15],0,1),R[:,15]],1,np.uint8,255),q(np.c_[R[:,24:26],R[:,26],R[:,18]],1,np.uint8,255)]
            for a in (*parts,F): out += a.tobytes()
            sizes.append([m,len(F)*3])
        open(HERE+'/worn/'+w+'.bin','wb').write(gzip.compress(out,6)); json.dump(dict(on=ON[w],size=sizes),open(HERE+'/worn/'+w+'.json','w')); print('WORN',w,sizes,flush=True)
    done = json.load(open(HERE+'/worn.json')) if os.path.exists(HERE+'/worn.json') else {}; done.update({w:json.load(open(HERE+'/worn/'+w+'.json')) for w in P if os.path.exists(HERE+'/worn/'+w+'.json')}); json.dump(done,open(HERE+'/worn.json','w')); print('WARDROBE',len(done),'of',len(P),'pieces')

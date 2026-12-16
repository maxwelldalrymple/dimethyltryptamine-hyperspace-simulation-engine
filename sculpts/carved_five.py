# The five, one after another: what each is carved with. Read by carved.py. x is the right side of the face; everything is mirrored.
PI = np.pi; TAU = 2*PI
def crowns(B,pal,y0=.40,y1=.20): pass
def band(B,f,h,r,col,**k): Q,N,rt = loop(B,f,h); Q[0,0] = Q[-1,0] = 0; B.tube(Q,N,r,col,root=rt,ends=(.001,.001),**k); return Q,N,rt
def brow(a,B,y0,y1): t = (.5-.5*np.cos(a))**1.9; return B.round(a,y0+(y1-y0)*t)      # a line round the head: y0 in front, y1 behind
def spiral(B,x,y,R,turns,h0,r,col,hand=1,a0=0.,tail=None,gem=None,**k):      # rolled up on the face, like a fern
    th = np.linspace(0,turns*TAU,int(40*turns)); rr = R*(th/th[-1])**.85+.004; pts = [(x+q*np.cos(a0+hand*t),y+q*np.sin(a0+hand*t)) for q,t in zip(rr,th)]
    if tail: pts += list(tail)
    Q,N,rt = along(B,[B.face(*p)[0] for p in pts],h0,smooth=3,n=max(80,int(70*turns))); B.tube(Q,N,np.linspace(r*.65,r,len(Q)),col,root=rt,ends=(.02,.3),**k)
    if gem is not None: q,n = B.face(x,y); B.bead(q,n,r*1.5,gem,gloss=.95,glow=.5)

def her(B):      # pearl, violet and turquoise: grain of agate over the skull, ferns on the cheeks, a crest of blades
    pearl,violet,turq,rose,gem,dark = map(rgb,('d9cfe0','6f3fb0','2fb5b0','d8709a','5ff0ff','34225a'))
    scalp = lambda q: (q[:,1]>.36+.55*np.clip(.55-q[:,2],0,.3)-1.25*np.clip(.18-q[:,2],0,.9))&(q[:,1]>-.62)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    mids = []
    for a,e,big in ((0,.62,1.),(.62,.55,.9),(0,1.25,1.1),(1.2,.75,1.),(1.25,.32,.7),(1.95,.55,1.1),(2.6,.95,1.),(2.45,.2,1.1),(PI,.45,1.),(3.0,-.25,1.),(2.2,-.35,.9)):
        for sg in ((1,-1) if 0<a<PI else (1,)): q,n = B.top(sg*a,e); mids.append((q,n,big))
    B.agate(scalp,mids,.060,.0235,pearl,arms=1,col2=violet,flat=1.35,sides=6,gloss=.72)
    for q,n,b in mids:
        if q[0]>=-1e-3: B.bead(q,n,.050,gem if b<1.05 else rose,gloss=.95,glow=.45,mirror=q[0]>1e-3)
    neck = lambda q: (q[:,1]<-1.02+.10*q[:,2])&(q[:,1]>-1.78)      # neck and shoulders
    Q,N,rt = band(B,lambda a: brow(a,B,.385,-.30),.012,.030,pearl,ribs=.035,col2=violet,gloss=.8,sides=8); band(B,lambda a: brow(a,B,.335,-.36),.004,.015,turq,gloss=.8)
    for i in range(6,len(Q)-4,9): B.bead(Q[i]+N[i]*.018,N[i],.020,gem if i%2 else rose,gloss=.95,glow=.4,root=None) if 0 else None
    # between the brows: a drop, and lines that flow from it over the brows to the temples
    q,n = B.face(0,.20); B.bead(q,n,.050,gem,long=1.5,gloss=1.,glow=.75,mirror=False)
    for k,(dy,r,c) in enumerate(((0,.020,pearl),(.042,.013,turq),(.078,.011,violet))): Q,N,rt = faceline(B,[(.035+.01*k,.155+dy*.4),(.10,.185+dy),(.24,.235+dy),(.40,.215+dy),(.52,.12+dy*1.2),(.585,.0+dy)],.002); B.tube(Q,N,r,c,root=rt,ends=(.15,.45),gloss=.8)
    spiral(B,.455,-.235,.092,2.4,.002,.0195,pearl,hand=1,a0=.4,tail=[(.50,-.07),(.565,.02),(.60,.12)],gem=gem,gloss=.8); spiral(B,.395,-.395,.058,1.8,.002,.0150,turq,hand=-1,a0=2.2,tail=[(.36,-.50),(.36,-.62),(.30,-.74)],gem=rose,gloss=.8)
    for k in range(3): q,n = B.face(0,-.80+.0*k) ; B.bead(q,n,.022,gem,long=1.6,gloss=.95,glow=.5,mirror=False) if k==0 else None
    for k in range(3): Q,N,rt = faceline(B,[(0.02+.0*k,-.865-.0*k),(.10,-.80+.035*k),(.20,-.765+.04*k),(.32,-.72+.05*k)],.0); B.tube(Q,N,.012-.002*k,(pearl,violet,turq)[k],root=rt,ends=(.2,.5),gloss=.8)
    # petals over the shoulders, rings round the neck
    pet = lambda c,L,w,lift,glow=0.: lambda q,n,o,k,a: (B.plate(q-o*.02,n,o,L,w,c if k%2 else pearl,lift=lift,curl=.35,edge=gem if glow else dark,keel=.3,gloss=.7,nu=11),B.bead(q+n*.02,n,.016,gem,gloss=.95,glow=.5))
    at = collar(B,[(.52,.150,pet(violet,.36,.082,.16)),(.34,.135,pet(turq,.30,.074,.24)),(.17,.115,pet(rose,.25,.062,.34,1.))])
    for d,r,c,c2 in ((-.10,.030,pearl,violet),(-.03,.022,turq,None),(.045,.034,pearl,violet),(.115,.022,dark,None)): ring(B,at,d,r,c,ribs=.04,col2=c2,gloss=.8,sides=8)

def zeus(B):      # storm: gold lightning under the laurel, clouds that roll over the shoulders
    gold,white,ice,deep,blue = map(rgb,('e0a53a','e9e6ee','8fd8ff','3a4a7a','39a0ff')); R = np.random.default_rng(3)
    def bolt(q,d,L,r,depth,flowd,h=.0):      # a line of lightning that forks
        pts = [q]; d = A3(d); s0 = .105; n = int(L/s0)
        for i in range(n):
            c,nn,t = flow(B,pts[-1],d); side = np.cross(nn,t); j = R.uniform(.25,1.)*(1 if i%2 else -1); d1 = unit(t+side*j); c,nn,_ = flow(B,pts[-1]+d1*s0*R.uniform(.7,1.4),d); pts.append(c); d = unit(d*.8+A3(flowd(c))*.35)
            if depth and R.random()<.36 and i>1: bolt(c,unit(t+side*(1.3 if R.random()<.5 else -1.3)),L*(1-i/n)*.55,r*.62,depth-1,flowd)
        if len(pts)<4: return
        Q = []; N = []
        for a,b in zip(pts[:-1],pts[1:]):
            for f in (0,.12,.5,.88): c,nn,_ = B.near(a*(1-f)+b*f); Q.append(c); N.append(nn)
        Q = A3(Q); N = A3(N); B.tube(Q+N*.002,N,np.linspace(r,r*.35,len(Q)),gold if depth else ice,root=Q,step=.012,ends=(.02,.5),flat=1.1,gloss=.85,glow=.28 if depth else .7,sides=5)
    down = lambda c: unit(A3([c[0]*.5,-1.,0])); back = lambda c: unit(A3([c[0]*.3,.15 if c[2]>-.4 else -1.,-1.]))
    for x,y,L,r,dp in ((.07,.46,1.25,.030,2),(.21,.46,1.35,.027,2),(.36,.43,1.3,.029,2),(.50,.35,1.2,.026,2),(.58,.22,1.0,.023,1)): bolt(B.face(x,y)[0],A3([.25,.8,-.6]),L,r,dp,back)
    for a,y,L in ((.98,.20,.50),(1.2,.16,.36)): bolt(B.round(a,y)[0],A3([.2,-1,0]),L,.019,2,down)
    bolt(B.face(.06,.29)[0],A3([.35,-1,0]),.24,.017,1,lambda c: A3([.6,-.6,0])); bolt(B.face(.30,.27)[0],A3([1.,-.1,0]),.34,.016,1,lambda c: A3([1.,-.5,0]))
    for a,y,L in ((1.95,.35,1.6),(2.3,.15,1.4),(2.65,.45,1.7),(PI-.10,.2,1.4)): bolt(B.round(a,y)[0],A3([0,-1,0]),L,.027,2,lambda c: unit(A3([c[0],-.9,c[2]+.2])))
    q,n = B.face(0,.245); B.bead(q,n,.040,blue,long=1.35,gloss=1.,glow=.9,mirror=False)
    # clouds: rolled spirals, big ones low, small ones above them
    def cloud(size,c,c2,hand):
        def put(q,n,o,k,a):
            if B.lv==2: B.bead(q,n,size*.95,c if k%3 else c2,tall=.55,gloss=.35); return
            side = np.cross(n,o); m = 46 if B.fine else 24; th = np.linspace(0,2.15*TAU,m); rr = size*(1-.93*(th/th[-1])**.9); hd = hand*(1 if k%2 else -1); P = [q+(o*np.cos(t)*w+side*np.sin(t)*hd*w) for t,w in zip(th,rr)]; Rr = [B.near(p) for p in P]; Q = A3([x[0] for x in Rr]); N = A3([x[1] for x in Rr]); f = np.linspace(0,1,m)
            B.tube(Q+N*(.018+size*.42*f[:,None]),N,size*(.30-.14*f),c if k%3 else c2,root=Q,ends=(.12,.08),step=.022,flat=1.,sink=.2,gloss=.35,sides=7)
            B.bead(Q[-1]+N[-1]*size*.46,N[-1],size*.16,ice,gloss=.9,glow=.5)
        return put
    at = collar(B,[(.62,.215,cloud(.125,white,ice,1)),(.43,.185,cloud(.105,white,white,-1)),(.27,.155,cloud(.085,ice,white,1)),(.135,.125,cloud(.064,white,ice,-1))])
    for d,r,c in ((.04,.030,gold),(-.03,.018,ice),(-.085,.026,gold)): ring(B,at,d,r,c,ribs=.05,gloss=.85,sides=8)

def isis(B):      # gold, lapis, turquoise and carnelian: the vulture's wings over her hair, horns with the sun between them, a broad collar
    gold,lapis,turq,red,sun,ivory,ink = map(rgb,('e3a92f','1f3fa8','23b3a6','c8401f','ff6a1a','eadfc4','101a3c'))
    edge = lambda a: .375-.20*ss(.2,1.15,a)+(-.55)*ss(1.25,1.6,a)
    hairy = lambda q: (np.arctan2(abs(q[:,0]),q[:,2]+.25)*0+q[:,1]>.40-.28*ss(.35,-.10,q[:,2])-1.65*ss(.02,-.40,q[:,2]))&(q[:,1]>-1.12)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    X = B.spread(hairy,.074); X = [x for x in X if x[0]>-.01]; X.sort(key=lambda x: x[1]-x[2]*.5)
    for x in X:      # feathers, row on row, swept back and down
        x = A3([max(x[0],0.),x[1],x[2]]); d = A3([.75*np.sign(x[0]+1e-6)*ss(.0,.35,x[0]),-.15-1.0*ss(.35,-.45,x[2]),-1.0*ss(-.9,.1,x[2])-.05]); c,n,i = B.near(x); v = (x[1]*3.1-x[2]*2.2)%1.; col = lapis if v<.45 else turq if v<.78 else red
        for cc,w,L,h in ((gold,.064,.205,.012),(col,.046,.170,.024))[B.lv//2:]: B.plate(c+n*h,n,d,L,w,cc,lift=.17,curl=.10,keel=.22,gloss=.8 if cc is gold else .55,mirror=x[0]>.012,nu=7 if cc is gold else 6)
    for h,r,c,c2,y in ((.030,.034,gold,None,.0),(.030,.018,lapis,gold,.052),(.030,.016,red,gold,-.047)): band(B,lambda a: brow(a,B,.375+y,-.42+y) if a<1.1 else brow(a,B,.375+y,-.42+y),h,r,c,ribs=.045,col2=c2,gloss=.9,sides=8)
    # wings that come down behind the ears
    for k in range(9):
        a = 1.95+.135*k; q,n = B.round(a,-.34-.03*k)
        for j,(cc,w,L,h) in enumerate(((gold,.090,.80,.02),(lapis if k%2 else turq,.064,.72,.036),(gold,.012,.66,.052))): B.plate(q+n*h,n,A3([np.sin(a)*.42,-1.,np.cos(a)*.25]),L,w,cc,lift=.20,curl=.18,keel=.25,edge=None,gloss=.8,nu=12,mirror=True)
    # the cobra on her brow
    q,n = B.face(0,.40); S = [q+A3([0,y,z]) for y,z in ((-.02,.015),(.05,.075),(.12,.085),(.19,.055),(.26,.065),(.315,.115),(.318,.165))]; t = np.linspace(0,1,40); S = A3(S); S = np.stack([np.interp(t*(len(S)-1),np.arange(len(S)),S[:,i]) for i in range(3)],1)
    for _ in range(8): S[1:-1] = .5*S[1:-1]+.25*(S[:-2]+S[2:])
    B.tube(S,A3([0,.0,1.]),np.interp(t,[0,.3,.75,.9,1],[.030,.034,.028,.038,.018]),gold,root=q,ribs=.018,ends=(.01,.12),sink=.5,sides=9,flat=1.,rigid=True,mirror=False,gloss=.9); B.plate(S[6]+A3([0,0,-.012]),A3([0,0,1.]),A3([0,1,.05]),.235,.098,lapis,lift=0.,edge=gold,keel=-.25,tip=.97,root=q,rigid=True,mirror=False,gloss=.85,nu=14,nv=9); [B.bead(S[-4]+A3([.026,.024,.0]),A3([.8,.5,.3]),.013,red,gloss=1.,glow=.8,rigid=True) for _ in (0,)]
    for k in range(4): B.bead(S[9+k*4]+A3([0,0,.028]),A3([0,0,1.]),.017,(red,turq)[k%2],long=.6,gloss=.95,glow=.2,rigid=True,mirror=False)
    # the horns of the cow and the sun
    top,nt = B.top(0,1.28); foot = top+A3([0,-.03,.02]); t = np.linspace(0,1,50)
    B.tube(A3([foot+A3([0,-.02,0]),foot+A3([0,.05,0]),foot+A3([0,.10,0]),foot+A3([0,.14,0])]),A3([0,0,1.]),[.22,.17,.15,.17],gold,root=top,sides=16,flat=1.,sink=.5,ribs=.03,ends=(.001,.001),rigid=True,mirror=False,gloss=.9)
    xs = np.interp(t,[0,.18,.42,.7,.88,1],[.03,.24,.42,.47,.40,.30]); ys = np.interp(t,[0,.18,.42,.7,.88,1],[.12,.14,.27,.52,.72,.87]); Hn = np.c_[foot[0]+xs,foot[1]+ys,np.full(50,foot[2])]
    for _ in range(14): Hn[1:-1] = .5*Hn[1:-1]+.25*(Hn[:-2]+Hn[2:])
    B.tube(Hn,A3([0,0,1.]),np.interp(t,[0,.25,.7,1],[.060,.066,.044,.008]),np.stack([gold*(1-f)+ivory*f if f<.3 else ivory*(1-max(f-.8,0)*3)+gold*max(f-.8,0)*3 for f in t]),root=top,ribs=.05,ends=(.02,.10),sides=10,flat=1.,sink=.5,rigid=True,gloss=.8)
    C = foot+A3([0,.465,0]); RR = .300; m = 48 if B.fine else 20; V = []; Cc = []; hh = []; prof = [(0,.085,sun),(.25,.080,sun),(.50,.064,sun),(.72,.040,red),(.78,.056,gold),(.86,.060,gold),(.93,.045,gold),(1.,.0,gold)]
    for sg in (1,-1):
        for r1,z,c in prof:
            for j in range(m): a = j/m*TAU; V.append(C+A3([np.cos(a)*RR*r1,np.sin(a)*RR*r1,sg*z])); Cc.append(c*(.75+.5*((int(j/m*48)%2) if .3<r1<.75 and B.fine else .5))); hh.append(1.)
    T = [[sg*len(prof)*m+i*m+j,sg*len(prof)*m+(i+1)*m+j,sg*len(prof)*m+i*m+(j+1)%m] for sg in (0,1) for i in range(len(prof)-1) for j in range(m)]+[[sg*len(prof)*m+i*m+(j+1)%m,sg*len(prof)*m+(i+1)*m+j,sg*len(prof)*m+(i+1)*m+(j+1)%m] for sg in (0,1) for i in range(len(prof)-1) for j in range(m)]; T = A3(T); V = A3(V); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl = (cr[:,2]*(V[T].mean(1)[:,2]-C[2]))<0; T[fl] = T[fl][:,::-1]; B.add(V,T,top,Cc,h=hh,gloss=.85,glow=[.65 if c is sun else .05 for sg in (1,-1) for r1,z,c in prof for j in range(m)],rigid=True,mirror=False)
    for k in range(13): a = (k+.5)/13*PI-PI/2; B.bead(C+A3([np.cos(a)*RR*.86,np.sin(a)*RR*.86,.052]),A3([0,0,1.]),.017,(turq,lapis)[k%2],gloss=.95,rigid=True)
    # the painted line of the eye, as a solid
    ex,ey = B.eye[0],B.eye[1]; Q,N,rt = faceline(B,[(ex+.155,ey-.005),(ex+.23,ey-.005),(ex+.33,ey+.012)],.001); B.tube(Q,N,.013,ink,root=rt,ends=(.2,.5),gloss=.9); Q,N,rt = faceline(B,[(ex-.16,ey+.165),(ex-.03,ey+.20),(ex+.14,ey+.185),(ex+.31,ey+.10)],.0); B.tube(Q,N,.016,lapis,root=rt,ends=(.2,.6),gloss=.85)
    Q,N,rt = faceline(B,[(ex-.02,ey-.165),(ex+.03,ey-.25),(ex+.13,ey-.315),(ex+.205,ey-.27),(ex+.185,ey-.215),(ex+.14,ey-.235)],.001); B.tube(Q,N,.0115,gold,root=rt,ends=(.3,.2),gloss=.9)
    for k in range(3): q,n = B.face(0,.275-.05*k); B.bead(q,n,.020-.004*k,(red,turq,gold)[k],gloss=.95,glow=.3,mirror=False)
    drop = lambda c,r,L: lambda q,n,o,k,a: B.bead(q+n*.012,n,r,c[k%len(c)],long=L,tall=.75,along=o,gloss=.85,glow=.1)
    rows = [(.085,.040,drop((gold,),.019,1.)),(.150,.046,drop((lapis,turq),.021,1.9)),(.215,.040,drop((gold,),.018,1.)),(.285,.052,drop((red,gold),.023,1.9)),(.355,.040,drop((gold,),.019,1.)),(.430,.058,drop((turq,lapis,turq,gold),.026,2.0)),(.505,.042,drop((gold,),.020,1.)),(.60,.076,lambda q,n,o,k,a: (B.plate(q,n,o,.185,.040,(lapis,red,turq)[k%3],lift=.12,curl=.25,edge=gold,gloss=.75,nu=8),B.bead(q+n*.02,n,.020,gold,gloss=.9)))]
    at = collar(B,rows)
    for d,r in ((.035,.026),(.118,.011),(.183,.011),(.250,.011),(.320,.011),(.393,.011),(.468,.011),(.545,.015)): ring(B,at,d,r,gold,gloss=.9,ribs=.03 if r>.02 else 0.)

def shango(B):      # red and white beads, brass and shells: braids over the skull, the double axe of thunder on it
    red,white,brass,black,coal,fire = map(rgb,('c0141c','efe6d2','d09a35','1a1014','3a1820','ff5a14'))
    scalp = lambda q: (q[:,1]>.40-.20*ss(.40,.10,q[:,2])-1.45*ss(.0,-.55,q[:,2]))&(q[:,1]>-.95)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    # braids: from the brow over the skull to the nape, two strands wound round one another
    for k in range(9):
        x0 = .030+.083*k; pts = []
        for f in np.linspace(0,1,40):
            e = .42+f*3.2; w = x0*1.0; R0 = 2.; c = A3([0,.02,-.22]); d = A3([np.sin(w*1.5)*1.0,np.sin(e)*np.cos(w*1.5),np.cos(e)*np.cos(w*1.5)]); q,n = B.ray(c+d*4,-d)
            if q is not None and q[1]>-.92: pts.append(q)
        pts = [p for p in pts if scalp(A3([p]))[0]]
        if len(pts)<6: continue
        Q,N,rt = along(B,pts,0.,n=170); T = unit(np.gradient(Q,axis=0)); S = np.cross(T,N); g = np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
        for j in range(2): ph = g*TAU/.135+j*PI; B.tube(Q+S*(np.sin(ph)*.017)[:,None]+N*(.020+.012*np.cos(ph))[:,None],N,.0235,coal if j else black,root=rt,step=.015,ends=(.05,.1),sides=6,flat=1.,gloss=.45,ribs=.022)
        for i in range(12,len(Q)-8,19): B.bead(Q[i]+N[i]*.035,N[i],.030,(red,white,brass)[(i//19+k)%3],tall=.7,gloss=.9,glow=.06)
    for dy,h,r,c,c2 in ((.0,.028,.036,brass,None),(.062,.026,.024,red,white),(-.055,.020,.022,white,red),(-.098,.012,.014,brass,None)): band(B,lambda a: brow(a,B,.370+dy,-.46+dy),h,r,c,ribs=.032,col2=c2,gloss=.85,sides=8)
    Q,N,rt = loop(B,lambda a: brow(a,B,.370,-.46),.060)
    for i in range(7,len(Q)-3,13): B.bead(Q[i],N[i],.034,white,long=1.45,tall=.62,gloss=.8,along=[0,1,0]); B.bead(Q[i]+N[i]*.018,N[i],.011,black,long=2.4,tall=.6,along=[0,1,0],gloss=.3)
    # the double axe
    top,nt = B.top(0,1.28); base = top+A3([0,-.03,.02]); up = lambda y,z=0.: base+A3([0,y,z])
    B.tube(A3([up(-.02),up(.05),up(.10),up(.13)]),A3([0,0,1.]),[.20,.15,.115,.10],red,col2=white,ribs=.028,root=top,sides=16,flat=1.,sink=.5,ends=(.001,.001),rigid=True,mirror=False,gloss=.85); B.tube(A3([up(.10),up(.3),up(.55),up(.80)]),A3([0,0,1.]),[.055,.045,.050,.030],brass,root=top,ribs=.045,sides=10,flat=1.,sink=.5,ends=(.001,.1),rigid=True,mirror=False,gloss=.9)
    nu,nv = (22,15) if B.fine else (9,5); V = []; C = []; G = []
    for sg in (1,-1):
        for i in range(nu):
            f = i/(nu-1); x = .03+.50*f; w = .075+.275*f**1.7; bow = .07*f
            for j in range(nv): v = j/(nv-1)*2-1; xx = x+bow*(1-v*v)-.02*abs(v)*f; e = max(0,1-max(f,abs(v)**3*.9)); groove = .010*(abs((f*5)%1-.5)<.16); z = .062*(1-f)**.7*(1-.55*v*v)+.012*min(1,(1-f)*8)+ (groove if .12<f<.85 else 0); V.append(up(.47)+A3([xx,v*w,sg*z])); C.append(brass if f>.88 or abs(v)>.90 else (red if int(f*5)%2 else black) if f<.85 else brass); G.append(.35 if f>.95 else .06)
    T = [];
    for sg in (0,1):
        for i in range(nu-1):
            for j in range(nv-1): a = sg*nu*nv+i*nv+j; T += [[a,a+1,a+nv],[a+1,a+nv+1,a+nv]]
    V = A3(V); T = A3(T); cr = np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); fl = (cr[:,2]*np.where(T[:,0]<nu*nv,1,-1))<0; T[fl] = T[fl][:,::-1]; B.add(V,T,top,C,h=1.,gloss=.85,glow=G,rigid=True)
    for sg in (1,-1):
        for k,(x,y) in enumerate(((.16,0),(.28,0),(.28,.10),(.28,-.10),(.41,0),(.41,.14),(.41,-.14))): B.bead(up(.47)+A3([x,y,sg*(.045+.022*(1-x))]),A3([0,0,sg*1.]),.024,(white,fire)[k%2],gloss=.95,glow=.1+.6*(k%2),rigid=True)
        B.bead(up(.47,sg*.04),A3([0,0,sg*1.]),.062,fire,gloss=1.,glow=.8,rigid=True,mirror=False)
    B.bead(up(.80),A3([0,1.,0]),.050,fire,along=[0,0,1],gloss=1.,glow=.8,rigid=True,mirror=False)
    # raised marks: three long lines on each cheek, dots over the brows
    for k in range(3): Q,N,rt = faceline(B,[(.345+.0*k,-.205-.075*k),(.45,-.225-.075*k),(.565-.02*k,-.205-.07*k)],.0); B.tube(Q,N,.0165,red,root=rt,ends=(.35,.35),gloss=.7,ribs=.03,col2=brass)
    for k in range(8): q,n = B.face(.045+.066*k,.225+.018*np.sin(k*.75)-.006*k*k*.35); B.bead(q,n,.019-.0011*k,white if k%2 else red,gloss=.85)
    for k in range(5): q,n = B.face(0,.30-.052*k); B.bead(q,n,.021-.002*k,(fire,white)[k%2],gloss=.95,glow=.35*(k%2==0),mirror=False)
    for k in range(4): q,n = B.face(.0+.075*k,-.86+.025*k*k*.6); B.bead(q,n,.018,brass if k%2 else white,gloss=.9,mirror=k>0)
    at = collar(B,[(.36,.070,lambda q,n,o,k,a: (B.bead(q+n*.02,n,.040,white,long=1.5,tall=.6,along=o,gloss=.8),B.bead(q+n*.040,n,.012,black,long=2.4,tall=.55,along=o,gloss=.3))),(.50,.095,lambda q,n,o,k,a: (B.plate(q,n,o,.25,.052,red if k%2 else black,lift=.14,curl=.2,edge=brass,gloss=.75,nu=9),B.bead(q+n*.025,n,.026,brass,gloss=.9)))])
    for k,(d,r,c,c2) in enumerate(((-.12,.028,red,white),(-.055,.032,brass,None),(.015,.034,white,red),(.085,.036,red,white),(.160,.036,brass,None),(.235,.038,white,red),(.30,.024,brass,None),(.435,.026,red,white))): ring(B,at,d,r,c,ribs=.040,col2=c2,gloss=.85,sides=8)

def demon(B):      # bone and cinders: great ridged horns, thorns along the brow and the skull, plates with fire between them
    bone,ash,ember,blood,night = map(rgb,('cbb58e','5a3f3a','ff5a10','7c1014','1d1418'))
    t = np.linspace(0,1,90)
    def horn(x,y,size,r,turns,tilt,fore,**k):      # up and out from the brow, over, down beside the temple and round again to a point that looks at you: to be read from in front and below
        q,n = B.face(x,y); th = PI-tilt-t*turns*TAU; R0 = size*(1-.66*t**.9); C = A3([q[0]+size*np.cos(tilt),q[1]-size*np.sin(tilt)-.02]); drift = t**1.3; P = np.c_[C[0]+drift*size*.12+R0*np.cos(th),C[1]-drift*size*.10+R0*np.sin(th),q[2]-.08-.34*size*np.sin(np.minimum(t*1.6,1)*PI)+fore*t**1.5]
        for _ in range(6): P[1:-1] = .5*P[1:-1]+.25*(P[:-2]+P[2:])
        T = unit(np.gradient(P,axis=0)); c = P.mean(0); N = unit(P-c); ridge = 1+.10*np.abs(np.sin(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]*PI/.062)); rr = r*(1-t)**.62*ridge+.006; C = np.stack([ash*.8*(1-f/.3)+bone*f/.3 if f<.3 else bone if f<.55 else bone*(1-(f-.55)/.45)+A3(ash)*(f-.55)/.45*.6 for f in np.clip(t*1.25,0,1)])
        B.tube(P,N,rr,C,root=q,ribs=.062,ends=(.001,.02),sides=16,flat=.86,sink=.5,step=.0135,rigid=True,gloss=.55,**k); return P
    horn(.36,.45,.43,.150,1.12,.25,.50); horn(.16,.56,.15,.050,.42,-.2,.10)
    # thorns
    def thorn(q,n,d,L,r,c=bone,rigid=True): f = np.linspace(0,1,10)[:,None]; d = unit(A3(d)); P = q-n*.02+d*L*f+n*L*.22*np.sin(f*PI*.8); B.tube(P,n,r*(1-f[:,0])**.8+.002,np.stack([A3(night)*(1-x)+A3(c)*x for x in np.clip(f[:,0]*1.6,0,1)]),root=q,ends=(.001,.05),sides=8,flat=.9,sink=.4,rigid=rigid,gloss=.6,mirror=q[0]>.02)
    for k in range(6): q,n = B.face(.075+.083*k,.165+.045*np.sin(k*.62)+.004*k); thorn(q,n,n*.9+A3([.15*k*.3,.75,0]),.085+.020*(3-abs(k-2.5)),.027,rigid=False)
    for k in range(9): q,n = B.top(0,.72+.27*k) if .72+.27*k<PI/2 else B.top(PI,PI-(.72+.27*k)); thorn(A3([0,q[1],q[2]]),n,n+A3([0,.1,-.55]),.17+.06*np.sin(k/8*PI),.040)
    for k in range(5): q,n = B.round(1.02-.02*k,-.12-.145*k); thorn(q,n,n+A3([.1,-.25,-.5]),.10-.008*k,.028,rigid=False)
    for x,y,L in ((.0,-.90,.15),(.115,-.885,.11),(.215,-.84,.08)): q,n = B.face(x,y); thorn(q,n,A3([x*.6,-1.,.55]),L,.028,rigid=False)
    # plates over the skull, the neck and the shoulders, with embers at their roots
    scalp = lambda q: (q[:,1]>.50-.22*ss(.40,.10,q[:,2])-1.35*ss(.02,-.45,q[:,2]))&(q[:,1]>-1.15)&~((abs(q[:,0])>.46)&(q[:,2]>-.62)&(q[:,1]<.02)&(q[:,1]>-.72))
    for x in B.spread(scalp,.098):
        if x[0]<-.01: continue
        c,n,i = B.near(x); d = A3([.35*ss(.05,.4,x[0]),-.1-1.*ss(.3,-.5,x[2]),-1.*ss(-.95,.0,x[2])-.05]); B.plate(c+n*.010,n,d,.205,.074,ash if (x[0]*7+x[1]*5)%1<.5 else night,lift=.22,curl=.16,edge=bone,keel=.45,gloss=.5,mirror=x[0]>.015,nu=8); B.bead(c,n,.030,ember,gloss=.5,glow=.85,mirror=x[0]>.015)
    sc = lambda L,w,c,lift: lambda q,n,o,k,a: (B.plate(q,n,o,L,w,c if k%2 else night,lift=lift,curl=.30,edge=bone,keel=.5,gloss=.5,nu=10),B.bead(q+np.cross(n,o)*w*.9,n,.026,ember,gloss=.5,glow=.9))
    at = collar(B,[(.52,.165,sc(.36,.088,ash,.20)),(.34,.145,sc(.31,.078,blood,.28)),(.18,.120,sc(.26,.066,ash,.36)),(.05,.100,sc(.20,.054,blood,.42))])
    # veins of fire over the cheeks and the temples
    for L,r in (([(.30,-.24),(.40,-.215),(.50,-.16),(.575,-.05),(.60,.08)],.018),([(.335,-.315),(.45,-.31),(.545,-.26)],.013),([(.35,-.39),(.44,-.42),(.50,-.40)],.011),([(.02,.10),(.035,.22),(.09,.33),(.20,.42)],.016),([(.16,.27),(.28,.33),(.42,.32),(.52,.24)],.013)): Q,N,rt = faceline(B,L,.0); B.tube(Q,N,r,blood,root=rt,ends=(.25,.45),gloss=.55,glow=.10); B.tube(Q+N*r*.75,N,r*.42,ember,root=rt,ends=(.3,.5),gloss=.5,glow=.95)
    q,n = B.face(0,.235); B.bead(q,n,.042,ember,long=1.5,gloss=.9,glow=1.,mirror=False)

WHO = dict(her=her,zeus=zeus,isis=isis,shango=shango,demon=demon); only = sys.argv[sys.argv.index('look')+1].split(',') if 'look' in sys.argv else list(WHO)
if 'look' in sys.argv:
    import bpy, math
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for k,w in enumerate(only):
        B = Body(w,int('far' in sys.argv)+2*int('few' in sys.argv)); WHO[w](B); R = np.concatenate(B.out); F = np.concatenate(B.F); print('CARVED',w,len(R),'points',len(F),'triangles','nan',np.isnan(R).any(),'far off',int((np.abs(R[:,:3])>4).any(1).sum()),'box',R[:,:3].min(0).round(2),R[:,:3].max(0).round(2))
        for j,a in enumerate((0,.85,PI-.6)):
            c,s = math.cos(a),math.sin(a); turn = lambda P: np.c_[c*P[:,0]+s*P[:,2]+j*3.3+(k%2)*9.9,-(-s*P[:,0]+c*P[:,2]),P[:,1]-(k//2)*4.6]
            m = bpy.data.meshes.new(w); m.from_pydata(turn(B.P).tolist(),[],TRI.tolist()); m.shade_smooth(); o = bpy.data.objects.new(w,m); sc.collection.objects.link(o); at0 = m.attributes.new('Col','FLOAT_COLOR','POINT'); at0.data.foreach_set('color',np.tile([.30,.26,.34,1.],len(B.P))); m.color_attributes.active_color = at0
            m = bpy.data.meshes.new(w+'c'); m.from_pydata(turn(R[:,:3]).tolist(),[],F.tolist()); m.shade_smooth(); at1 = m.attributes.new('Col','FLOAT_COLOR','POINT'); at1.data.foreach_set('color',np.c_[R[:,12:15],np.ones(len(R))].ravel()); m.color_attributes.active_color = at1; o = bpy.data.objects.new(w+'c',m); sc.collection.objects.link(o)
    nx = 3*(2 if len(only)>1 else 1); ny = (len(only)+1)//2; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(nx*3.3,ny*4.6); c = bpy.data.objects.new('c',cam); c.location = ((nx-1)*3.3/2,-40,-.35-(ny-1)*2.3); c.rotation_euler = (PI/2,0,0); sc.collection.objects.link(c); sc.camera = c
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.color_type = 'VERTEX'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.show_specular_highlight = True; sc.render.resolution_x = nx*600; sc.render.resolution_y = ny*830; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.environ.get('OUT','/tmp/carved.png'); bpy.ops.render.render(write_still=True)
else:
    out = b''; info = {}
    for w in WHO:
        info[w] = []
        for lv in (0,1,2):
            B = Body(w,lv); WHO[w](B); R = np.concatenate(B.out); F = np.concatenate(B.F).astype(np.uint32); m = len(R); q = lambda X,k,t,top: np.clip(np.round(X/k*top),np.iinfo(t).min+(t in (np.int16,np.int8)),np.iinfo(t).max).astype(t)
            parts = [q(np.c_[R[:,0:3],R[:,16]*4],4,np.int16,32767),q(np.c_[R[:,3:6],R[:,17]/3],4,np.int16,32767),np.c_[R[:,21:24],R[:,28]+2*R[:,27]+4*np.round(R[:,29])].astype(np.uint16),q(np.c_[R[:,6:9],R[:,20]],1,np.int8,127),q(np.c_[R[:,9:12],R[:,19]],1,np.int8,127),q(np.c_[np.sqrt(np.clip(R[:,12:15],0,1)),R[:,15]],1,np.uint8,255),q(np.c_[R[:,24:26],R[:,26],R[:,18]],1,np.uint8,255)]
            for a in (*parts,F): out += a.tobytes()
            info[w].append([m,len(F)*3]); print('CARVED',w,lv,m,'points',len(F),'triangles',int(R[:,27].sum()),'on moving skin')
    open(H+'/carved.bin','wb').write(gzip.compress(out,6)); json.dump(info,open(H+'/carved.json','w')); print('CARVED file',os.path.getsize(H+'/carved.bin'))

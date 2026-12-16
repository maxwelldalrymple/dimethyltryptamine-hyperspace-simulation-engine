# The moving faces. Run inside Blender: blender -b --python rig.py -- units DIR | poses DIR | bake
# One scanned head (scan.py makes the five people from it). Here it learns to move: the jaw turns on its hinge, the lids turn round the eyeballs,
# and the pull of each muscle comes from MakeHuman's expression units, carried over to the scan. The teeth and the tongue are the scan's own.
import sys, os, math, gzip, json
ARGV = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sys.argv = ['x']; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import scan as S
UNITS = [os.path.expanduser('~/Library/Application Support/Blender/5.3/extensions/blender_org/mpfb/data/targets/expression/units/')+r for r in ('caucasian','african','asian')]
SC = {}
def base():      # the scan itself and what its surface is like, worked out once
    if SC: return SC
    V,F,T,FT,eyes,r = S.scan(); E = np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f))]),1),axis=0); SC.update(V=V,F=F,T=T,FT=FT,eyes=eyes,r=r,E=E,N=S.normals(V,F),deg=np.bincount(E.ravel(),minlength=len(V)).astype(float))
    z = np.load(S.CACHE); SC.update(D=z['D'],used=z['used'],k=float(z['k'])); SC['S0'] = V
    # the two lips: the mouth goes in between them. From outside, rays straight from the front tell which points lie on the outer skin
    return SC
def around(X, n=1, keep=None, hold=.5):      # smooth a quantity along the surface itself, so it never leaks from lip to lip
    B = base(); E,deg = B['E'],B['deg']; X = X.copy(); a = X.ndim>1; d = deg[:,None] if a else deg
    for _ in range(n): s = np.zeros_like(X); np.add.at(s,E[:,0],X[E[:,1]]); np.add.at(s,E[:,1],X[E[:,0]]); Y = X*hold+(1-hold)*s/d; X = np.where((keep[:,None] if a else keep),X,Y) if keep is not None else Y
    return X
def fill(X, known):      # everything unknown becomes the quietest possible passage between what is known (a soap film, by conjugate gradients)
    B = base(); E,deg = B['E'],B['deg']; a = X.ndim>1; X = X.reshape(len(X),-1).astype(float).copy(); free = ~known; X[free] = X[known].mean(0)
    def L(Y): s = deg[:,None]*Y; np.add.at(s,E[:,0],-Y[E[:,1]]); np.add.at(s,E[:,1],-Y[E[:,0]]); s[known] = 0; return s
    R = -L(X); P = R.copy(); rr = (R*R).sum(0)
    for _ in range(1200):
        Q = L(P); al = rr/np.maximum((P*Q).sum(0),1e-30); X += al*P; R -= al*Q; r2 = (R*R).sum(0); P = R+r2/np.maximum(rr,1e-30)*P; rr = r2
        if rr.max()<1e-14: break
    return X if a else X[:,0]
def hops(start, n):      # how many steps along the surface from a set of points
    B = base(); E = B['E']; d = np.full(len(B['V']),99); d[start] = 0
    for i in range(1,n+1): on = d<i; new = np.zeros(len(d),bool); new[E[:,0]] |= on[E[:,1]]; new[E[:,1]] |= on[E[:,0]]; d[new&(d>90)] = i
    return d
def lips():      # which points are upper lip, lower lip and inside of the mouth
    B = base()
    if 'lab' in B: return B['lab']
    from mathutils.bvhtree import BVHTree
    V,F = B['V'],B['F']; m = S.marks(V)[1]; tr = BVHTree.FromPolygons(V.tolist(),F); d = Vector((0,0,-1)); out = np.zeros(len(V),bool)
    for i,p in enumerate(V):      # outer skin: seen from the front, or from anywhere round it
        o = Vector(p); c = None
        for a in ((0,0,1),(.6,0,.8),(-.6,0,.8),(0,.6,.8),(0,-.6,.8),(1,0,0),(-1,0,0),(0,1,0),(0,0,-1),(.7,.7,0),(-.7,.7,0),(0,-1,.2)):
            q = Vector(a).normalized()
            if B['N'][i]@np.array(q)<-.3: continue
            if tr.ray_cast(o+q*.004+Vector(B['N'][i])*.002,q,4.)[0] is None: out[i] = True; break
    print('OUTER',out.sum(),'of',len(V),'mouth',m.round(3))
    q = V-m; near = (np.abs(q[:,0])<.5)&(np.abs(q[:,1])<.35)&(q[:,2]>-1.2)&(q[:,2]<.2); bag = ~out&near&(V[:,1]<m[1]+.35); print('BAG',bag.sum(),V[bag].min(0).round(2),V[bag].max(0).round(2))
    rim = np.where(out&(hops(np.where(bag)[0],1)==1)&near)[0]; print('RIM',len(rim),'y',np.round(V[rim][np.argsort(V[rim][:,0])][:,1],3)[::6].tolist()); B.update(out=out,bag=bag,rim=rim,m=m); return B
if __name__=='__main__' and ARGV[:1]==['probe']:
    B = lips(); V = B['V']; N = B['N']; r = B['rim']; up = N[r][:,1]<0; print('rim up/low',up.sum(),(~up).sum()); print('x range',V[r][:,0].min().round(2),V[r][:,0].max().round(2))
    for s in (0,1): e = B['eyes'][s]; d = np.linalg.norm(V-e,axis=1)/B['r']; print('EYE',s,e.round(3),'r',round(B['r'],3),'near',[(round(a,2),int(((d>=a)&(d<a+.05)).sum())) for a in np.arange(.85,1.4,.05)])
    for f in ('Teeth','Tongue'):
        S.clear(); bpy.ops.import_scene.fbx(filepath=f'{S.SCAN}/{f}.fbx'); o = [x for x in bpy.data.objects if x.type=='MESH'][0]; P = np.array([o.matrix_world@v.co for v in o.data.vertices])*100; print(f,P.min(0).round(4),P.max(0).round(4))
    print('RAW HEAD',np.array(S.obj('Head')[0]).min(0),np.array(S.obj('Head')[0]).max(0))
def inner(f):      # teeth or tongue, in the same space as the head
    S.clear(); bpy.ops.import_scene.fbx(filepath=f'{S.SCAN}/{f}.fbx'); o = [x for x in bpy.data.objects if x.type=='MESH'][0]; P = np.array([o.matrix_world@v.co for v in o.data.vertices])*100; P = np.stack([P[:,0],P[:,2],-P[:,1]],1); Q = [list(p.vertices) for p in o.data.polygons]; S.clear()
    H = np.array(S.obj('Head')[0]); V = base()['V']; s = np.ptp(V[:,1])/np.ptp(H[:,1]); return V.mean(0)+(P-H.mean(0))*s,Q
HINGE = np.array([0,-.20,.02]); LINE = -.566      # where the jaw turns; the height of the line between the lips
def smooth(a,b,x): t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def which():      # +1 upper lip and roof, -1 lower lip and floor: followed along the skin from places that are surely one or the other
    B = lips()
    if 'side' in B: return B['side']
    V,N = B['V'],B['N']; x,y,z = np.abs(V[:,0]),V[:,1],V[:,2]; mid = (x<.40)&(z>0)&(y>-.85)&(y<-.28); edge = np.interp(V[:,0],*lipline()); a = np.where(mid&(y>edge+.045))[0]; b = np.where(mid&(y<edge-.045))[0]; E = B['E']
    def far(st):      # distance along the skin
        d = np.full(len(V),9.); d[st] = 0; l = np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
        for _ in range(60): o = d.copy(); np.minimum.at(d,E[:,0],o[E[:,1]]+l); np.minimum.at(d,E[:,1],o[E[:,0]]+l)
        return d
    da,db = far(a),far(b); B['side'] = np.where(da<db,1,-1); B['soft'] = (db-da); return B['side']
def jaw():      # how much each point of the skin goes with the jaw
    B = lips(); V,N,out,bag = B['V'],B['N'],B['out'],B['bag']; x,y,z = np.abs(V[:,0]),V[:,1],V[:,2]
    side = which(); inmouth = (~out)&(x<.36)&(y<-.36)&(y>-.80)&(z>0); up = inmouth&(side>0); lo = inmouth&(side<0); front = out&(z>.58)&(x<.235); co = .5*smooth(.05,.235,x); edge = np.interp(V[:,0],*lipline()); upl = front&(side>0)&(y<edge+.3)&(y>edge-.1); lol = front&(side<0)&(y>edge-.3)&(y<edge+.1)
    w = np.zeros(len(V)); known = np.zeros(len(V),bool)
    def fix(m,v): w[m] = v; known[m] = True
    fix(out&(y>-.30),0.); fix(y<-1.22,0.); fix(out&(z<-.15),0.); fix(up&(x<.23),0.); fix(lo&(x<.23),1.); w[up] = co[up]; w[lo] = 1-co[lo]; fix(upl,0.); w[upl] = co[upl]*np.clip(1-(y-edge)[upl]/.16,0,1); fix(lol,1.); w[lol] = 1-co[lol]*np.clip(1-(edge-y)[lol]/.16,0,1); fix(out&(x<.26)&(y<-.64)&(y>-.93)&(z>.42),1.); fix(out&(y<-.66)&(y>-.86)&(x<.5)&(z>.2),.95); w = fill(w,known); return around(np.clip(w,0,1),3)
def lipline():      # the line where the lips meet, from corner to corner
    B = base()
    if 'line' in B: return B['line']
    V,N = B['V'],B['N']; a = np.where((V[:,2]>.5)&(np.abs(V[:,0])<.24)&(np.abs(V[:,1]-LINE)<.05)&(N[:,1]<-.2))[0]; b = np.where((V[:,2]>.5)&(np.abs(V[:,0])<.24)&(np.abs(V[:,1]-LINE)<.05)&(N[:,1]>.2))[0]; pts = []
    for i in a:
        d = np.linalg.norm(V[b]-V[i],axis=1); j = d.argmin()
        if d[j]<.035 and V[i,1]>=V[b[j],1]-.002: pts.append((V[i]+V[b[j]])/2)
    P = np.array(pts); xs = np.linspace(-.22,.22,23); ys = np.array([np.median(P[np.argsort(np.abs(P[:,0]-q))[:7],1]) for q in xs]); ys = np.convolve(np.pad(ys,1,'edge'),[.25,.5,.25],'valid'); B['line'] = (xs,ys); return B['line']
def turn(P, w, ang, push=.05):      # the jaw: round its hinge, and a little forward as it drops
    a = ang*w; c,s = np.cos(a),np.sin(a); q = P-HINGE; return np.stack([q[:,0],c*q[:,1]-s*q[:,2],s*q[:,1]+c*q[:,2]],1)+HINGE+np.array([0,0,push])*(np.abs(a)/.4)[:,None]
def parts(P,Q):      # separate pieces of a mesh
    lab = np.arange(len(P)); E = np.array([(f[i],f[(i+1)%len(f)]) for f in Q for i in range(len(f))])
    while True:
        m = np.minimum(lab[E[:,0]],lab[E[:,1]]); new = lab.copy(); np.minimum.at(new,E[:,0],m); np.minimum.at(new,E[:,1],m); new = new[new]
        if (new==lab).all(): return lab
        lab = new
def mouthful():
    B = base()
    if 'in' in B: return B['in']
    te,tf = inner('Teeth'); to,of = inner('Tongue'); l = parts(te,tf); low = np.zeros(len(te))
    for q in np.unique(l): low[l==q] = float(te[l==q][:,1].mean()<LINE)
    print('TEETH pieces',len(np.unique(l)),'low',low.mean().round(2)); B['in'] = (te,tf,low,to,of); return B['in']
def scene(V, ang=0., col=None, eyes=True):
    import rig_view as R; B = base(); te,tf,low,to,of = mouthful(); S.clear(); R.put('h',V,B['F'],col,levels=1); R.put('t',turn(te,low,ang),tf,[.86,.82,.70]); R.put('o',turn(to,np.full(len(to),.9),ang),of,[.80,.30,.34]); [R.ball(e,B['r']) for e in B['eyes']] if eyes else 0; return R
FIT = S.SCAN+'/fit-lips.npz'
def contact(V, N):      # the middle and the corners of the line between two lips, on any head
    f = (V[:,2]>.42)&(np.abs(V[:,0])<.40)&(V[:,1]<-.40)&(V[:,1]>-.80); a = np.where(f&(N[:,1]<-.25))[0]; b = np.where(f&(N[:,1]>.25))[0]; P = []
    for i in a:
        d = np.linalg.norm(V[b]-V[i],axis=1); j = d.argmin()
        if d[j]<.05 and V[i,1]>=V[b[j],1]-.004: P.append((V[i]+V[b[j]])/2)
    P = np.array(P); c = P[np.abs(P[:,0])<.05].mean(0)*[0,1,1]; x = np.quantile(np.abs(P[:,0]),.97); e = P[np.abs(P[:,0])>x*.9]; e = np.array([np.abs(e[:,0]).mean(),e[:,1].mean(),e[:,2].mean()]); print('LIPS middle',c.round(3),'corner',e.round(3),len(P)); return c,e
def refit():      # the same fit as scan.py's, now with the lips put exactly on the lips
    old = S.marks
    def new(V):
        m = old(V); F = BFN if len(V)!=len(base()['V']) else base()['F']; c,e = contact(V,S.normals(V,F)); m[1] = c; return np.r_[m,[e,e*[-1,1,1]]]
    B,BF,_ = S.mh(S.BASE); global BFN; BFN = BF; S.marks = new; S.CACHE = FIT; S.fit(); S.marks = old
def targets():      # every expression unit, as movements of the fitted person, in head space
    import glob; z = np.load(FIT); used,k = z['used'],float(z['k']); rm = np.full(20000,-1); rm[used] = np.arange(len(used)); out = {}
    for d,w in zip(UNITS,(.5,.25,.25)):
        for f in sorted(glob.glob(d+'/*.target.gz')):
            n = os.path.basename(f)[:-10]; A = out.setdefault(n,np.zeros((len(used),3)))
            for l in gzip.open(f,'rt'):
                p = l.split()
                if len(p)==4 and p[0][0]!='#' and int(p[0])<20000 and rm[int(p[0])]>=0: A[rm[int(p[0])]] += w*k*.1*np.array([float(q) for q in p[1:]])
    return out
def carried():      # how the points of the scan hang on the fitted person, lip to lip and lid to lid
    z = np.load(FIT); D = z['D']; used = z['used']; B = lips(); V,N,E = B['V'],B['N'],B['E']; _,BF,_ = S.mh(S.BASE); rm = np.full(20000,-1); rm[used] = np.arange(len(used)); F = [[int(rm[i]) for i in f] for f in BF]; n = S.normals(D,F); t = targets(); op = t['mouth-open']; low = op[:,1]<-.35*np.abs(op[:,1]).max(); side = which(); mouth = (np.abs(V[:,0])<.36)&(np.abs(V[:,1]-LINE)<.16)&(V[:,2]>.35)
    eye = B['eyes']; kt = S.tree(D); I = np.zeros((len(V),12),int); W = np.zeros((len(V),12)); ok = np.zeros(len(V),bool)
    for i,p in enumerate(V):
        q = [(j,d) for _,j,d in kt.find_n(p,60) if n[j]@N[i]>.15 and (not mouth[i] or low[j]==(side[i]<0))][:12]
        if not q or q[0][1]>.10: continue
        d = np.array([x[1] for x in q]); w = 1/(d**2+.0008); I[i,:len(q)] = [x[0] for x in q]; W[i,:len(q)] = w/w.sum(); ok[i] = B['out'][i]
    print('CARRIED',ok.sum(),'of',len(V)); return I,W,ok,t
def carry(d, C):
    I,W,ok,_ = C; X = np.zeros((len(I),3)); X[ok] = (W[ok][:,:,None]*d[I[ok]]).sum(1); return around(fill(X,ok),4)
if __name__=='__main__' and ARGV[:1]==['jaw']:
    B = base(); w = jaw(); V = B['V']; print('LINE',np.round(lipline()[1],3).tolist()); print('W',w.min(),w.max()); np.save(S.SCAN+'/jaw.npy',w)
    for i,a in enumerate((0,.2,.42)):
        P = turn(V,w,a); R = scene(P,a,np.c_[.35+.5*w,np.full(len(w),.45),.85-.5*w] if i==0 else [.66,.60,.56]); R.shot(f'{ARGV[1]}/{i}a.png',(0,-.3,.3),1.7); R.shot(f'{ARGV[1]}/{i}b.png',(0,-.3,.2),1.7,turn=55)

# The muscles, by their numbers in the Facial Action Coding System. Each is one movement of the skin; lids and jaw turn instead.
MUSCLES = ['smile','grin','frown','snarl','lipup','part','pucker','stretch','funnel','pout','browdown','innerup','browup','tight','cheek','wrinkle','flare','neck','press','tongue']
def muscles():
    B = base(); C = carried(); t = C[3]; V,N = B['V'],B['N']; ax = np.abs(V[:,0]); y,z = V[:,1],V[:,2]; sx = np.sign(V[:,0]); both = lambda n,v=1.: v*(t[n.replace('*','left')]+t[n.replace('*','right')]); c = lambda d: carry(d,C); g = lambda cx,cy,rx,ry: np.exp(-((ax-cx)/rx)**2-((y-cy)/ry)**2)*(z>.05); O = {}; out = B['out']
    sd = which(); soft = lambda d,n=6: around(d,n)
    O['smile'] = c(t['mouth-corner-puller']); O['grin'] = c(t['mouth-upward-retraction']); O['frown'] = c(t['mouth-depression']*1.25); O['snarl'] = c(t['mouth-depression-retraction']); O['lipup'] = c(t['mouth-elevation']); O['part'] = c(t['mouth-parling']); O['pucker'] = c(t['mouth-pursing'])-c(t['mouth-parling'])*.7; O['stretch'] = c(t['mouth-retraction']*1.3); O['funnel'] = c(t['mouth-protusion']); O['neck'] = c(t['neck-platysma'])
    ch = np.exp(-(ax/.20)**2-((y+.76)/.13)**2)*(z>.3)*out; O['pout'] = c(t['mouth-eversion'])*.8+soft(ch[:,None]*np.array([0,.045,.03]))
    inw = np.stack([-sx,np.zeros_like(sx),np.zeros_like(sx)],1); up = np.array([0,1.,0]); bw = g(.20,.17,.15,.11); bo = g(.40,.20,.15,.12); bi = g(.10,.17,.11,.14); fore = g(.22,.42,.36,.20)
    O['browdown'] = c(both('eyebrows-*-down',1.25))+soft((bi*1.1+.7*bw)[:,None]*(inw*.028*smooth(0,.10,ax)[:,None]-up*.052)+bi[:,None]*np.array([0,0,.022])-(bo*.018)[:,None]*up)
    O['innerup'] = c(both('eyebrows-*-inner-up',1.3))+soft((g(.13,.16,.12,.12)*.058)[:,None]*up+(g(.12,.17,.09,.12)*.016*smooth(0,.08,ax))[:,None]*inw+(g(.10,.40,.18,.14)*.020)[:,None]*up-(bo*.016)[:,None]*up)
    O['browup'] = c(both('eyebrows-*-up',.9)+both('eyebrows-*-extern-up',.5))+soft(((np.maximum(bw,bo)+.6*bi)*.056+fore*.026)[:,None]*up)
    O['tight'] = soft((g(.261,-.095,.16,.055)*.030)[:,None]*up+(g(.261,-.11,.16,.06)*.008)[:,None]*N,4)
    ck = np.exp(-((ax-.36)/.17)**2-((y+.20)/.13)**2)*(z>.1)*out; O['cheek'] = soft(ck[:,None]*(up*.045+N*.045)+(g(.261,-.10,.17,.06)*.020)[:,None]*up+(g(.50,-.02,.10,.12)*.010)[:,None]*N)
    nw = np.exp(-(ax/.16)**2-((y+.02)/.14)**2)*(z>.4); al = np.exp(-((ax-.12)/.07)**2-((y+.27)/.08)**2)*(z>.45); O['wrinkle'] = c(both('nose-*-elevation',1.6)+t['mouth-elevation']*.45)+soft((nw*.030+al*.030)[:,None]*up-(bi*.022)[:,None]*up+(np.exp(-((ax-.17)/.06)**2-((y+.12)/.10)**2)*(z>.4)*.016)[:,None]*N)
    O['flare'] = c(both('nose-*-dilatation',2.2))-soft((al*.022)[:,None]*inw,3)+soft((al*.008)[:,None]*up,3)
    edge = np.interp(V[:,0],*lipline()); li = np.exp(-((y-edge)/.055)**2)*(ax<.235)*(z>.5)*smooth(.26,.20,ax); O['press'] = soft((li*np.where(sd>0,-.010,.016))[:,None]*up-(li*.018)[:,None]*np.array([0,0,1.]),1)-O['part']*.35
    return O
LIDTOP = 1.0
def lids(V, eyes, r):      # how far each point of the upper lid must turn about the eyeball to shut the eye, and which eye
    a = np.zeros(len(V)); who = np.zeros(len(V),int); info = []
    for s in (0,1):
        q = (V-eyes[s])/r; rad = np.linalg.norm(q,axis=1); el = np.arctan2(q[:,1],q[:,2]); az = q[:,0]; q0 = (base()['V']-base()['eyes'][s])/base()['r']; up0 = np.arctan2(q0[:,1],q0[:,2])>.0; near = (rad<1.16)&(rad>.97)&(q[:,2]>.15); xs = np.linspace(-.92,.92,24); hi,lo = [],[]
        for x in xs:
            m = near&(np.abs(az-x)<.11); u = el[m&up0]; d = el[m&~up0]; hi.append(np.sort(u)[:3].mean() if len(u)>2 else np.nan); lo.append(np.sort(d)[-3:].mean() if len(d)>2 else np.nan)
        hi,lo = [np.interp(xs,xs[~np.isnan(h)],np.array(h)[~np.isnan(h)]) for h in (hi,lo)]; k = np.array([1,2,3,2,1.]); hi,lo = [np.convolve(np.pad(h,2,'edge'),k/k.sum(),'valid') for h in (hi,lo)]; gap = np.clip(hi-lo+.05,0,2); g1 = np.interp(az,xs,gap)*smooth(1.25,1.0,np.abs(az)); top = np.interp(az,xs,hi)
        f = (1-smooth(.16,LIDTOP,el-top))*smooth(-.22,-.10,el-top)*up0*smooth(1.50,1.16,rad)*(q[:,2]>-.15); v = g1*f; m = v>0; a[m] = v[m]; who[m] = s; info.append((round(float(hi[12]),2),round(float(lo[12]),2)))
    print('LID open to shut',info); return a,who
def posed(V, O, jw, la, who, eyes, r, p, ang=.42):      # p: how hard every muscle pulls
    P = V.copy(); sh = p.get('shut',0.); c,s = np.cos(la*sh),np.sin(la*sh); q = V-eyes[who]; R = np.stack([q[:,0],c*q[:,1]-s*q[:,2],s*q[:,1]+c*q[:,2]],1)+eyes[who]; P = np.where((la>0)[:,None],R,V)
    for k,v in p.items():
        if k in O: P = P+O[k]*v
    return turn(P,jw,ang*p.get('jaw',0.))
TRY = {'neutral':{}, 'happy':dict(smile=.8,grin=.35,cheek=.9,tight=.5), 'laughing':dict(smile=.5,grin=.9,cheek=1.,tight=.7,jaw=.55,wrinkle=.2,shut=.35), 'sad':dict(innerup=1.,frown=.7,pout=.5,shut=.25), 'crying':dict(innerup=1.,snarl=.55,frown=.5,cheek=.8,tight=.9,jaw=.22,shut=.55,wrinkle=.35,neck=.5), 'angry':dict(browdown=1.,wrinkle=.5,flare=.9,press=.9,tight=.9,shut=-.1),
 'enraged':dict(browdown=1.,wrinkle=1.,flare=1.,snarl=.8,lipup=.4,jaw=.7,tight=.8,neck=1.,shut=-.15), 'shocked':dict(browup=1.,innerup=.4,jaw=.75,shut=-.35,funnel=.15), 'disgusted':dict(wrinkle=1.,lipup=.8,browdown=.6,frown=.5,cheek=.6,tight=.7,shut=.2), 'terrified':dict(innerup=1.,browup=.7,stretch=1.,snarl=.35,jaw=.4,shut=-.4,neck=1.), 'kiss':dict(pucker=1.,shut=.9), 'asleep':dict(shut=1.)}
# --- the whole figure: the scanned head, a neck and torso that grow out of it, arms with every bone of the hand ---
WDATA = os.path.expanduser('~/Library/Application Support/Blender/5.3/extensions/blender_org/mpfb/data/rigs/standard/weights.default.json')
BONES = ['torso','upper','fore1','fore2','hand']+[f'f{f}{j}' for f in range(5) for j in range(3)]      # f0 index .. f3 little finger, f4 thumb
def weights():      # for every point of the body: how much it goes with each bone; left and right share one list
    W = json.load(open(WDATA)); W = W.get('weights',W); z = np.load(S.CACHE); used = z['used']; rm = np.full(20000,-1); rm[used] = np.arange(len(used)); A = np.zeros((len(used),len(BONES))); names = {}
    def to(b):
        n = b.split('.')[0]
        if n.startswith('upperarm') : return 1
        if n=='lowerarm01': return 2
        if n=='lowerarm02': return 3
        if n=='wrist' or n.startswith('metacarpal'): return 4
        if n.startswith('finger'): f,j = int(n[6])-1,int(n[-1])-1; return 5+((f-1) if f else 4)*3+j
        return 0
    for b,l in W.items():
        for i,w in l:
            if i<20000 and rm[i]>=0: A[rm[i],to(b)] += w
    t = A.sum(1); A[t<1e-4,0] = 1; print('WEIGHTS',{n:int((A[:,i]>.5*t).sum()) for i,n in enumerate(BONES)}); return A/A.sum(1)[:,None]
def walk(Q):      # the open edges of a set of faces, as loops
    from collections import Counter
    c = Counter(); d = {}
    for f in Q:
        for i in range(len(f)): a,b = f[i],f[(i+1)%len(f)]; c[(min(a,b),max(a,b))] += 1; d[(a,b)] = 1
    nx = {b:a for (a,b) in d if c[(min(a,b),max(a,b))]==1}; loops = []; seen = set()
    for st in list(nx):
        if st in seen: continue
        l = [st]; seen.add(st); x = nx[st]
        while x in nx and x not in seen: l.append(x); seen.add(x); x = nx[x]
        loops.append(l)
    return loops
def island(Q, n, seed):      # only what hangs together with one point
    l = parts(np.zeros((n,3)),Q); return [f for f in Q if l[f[0]]==l[seed]]
def zipper(P, A, B, zc):      # sew two rings round the neck together
    an = lambda i: math.atan2(P[i][0],P[i][2]-zc); A = sorted(A,key=an); B = sorted(B,key=an); n,m = len(A),len(B); i = j = 0; out = []; ua = np.unwrap([an(x) for x in A]+[an(A[0])+2*math.pi]); ub = np.unwrap([an(x) for x in B]+[an(B[0])+2*math.pi])
    while i<n or j<m:
        if j>=m or (i<n and ua[i+1]<=ub[j+1]): out.append([A[i%n],B[j%m],A[(i+1)%n]]); i += 1
        else: out.append([A[i%n],B[j%m],B[(j+1)%m]]); j += 1
    return out
CUT = lambda P: P[:,1]+.30*(P[:,2]+.15)+1.12      # above 0: the scan; below: the body
EGG, EGGR = np.array([0,-1.42,-.22]), np.array([1.58,1.18,.95])      # the approved bust: shoulders drawn in a little, then rounded off by an egg. No arms, no chest below it (owner, 2026-12-13)
def drawn(V): t = smooth(0,1,np.clip((-1.15-V[:,1])/.5,0,1)); W = V.copy(); W[:,0] *= 1-.22*t; W[:,1] = np.where(V[:,1]<-1.15,-1.15+(V[:,1]+1.15)*.82,V[:,1]); W[:,2] = -.15+(V[:,2]+.15)*(1-.12*t); return W
def egg(V): return np.linalg.norm((V-EGG)/EGGR,axis=1)
BUILD = {}
def figure(name):      # points of one person, all parts; the faces are the same for everyone
    V,F,T,FT,body,BF,eyes,r,px = S.make(name); G = BUILD; nS = len(V); A = G.setdefault('A',weights()) if 'A' not in G else G['A']; sx = np.sign(body[:,0]); ax = np.abs(body[:,0])
    arm = A[:,1:].sum(1); both = np.c_[ax,body[:,1:]]; cen = lambda a,b: (both*(A[:,a]*A[:,b])[:,None]).sum(0)/(A[:,a]*A[:,b]).sum()
    S0 = cen(0,1); sc = .80; body = body.copy()      # the arms a little shorter than life: they have to act close to the face
    far = smooth(0.,.9,np.linalg.norm(both-S0,axis=1))*arm; o = np.c_[S0[0]*sx,np.full(len(sx),S0[1]),np.full(len(sx),S0[2])]; body = np.where((arm>0)[:,None],o+(body-o)*(1-(1-sc)*far)[:,None],body)
    P = np.r_[V,body]
    if 'Q' not in G:
        h = CUT(V); top = [f for f in F if h[f].min()>0]; top = island(top,nS,int(np.argmax(V[:,1]))); hb = CUT(body); eb = egg(drawn(body)); keep = [f for f in BF if hb[f].max()<-.035 and eb[f].min()<1.10]; keep = island(keep,len(body),int(np.argmin(np.linalg.norm(body-np.array([0,-1.6,.4]),axis=1))))
        la = max(walk(top),key=len); lb = [l for l in walk(keep)]; nb = max(lb,key=lambda l: body[l][:,1].mean()); wb = min([l for l in lb if len(l)>20],key=lambda l: body[l][:,1].mean()); print('RINGS scan',len(la),'neck',len(nb),'waist',len(wb),'loops',sorted(len(l) for l in lb))
        n = normals_of(P,top); ring = zipper(P,la,[i+nS for i in nb],-.25); c = P[ring[5]]; g = np.cross(c[1]-c[0],c[2]-c[0]); mid = P[la].mean(0); flip = g@(c.mean(0)-mid)<0; ring = [f[::-1] for f in ring] if flip else ring
        G.update(top=top,keep=[[i+nS for i in f] for f in keep],ring=ring,waist=[i+nS for i in wb],arms=[[i+nS for i in l] for l in lb if l is not nb and l is not wb],seam=sorted(set(la)|{i+nS for i in nb}),Q=1)
        Q = G['top']+G['ring']+G['keep']; E = np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in Q for i in range(len(f))]),1),axis=0); G['E'] = E; G['deg'] = np.maximum(np.bincount(E.ravel(),minlength=len(P)),1).astype(float)
        kt = S.tree(P[G['seam']]); G['near'] = np.array([kt.find(p)[2] for p in P])
    w = smooth(.34,.0,G['near']); inq = np.zeros(len(P),bool); inq[np.unique(G['E'])] = True; w = np.where(inq,w,0)[:,None]      # the join is ironed flat
    for _ in range(40): s0 = np.zeros_like(P); np.add.at(s0,G['E'][:,0],P[G['E'][:,1]]); np.add.at(s0,G['E'][:,1],P[G['E'][:,0]]); P = P*(1-.5*w)+.5*w*s0/G['deg'][:,None]
    low = np.zeros(len(P)); low[nS:] = (1-arm)*smooth(-1.25,-1.75,body[:,1]); chest = np.zeros(len(P)); chest[nS:] = (1-smooth(0,.3,arm))*smooth(-1.9,-2.5,body[:,1])*smooth(-.1,.15,body[:,2]); rim = np.array(G['waist']); held = np.zeros(len(P),bool); held[rim] = True      # a statue's chest: the form stays, nothing else
    for w,n in ((low,14),(chest,12)):
        w = np.where(inq&~held,w,0)[:,None]
        for _ in range(n): s0 = np.zeros_like(P); np.add.at(s0,G['E'][:,0],P[G['E'][:,1]]); np.add.at(s0,G['E'][:,1],P[G['E'][:,0]]); P = P*(1-.5*w)+.5*w*s0/G['deg'][:,None]
        if n==12:
            at = np.where((w[:,0]>0)|((chest==0)&inq&(P[:,1]<-1.6)&(np.abs(P[:,0])<1.6)))[0]
            for _ in range(7):
                kt = S.tree(P[at]); new = P.copy()
                for i in np.where(w[:,0]>0)[0]: q = kt.find_range(P[i],.30); d = np.array([x[2] for x in q]); X = P[at[[x[1] for x in q]]]; den = np.array([1.]*len(q)); cell = np.unique(np.round(X/.09).astype(int),axis=0,return_inverse=True)[1].ravel(); den = 1/np.bincount(cell)[cell]; g = den*np.exp(-(d/.16)**2); new[i] = P[i]*(1-w[i])+w[i]*(g[:,None]*X).sum(0)/g.sum()
                new[rim] = P[rim]; P = new
    P[nS:] = drawn(P[nS:]); use = np.zeros(len(P),bool); use[np.unique([i for f in G['keep'] for i in f])] = True; e = egg(P); out = use&(e>.90); e1 = .90+.10*(1-np.exp(-(e-.90)/.10)); P[out] = EGG+(P[out]-EGG)*(e1/e)[out][:,None]      # a soft round edge
    R = (P[G['waist']]-EGG)/EGGR; nr = np.linalg.norm(R,axis=1); d0 = R/nr[:,None]; pole = np.array([0,-1.,0]); th = np.arccos(np.clip(d0@pole,-1,1)); k = len(R); N1 = 9; nP = len(P); rows = []
    for q in range(1,N1): u = q/N1; w0 = np.sin((1-u)*th)/np.sin(th); w1 = np.sin(u*th)/np.sin(th); rows.append(EGG+(d0*w0[:,None]+pole*w1[:,None])*(nr+(1-nr)*min(u*3,1))[:,None]*EGGR)
    P = np.concatenate([P]+rows+[[EGG+pole*EGGR]]); n9 = len(P)-1; c = EGG; mids = [P[l].mean(0) for l in G['arms']]; P = np.r_[P,[EGG+(m-EGG)/np.linalg.norm((m-EGG)/EGGR)*max(np.linalg.norm((P[l]-EGG)/EGGR,axis=1).max(),.97) for m,l in zip(mids,G['arms'])]] if mids else P
    if 'cap' not in G:
        W = G['waist']; cap = []; at1 = lambda q,i: W[i] if q==0 else nP+(q-1)*k+i
        for q in range(N1-1):
            for i in range(k): j = (i+1)%k; cap.append([at1(q,i),at1(q,j),at1(q+1,j),at1(q+1,i)])
        for i in range(k): cap.append([at1(N1-1,i),at1(N1-1,(i+1)%k),n9])
        f = cap[0]; g = np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); G['cap'] = [f[::-1] for f in cap] if g@(P[f].mean(0)-c)<0 else cap
        for q,l in enumerate(G['arms']):
            fan = [[l[i],l[(i+1)%len(l)],n9+1+q] for i in range(len(l))]; g = sum(np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]) for f in fan); G['cap'] += [f[::-1] for f in fan] if g@(P[n9+1+q]-c)<0 else fan
    A2 = np.zeros((len(P),len(BONES))); A2[:,0] = 1; b2 = np.c_[np.abs(body[:,0]),body[:,1:]]; cen2 = lambda a,b: (b2*(A[:,a]*A[:,b])[:,None]).sum(0)/(A[:,a]*A[:,b]).sum()
    J = dict(shoulder=cen2(0,1),elbow=cen2(1,2),wrist=cen2(3,4)); J['fingers'] = [[cen2(4 if j==0 else 5+f*3+j-1,5+f*3+j) for j in range(3)]+[b2[A[:,5+f*3+2]>.6][np.argsort(-np.linalg.norm(b2[A[:,5+f*3+2]>.6]-cen2(5+f*3+1,5+f*3+2),axis=1))[:4]].mean(0)] for f in range(5)]
    return dict(P=P,Q=G['top']+G['ring']+G['keep']+G['cap'],A=A2,J=J,eyes=eyes,r=r,T=T,F=F,FT=FT,nS=nS,V=V,px=px)
def normals_of(P,Q): return S.normals(P,Q)
def sheet(pics, out, cols):
    import subprocess; n = len(pics); rows = math.ceil(n/cols); pics = pics+[pics[-1]]*(rows*cols-n); a = sum([['-i',p] for p in pics],[]); g = ''.join(''.join(f'[{r*cols+c}]' for c in range(cols))+f'hstack={cols}[r{r}];' for r in range(rows))+''.join(f'[r{r}]' for r in range(rows))+f'vstack={rows}'; subprocess.run(['/opt/homebrew/bin/ffmpeg','-v','error','-y',*a,'-filter_complex',g if rows>1 else ''.join(f'[{c}]' for c in range(cols))+f'hstack={cols}',out])
if __name__=='__main__' and ARGV[:1]==['units']:
    base()
    if not os.path.exists(FIT): refit()
    B = base(); C = carried(); V = B['V']; names = sorted(C[3]); pics = []; print('ORDER',names)
    for n in names:
        d = carry(C[3][n],C); m = np.linalg.norm(d,axis=1); R = scene(V+d,0.,np.c_[.6+2.5*m,.58-.5*m,.56-m].clip(0,1)); p = f'{ARGV[1]}/{n}.png'; R.shot(p,(0,-.25,.3),1.55,w=300,h=330); pics.append(p); print('UNIT',n,round(float(m.max()),3))
    sheet(pics,ARGV[1]+'/s.png',7)

if __name__=='__main__' and ARGV[:1]==['poses']:
    B = base(); O = muscles(); V = B['V']; jw = jaw(); la,who = lids(V,B['eyes'],B['r']); pics = []
    for n,p in TRY.items(): R = scene(posed(V,O,jw,la,who,B['eyes'],B['r'],p),.42*p.get('jaw',0.),[.60,.56,.54]); f = f'{ARGV[1]}/{n}.png'; R.shot(f,(0,-.2,.3),1.55,turn=8,w=400,h=430); pics.append(f)
    sheet(pics,ARGV[1]+'/s.png',4)

SUN = np.array([.291,.746,.599])
def light(P, Q, N, skip, reach=1.1, n=56):      # how much of the sky every point sees, and how much of the sun
    from mathutils.bvhtree import BVHTree
    rng = np.random.default_rng(3); D = rng.normal(size=(n,3)); D /= np.linalg.norm(D,axis=1)[:,None]; J = SUN+rng.normal(size=(12,3))*.09; J /= np.linalg.norm(J,axis=1)[:,None]; tr = BVHTree.FromPolygons(P.tolist(),Q); ao = np.ones(len(P)); sun = np.ones(len(P))
    for i in np.where(~skip)[0]:
        o = Vector(P[i]+N[i]*.006); d = D*np.sign(D@N[i])[:,None]; w = np.abs(D@N[i]); a = 0.
        for j in range(n): h = tr.ray_cast(o,Vector(d[j]),reach)[0]; a += w[j]*(1. if h is None else min((h-o).length/reach,1.)**.8)
        ao[i] = a/w.sum(); sun[i] = np.mean([tr.ray_cast(o,Vector(j),4.)[0] is None for j in J])
    return ao,sun
def horn(seg=88, around1=18):      # one ram's horn: thick and ringed at the root, sweeping back, out and up
    P = []; t = np.linspace(0,1,seg); th = -.35+t*5.0; ra = .50*(1-.42*t); c = np.stack([.36+.42*t**.8+.10*np.sin(t*3.1),.66+ra*np.sin(th)+.18-.10*t,.02-ra*np.cos(th)+.42*(1-.75*t)],1); d = np.gradient(c,axis=0); d /= np.linalg.norm(d,axis=1)[:,None]; rd = .205*(1-t)**.62*(1+.16*np.abs(np.sin(t*40))**.6*(1-.6*t)-.08)+.006
    for i in range(seg): u = np.cross(d[i],[0,0,1.]); u /= np.linalg.norm(u); v = np.cross(d[i],u); P += [c[i]+rd[i]*(math.cos(a)*u+math.sin(a)*v*.85) for a in np.linspace(0,2*math.pi,around1,endpoint=False)]
    Q = [[i*around1+j,i*around1+(j+1)%around1,(i+1)*around1+(j+1)%around1,(i+1)*around1+j] for i in range(seg-1) for j in range(around1)]; P = np.array(P); n = normals_of(P,Q); m = P.reshape(seg,around1,3).mean(1).repeat(around1,0)
    if ((P-m)*n).sum()<0: Q = [q[::-1] for q in Q]
    k = len(P); return np.r_[P,P*[-1,1,1]],Q+[[k+i for i in q[::-1]] for q in Q],np.r_[m,m*[-1,1,1]]
def globe(a=36,b=22):
    P = [(math.sin(math.pi*i/b)*math.cos(2*math.pi*j/a),math.cos(math.pi*i/b),math.sin(math.pi*i/b)*math.sin(2*math.pi*j/a)) for i in range(b+1) for j in range(a)]; P = np.array(P)[:,[0,2,1]]; Q = [[i*a+j,i*a+(j+1)%a,(i+1)*a+(j+1)%a,(i+1)*a+j] for i in range(b) for j in range(a)]; n = normals_of(P,Q); return P,(Q if (P*n).sum()>0 else [q[::-1] for q in Q])
def uvs(o):
    me = o.data; u = np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',u); u = u.reshape(-1,2); return [[tuple(u[l]) for l in p.loop_indices] for p in me.polygons]
def inner_uv(f): S.clear(); bpy.ops.import_scene.fbx(filepath=f'{S.SCAN}/{f}.fbx'); o = [x for x in bpy.data.objects if x.type=='MESH'][0]; u = uvs(o); S.clear(); return u
def bake():
    B = base(); O = muscles(); jw = jaw(); te,tf,tlow,to,of = mouthful(); tu,ou = inner_uv('Teeth'),inner_uv('Tongue'); HP,HQ,HM = horn(); GP,GQ = globe(); line = lipline(); ref = None; people = {}; arrays = {}
    for n in S.PEOPLE:
        g = figure(n); P,Q = g['P'],g['Q']; nS = g['nS']
        if ref is None:
            used = np.unique([i for f in Q for i in f]); head = used[used<nS]; rest = used[used>=nS]; new = np.full(len(P),-1); new[head] = np.arange(len(head)); nh = len(head); nt = len(to); off = nh+nt; new[rest] = off+np.arange(len(rest)); b0 = off+len(rest); e0 = b0+len(HP); t0 = e0+2*len(GP); total = t0+len(te); ref = g; print('POINTS head',nh,'tongue',nt,'body',len(rest),'horns',len(HP),'eyes',2*len(GP),'teeth',len(te),'all',total)
            corner = {}; tri = []; fuv = {tuple(f):[tuple(g['T'][j]) for j in h] for f,h in zip(g['F'],g['FT'])}
            def add(f,uv): tri.extend(([a,b,c]) for a,b,c in [(f[0],f[k],f[k+1]) for k in range(1,len(f)-1)]) if uv is None else None
            faces = []      # (points, uv corners, group)
            for f in Q: faces.append(([int(new[i]) for i in f],fuv.get(tuple(f)) if max(f)<nS else None,0))
            for f,u in zip(of,ou): faces.append(([nh+i for i in f],u,1))
            for f in HQ: faces.append(([b0+i for i in f],None,0))
            for s in (0,1): faces += [([e0+s*len(GP)+i for i in f],None,1) for f in GQ]
            for f,u in zip(tf,tu): faces.append(([t0+i for i in f],u,1))
            rv = {}; ids,uv,I = [],[],[[],[]]
            for f,u,gr in faces:
                c = []
                for k,i in enumerate(f):
                    key = (i,)+((round(u[k][0]%1.0001,4),round(u[k][1]%1.0001,4)) if u else (0.,0.))
                    if key not in rv: rv[key] = len(ids); ids.append(i); uv.append(key[1:])
                    c.append(rv[key])
                for k in range(1,len(c)-1):
                    if len({c[0],c[k],c[k+1]})==3: I[gr] += [c[0],c[k],c[k+1]]
            # a plainer version for those further away
            S.clear(); me = bpy.data.meshes.new('l'); me.from_pydata(P.tolist(),[],Q); o = bpy.data.objects.new('l',me); bpy.context.collection.objects.link(o); m = o.modifiers.new('d','DECIMATE'); m.ratio = .20; m.use_symmetry = False; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); qn = np.array([v.co for v in ev.vertices]); N0 = normals_of(P,Q); kt = S.tree(P[used]); near = []; first = {}
            for k,i in enumerate(ids): first.setdefault(i,k)
            side = which(); eN = np.array([v.normal for v in ev.vertices])
            for p,nn in zip(qn,eN): c = [(used[j],d) for _,j,d in kt.find_n(p,8)]; near.append(min(c,key=lambda x: x[1]+.15*(1-N0[x[0]]@nn))[0])
            L = []
            for p in ev.polygons:
                f = [first[int(new[near[i]])] for i in p.vertices]
                for k in range(1,len(f)-1):
                    if len({f[0],f[k],f[k+1]})==3: L += [f[0],f[k],f[k+1]]
            for f in HQ:
                a,b,c,d = f; f = [first[b0+i] for i in f]; L += [f[0],f[1],f[2],f[0],f[2],f[3]]
            for s in (0,1):
                for f in GQ: f = [first[e0+s*len(GP)+i] for i in f]; L += [f[0],f[1],f[2],f[0],f[2],f[3]] if f[0]!=f[1] else [f[0],f[2],f[3]]
            print('FACES near',len(I[0])//3,'inside',len(I[1])//3,'far',len(L)//3,'corners',len(ids))
            # what never changes from person to person
            kind = np.zeros(total,np.uint8); kind[nh:off] = 4; kind[off:b0] = 1; kind[b0:e0] = 5; kind[e0:t0] = 2; kind[t0:] = 3; J = np.zeros(total); J[:nh] = jw[head]; J[nh:off] = .92; J[t0:] = tlow; inm = np.zeros(total); inm[:nh] = ((~B['out'])&(np.abs(B['V'][:,0])<.40)&(B['V'][:,1]<-.28)&(B['V'][:,1]>-.85)&(B['V'][:,2]>0))[head]; A = np.zeros((total,len(BONES))); A[:,0] = 1; A[off:b0] = g['A'][rest]; bi = np.argsort(-A,axis=1)[:,:4]; bw = np.take_along_axis(A,bi,1); bw /= bw.sum(1)[:,None]
            sideb = np.zeros(total); sideb[off:b0] = P[rest,0]<0; sideb[e0+len(GP):t0] = 1; sideb[:nh] = B['V'][head,0]<0; arrays.update(index=np.array(I[0]+I[1],np.uint32),far=np.array(L,np.uint32),ids=np.array(ids,np.uint32),uv=np.round(np.array(uv)*65535).astype(np.uint16),stat=np.stack([kind,np.round(J*255).astype(np.uint8),np.round(inm*255).astype(np.uint8),sideb.astype(np.uint8)],1),bone=bi.astype(np.uint8),boneW=np.round(bw*255).astype(np.uint8))
            M = np.zeros((len(MUSCLES),off,3)); 
            for k,m in enumerate(MUSCLES):
                if m in O: M[k,:nh] = O[m][head]
            zt = np.clip((to[:,2]-to[:,2].min())/np.ptp(to[:,2]),0,1); mid = np.array([[np.median(to[np.abs(zt-u)<.06][:,1])] for u in np.linspace(0,1,21)])[:,0]; y0 = np.interp(zt,np.linspace(0,1,21),mid)      # the tongue comes out over the lower lip and hangs
            K = np.array([[-.50,0.],[-.47,.24],[-.50,.48],[-.535,.68],[-.60,.82],[-.74,.90],[-.90,.91]]); kl = np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; kl /= kl[-1]; cy,cz = np.interp(zt,kl,K[:,0]),np.interp(zt,kl,K[:,1]); e = .02; ty,tz = np.interp(np.clip(zt+e,0,1),kl,K[:,0])-np.interp(np.clip(zt-e,0,1),kl,K[:,0]),np.interp(np.clip(zt+e,0,1),kl,K[:,1])-np.interp(np.clip(zt-e,0,1),kl,K[:,1]); l = np.hypot(ty,tz); h = to[:,1]-y0; M[MUSCLES.index('tongue'),nh:off] = np.stack([to[:,0]*.94,cy+h*tz/l*.8,cz-h*ty/l*.8],1)-to
            arrays['muscle'] = np.round(np.clip(M/.5,-1,1)*32767).astype(np.int16); print('MUSCLE reach',{m:round(float(np.abs(M[k]).max()),3) for k,m in enumerate(MUSCLES)})
            rows = []      # where tears run: down the skin from two places on the lower lid
            from mathutils.bvhtree import BVHTree
            tr = BVHTree.FromPolygons(B['V'].tolist(),B['F']); E = B['eyes'][0] if B['eyes'][0][0]>0 else B['eyes'][1]; r0 = B['r']
            for dx,drift in ((-.50,.42),(.30,.22)):
                p = Vector(E+np.array([dx*r0,-.28*r0,r0*1.02])); path = []
                for k in range(16):
                    c,nm,_,_ = tr.find_nearest(p); path.append([round(float(x),4) for x in c]); d = Vector((drift*min(k/5,1)*(1-k/22),-1,0)); d = (d-nm*d.dot(nm)).normalized(); p = c+d*.062
                rows.append(path)
            print('TEAR',rows[0][::5],rows[1][::5])
        full = np.zeros((total,3)); full[:nh] = P[head]; full[off:b0] = P[rest]; V = g['V']; edge = np.where((np.abs(B['V'][:,0])<.23)&(np.abs(B['V'][:,1]-np.interp(B['V'][:,0],*line))<.03)&(B['V'][:,2]>.5))[0]; sh = (V[edge]-B['V'][edge]).mean(0)*[0,1,1]; wide = np.abs(V[edge][:,0]).max()/np.abs(B['V'][edge][:,0]).max(); fitx = lambda X: np.c_[X[:,0]*wide,X[:,1:]]+sh; full[nh:off] = fitx(to); full[t0:] = fitx(te); full[b0:e0] = HP if n=='demon' else np.array([0,.45,.05])+(HM-HM.mean(0))*.02+(HP-HM)*.05; ev = g['eyes'][np.argsort(-g['eyes'][:,0])]
        full[e0:e0+len(GP)] = ev[0]+GP*g['r']*.985; full[e0+len(GP):t0] = ev[1]+GP*g['r']*.985; la,who = lids(V,g['eyes'],g['r']); lid = np.zeros(total); lid[:nh] = la[head]
        solid = [f for f in Q if g['A'][f][:,1:].sum(1).max()<.4]; so = np.r_[P,ev[0]+GP*g['r'],ev[1]+GP*g['r']]; sq = solid+[[len(P)+i for i in f] for f in GQ]+[[len(P)+len(GP)+i for i in f] for f in GQ]; N = normals_of(P,Q); skip = np.ones(len(P),bool); skip[used] = g['A'][used][:,1:].sum(1)>.6; ao,sun = light(so,sq,np.r_[N,np.zeros((2*len(GP),3))+1],np.r_[skip,np.ones(2*len(GP),bool)]); sh2 = np.full((total,2),1.); sh2[:nh] = np.c_[ao,sun][head]; sh2[off:b0] = np.c_[ao,sun][rest]
        arrays['pos_'+n] = np.round(np.clip(np.c_[full/6,lid/2],-1,1)*32767).astype(np.int16); arrays['lit_'+n] = np.round(np.clip(sh2,0,1)*255).astype(np.uint8)
        people[n] = dict(eye=[[round(float(x),4) for x in e] for e in ev],r=round(float(g['r']*.985),4),mouth=[round(float(x),4) for x in (np.array([0,line[1][11],.766])+sh)],shoulder=g['J']['shoulder'].round(4).tolist(),elbow=g['J']['elbow'].round(4).tolist(),wrist=g['J']['wrist'].round(4).tolist(),fingers=[[p.round(4).tolist() for p in f] for f in g['J']['fingers']],fold=S.DISP[n]); print('PERSON',n,people[n]['mouth'],'sky',ao[head].mean().round(2),'sun',sun[head].mean().round(2),flush=True)
    px = np.load(S.CACHE)['px'].astype(np.float32); m = px.shape[0]//2048; px = px.reshape(2048,m,2048,m).mean((1,3)); med = float(np.median(px)); q = np.clip((px-med)/.30*127+128,0,255).round().astype(np.uint8); arrays['fold'] = q; print('FOLDS beyond range',round(float((np.abs(px-med)>.30).mean()),4))
    out = []; at = 0; desc = {}
    for k,a in arrays.items(): b = a.tobytes(); b += bytes(-len(b)%4); desc[k] = dict(at=at,type=str(a.dtype),shape=list(a.shape)); out.append(b); at += len(b)
    json.dump(dict(arrays=desc,muscles=MUSCLES,points=total,moving=off,head=nh,hinge=HINGE.tolist(),tears=rows,people=people,bones=BONES,near=len(I[0]),eye=B['eyes'][0].round(4).tolist() if B['eyes'][0][0]>0 else B['eyes'][1].round(4).tolist(),eyeR=round(float(B['r']),4)),open(HERE+'/figures.json','w')); open(HERE+'/figures.bin','wb').write(gzip.compress(b''.join(out),7)); print('BAKED MB',round(at/1e6,1),'packed',round(os.path.getsize(HERE+'/figures.bin')/1e6,1))
HERE = os.path.dirname(os.path.abspath(__file__))
if __name__=='__main__' and ARGV[:1]==['bake']: bake()
if __name__=='__main__' and ARGV[:1]==['figures']:
    import rig_view as R; pics = []
    for n in S.PEOPLE:
        g = figure(n); P = g['P']; print('FIG',n,len(P),len(g['Q']),{k:np.round(v,2).tolist() for k,v in g['J'].items() if k!='fingers'},'index',np.round(g['J']['fingers'][0],2).tolist(),'thumb',np.round(g['J']['fingers'][4],2).tolist()); S.clear(); c = np.full((len(P),3),.6); a = g['A']; c[a[:,1]>.5] = [.7,.5,.4]; c[a[:,2]>.5] = [.4,.7,.5]; c[a[:,3]>.5] = [.4,.5,.75]; c[a[:,4]>.5] = [.75,.7,.4]
        for q in range(15): c[a[:,5+q]>.5] = [[.8,.4,.4],[.4,.8,.4],[.4,.4,.8]][q%3]
        R.put('b',P,g['Q'],c); [R.ball(e,g['r']) for e in g['eyes']]
        for q,t in (('a',0),('b',50)): f = f'{ARGV[1]}/{n}{q}.png'; R.shot(f,(0,-1.5,0),5.6,turn=t,w=420,h=420); pics.append(f)
    sheet(pics[::2]+pics[1::2],ARGV[1]+'/s.png',5)

# The drawing made solid: every bright line of the picture is followed along its crest and handed on as a path with a thickness, so that it can be built as a cord of its own.
import numpy as np
def gauss(a,s):
    r = int(np.ceil(s*3)); k = np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k /= k.sum()
    for ax in (0,1): p = np.pad(a,[(r,r) if i==ax else (0,0) for i in (0,1)],'reflect'); c = np.zeros_like(a); n = a.shape[ax]; [c.__iadd__(w*np.take(p,range(i,i+n),ax)) for i,w in enumerate(k)]; a = c
    return a
def trace(lum,mask,scales,hi=.030,lo=.011,gap=1.35,most=90,least=4.5,width=1.05):      # -> [(path in points x,y ; radius ; strength)]
    h,w = lum.shape; taken = np.zeros((h,w),bool); out = []
    for s in scales:
        g = gauss(lum,s); gy,gx = np.gradient(g); gyy,gyx = np.gradient(gy); gxy,gxx = np.gradient(gx); gxy = (gxy+gyx)/2; m = (gxx+gyy)/2; d = np.sqrt(((gxx-gyy)/2)**2+gxy**2); l1 = m-d; st = np.maximum(-l1,0)*s*s; th = .5*np.arctan2(2*gxy,gxx-gyy)+np.pi/2; nx,ny = np.cos(th),np.sin(th)      # across the crest
        Y,X = np.mgrid[0:h,0:w]; at = lambda a,y,x: a[np.clip(np.round(y).astype(int),0,h-1),np.clip(np.round(x).astype(int),0,w-1)]; top = (st>=at(st,Y+ny,X+nx))&(st>=at(st,Y-ny,X-nx))&(st>hi)&mask&~taken; sy,sx = np.where(top); o = np.argsort(-st[sy,sx]); step = max(2.,s*1.15); mine = np.zeros((h,w),bool); yy,xx = np.mgrid[-int(s*gap*1.3)-1:int(s*gap*1.3)+2,-int(s*gap*1.3)-1:int(s*gap*1.3)+2]; disc = np.hypot(yy,xx)<=s*gap*1.3; dy,dx = yy[disc],xx[disc]
        for y0,x0 in zip(sy[o].tolist(),sx[o].tolist()):
            if taken[y0,x0] or mine[y0,x0]: continue
            halves = []; closed = False
            for sg in (1,-1):
                x,y = float(x0),float(y0); tx,ty = -ny[y0,x0]*sg,nx[y0,x0]*sg; L = []
                if closed: break
                for k in range(most):
                    x += tx*step; y += ty*step; i,j = int(round(y)),int(round(x))
                    if not (1<=i<h-1 and 1<=j<w-1) or not mask[i,j]: break
                    a,b = nx[i,j],ny[i,j]; c = l1[i,j]; off = np.clip(-(gx[i,j]*a+gy[i,j]*b)/min(c,-1e-6),-s*.6,s*.6); x += a*off; y += b*off; i,j = int(np.clip(round(y),0,h-1)),int(np.clip(round(x),0,w-1))
                    if st[i,j]<lo or taken[i,j] or mine[i,j] or not mask[i,j]: break
                    ux,uy = -ny[i,j],nx[i,j]; q = ux*tx+uy*ty
                    if q<0: ux,uy,q = -ux,-uy,-q
                    if q<.45: break
                    tx,ty = ux,uy; L.append((x,y))
                    if k>6 and np.hypot(x-x0,y-y0)<step*1.1: closed = True; break
                halves.append(L)
            P = (halves[1][::-1] if len(halves)>1 else [])+[(float(x0),float(y0))]+halves[0]
            if closed: P = [(float(x0),float(y0))]+halves[0][:-1]+[(float(x0),float(y0))]
            if (len(P)-1)*step<least*s+6: continue
            P = np.array(P); q = np.round(P).astype(int); mine[np.clip(q[:,1][:,None]+dy,0,h-1),np.clip(q[:,0][:,None]+dx,0,w-1)] = True; out.append((P,s*width,float(st[np.clip(q[:,1],0,h-1),np.clip(q[:,0],0,w-1)].mean()),closed))
        taken |= mine
    return out
def bosses(lum,mask,scales,hi=.10):      # round knobs: bright all round
    h,w = lum.shape; out = []; taken = np.zeros((h,w),bool)
    for s in scales:
        g = gauss(lum,s); gy,gx = np.gradient(g); gyy,gyx = np.gradient(gy); gxy,gxx = np.gradient(gx); m = (gxx+gyy)/2; d = np.sqrt(((gxx-gyy)/2)**2+((gxy+gyx)/2)**2); v = np.maximum(-(m+d),0)*s*s; r = max(1,int(s)); b = v.copy()
        for a in range(-r,r+1):
            for c in range(-r,r+1): b = np.maximum(b,np.roll(np.roll(v,a,0),c,1))
        for y,x in zip(*np.where((v>=b)&(v>hi)&mask&~taken)): out.append((float(x),float(y),s*1.3)); taken[max(0,int(y-2*s)):int(y+2*s),max(0,int(x-2*s)):int(x+2*s)] = True
    return out

# The same heads and hands with the points too close together to tell apart from across the room joined: middle.bin. Run after pieces.py: blender -b --python sculpts/middle.py
import numpy as np, gzip, json, os
H = os.path.dirname(os.path.abspath(__file__)); s = json.load(open(H+'/heads.json')); raw = gzip.decompress(open(H+'/heads.bin','rb').read()); n,t = s['points'],s['triangles']
q = np.frombuffer(raw,np.int16,n*12).reshape(n,12); T = np.frombuffer(raw,np.uint32,t*3,n*24).reshape(t,3); P = q[:,:3]/32767*2; K = q[:,11]; nz = np.sign(q[:,5]); N = np.c_[q[:,3:5]/32767,np.zeros(n)]; N[:,2] = nz*np.sqrt(np.maximum(1-N[:,0]**2-N[:,1]**2,0))
for cell in (.0034,.0042,.0050,.0060):
    c = np.where((K==1)|(K==4)|(K==2),cell*.6,cell)[:,None]; key = np.c_[np.floor(P/c).astype(int),np.abs(q[:,5]),K,np.round(q[:,10]/32767*8).astype(int),(N@np.array([.36,.48,.8])>0).astype(int)]
    _,first,inv = np.unique(key,axis=0,return_index=True,return_inverse=True); m = first[inv.ravel()][T]; m = m[(m[:,0]!=m[:,1])&(m[:,1]!=m[:,2])&(m[:,0]!=m[:,2])]; m = m[np.sort(np.unique(np.sort(m,1),axis=0,return_index=True)[1])]
    print('MIDDLE',cell,len(T),len(m),'points',len(np.unique(m)))
    if cell==.0042: open(H+'/middle.bin','wb').write(gzip.compress(m.astype(np.uint32).tobytes(),7))

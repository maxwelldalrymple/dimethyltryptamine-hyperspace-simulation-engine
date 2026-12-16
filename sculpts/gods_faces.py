# The stock of real faces every god is mixed from: the one scan, reshaped into twenty-four more people. blender -b --python gods_faces.py
# Same points in the same order as figures.bin. Out: faces.bin (how far every point lies from the first person, and its light), faces.json.
import sys, os, json, gzip, tempfile, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.argv = ['x']
import rig as G; S = G.S; m,R = S.mix,S.R
F = {'her':S.PEOPLE['her'],
 # women: girl, grown, old
 'girlA':m(.05,.34,R(.2,.1,.7),.30,1.1,eyes=.5,cheek=.2,nwide=-.3), 'girlB':m(.10,.36,R(.1,.8,.1),.30,1.1,eyes=.4,lip=.5),
 'westW':m(.05,.52,R(1.),.34,1.2,cheek=.6,greek=.7,narrow=.3), 'eastW':m(.05,.50,R(0.,0.,1.),.40,1.25,cheek=.6,oval=.6,slant=.3), 'southW':m(.05,.52,R(0.,1.),.30,1.2,cheek=.7,lip=.6,ulip=.6),
 'andesW':m(.12,.58,R(.2,.1,.7),.34,1.2,cheek=1.,hump=.6,nlong=.4), 'indiaW':m(.06,.48,R(.6,.25,.15),.30,1.2,eyes=.7,bow=.6,lip=.5,nlong=.2),
 'oldW':m(.15,.95,R(.7,.1,.2),.36,1.2,lined=1.,hollow=.9,nlong=.5,hump=.5), 'oldE':m(.2,.95,R(0.,.2,.8),.42,1.2,lined=1.,hollow=.5,cheek=.8), 'roundW':m(.1,.55,R(.2,.5,.3),.34,1.2,weight=.95,hollow=-1.,narrow=-.5,lip=.4),
 # men
 'boyA':m(.80,.34,R(.5,.1,.4),.26,1.1,eyes=.4), 'greekM':m(.97,.48,R(1.),.26,1.2,greek=1.,jaw=.6,chin=.4,cheek=.4), 'eastM':m(.95,.55,R(0.,0.,1.),.36,1.25,cheek=.7,long=.3), 'southM':m(1.,.60,R(0.,1.),.28,1.2,jaw=.8,brow=.3,nwide=.4,cheek=.5),
 'andesM':m(.97,.62,R(.15,.1,.75),.32,1.2,hump=1.,nlong=.6,cheek=1.,jaw=.4), 'indiaM':m(.9,.50,R(.6,.25,.15),.30,1.2,eyes=.5,lip=.4,nlong=.3), 'isleM':m(1.,.55,R(.1,.45,.45),.28,1.2,nwide=.8,jaw=1.,cwide=.7,lip=.4,weight=.7),
 'northM':m(1.,.72,R(1.),.24,1.2,brow=.6,browf=.4,cheek=.8,hollow=.6,nlong=.5,hump=.5,jaw=.7), 'oldM':m(.95,.98,R(.8,.1,.1),.34,1.2,lined=1.,hollow=1.,nlong=.6,hump=.4,long=.3), 'oldS':m(.95,.97,R(.1,.7,.2),.34,1.2,lined=1.,hollow=.8,cheek=1.),
 'fatM':m(.95,.60,R(.2,.2,.6),.38,1.2,weight=1.,hollow=-1.,narrow=-.8,cwide=.8),
 # the strange ones
 'grim':m(1.,.80,R(.5,.4,.1),.10,1.35,cheek=1.,hollow=1.,browf=.6,brow=.8,bangle=1.,jaw=1.,flare=1.,corners=-.8,hump=.6), 'gaunt':m(.6,.97,R(.6,.2,.2),.20,1.45,hollow=1.,cheek=1.,lined=1.,long=.8,narrow=.6,nlong=.3), 'elfin':m(.35,.42,R(.4,.1,.5),.20,1.35,eyes=1.,tri=1.,narrow=.5,slant=1.,elf=1.,ears=.6,chin=.4,cheek=.8)}
S.PEOPLE.clear(); S.PEOPLE.update(F); [S.DISP.setdefault(n,.034 if n in ('oldW','oldE','oldM','oldS','grim','gaunt','northM') else .018 if n[-1] in 'WAB' else .026) for n in F]
T = tempfile.mkdtemp(); G.HERE = T; G.bake(); D = json.load(open(T+'/figures.json')); raw = gzip.decompress(open(T+'/figures.bin','rb').read()); D0 = json.load(open(HERE+'/figures.json')); raw0 = gzip.decompress(open(HERE+'/figures.bin','rb').read())
get = lambda d,r,n: np.frombuffer(r,d['arrays'][n]['type'],int(np.prod(d['arrays'][n]['shape'])),d['arrays'][n]['at']).reshape(d['arrays'][n]['shape'])
a,b = get(D,raw,'pos_her'),get(D0,raw0,'pos_her'); assert a.shape==b.shape, (a.shape,b.shape); print('SAME PERSON off by',np.abs(a.astype(int)-b).max()/32767*6); assert (get(D,raw,'ids')==get(D0,raw0,'ids')).all()
out = []; names = [n for n in F if n!='her']
for n in names: out.append(np.clip(get(D,raw,'pos_'+n).astype(int)-b,-32767,32767).astype(np.int16).T.tobytes())
for n in names: out.append(get(D,raw,'lit_'+n).T.tobytes())
open(HERE+'/faces.bin','wb').write(gzip.compress(b''.join(out),7)); json.dump(dict(points=int(b.shape[0]),names=names,people={n:D['people'][n] for n in names}),open(HERE+'/faces.json','w')); print('FACES',len(names),os.path.getsize(HERE+'/faces.bin'))
import shutil; shutil.rmtree(T)

# A hundred real molecules with a meaning (owner, 2026-12-13). blender -b --python molecules.py
# Each is written in SMILES (the chemists' notation) with the formula it must have. The bonds are worked out, the atoms counted and compared, and the flat drawing made, with regular rings and 120 degree chains.
import numpy as np, json, os, re, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__))
# feeling | name | formula | SMILES | what it means
LIST = '''
rage|Noradrenaline|C8H11NO3|NCC(O)c1ccc(O)c(O)c1|the blood of a fight
rage|Testosterone|C19H28O2|CC12CCC3C(CCC4=CC(=O)CCC34C)C1CCC2O|drive and dominance
rage|Capsaicin|C18H27NO3|COc1cc(CNC(=O)CCCCC=CC(C)C)ccc1O|the burn of chilli, pure heat without fire
rage|TNT|C7H5N3O6|Cc1c(cc(cc1[N+](=O)[O-])[N+](=O)[O-])[N+](=O)[O-]|explosion
rage|Nitroglycerin|C3H5N3O9|O=[N+]([O-])OCC(CO[N+](=O)[O-])O[N+](=O)[O-]|explodes, and saves failing hearts
rage|Allyl isothiocyanate|C4H5NS|C=CCN=C=S|the sting of mustard
rage|Lactic acid|C3H6O3|CC(O)C(=O)O|muscles burning with effort
rage|Glutamate|C5H9NO4|NC(CCC(=O)O)C(=O)O|the brain's signal to fire
rage|Cantharidin|C10H12O4|CC12C3CCC(O3)C1(C)C(=O)OC2=O|Spanish fly, the blister beetle's weapon
rage|Nicotine|C10H14N2|CN1CCCC1c1cccnc1|tobacco's defence and its grip
rage|Histamine|C5H9N3|NCCc1c[nH]cn1|inflammation
fear|Adrenaline|C9H13NO3|CNCC(O)c1ccc(O)c(O)c1|fight or flight
fear|Cortisol|C21H30O5|CC12CCC(=O)C=C1CCC1C2C(O)CC2(C)C1CCC2(O)C(=O)CO|long fear
fear|Strychnine|C21H22N2O2|O=C1CC2OCC=C3CN4CCC56C4CC3C2C5N1c1ccccc16|the poison that locks every muscle
fear|Atropine|C17H23NO3|CN1C2CCC1CC(C2)OC(=O)C(CO)c1ccccc1|belladonna, wide black pupils
fear|Scopolamine|C17H21NO4|CN1C2CC(CC1C1OC12)OC(=O)C(CO)c1ccccc1|devil's breath, the witches' ointment
fear|Muscarine|C9H20NO2|CC1OC(C[N+](C)(C)C)CC1O|poison of the red toadstool
fear|Muscimol|C4H6N2O2|NCC1=CC(=O)NO1|the red toadstool's dream
fear|Thujone|C10H16O|CC(C)C12CC1C(C)C(=O)C2|absinthe, the green fairy
fear|Ketamine|C13H16ClNO|CNC1(CCCCC1=O)c1ccccc1Cl|leaving the body
fear|Colchicine|C22H25NO6|COc1cc2CCC(NC(C)=O)C3=CC(=O)C(OC)=CC=C3c2c(OC)c1OC|autumn crocus, medicine and poison
grief|Leu-enkephalin|C28H37N5O7|CC(C)CC(NC(=O)C(Cc1ccccc1)NC(=O)CNC(=O)CNC(=O)C(N)Cc1ccc(O)cc1)C(=O)O|the painkiller found in tears of sorrow
grief|Morphine|C17H19NO3|CN1CCC23C4Oc5c(O)ccc(CC1C2C=CC4O)c35|the poppy, named after the god of dreams
grief|Salicin|C13H18O7|OCc1ccccc1OC1OC(CO)C(O)C(O)C1O|the bark of the weeping willow
grief|Aspirin|C9H8O4|CC(=O)Oc1ccccc1C(=O)O|relief from pain
grief|Putrescine|C4H12N2|NCCCCN|the smell of death
grief|Cadaverine|C5H14N2|NCCCCCN|the smell of the dead
grief|Coniine|C8H17N|CCCC1CCCCN1|hemlock, the death of Socrates
grief|Digitoxigenin|C23H34O4|CC12CCC(O)CC1CCC1C2CCC2(C)C(CCC12O)C1=CC(=O)OC1|foxglove, it slows the heart
grief|Geosmin|C12H22O|CC1CCCC2(C)CCCCC12O|the smell of earth after rain
grief|Fluoxetine|C17H18F3NO|CNCCC(Oc1ccc(cc1)C(F)(F)F)c1ccccc1|the fight against sorrow
grief|Melatonin|C13H16N2O2|COc1ccc2[nH]cc(CCNC(C)=O)c2c1|darkness and sleep
grief|Boswellic acid|C30H48O3|CC1CCC2(C)CCC3(C)C(=CCC4C3(C)CCC3C(C)(C(=O)O)C(O)CCC43C)C2C1C|frankincense, burnt for the dead and the gods
joy|Dopamine|C8H11NO2|NCCc1ccc(O)c(O)c1|wanting and reward
joy|Serotonin|C10H12N2O|NCCc1c[nH]c2ccc(O)cc12|contentment
joy|Anandamide|C22H37NO2|CCCCCC=CCC=CCC=CCC=CCCCC(=O)NCCO|named after ananda, bliss
joy|Phenethylamine|C8H11N|NCCc1ccccc1|falling in love
joy|Theobromine|C7H8N4O2|Cn1cnc2c1c(=O)[nH]c(=O)n2C|chocolate, the food of the gods
joy|Vanillin|C8H8O3|COc1cc(C=O)ccc1O|vanilla
joy|Sucrose|C12H22O11|OCC1OC(OC2(CO)OC(CO)C(O)C2O)C(O)C(O)C1O|sweetness
joy|MDMA|C11H15NO2|CNC(C)Cc1ccc2OCOc2c1|empathy
joy|Cocaine|C17H21NO4|COC(=O)C1C(OC(=O)c2ccccc2)CC2CCC1N2C|the sacred leaf of the Incas, stolen fire
joy|THC|C21H30O2|CCCCCc1cc(O)c2C3C=C(C)CCC3C(C)(C)Oc2c1|hemp, laughter
joy|Cinnamaldehyde|C9H8O|O=CC=Cc1ccccc1|cinnamon
joy|Luciferin|C11H8N2O3S2|OC(=O)C1CSC(=N1)c1nc2ccc(O)cc2s1|the light of the firefly
joy|Bombykol|C16H30O|CCCC=CC=CCCCCCCCCCO|the silk moth's call, the first love scent ever found
any|DMT|C12H16N2|CN(C)CCc1c[nH]c2ccccc12|the spirit molecule, in plants, animals and us
any|5-MeO-DMT|C13H18N2O|COc1ccc2[nH]cc(CCN(C)C)c2c1|the toad, the white void
any|Psilocybin|C12H17N2O4P|CN(C)CCc1c[nH]c2cccc(OP(=O)(O)O)c12|the flesh of the gods
any|Psilocin|C12H16N2O|CN(C)CCc1c[nH]c2cccc(O)c12|what the mushroom becomes inside you
any|LSD|C20H25N3O|CCN(CC)C(=O)C1CN(C)C2Cc3c[nH]c4cccc(C2=C1)c34|the bicycle ride
any|Mescaline|C11H17NO3|COc1cc(CCN)cc(OC)c1OC|peyote, the oldest sacrament
any|2C-B|C10H14BrNO2|NCCc1cc(OC)c(Br)cc1OC|Shulgin's favourite child
any|Harmine|C13H12N2O|COc1ccc2c(c1)[nH]c1c(C)nccc12|the ayahuasca vine, once called telepathine
any|Ibogaine|C20H26N2O|CCC1CC2CC3C1N(C2)CCc1c3[nH]c2ccc(OC)cc12|the root that shows you your life
any|Salvinorin A|C23H28O8|COC(=O)C1CC(OC(C)=O)C(=O)C2C1(C)CCC1C2(C)CC(OC1=O)c1ccoc1|the diviner's sage
any|Cannabidiol|C21H30O2|CCCCCc1cc(O)c(C2C=C(C)CCC2C(C)=C)c(O)c1|hemp, stillness
any|GABA|C4H9NO2|NCCCC(=O)O|the brain's silence
any|Acetylcholine|C7H16NO2|CC(=O)OCC[N+](C)(C)C|memory and dreaming
any|Estradiol|C18H24O2|CC12CCC3c4ccc(O)cc4CCC3C1CCC2O|the feminine
any|Progesterone|C21H30O2|CC(=O)C1CCC2C3CCC4=CC(=O)CCC4(C)C3CCC12C|carrying life
any|Cholesterol|C27H46O|CC(C)CCCC(C)C1CCC2C3CC=C4CC(O)CCC4(C)C3CCC12C|the wall of every cell
any|Tryptophan|C11H12N2O2|NC(Cc1c[nH]c2ccccc12)C(=O)O|the mother of serotonin and DMT
any|Adenosine|C10H13N5O4|Nc1ncnc2c1ncn2C1OC(CO)C(O)C1O|tiredness, the weight of the day
any|ATP|C10H16N5O13P3|Nc1ncnc2c1ncn2C1OC(COP(=O)(O)OP(=O)(O)OP(=O)(O)O)C(O)C1O|the energy of all life
any|Thyroxine|C15H11I4NO4|NC(Cc1cc(I)c(Oc2cc(I)c(O)c(I)c2)c(I)c1)C(=O)O|the pace of the body
any|L-DOPA|C9H11NO4|NC(Cc1ccc(O)c(O)c1)C(=O)O|the awakening
any|Adenine|C5H5N5|Nc1ncnc2[nH]cnc12|the letter A of DNA
any|Guanine|C5H5N5O|Nc1nc2[nH]cnc2c(=O)[nH]1|the letter G of DNA
any|Cytosine|C4H5N3O|Nc1cc[nH]c(=O)n1|the letter C of DNA
any|Thymine|C5H6N2O2|Cc1c[nH]c(=O)[nH]c1=O|the letter T of DNA
any|Glucose|C6H12O6|OCC1OC(O)C(O)C(O)C1O|sunlight stored
any|Porphine|C20H14N4|c1cc2cc3ccc(cc4ccc(cc5ccc(cc1n2)[nH]5)n4)[nH]3|the ring inside blood and leaves
any|Retinal|C20H28O|CC1=C(C(C)(C)CCC1)C=CC(C)=CC=CC(C)=CC=O|the molecule that sees, in every eye
any|Beta-carotene|C40H56|CC1=C(C(C)(C)CCC1)C=CC(C)=CC=CC(C)=CC=CC=C(C)C=CC=C(C)C=CC1=C(C)CCCC1(C)C|the colour of autumn
any|Vitamin C|C6H8O6|OCC(O)C1OC(=O)C(O)=C1O|what sailors died without
any|Riboflavin|C17H20N4O6|Cc1cc2nc3c(=O)[nH]c(=O)nc-3n(CC(O)C(O)C(O)CO)c2cc1C|it glows yellow green
any|Folic acid|C19H19N7O6|Nc1nc2ncc(CNc3ccc(cc3)C(=O)NC(CCC(=O)O)C(=O)O)nc2c(=O)[nH]1|the making of new life
any|Vitamin D3|C27H44O|CC(C)CCCC(C)C1CCC2C1(C)CCCC2=CC=C1CC(O)CCC1=C|made in skin by the sun
any|Vitamin E|C29H50O2|CC(C)CCCC(C)CCCC(C)CCCC1(C)CCc2c(C)c(O)c(C)c(C)c2O1|the guardian of the cell
any|Thiamine|C12H17N4OS|Cc1ncc(C[n+]2csc(CCO)c2C)c(N)n1|the first vitamin
any|Citric acid|C6H8O7|OC(=O)CC(O)(CC(=O)O)C(=O)O|the wheel of life turns on it
any|Urea|CH4N2O|NC(N)=O|the first molecule of life made by hand
any|Glycine|C2H5NO2|NCC(=O)O|found in a comet's tail
any|Caffeine|C8H10N4O2|Cn1cnc2c1c(=O)n(C)c(=O)n2C|wakefulness
any|Theanine|C7H14N2O3|CCNC(=O)CCC(N)C(=O)O|the calm in tea, the monks' helper
any|Quinine|C20H24N2O2|COc1ccc2nccc(C(O)C3CC4CCN3CC4C=C)c2c1|the fever tree
any|Eugenol|C10H12O2|COc1cc(CC=C)ccc1O|clove, temple incense
any|Menthol|C10H20O|CC(C)C1CCC(C)CC1O|cold without ice
any|Camphor|C10H16O|CC1(C)C2CCC1(C)C(=O)C2|burnt before the gods of India, it leaves no ash
any|Curcumin|C21H20O6|COc1cc(C=CC(=O)CC(=O)C=Cc2ccc(O)c(OC)c2)ccc1O|the gold of turmeric, monks' robes
any|Resveratrol|C14H12O3|Oc1ccc(C=Cc2cc(O)cc(O)c2)cc1|wine
any|Catechin|C15H14O6|Oc1cc(O)c2CC(O)C(Oc2c1)c1ccc(O)c(O)c1|tea
any|Artemisinin|C15H22O5|CC1CCC2C(C)C(=O)OC3OC4(C)CCC1C23OO4|sweet wormwood, it broke malaria
any|Indigo|C16H10N2O2|O=C1C(Nc2ccccc12)=C1Nc2ccccc2C1=O|the blue of the ancients
any|Tyrian purple|C16H8Br2N2O2|O=C1C(Nc2cc(Br)ccc12)=C1Nc2cc(Br)ccc2C1=O|the purple of emperors
any|Linalool|C10H18O|CC(C)=CCCC(C)(O)C=C|lavender
any|Penicillin G|C16H18N2O4S|CC1(C)SC2C(NC(=O)Cc3ccccc3)C(=O)N2C1C(=O)O|the mould that saved millions
any|Benzene|C6H6|c1ccccc1|Kekule's dream of a snake biting its tail
any|Coronene|C24H12|c1cc2ccc3ccc4ccc5ccc6ccc1c1c2c3c4c5c61|found between the stars
'''.strip().split('\n')
def read(s):
    A, B, st, prev, ring, bo, i = [], [], [], None, {}, None, 0
    while i<len(s):
        c = s[i]
        if c=='(': st.append(prev); i += 1; continue
        if c==')': prev = st.pop(); i += 1; continue
        if c in '-=#': bo = {'-':1,'=':2,'#':3}[c]; i += 1; continue
        if c.isdigit():
            if c in ring: p,b = ring.pop(c); B.append([p,prev,bo or b]); bo = None
            else: ring[c] = (prev,bo); bo = None
            i += 1; continue
        if c=='[': j = s.index(']',i); m = re.fullmatch(r'([A-Z][a-z]?|[a-z])(H(\d?))?([+-]?)',s[i+1:j]); el,h,q = m[1],(int(m[3] or 1) if m[2] else 0),{'+':1,'-':-1,'':0}[m[4]]; i = j+1
        else: el = s[i:i+2] if s[i:i+2] in ('Cl','Br') else c; h,q = None,0; i += len(el)
        A.append(dict(el=el.capitalize(),ar=el.islower(),h=h,q=q))
        if prev is not None: B.append([prev,len(A)-1,bo])
        prev = len(A)-1; bo = None
    assert not ring and not st; return A,B
def rings(n,B):      # the smallest rings
    adj = [set() for _ in range(n)]; [(adj[a].add(b),adj[b].add(a)) for a,b,_ in B]; out = []
    cand = set()
    for a,b,_ in B:
        for x in range(n):      # shortest path a..x..b that does not use the bond itself
            def bfs(s,t,skip):
                P = {s:None}; Q = [s]
                for u in Q:
                    if u==t: break
                    for v in sorted(adj[u]):
                        if v not in P and {u,v}!=skip: P[v] = u; Q.append(v)
                if t not in P: return None
                r = [t]
                while P[r[-1]] is not None: r.append(P[r[-1]])
                return r
            p,q = bfs(a,x,{a,b}),bfs(b,x,{a,b})
            if p and q and len(set(p)&set(q))==1: r = p[::-1]+q[1:]; cand.add((len(r),tuple(sorted(r)),tuple(r)))
    need = len(B)-n+1; E = {frozenset(b[:2]):i for i,b in enumerate(B)}; basis = []; seen = set()
    for l,k,r in sorted(cand):
        if len(out)==need: break
        if k in seen: continue
        v = 0
        for i in range(l): v ^= 1<<E[frozenset((r[i],r[(i+1)%l]))]
        w = v
        for b in basis: w = min(w,w^b)
        if w: basis.append(w); basis.sort(reverse=True); out.append(list(r)); seen.add(k)
    return out
def finish(A,B):      # which ring bonds are double, and how many hydrogens
    n = len(A); R = rings(n,B); VAL = dict(C=4,N=3,O=2,S=2,P=5,F=1,Cl=1,Br=1,I=1); inr = {frozenset((r[i],r[(i+1)%len(r)])) for r in R for i in range(len(r))}; deg = Counter(); ex = Counter()
    for b in B: deg[b[0]] += 1; deg[b[1]] += 1; ex[b[0]] += (b[2] or 1)-1; ex[b[1]] += (b[2] or 1)-1
    need = {i for i,a in enumerate(A) if a['ar'] and not ex[i] and not (a['h'] or a['el'] in 'OS' or (a['el']=='N' and deg[i]==3 and a['q']==0))}; cand = [b for b in B if b[2] is None and b[0] in need and b[1] in need and frozenset(b[:2]) in inr]
    nb = {i:[b for b in cand if i in b[:2]] for i in need}
    def match(left):
        if not left: return []
        i = min(left,key=lambda i:sum(b[0] in left and b[1] in left for b in nb[i]))
        for b in nb[i]:
            if b[0] in left and b[1] in left:
                m = match(left-{b[0],b[1]})
                if m is not None: return [b]+m
        return None
    m = match(frozenset(need)); assert m is not None,'no way to place the double bonds'
    for b in m: b[2] = 2
    for b in B: b[2] = b[2] or 1
    s = Counter(); [s.update({b[0]:b[2],b[1]:b[2]}) for b in B]; f = Counter()
    for i,a in enumerate(A):
        f[a['el']] += 1; v = VAL[a['el']]+(a['q'] if a['el']=='N' else -1 if a['q']<0 else 0); h = a['h'] if a['h'] is not None else v-s[i]
        if a['el']!='H' and a['h'] is None and a['q']==0: assert h>=0,('valence',i,a,s[i])
        if a['h'] is not None or a['q']: assert v-s[i]==(a['h'] or 0),('charge',i,a,s[i])
        f['H'] += max(h,0)
    return R,f
def draw(A,B,R,seed=0):      # the flat drawing: every distance that chemistry fixes, and nothing on top of anything else
    n = len(A); rng = np.random.default_rng(seed); G = np.full((n,n),99.); np.fill_diagonal(G,0)
    for a,b,_ in B: G[a,b] = G[b,a] = 1
    for k in range(n): G = np.minimum(G,G[:,k,None]+G[None,k])
    want = {}; hard = {}
    for r in [r for r in R if len(r)<9]:      # a ring of rings (porphine) finds its own shape
        L = len(r); rad = .5/np.sin(np.pi/L)
        for i in range(L):
            for j in range(i+1,L): k = tuple(sorted((r[i],r[j]))); hard.setdefault(k,[]).append(2*rad*np.sin(np.pi*min(j-i,L-j+i)/L))
    adj = [[] for _ in range(n)]; [(adj[a].append(b),adj[b].append(a)) for a,b,_ in B]; inR = [set(i for i,r in enumerate(R) if a in r and len(r)<9) for a in range(n)]
    I,J = np.triu_indices(n,1); D = np.zeros(len(I)); W = np.zeros(len(I)); far = np.zeros(len(I))
    for k,(i,j) in enumerate(zip(I,J)):
        g = G[i,j]
        if (i,j) in hard: D[k] = np.mean(hard[i,j]); W[k] = 6 if g==1 else 3
        elif g==1: D[k] = 1; W[k] = 6
        elif g==2:
            m = [x for x in adj[i] if x in adj[j]][0]; d = len(adj[m])
            if d<=3: 
                sh = [len(R[r]) for r in inR[m]]; D[k] = 1.732 if not sh else 2*np.sin((np.pi-np.pi*(1-2/sh[0])/2)/2) if len(sh)==1 else 2*np.sin(np.pi*(2-sum(1-2/x for x in sh[:2]))/2); W[k] = 2
            else: far[k] = 1.36
        elif g==3: far[k] = 2.60 if not (inR[i]&inR[j]) else 1.5; 
        else: far[k] = 2.0
    best = None
    for tr in range(60):
        X = rng.normal(size=(n,2))*.1; U = G**.92*.86; w0 = 1/np.maximum(G,1)**2; np.fill_diagonal(w0,0)
        X = rng.normal(size=(n,2))*np.sqrt(n)
        for _ in range(250):      # first unfold it as a whole
            d = X[:,None]-X[None]; l = np.linalg.norm(d,axis=2)+1e-6; X = X-((w0*(1-U/l))[:,:,None]*d).sum(1)/w0.sum(1)[:,None]
            if _<120 : X += rng.normal(size=X.shape)*.25*(1-_/120)
        V = np.zeros_like(X); wt = np.where(W>0,W,0)
        for it in range(900):
            d = X[I]-X[J]; l = np.linalg.norm(d,axis=1)+1e-6; f = W*(l-D); short = (far>0)&(l<far); soft = np.where((G[I,J]==3),.25,.9); f = np.where(short,f+soft*(l-far),f); F = (f/l)[:,None]*d; g = np.zeros_like(X); np.add.at(g,I,F); np.add.at(g,J,-F); V = V*.86-g*.035; X = X+np.clip(V,-.3,.3)
        d = np.linalg.norm(X[I]-X[J],axis=1); e = (W*(d-D)**2).sum()+(np.where((far>0)&(d<far),np.where(G[I,J]==3,.12,1.6)*(d-far)**2,0)).sum(); cross = 0
        for x in range(len(B)):
            for y in range(x):
                a,b,c,q = B[x][0],B[x][1],B[y][0],B[y][1]
                if len({a,b,c,q})==4:
                    o = lambda p,q_,r: np.cross(np.append(X[q_]-X[p],0),np.append(X[r]-X[p],0))[2]
                    cross += o(a,b,c)*o(a,b,q)<0 and o(c,q,a)*o(c,q,b)<0
        e += cross*1.2
        if best is None or e<best[0]-1e-4: best = (e,X.copy(),cross)
        if best[0]<.02 and tr>3: break
    e,X,cross = best; X = X-X.mean(0); u,s,v = np.linalg.svd(X); X = X@v.T; return X-(X.max(0)+X.min(0))/2,e,cross
def porphine(A,B,R):      # four leaves and a perfect square: worked out, not searched for
    n = len(A); adj = [[] for _ in range(n)]; [(adj[a].append(b),adj[b].append(a)) for a,b,_ in B]; five = [r for r in R if len(r)==5]; X = np.zeros((n,2)); at = {i:k for k,r in enumerate(five) for i in r}; leaf = 0; came = None; r0 = 1.76-.279
    for turn in range(4):
        r = five[leaf]; N = [i for i in r if A[i]['el']=='N'][0]; al = [i for i in adj[N]]; first = came if came in al else al[0]; last = [i for i in al if i!=first][0]; be = lambda a: [i for i in adj[a] if i in r and i!=N][0]; th = -turn*np.pi/2; rot = lambda x,y: np.array([x*np.cos(th)-y*np.sin(th),x*np.sin(th)+y*np.cos(th)])
        X[N] = rot(0,r0); X[first] = rot(-.809,r0+.588); X[last] = rot(.809,r0+.588); X[be(first)] = rot(-.5,r0+1.539); X[be(last)] = rot(.5,r0+1.539); meso = [i for i in adj[last] if i not in at][0]; X[meso] = rot(1.76,1.76); came = [i for i in adj[meso] if i!=last][0]; leaf = at[came]
    for a,b,_ in B: assert abs(np.linalg.norm(X[a]-X[b])-1)<.01
    return X,0.,0
if __name__=='__main__':
    out = []; names = set(); bad = 0; part = [int(x) for x in sys.argv[-1].split('/')] if '/' in sys.argv[-1] else [0,1]
    print('MOL count',len(LIST))
    for k,l in enumerate(LIST):
        mood,name,formula,smiles,why = l.split('|'); assert name not in names; names.add(name)
        try: A,B = read(smiles); R,f = finish(A,B)
        except Exception as x: print('MOL BAD',name,repr(x)); bad += 1; continue
        F = Counter({a:int(b or 1) for a,b in re.findall(r'([A-Z][a-z]?)(\d*)',formula)})
        if +f!=+F: print('MOL BAD',name,'is',dict(f),'must be',formula); bad += 1; continue
        if k%part[1]!=part[0] or 'check' in sys.argv: continue
        X,e,cross = porphine(A,B,R) if name=='Porphine' else draw(A,B,R); out.append(dict(k=k,mood=mood,name=name,formula=formula,why=why,atoms=[[round(float(x),3),round(float(y),3),a['el']] for (x,y),a in zip(X,A)],bonds=B,rings=R,strain=round(float(e),2),cross=int(cross)))
    print('MOL bad',bad,flush=True)
    if 'check' not in sys.argv: json.dump(out,open(os.environ.get('OUT',H)+'/molecules-%d.json'%part[0],'w')); print('MOL strained',[(m['name'],m['strain'],m['cross']) for m in out if m['strain']>.5 or m['cross']])

"""Turn board.jpg into a hex grid of territories for the 3D tracker.
Usage: python3 seg.py [hex_pitch_px]  -> writes grid.json and preview.png next to this file."""
import sys, os, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw
from collections import deque
sys.path.insert(0,HERE)
from terr import T, SPHERES
im=np.asarray(Image.open(os.path.join(HERE,'..','..','board.jpg')).convert('RGB')).astype(float)
H,W,_=im.shape
P=float(sys.argv[1]) if len(sys.argv)>1 else 5.0
dy=P*np.sqrt(3)/2
rows=int(H/dy); cols=int(W/P)
def center(c,r): return (c*P+P/2+(P/2 if r%2 else 0), r*dy+dy/2)
def lab(rgb):
    rgb=np.asarray(rgb,float)/255; rgb=np.where(rgb>0.04045,((rgb+0.055)/1.055)**2.4,rgb/12.92)
    M=np.array([[0.4124,0.3576,0.1805],[0.2126,0.7152,0.0722],[0.0193,0.1192,0.9505]])
    xyz=rgb@M.T/np.array([0.9505,1,1.089]); f=np.where(xyz>0.008856,np.cbrt(xyz),7.787*xyz+16/116)
    return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
# sample
col=np.zeros((rows,cols,3)); 
for r in range(rows):
    for c in range(cols):
        x,y=center(c,r); x0,x1=int(max(0,x-2)),int(min(W,x+3)); y0,y1=int(max(0,y-2)),int(min(H,y+3))
        col[r,c]=np.median(im[y0:y1,x0:x1].reshape(-1,3),0)
mx=col.max(2); mn=col.min(2); sat=mx-mn; br=col.mean(2)
WATER,NEUT,UNK=-1,-2,-3
cls=np.full((rows,cols),WATER)
colored=(sat>=14)&(br>58)
cls[colored]=0
cls[(~colored)&(br>150)&(br<=222)]=NEUT
cls[(~colored)&(br>222)]=UNK
cls[(~colored)&(br>95)&(br<=150)]=UNK  # mid tones: text halo / label box
# neighbours
def nb(c,r):
    if r%2: d=[(1,0),(-1,0),(0,-1),(1,-1),(0,1),(1,1)]
    else: d=[(1,0),(-1,0),(-1,-1),(0,-1),(-1,1),(0,1)]
    for dc,dr in d:
        cc,rr=c+dc,r+dr
        if 0<=cc<cols and 0<=rr<rows: yield cc,rr
def comps(mask):
    seen=np.zeros_like(mask,bool); out=[]
    for r in range(rows):
        for c in range(cols):
            if mask[r,c] and not seen[r,c]:
                q=[(c,r)]; seen[r,c]=1; i=0
                while i<len(q):
                    for cc,rr in nb(*q[i]):
                        if mask[rr,cc] and not seen[rr,cc]: seen[rr,cc]=1; q.append((cc,rr))
                    i+=1
                out.append(q)
    return out
# small enclosed water holes (label boxes) -> UNK
for comp in comps(cls==WATER):
    if len(comp)<int(40*(5/P)**2):
        border=set()
        for c,r in comp:
            for cc,rr in nb(c,r):
                if cls[rr,cc]!=WATER: border.add(cls[rr,cc]!=WATER)
        land_nb=sum(1 for c,r in comp for cc,rr in nb(c,r) if cls[rr,cc]!=WATER)
        tot=sum(1 for c,r in comp for cc,rr in nb(c,r))
        if land_nb>0.25*len(comp): 
            for c,r in comp: cls[r,c]=UNK
# small neutral comps -> UNK
for comp in comps(cls==NEUT):
    if len(comp)<int(30*(5/P)**2):
        for c,r in comp: cls[r,c]=UNK
# small UNK comps not touching colored -> water (dashed lines in sea)
for comp in comps(cls==UNK):
    if not any(cls[rr,cc]==0 or cls[rr,cc]==NEUT for c,r in comp for cc,rr in nb(c,r)):
        for c,r in comp: cls[r,c]=WATER
# sphere colours
seeds=np.array([[t[3],t[4]] for t in T],float); tsph=np.array([t[2] for t in T])
L=lab(col)
sphcol=[]
for s in range(len(SPHERES)):
    pts=[]
    for i in np.where(tsph==s)[0]:
        x,y=seeds[i]
        for r in range(rows):
            for c in range(cols):
                cx,cy=center(c,r)
                if cls[r,c]==0 and (cx-x)**2+(cy-y)**2<16**2: pts.append(L[r,c])
    sphcol.append(np.median(pts,0))
sphcol=np.array(sphcol)
# assign sphere to coloured cells
sph=np.full((rows,cols),-1)
for r in range(rows):
    for c in range(cols):
        if cls[r,c]!=0: continue
        x,y=center(c,r)
        d=np.hypot(seeds[:,0]-x,seeds[:,1]-y)
        best=None
        for s in range(len(SPHERES)):
            ds=d[tsph==s].min()
            if ds>130: continue
            cd=np.linalg.norm(L[r,c]-sphcol[s])
            score=cd+0.35*ds
            if best is None or score<best[0]: best=(score,s)
        if best: sph[r,c]=best[1]
        else: cls[r,c]=WATER
# UNK -> nearest coloured via BFS
q=deque((c,r) for r in range(rows) for c in range(cols) if sph[r,c]>=0)
while q:
    c,r=q.popleft()
    for cc,rr in nb(c,r):
        if cls[rr,cc]==UNK and sph[rr,cc]<0:
            sph[rr,cc]=sph[r,c]; q.append((cc,rr))
# territory within sphere: geodesic BFS from seeds
ter=np.full((rows,cols),-1); dist=np.full((rows,cols),1e9)
import heapq
h=[]
for i,(x,y) in enumerate(seeds):
    best=None
    for r in range(rows):
        for c in range(cols):
            if sph[r,c]==tsph[i]:
                cx,cy=center(c,r); dd=(cx-x)**2+(cy-y)**2
                if best is None or dd<best[0]: best=(dd,c,r)
    _,c,r=best; heapq.heappush(h,(0.0,c,r,i))
while h:
    d0,c,r,i=heapq.heappop(h)
    if ter[r,c]>=0: continue
    ter[r,c]=i
    for cc,rr in nb(c,r):
        if sph[rr,cc]==tsph[i] and ter[rr,cc]<0:
            heapq.heappush(h,(d0+1,cc,rr,i))
# unreached sphere cells -> nearest seed of same sphere (euclid)
for r in range(rows):
    for c in range(cols):
        if sph[r,c]>=0 and ter[r,c]<0:
            x,y=center(c,r); idx=np.where(tsph==sph[r,c])[0]
            ter[r,c]=idx[np.argmin(np.hypot(seeds[idx,0]-x,seeds[idx,1]-y))]
ter[cls==NEUT]=len(T)  # neutral
# drop stray components
for i in range(len(T)+1):
    for comp in comps(ter==i):
        if i==len(T):
            if len(comp)<12:
                for c,r in comp: ter[r,c]=-1
            continue
        x,y=seeds[i]
        md=min(np.hypot(center(c,r)[0]-x,center(c,r)[1]-y) for c,r in comp)
        if len(comp)<5 or md>70:
            for c,r in comp: ter[r,c]=-1
# mask legend art
for r in range(rows):
    for c in range(cols):
        x,y=center(c,r)
        if (x<52 and 225<y<305) or (x<125 and y>300): ter[r,c]=-1
# fill small holes with majority neighbour
from collections import Counter
for _ in range(2):
    for comp in comps(ter==-1):
        if len(comp)<=6:
            cnt=Counter(ter[rr,cc] for c,r in comp for cc,rr in nb(c,r) if ter[rr,cc]>=0)
            if cnt and sum(cnt.values())>=3*len(comp):
                v=cnt.most_common(1)[0][0]
                for c,r in comp: ter[r,c]=v
# encode
ALPH="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%&()*+,-/:;<=>?@[]^_{|}~"
rowsS=[''.join('.' if ter[r,c]<0 else ALPH[ter[r,c]] for c in range(cols)) for r in range(rows)]
json.dump({'P':P,'cols':cols,'rows':rows,'grid':rowsS,'alph':ALPH},open(os.path.join(HERE,'grid.json'),'w'))
# preview
rnd=np.random.RandomState(3); pal=rnd.randint(40,255,(len(T)+1,3)); pal[len(T)]=(200,200,200)
out=Image.new('RGB',(W*2,H*2),(30,30,30)); d=ImageDraw.Draw(out)
for r in range(rows):
    for c in range(cols):
        if ter[r,c]>=0:
            x,y=center(c,r); d.ellipse([2*x-P,2*y-P,2*x+P,2*y+P],fill=tuple(int(v) for v in pal[ter[r,c]]))
for i,(x,y) in enumerate(seeds): d.text((2*x-10,2*y-5),T[i][1][:10],fill=(255,255,255))
out.save(os.path.join(HERE,'preview.png'))
print(rows,cols,(ter>=0).sum())
sc=[]
for s in range(len(SPHERES)):
    m=(sph==s)&(cls==0)
    sc.append('#%02x%02x%02x'%tuple(int(v) for v in np.median(col[m],0)))
d=json.load(open(os.path.join(HERE,'grid.json'))); d['sphereColors']=sc
d['terr']=[list(t) for t in T]; d['spheres']=SPHERES
json.dump(d,open(os.path.join(HERE,'grid.json'),'w'),separators=(',',':'))
print(sc)

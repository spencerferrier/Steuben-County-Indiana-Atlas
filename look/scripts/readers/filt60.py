# drop lettering, boundary dashes and quarry marks: compare each symbol with the whole piece of ink it belongs to
import sys,numpy as np,cv2
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
n=sys.argv[1]; im=np.asarray(Image.open(f'u60/{n}.ppm')); black=(im.max(2)<118).astype(np.uint8); b=np.load(f'u60/{n}.npz')['bld']
m,lab,st,_=cv2.connectedComponentsWithStats(black,connectivity=8); red=((im[:,:,0].astype(int)-im[:,:,1])>70).astype(np.uint8)
rows=[]
for x,y,l,s,t,r,w in b:
    X,Y=int(round(x)),int(round(y)); q=lab[max(0,Y-2):Y+3,max(0,X-2):X+3]; k=np.bincount(q[q>0]).argmax() if (q>0).any() else 0
    bx,by,bw,bh,a=st[k] if k else (0,0,0,0,0); rd=red[Y-9:Y+10,X-9:X+10].mean()
    rows.append((k,bw,bh,a,l*s,rd))
R=np.array(rows,float); cnt=np.bincount(R[:,0].astype(int)); same=cnt[R[:,0].astype(int)]
l,s=b[:,2],b[:,3]; big=np.maximum(R[:,1],R[:,2]); ratio=R[:,3]/(R[:,4]*same)
road=big>70                         # touches a road or boundary line
solo=~road
why=np.zeros(len(b),int)
why[solo&(same==1)&(big>l+5.5)]=1    # part of a letter: the ink runs on past the square
why[solo&(same>1)&(ratio>1.75)]=1
why[(s<5.6)&(l/s>1.5)]=2            # dash
why[(solo)&(l/s>3)&(s<8)]=2
why[(road)&((s<6.2)|(b[:,5]>.30))]=3
why[(R[:,5]>.22)]=4                 # black over a red road or land line
why[(l<5.8)]=5
np.save(f'u60/{n}-why.npy',why); print(n,len(b),'l pct',np.percentile(b[why==0,2],[5,50,95]).round(1),'kept',(why==0).sum(),np.bincount(why,minlength=6))

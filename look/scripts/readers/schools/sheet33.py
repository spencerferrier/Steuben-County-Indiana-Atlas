import sys,json,numpy as np; W='/home/user/steuben/work/'; sys.path[:0]=[W+'s1933',W]
import os; os.chdir(W+'s1933')
from loc33 import *; W='/home/user/steuben/work/'
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
A=json.load(open(W+'sch/s12.json')); m=Image.open(W+'s1933/map.png').convert('RGB')
L=np.array([a['xy'] for a in A],float); P=fwd(L+shift(L)+[CX,CY])
json.dump(P.round(1).tolist(),open(W+'sch/p33.json','w'))
S='/tmp/claude-0/s/753154322642/scratchpad/sch/'
n=20
for k in range(0,len(A),n):
    o=Image.new('RGB',(5*400,4*400),'white'); d=ImageDraw.Draw(o)
    for j,a in enumerate(A[k:k+n]):
        x,y=P[k+j]; r=44; c=m.crop((int(x-r),int(y-r),int(x+r),int(y+r))).resize((390,390),3); X,Y=j%5*400,j//5*400; o.paste(c,(X,Y))
        d.rectangle((X,Y,X+150,Y+15),fill='white'); d.text((X+3,Y+1),f"{k+j} {a['twp']} {a['sec']}",fill='red')
        for u,v in((195,0),(195,376),(0,195),(376,195)): d.line((X+u,Y+v,X+u+(14 if v==195 else 0),Y+v+(0 if v==195 else 14)),fill='red',width=3)
    o.save(S+f'c33_{k//n}.png')
print(np.linalg.norm(np.array(P[0])-P[1])/np.linalg.norm(L[0]-L[1]))

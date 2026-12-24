"""Find the solid cottage squares on each blueprint. Upscale so a square is about 12 px, open with a square, take compact blobs."""
import json,sys,numpy as np,cv2,warnings; warnings.filterwarnings('ignore')
from align import IMG,S
BOX={'gage':(30,30,965,835),'george':(50,70,975,1140),'crooked':(420,440,960,790),'james':(120,150,1700,3250)}
UP={'gage':3,'george':3,'crooked':4,'james':3}
def det(n,sq,th,amin,amax):
    im=cv2.imread(IMG[n]); u=UP[n]; g=im[...,2].astype(np.float32); g-=cv2.medianBlur(im[...,2],0*2+61).astype(np.float32)
    G=cv2.resize(g,None,fx=u,fy=u,interpolation=cv2.INTER_CUBIC); er=cv2.erode(G,np.ones((sq,sq)))
    b=(er>th).astype(np.uint8); n_,lab,st,ce=cv2.connectedComponentsWithStats(b,connectivity=8); out=[]
    x0,y0,x1,y1=[v*u for v in BOX[n]]
    for i in range(1,n_):
        x,y=ce[i]; w,h,a=st[i,2:5]
        if not(x0<x<x1 and y0<y<y1): continue
        if amin<=a<=amax and max(w,h)<=2.6*max(3,min(w,h)): out.append((round(x/u,1),round(y/u,1),int(w+sq-1),int(h+sq-1),int(a)))
    return im,out
def show(n,im,o,boxes,z):
    for j,(a,b,c,d) in enumerate(boxes):
        t=cv2.resize(im[b:d,a:c],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC)
        for x,y,*_ in o:
            if a<x<c and b<y<d: cv2.circle(t,(int((x-a)*z),int((y-b)*z)),int(3.2*z if n!='james' else 11*z),(0,60,255),1)
        cv2.imwrite(S+f'{n}_d{j}.png',t)
if __name__=='__main__':
    im,o=det('gage',9,55,2,60); print('gage',len(o)); json.dump(o,open('gage_raw.json','w')); show('gage',im,o,[(40,30,560,330),(400,30,940,460),(270,540,960,850)],3)
    im,o=det('george',8,40,2,60); print('george',len(o)); json.dump(o,open('george_raw.json','w')); show('george',im,o,[(680,350,870,840),(130,330,480,480),(200,900,560,1010)],4)

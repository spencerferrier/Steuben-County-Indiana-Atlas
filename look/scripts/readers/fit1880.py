from georef import *
import sys
def solve(name):
    f=Fit(name); a=f.R.astype(np.float32); dark=np.clip((150-a)/150,0,1)
    # long straight lines only: average darkness along each axis, so lettering and houses fade
    from scipy.ndimage import uniform_filter1d, gaussian_filter
    H=uniform_filter1d(dark,61,axis=1); V=uniform_filter1d(dark,61,axis=0)
    E=[(f.N[p],f.N[q],p[0]==q[0]) for p,q in f.edges]
    t=np.linspace(.04,.96,40)[:,None]
    S=np.concatenate([p*(1-t)+q*t for p,q,_ in E]); ew=np.repeat([h for *_,h in E],40)
    rot=name in('scott','york')          # these two are printed with north at the left
    horiz=ew^rot
    Bs=basis(f.n(S),2); B=np.vstack([f.B0,np.zeros((4,2))])
    reg=np.array([0,.0,0,.6,1,1,1.6,1.6])[:,None]
    for sig,tol in((14,1e-3),(8,1e-3),(4,1e-4),(2,1e-5)):
        Hs=gaussian_filter(H,(sig,1)); Vs=gaussian_filter(V,(1,sig)); m=max(np.percentile(Hs,99.5),np.percentile(Vs,99.5))
        B1=B.copy()
        def res(x):
            q=x.reshape(8,2); p=Bs@q; c=[p[:,1],p[:,0]]
            v=np.where(horiz,map_coordinates(Hs,c,order=1,mode='nearest'),map_coordinates(Vs,c,order=1,mode='nearest'))/m
            return np.concatenate([1-np.clip(v,0,1),(reg*(q-B1)).ravel()*.04])
        B=least_squares(res,B.ravel(),x_scale=np.tile([1.],16),diff_step=1e-3,max_nfev=60).x.reshape(8,2)
    f.B=B
    # residual: distance from each edge's mid-part to the nearest strong line across it
    out=[]
    for k,(p,q,h) in enumerate(E):
        P=(Bs@B)[k*40:(k+1)*40]; prof=[]
        for d in range(-22,23):
            c=[P[:,1]+(d if horiz[k*40] else 0),P[:,0]+(0 if horiz[k*40] else d)]; prof.append(map_coordinates(dark,c,order=1).mean())
        prof=np.array(prof); j=prof.argmax(); out.append((j-22,prof[j]))
    out=np.array(out); pxm=np.linalg.norm(f.px([f.o+[1000,0]])-f.px([f.o]))/1000
    good=out[:,1]>.45; f.pxm=pxm
    return f,out,good
if __name__=='__main__':
    n=sys.argv[1]; f,o,g=solve(n); np.savez(f'fit/{n}.npz',B=f.B,o=f.o)
    print(n,'px/m',round(f.pxm,4),'edges',len(o),'clear',g.sum(),'rms m',round(np.sqrt((o[g,0]**2).mean())/f.pxm,1),'max',np.abs(o[g,0]).max()/f.pxm)
    im=Image.fromarray(f.R).convert('RGB'); d=ImageDraw.Draw(im)
    for a,b in f.edges:
        p,q=f.px([f.N[a],f.N[b]]); d.line([tuple(p),tuple(q)],fill=(255,0,0),width=2)
    im.resize((im.width//3,im.height//3)).save(f'fit/{n}.png')

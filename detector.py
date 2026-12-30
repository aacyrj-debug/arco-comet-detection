import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from itertools import groupby
def align(cube,centers):
 delta=centers[0]-centers
 assert np.max(abs(delta))<3
 return np.array([nd.shift(a,d[::-1],order=1) if np.any(d) else a for a,d in zip(cube,delta)]),delta
def peaks(a,mask,advanced):
 g=nd.gaussian_filter
 b=g(a,1.25)
 if advanced:b-=g(a,4)
 v=b[mask]
 m=np.median(v);s=max(1e-6,1.4826*np.median(abs(v-m)))
 z=(b-m)/s
 if advanced:
  local=nd.uniform_filter(np.clip(z,-4,4)**2,31)
  z/=np.maximum(.5,np.sqrt(np.maximum(0,local)))
 z[~mask]=0
 y,x=np.where((nd.maximum_filter(z,5)==z)&(z>=(3.25 if advanced else 5)))
 order=np.argsort(-z[y,x])[:400]
 return z,np.c_[x[order],y[order]]
def track(p,t,z):
 trees=[cKDTree(a) for a in p];out=[]
 for i in range(len(t)-4):
  j=i+4
  if np.diff(t[i:j+1]).max()>3.6:continue
  a,b=np.array(trees[i].sparse_distance_matrix(trees[j],min(210,36*(t[j]-t[i])),output_type='coo_matrix').nonzero())
  x=p[i][a];v=(p[j][b]-x)/(t[j]-t[i])
  keep=np.linalg.norm(v,axis=1)>=6
  x,v=x[keep],v[keep]
  n=np.zeros(len(v))
  for k in range(i+1,j):n+=trees[k].query(x+v*(t[k]-t[i]),distance_upper_bound=2.9)[0]<2.9
  for r in np.where(n>=2)[0]:
   ids=np.arange(max(0,i-2),min(len(t),j+3))
   model=np.array([v[r],x[r]-v[r]*t[i]])
   for _ in range(2):
    pts=[]
    for k in ids:
     d,q=trees[k].query(t[k]*model[0]+model[1])
     if d<3:
      u,w=p[k][q];pts.append([int(k),int(u),int(w),round(float(z[k][w,u]),2)])
    if len(pts)<5:break
    P=np.array(pts);T=t[P[:,0].astype(int)]
    model=np.polyfit(T,P[:,1:3],1)
   if len(pts)<5:continue
   err=np.linalg.norm(P[:,1:3]-T[:,None]*model[0]-model[1],axis=1)
   rms=float(np.mean(err**2)**.5)
   run=1;best=1
   for k in range(1,len(T)):
    run=run+1 if P[k,0]-P[k-1,0]==1 and T[k]-T[k-1]<2.6 else 1
    best=max(run,best)
   if rms<=1.65 and best>=5 and np.median(P[:,3])>=4.3 and 6<=np.linalg.norm(model[0])<=36:
    out.append(dict(points=pts,run=best,rms=round(rms,3),velocity=model[0].round(4).tolist(),score=round(float(np.median(P[:,3])),2)))
 final=[];seen=set()
 for a in sorted(out,key=lambda o:(o['run'],len(o['points']),o['score'],-o['rms']),reverse=True):
  keys={tuple(b[:3]) for b in a['points']}
  if len(keys&seen)>=2:continue
  seen|=keys;final.append(a)
 return final
def detect(cube,t,centers,advanced):
 c,d=align(cube,centers)
 y,x=np.indices(c.shape[1:]);r=np.hypot(x-centers[0,0],y-centers[0,1])
 mask=(r>174)&(r<535)&(x>6)&(y>6)&(x<1017)&(y<1017)
 bg=np.median(c,axis=0) if advanced else None
 zs=[];p=[]
 for k,a in enumerate(c):
  diff=a-bg if advanced else a-c[max(0,k-1)]
  z,q=peaks(diff,mask & (a>0),advanced);zs.append(z);p.append(q)
 result=track(p,t,zs)
 for a in result:
  cut=[]
  for k,u,w,s in a['points']:
   cut.append(zs[k][w-5:w+6,u-5:u+6])
  a['stack']=np.median(cut,axis=0).round(2).tolist()
 return result,zs,d

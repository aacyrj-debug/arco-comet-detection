import numpy as np
from scipy import ndimage as nd
import detector as old
def geometry(a,h):
 y,x=np.ogrid[:1024,:1024];dx=x-(float(h['CRPIX1'])-1);dy=y-(float(h['CRPIX2'])-1)
 r2=dx**2+dy**2
 scale=abs(float(h['CDELT1']))
 assert h['DETECTOR']=='C2' and 11<scale<13
 good=(a>0)&np.isfinite(a)&(x>=5)&(x<1019)&(y>=5)&(y<1019)
 edge=nd.uniform_filter(a,7)
 floor0=np.median(a[470:550,470:550])
 # Vignetted corners and very dark pylon core only
 corners=(r2>620**2)&(edge<floor0*1.075)
 pylon=(dx<0)&(dy<0)&(abs(dx-dy)<36)&(edge<floor0*2.4)
 return good,good&(r2>(2023/scale)**2)&~corners&~pylon
def maxima(z,m):
 y,x=np.where((nd.maximum_filter(z,5)==z)&(z>=3.25)&m)
 idx=np.argsort(-z[y,x])[:400]
 return np.c_[x[idx],y[idx]]
def shape(a,zs,t):
 p=np.array(a['points']);ids=p[:,0].astype(int);v=np.array(a['velocity'])
 xy=p[:,1:3];b=np.mean(xy-t[ids,None]*v,axis=0)
 yy,xx=np.mgrid[-5:6,-5:6]
 def cut(k):
  x,y=b+v*t[k]
  return nd.map_coordinates(zs[k],[yy+y,xx+x],order=1)
 stack=np.median([cut(k) for k in range(ids[0],ids[-1]+1)],axis=0)
 peak=stack[4:7,4:7].max()
 ring=stack[(xx*xx+yy*yy>=14)&(xx*xx+yy*yy<=26)]
 ridge=np.percentile(ring,90)/max(.01,peak)
 a.update(core=round(float(peak),3),ridge=round(float(ridge),3),stack=stack.round(2).tolist())
def process(c,t,h):
 good=[];masks=[];zs=[];pm=[];pn=[]
 bg=np.median(c,axis=0)
 for a,head in zip(c,h):
  valid,mask=geometry(a,head);good.append(valid);masks.append(mask)
  z,_=old.peaks(a-bg,valid,True)
  zs.append(z);pn.append(maxima(z,valid));pm.append(maxima(z,mask))
 raw=old.track(pn,t,zs);geo=old.track(pm,t,zs)
 for a in geo:shape(a,zs,t)
 final=[a for a in geo if a['core']>=3.25 and a['ridge']<.49 and a['rms']<=1.47]
 return dict(open=raw,geo=geo,II=final),zs,masks

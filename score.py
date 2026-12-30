from archive import *
import numpy as np
from scipy.stats import chi2
methods=['base','I','open','geo','II']
def reference(g,source):
 if not g.startswith('cmt'):return {},'',''
 if source=='dev':b=zipfile.ZipFile('dev/train-sample.zip').read(g+'/'+g+'.txt')
 else:
  a=Archive('train');b=next(b for name,b in a.get(g,a.groups[g]) if name.endswith('.txt'))
 l=b.decode().splitlines()
 return {x.split()[2]:np.array(x.split()[3:5],float) for x in l[5:] if x.strip()},l[2].split()[-1],l[1].split(':')[-1].strip()
def wilson(k,n):
 if n==0:return None
 p=k/n;z=1.959964;d=z*(p*(1-p)/n+z*z/(4*n*n))**.5
 return [round((p+z*z/(2*n)+s*d)/(1+z*z/n),5) for s in (-1,1)]
def poisson(k,n):
 return [round((chi2.ppf(.025,2*k)/2 if k else 0)/n,4),round(chi2.ppf(.975,2*k+2)/2/n,4)] if n else None
def score(dev):
 rows=read('dev/manifest.csv' if dev else 'reserve.csv');summary=[];review=[];refs=[]
 for g in dict.fromkeys(x['group'] for x in rows):
  f=[s for s in rows if s['group']==g];path=Path('results')/g
  source='dev' if dev else f[0]['source']
  gt,cat,fam=reference(g,source)
  times=[datetime.datetime.fromisoformat(a['utc']).timestamp() for a in f]
  r=json.loads((path/'out.json').read_text());masks=np.unpackbits(np.load(path/'m.npy')).reshape((-1,1024,1024))
  xy=[];cov=[0,0,0]
  for k,a in enumerate(f):
   if not gt:continue
   p=gt[Path(a['path']).name];xy.append(p)
   x,y=np.rint(p).astype(int);rad=np.linalg.norm(p-[float(a['CRPIX1'])-1,float(a['CRPIX2'])-1])
   ok=[int(174<rad<535 and 6<x<1017 and 6<y<1017),int(5<=x<1019 and 5<=y<1019),int(masks[k,y,x]) if 0<=x<1024 and 0<=y<1024 else 0]
   cov=np.add(cov,ok).tolist()
   refs.append(dict(group=g,k=k,x=p[0],y=p[1],I=ok[0],open=ok[1],II=ok[2]))
  info=dict(group=g,source=source,category=cat,family=fam,start=f[0]['utc'],end=f[-1]['utc'],hours=(times[-1]-times[0])/3600,n=len(f),gap=round(max(np.diff(times))/60,1),speed=round(float(np.median(np.linalg.norm(np.diff(xy,axis=0),axis=1)*720/np.diff(times))),2) if gt else '',old=cov[0],edge=cov[1],new=cov[2])
  for m in methods:
   tracks=r['data'][m];matched=0
   for j,a in enumerate(tracks):
    hit=sum(np.linalg.norm(xy[k]-[x,y])<=6 for k,x,y,_ in a['points']) if gt else 0
    matched+=int(hit>=5)
    review.append(dict(group=g,method=m,index=j,run=a['run'],score=a['score'],rms=a['rms'],vx=a['velocity'][0],vy=a['velocity'][1],core=a.get('core',''),ridge=a.get('ridge',''),pairs=hit if gt else '',match=int(hit>=5) if gt else ''))
   info[m]=int(matched>0) if gt else '';info[m+'_other']=len(tracks)-matched
  summary.append(info)
  print(g,cat,cov,info['speed'],[info[m] for m in methods],info['II_other'])
 prefix='development' if dev else 'holdout'
 for suffix,data in [('',summary),('_tracks',review),('_xy',refs)]:save(prefix+suffix+'.csv',data)
 return summary
if __name__=='__main__':
 import sys
 score(sys.argv[1]=='dev')

from archive import *
from engine import *
from astropy.io import fits
from PIL import Image
import sys,concurrent.futures
def inputs(g,source,seq):
 if source=='dev':
  with zipfile.ZipFile('dev/train-sample.zip') as z:
   for s in seq:yield z.read(s['path']) if g.startswith('cmt') else (Path('dev')/s['path']).read_bytes()
 else:
  a=Archive(source)
  data={k:v for k,v in a.get(g,a.groups[g]) if k.endswith('.fts')}
  for s in seq:yield data[s['path']]
def run(args):
 g,source,seq=args
 path=Path('results')/g;path.mkdir(exist_ok=True,parents=True)
 if (path/'out.json').exists():return g
 c=[];heads=[]
 for s,b in zip(seq,inputs(g,source,seq)):
  assert sha(b)==s['sha256']
  a,h=fits.getdata(io.BytesIO(b),header=True)
  assert a.shape==(1024,1024) and np.isfinite(a).all()
  heads.append(h);c.append(a.astype('float32')/h['EXPTIME'])
 c=np.array(c);times=np.array([datetime.datetime.fromisoformat(s['utc']).timestamp() for s in seq])
 t=(times-times[0])/720;centers=np.array([[h['CRPIX1']-1,h['CRPIX2']-1] for h in heads])
 assert np.all(centers==centers[0])
 out={};perf={}
 for m in ['base','I']:
  start=time.monotonic();out[m]=old.detect(c,t,centers,m=='I')[0];perf[m]=time.monotonic()-start
 start=time.monotonic();d,zs,masks=process(c,t,heads);perf['II_with_ablations']=time.monotonic()-start;out.update(d)
 np.save(path/'m.npy',np.packbits(masks))
 lo,hi=np.percentile(c[0],[2,99])
 for k,(a,z,mask) in enumerate(zip(c,zs,masks)):
  raw=255*np.arcsinh(np.maximum(0,a-lo)*12/(hi-lo))/np.arcsinh(12)
  for tag,v in [('r',raw),('z',np.where(mask,100+25*z,12))]:
   Image.fromarray(np.clip(v,0,255).astype('uint8')).resize((420,420)).save(path/f'{tag}{k}.jpg',quality=83)
 for m in out:
  for a in out[m]:
   if m not in ('II','geo'):a.pop('stack',None)
 (path/'out.json').write_text(json.dumps(dict(data=out,elapsed=perf,utc=utc(),valid=[round(float(a.mean()),6) for a in masks])))
 return (g,[len(v) for v in out.values()])
def job(x):
 try:return run(x)
 except Exception as e:
  log('errors.jsonl',dict(group=x[0],reason=repr(e)));return (x[0],repr(e))
if __name__=='__main__':
 Path('results').mkdir(exist_ok=True)
 dev=sys.argv[1]=='dev'
 with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
  while True:
   rows=read('dev/manifest.csv' if dev else 'reserve.csv')
   jobs=[(g,'dev' if dev else s['source'],[a for a in rows if a['group']==g]) for g,s in {x['group']:x for x in rows}.items() if not (Path('results')/g/'out.json').exists()]
   for r in pool.map(job,jobs):print(r,flush=True)
   if dev or not Path('collect.running').exists() and not jobs or Path('errors.jsonl').exists():break
   if not jobs:time.sleep(6)

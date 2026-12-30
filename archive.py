import urllib.request as u,zipfile,io,hashlib,json,time,csv,datetime,copy
from pathlib import Path
base='https://nasa-comets-training-data.s3.amazonaws.com/'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return list(csv.DictReader(open(p,encoding='utf8')))
def save(p,rows):
 with open(p,'w',newline='',encoding='utf8') as h:
  w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def log(p,a):
 with open(p,'a') as f:print(json.dumps(dict(time=utc(),**a)),file=f)
class Archive:
 def __init__(self,key):
  self.key=key;self.size=size={'train':21264997167,'test':12567612313}[key]
  tail=self.fetch(size-4500000,size,'train.idx') if key=='train' else Path('dev/central.bin').read_bytes()
  class Tail(io.BytesIO):
   def tell(self):return super().tell()+size-len(tail)
   def seek(self,o,w=0):return super().seek(o-(size-len(tail) if w==0 else 0),w)+size-len(tail)
  self.z=zipfile.ZipFile(Tail(tail));self.groups={}
  for i in sorted(self.z.infolist(),key=lambda x:x.header_offset):
   if i.filename.lower().endswith(('.fts','.txt')):self.groups.setdefault(i.filename.split('/')[0],[]).append(i)
 def fetch(self,a,b,name):
  p=Path('cache')/name
  if not p.exists():
   assert b-a<36000000
   with u.urlopen(u.Request(base+self.key+'.zip',headers={'Range':f'bytes={a}-{b-1}'}),timeout=65) as r:
    assert r.status==206 and r.headers['Content-Range']==f'bytes {a}-{b-1}/{self.size}'
    data=r.read(b-a+1);assert len(data)==b-a
    p.write_bytes(data)
  data=p.read_bytes();assert len(data)==b-a
  log('source.jsonl',dict(archive=self.key,start=a,end=b,file=name,sha256=sha(data)))
  return data
 def get(self,g,items):
  a=items[0].header_offset;b=items[-1]._end_offset
  self.z.fp=io.BytesIO(self.fetch(a,b,g+'.bin'))
  for info in items:
   item=copy.copy(info);item.header_offset-=a;item._end_offset-=a
   yield item.filename,self.z.read(item)

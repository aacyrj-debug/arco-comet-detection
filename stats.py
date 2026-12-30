from score import *
def stats(rows,label):
 results=[]
 for name,group in [('all',[s for s in rows if s['category']]),('AB',[s for s in rows if s['category'] in ('A','B')])]+[(k,[s for s in rows if s['category']==k]) for k in ('A','B','C','')]:
  if not group:continue
  n=len(group);done=[s for s in group if s['II_other']!=''];exposure=sum(float(s['hours']) for s in done);total=sum(int(s['n']) for s in group)
  for m in methods:
   count=sum(int(s[m] or 0) for s in group);k=sum(int(s[m+'_other']) for s in done)
   key='old' if m in ('I','base') else 'edge' if m=='open' else 'new'
   valid=sum(int(s[key]) for s in done)
   results.append(dict(set=label,stratum=name or 'unknown',method=m,n=n,processed=len(done),hours=round(exposure,4),tp=count if name else '',fn=n-count if name else '',sensitivity=round(count/n,5) if name else '',wilson95=wilson(count,n) if name else None,unmatched=k,perSeq=round(k/len(done),4),poissonSeq=poisson(k,len(done)),perHour=round(k/exposure,4),poissonHour=poisson(k,exposure),frames=total,covered=valid if name else '',atLeast5=sum(int(s[key])>=5 for s in done) if name else '',FP=None,precision=None))
 return results
if __name__=='__main__':
 a=stats(read('development.csv'),'dev')+stats(read('holdout.csv'),'reserve')
 a=json.loads(json.dumps(a));save('metrics.csv',a);Path('metrics.json').write_text(json.dumps(a,indent=2))
 for r in a:
  if r['set']=='reserve' and (r['stratum'] in ('all','AB','unknown') or r['method']=='II'):print(*[r[k] for k in ['stratum','method','n','tp','wilson95','unmatched','perSeq','covered','frames','atLeast5']])

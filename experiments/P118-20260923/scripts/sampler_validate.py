from common import *
from sample_checks import check_sample
a=Native('baseline.exe');b=Native('candidate.exe');rows=[]
try:
 for i,text in enumerate(['','123',"'ev",'evlerimizden','yazdiklarimizdan','evdeydiler','kitap','gelemediklerimizden','geldim','Ankara','🙂','İĞDIR']):
  for j,limits in enumerate([[20000,256,20],[0,256,20],[10,2,2],[20000,256,0]]):
   seed=118202600+1009*i+31*j;b.call('rule_sample_reset',seed=seed)
   x=a.call('raw_analysis',text=text,limits=limits);y=b.call('raw_analysis',text=text,limits=limits);assert x==y
   s=b.call('rule_sample');check_sample(s,x['stats']['audit'][0],seed);rows.append(dict(text=text,limits=limits,sample=s))
 b.call('rule_sample_reset',seed=118202600);b.call('bpe',text='evlerimizden');s=b.call('rule_sample');assert s['attempts']==s['samples']==0;check_sample(s)
finally:a.close();b.close()
write(BASE/'results/sampler-validation.json',dict(status='PASS',cases=len(rows),rows=rows,bpe_outside_ignored=True))
print('SAMPLER PASS',len(rows),flush=True)

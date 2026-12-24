from common import *
a=Native('baseline.exe');b=Native('suffix_oracle.exe');records=[]
try:
 for text in ["evlerimizden","geldim","Ankara'da","Ankara","TBMM","TBMM'de","İĞDIR","evdeydiler","xyzabc","","123","kitap"]:
  for limits in [[20000,256,20],[0,256,20],[10,2,2],[20000,256,0]]:
   a.call('reset_filter');b.call('reset_filter')
   x=a.call('raw_analysis',text=text,limits=limits);y=b.call('raw_analysis',text=text,limits=limits);assert x==y,(text,limits)
   af=a.call('filter_info');bf=b.call('filter_info');assert af[0]==bf[0]==bf[1] and af[1]==0,(text,limits,af,bf)
   records.append(dict(text=text,limits=limits,filter_baseline=af,filter_oracle=bf))
finally:a.close();b.close()
assert sum(r['filter_oracle'][1] for r in records)>0
write(BASE/'results/suffix-oracle-validation.json',dict(status='PASS',cases=len(records),records=records,scope='Original nested loop retained under suffix_oracle. Every rejected step still checked in original order. This does not validate optimized path; independent allowed-list oracle and full candidate parity do that.'))

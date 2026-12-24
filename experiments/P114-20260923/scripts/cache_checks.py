from common import *
import collections

def budget(n,limit):
 c=n.call('stats')['candidate_cache'];assert 0<=c['prepared_payload_bytes']<=c['payload_bytes']<=limit,c;assert c['prepared_entries']<=c['entries']<=1024,c;return c

def run():
 fixture=read(P82/'fixtures/edges.json');texts=[r['text'] for r in fixture['texts']]+['Yazar kitap yazar.','Yazar sabah erken geldi.','Bu yazar kitaplarımızdan söz etti.','evlerimizden','evlerimizden evlerimizden'];counts=collections.Counter();base=Native('runtime.exe',0)
 expected={s:base.call('audit',text=s) for s in texts};base.close();records=[]
 for limit in [0,1,128,4096,65536,4194304,8388608]:
  n=Native('runtime.exe',limit)
  for repeat in range(2):
   for s in texts:
    assert n.call('raw_encode',text=s)==expected[s]['analysis']['input_ids'],(limit,repeat,'encode',s);assert n.call('audit',text=s)==expected[s],(limit,repeat,s);budget(n,limit);counts['exact_cross_context_audits']+=1
  before=budget(n,limit)
  if limit==0:assert before['entries']==before['prepared_entries']==before['prepared_hits']==0
  if limit in [4194304,8388608]:assert before['prepared_hits']>0 and before['prepared_payload_bytes']>0
  n.call('clear_cache');cleared=budget(n,limit);assert cleared['entries']==cleared['payload_bytes']==cleared['prepared_entries']==cleared['prepared_payload_bytes']==0
  assert n.call('audit',text=texts[-1])==expected[texts[-1]];counts['clear_then_audit']+=1
  records.append(dict(limit=limit,before_clear=before,after_clear=cleared));n.close()
 # Public candidate inspection must not eagerly run new codec preparation.
 n=Native('runtime.exe');raw='evlerimizden';out=n.call('candidates',text=raw);assert out['paths'];first=budget(n,4194304);assert first['prepared_entries']==first['prepared_misses']==0
 n.call('raw_encode',text=raw);prepared_stats=budget(n,4194304);assert prepared_stats['prepared_entries']==1;n.close()
 # JSON-only entry fits, but the prepared descriptor must remain transient.
 limit=first['payload_bytes']+1;n=Native('runtime.exe',limit)
 for i in range(3):assert n.call('raw_encode',text=raw)==expected[raw]['analysis']['input_ids']
 oversize=budget(n,limit);assert oversize['entries']==1 and oversize['prepared_entries']==oversize['prepared_hits']==0 and oversize['prepared_misses']==3;n.close()
 # Explicit 1024-entry limit and eviction. Original IDs must remain exact.
 n=Native('runtime.exe');base=Native('runtime.exe');words=[]
 for i in range(1100):
  x=i;tail=''
  for _ in range(3):tail+=chr(97+x%26);x//=26
  word='zzzzq'+tail;words.append(word);assert n.call('raw_encode',text=word)==base.call('raw_encode',text=word);budget(n,4194304);counts['entry_limit_id_checks']+=1
 filled=budget(n,4194304);assert filled['entries']==1024
 misses=filled['misses']
 for word in words[:14]:assert n.call('raw_encode',text=word)==base.call('raw_encode',text=word)
 evicted=budget(n,4194304);assert evicted['misses']==misses+14
 n.close();base.close()
 n=Native('runtime.exe',8388608);base=Native('runtime.exe',0)
 for word in words:
  assert n.call('raw_encode',text=word)==base.call('raw_encode',text=word);budget(n,8388608);counts['eight_mib_entry_limit_id_checks']+=1
 filled8=budget(n,8388608);assert filled8['entries']==1024
 misses8=filled8['misses']
 for word in words[:14]:assert n.call('raw_encode',text=word)==base.call('raw_encode',text=word)
 evicted8=budget(n,8388608);assert evicted8['misses']==misses8+14
 n.close();base.close()
 write(BASE/'results/cache-validation.json',dict(status='PASS',counts=dict(counts),budget_modes=records,public_candidates_before_prepare=first,prepared=prepared_stats,oversize_fallback=oversize,entry_limit_before=filled,entry_limit_after=evicted,eight_mib_entry_limit_before=filled8,eight_mib_entry_limit_after=evicted8))
 print('CACHE PASS',dict(counts),flush=True)
if __name__=='__main__':run()

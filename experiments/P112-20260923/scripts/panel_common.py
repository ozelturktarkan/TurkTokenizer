from common import *
from memory import memory
from profiler_checks import check
EXPECTED='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
def pass84(n,arm,label):
 rows=read(P82/'fixtures/corpus.json')[:84];bpe=arm=='bpe'
 if not bpe:n.call('reset_profile')
 if arm=='profile':n.call('candidate_profile_reset')
 before=n.call('stats') if not bpe else None
 if not bpe and label=='first84':assert before['candidate_cache']['entries']==before['candidate_cache']['hits']==before['candidate_cache']['misses']==0
 outputs=[];start=time.perf_counter()
 for row in rows:outputs.append(n.call('bpe' if bpe else 'encode',text=row['text']))
 elapsed=time.perf_counter()-start
 after=n.call('stats') if not bpe else None
 profile=n.call('candidate_profile') if arm=='profile' else None
 if profile:check(profile,before,after)
 digest=hashlib.sha256();positions=bytes_count=0;analysis=representation=0.
 for out in outputs:
  if bpe:
   packed=struct.pack('<'+'I'*len(out),*out);positions+=len(out);bytes_count+=len(packed)
  else:
   packed=bytes.fromhex(out['wire']);positions+=out['positions'];bytes_count+=out['bytes'];analysis+=out['analysis_seconds'];representation+=out['representation_seconds']
  digest.update(packed)
 expected=read(BASE/'results/bpe-validation.json')['ids_sha256'] if bpe else EXPECTED
 assert digest.hexdigest()==expected
 assert (positions,bytes_count)==((18310,73240) if bpe else (15940,77913))
 if not bpe:assert after['candidate_cache']['payload_bytes']<=4194304
 return dict(label=label,rpc_seconds=elapsed,analysis_seconds=analysis,representation_seconds=representation,positions=positions,serialized_bytes=bytes_count,output_sha256=digest.hexdigest(),before=before,after=after,profile=profile)
def start_native(arm):
 t=time.perf_counter();n=Native('baseline.exe' if arm=='bpe' else arm+'.exe');assert n.call('bpe',text='')==[]
 ready=time.perf_counter()-t
 t=time.perf_counter()
 if arm!='bpe':n.call('init')
 init=time.perf_counter()-t
 return n,ready,init

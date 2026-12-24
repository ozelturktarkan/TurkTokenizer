from common import *
from memory import memory
expected=prepared()
def worker(arm,panel,run):
 rows=read(P82/'fixtures/corpus.json')[:84] if panel else read(P80/'data/task-eval.json')[:14]
 n=Native(str(PREV/'bin/fast.exe') if arm=='baseline' else 'profile.exe')
 start=time.perf_counter();n.call('init');load=time.perf_counter()-start
 records=[]
 for repeat in range(2 if panel else 21):
  n.call('reset_profile');digest=hashlib.sha256();start=time.perf_counter();positions=size=0
  for row in rows:
   out=n.call('encode',text=row['text']);w=bytes.fromhex(out['wire']);assert w==wire(fuse(expected[row['id']]['space'])),(arm,panel,run,repeat,row['id'])
   digest.update(w);positions+=len(unwire(w));size+=len(w)
  elapsed=time.perf_counter()-start
  records.append(dict(repeat=repeat,rpc_and_validation_seconds=elapsed,stats=n.call('stats'),wire_sha256=digest.hexdigest(),positions=positions,wire_bytes=size,memory=memory(n.p.pid)))
 n.close()
 write(BASE/'results'/f"profile-{'panel' if panel else '14'}-{arm}-{run}.json",dict(arm=arm,panel=panel,run=run,load_seconds=load,records=records,instrumented=arm=='profile',wall_scope='JSON RPC plus expected-wire validation; not end-to-end classifier latency'))
def validate():
 a=Native('profile.exe');b=Native(str(PREV/'bin/fast.exe'));count=0
 for row in read(P82/'fixtures/smoke.json')+read(P80/'data/task-eval.json')[:14]:
  assert a.call('audit',text=row['text'])==b.call('audit',text=row['text']);count+=1
 a.close();b.close();assert count==26
 import collections
 counts=collections.Counter();a=Native('profile.exe',0);b=Native(str(PREV/'bin/fast.exe'),0)
 fixture=read(P82/'fixtures/edges.json');digest=hashlib.sha256()
 for group in ['raws','budgets','candidates','texts']:
  for row in fixture[group]:
   args=dict(text=row['text'])
   if 'limits' in row:args['limits']=row['limits']
   op='audit' if group=='texts' else 'candidates' if group=='candidates' else 'raw_analysis'
   x=a.call(op,**args);y=b.call(op,**args);assert x==y,(group,row['text'],row.get('limits'))
   if group=='texts':assert x['analysis']==row['result']
   digest.update(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode());counts[group]+=1
 a.close();b.close()
 assert dict(counts)==dict(raws=86,budgets=288,candidates=86,texts=32)
 write(BASE/'results/audit-validation.json',dict(status='PASS',full_audits=count,edges=dict(counts),exact_raw_work_counters=True,edge_stream_sha256=digest.hexdigest()))

def run():
 validate()
 for panel in [False,True]:
  for r in range(3):
   for arm in (['baseline','profile'] if r%2==0 else ['profile','baseline']):
    subprocess.run([sys.executable,'-B','-X','utf8',__file__,arm,str(int(panel)),str(r)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 if len(sys.argv)>1:worker(sys.argv[1],bool(int(sys.argv[2])),int(sys.argv[3]))
 else:run()

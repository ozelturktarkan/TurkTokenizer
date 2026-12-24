from observer import *
PROTOCOL=read(BASE/'effective-protocol.json')
def encode_panel(n,rows,label):
 n.call('reset_profile');before=n.call('stats');digest=hashlib.sha256();positions=bytecount=0;analysis=representation=0.
 start=time.perf_counter()
 for row in rows:
  r=n.call('encode',text=row['text']);digest.update(bytes.fromhex(r['wire']));positions+=r['positions'];bytecount+=r['bytes'];analysis+=r['analysis_seconds'];representation+=r['representation_seconds']
 seconds=time.perf_counter()-start;stats=n.call('stats')
 assert digest.hexdigest()==PROTOCOL['expected_wire_sha256'] and positions==15940 and bytecount==77913
 return dict(label=label,rpc_seconds=seconds,analysis_seconds=analysis,representation_seconds=representation,positions=positions,wire_bytes=bytecount,wire_sha256=digest.hexdigest(),cache_before=before['candidate_cache'],cache_after=stats['candidate_cache'],cache_hits=stats['candidate_cache']['hits']-before['candidate_cache']['hits'],cache_misses=stats['candidate_cache']['misses']-before['candidate_cache']['misses'])
def worker(i):
 rows=read(P82/'fixtures/corpus.json')[:84];n=Native(str(PREV/'bin/fast.exe'));snapshots=[];passes=[]
 try:
  assert n.call('bpe',text='')==[]
  def snap(label):
   r=snapshot(n.p.pid,label,BASE/'raw'/f'run-{i}-{label}-pages.json.gz')
   snapshots.append(r);write(BASE/'results'/f'run-{i}-{label}-snapshot.json',r)
   print('SNAPSHOT',i,label,'WS_MiB',round(r['before']['working_set']/2**20,3),'model_mapped_MiB',round(r['mapped_model_resident_virtual_bytes']/2**20,3),'reliable',r['quality']['reliable'],flush=True)
  snap('ready');n.call('init');snap('init')
  for label in ['first84','repeat84']:
   passes.append(encode_panel(n,rows,label));snap(label)
  before=n.call('stats')['candidate_cache'];n.call('clear_cache');after=n.call('stats')['candidate_cache']
  assert after['entries']==after['payload_bytes']==after['prepared_entries']==0
  snap('clear_candidate_cache')
  passes.append(encode_panel(n,rows,'replay84'));snap('replay84')
  write(BASE/'results'/f'run-{i}.json',dict(status='PASS',run=i,pid=n.p.pid,passes=passes,snapshots=snapshots,clear=dict(before=before,after=after),scope='Original P108 binary, observer outside Rust; no decode during measured sequence. Timing is diagnostic with interleaved observer pauses, not a new speed benchmark.'))
 finally:n.close()
def decode_validation():
 rows=read(P82/'fixtures/corpus.json')[:84];n=Native(str(PREV/'bin/fast.exe'));digest=hashlib.sha256()
 try:
  for row in rows:
   r=n.call('encode',text=row['text']);digest.update(bytes.fromhex(r['wire']))
   assert n.call('decode',wire=r['wire'])==row['text'],row['id']
  assert digest.hexdigest()==PROTOCOL['expected_wire_sha256']
  write(BASE/'results/roundtrip-validation.json',dict(status='PASS',documents=84,wire_sha256=digest.hexdigest(),scope='Separate process after memory measurement; does not alter measured page-access pattern.'))
 finally:n.close()
if __name__=='__main__':
 if len(sys.argv)>1:worker(int(sys.argv[1]))
 else:
  for i in range(3):subprocess.run([sys.executable,'-B','-X','utf8',__file__,str(i)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  decode_validation()

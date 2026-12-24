from common import *
import heapq,re,unicodedata,collections,gzip,math
from transformers import AutoTokenizer

def norm(t):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFC',t).replace('I','ı').replace('İ','i').lower()))
def shingles(t):
 w=norm(t).split();return {tuple(w[i:i+5]) for i in range(len(w)-4)}
def digest_text(t):return hashlib.sha256(t.encode()).hexdigest()
def cap_text(t,cap=4096):
 t=t.strip()
 if len(t)>cap:
  t=t[:cap];pos=max(t.rfind('\n'),t.rfind(' '))
  if pos>0:t=t[:pos]
  else:return ''
 return t
def get_tokenizer():return AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True,trust_remote_code=False)
def known_texts():
 # Explicit allowlist of already isolated artifacts. Never read mixed TrMor or TEST.
 used=[]
 for rel in ['results_architecture_p56/bpe-training-texts.json','results_architecture_p56/p55-inputs.json','results_architecture_p56/task-eval.json']:
  p=ROOT/rel;used.append(p)
  for x in read(p):yield str(p)+':'+str(x['id']),x['text'],p
 for rel in ['training/a1-large-v1/train.jsonl','training/a1-large-v1/dev.jsonl','training/a1-large-v1/calib.jsonl']:
  p=ROOT/rel;used.append(p)
  with p.open(encoding='utf8') as f:
   for l in f:
    x=json.loads(l);yield rel+':'+str(x['id']),x['text'],p
 p=ROOT/'results_architecture_p21/inner-aligned-source.jsonl.gz'
 with gzip.open(p,'rt',encoding='utf8') as f:
  for i,l in enumerate(f):yield 'P21-TRAIN:'+str(i),json.loads(l)['text'],p
 p=BASE.parent/'P122-20260923/data/eval.json'
 for r in read(p):yield 'P122:'+r['id'],r['text'],p

def sources():
 import pyarrow.parquet as pq
 tok=get_tokenizer();heaps={'train':[],'eval':[]};counts=collections.Counter();seen_ids=set()
 source=RUNTIME/'wikipedia-20231101-tr'
 # Hash-ranked document candidates avoid taking the dump's first articles.
 for shard in sorted(source.glob('*.parquet')):
  for batch in pq.ParquetFile(shard).iter_batches(batch_size=128):
   for r in batch.to_pylist():
    counts['source_articles']+=1
    group=norm(r['title']);h=digest_text('P123-SPLIT:'+group)
    split='eval' if int(h[:8],16)%20==0 else 'train'
    rank=int(digest_text('P123-RANK:'+str(r['id'])),16)
    t=cap_text(r['text']);words=re.findall(r'\w+',t)
    if len(t)<200 or len(words)<35:continue
    # Reproducible text-only quality filter, not model/teacher acceptance.
    letters=sum(ch.isalpha() for ch in t)
    if letters/max(1,len(t))<.55:continue
    row=dict(id='wiki:'+str(r['id']),group=group,title=r['title'],url=r['url'],text=t,source_chars=len(r['text']),split=split,dataset='wiki')
    limit=16000 if split=='train' else 512
    heap=heaps[split];item=(-rank,str(r['id']),row)
    if len(heap)<limit:heapq.heappush(heap,item)
    elif item[0]>heap[0][0]:heapq.heapreplace(heap,item)
 log('Wikipedia candidate sampling complete '+str(dict(counts)))
 candidates={s:[x[2] for x in sorted(v,reverse=True)] for s,v in heaps.items()}
 # Candidate eval shingle index lets overlap scans remain bounded in RAM.
 ev=[];eval_norm=set()
 for r in candidates['eval']:
  n=norm(r['text'])
  if n in eval_norm:continue
  eval_norm.add(n);ev.append(r)
 sets=[shingles(r['text']) for r in ev];norms=[norm(r['text']) for r in ev]
 inv=collections.defaultdict(set)
 for i,s in enumerate(sets):
  for x in s:inv[x].add(i)
 parents=list(range(len(ev)))
 def find(i):
  while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
  return i
 for i in range(len(ev)):
  for j in range(i):
   a,b=sets[i],sets[j];shared=len(a&b);small=min(len(a),len(b));union=len(a|b)
   exact=norms[i]==norms[j]or(min(len(norms[i]),len(norms[j]))>=80 and(norms[i]in norms[j]or norms[j]in norms[i]))
   if ev[i]['group']==ev[j]['group'] or exact or (union and shared/union>=.8) or (shared>=5 and small and shared/small>=.8):parents[find(i)]=find(j)
 excluded={};overlaps=[]
 def check(text,ident):
  n=norm(text);s=shingles(text);c=collections.Counter(i for x in s for i in inv.get(x,()))
  for i,v in enumerate(norms):
   if n==v or (min(len(n),len(v))>=80 and (n in v or v in n)):c[i]=max(c[i],len(sets[i]))
  for i,inter in c.items():
   exact=n==norms[i] or(min(len(n),len(norms[i]))>=80 and (n in norms[i] or norms[i] in n))
   shared=len(s&sets[i]);union=len(s|sets[i]);small=min(len(s),len(sets[i]))
   if exact or (union and shared/union>=.8) or (shared>=5 and small and shared/small>=.8):
    excluded[ev[i]['group']]=True
    overlaps.append(dict(eval_id=ev[i]['id'],eval_group=ev[i]['group'],known_id=ident,shared=shared,exact_or_substring=exact))
 train=[];train_norm=set();content_tokens=0;budget=read(BASE/'controls/protocol.json')['data']['train_content_token_budget']
 for r in candidates['train']:
  n=norm(r['text'])
  if n in train_norm:continue
  encoded=tok(r['text'],add_special_tokens=False,return_offsets_mapping=True)
  ids=encoded['input_ids'];assert tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)==r['text'],r['id']
  if content_tokens+len(ids)>budget:break
  train_norm.add(n);content_tokens+=len(ids);r['ids']=ids;r['offsets']=encoded['offset_mapping'];train.append(r)
  check(r['text'],r['id'])
 assert content_tokens>budget*.99,(content_tokens,budget)
 used={};known_count=0
 for ident,t,p in known_texts():
  check(t,ident);known_count+=1;used[str(p)]=None
 for p in used:used[p]=sha(p)
 bad_components={find(i)for i,r in enumerate(ev)if r['group']in excluded}
 for i,r in enumerate(ev):
  if find(i)in bad_components:excluded[r['group']]=True
 # Propagate near-duplicate eval content to excluded groups, then remove duplicate eval clusters.
 duplicate_eval=[];kept=[];kept_components={}
 for i,r in enumerate(ev):
  if r['group'] in excluded:continue
  component=find(i)
  if component in kept_components:duplicate_eval.append(dict(id=r['id'],duplicate_of=ev[kept_components[component]]['id']))
  else:kept.append(i);kept_components[component]=i
  if len(kept)==128:break
 assert len(kept)==128,'Insufficient clean evaluation groups'
 evaluation=[]
 for i in kept:
  r=ev[i];ids=tok.encode(r['text'],add_special_tokens=False)
  assert tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)==r['text']
  r['ids']=ids;r['split']='eval';evaluation.append(r)
 # Old TQuAD now regression only; exclude adaptation overlap by same fixed rule.
 regression=[];dropped=[]
 tq=read(BASE.parent/'P122-20260923/data/eval.json')
 ti={};ts=[shingles(r['text']) for r in tq];tn=[norm(r['text']) for r in tq];badgroups=set()
 for i,s in enumerate(ts):
  for x in s:ti.setdefault(x,set()).add(i)
 for r in train:
  s=shingles(r['text']);n=norm(r['text']);c=set(i for x in s for i in ti.get(x,()))
  for i in c:
   z=ts[i];shared=len(s&z);small=min(len(s),len(z));union=len(s|z)
   if n==tn[i] or (min(len(n),len(tn[i]))>=80 and(n in tn[i] or tn[i] in n)) or(union and shared/union>=.8)or(shared>=5 and small and shared/small>=.8):badgroups.add(tq[i]['group'])
 for r in tq:
  if r['group'] in badgroups:dropped.append(r['id']);continue
  regression.append(dict(id=r['id'],group=r['group'],text=r['text'],ids=tok.encode(r['text'],add_special_tokens=False),dataset='tquad',split='regression'))
 write(BASE/'data/train.json',train);write(BASE/'data/eval.json',evaluation+regression)
 write(BASE/'data/external-input-hashes.json',used)
 write(BASE/'data/overlap-audit.json',dict(status='PASS',known_records=known_count,excluded_eval_groups=sorted(excluded),matches=overlaps,eval_duplicates=duplicate_eval,tquad_dropped=dropped,closed_internal_test_opened_in_this_execution=False,scope='Explicit historical allowlist plus selected adaptation TRAIN; not all native teacher training sources; base pretraining unknown',source_article_count=counts['source_articles']))
 write(BASE/'data/source-summary.json',dict(train_documents=len(train),train_content_tokens=content_tokens,train_eos_tokens=len(train),train_target_tokens=content_tokens+len(train),train_bytes=sum(len(r['text'].encode())for r in train),wiki_documents=len(evaluation),wiki_tokens=sum(len(r['ids'])for r in evaluation),wiki_bytes=sum(len(r['text'].encode())for r in evaluation),tquad_documents=len(regression),tquad_tokens=sum(len(r['ids'])for r in regression),document_prefix_cap_codepoints=4096,base_pretraining_overlap_unknown=True,eot_prefix_id=boundary_id(tok),tokenizer_metadata_eos_id=tok.eos_token_id,tokenizer_adds_no_special_tokens=True))
 log('SOURCE SELECTION '+str(read(BASE/'data/source-summary.json')))

def pack():
 from teacher_features import feature_indices,surface_features
 tok=get_tokenizer();schema=read(BASE/'data/teacher-schema.json');k=schema['dimension'];events=[];rows=[];counts=collections.Counter();mcount=collections.Counter();scount=collections.Counter()
 with (BASE/'data/teacher.jsonl').open(encoding='utf8')as f:
  for r,line in zip(read(BASE/'data/train.json'),f,strict=True):
   t=json.loads(line);assert t['id']==r['id'] and t['text_sha256']==digest_text(r['text'])
   ids=r['ids'];offsets=r['offsets'];bypos={}
   for w in t['words']:
    counts['teacher_words']+=1
    assert r['text'][w['start']:w['end']]==w['surface']
    matches=[j for j,(a,b)in enumerate(offsets)if b==w['end'] and a<w['end'] and b>w['start']]
    if not matches:counts['unaligned']+=1;continue
    j=max(matches);position=j+1 # Explicit EOT boundary prefix, not implicit tokenizer BOS.
    chunk_start=(position//512)*512
    # If hidden position starts a reset chunk, no lost prefix of this word may supply an aux label.
    first_visible=max(0,chunk_start-1)
    first_piece=min(j for j,(a,b)in enumerate(offsets)if a<w['end']and b>w['start'])
    if chunk_start and first_piece<first_visible:counts['word_crosses_context_reset']+=1;continue
    if position in bypos:raise AssertionError('Duplicate word boundary')
    m=feature_indices(w,schema);s=surface_features(w['surface'],k)
    event=len(events);events.append(dict(morph=m,surface=s,train_id=r['id'],surface_text=w['surface'],start=w['start'],end=w['end']))
    bypos[position]=event;mcount[len(m)]+=1;scount[len(s)]+=1;counts['aligned']+=1
   seq=[boundary_id(tok)]+ids+[boundary_id(tok)]
   for start in range(0,len(seq)-1,512):
    stop=min(start+512,len(seq)-1)
    rows.append(dict(id=r['id'],start=start,x=seq[start:stop],y=seq[start+1:stop+1],aux=[[p-start,e]for p,e in bypos.items()if start<=p<stop]))
    counts['targets']+=stop-start
 assert counts['targets']==read(BASE/'data/source-summary.json')['train_target_tokens']
 write(BASE/'data/train-packed.json',rows);write(BASE/'data/train-events.json',events)
 import numpy as np
 m=np.zeros((len(events),k),dtype=np.uint8);s=np.zeros_like(m)
 for i,e in enumerate(events):m[i,e['morph']]=1;s[i,e['surface']]=1
 with (BASE/'data/event-labels.npz').open('xb')as f:np.savez_compressed(f,morph=m,surface=s)
 write(BASE/'data/packing-validation.json',dict(status='PASS',counts=dict(counts),chunks=len(rows),aux_dimension=k,morph_positive_histogram=dict(mcount),surface_positive_histogram=dict(scount),teacher_only_loss_targets=True,roundtrip='PASS',eot_prefix='Explicit one EOT token before every document; ordinary tokenizer has no implicit BOS',context_reset='512 targets per window; last preceding token is input at next window; aux words with absent starts masked'))
 log('PACK COMPLETE '+str(dict(counts)))

def probes():
 tok=get_tokenizer();p=read(BASE/'controls/morphology-probes.json');rows=read(BASE/'data/train.json')
 wc=collections.Counter();bc=collections.Counter();sentences=collections.Counter()
 wanted={(r['possessor'],r[k])for r in p['probes']for k in ['expected_word','foil_word']}
 phrases={r[k]for r in p['probes']for k in ['good_sentence','foil_sentence']}
 for r in rows:
  words=norm(r['text']).split();wc.update(words)
  bc.update(x for x in zip(words,words[1:])if x in wanted)
  t=unicodedata.normalize('NFC',r['text']).replace('I','ı').replace('İ','i').lower()
  for s in phrases:sentences[s]+=len(re.findall(r'(?<!\w)'+re.escape(s.lower()),t))
 audit=[]
 for q in p['probes']:
  prefix=tok.encode(q['given_context'],add_special_tokens=False)
  for key in ['good_sentence','foil_sentence']:
   ids=tok.encode(q[key],add_special_tokens=False);assert ids[:len(prefix)]==prefix,q['id']
  audit.append(dict(id=q['id'],root=q['root'],bare_root_exact_token_count=wc[q['root']],good_word_exact_token_count=wc[q['expected_word']],foil_word_exact_token_count=wc[q['foil_word']],possessor_good_word_adjacent_count=bc[(q['possessor'],q['expected_word'])],possessor_foil_word_adjacent_count=bc[(q['possessor'],q['foil_word'])],good_full_sentence_count=sentences[q['good_sentence']],foil_full_sentence_count=sentences[q['foil_sentence']]))
 write(BASE/'data/probe-audit.json',dict(status='PASS',prefix_token_boundaries='PASS',records=audit,human_gold=False,pretraining_seen_unknown=True,unseen_lexical_root_not_established=True,source_sha256=sha(BASE/'controls/morphology-probes.json')))
if __name__=='__main__':
 {'sources':sources,'pack':pack,'probes':probes}[sys.argv[1]]()

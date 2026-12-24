"""Cached morphology plus CPU tokenization; no native or language-model execution."""
from common import *
from dataset import generate,audit
from matcher import context_view,parse_question,route,deterministic
from display_views import render_display_views
from shape import ARMS
import collections

def token_layout(prompt,enc):
 positions={}
 for name,marker in [('question','\nSoru: '),('A','\nA) '),('B','\nB) '),('C','\nC) '),('D','\nD) '),('answer','\nCevap:')]:
  assert prompt.count(marker)==1,(name,prompt)
  char=prompt.index(marker)+1
  positions[name]=next(i for i,(a,b) in enumerate(enc.offsets) if a<=char<b)
 return dict(active=len(enc.ids),last_active=len(enc.ids)-1,markers=positions)
def without_clause(prompt):
 lines=prompt.split('\n');assert lines[1].startswith('[C3] ')
 return '\n'.join(lines[:1]+lines[2:])
def design_edges(refs,inputs):
 ii={x['id']:x for x in inputs};bb=[r for r in refs if 'B' in r.get('blocks',[])]
 keys=('object','order','actor_upper','verb_upper','rotation');idx={tuple(r[k] for k in keys):r for r in bb};assert len(idx)==64
 edges=[]
 for axis,first,last in [(1,'VSO','SVO'),(2,False,True),(3,False,True)]:
  for key,r in idx.items():
   if key[axis]!=first:continue
   other=list(key);other[axis]=last;s=idx[tuple(other)]
   for arm in ARMS:
    a,b=ii[r['id']],ii[s['id']]
    edge=dict(factor=keys[axis],before_id=r['id'],before_arm=arm,after_id=s['id'],after_arm=arm,body_except_clause_equal=without_clause(a['prompts'][arm])==without_clause(b['prompts'][arm]),token_layout_equal=a['layout'][arm]==b['layout'][arm])
    edge['clean_order_eligible']=axis==1 and arm=='P0G0' and edge['body_except_clause_equal'] and edge['token_layout_equal'];edges.append(edge)
 assert collections.Counter(e['factor'] for e in edges)=={'order':64,'actor_upper':64,'verb_upper':64}
 return edges

def materialize():
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(MODEL/'tokenizer.json'));public,refs,provenance=generate();balance=audit(public,refs)
 cache={};oldinputs={}
 for path,splits in [(OLD,('old_regression','new_assessment','dev')),(PREV,('main','sentinel'))]:
  for c in rows(path/'data/public/context-evidence.jsonl'):
   if c['id'] in cache:assert cache[c['id']]==c,c['id']
   cache[c['id']]=c
  for split in splits:
   for x in rows(path/f'data/inputs/{split}.jsonl'):
    if x['id'] in oldinputs:
     for k in ('query','routing','D','query_candidates','option_candidates'):assert oldinputs[x['id']][k]==x[k],(x['id'],k)
    oldinputs[x['id']]=x
 contexts={};lengths=collections.defaultdict(list)
 def process(pp):
  out=[]
  for p in pp:
   cid=p['context_id'];old=oldinputs[p['id']];c=cache[cid];assert c['sentences']==p['sentences']
   if cid not in contexts:assert context_view(c['sentences'],c['bindings'])==c['view'];contexts[cid]=c
   cv=c['view'];cb=old['query_candidates'];opts=old['option_candidates']
   q=parse_question(p['question'],cb);rt=route(q,cv);d=deterministic(q,rt,cv,p['choices'],opts)
   for k,v in dict(query=q,routing=rt,D=d).items():assert old[k]==v,(p['id'],k)
   x=render_display_views(p['context'],p['question'],p['choices'],q,rt,cv);assert x['computed_field']==d['field']
   for key in ('prompts','field_lines','body_sha256'):x[key]={a:x[key][a] for a in ARMS}
   ids={};layout={}
   for a in ARMS:
    enc=tok.encode(x['prompts'][a],add_special_tokens=False);ids[a]=enc.ids;assert 0<len(enc.ids)<=512,(p['id'],a,len(enc.ids))
    layout[a]=token_layout(x['prompts'][a],enc);lengths[a].append(len(enc.ids))
    if a in old['ids']:assert x['prompts'][a]==old['prompts'][a] and ids[a]==old['ids'][a],(p['id'],a)
   out.append(dict(id=p['id'],context_id=cid,**x,ids=ids,layout=layout,query=q,routing=rt,D=d,query_candidates=cb,option_candidates=opts))
  return out
 main=process(public);sentpub=rows(PREV/'data/public/sentinel.jsonl');sent=process(sentpub);selection=read(PLAN/'secim-listesi.json')
 assert [r['id'] for r in sentpub]==selection['sentinel_ids']
 new={r['id']:r for r in main+sent};archive=[];identities=[]
 for g in read(PLAN/'arsiv-secimi.json')['groups']:
  root=Path(g['run']);ii={r['id']:r for r in rows(root/g['input_file'])};pr={r['id']:r for r in rows(root/g['prediction_file']) if (r['phase'],r['arm'])==(g['phase'],g['arm'])}
  assert len(g['ids'])==g['count']
  for rid in g['ids']:
   a=g['arm'];x=new[rid];old=ii[rid];assert x['prompts'][a]==old['prompts'][a] and x['ids'][a]==old['ids'][a],(rid,a)
   archive.append(pr[rid]);identities.append(dict(phase=g['phase'],id=rid,arm=a,source_run=str(root),prompt_sha256=digest(x['prompts'][a]),token_ids_sha256=digest(x['ids'][a]),shape=pr[rid]['shape']))
 assert len(archive)==736 and len({(r['phase'],r['id'],r['arm']) for r in archive})==736
 edges=design_edges(refs,main);calls=[dict(id=r['id'],arm=a) for r in main for a in ARMS]
 artifact={'public/main.jsonl':public,'reference/main.jsonl':refs,'inputs/main.jsonl':main,'public/sentinel.jsonl':sentpub,'inputs/sentinel.jsonl':sent,'public/context-evidence.jsonl':[contexts[k] for k in sorted(contexts)],'call-order.jsonl':calls,'comparison-edges.jsonl':edges,'sentinels.json':selection['sentinel_ids'],'selection.json':selection,'reference/provenance.jsonl':provenance,'reference/archived-outputs.jsonl':archive,'reference/archive-input-identities.jsonl':identities,'reference/watchlists.json':read(PLAN/'izleme-listeleri.json')}
 labels=[tok.encode(' '+a,add_special_tokens=False).ids for a in 'ABCD'];assert all(len(x)==1 for x in labels)
 from readout import validate_readout
 validate_readout([x[0] for x in labels]);clean=[e for e in edges if e['factor']=='order' and e['before_arm']=='P0G0'];assert len(clean)==32
 meta=dict(rows=dict(main=1024,sentinel=16),main_prompt_views=2048,sentinel_unique_views=32,prompt_views=2080,future_calls=2112,main_contexts=412,total_contexts=len(contexts),label_token_ids=[x[0] for x in labels],token_lengths={a:dict(min=min(v),max=max(v)) for a,v in lengths.items()},balance=balance,query_states=dict(collections.Counter(x['query']['requested_role'] for x in main)),routing_states=dict(collections.Counter(x['routing']['routing_state'] for x in main)),D_states=dict(collections.Counter(x['D']['state'] for x in main)),clean_order_pairs=dict(total=32,body_equal=sum(e['body_except_clause_equal'] for e in clean),layout_equal=sum(e['token_layout_equal'] for e in clean),eligible=sum(e['clean_order_eligible'] for e in clean)),native=dict(cached_contexts=len(contexts),new_calls=0),archive_unique_inputs=736,archive_comparisons=752,model_predictions=0,independent_evaluation=False)
 assert meta['routing_states']=={'UNIQUE':1020,'AMBIGUOUS':4};assert meta['D_states']=={'ANSWER':1000,'OPTION_AMBIGUOUS':20,'ABSTAIN_ROUTE':4}
 assert meta['clean_order_pairs']==dict(total=32,body_equal=32,layout_equal=32,eligible=32)
 return artifact,meta

def prepare():
 deny_model_loading();verify_external();assert not (BASE/'controls/ready.json').exists();assert not any((BASE/'results').iterdir())
 pub,refs,_=generate();audit(pub,refs);jsonl(BASE/'data/public/main.jsonl',pub);jsonl(BASE/'data/reference/main.jsonl',refs)
 save(BASE/'controls/algorithm-freeze.json',dict(at=now(),sources=sources(),reference_sha256=sha(BASE/'data/reference/main.jsonl')))
 artifact,meta=materialize()
 for name,value in artifact.items():
  if name.endswith('.jsonl'):jsonl(BASE/'data'/name,value)
  else:save(BASE/'data'/name,value)
 from overlap import overlap
 save(BASE/'data/overlap.json',overlap(artifact))
 lines=['P136 — Mevcut ajan sentetik referans taslakları; bağımsız insan gold değildir.','']
 for p,r in zip(pub,refs):lines.extend([p['id'],p['context'],p['question'],' | '.join(f'{chr(65+i)}) {v}' for i,v in enumerate(p['choices'])),f"REFERANS: {chr(65+r['target'])} / {r['answer']}",''])
 (BASE/'data/REFERENCE-REVIEW.txt').write_text('\n'.join(lines),encoding='utf-8')
 assert read(BASE/'controls/algorithm-freeze.json')['sources']==sources();verify_external()
 pins={p.relative_to(BASE/'data').as_posix():sha(p) for p in sorted((BASE/'data').rglob('*')) if p.is_file() and p.name!='manifest.json'}
 save(BASE/'data/manifest.json',{**meta,'files_sha256':pins,'sources':sources()})
 log('P136 data ready: 1024 rows, 2048 main views, 32 distinct sentinel views; SLM=0, native=0')

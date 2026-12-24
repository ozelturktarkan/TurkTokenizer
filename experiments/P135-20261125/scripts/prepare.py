"""Frozen native evidence and CPU tokenization; never load a language model."""
from common import *
from dataset import generate,audit
from matcher import context_view,parse_question,route,deterministic,WORDS,norm
from display_views import render_display_views
from native_cache import build_cache,load_cache,candidate
import collections,copy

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
 ii={x['id']:x for x in inputs};bb=[r for r in refs if 'B' in r['blocks']]
 keys=('object','order','actor_upper','verb_upper','rotation');idx={tuple(r[k] for k in keys):r for r in bb};assert len(idx)==64
 edges=[]
 for axis,first,last in [(1,'VSO','SVO'),(2,False,True),(3,False,True)]:
  for key,r in idx.items():
   if key[axis]!=first:continue
   other=list(key);other[axis]=last;s=idx[tuple(other)]
   for arm in ('SF','P0','G0','P0G0'):
    a,b=ii[r['id']],ii[s['id']]
    edge=dict(factor=keys[axis],before_id=r['id'],before_arm=arm,after_id=s['id'],after_arm=arm,body_except_clause_equal=without_clause(a['prompts'][arm])==without_clause(b['prompts'][arm]),token_layout_equal=a['layout'][arm]==b['layout'][arm])
    edge['clean_order_eligible']=axis==1 and arm=='P0G0' and edge['body_except_clause_equal'] and edge['token_layout_equal']
    edges.append(edge)
 for r in refs:
  if len(ii[r['id']]['ids'])!=4:continue
  for factor,a,b in [('P','SF','P0'),('P','G0','P0G0'),('G','SF','G0'),('G','P0','P0G0')]:
   edges.append(dict(factor=factor,before_id=r['id'],before_arm=a,after_id=r['id'],after_arm=b,token_layout_equal=ii[r['id']]['layout'][a]==ii[r['id']]['layout'][b],clean_order_eligible=False))
 assert collections.Counter(e['factor'] for e in edges)=={'order':128,'actor_upper':128,'verb_upper':128,'P':352,'G':352}
 return edges

def materialize():
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(MODEL/'tokenizer.json'));public,refs,calls=generate();balance=audit(public,refs,calls);cache=load_cache()
 oldctx={c['id']:c for c in rows(PREV/'data/public/context-evidence.jsonl')};oldinputs={r['id']:r for r in rows(PREV/'data/inputs/main.jsonl')+rows(PREV/'data/inputs/sentinel.jsonl')}
 contexts={};lengths=collections.defaultdict(list);views=collections.defaultdict(list)
 for c in calls:
  if c['arm'] not in views[c['id']]:views[c['id']].append(c['arm'])
 def process(pp,sentinel=False):
  out=[]
  for p in pp:
   cid=p['context_id'];old=oldinputs.get(p['id'])
   if cid not in contexts:
    if cid in oldctx:c=oldctx[cid];assert c['sentences']==p['sentences']
    else:
     bb=[cache['binding',s] for s in p['sentences']];c=dict(id=cid,sentences=p['sentences'],bindings=bb,view=context_view(p['sentences'],bb))
    assert context_view(c['sentences'],c['bindings'])==c['view'];contexts[cid]=c
   cv=contexts[cid]['view']
   cb=old['query_candidates'] if old else {m.group():candidate(cache,m.group()) for m in WORDS.finditer(p['question']) if norm(m.group()) not in ('kim','kimin')}
   opts=old['option_candidates'] if old else {s:candidate(cache,s) for s in p['choices'] if s!='Belirtilmedi'}
   q=parse_question(p['question'],cb);rt=route(q,cv);d=deterministic(q,rt,cv,p['choices'],opts)
   x=render_display_views(p['context'],p['question'],p['choices'],q,rt,cv);assert x['computed_field']==d['field']
   arms=['SF'] if sentinel else views[p['id']]
   for key in ('prompts','field_lines','body_sha256'):x[key]={a:x[key][a] for a in arms}
   ids={};layout={}
   for a in arms:
    enc=tok.encode(x['prompts'][a],add_special_tokens=False);ids[a]=enc.ids;assert 0<len(enc.ids)<=512,p['id'];layout[a]=token_layout(x['prompts'][a],enc);lengths[a].append(len(enc.ids))
   if old:
    assert x['prompts']['SF']==old['prompts']['SF'] and ids['SF']==old['ids']['SF'],p['id']
    for key in ('query','routing','D'):assert dict(query=q,routing=rt,D=d)[key]==old[key]
    for key in ('computed_field','display_field','cropping_applied','fallback_reason','field_line'):assert x[key]==old[key]
   out.append(dict(id=p['id'],context_id=cid,**x,ids=ids,layout=layout,query=q,routing=rt,D=d,query_candidates=cb,option_candidates=opts))
  return out
 main=process(public);sentpub=rows(PREV/'data/public/sentinel.jsonl');sent=process(sentpub,True)
 selection=read(PLAN/'referans-secimi.json');assert [r['id'] for r in sentpub]==selection['sentinel_ids']
 archive=[r for r in rows(PREV/'results/predictions.jsonl') if r['arm']=='SF' and (r['phase']=='main' and r['id'] in selection['old_diagnostic_ids'] or r['phase']=='sentinel_start')];assert len(archive)==144
 edges=design_edges(refs,main)
 artifact={'public/main.jsonl':public,'reference/main.jsonl':refs,'inputs/main.jsonl':main,'public/sentinel.jsonl':sentpub,'inputs/sentinel.jsonl':sent,'public/context-evidence.jsonl':[contexts[k] for k in sorted(contexts)],'call-order.jsonl':calls,'comparison-edges.jsonl':edges,'sentinels.json':selection['sentinel_ids'],'selection.json':selection,'reference/archived-SF.jsonl':archive}
 labels=[tok.encode(' '+a,add_special_tokens=False).ids for a in 'ABCD'];assert all(len(x)==1 for x in labels)
 from readout import validate_readout
 validate_readout([x[0] for x in labels])
 clean=[e for e in edges if e['factor']=='order' and e['before_arm']=='P0G0'];assert len(clean)==32
 meta=dict(rows=dict(main=256,sentinel=16),main_prompt_views=784,sentinel_unique_views=16,prompt_views=800,future_calls=816,main_contexts=28,total_contexts=len(contexts),label_token_ids=[x[0] for x in labels],token_lengths={a:dict(min=min(v),max=max(v)) for a,v in lengths.items()},balance=balance,query_states=dict(collections.Counter(x['query']['requested_role'] for x in main)),routing_states=dict(collections.Counter(x['routing']['routing_state'] for x in main)),D_states=dict(collections.Counter(x['D']['state'] for x in main)),clean_order_pairs=dict(total=32,body_equal=sum(e['body_except_clause_equal'] for e in clean),layout_equal=sum(e['token_layout_equal'] for e in clean),eligible=sum(e['clean_order_eligible'] for e in clean)),native=read(BASE/'data/native-evidence.json')['counts'],model_predictions=0,independent_evaluation=False)
 return artifact,meta

def prepare():
 deny_model_loading();verify_external();assert not (BASE/'controls/ready.json').exists();assert not any((BASE/'results').iterdir())
 pub,refs,calls=generate();audit(pub,refs,calls)
 jsonl(BASE/'data/public/main.jsonl',pub);jsonl(BASE/'data/reference/main.jsonl',refs)
 save(BASE/'controls/algorithm-freeze.json',dict(at=now(),sources=sources(),reference_sha256=sha(BASE/'data/reference/main.jsonl')))
 if not (BASE/'data/native-evidence.json').exists():build_cache(pub)
 artifact,meta=materialize()
 for name,value in artifact.items():
  if name.endswith('.jsonl'):jsonl(BASE/'data'/name,value)
  else:save(BASE/'data'/name,value)
 from overlap import overlap
 save(BASE/'data/overlap.json',overlap(artifact))
 lines=['P135 — Ajan sentetik referans taslağı; bağımsız insan gold değildir.','']
 for p,r in zip(pub,refs):lines.extend([p['id'],p['context'],p['question'],' | '.join(f'{chr(65+i)}) {v}' for i,v in enumerate(p['choices'])),f"REFERANS: {chr(65+r['target'])} / {r['answer']}",''])
 (BASE/'data/REFERENCE-REVIEW.txt').write_text('\n'.join(lines),encoding='utf-8')
 assert read(BASE/'controls/algorithm-freeze.json')['sources']==sources()
 pins={p.relative_to(BASE/'data').as_posix():sha(p) for p in sorted((BASE/'data').rglob('*')) if p.is_file() and p.name!='manifest.json'}
 save(BASE/'data/manifest.json',{**meta,'files_sha256':pins,'sources':sources()})
 log('P135 data ready: 256 public rows, 784 main views, 16 SF sentinels. SLM=0')

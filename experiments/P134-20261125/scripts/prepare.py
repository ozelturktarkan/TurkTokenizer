"""Reproduce frozen regression and build fixed diagnostic inputs; no SLM."""
from common import *
from dataset import generate,audit
from matcher import context_view,parse_question,route,deterministic,WORDS,norm
from role_views import render_role_views
from native_cache import build_cache,load_cache,candidate
from shape import ARMS
import collections

def materialize():
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(MODEL/'tokenizer.json'));pub,ref=generate();balance=audit(pub,ref);cache=load_cache()
 oldcontexts={c['id']:c for c in rows(R1/'data/public/context-evidence.jsonl')}
 artifact={};contexts={};lengths=collections.defaultdict(list)
 def process(pp,old=None):
  out=[]
  for p in pp:
   cid=p['context_id']
   if cid not in contexts:
    if old is not None:c=oldcontexts[cid];assert c['sentences']==p['sentences']
    else:
     bb=[cache['binding',s] for s in p['sentences']];c=dict(id=cid,sentences=p['sentences'],bindings=bb,view=context_view(p['sentences'],bb))
    assert context_view(c['sentences'],c['bindings'])==c['view'];contexts[cid]=c
   cv=contexts[cid]['view'];o=old[p['id']] if old is not None else None
   cb=o['query_candidates'] if o else {m.group():candidate(cache,m.group()) for m in WORDS.finditer(p['question']) if norm(m.group()) not in ('kim','kimin')}
   opts=o['option_candidates'] if o else {s:candidate(cache,s) for s in p['choices'] if s!='Belirtilmedi'}
   q=parse_question(p['question'],cb);rt=route(q,cv);d=deterministic(q,rt,cv,p['choices'],opts)
   x=render_role_views(p['context'],p['question'],p['choices'],q,rt,cv)
   assert x['computed_field']==d['field']
   ids={a:tok.encode(x['prompts'][a],add_special_tokens=False).ids for a in ARMS}
   assert all(0<len(v)<=512 for v in ids.values()),p['id'];assert len(ids['K'])==len(ids['U'])
   assert len(ids['K'])-len(ids['SF'])==11
   if o:
    assert q==o['query'] and rt==o['routing'] and d==o['D']
    assert x['prompts']['SF']==o['prompts']['SF'] and ids['SF']==o['ids']['SF']
    for k in ('field_line','computed_field','display_field','cropping_applied','fallback_reason'):assert x[k]==o[k]
   for a,v in ids.items():lengths[a].append(len(v))
   out.append(dict(id=p['id'],context_id=cid,**x,ids=ids,query=q,routing=rt,D=d,query_candidates=cb,option_candidates=opts))
  return out
 selection=read(PLAN/'secim-listesi.json')
 for split in ('main','sentinel'):
  pp=rows(R1/f'data/public/{split}.jsonl');ii={r['id']:r for r in rows(R1/f'data/inputs/{split}.jsonl')}
  assert [r['id'] for r in pp]==selection['regression_ids' if split=='main' else 'sentinel_ids']
  out=process(pp,ii)
  if split=='main':
   artifact['public/regression.jsonl']=pp;artifact['inputs/regression.jsonl']=out;artifact['reference/regression.jsonl']=rows(R1/'data/reference/main.jsonl')
  else:artifact['public/sentinel.jsonl']=pp;artifact['inputs/sentinel.jsonl']=out
 diagnostic=process(pub)
 artifact['public/diagnostic.jsonl']=pub;artifact['inputs/diagnostic.jsonl']=diagnostic;artifact['reference/diagnostic.jsonl']=ref
 for category in ('public','inputs','reference'):artifact[category+'/main.jsonl']=artifact[category+'/regression.jsonl']+artifact[category+'/diagnostic.jsonl']
 artifact['public/context-evidence.jsonl']=[contexts[k] for k in sorted(contexts)]
 artifact['sentinels.json']=selection['sentinel_ids'];artifact['selection.json']=selection
 archive=[r for r in rows(R1/'results/predictions.jsonl') if r['arm']=='SF' and r['phase'] in ('main','sentinel_start')]
 assert len(archive)==304;artifact['reference/archived-SF.jsonl']=archive
 artifact['reference/archived-N.jsonl']=[{'id':r['id'],'prediction':r['predictions']['N']} for r in rows(R1/'results/all-288-questions.jsonl')]
 labels=[tok.encode(' '+a,add_special_tokens=False).ids for a in 'ABCD']
 from readout import validate_readout
 assert all(len(x)==1 for x in labels);validate_readout([x[0] for x in labels])
 meta=dict(rows=dict(main=416,regression=288,diagnostic=128,sentinel=16),contexts=len(contexts),prompt_views=1296,main_prompt_views=1248,sentinel_unique_views=48,label_token_ids=[x[0] for x in labels],token_lengths={a:dict(min=min(v),max=max(v)) for a,v in lengths.items()},balance=balance,routing_states=dict(collections.Counter(r['routing']['routing_state'] for r in artifact['inputs/main.jsonl'])),diagnostic_routing=dict(collections.Counter(r['routing']['routing_state'] for r in diagnostic)),D_states=dict(collections.Counter(r['D']['state'] for r in artifact['inputs/main.jsonl'])),cropped_main=sum(r['cropping_applied'] for r in artifact['inputs/main.jsonl']),native=read(BASE/'data/native-evidence.json')['counts'],model_predictions=0,status='SEEN_DEVELOPMENT_AND_HYPOTHESIS_DIAGNOSTIC_ONLY')
 return artifact,meta

def prepare():
 deny_model_loading();verify_external();assert not (BASE/'controls/ready.json').exists()
 assert not any((BASE/'results').iterdir())
 public,refs=generate();audit(public,refs)
 # Reference values committed before native calls; never passed to native/router/renderer.
 jsonl(BASE/'data/reference/diagnostic.jsonl',refs);jsonl(BASE/'data/public/diagnostic.jsonl',public)
 save(BASE/'controls/algorithm-freeze.json',dict(at=now(),sources=sources(),references_sha256=sha(BASE/'data/reference/diagnostic.jsonl')))
 if not (BASE/'data/native-evidence.json').exists():build_cache(public)
 artifact,meta=materialize()
 for name,value in artifact.items():
  if name.endswith('.jsonl'):jsonl(BASE/'data'/name,value)
  else:save(BASE/'data'/name,value)
 from overlap import overlap
 save(BASE/'data/overlap.json',overlap(artifact))
 lines=['P134 — Ajan sentetik referans taslağı; insan gold veya bağımsız sonuç değildir.','']
 for p,r in zip(public,refs):lines.extend([p['id'],p['context'],p['question'],' | '.join(f'{chr(65+i)}) {v}' for i,v in enumerate(p['choices'])),f"REFERANS: {chr(65+r['target'])} / {r['answer']}",''])
 (BASE/'data/REFERENCE-REVIEW.txt').write_text('\n'.join(lines),encoding='utf-8')
 assert read(BASE/'controls/algorithm-freeze.json')['sources']==sources()
 pins={p.relative_to(BASE/'data').as_posix():sha(p) for p in sorted((BASE/'data').rglob('*')) if p.is_file() and p.name!='manifest.json'}
 save(BASE/'data/manifest.json',{**meta,'files_sha256':pins,'sources':sources()})
 log('P134 data ready: 128 diagnostic + 288 unchanged regression + 16 sentinel. SLM=0')
"""Overlap with historical training and already seen development; never opens closed TEST."""
from common import *
import re,collections

def norm(s):return ' '.join(re.sub(r'\[C[123]\]','',s).replace('I','ı').replace('İ','i').lower().split())
def overlap(artifact):
 corpus=[]
 def add(label,r,contexts,question,prompts):corpus.append(dict(source=label,id=r['id'],context='\n'.join(contexts),clauses=contexts,question=question,prompts=prompts))
 for filename in ('train','eval'):
  # P129 eval is an archived, already inspected development source, not the project's closed TEST.
  for r in rows(EXP/f'P129-20260924/data/{filename}.jsonl'):
   prompt=r['prompt'];ctx,tail=prompt.split('\nSoru: ',1);q=tail.split('\n',1)[0]
   sentences=re.findall(r'[^.!?]+[.!?]',ctx)
   add('P129/'+filename,r,[s.strip() for s in sentences],q,[prompt])
 for filename in ('train','dev'):
  for r in rows(EXP/f'P131-20261125/data/{filename}.jsonl'):
   add('P131/'+filename,r,[s.split('] ',1)[-1] for s in r['context'].splitlines()],r['question'],list(r['prompts'].values()))
 for filename in ('dev','new_assessment','old_regression'):
  ii={r['id']:r for r in rows(OLD/f'data/inputs/{filename}.jsonl')}
  for r in rows(OLD/f'data/public/{filename}.jsonl'):add('P132/'+filename,r,r['sentences'],r['question'],list(ii[r['id']]['prompts'].values()))
 for filename in ('main','sentinel'):
  ii={r['id']:r for r in rows(R1/f'data/inputs/{filename}.jsonl')}
  for r in rows(R1/f'data/public/{filename}.jsonl'):add('P133/'+filename,r,r['sentences'],r['question'],list(ii[r['id']]['prompts'].values()))
 indexes={kind:collections.defaultdict(list) for kind in ('context','question','target_clause','prompt')}
 for r in corpus:
  key=r['source']+':'+r['id']
  for kind,vals in [('context',[r['context']]),('question',[r['question']]),('target_clause',r['clauses']),('prompt',r['prompts'])]:
   for val in set(vals):indexes[kind][norm(val)].append(key)
 out=[];pp={r['id']:r for r in artifact['public/diagnostic.jsonl']}
 for r in artifact['inputs/diagnostic.jsonl']:
  p=pp[r['id']]
  hits={k:sorted(set(indexes[k].get(norm(v),[]))) for k,v in [('context','\n'.join(p['sentences'])),('question',p['question']),('target_clause',p['sentences'][2])]}
  hits['prompt']={a:sorted(set(indexes['prompt'].get(norm(v),[]))) for a,v in r['prompts'].items()}
  out.append(dict(id=r['id'],hits=hits))
 duplicates=collections.defaultdict(list)
 for r in artifact['inputs/main.jsonl']:
  for a,p in r['prompts'].items():duplicates[digest(p)].append(dict(id=r['id'],arm=a))
 return dict(status='PASS_AUDITED_NOT_INDEPENDENT',normalization='Turkish lowercase, whitespace fold, C labels removed; clause hit matches any historical clause, not inferred historical target.',sources=dict(collections.Counter(r['source'] for r in corpus)),diagnostic_rows=128,rows=out,matched_rows={k:sum(bool(r['hits'][k]) for r in out) for k in ('context','question','target_clause')},prompt_matched_rows={a:sum(bool(r['hits']['prompt'][a]) for r in out) for a in ('SF','K','U')},exact_main_prompt_duplicate_groups=[v for v in duplicates.values() if len(v)>1],duplicates_dropped=False,closed_TEST_accessed=False)
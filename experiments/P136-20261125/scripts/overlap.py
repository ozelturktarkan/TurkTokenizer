"""Seen development/training overlap; preserve all IDs, never access closed TEST."""
from common import *
import re,collections
def norm(s):return ' '.join(re.sub(r'\[C[123]\]','',s).replace('I','ı').replace('İ','i').lower().split())
def overlap(artifact):
 corpus=[]
 def add(source,r,ss,q,prompts):corpus.append(dict(source=source,id=r['id'],context='\n'.join(ss),clauses=ss,question=q,prompts=prompts))
 for split in ('train','eval'):
  for r in rows(EXP/f'P129-20260924/data/{split}.jsonl'):
   c,q=r['prompt'].split('\nSoru: ',1);add('P129/'+split,r,[s.strip() for s in re.findall(r'[^.!?]+[.!?]',c)],q.split('\n',1)[0],[r['prompt']])
 for split in ('train','dev'):
  for r in rows(EXP/f'P131-20261125/data/{split}.jsonl'):add('P131/'+split,r,[s.split('] ',1)[-1] for s in r['context'].splitlines()],r['question'],list(r['prompts'].values()))
 for source,path,splits in [('P132',OLD,('dev','new_assessment','old_regression')),('P133',R1,('main','sentinel')),('P135',PREV,('main','sentinel'))]:
  for split in splits:
   ii={r['id']:r for r in rows(path/f'data/inputs/{split}.jsonl')}
   for r in rows(path/f'data/public/{split}.jsonl'):add(source+'/'+split,r,r['sentences'],r['question'],list(ii[r['id']]['prompts'].values()))
 indexes={mode:{kind:collections.defaultdict(list) for kind in ('context','question','selected_clause','prompt')} for mode in ('exact','normalized')}
 for r in corpus:
  rid=r['source']+':'+r['id']
  for kind,vals in [('context',[r['context']]),('question',[r['question']]),('selected_clause',r['clauses']),('prompt',r['prompts'])]:
   for v in set(vals):
    for mode in indexes:indexes[mode][kind][v if mode=='exact' else norm(v)].append(rid)
 pp={r['id']:r for r in artifact['public/main.jsonl']};out=[];duplicates=collections.defaultdict(list);tokens=collections.defaultdict(list)
 for split in ('main','sentinel'):
  for x in artifact[f'inputs/{split}.jsonl']:
   for a,v in x['prompts'].items():duplicates[digest(v)].append(dict(split=split,id=x['id'],arm=a));tokens[digest(x['ids'][a])].append(dict(split=split,id=x['id'],arm=a))
   if split!='main':continue
   p=pp[x['id']];hits={};event=x['routing']['selected_event_id'];clause=p['sentences'][int(event[1:])-1] if event else None
   for mode,ix in indexes.items():
    key=lambda s:s if mode=='exact' else norm(s)
    hits[mode]={k:sorted(set(ix[k].get(key(v),[]))) for k,v in [('context','\n'.join(p['sentences'])),('question',p['question'])]}
    hits[mode]['selected_clause']=sorted(set(ix['selected_clause'].get(key(clause),[]))) if clause else None
    hits[mode]['prompt']={a:sorted(set(ix['prompt'].get(key(v),[]))) for a,v in x['prompts'].items()}
   out.append(dict(id=x['id'],selected_event_id=event,hits=hits))
 return dict(status='AUDITED_SEEN_REGRESSION_NOT_INDEPENDENT',rows=out,sources=dict(collections.Counter(r['source'] for r in corpus)),exact_prompt_duplicate_groups=[g for g in duplicates.values() if len(g)>1],exact_token_duplicate_groups=[g for g in tokens.values() if len(g)>1],distinct_token_inputs=len(tokens),scheduled_id_views=2080,normalization='Turkish lowercase, whitespace fold, C labels removed; normalized hits collapse case variants.',clause_scope='Frozen router-selected clause against historical clauses; null for ambiguous route, no gold event substitution.',old_P129_eval_is_seen_development=True,closed_TEST_accessed=False,duplicates_dropped=False)

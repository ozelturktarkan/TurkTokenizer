"""Historical development/training overlap; no closed TEST access."""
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
 for source,path,splits in [('P132',OLD,('dev','new_assessment','old_regression')),('P133',R1,('main','sentinel')),('P134',PREV,('main','sentinel'))]:
  for split in splits:
   ii={r['id']:r for r in rows(path/f'data/inputs/{split}.jsonl')}
   for r in rows(path/f'data/public/{split}.jsonl'):add(source+'/'+split,r,r['sentences'],r['question'],list(ii[r['id']]['prompts'].values()))
 indexes={mode:{kind:collections.defaultdict(list) for kind in ('context','question','target_clause','prompt')} for mode in ('exact','normalized')}
 for r in corpus:
  rid=r['source']+':'+r['id']
  for kind,vals in [('context',[r['context']]),('question',[r['question']]),('target_clause',r['clauses']),('prompt',r['prompts'])]:
   for v in set(vals):
    for mode in indexes:indexes[mode][kind][v if mode=='exact' else norm(v)].append(rid)
 pp={r['id']:r for r in artifact['public/main.jsonl']};out=[];duplicates=collections.defaultdict(list)
 for x in artifact['inputs/main.jsonl']:
  p=pp[x['id']];hits={}
  for mode,ix in indexes.items():
   key=lambda s:s if mode=='exact' else norm(s)
   hits[mode]={k:sorted(set(ix[k].get(key(v),[]))) for k,v in [('context','\n'.join(p['sentences'])),('question',p['question']),('target_clause',p['sentences'][2])]}
   hits[mode]['prompt']={a:sorted(set(ix['prompt'].get(key(v),[]))) for a,v in x['prompts'].items()}
  out.append(dict(id=x['id'],hits=hits))
  for a,v in x['prompts'].items():duplicates[digest(v)].append(dict(id=x['id'],arm=a))
 return dict(status='AUDITED_SEEN_DIAGNOSTIC_NOT_INDEPENDENT',rows=out,sources=dict(collections.Counter(r['source'] for r in corpus)),exact_main_duplicate_groups=[g for g in duplicates.values() if len(g)>1],normalization='Turkish lowercase, whitespace fold, C labels removed; normalized overlap intentionally collapses case variants.',old_P129_eval_is_seen_development=True,closed_TEST_accessed=False,duplicates_dropped=False)

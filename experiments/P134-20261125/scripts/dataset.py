"""Fixed agent reference design; no matcher or native/model dependency."""
from common import *
import itertools,collections

def generate():
 cells=read(PLAN/'tasarim-hucreleri.json');public=[];refs=[]
 for i,c in enumerate(cells['semantic_cells']):
  for order in ('VSO','SVO'):
   cid=f'diag:C{i:02}:{order}';sentences=config()['factorial']['full_context_distractors']
   sentences=[s.split('] ',1)[1] for s in sentences]+[c[order+'_example']]
   for role in ('subject','owner'):
    for rotation,choices in enumerate(cells['option_rotations']):
     rid=f'{cid}:{role}:R{rotation}';answer=c[role+'_expected'];present=c['owner_presence']=='present'
     public.append(dict(id=rid,context_id=cid,context='\n'.join(f'[C{k+1}] '+s for k,s in enumerate(sentences)),sentences=sentences,question=c[role+'_question'],choices=choices))
     refs.append(dict(id=rid,family_id=f"diag:{c['actor']}:{c['object']}",semantic_cell=i,semantic_question=f'{cid}:{role}',split='diagnostic',cohort='diagnostic',actor=c['actor'],object=c['object'],owner_present=present,order=order,rotation=rotation,role=role,category='subject' if role=='subject' else 'owner_present' if present else 'owner_absent',target=choices.index(answer),answer=answer,target_event_reference_only=2,reference_status='AGENT_SYNTHETIC_DRAFT_NOT_HUMAN_GOLD'))
 assert len(public)==len(refs)==128
 return public,refs

def audit(public,refs):
 assert len({r['id'] for r in public})==128 and len({r['context_id'] for r in public})==16
 assert [r['id'] for r in public]==[r['id'] for r in refs]
 assert collections.Counter(r['category'] for r in refs)=={'subject':64,'owner_present':32,'owner_absent':32}
 assert collections.Counter(r['target'] for r in refs)=={0:32,1:32,2:32,3:32}
 groups=collections.defaultdict(list)
 for p,r in zip(public,refs):
  assert p['choices'][r['target']]==r['answer'] and set(p)=={'id','context_id','context','sentences','question','choices'}
  assert set(p['choices'])=={'ressam','yazar','memur','Belirtilmedi'}
  assert p['sentences'][:2]==['Öğrencinin kitabını doktor okudu.','Doktorun bardağını öğrenci aldı.']
  groups[r['semantic_question']].append(r)
 assert len(groups)==32 and all(sorted(r['target'] for r in rr)==[0,1,2,3] for rr in groups.values())
 keys={(r['actor'],r['object'],r['owner_present'],r['order'],r['role'],r['rotation']) for r in refs}
 assert len(keys)==128
 edges={}
 for axis,pair in [(0,('ressam','yazar')),(1,('resim','tahta')),(2,(True,False))]:
  count=0
  for k in keys:
   if k[axis]!=pair[0]:continue
   other=list(k);other[axis]=pair[1];assert tuple(other) in keys;count+=1
  assert count==64;edges[['actor','object','presence'][axis]]=count
 return dict(status='PASS',rows=128,contexts=16,semantic_questions=32,cells=8,categories=dict(collections.Counter(r['category'] for r in refs)),correct_letters_each=32,matched_edges=edges,independent_evaluation=False)
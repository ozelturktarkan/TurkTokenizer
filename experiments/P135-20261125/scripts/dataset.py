"""Frozen P135 factor design; public inputs and agent references stay separate."""
from common import *
import itertools,collections,copy

def generate():
 oldp={r['id']:r for r in rows(PREV/'data/public/diagnostic.jsonl')};oldr={r['id']:r for r in rows(PREV/'data/reference/diagnostic.jsonl')}
 idx={(r['actor'],r['object'],r['owner_present'],r['order'],r['role'],r['rotation']):rid for rid,r in oldr.items()}
 opts=config()['options'];perms=opts['all_permutations_lexicographic_base_index'];rots=opts['B_C_rotations'];selection=read(PLAN/'referans-secimi.json')
 public={};refs={};calls=[];seen=set();members=collections.defaultdict(list)
 def natural(order):return (False,True) if order=='VSO' else (True,False)
 def add(p,r,block,arms):
  rid=p['id'];assert set(p)=={'id','context_id','context','sentences','question','choices'}
  if rid in public:assert public[rid]==p and refs[rid]['target']==r['target']
  else:public[rid]=p;refs[rid]=r
  if block not in members[rid]:members[rid].append(block)
  for arm in arms:
   if (rid,arm) not in seen:calls.append(dict(id=rid,arm=arm,first_block=block));seen.add((rid,arm))
 def make(obj,order,ac,vc,choices,origin=None):
  oldid=idx['ressam',obj,False,order,'subject',0];p=copy.deepcopy(oldp[oldid]);r=copy.deepcopy(oldr[oldid]);rotation=next((i for i,v in enumerate(rots) if choices==v),None)
  natural_case=(ac,vc)==natural(order)
  if natural_case and rotation is not None:
   rid=idx['ressam',obj,False,order,'subject',rotation];p=copy.deepcopy(oldp[rid]);r=copy.deepcopy(oldr[rid])
  elif natural_case:
   rid=f'perm:{obj}:{order}:P{perms.index(choices):02}';p['id']=rid;r['id']=rid
  else:
   cid=f'case:{obj}:{order}:S{int(ac)}:V{int(vc)}';rid=f'{cid}:R{rotation}';actor='Ressam' if ac else 'ressam';verb='Sildi' if vc else 'sildi';ob='resmi' if obj=='resim' else 'tahtayı'
   sentence=f'{verb} {actor} {ob}.' if order=='VSO' else f'{actor} {verb} {ob}.'
   p.update(id=rid,context_id=cid,sentences=p['sentences'][:2]+[sentence]);p['context']='\n'.join(f'[C{i+1}] '+s for i,s in enumerate(p['sentences']));r['id']=rid
  p['choices']=list(choices);r.update(target=choices.index('ressam'),answer='ressam',rotation=rotation,actor_upper=ac,verb_upper=vc,permutation=perms.index(choices),category='subject_owner_absent',archive_id=rid if rid in oldp else None,semantic_question=f'{p["context_id"]}:subject')
  return p,r
 for obj,order,choices in itertools.product(('resim','tahta'),('VSO','SVO'),perms):
  ac,vc=natural(order);p,r=make(obj,order,ac,vc,choices);add(p,r,'A',['SF'])
 for obj,order,ac,vc,choices in itertools.product(('resim','tahta'),('VSO','SVO'),(False,True),(False,True),rots):
  p,r=make(obj,order,ac,vc,choices);add(p,r,'B',['SF','P0','G0','P0G0'])
 for rid in selection['guard_ids']:
  p=copy.deepcopy(oldp[rid]);r=copy.deepcopy(oldr[rid]);ac,vc=natural(r['order'])
  r.update(actor_upper=ac,verb_upper=vc,permutation=perms.index(p['choices']),archive_id=rid,category=('subject_owner_present' if r['owner_present'] else 'subject_owner_absent') if r['role']=='subject' else 'owner_present' if r['owner_present'] else 'owner_absent')
  add(p,r,'C',['SF','P0','G0','P0G0'])
 for rid in refs:refs[rid]['blocks']=members[rid]
 return list(public.values()),list(refs.values()),calls

def audit(public,refs,calls):
 assert len(public)==len(refs)==256 and len(calls)==784
 assert len({(c['id'],c['arm']) for c in calls})==784
 assert [r['id'] for r in public]==[r['id'] for r in refs]
 pp={r['id']:r for r in public};rr={r['id']:r for r in refs}
 assert len({r['context_id'] for r in public})==28
 assert collections.Counter(c['arm'] for c in calls)=={'SF':256,'P0':176,'G0':176,'P0G0':176}
 assert collections.Counter(c['first_block'] for c in calls)=={'A':96,'B':240,'C':448}
 assert collections.Counter(rr[c['id']]['category'] for c in calls)=={'subject_owner_absent':400,'subject_owner_present':128,'owner_present':128,'owner_absent':128}
 assert collections.Counter(rr[c['id']]['target'] for c in calls)=={0:196,1:196,2:196,3:196}
 for r in refs:
  p=pp[r['id']];assert p['choices'][r['target']]==r['answer']
  assert set(p)=={'id','context_id','context','sentences','question','choices'}
 for obj,order in itertools.product(('resim','tahta'),('VSO','SVO')):
  group=[r for r in refs if 'A' in r['blocks'] and (r['object'],r['order'])==(obj,order)];assert len(group)==24
  pairs=collections.Counter((pp[r['id']]['choices'].index('ressam'),pp[r['id']]['choices'].index('Belirtilmedi')) for r in group)
  assert len(pairs)==12 and set(pairs.values())=={2} and all(a!=b for a,b in pairs)
 return dict(status='PASS',public_rows=256,main_views=784,contexts=28,original_archive_rows=sum(bool(r['archive_id']) for r in refs),independent_evaluation=False)

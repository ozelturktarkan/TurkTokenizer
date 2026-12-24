"""Select existing P136 records only; no label, source or candidate generation."""
from common import *
import copy,collections,itertools

def category(r):return ('subject_owner_present' if r['owner_present'] else 'subject_owner_absent') if r['role']=='subject' else ('owner_present' if r['owner_present'] else 'owner_absent')
def generate():
 selection=read(PLAN/'secim-listesi.json');allp={};allr={};provenance={}
 for run,split in [(OLD,'old_regression'),(OLD,'new_assessment'),(PREV,'main')]:
  pp=rows(run/f'data/public/{split}.jsonl');rr=rows(run/f'data/reference/{split}.jsonl')
  assert [r['id'] for r in pp]==[r['id'] for r in rr]
  for p,r in zip(pp,rr):
   rid=p['id'];assert rid not in allp;allp[rid]=p;allr[rid]=r
   provenance[rid]=dict(id=rid,run=str(run),public=f'data/public/{split}.jsonl',reference=f'data/reference/{split}.jsonl',cached_input=f'data/inputs/{split}.jsonl')
 memberships={}
 for section,key in [('regression_old','regression_old_512'),('regression_seen_new','regression_new_seen_256'),('full24','full24_96'),('local_bridge','local_bridge_160')]:
  for rid in selection[key]:assert rid not in memberships;memberships[rid]=section
 p133={r['id']:r['cohort'] for r in rows(R1/'data/reference/main.jsonl')}
 public=[];refs=[];prov=[]
 for rid in selection['main_order']:
  p=copy.deepcopy(allp[rid]);r=copy.deepcopy(allr[rid]);assert r['target'] in range(4) and p['choices'][r['target']]==r['answer']
  r.update(source_category=r['category'],category=category(r),section=memberships[rid],source_run=provenance[rid]['run'],p133_cohort=p133.get(rid))
  public.append(p);refs.append(r);prov.append(provenance[rid])
 return public,refs,prov

def audit(public,refs):
 selection=read(PLAN/'secim-listesi.json');assert len(public)==len(refs)==1024
 assert [r['id'] for r in public]==[r['id'] for r in refs]==selection['main_order']
 assert len({r['id'] for r in public})==1024 and len({r['context_id'] for r in public})==412
 assert collections.Counter(r['section'] for r in refs)=={'regression_old':512,'regression_seen_new':256,'full24':96,'local_bridge':160}
 assert collections.Counter(r['category'] for r in refs)=={'subject_owner_present':224,'subject_owner_absent':352,'owner_present':224,'owner_absent':224}
 assert collections.Counter(r['target'] for r in refs)=={i:256 for i in range(4)}
 pp={r['id']:r for r in public}
 for r in public:assert set(r)=={'id','context_id','context','sentences','question','choices'}
 for r in refs:assert pp[r['id']]['choices'][r['target']]==r['answer']
 for r in rows(R1/'data/public/main.jsonl'):assert r==pp[r['id']]
 refmap={r['id']:r for r in refs}
 for r in rows(R1/'data/reference/main.jsonl'):
  for k in ('target','answer','role','owner_present','target_event_reference_only'):assert r[k]==refmap[r['id']][k],(r['id'],k)
 assert collections.Counter(r['p133_cohort'] for r in refs if r['p133_cohort'])=={'stress':160,'controls':128}
 reg=[r for r in refs if r['section'].startswith('regression')];families=collections.Counter(r['family_id'] for r in reg);assert len(families)==96 and set(families.values())=={8}
 for obj,order in itertools.product(('resim','tahta'),('VSO','SVO')):
  rr=[r for r in refs if r['section']=='full24' and (r['object'],r['order'])==(obj,order)];opts=[tuple(pp[r['id']]['choices']) for r in rr];assert len(opts)==len(set(opts))==24
  pairs=collections.Counter((o.index('ressam'),o.index('Belirtilmedi')) for o in opts);assert len(pairs)==12 and set(pairs.values())=={2}
  assert all(a!=b for a,b in pairs)
  for value in ('ressam','yazar','memur','Belirtilmedi'):assert collections.Counter(o.index(value) for o in opts)=={i:6 for i in range(4)}
 return dict(status='PASS',main_rows=1024,main_contexts=412,regression_families=96,P133_subset_exact=288,option_blocks=4,option_permutations_each=24,labels_unchanged=True,independent_evaluation=False)

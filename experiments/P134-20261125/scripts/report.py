"""Paired seen-regression and lexical diagnostics. Never performs model inference."""
from common import *
from shape import ARMS
import collections,itertools
PAIRS=(('SF','K'),('SF','U'),('U','K'))

def correct(r,a):return r['predictions'][a]==r['target']
def totals(rr,a):
 n=len(rr);c=sum(correct(r,a) for r in rr);u=sum(r['predictions'][a] is None for r in rr)
 return dict(n=n,correct=c,wrong=n-c-u,abstain=u,accuracy=c/n if n else None)
def transition(r,a,b):
 x,y=correct(r,a),correct(r,b)
 return 'fixed' if not x and y else 'broken' if x and not y else 'wrong_to_other_wrong' if not x and not y and r['predictions'][a]!=r['predictions'][b] else 'unchanged'
def delta(rr,a,b):return sum(int(correct(r,b))-int(correct(r,a)) for r in rr)/len(rr) if rr else None

def summary_group(rr):
 arms=[a for a in (*ARMS,'D','N') if all(a in r['predictions'] for r in rr)]
 return dict(rows=len(rr),totals={a:totals(rr,a) for a in arms},categories={cat:{a:totals([r for r in rr if r['category']==cat],a) for a in arms} for cat in ('subject','owner_present','owner_absent')},changes={b+'-'+a:{kind:[r['id'] for r in rr if transition(r,a,b)==kind] for kind in ('fixed','broken','wrong_to_other_wrong','unchanged')} for a,b in PAIRS},absence_diagnostics={a:dict(subject_false_absence=sum(r['category']=='subject' and r['predictions'][a] is not None and r['choices'][r['predictions'][a]]=='Belirtilmedi' for r in rr),owner_present_false_absence=sum(r['category']=='owner_present' and r['predictions'][a] is not None and r['choices'][r['predictions'][a]]=='Belirtilmedi' for r in rr),owner_absent_person=sum(r['category']=='owner_absent' and r['predictions'][a] is not None and r['choices'][r['predictions'][a]]!='Belirtilmedi' for r in rr)) for a in arms})

def bootstrap(rr):
 import numpy as np
 rng=np.random.default_rng(13420261125);samples=np.zeros((10000,3));strata=collections.defaultdict(list)
 for r in rr:strata[r['cohort'],r['split']].append(r)
 for ss in strata.values():
  groups=collections.defaultdict(list)
  for r in ss:groups[r['family_id']].append(r)
  assert all(len(g)==8 for g in groups.values())
  values=np.array([[delta(groups[f],a,b) for a,b in PAIRS] for f in sorted(groups)])
  samples+=values[rng.integers(0,len(values),size=(10000,len(values)))].mean(axis=1)*len(ss)/len(rr)
 ci=np.quantile(samples,[.025,.975],axis=0)
 return dict(seed=13420261125,repeats=10000,strata='cohort x original source',interpretation='descriptive seen-family variability; not independent generalization',effects={b+'-'+a:dict(delta=delta(rr,a,b),percentile95=ci[:,i].tolist()) for i,(a,b) in enumerate(PAIRS)})

def factor_edges(rr):
 fields=('actor','object','owner_present','order','role','rotation');lookup={tuple(r[f] for f in fields):r for r in rr};assert len(lookup)==128
 edges=[]
 for axis,first,last in [(0,'ressam','yazar'),(1,'resim','tahta'),(2,False,True)]:
  for key,r in lookup.items():
   if key[axis]!=first:continue
   other=list(key);other[axis]=last;s=lookup[tuple(other)]
   for a in ARMS:edges.append(dict(factor=fields[axis],arm=a,before_id=r['id'],after_id=s['id'],before_correct=correct(r,a),after_correct=correct(s,a),delta=int(correct(s,a))-int(correct(r,a)),before_answer=r['choices'][r['predictions'][a]],after_answer=s['choices'][s['predictions'][a]],before_gold=r['answer'],after_gold=s['answer']))
 assert len(edges)==576;return edges

def interactions(rr):
 def acc(a,actor,obj,present):
  ss=[r for r in rr if r['actor']==actor and r['object']==obj and r['owner_present']==present and r['role']=='subject'];assert len(ss)==8
  return sum(correct(r,a) for r in ss)/8
 lexical={a:{str(p): (acc(a,'yazar','resim',p)-acc(a,'ressam','resim',p))-(acc(a,'yazar','tahta',p)-acc(a,'ressam','tahta',p)) for p in (False,True)} for a in ARMS}
 absence=[]
 for actor,obj,role in itertools.product(('ressam','yazar'),('resim','tahta'),('subject','owner')):
  sub={p:[r for r in rr if (r['actor'],r['object'],r['role'],r['owner_present'])==(actor,obj,role,p)] for p in (False,True)}
  assert all(len(v)==8 for v in sub.values())
  for a,b in PAIRS:absence.append(dict(actor=actor,object=obj,role=role,contrast=b+'-'+a,owner_absent_gain=delta(sub[False],a,b),owner_present_gain=delta(sub[True],a,b),difference=delta(sub[False],a,b)-delta(sub[True],a,b)))
 return dict(lexical_by_arm=lexical,lexical_instruction_interaction={b+'-'+a:{str(p):lexical[b][str(p)]-lexical[a][str(p)] for p in (False,True)} for a,b in PAIRS},absence_instruction_interaction=absence)

def build_records(preds):
 main={(r['id'],r['arm']):r for r in preds if r['phase']=='main'};assert len(main)==1248
 inp={r['id']:r for r in rows(BASE/'data/inputs/main.jsonl')};pub={r['id']:r for r in rows(BASE/'data/public/main.jsonl')};prior={r['id']:r['prediction'] for r in rows(BASE/'data/reference/archived-N.jsonl')};records=[]
 for ref in rows(BASE/'data/reference/main.jsonl'):
  rid=ref['id'];x=inp[rid];p=pub[rid];predictions={a:main[rid,a]['prediction'] for a in ARMS}|{'D':x['D']['prediction']}
  if rid in prior:predictions['N']=prior[rid]
  margins={}
  for a in ARMS:
   logits=main[rid,a]['logits'];g=ref['target'];bel=p['choices'].index('Belirtilmedi')
   margins[a]=dict(gold_minus_best_wrong=logits[g]-max(v for i,v in enumerate(logits) if i!=g),gold_minus_absence=logits[g]-logits[bel] if ref['category']!='owner_absent' else None)
  records.append({**ref,**p,'predictions':predictions,'predicted_text':{a:p['choices'][v] if v is not None else None for a,v in predictions.items()},'query':x['query'],'routing':x['routing'],'D':x['D'],'computed_field':x['computed_field'],'field_line':x['field_line'],'cropping_applied':x['cropping_applied'],'body_sha256':x['body_sha256'],'active_tokens':{a:len(x['ids'][a]) for a in ARMS},'shape':{a:main[rid,a]['shape'] for a in ARMS},'logits':{a:main[rid,a]['logits'] for a in ARMS},'probabilities':{a:main[rid,a]['probabilities'] for a in ARMS},'top_logit_ties':{a:main[rid,a]['top_logit_ties'] for a in ARMS},'margins':margins})
 return records

def summarize(rr,technical_ok,with_bootstrap=True):
 reg=[r for r in rr if r['cohort']!='diagnostic'];diag=[r for r in rr if r['cohort']=='diagnostic'];assert len(reg)==288 and len(diag)==128
 focus=read(BASE/'data/selection.json')['watchlists'];four=[r for r in reg if r['id'] in focus['four_SF_errors']];assert len(four)==4
 old_fixed=[r['id'] for r in four if transition(r,'SF','K')=='fixed'];reg_broken=[r['id'] for r in reg if transition(r,'SF','K')=='broken'];owner_broken=[r['id'] for r in diag if r['role']=='owner' and transition(r,'SF','K')=='broken']
 target=[r for r in diag if r['role']=='subject' and not r['owner_present']];assert len(target)==32
 eligible=technical_ok and bool(old_fixed) and not reg_broken and not owner_broken
 out=dict(technical_ok=technical_ok,regression=summary_group(reg),regression_cohorts={c:summary_group([r for r in reg if r['cohort']==c]) for c in ('stress','controls')},diagnostic=summary_group(diag),diagnostic_cells={f'{actor}/{obj}/{present}/{role}':summary_group([r for r in diag if (r['actor'],r['object'],r['owner_present'],r['role'])==(actor,obj,present,role)]) for actor,obj,present,role in itertools.product(('ressam','yazar'),('resim','tahta'),(True,False),('subject','owner'))},diagnostic_blocks={f'{order}/R{rotation}':summary_group([r for r in diag if r['order']==order and r['rotation']==rotation]) for order,rotation in itertools.product(('VSO','SVO'),range(4))},diagnostic_semantic_questions={key:summary_group([r for r in diag if r['semantic_question']==key]) for key in sorted({r['semantic_question'] for r in diag})},interactions=interactions(diag),watchlists={k:{b+'-'+a:{kind:[r['id'] for r in reg if r['id'] in ids and transition(r,a,b)==kind] for kind in ('fixed','broken','unchanged','wrong_to_other_wrong')} for a,b in PAIRS} for k,ids in focus.items()},decision=dict(candidate_for_further_regression='K' if eligible else None,old_four_fixed=old_fixed,regression_new_losses=reg_broken,diagnostic_owner_new_losses=owner_broken,diagnostic_subject_new_losses=[r['id'] for r in diag if r['role']=='subject' and transition(r,'SF','K')=='broken'],scope_control_support=technical_ok and delta(target,'U','K')>0,scope_control_delta=delta(target,'U','K'),automatic_followup=False,production_acceptance=False),limitations=config()['limitations'])
 if with_bootstrap:out['regression_bootstrap']=bootstrap(reg)
 out['regression_archived_N_comparison']={a:{kind:[r['id'] for r in reg if transition(r,'N',a)==kind] for kind in ('fixed','broken','wrong_to_other_wrong','unchanged')} for a in ARMS}
 return out

def write_report():
 verify_ready();tech=read(BASE/'results/technical.json');preds=rows(BASE/'results/predictions.jsonl');assert len(preds)==1344
 rr=build_records(preds);out=summarize(rr,tech['status']=='PASS');out['technical']=tech
 jsonl(BASE/'results/all-416-questions.jsonl',rr);jsonl(BASE/'results/factor-edges.jsonl',factor_edges([r for r in rr if r['cohort']=='diagnostic']))
 changes=[dict(id=r['id'],cohort=r['cohort'],baseline=a,arm=b,change=transition(r,a,b),before=r['predicted_text'][a],after=r['predicted_text'][b],answer=r['answer']) for r in rr for a,b in PAIRS if transition(r,a,b)!='unchanged']
 jsonl(BASE/'results/changes.jsonl',changes);save(BASE/'results/summary.json',out)
 lines=['P134 — TAMAMLANDI' if tech['status']=='PASS' else 'P134 — TEKNIK HATA','Model cagri sayisi: 1344. Egitim adimi: 0.','']
 for name in ('regression','diagnostic'):
  lines.append(name+': '+json.dumps(out[name]['totals'],ensure_ascii=False))
  for pair,x in out[name]['changes'].items():lines.append(pair+': '+str(len(x['fixed']))+' duzelen / '+str(len(x['broken']))+' bozulan')
 lines+=['','Karar: '+json.dumps(out['decision'],ensure_ascii=False),'Bu sonuclar gorulmus gelistirme ve hipotez tanisidir; bagimsiz basari iddiasi degildir.','Tum cevaplar: all-416-questions.jsonl; degisimler: changes.jsonl; faktor karsitlari: factor-edges.jsonl.']
 (BASE/'results/SONUC.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
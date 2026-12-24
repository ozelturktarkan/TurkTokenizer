"""Paired SF/P0G0 reports from saved predictions only; seen regression, no tuning."""
from common import *
from shape import ARMS
import collections,itertools
CATEGORIES=('subject_owner_present','subject_owner_absent','owner_present','owner_absent')
def correct(r,a):return r['predictions'][a]==r['target']
def change(r):
 x,y=correct(r,'SF'),correct(r,'P0G0')
 return 'fixed' if not x and y else 'broken' if x and not y else 'wrong_to_other_wrong' if not x and not y and r['predicted_text']['SF']!=r['predicted_text']['P0G0'] else 'unchanged_correct' if x else 'unchanged_wrong'
def paired(rr):
 changes={k:[r['id'] for r in rr if change(r)==k] for k in ('fixed','broken','wrong_to_other_wrong','unchanged_correct','unchanged_wrong')}
 return dict(n=len(rr),totals={a:dict(correct=sum(correct(r,a) for r in rr),wrong=sum(not correct(r,a) for r in rr)) for a in ARMS},changes=changes,net=len(changes['fixed'])-len(changes['broken']),lossless=not changes['broken'],false_absence={a:[r['id'] for r in rr if r['answer']!='Belirtilmedi' and r['predicted_text'][a]=='Belirtilmedi'] for a in ARMS},invented_person_on_owner_absence={a:[r['id'] for r in rr if r['category']=='owner_absent' and r['predicted_text'][a]!='Belirtilmedi'] for a in ARMS})
def categories(rr):return {c:paired([r for r in rr if r['category']==c]) for c in CATEGORIES}
def build_records(preds):
 main=[r for r in preds if r['phase']=='main'];pp={(r['id'],r['arm']):r for r in main};assert len(main)==len(pp)==2048
 inp={r['id']:r for r in rows(BASE/'data/inputs/main.jsonl')};pub={r['id']:r for r in rows(BASE/'data/public/main.jsonl')};out=[]
 for ref in rows(BASE/'data/reference/main.jsonl'):
  rid=ref['id'];x=inp[rid];p=pub[rid];pred={a:pp[rid,a]['prediction'] for a in ARMS};bel=p['choices'].index('Belirtilmedi');g=ref['target'];margins={}
  for a in ARMS:
   logits=pp[rid,a]['logits'];margins[a]=dict(gold_minus_best_wrong=logits[g]-max(v for i,v in enumerate(logits) if i!=g),gold_minus_absence=logits[g]-logits[bel] if g!=bel else None,absence_minus_best_other=logits[bel]-max(v for i,v in enumerate(logits) if i!=bel))
  out.append({**ref,**p,'predictions':pred,'predicted_letters':{a:chr(65+v) for a,v in pred.items()},'predicted_text':{a:p['choices'][v] for a,v in pred.items()},'logits':{a:pp[rid,a]['logits'] for a in ARMS},'probabilities':{a:pp[rid,a]['probabilities'] for a in ARMS},'top_logit_ties':{a:pp[rid,a]['top_logit_ties'] for a in ARMS},'shape':{a:pp[rid,a]['shape'] for a in ARMS},'query':x['query'],'routing':x['routing'],'computed_field':x['computed_field'],'D':x['D'],'field_lines':x['field_lines'],'layout':x['layout'],'body_sha256':x['body_sha256'],'margins':margins})
 assert len(out)==1024;return out

def factor_records(rr):
 idx={r['id']:r for r in rr};out=[]
 for e in rows(BASE/'data/comparison-edges.jsonl'):
  x,y=idx[e['before_id']],idx[e['after_id']];a,b=e['before_arm'],e['after_arm'];cx,cy=correct(x,a),correct(y,b)
  out.append({**e,'before_correct':cx,'after_correct':cy,'delta':int(cy)-int(cx),'before_answer':x['predicted_text'][a],'after_answer':y['predicted_text'][b],'margin_delta':y['margins'][b]['gold_minus_best_wrong']-x['margins'][a]['gold_minus_best_wrong']})
 assert len(out)==192;return out

def option_report(rr,arm):
 out=[]
 for obj,order in itertools.product(('resim','tahta'),('VSO','SVO')):
  group=[r for r in rr if r['section']=='full24' and (r['object'],r['order'])==(obj,order)];assert len(group)==24
  position=lambda r,txt:r['choices'].index(txt)
  def brief(ss):return dict(n=len(ss),correct=sum(correct(r,arm) for r in ss),mean_gold_minus_absence=sum(r['margins'][arm]['gold_minus_absence'] for r in ss)/len(ss),ids=[r['id'] for r in ss])
  cells=[];swaps=[];matrix=[[None for j in range(4)] for i in range(4)]
  for ap,bp in itertools.permutations(range(4),2):
   ss=sorted([r for r in group if position(r,'ressam')==ap and position(r,'Belirtilmedi')==bp],key=lambda r:r['permutation']);assert len(ss)==2
   cell=dict(actor_position=chr(65+ap),absence_position=chr(65+bp),**brief(ss),answers=[r['predicted_text'][arm] for r in ss],distractor_orders=[[v for v in r['choices'] if v not in ('ressam','Belirtilmedi')] for r in ss]);cells.append(cell);matrix[ap][bp]=cell
   swaps.append(dict(before_id=ss[0]['id'],after_id=ss[1]['id'],delta=int(correct(ss[1],arm))-int(correct(ss[0],arm)),answer_changed=ss[0]['predicted_text'][arm]!=ss[1]['predicted_text'][arm],margin_delta=ss[1]['margins'][arm]['gold_minus_absence']-ss[0]['margins'][arm]['gold_minus_absence']))
  worst=min(r['margins'][arm]['gold_minus_absence'] for r in group)
  out.append(dict(object=obj,order=order,arm=arm,**brief(group),all24_correct=all(correct(r,arm) for r in group),answer_text_consistent=len({r['predicted_text'][arm] for r in group})==1,wrong_ids=[r['id'] for r in group if not correct(r,arm)],minimum_gold_minus_absence=worst,worst_layout_ids=[r['id'] for r in group if r['margins'][arm]['gold_minus_absence']==worst],tie_ids=[r['id'] for r in group if len(r['top_logit_ties'][arm])>1],position_matrix=cells,matrix_4x4=matrix,actor_fixed={chr(65+i):brief([r for r in group if position(r,'ressam')==i]) for i in range(4)},absence_fixed={chr(65+i):brief([r for r in group if position(r,'Belirtilmedi')==i]) for i in range(4)},distractor_swaps=swaps,paired_transition=paired(group)))
 return out

def families(rr):
 keys=sorted({r['family_id'] for r in rr if r['section'].startswith('regression')});assert len(keys)==96
 out=[dict(family_id=f,**paired([r for r in rr if r['section'].startswith('regression') and r['family_id']==f])) for f in keys]
 assert all(v['n']==8 for v in out);return out

def watchlists(rr):
 idx={r['id']:r for r in rr};groups={}
 def walk(x,path):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,path+[k])
  elif isinstance(x,list):
   if all(isinstance(v,str) for v in x):
    present=[idx[k] for k in x if k in idx];groups['/'.join(path)]=dict(requested_ids=x,missing_ids=[k for k in x if k not in idx],comparison=paired(present),details=[dict(id=r['id'],answer=r['answer'],predicted_text=r['predicted_text'],margins=r['margins'],change=change(r)) for r in present])
   else:
    for i,v in enumerate(x):walk(v,path+[str(i)])
  elif isinstance(x,str) and x in idx:walk([x],path)
 walk(read(BASE/'data/reference/watchlists.json'),[]);return groups

def summarize(rr,technical_ok):
 sections={s:[r for r in rr if r['section']==s] for s in ('regression_old','regression_seen_new','full24','local_bridge')}
 assert {s:len(g) for s,g in sections.items()}==dict(regression_old=512,regression_seen_new=256,full24=96,local_bridge=160)
 broad=sections['regression_old']+sections['regression_seen_new'];seen=[r for r in broad if r['p133_cohort']];complement=[r for r in broad if not r['p133_cohort']]
 local=sections['full24']+sections['local_bridge'];common=[r for r in local if r['section']=='local_bridge' or len(r.get('blocks',[]))==2]
 assert len(seen)==288 and len(complement)==480 and len(common)==176
 parts={s:dict(**paired(g),categories=categories(g)) for s,g in sections.items()}
 lost=[r for r in rr if change(r)=='broken'];guard={c:[r['id'] for r in lost if r['category']==c] for c in ('subject_owner_present','owner_present','owner_absent')}
 edges=factor_records(rr);clean=[e for e in edges if e['clean_order_eligible']];assert len(clean)==32
 def effect(es):return dict(n=len(es),fixed=sum(e['delta']==1 for e in es),broken=sum(e['delta']==-1 for e in es),unchanged=sum(e['delta']==0 for e in es),mean_margin_delta=sum(e['margin_delta'] for e in es)/len(es) if es else None)
 anchors=paired(common);anchor_ok={a:anchors['totals'][a]['correct']==v for a,v in [('SF',150),('P0G0',166)]}
 return dict(technical_ok=technical_ok,primary_broad=dict(**paired(broad),categories=categories(broad)),sections=parts,P133_seen_subset=dict(**paired(seen),cohorts={c:paired([r for r in seen if r['p133_cohort']==c]) for c in ('stress','controls')}),SF_previously_unarchived_complement=paired(complement),families=families(rr),local_common_176=dict(**anchors,archived_expected_correct=dict(SF=150,P0G0=166),anchor_matches=anchor_ok,repeated_technical_anchor_only=True),source_strata={kind:{value:paired([r for r in broad if r[key][field]==value]) for value in sorted({r[key][field] for r in broad})} for kind,key,field in [('routing','routing','routing_state'),('D','D','state'),('field','computed_field','state')]},options={a:option_report(rr,a) for a in ARMS},local_factors={a:{f:effect([e for e in edges if e['before_arm']==a and e['factor']==f]) for f in ('order','actor_upper','verb_upper')} for a in ARMS},clean_order=dict(pairs=32,effect=effect(clean),seen_replay_only=True),watchlists=watchlists(rr),decision=dict(next_stage_signal=bool(technical_ok and all(v['lossless'] for v in parts.values())),lossless_broad=all(parts[s]['lossless'] for s in ('regression_old','regression_seen_new')),local_guard_pass=parts['local_bridge']['lossless'],full24_no_new_loss=parts['full24']['lossless'],owner_guard_new_losses=guard,layout_robustness={a:[dict(object=v['object'],order=v['order'],robust_correct_24of24=v['all24_correct']) for v in option_report(rr,a)] for a in ARMS},automatic_followup=False,production_acceptance=False),independent_evaluation=False,no_pooled_success_claim=True,limitations=config()['limitations'])

def write_report():
 verify_ready();tech=read(BASE/'results/technical.json');preds=rows(BASE/'results/predictions.jsonl');assert len(preds)==2112
 rr=build_records(preds);summary=summarize(rr,tech['status']=='PASS');summary['technical']=tech
 if tech['status']=='PASS':assert all(summary['local_common_176']['anchor_matches'].values()),'Frozen P135 common anchors differ'
 jsonl(BASE/'results/all-1024-questions.jsonl',rr);jsonl(BASE/'results/family-changes.jsonl',summary['families']);jsonl(BASE/'results/local-factor-edges.jsonl',factor_records(rr));save(BASE/'results/options.json',summary['options']);save(BASE/'results/summary.json',summary)
 changed=[dict(id=r['id'],section=r['section'],category=r['category'],family_id=r['family_id'],change=change(r),before=r['predicted_text']['SF'],after=r['predicted_text']['P0G0'],before_letter=r['predicted_letters']['SF'],after_letter=r['predicted_letters']['P0G0'],answer=r['answer'],margins=r['margins']) for r in rr if change(r) in ('fixed','broken','wrong_to_other_wrong')]
 jsonl(BASE/'results/changes.jsonl',changed)
 lines=['P136 — TAMAMLANDI' if tech['status']=='PASS' else 'P136 — TEKNIK HATA','2112 model cagrisi; egitim 0.','Gorulmus regresyon: 512 eski +256 daha once incelenmis soru. Yerel 96+160 ayri.','']
 for name,p in [('GENIS 768',summary['primary_broad']),*summary['sections'].items(),('P133 ALT KUME 288',summary['P133_seen_subset']),('P135 ORTAK 176 TEKRAR',summary['local_common_176'])]:
  lines.append(name+': '+', '.join(f"{a} {v['correct']}/{p['n']}" for a,v in p['totals'].items())+f"; {len(p['changes']['fixed'])} duzelen / {len(p['changes']['broken'])} bozulan")
 for a,blocks in summary['options'].items():
  for b in blocks:lines.append(f"24 SIK {a} {b['object']} {b['order']}: {b['correct']}/24; tutarli metin={b['answer_text_consistent']}; 24/24 dogru={b['all24_correct']}")
 lines+=['','Sonraki asama sinyali: '+str(summary['decision']['next_stage_signal']),'Otomatik egitim/tekrar/takip yok. Her yeni kayip raporlanir; net kazanc kayiplari gizlemez.','Bagimsiz degerlendirme veya uretim kabulu degildir. P21 degismedi.','Tum 1024 cevap: all-1024-questions.jsonl; degisimler: changes.jsonl; 96 aile: family-changes.jsonl; sik matrisi: options.json; ayrintilar: summary.json.']
 (BASE/'results/SONUC.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

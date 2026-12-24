"""Paired P135 diagnostics; reads saved outputs only. No model dependencies."""
from common import *
import collections,itertools
VIEWS=('SF','P0','G0','P0G0')
PG={'SF':(1,1),'P0':(0,1),'G0':(1,0),'P0G0':(0,0)}
def correct(r,a):return r['predictions'][a]==r['target']
def change(r,a,b):
 x,y=correct(r,a),correct(r,b)
 return 'fixed' if not x and y else 'broken' if x and not y else 'wrong_to_other_wrong' if not x and not y and r['predicted_text'][a]!=r['predicted_text'][b] else 'unchanged'
def totals(rr,a):
 return dict(n=len(rr),correct=sum(correct(r,a) for r in rr),wrong=sum(not correct(r,a) for r in rr))
def build_records(preds):
 pp={(r['id'],r['arm']):r for r in preds if r['phase']=='main'};assert len(pp)==784
 inp={r['id']:r for r in rows(BASE/'data/inputs/main.jsonl')};pub={r['id']:r for r in rows(BASE/'data/public/main.jsonl')};out=[]
 for ref in rows(BASE/'data/reference/main.jsonl'):
  rid=ref['id'];x=inp[rid];p=pub[rid];arms=list(x['ids']);pred={a:pp[rid,a]['prediction'] for a in arms};bel=p['choices'].index('Belirtilmedi');g=ref['target'];margins={}
  for a in arms:
   logits=pp[rid,a]['logits'];margins[a]=dict(gold_minus_best_wrong=logits[g]-max(v for i,v in enumerate(logits) if i!=g),gold_minus_absence=logits[g]-logits[bel] if g!=bel else None,absence_minus_best_other=logits[bel]-max(v for i,v in enumerate(logits) if i!=bel))
  out.append({**ref,**p,'predictions':pred,'predicted_text':{a:p['choices'][v] for a,v in pred.items()},'logits':{a:pp[rid,a]['logits'] for a in arms},'probabilities':{a:pp[rid,a]['probabilities'] for a in arms},'top_logit_ties':{a:pp[rid,a]['top_logit_ties'] for a in arms},'shape':{a:pp[rid,a]['shape'] for a in arms},'query':x['query'],'routing':x['routing'],'computed_field':x['computed_field'],'D':x['D'],'field_lines':x['field_lines'],'layout':x['layout'],'body_sha256':x['body_sha256'],'margins':margins})
 assert len(out)==256;return out

def factor_records(rr):
 idx={r['id']:r for r in rr};out=[]
 for e in rows(BASE/'data/comparison-edges.jsonl'):
  x,y=idx[e['before_id']],idx[e['after_id']];a,b=e['before_arm'],e['after_arm'];cx,cy=correct(x,a),correct(y,b)
  out.append({**e,'before_correct':cx,'after_correct':cy,'delta':int(cy)-int(cx),'before_answer':x['predicted_text'][a],'after_answer':y['predicted_text'][b],'margin_delta':y['margins'][b]['gold_minus_best_wrong']-x['margins'][a]['gold_minus_best_wrong']})
 assert len(out)==1088;return out

def interactions(rr):
 grid={}
 for r in rr:
  if 'B' not in r['blocks']:continue
  for a in VIEWS:grid[(r['object'],r['order'],r['actor_upper'],r['verb_upper'],r['rotation'],*PG[a])]=(r,a)
 assert len(grid)==256
 axes={'order':1,'actor_upper':2,'verb_upper':3,'P':5,'G':6};levels={1:('VSO','SVO'),2:(False,True),3:(False,True),5:(0,1),6:(0,1)}
 out=[]
 for one,two in [('order','actor_upper'),('order','verb_upper'),('order','P'),('order','G'),('P','G')]:
  i,j=axes[one],axes[two]
  for key in grid:
   if key[i]!=levels[i][0] or key[j]!=levels[j][0]:continue
   cells=[]
   for v,w in [(0,0),(1,0),(0,1),(1,1)]:
    k=list(key);k[i]=levels[i][v];k[j]=levels[j][w];r,a=grid[tuple(k)]
    cells.append(dict(id=r['id'],arm=a,levels=[levels[i][v],levels[j][w]],correct=correct(r,a),gold_minus_absence=r['margins'][a]['gold_minus_absence']))
   out.append(dict(factors=[one,two],cells=cells,correctness_difference_of_differences=int(cells[3]['correct'])-int(cells[2]['correct'])-int(cells[1]['correct'])+int(cells[0]['correct']),margin_difference_of_differences=cells[3]['gold_minus_absence']-cells[2]['gold_minus_absence']-cells[1]['gold_minus_absence']+cells[0]['gold_minus_absence']))
 assert len(out)==320;return out

def option_report(rr):
 out=[]
 for obj,order in itertools.product(('resim','tahta'),('VSO','SVO')):
  group=[r for r in rr if 'A' in r['blocks'] and (r['object'],r['order'])==(obj,order)];assert len(group)==24
  position=lambda r,txt:r['choices'].index(txt)
  def brief(ss):return dict(n=len(ss),correct=sum(correct(r,'SF') for r in ss),mean_gold_minus_absence=sum(r['margins']['SF']['gold_minus_absence'] for r in ss)/len(ss),ids=[r['id'] for r in ss])
  cells=[];swaps=[]
  for ap,bp in itertools.permutations(range(4),2):
   ss=sorted([r for r in group if position(r,'ressam')==ap and position(r,'Belirtilmedi')==bp],key=lambda r:r['permutation']);assert len(ss)==2
   cells.append(dict(actor_position=chr(65+ap),absence_position=chr(65+bp),**brief(ss),answers=[r['predicted_text']['SF'] for r in ss],distractor_orders=[[v for v in r['choices'] if v not in ('ressam','Belirtilmedi')] for r in ss]))
   swaps.append(dict(before_id=ss[0]['id'],after_id=ss[1]['id'],delta=int(correct(ss[1],'SF'))-int(correct(ss[0],'SF')),margin_delta=ss[1]['margins']['SF']['gold_minus_absence']-ss[0]['margins']['SF']['gold_minus_absence']))
  out.append(dict(object=obj,order=order,**brief(group),all24_correct=all(correct(r,'SF') for r in group),answer_text_consistent=len({r['predicted_text']['SF'] for r in group})==1,wrong_ids=[r['id'] for r in group if not correct(r,'SF')],position_matrix=cells,actor_fixed={chr(65+i):brief([r for r in group if position(r,'ressam')==i]) for i in range(4)},absence_fixed={chr(65+i):brief([r for r in group if position(r,'Belirtilmedi')==i]) for i in range(4)},distractor_swaps=swaps))
 return out

def summarize(rr,technical_ok):
 paired=[r for r in rr if len(r['predictions'])==4];assert len(paired)==176
 selection=read(BASE/'data/selection.json');focus=set(selection['old_SF_error_ids']);extra=selection['K_extra_id'];candidates={}
 cats=('subject_owner_absent','subject_owner_present','owner_present','owner_absent')
 changes={b:{kind:[r['id'] for r in paired if change(r,'SF',b)==kind] for kind in ('fixed','broken','wrong_to_other_wrong','unchanged')} for b in VIEWS[1:]}
 for b in VIEWS[1:]:
  guard_losses={c:[r['id'] for r in paired if r['category']==c and change(r,'SF',b)=='broken'] for c in cats[1:]}
  fixed=[r['id'] for r in paired if r['id'] in focus and change(r,'SF',b)=='fixed']
  candidates[b]=dict(signal_for_separately_requested_regression=bool(technical_ok and fixed and not any(guard_losses.values())),old_errors_fixed=fixed,guard_new_losses=guard_losses,other_subject_new_losses=[r['id'] for r in paired if r['category']=='subject_owner_absent' and change(r,'SF',b)=='broken'])
 edges=factor_records(rr);clean=[e for e in edges if e['factor']=='order' and e['before_arm']=='P0G0']
 def edge_summary(es):return dict(n=len(es),fixed=sum(e['delta']==1 for e in es),broken=sum(e['delta']==-1 for e in es),unchanged=sum(e['delta']==0 for e in es),mean_margin_delta=sum(e['margin_delta'] for e in es)/len(es) if es else None)
 return dict(technical_ok=technical_ok,paired_view_rows=176,paired_totals={a:totals(paired,a) for a in VIEWS},paired_categories={c:{a:totals([r for r in paired if r['category']==c],a) for a in VIEWS} for c in cats},changes=changes,all_SF_descriptive_only=totals(rr,'SF'),options=option_report(rr),factor_effects={f:edge_summary([e for e in edges if e['factor']==f]) for f in ('order','actor_upper','verb_upper','P','G')},clean_order=dict(all_pairs=32,eligible_pairs=sum(e['clean_order_eligible'] for e in clean),eligible_effect=edge_summary([e for e in clean if e['clean_order_eligible']]),coupled_pair_ids=[e['before_id'] for e in clean if not e['clean_order_eligible']],all_pairs_effect=edge_summary(clean)),watchlist={r['id']:{'answer':r['answer'],'predicted_text':r['predicted_text'],'margins':r['margins']} for r in rr if r['id'] in focus or r['id']==extra},candidate_signals=candidates,automatic_followup=False,production_acceptance=False,independent_evaluation=False,old_288_retested=False,limitations=config()['limits'])

def write_report():
 verify_ready();tech=read(BASE/'results/technical.json');preds=rows(BASE/'results/predictions.jsonl');assert len(preds)==816
 rr=build_records(preds);summary=summarize(rr,tech['status']=='PASS');summary['technical']=tech
 jsonl(BASE/'results/all-256-questions.jsonl',rr);jsonl(BASE/'results/factor-edges.jsonl',factor_records(rr));jsonl(BASE/'results/interactions.jsonl',interactions(rr));save(BASE/'results/summary.json',summary)
 changes=[dict(id=r['id'],category=r['category'],baseline='SF',arm=a,change=change(r,'SF',a),before=r['predicted_text']['SF'],after=r['predicted_text'][a],answer=r['answer']) for r in rr if len(r['predictions'])==4 for a in VIEWS[1:] if change(r,'SF',a)!='unchanged']
 jsonl(BASE/'results/changes.jsonl',changes)
 lines=['P135 — TAMAMLANDI' if tech['status']=='PASS' else 'P135 — TEKNIK HATA','816 model cagrisi; egitim 0.','Karsilastirma yalniz ortak 176 kayit uzerinde; 80 ek SF permutasyonu ayri.','']
 for a,v in summary['paired_totals'].items():lines.append(a+': '+str(v['correct'])+'/'+str(v['n']))
 for a,v in summary['changes'].items():lines.append(a+'-SF: '+str(len(v['fixed']))+' duzelen / '+str(len(v['broken']))+' bozulan')
 lines+=['','Temiz dizilis: '+json.dumps(summary['clean_order'],ensure_ascii=False),'Aday sinyalleri: '+json.dumps(summary['candidate_signals'],ensure_ascii=False),'Gorulmus sentetik tani; bagimsiz basari veya uretim kabulu degildir.','Tum cevaplar all-256-questions.jsonl; degisimler changes.jsonl; sik matrisleri summary.json; faktor ve etkilesim kayitlari ayri.']
 (BASE/'results/SONUC.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

"""Read-only verification of the completed P134 run. No model/native execution."""
import os,sys,json,hashlib,struct,math,itertools,collections,html
from pathlib import Path
B=Path(__file__).resolve().parent;RUN=B.parent/'P134-20261125';sys.path.insert(0,str(RUN/'scripts'))
from common import read,rows,sha,digest,verify_ready,verify_external,now,ROOT,R1
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(B/'tmp')
def save(name,obj):(B/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
verify_ready();ext=verify_external();receipt=read(RUN/'run-receipt.json')
for rel,h in receipt['files_sha256'].items():assert sha(RUN/rel)==h,rel
sourcepins=read(RUN/'external-sources.json')['files_sha256'].copy()
more=[RUN/'external-sources.json',RUN/'run-receipt.json',RUN/'controls/ready.json',RUN/'data/manifest.json',RUN/'protocol.json',RUN/'STATUS.json']
more += [RUN/rel for rel in read(RUN/'controls/ready.json')['sources']]
more += [RUN/rel for rel in read(RUN/'controls/ready.json')['checks_sha256']]
more += [RUN/'data'/rel for rel in read(RUN/'data/manifest.json')['files_sha256']]
more += [RUN/rel for rel in receipt['files_sha256']]
for p in more:sourcepins[str(p)]=sha(p)
p21={str(ROOT/p):h for p,h in read(ROOT/'releases/p21-stable/lock.json')['files_sha256'].items()}
save('kaynak-makbuzu.json',dict(at=now(),files_sha256=sourcepins,P21_files_sha256=p21))
tech=read(RUN/'results/technical.json');runtime=read(RUN/'results/runtime-identity.json');status=read(RUN/'STATUS.json')
assert status['phase']=='COMPLETE' and status['model_predictions']==1344 and status['optimizer_steps']==0
assert tech['status']=='PASS' and tech['calls']==1344 and tech['optimizer_steps']==0
assert runtime['output_label_token_ids']==[362,425,356,422]
assert runtime['base_and_adapter_before_sha256']==tech['model_after_sha256']=='9d1d0951e1bd5e8ab782fbba19a54f269c54ebca440b850e0461bd80552616d2'
assert not (RUN/'results/partial.json').exists() and not (RUN/'controls/inference-authorization.json').exists()
pred=rows(RUN/'results/predictions.jsonl');main=rows(RUN/'data/inputs/main.jsonl');dev=rows(RUN/'data/inputs/sentinel.jsonl');sent=read(RUN/'data/sentinels.json');lookup={r['id']:r for r in dev}
arms=('SF','K','U');fields=('prediction','probabilities','logits','top_logit_ties','shape')
expected=[]
for phase,rr in [('sentinel_start',[lookup[x] for x in sent]),('main',main),('sentinel_end',[lookup[x] for x in sent])]:
 for r in rr:
  for a in arms:expected.append((phase,r['id'],a,r['ids'][a]))
assert len(expected)==len(pred)==1344
seen={};repeat_count=0
for i,(p,(phase,rid,a,ids)) in enumerate(zip(pred,expected)):
 assert (p['index'],p['phase'],p['id'],p['arm'])==(i,phase,rid,a)
 n=len(ids);full=ids+[151643]*(512-n);positions=list(range(n))+[n-1]*(512-n)
 shape=dict(shape=[1,512],active=n,pad=151643,padding_side='right',mask_dtype='torch.bool',last_active=n-1,ids_sha256=hashlib.sha256(struct.pack('<512q',*full)).hexdigest(),mask_sha256=hashlib.sha256(bytes([1]*n+[0]*(512-n))).hexdigest(),position_sha256=hashlib.sha256(struct.pack('<512q',*positions)).hexdigest())
 assert p['shape']==shape,(rid,a)
 ll=p['logits'];assert len(ll)==4 and all(math.isfinite(x) for x in ll)
 assert p['prediction']==ll.index(max(ll)) and p['top_logit_ties']==[k for k,v in enumerate(ll) if v==max(ll)]
 ee=[math.exp(v-max(ll)) for v in ll];ss=sum(ee);assert all(abs(v/s-w)<1e-6 for v,w,s in [(v,w,ss) for v,w in zip(ee,p['probabilities'])])
 key=digest(ids)
 if key in seen:assert all(p[f]==seen[key][f] for f in fields);repeat_count+=1
 else:seen[key]=p
start={(p['id'],p['arm']):p for p in pred if p['phase']=='sentinel_start'};end={(p['id'],p['arm']):p for p in pred if p['phase']=='sentinel_end'}
assert len(start)==len(end)==48 and start.keys()==end.keys()
assert all(start[k][f]==end[k][f] for k in start for f in fields)
old={(p['phase'],p['id']):p for p in rows(R1/'results/predictions.jsonl') if p['arm']=='SF'}
checks=0
for p in pred:
 if p['arm']=='SF' and (p['phase'],p['id']) in old:
  assert all(p[f]==old[p['phase'],p['id']][f] for f in fields);checks+=1
assert checks==320
rr=rows(RUN/'results/all-416-questions.jsonl');refs={r['id']:r for r in rows(RUN/'data/reference/main.jsonl')};pub={r['id']:r for r in rows(RUN/'data/public/main.jsonl')};raw={(p['id'],p['arm']):p for p in pred if p['phase']=='main'}
assert len(rr)==416 and len(refs)==416 and len(raw)==1248
for r in rr:
 assert all(r[k]==v for k,v in refs[r['id']].items())
 assert all(r[k]==v for k,v in pub[r['id']].items())
 for a in arms:
  p=raw[r['id'],a];assert r['predictions'][a]==p['prediction'] and r['logits'][a]==p['logits'] and r['probabilities'][a]==p['probabilities']
  assert r['predicted_text'][a]==r['choices'][p['prediction']]
  g=r['target'];bel=r['choices'].index('Belirtilmedi')
  assert r['margins'][a]['gold_minus_best_wrong']==p['logits'][g]-max(x for j,x in enumerate(p['logits']) if j!=g)
  if r['category']!='owner_absent':assert r['margins'][a]['gold_minus_absence']==p['logits'][g]-p['logits'][bel]
summary=read(RUN/'results/summary.json');groups={}
def correct(r,a):return r['predictions'][a]==r['target']
def pair(rs,a,b):return dict(fixed=[r['id'] for r in rs if not correct(r,a) and correct(r,b)],broken=[r['id'] for r in rs if correct(r,a) and not correct(r,b)])
for name,rs in [('regression',[r for r in rr if r['cohort']!='diagnostic']),('diagnostic',[r for r in rr if r['cohort']=='diagnostic'])]:
 totals={a:dict(n=len(rs),correct=sum(correct(r,a) for r in rs),wrong=sum(not correct(r,a) for r in rs)) for a in arms}
 for a in arms:
  for k,v in totals[a].items():assert summary[name]['totals'][a][k]==v
 pairs={b+'-'+a:pair(rs,a,b) for a,b in [('SF','K'),('SF','U'),('U','K')]}
 for key,ps in pairs.items():
  for k,v in ps.items():assert summary[name]['changes'][key][k]==v
 groups[name]=dict(totals=totals,pairs=pairs,categories={cat:{a:dict(n=sum(r['category']==cat for r in rs),correct=sum(correct(r,a) for r in rs if r['category']==cat)) for a in arms} for cat in ['owner_present','owner_absent','subject']})
diag=[r for r in rr if r['cohort']=='diagnostic'];cells=[]
for actor,obj,owner in itertools.product(('ressam','yazar'),('resim','tahta'),(True,False)):
 s=[r for r in diag if (r['actor'],r['object'],r['owner_present'],r['role'])==(actor,obj,owner,'subject')];o=[r for r in diag if (r['actor'],r['object'],r['owner_present'],r['role'])==(actor,obj,owner,'owner')]
 assert len(s)==len(o)==8
 cells.append(dict(actor=actor,object=obj,owner_present=owner,subject={a:sum(correct(r,a) for r in s) for a in arms},owner={a:sum(correct(r,a) for r in o) for a in arms},n_each_role=8))
errors=[r for r in rr if any(not correct(r,a) for a in arms)];assert len(errors)==13
extra=next(r for r in rr if r['id']=='diag:C03:VSO:subject:R2')
assert [extra['predicted_text'][a] for a in arms]==['ressam','Belirtilmedi','ressam']
assert all(r['predicted_text']['SF']==r['predicted_text']['U'] for r in rr)
assert summary['decision']['candidate_for_further_regression'] is None and not summary['decision']['scope_control_support']
focus=read(RUN/'data/selection.json')['watchlists'];focus_checks={}
for name,ids in focus.items():
 sub=[r for r in rr if r['id'] in ids];focus_checks[name]={a:dict(n=len(sub),correct=sum(correct(r,a) for r in sub)) for a in arms}
assert focus_checks['four_SF_errors']['K']['correct']==0
assert all(focus_checks['nine_T_owner_present_losses'][a]['correct']==9 and focus_checks['S_control_loss'][a]['correct']==1 for a in arms)
verification=dict(status='PASS',at=now(),P21_files=166,external_files=406,review_source_files=len(sourcepins),run_receipt_files=len(receipt['files_sha256']),raw_calls=1344,geometry_checks=1344,sentinel_pairs=48,archive_comparisons=320,unique_archived_inputs=304,exact_input_repeat_checks=repeat_count,derived_question_records=416,aggregate_recomputed=True,readout_ids=[362,425,356,422],weights_identity_unchanged=True,elapsed_inference_seconds=tech['elapsed_seconds'],new_model_calls=0,new_native_calls=0,training_steps=0)
review=dict(verification=verification,groups=groups,cells=cells,watchlists=focus_checks,decision=summary['decision'],errors=errors,correct_neighbor=next(r for r in rr if r['id']=='diag:C01:SVO:subject:R0'),interpretation=['K hiçbir eski hatayı düzeltmedi; yeni tanıda bir özne kaybı var. SF referansı korunmalı; K geniş regresyona ilerletilmemeli.','SF/U sekiz tanı hatası: sahip-yok özne diliminde ressam-resim 7/8 yanlış, ressam-tahta 1/8 yanlış. K ikinci grupta 2/8 yanlış.','Yazar karşıtları, sahip-var özne soruları ve iki sahip sorusu kategorisi hatasız. Bu dar örneklerde kişi–sahiplik durumu–soru rolü ve şık/diziliş etkileşimi görülüyor.','Resimle sınırlı açıklama yetersiz: tahta karşıtında da hata var. Aynı resim cümlesinin SVO/R0 karşıtı üç kolda doğru; mutlak ressam tanıyamama sonucu çıkmaz.','K/U aynı uzunlukta ve gövdeleri aynı; U ek kaybı üretmedi. Bu K metni yarar sağlamadı. Tek kontrol ve küçük görülmüş tanı iç mekanizmayı kanıtlamaz.','Sözlüksel etkileşimin K ile 0.75 yerine 0.625 olması resim düzelmesi değildir; tahta kontrolünün bozulmasından kaynaklanır.','Yeni koşu/eğitim yok; sonraki olası çalışma mevcut hata/başarı karşıtlarını incelemek. 768 soruluk genişletme bu adayla gerekçelendirilmedi.'])
save('inceleme.json',review);save('SON-KONTROL.json',verification)
lines=['P134 — TAMAMLANAN KOŞU KONTROLÜ','Teknik sonuç PASS; 1.344 çağrı, 48 sentinel çifti, 320 SF arşiv karşılaştırması aynı.','Süre yaklaşık 144 saniye (model yükleme ve son rapor dahil uçtan uca süre değildir).','P21 166 dosya / 406 dış kaynak korundu; N parametre kimliği aynı. Eğitim 0.','', 'Doğru cevaplar:','Küme | SF | K | U','Eski 288 | 284 | 284 | 284','Yeni 128 | 120 | 119 | 120','','Eski 288: tüm çiftlerde 0 düzelen / 0 bozulan.','Yeni 128: K-SF ve K-U 0 düzelen / 1 bozulan; U-SF 0/0.','Sahip-var ve sahip-yok: eski kümede ayrı ayrı 72/72; yeni kümede ayrı ayrı 32/32, her üç kolda.','', 'ÖZNE HÜCRELERİ (her hücre 8 teknik kayıt):']
for c in cells:lines.append(f"{c['actor']} × {c['object']} × sahip-{'var' if c['owner_present'] else 'yok'}: "+' / '.join(a+' '+str(c['subject'][a])+'/8' for a in arms))
lines+=['','K EK KAYBI: diag:C03:VSO:subject:R2','Kaynak: Sildi ressam tahtayı.','Soru: Tahtayı kim sildi?','Şıklar: A memur / B Belirtilmedi / C ressam / D yazar','Alan: özne=ressam, VAR. SF ve U: ressam; K: Belirtilmedi.','Doğru−Belirtilmedi logit farkı SF +7.625; K −3.625; U +7.875.','', 'YORUM VE SONRAKİ YÖN',*review['interpretation'],'','Bu 128 teknik kayıt 128 bağımsız anlamsal örnek değildir; 8 hücre/32 anlamsal soru ve şık/diziliş bloklarıdır. Kapalı TEST kullanılmadı.','Bu incelemede model/native çağrısı 0; eski sonuçlara yazılmadı.']
text='\n'.join(lines)+'\n';(B/'KARSILASTIRMA.txt').write_text(text,encoding='utf-8')
table='<table><tr><th>Küme</th><th>SF</th><th>K</th><th>U</th></tr><tr><td>288 regresyon</td><td>284</td><td>284</td><td>284</td></tr><tr><td>128 tanı</td><td>120</td><td>119</td><td>120</td></tr></table>'
celltable='<table><tr><th>Kişi</th><th>Nesne</th><th>Sahip</th><th>SF özne</th><th>K özne</th><th>U özne</th><th>Sahip soruları</th></tr>'+''.join('<tr><td>'+c['actor']+'</td><td>'+c['object']+'</td><td>'+('var' if c['owner_present'] else 'yok')+'</td>'+''.join('<td>'+str(c['subject'][a])+'/8</td>' for a in arms)+'<td>Her kol 8/8</td></tr>' for c in cells)+'</table>'
cards=''
for r in errors+[review['correct_neighbor']]:
 cards+='<details><summary>'+html.escape(r['id'])+'</summary><p>'+html.escape(r['context']).replace('\n','<br>')+'</p><p>'+html.escape(r['question'])+'</p><p>'+html.escape(' | '.join(chr(65+i)+') '+v for i,v in enumerate(r['choices'])))+'</p><p>'+html.escape(r['field_line'])+'</p><p>'+html.escape('Doğru: '+r['answer']+'; '+' / '.join(a+': '+r['predicted_text'][a] for a in arms))+'</p><p>'+html.escape('Doğru−Belirtilmedi logit farkı: '+' / '.join(a+': '+str(r['margins'][a]['gold_minus_absence']) for a in arms))+'</p></details>'
page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P134 kontrolü</title><style>body{font:16px/1.65 system-ui,sans-serif;background:#f3f6f8;color:#1e3040;margin:0}main{max-width:1100px;margin:24px auto;padding:28px;background:white}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{border:1px solid #ccd7e0;padding:9px;text-align:left}th{background:#edf2f6}details{border:1px solid #ccd7e0;padding:12px;margin:10px 0}summary{cursor:pointer;font-weight:600}.status{background:#eaf5ec;padding:12px}h1{line-height:1.3}</style><main><h1>P134 — Koşu tamamlandı; K ilerletilmiyor</h1><p class="status">1.344 çağrı · Teknik PASS · P21 ve N ağırlıkları sabit · Eğitim 0</p>'+table+'<p>288 regresyonda aynı dört hata kaldı. Yeni tanıda K bir ek özne hatası üretti; U ile SF bütün 416 soruda aynı cevapları verdi. Bu, logitlerinin aynı olduğu anlamına gelmez.</p><h2>Özne karşıtları</h2>'+celltable+'<h2>Yorum</h2>'+''.join('<p>'+html.escape(s)+'</p>' for s in review['interpretation'])+'<p>Şık/diziliş tekrarları bağımsız örnek sayılmaz. Kapalı TEST açılmadı; yeni çıkarım yapılmadı. Doğru alan seçilmiş olması dil modelinin doğru okuyacağı anlamına gelmedi.</p><h2>13 hata kaydı ve bir doğru komşu</h2>'+cards+'</main></html>'
(B/'KARSILASTIRMA.html').write_text(page,encoding='utf-8')
for p,h in sourcepins.items():assert sha(Path(p))==h,p
for p,h in p21.items():assert sha(Path(p))==h,p
assert not {'torch','transformers','peft','model_adapter'} & set(sys.modules)
save('inceleme-makbuzu.json',dict(status='COMPLETE_READ_ONLY_REVIEW',at=now(),files_sha256={p.name:sha(p) for p in sorted(B.iterdir()) if p.is_file() and p.name!='inceleme-makbuzu.json'},new_model_calls=0,new_native_calls=0,training_steps=0))
print(json.dumps(verification,ensure_ascii=False))
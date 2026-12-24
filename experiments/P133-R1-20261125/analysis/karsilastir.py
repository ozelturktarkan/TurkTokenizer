"""Read-only analysis of completed P133-R1 predictions; never loads a model."""
from pathlib import Path
import sys,json,hashlib,collections,html,datetime,math
BASE=Path(__file__).resolve().parents[1];OUT=BASE/"analysis";sys.path.insert(0,str(BASE/"scripts"))
from common import verify_ready,verify_external,deny_model_loading
deny_model_loading()
ARMS=("N","T","F","S","SF");ALL=(*ARMS,"D")
CATS=("owner_present","owner_absent","subject")
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def rows(p):return [json.loads(s) for s in p.read_text(encoding="utf8").splitlines()]
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(name,x): (OUT/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def counts(rr,a):
 correct=sum(r["predictions"][a]==r["target"] for r in rr);abstain=sum(r["predictions"][a] is None for r in rr)
 return dict(n=len(rr),correct=correct,wrong=len(rr)-correct-abstain,abstain=abstain)
def paired(rr,a,b):
 def kind(r):
  x,y=r["predictions"][a],r["predictions"][b];g=r["target"]
  return "fixed" if x!=g and y==g else "broken" if x==g and y!=g else "changed_wrong" if x!=g and y!=g and x!=y else "unchanged"
 return {k:[r["id"] for r in rr if kind(r)==k] for k in ("fixed","broken","changed_wrong")}
def factorial(rr):
 c={a:counts(rr,a)["correct"] for a in ARMS};n=len(rr)
 return {"F-T":(c["F"]-c["T"])/n,"SF-S":(c["SF"]-c["S"])/n,
  "S-T":(c["S"]-c["T"])/n,"SF-F":(c["SF"]-c["F"])/n,
  "field_main":(c["F"]-c["T"]+c["SF"]-c["S"])/(2*n),
  "removal_main":(c["S"]-c["T"]+c["SF"]-c["F"])/(2*n),
  "interaction":(c["SF"]-c["S"]-c["F"]+c["T"])/n}
def view(rr):
 return dict(n=len(rr),counts={a:counts(rr,a) for a in ALL},effects=factorial(rr),
  paired={b+"-"+a:paired(rr,a,b) for a,b in (("N","T"),("N","F"),("N","S"),("N","SF"),("T","F"),("S","SF"),("T","S"),("F","SF"),("T","SF"))})
def main():
 assert read(BASE/"STATUS.json")["phase"]=="COMPLETE"
 verify_ready();external=verify_external()
 receipt=read(BASE/"run-receipt.json")
 for rel,h in receipt["files_sha256"].items():assert sha(BASE/rel)==h,rel
 r=rows(BASE/"results/all-288-questions.jsonl");preds=rows(BASE/"results/predictions.jsonl")
 s=read(BASE/"results/summary.json");tech=read(BASE/"results/technical.json")
 assert len(r)==288 and len(preds)==1600 and tech["status"]=="PASS"
 assert collections.Counter(p["phase"] for p in preds)==dict(sentinel_start=80,main=1440,sentinel_end=80)
 assert [p["index"] for p in preds]==list(range(1600))
 assert all(p["shape"]["shape"]==[1,512] and all(math.isfinite(z) for z in p["logits"]+p["probabilities"]) for p in preds)
 lookup={(p["phase"],p["id"],p["arm"]):p for p in preds};assert len(lookup)==1600
 cube={}
 for cohort in ("stress","controls"):
  rr=[x for x in r if x["cohort"]==cohort];v=view(rr)
  for a in ALL:
   actual=s["cohorts"][cohort]["all"][a]
   assert all(actual[k]==value for k,value in v["counts"][a].items())
  for k,value in v["effects"].items():assert abs(value-s["cohorts"][cohort]["effects"][k])<1e-12
  v["categories"]={cat:view([x for x in rr if x["category"]==cat]) for cat in CATS}
  v["sources"]={source:view([x for x in rr if x["split"]==source]) for source in ("new_assessment","old_regression")}
  v["source_categories"]={source:{cat:view([x for x in rr if x["split"]==source and x["category"]==cat]) for cat in CATS} for source in ("new_assessment","old_regression")}
  v["bootstrap"]=s["cohorts"][cohort]["bootstrap"];cube[cohort]=v
 combined=view(r)
 eligible=[a for a in ("F","S","SF") if all(cube[co]["categories"][cat]["counts"][a]["wrong"]<=cube[co]["categories"][cat]["counts"]["N"]["wrong"] for co in cube for cat in CATS)]
 assert eligible==s["decision"]["eligible"]
 focus=read(BASE/"data/reference/focus.json")
 focus["owner_9"]=[x["id"] for x in r if x["id"] in focus["prior_33"] and x["category"]=="owner_present"]
 assert len(focus["prior_33"])==33 and len(focus["owner_9"])==9 and len(focus["owner_losses"])==3
 focus_summary={name:view([x for x in r if x["id"] in ids]) for name,ids in focus.items()}
 unknown=[x for x in r if not x["cropping_applied"]];assert len(unknown)==4
 for x in unknown:
  for a,b in (("T","S"),("F","SF")):
   lhs=lookup["main",x["id"],a];rhs=lookup["main",x["id"],b]
   assert all(lhs[k]==rhs[k] for k in ("prediction","logits","probabilities","shape"))
 identity=read(BASE/"results/runtime-identity.json")
 assert identity["output_label_token_ids"]==[362,425,356,422]
 assert identity["base_and_adapter_before_sha256"]==tech["model_after_sha256"]
 original=BASE.parent/"P133-20261125"
 assert read(original/"STATUS.json")["model_predictions"]==81
 for rel,h in read(original/"partial-run-receipt.json")["files_sha256"].items():assert sha(original/rel)==h
 diagnostics={a:dict(false_absence_owner=sum(x["category"]=="owner_present" and x["predictions"][a] is not None and x["choices"][x["predictions"][a]]=="Belirtilmedi" for x in r),
  false_absence_subject=sum(x["category"]=="subject" and x["predictions"][a] is not None and x["choices"][x["predictions"][a]]=="Belirtilmedi" for x in r),
  person_under_absence=sum(x["category"]=="owner_absent" and x["predictions"][a] is not None and x["choices"][x["predictions"][a]]!="Belirtilmedi" for x in r),
  exact_top_logit_ties=sum(len(x["top_logit_ties"][a])>1 for x in r) if a!="D" else None) for a in ALL}
 audit=dict(status="PASS",external=external,run_receipt_verified=True,real_valid_calls=1600,invalid_initial_calls=81,total_actual_calls=1681,
  parameters_unchanged=True,output_label_token_ids=identity["output_label_token_ids"],sentinel_pairs=80,archived_NT_matches=576,
  fallback_numeric_equalities=8,shape=[1,512],training_steps=0,new_checkpoints=0,
  elapsed_seconds=tech["elapsed_seconds"],peak_cuda_GiB=tech["peak_cuda_allocated"]/1024**3)
 result=dict(cohorts=cube,combined_descriptive_only=combined,focus=focus_summary,diagnostics=diagnostics,decision=s["decision"],technical=audit,
  caveat="Seen development only: 160 error-family stress questions plus 128 prior-T-correct controls. No independent/general-language accuracy claim.")
 save("KARSILASTIRMA.json",result);save("SON-KONTROL.json",audit)
 render(result,r,s,focus)
 save("analiz-makbuzu.json",dict(status="PASS",at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  run_receipt_sha256=sha(BASE/"run-receipt.json"),
  files_sha256={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="analiz-makbuzu.json"}))
 print(json.dumps(dict(counts=combined["counts"],effects={co:cube[co]["effects"] for co in cube},
  category_wrong={co:{cat:{a:v["counts"][a]["wrong"] for a in ARMS} for cat,v in cube[co]["categories"].items()} for co in cube},
  decision=s["decision"],focus={k:{a:v["counts"][a] for a in ARMS} for k,v in focus_summary.items()},diagnostics=diagnostics,technical=audit),ensure_ascii=False,indent=2))

def render(result,rr,summary,focus):
 esc=lambda x:html.escape(str(x),quote=True)
 names={"stress":"Stres","controls":"Kontrol","owner_present":"Sahip var","owner_absent":"Sahip yok","subject":"Özne"}
 contrast_names={"F-T":"Alan gösterimi — tam bağlam","SF-S":"Alan gösterimi — seçilen olay",
 "S-T":"Rakipleri kaldırma — alan eki yok","SF-F":"Rakipleri kaldırma — alan eki var",
 "field_main":"Ortalama alan etkisi","removal_main":"Ortalama kaldırma etkisi","interaction":"Etkileşim"}
 def table(head,body):
  return '<div class="scroll"><table><thead><tr>'+''.join("<th>"+esc(x)+"</th>" for x in head)+"</tr></thead><tbody>"+''.join("<tr>"+''.join("<td>"+esc(x)+"</td>" for x in row)+"</tr>" for row in body)+"</tbody></table></div>"
 def pp(x):return f"{100*x:+.2f}"
 def answer(r,a):
  i=r["predictions"][a]
  if i is None:return "Çekimser ("+r["D"]["state"]+")"
  return chr(65+i)+") "+r["choices"][i]+(" ✓" if i==r["target"] else " ✗")
 lines=["P133-R1 — ALAN GÖSTERİMİ VE RAKİP OLAY ETKİLERİ","25 Kasım 2026",
  "Teknik PASS: 1.600 geçerli ileri hesap, 80 sentinel çifti ve 576 N/T arşiv eşleşmesi.",
  "İlk P133 paketi yanlış cevap tokenları nedeniyle 81 çağrıda durdu; ayrı kayıtta korunuyor.",
  "R1 özgün N çıktı tokenlarını geri yükledi. Toplam fiili hesap 1.681; eğitim ve yeni checkpoint 0.",
  "Tamamı görülmüş geliştirme verisi; stres ve başarı/sınır kontrolleri ayrı yorumlanır.",""]
 body="<h1>P133-R1 · Alan gösterimi ve rakip olay kontrolü</h1>"
 body+="<p><strong>COMPLETE · Teknik PASS.</strong> Aynı N modeli; P21 değişmedi, eğitim yok. 1.600 geçerli ileri hesap. İlk paketin 81 hatalı çıktı-okuma hesabı dahil toplam 1.681.</p>"
 body+="<p>İlk P133 paketinde boşluksuz A/B/C/D tokenları seçilmişti. R1 özgün boşluklu cevap tokenlarını geri yükledi. Veri/girdi dosyaları birebir aynı; arşiv eşitliği koşulu gevşetilmedi.</p>"
 body+="<p>160 stres sorusu, eski 33 T hatasının ailelerinden; 128 kontrol sorusu önceki T koşusunda doğru ailelerden seçildi. Bu sonuçlar bağımsız başarı veya genel Türkçe doğruluğu değildir.</p>"
 body+="<h2>Koşullar</h2>"+table(["Bağlam","Alan ayrıca yok","Alan ayrıca var"],[["Tam üç olay","T","F"],["Yalnız güvenle seçilen olay","S","SF"]])
 body+="<p>N eski girdi referansı; D ayrı CPU okuyucusu. Belirsiz olaylarda S=T ve SF=F. Alan satırı ham değer/kaynak aralığı/durum içerir; doğru seçenek harfi verilmez.</p>"
 totals=[]
 for a in ALL:
  totals.append([a]+[str(result["cohorts"][co]["counts"][a]["correct"])+"/"+str(result["cohorts"][co]["n"]) for co in ("stress","controls")]+
   [str(result["combined_descriptive_only"]["counts"][a]["correct"])+"/288",result["combined_descriptive_only"]["counts"][a]["wrong"],result["combined_descriptive_only"]["counts"][a]["abstain"]])
 body+="<h2>Doğru cevaplar</h2>"+table(["Koşul","Stres","Kontrol","Toplam, betimsel","Yanlış","Çekimser"],totals)
 for row in totals:lines.append(" | ".join(map(str,row)))
 effects=[]
 for key in contrast_names:
  row=[contrast_names[key],key]
  for co in ("stress","controls"):
   z=result["cohorts"][co]["bootstrap"][key]
   row.append(pp(z["delta"])+" ["+pp(z["ci95"][0])+"; "+pp(z["ci95"][1])+"]")
  effects.append(row)
 lines+=["","ETKİLER: yüzde puan; köşeli parantez %95 aile bootstrap aralığı"]+[" | ".join(row) for row in effects]
 body+="<h2>İki müdahalenin ayrı etkileri</h2><p>Yüzde puan; köşeli parantez %95 aile bootstrap aralığı. 10.000 örnekleme, seed 13320261126; kohort × kaynak tabakaları korunur. Aralıklar seçilmiş ailelerde tanısaldır.</p>"
 body+=table(["Ölçüm","Formül","Stres","Kontrol"],effects)
 body+="<p>Ortalama alan etkisi = ((F−T)+(SF−S))/2; ortalama kaldırma etkisi = ((S−T)+(SF−F))/2; etkileşim = SF−S−F+T. Ek token, konum ve etkin uzunluk değiştiğinden saf anlamsal nedensellik iddiası yapılmaz.</p>"
 category=[]
 for co,v in result["cohorts"].items():
  for cat,z in v["categories"].items():
   category.append([names[co],names[cat],z["n"]]+[z["counts"][a]["wrong"] for a in ARMS])
 body+="<h2>Kategori bazında yanlış sayıları</h2>"+table(["Bölüm","Kategori","Soru",*ARMS],category)
 lines+=["","KATEGORİ YANLIŞLARI: bölüm | kategori | n | N | T | F | S | SF"]+[" | ".join(map(str,row)) for row in category]
 changes=[]
 for co,v in result["cohorts"].items():
  for key,z in v["paired"].items():changes.append([names[co],key,len(z["fixed"]),len(z["broken"]),len(z["changed_wrong"])])
 body+="<h2>Düzelen ve bozulan cevaplar</h2>"+table(["Bölüm","Son−ilk","Düzelen","Bozulan","Başka yanlışa dönen"],changes)
 lines+=["","DÜZELEN / BOZULAN / YANLIŞ TÜRÜ DEĞİŞEN"]+[" | ".join(map(str,row)) for row in changes]
 body+="<h2>Önceki hata grupları</h2>"
 for name,label in (("prior_33","Önceki 33 T hatası"),("owner_9","Önceki 9 sahip-var T hatası"),("owner_losses","Önceki 3 yeni sahip-var kaybı")):
  z=result["focus"][name]
  body+="<h3>"+label+"</h3>"+table(["Koşul","Doğru","Yanlış","Çekimser"],[[a,z["counts"][a]["correct"],z["counts"][a]["wrong"],z["counts"][a]["abstain"]] for a in ALL])
 body+="<h3>Üç sahip-var kaybı, tek tek</h3>"+table(["Soru","Doğru",*ALL],[[x["id"],x["choices"][x["target"]],*[answer(x,a) for a in ALL]] for x in rr if x["id"] in focus["owner_losses"]])
 decision=result["decision"];selected=decision["selected"]
 body+="<h2>Önceden belirlenmiş geliştirme kararı</h2><p>Uygun adaylar: "+esc(", ".join(decision["eligible"]) or "yok")+". Seçilen: <strong>"+esc(selected or "aday seçilmedi")+"</strong>.</p>"
 body+="<p>Her aday hem stres hem kontrolde sahip-var, sahip-yok ve özne hatalarında N'den kötü olmamalı. Sıralama: stres doğrusu, kontrol doğrusu, eşitlikte F/S/SF. Bu seçim bağımsız kabul değildir.</p>"
 lines+=["","KARAR: "+json.dumps(decision,ensure_ascii=False),"Sonraki bağımsız doğrulama/eğitim bu koşunun parçası değildir."]
 body+="<h2>288 sorunun tamamı</h2><p>✓ doğru, ✗ yanlış. D çekimserliği ayrı kalır. Logits, olasılıklar, kaynak ve kategori ayrıntıları JSON kayıtlarındadır.</p><label>Filtre: <input id='q' type='search' placeholder='Soru, aile veya sözcük'></label>"
 for x in rr:
  miss=any(x["predictions"][a]!=x["target"] for a in ARMS)
  body+="<details class='case "+("bad" if miss else "good")+"' id='"+esc(x["id"])+"'><summary>"+esc(x["id"]+" · "+names[x["cohort"]]+" · "+names[x["category"]]+" · "+("hata var" if miss else "beş görünüm doğru"))+"</summary>"
  body+="<pre>"+esc(x["context"])+"</pre><p><strong>"+esc(x["question"])+"</strong></p><p>"+esc(" | ".join(chr(65+i)+") "+v for i,v in enumerate(x["choices"])))+"</p>"
  body+="<p>Referans: "+esc(chr(65+x["target"])+") "+x["choices"][x["target"]])+"</p><pre>"+esc(x["field_line"])+"</pre>"
  body+=table(["N","T","F","S","SF","D"],[[answer(x,a) for a in ALL]])+"</details>"
 body+="<h2>Teknik denetim</h2><pre>"+esc(json.dumps(result["technical"],ensure_ascii=False,indent=2))+"</pre>"
 css="body{font:16px/1.55 system-ui;max-width:1200px;margin:24px auto;padding:0 18px;color:#17323d;background:#f8fafc}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:14px 0;background:white}th,td{border:1px solid #cad8df;padding:9px;text-align:left}th{background:#e8f1f5}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eaf0f5;padding:12px}details{padding:10px;margin:8px 0;background:white;border-left:4px solid #29845e}details.bad{border-left-color:#b85a35}summary{cursor:pointer;font-weight:600}input{font:inherit;padding:8px;width:min(600px,80%)}"
 script="document.getElementById('q').addEventListener('input',e=>{let s=e.target.value.toLocaleLowerCase('tr');document.querySelectorAll('details.case').forEach(d=>d.hidden=!d.textContent.toLocaleLowerCase('tr').includes(s));});"
 page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P133-R1 sonuç karşılaştırması</title><style>'+css+"</style><body>"+body+"<script>"+script+"</script></body></html>"
 assert page.count("class='case ")==288
 (OUT/"KARSILASTIRMA.html").write_text(page,encoding="utf8");(OUT/"KARSILASTIRMA.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
if __name__=="__main__":main()

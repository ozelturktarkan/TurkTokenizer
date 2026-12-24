"""Read-only post-run analysis of the frozen P132 run; no model imports or calls."""
import sys,json,collections,math,struct,hashlib,statistics,html
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from common import read,rows,sha,save,jsonl,verify_ready,verify_external,now
from report import bootstrap,focus
OUT=BASE/"analysis";ARMS=("N","R","T","D")
SPLITS=("new_assessment","old_regression")
SPLIT_NAME={"new_assessment":"Yeni değerlendirme (256)","old_regression":"Regresyon (512)"}
CAT_NAME={"owner_present":"Sahip var","owner_absent":"Sahip belirtilmemiş","subject":"Özne"}
CONTRASTS=(("N","R"),("N","T"),("N","D"),("R","T"),("T","D"))
def classification(row,arm):
 p=row["predictions"][arm]
 return "correct" if p==row["target"] else "abstain" if p is None else "wrong"
def total(rr,a):
 c=collections.Counter(classification(r,a) for r in rr);n=len(rr)
 return dict(n=n,correct=c["correct"],wrong=c["wrong"],abstain=c["abstain"],
  failures=n-c["correct"],accuracy=c["correct"]/n,coverage=(n-c["abstain"])/n)
def transition(row,a,b):
 x,y=classification(row,a),classification(row,b)
 if x!="correct" and y=="correct":return "fixed"
 if x=="correct" and y!="correct":return "broken"
 if row["predictions"][a]!=row["predictions"][b]:return "other_change"
 return "unchanged"
def compare(rr,a,b):
 ids={key:[] for key in ("fixed","broken","other_change","unchanged")}
 detailed=collections.Counter()
 for r in rr:
  ids[transition(r,a,b)].append(r["id"])
  detailed[classification(r,a)+"_to_"+classification(r,b)]+=1
 gain=total(rr,b)["correct"]-total(rr,a)["correct"]
 assert gain==len(ids["fixed"])-len(ids["broken"])
 return dict(counts={k:len(v) for k,v in ids.items()},net_correct=gain,transitions=dict(detailed),ids=ids)
def int_hash(x):return hashlib.sha256(struct.pack("<"+"q"*len(x),*x)).hexdigest()
def verify_shapes(raw,inputs):
 for index,r in enumerate(raw):
  assert r["index"]==index and r["arm"] in ("N","R","T")
  ids=inputs[r["id"]]["ids"][r["arm"]];n=len(ids);s=r["shape"]
  assert s["shape"]==[1,512] and s["active"]==n and s["last_active"]==n-1
  assert s["pad"]==151643 and s["padding_side"]=="right" and s["mask_dtype"]=="torch.bool"
  assert s["ids_sha256"]==int_hash(ids+[151643]*(512-n))
  assert s["mask_sha256"]==hashlib.sha256(bytes([1]*n+[0]*(512-n))).hexdigest()
  assert s["position_sha256"]==int_hash(list(range(n))+[n-1]*(512-n))
  assert all(math.isfinite(x) for x in r["logits"]+r["probabilities"])
  assert max(range(4),key=lambda i:r["logits"][i])==r["prediction"]
  assert abs(sum(r["probabilities"])-1)<1e-5
 return dict(status="PASS",actual_calls=len(raw),verified_shapes=len(raw),physical_tokens=512*len(raw),
  active_tokens=sum(r["shape"]["active"] for r in raw))
def relation(row,arm,events):
 i=row["predictions"][arm]
 if i is None:return ["çekimser"]
 if i==row["target"]:return ["doğru"]
 value=row["choices"][i]
 if value=="Belirtilmedi":return ["kaynak referansının desteklemediği Belirtilmedi"]
 found=[];target=row["target_event_reference_only"];verb=events[target]["verb"]
 for j,e in enumerate(events):
  scope="hedef olay" if j==target else "aynı fiilli rakip" if e["verb"]==verb else "farklı fiilli olay"
  for role,label in (("subject","özne"),("owner","açık sahip")):
   if e[role]==value:found.append(f"C{j+1}: {scope} / {label}")
 return found or ["kaynak kişi alanıyla eşlenmedi"]
def describe_stage(rr):
 t_bad=[r for r in rr if classification(r,"T")!="correct"]
 return dict(total=len(rr),role_correct=sum(r["query_role_correct"] for r in rr),
  correct_unique_event=sum(r["unique_correct_event"] for r in rr),
  field_correct=sum(r["field_correct"] for r in rr),
  deterministic_states=dict(collections.Counter(r["D"]["state"] for r in rr)),
  routing_states=dict(collections.Counter(r["routing"]["routing_state"] for r in rr)),
  D_failures_by_stage=dict(collections.Counter(r["failure_stage"] for r in rr if classification(r,"D")!="correct")),
  T_failures=len(t_bad),T_failures_with_correct_event=sum(r["unique_correct_event"] for r in t_bad),
  T_failures_with_correct_event_and_field=sum(r["unique_correct_event"] and r["field_correct"] for r in t_bad),
  T_failures_with_D_correct=sum(classification(r,"D")=="correct" for r in t_bad))
def pct(x):return f"{x*100:.2f}".replace(".",",")
def pp(x):return f"{x*100:+.2f}".replace(".",",")
def answer(r,a):
 i=r["predictions"][a]
 return "Çekimser" if i is None else chr(65+i)+") "+r["choices"][i]
def esc(x):return html.escape(str(x))
def table(headers,values):
 return "<table><thead><tr>"+"".join("<th>"+esc(x)+"</th>" for x in headers)+"</tr></thead><tbody>"+"".join(
  "<tr>"+"".join("<td>"+esc(x)+"</td>" for x in row)+"</tr>" for row in values)+"</tbody></table>"
def main():
 assert (BASE/"results/technical.json").exists(),"Wait for the finite inference run"
 assert read(BASE/"STATUS.json")["phase"] in ("COMPLETE","TECHNICAL_FAILURE"),"Run not finished"
 verify_ready();external=verify_external()
 frozen={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/"results").iterdir() if p.is_file()}
 original_summary=read(BASE/"results/summary.json")
 rr=rows(BASE/"results/all-768-questions.jsonl");raw=rows(BASE/"results/predictions.jsonl")
 assert len(rr)==768 and len(raw)==2400 and len({r["id"] for r in rr})==768
 assert read(BASE/"results/technical.json")["calls"]==2400
 assert read(BASE/"results/technical.json")["parameters_unchanged"]
 inputs={r["id"]:r for s in ("dev",*SPLITS) for r in rows(BASE/f"data/inputs/{s}.jsonl")}
 shapes=verify_shapes(raw,inputs)
 from schedule import sentinel_check,schedule
 sentinels=sentinel_check(raw)
 assert sentinels==read(BASE/"results/technical.json")["sentinels"]
 plan=schedule(rows(BASE/"data/inputs/dev.jsonl"),
  rows(BASE/"data/inputs/new_assessment.jsonl")+rows(BASE/"data/inputs/old_regression.jsonl"),read(BASE/"data/sentinels.json"))
 assert all((a["id"],a["arm"],a["phase"])==(b["id"],b["arm"],b["phase"]) for a,b in zip(raw,plan))
 records_by_id={r["id"]:r for r in rr}
 contexts={c["id"]:c for c in read(BASE/"data/reference/contexts-new.json")+
           read(BASE.parent/"P131-20261125/data/contexts.json")}
 public={r["id"]:r for s in SPLITS for r in rows(BASE/f"data/public/{s}.jsonl")}
 raw_main={(r["id"],r["arm"]):r for r in raw if r["phase"]=="main"}
 for r in rr:
  events=contexts[public[r["id"]]["context_id"]]["events"]
  assert all(r["predictions"][a]==raw_main[r["id"],a]["prediction"] for a in ("N","R","T"))
  assert r["predictions"]["D"]==inputs[r["id"]]["D"]["prediction"]
  r["posthoc_answer_patterns"]={a:relation(r,a,events) for a in ARMS}
  r["changes"]={a+"-"+b:transition(r,a,b) for a,b in CONTRASTS}
 report=dict(at=now(),status="POST_RUN_ANALYSIS",model_calls_added=0,training_steps=0,
  shapes=shapes,sentinels=sentinels,external=external,splits={},limitations=[
   "Referanslar ajan tasarımı sentetik taslak; bağımsız insan gold değildir.",
   "Regresyon görülmüş geliştirme verisidir; bu koşudan sonra yeni 256 soru da sonraki tasarım için görülmüş veridir.",
   "R/T hem metin biçimini hem etkin token sayısını değiştirir; saf semantik nedensellik ölçümü değildir.",
   "Fiziksel şekil sabitlendi; önceki farklı dolgu düzenlerinin sayısal hassasiyetinin kökü çözülmüş sayılmaz.",
   "D çekimserleri bütün paydalarda korunur. Doğru→çekimser kaybı yanlış cevaptan ayrıca gösterilir.",
   "Cevabın başka olay rolüne uyması gözlenen örüntüdür; modelin iç nedensel mekanizmasını tek başına kanıtlamaz."])
 for split in SPLITS:
  ss=[r for r in rr if r["split"]==split]
  totals={a:total(ss,a) for a in ARMS}
  assert totals==original_summary["splits"][split]["all"]
  cats={cat:{a:total([r for r in ss if r["category"]==cat],a) for a in ARMS} for cat in CAT_NAME}
  assert cats==original_summary["splits"][split]["categories"]
  report["splits"][split]=dict(totals=totals,categories=cats,
   changes={a+"-"+b:compare(ss,a,b) for a,b in CONTRASTS},diagnostics=describe_stage(ss),
   by_pattern={str(k):{a:total([r for r in ss if r.get("pattern")==k],a) for a in ARMS} for k in (1,2)} if split=="new_assessment" else {},
   family_joint_correct=original_summary["splits"][split]["family_joint_correct"])
 primary=bootstrap([r for r in rr if r["split"]=="new_assessment"])
 assert all(primary[k]==original_summary["primary"][k] for k in primary)
 report["primary"]=original_summary["primary"];twenty,nine=focus()
 report["prior_focus"]={}
 for name,ids in (("prior_20",twenty),("prior_9_subject_regressions",nine)):
  selected=[r for r in rr if r["id"] in ids];assert len(selected)==len(ids)
  report["prior_focus"][name]=dict(n=len(ids),totals={a:total(selected,a) for a in ARMS},
   changes={a+"-"+b:compare(selected,a,b) for a,b in CONTRASTS},ids=sorted(ids))
 technical=read(BASE/"results/technical.json");report["technical"]=technical
 report["timing"]=dict(main_arm_mean_seconds={a:statistics.mean(r["seconds"] for r in raw if r["phase"]=="main" and r["arm"]==a) for a in ("N","R","T")},
  main_arm_total_seconds={a:sum(r["seconds"] for r in raw if r["phase"]=="main" and r["arm"]==a) for a in ("N","R","T")},
  native_and_tokenizer_preparation_seconds=read(BASE/"data/manifest.json")["preparation_seconds"],
  D_mapping_time_separately_measured=False)
 # Full answer tables and all changed rows; report data never feeds inference.
 jsonl(OUT/"768-SORU.jsonl",rr)
 for split in SPLITS:
  changed=[r for r in rr if r["split"]==split and any(r["predictions"][a]!=r["predictions"]["N"] for a in ("R","T","D"))]
  jsonl(OUT/(split+"-degisenler.jsonl"),changed)
 save(OUT/"karsilastirma.json",report)
 lines=["P132 — Mevcut N modeli, N/R/T/D koşulları","25 Kasım 2026","",
  "Teknik durum: "+technical["status"]+"; 2400 gerçek ileri hesap; 0 eğitim/optimizer adımı.",
  "16 DEV sentinel x 3 koşul: başlangıç/son 48 çiftin cevabı, olasılıkları, logits ve girdi geometrisi karşılaştırıldı.",
  "P21 166 dosya + 131 dış kaynak özeti doğrulandı; model parametre hash'i değişmedi.","",
  "N: özgün kanıt. R: +soru rolü. T: +hesaplanan olay/durum. D: CPU kaynak alanı okuyucusu.",""]
 for split,x in report["splits"].items():
  lines.append(SPLIT_NAME[split])
  for a,t in x["totals"].items():lines.append(f'{a}: {t["correct"]} doğru / {t["wrong"]} yanlış / {t["abstain"]} çekimser; doğruluk %{pct(t["accuracy"])}; kapsam %{pct(t["coverage"])}')
  for key,c in x["changes"].items():
   lines.append(f'{key}: {c["counts"]["fixed"]} düzelen, {c["counts"]["broken"]} bozulan, {c["counts"]["other_change"]} diğer cevap değişimi; net {c["net_correct"]:+d}. Geçişler: '+json.dumps(c["transitions"],ensure_ascii=False))
  lines.append("Kategori (doğru / yanlış / çekimser):")
  for cat,vals in x["categories"].items():lines.append(CAT_NAME[cat]+": "+"; ".join(f'{a}={t["correct"]}/{t["wrong"]}/{t["abstain"]}' for a,t in vals.items()))
  lines.append("Aşama tanısı: "+json.dumps(x["diagnostics"],ensure_ascii=False));lines.append("")
 p=report["primary"]
 lines.append(f'Birincil T-N: {pp(p["delta_accuracy"])} yüzde puan; %95 aile bootstrap aralığı [{pp(p["ci95"][0])}, {pp(p["ci95"][1])}].')
 lines.append("Planın sınırlı ilerleme sinyali: "+("VAR" if p["limited_followup_signal"] else "YOK")+".")
 lines.append("Sonuç görüldükten sonra eşik/koşul/örnek değiştirilmedi; yeni koşu veya eğitim başlatılmadı.")
 for name,f in report["prior_focus"].items():
  lines.append(name+": "+json.dumps(f["totals"],ensure_ascii=False))
 lines.extend(["",*report["limitations"],"","Bütün sorular: 768-SORU.html / 768-SORU.jsonl. Teknik ham kayıtlar ../results içinde."])
 (OUT/"KARSILASTIRMA.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
 body=['<h1>P132 · Soru, olay ve rol kontrolü</h1>',
  '<p class="lead">Mevcut N modeli; yeni eğitim yok. 256 yeni değerlendirme + 512 regresyon sorusu.</p>',
  '<p>Teknik sözleşme: <strong>'+esc(technical["status"])+'</strong> · 2.400 ileri hesap · 48 sentinel çifti · P21 ve model ağırlıkları değişmedi.</p>',
  '<p>N: özgün kanıt · R: soru rolü · T: olay eşlemesi · D: kaynak alanını okuyan CPU kontrolü.</p>']
 for split,x in report["splits"].items():
  body.append("<h2>"+esc(SPLIT_NAME[split])+"</h2>")
  body.append(table(["Koşul","Doğru","Yanlış","Çekimser","Doğruluk","Kapsam"],[
   [a,t["correct"],t["wrong"],t["abstain"],"%"+pct(t["accuracy"]),"%"+pct(t["coverage"])] for a,t in x["totals"].items()]))
  body.append(table(["Geçiş","Düzelen","Bozulan","Diğer cevap değişimi","Net doğru","Doğru → çekimser"],[
   [key,c["counts"]["fixed"],c["counts"]["broken"],c["counts"]["other_change"],f'{c["net_correct"]:+d}',c["transitions"].get("correct_to_abstain",0)] for key,c in x["changes"].items()]))
  body.append(table(["Kategori","N yanlış/çekimser","R yanlış/çekimser","T yanlış/çekimser","D yanlış/çekimser"],[
   [CAT_NAME[cat],*[f'{vals[a]["wrong"]} / {vals[a]["abstain"]}' for a in ARMS]] for cat,vals in x["categories"].items()]))
 body.append("<h2>Önceden belirlenmiş birincil karşılaştırma</h2><p>T−N: <strong>"+pp(p["delta_accuracy"])+" yüzde puan</strong>; %95 aile bootstrap aralığı ["+pp(p["ci95"][0])+", "+pp(p["ci95"][1])+"]. 32 aile, 10.000 örnekleme; seed 13220261126.</p>")
 body.append("<p>Sınırlı sonraki doğrulama sinyali: <strong>"+("VAR" if p["limited_followup_signal"] else "YOK")+"</strong>. Teknik kontrol, pozitif alt güven sınırı ve üç kategoride hata artışı olmaması birlikte aranır.</p>")
 body.append("<h2>Önceki 9 özne sorusu</h2>")
 body.append(table(["Soru kimliği","Referans","N","R","T","D"],[
  [r["id"],r["answer"],*[answer(r,a)+(" ✓" if classification(r,a)=="correct" else " —" if classification(r,a)=="abstain" else " ✗") for a in ARMS]]
  for r in rr if r["id"] in nine]))
 body.append("<p>Bu tablo aynı P132 geometrisindeki sonuçlardır; P131'in eski farklı dolgulu N sayılarını yeni başlangıç değeri saymaz.</p>")
 body.append("<h2>Yorum sınırları</h2><ul>"+"".join("<li>"+esc(x)+"</li>" for x in report["limitations"])+"</ul>")
 body.append('<h2>Tüm 768 soru ve değişimler</h2><div class="filters"><label>Bölüm <select id="split"><option value="">Tümü</option><option value="new_assessment">Yeni 256</option><option value="old_regression">Regresyon 512</option></select></label> <label>Geçiş <select id="contrast"><option value="N-T">N → T</option><option value="N-R">N → R</option><option value="N-D">N → D</option><option value="R-T">R → T</option><option value="T-D">T → D</option></select></label> <label>Durum <select id="change"><option value="">Tümü</option><option value="fixed">Düzelen</option><option value="broken">Bozulan</option><option value="other_change">Diğer cevap değişimi</option><option value="changed">Cevabı değişen</option></select></label> <label>Ara <input id="query" placeholder="Soru, kişi veya aile kimliği"></label> <span id="count"></span></div>')
 for r in rr:
  attrs=' data-split="'+r["split"]+'" '+ " ".join('data-'+a.lower()+b.lower()+'="'+r["changes"][a+"-"+b]+'"' for a,b in CONTRASTS)
  label={"fixed":"Düzeldi","broken":"Bozuldu","other_change":"Diğer değişim","unchanged":"Değişmedi"}[r["changes"]["N-T"]]
  body.append('<details class="case"'+attrs+'><summary>'+esc(r["id"])+' · '+esc(CAT_NAME[r["category"]])+' · N→T: '+label+'</summary>')
  body.append("<p><strong>"+esc(r["question"])+"</strong></p><pre>"+esc(r["context"])+"</pre>")
  body.append("<p>Seçenekler: "+esc(" | ".join(chr(65+i)+") "+x for i,x in enumerate(r["choices"])))+"</p>")
  body.append("<p>Referans: "+esc(chr(65+r["target"])+") "+r["answer"])+" · hedef olay C"+str(r["target_event_reference_only"]+1)+"</p>")
  body.append(table(["Koşul","Cevap","Durum","Gözlenen cevap örüntüsü"],[
   [a,answer(r,a),{"correct":"Doğru","wrong":"Yanlış","abstain":"Çekimser"}[classification(r,a)],"; ".join(r["posthoc_answer_patterns"][a])] for a in ARMS]))
  body.append("<p>İstenen rol: "+esc(r["query"]["requested_role"])+" · olay: "+esc(r["routing"]["selected_event_id"])+" · durum: "+esc(r["routing"]["routing_state"])+" · D: "+esc(r["D"]["state"])+" · aşama: "+esc(r["failure_stage"])+"</p>")
  body.append("<details><summary>Aday ve kaynak izleri</summary><pre>"+esc(json.dumps(dict(query=r["query"],routing=r["routing"],D=r["D"]),ensure_ascii=False,indent=2))+"</pre></details></details>")
 css="body{font:16px/1.55 system-ui,sans-serif;max-width:1200px;margin:32px auto;padding:0 20px;color:#19252e;background:#f7f9fb}h1{font-size:32px}h2{margin-top:32px}.lead{font-size:19px}table{border-collapse:collapse;width:100%;margin:14px 0;background:white}th,td{padding:9px 12px;border:1px solid #ccd6df;text-align:left}th{background:#e5edf4}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2f7;padding:12px;border-radius:5px}.filters{position:sticky;top:0;padding:12px;background:#e3ecf4;border:1px solid #b9c8d6;display:flex;gap:10px;flex-wrap:wrap}select,input{padding:7px;font:inherit}.case{background:white;border:1px solid #c8d3dc;border-radius:5px;margin:10px 0;padding:12px}summary{cursor:pointer;font-weight:600}.case[hidden]{display:none}"
 js="const cases=[...document.querySelectorAll('.case')];const fields=['split','contrast','change','query'].map(id=>document.getElementById(id));function filter(){const [s,c,k,q]=fields.map(e=>e.value);let n=0;for(const row of cases){const v=row.getAttribute('data-'+c.replace('-','').toLowerCase());const ok=(!s||row.dataset.split===s)&&(!k||(k==='changed'?v!=='unchanged':v===k))&&(!q||row.textContent.toLocaleLowerCase('tr').includes(q.toLocaleLowerCase('tr')));row.hidden=!ok;if(ok)n++;}document.getElementById('count').textContent=n+' / 768 soru';}fields.forEach(e=>e.addEventListener('input',filter));filter();"
 page='<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>P132 · 768 soru karşılaştırması</title><style>'+css+"</style><body>"+"".join(body)+"<script>"+js+"</script></body></html>"
 assert page.count('class="case"')==768
 (OUT/"768-SORU.html").write_text(page,encoding="utf8")
 assert frozen=={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/"results").iterdir() if p.is_file()}
 verify_ready();verify_external()
 artifact_paths=[p for p in OUT.iterdir() if p.is_file() and p.name!="analysis-receipt.json"]
 save(OUT/"analysis-receipt.json",dict(at=now(),status="PASS",source_results_sha256=frozen,
  ready_sha256=sha(BASE/"controls/ready.json"),files_sha256={p.name:sha(p) for p in artifact_paths},
  row_count=768,comparisons_independently_recomputed=True,all_2400_shapes_verified=True,
  new_inference_calls=0,optimizer_steps=0,original_results_unchanged=True))
 print(json.dumps({k:v for k,v in report.items() if k in ("primary","splits","prior_focus","technical","timing")},ensure_ascii=False))
if __name__=="__main__":main()

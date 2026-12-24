"""Summarize fixed 2x2x2 P131 inference results; no model imports."""
from pathlib import Path
import json,hashlib,statistics,html,math
B=Path(__file__).resolve().parent
OLD=Path("V:/TurkTokenizer/Deneyler/P131-20261125")
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
CATS=("owner_present","owner_absent","subject")
def summarize():
 done=read(B/"inference-complete.json");assert done["status"]=="COMPLETE"
 for name,h in done["source_files"].items():assert sha(B/name)==h,name
 assert sha(B/"inputs.jsonl")==done["inputs_sha256"]
 rows=[json.loads(s) for s in (B/"inputs.jsonl").read_text(encoding="utf8").splitlines()]
 wanted={r["id"]:r for r in rows}
 assert len(rows)==len(wanted)==512
 raw={f"{m}-{i}{s}":read(B/f"results/{m}-{i}{s}.json") for m in "EN" for s in "OS" for i in "EN"}
 runs={k:{p["id"]:p for p in v["predictions"]} for k,v in raw.items()}
 metrics={}
 for k,pp in runs.items():
  assert set(pp)==set(wanted) and len(raw[k]["predictions"])==512
  for ident,p in pp.items():
   r=wanted[ident];assert p["target"]==r["target"]
   assert p["answer"]==r["choices"][p["prediction"]]
   assert p["prediction"]==max(range(4),key=p["probabilities"].__getitem__)
   assert p["correct"]==(p["prediction"]==p["target"])
   assert len(p["probabilities"])==4 and all(math.isfinite(x) and 0<=x<=1 for x in p["probabilities"])
   assert abs(sum(p["probabilities"])-1)<1e-5
  categories={}
  for cat in CATS:
   x=[p for p in pp.values() if p["category"]==cat]
   categories[cat]=dict(n=len(x),errors=sum(not p["correct"] for p in x),accuracy=statistics.mean(p["correct"] for p in x))
  metrics[k]=dict(categories=categories,total_errors=sum(not p["correct"] for p in pp.values()),
   accuracy=statistics.mean(p["correct"] for p in pp.values()),macro=statistics.mean(x["accuracy"] for x in categories.values()),
   nll=statistics.mean(p["nll"] for p in pp.values()),seconds=raw[k]["seconds"],
   subject_false_unspecified=sum(p["role"]=="subject" and p["answer"]=="Belirtilmedi" for p in pp.values()))
 def contrast(a,b,kind):
  groups={}
  changes=[]
  for cat in ("all",)+CATS:
   ids=[i for i,r in wanted.items() if cat=="all" or r["category"]==cat]
   counts=dict(n=len(ids),fixed=0,broken=0,wrong_to_wrong=0,same_wrong=0,same_correct=0)
   for i in ids:
    p=runs[a][i];q=runs[b][i]
    typ="fixed" if not p["correct"] and q["correct"] else "broken" if p["correct"] and not q["correct"] else "same_correct" if p["correct"] else "same_wrong" if p["prediction"]==q["prediction"] else "wrong_to_wrong"
    counts[typ]+=1
    if cat=="all" and p["prediction"]!=q["prediction"]:
     r=wanted[i]
     changes.append(dict(id=i,family_id=r["family_id"],category=r["category"],question=r["question"],context=r["context"],
      gold=r["answer"],before=p["answer"],after=q["answer"],type=typ))
   assert sum(counts[k] for k in ("fixed","broken","wrong_to_wrong","same_wrong","same_correct"))==len(ids)
   counts["net_correct_gain"]=counts["fixed"]-counts["broken"]
   groups[cat]=counts
  assert groups["all"]["net_correct_gain"]==metrics[a]["total_errors"]-metrics[b]["total_errors"]
  return dict(before=a,after=b,kind=kind,groups=groups,answer_changes=changes)
 comparisons={}
 for m in "EN":
  for s in "OS":
   comparisons[f"input_{m}_{s}"]=contrast(f"{m}-E{s}",f"{m}-N{s}","input_E_to_N")
  for i in "EN":
   comparisons[f"instruction_{m}_{i}"]=contrast(f"{m}-{i}O",f"{m}-{i}S","instruction_original_to_scoped")
 for i in "EN":
  for s in "OS":
   comparisons[f"checkpoint_{i}_{s}"]=contrast(f"E-{i}{s}",f"N-{i}{s}","checkpoint_E_to_N")
 for m in "EN":
  for i in "EN":
   for s in "OS":
    comparisons[f"own_baseline_{m}_{i}{s}"]=contrast(f"{m}-{m}O",f"{m}-{i}{s}","vs_own_original")
 historic={a:{p["id"]:p for p in read(OLD/f"results/eval-{a}.json")["predictions"]} for a in "PEN"}
 for m in "EN":
  assert all(runs[f"{m}-{m}O"][i]["prediction"]==historic[m][i]["prediction"] for i in wanted)
 changed20=[i for i in wanted if historic["P"][i]["correct"]!=historic["N"][i]["correct"]]
 nine=[i for i in changed20 if wanted[i]["role"]=="subject" and not historic["N"][i]["correct"]]
 assert len(changed20)==20 and len(nine)==9
 diagnostics={}
 for k,pp in runs.items():
  diagnostics[k]=dict(nine_original_subject_regressions_fixed=sum(pp[i]["correct"] for i in nine),
    nine_remaining_wrong=[i for i in nine if not pp[i]["correct"]],
    twenty_correct=sum(pp[i]["correct"] for i in changed20),
    changes_vs_own_original=comparisons["own_baseline_"+k[0]+"_"+k[2:]]["groups"])
 result=dict(status="COMPLETE",scope="Exploratory within-model diagnostic on all 512 previously seen synthetic P131 questions; one E/N checkpoint pair.",
  conditions=metrics,contrasts=comparisons,diagnostics=diagnostics,
  original_changed20=changed20,original_subject_regression9=nine,
  technical=done,training_steps=0,p21_unchanged=True,old_results_unchanged=True)
 save(B/"summary.json",result)
 allrows=[]
 for r in rows:
  allrows.append({k:r[k] for k in ("id","family_id","category","context","question","answer","choices")}|
   dict(original={a:r["choices"][historic[a][r["id"]]["prediction"]] for a in "PEN"},
    cells={k:v[r["id"]] for k,v in runs.items()},original_changed20=r["id"] in changed20,original_regression9=r["id"] in nine))
 save(B/"all-512.json",allrows)
 (B/"SONUC.txt").write_text(text_report(result),encoding="utf8")
 (B/"KARSILASTIRMA.html").write_text(html_report(result,allrows),encoding="utf8")
 save(B/"STATUS.json",dict(phase="COMPLETE",training_started=False,optimizer_steps=0,factorial_predictions=4096,anchor_predictions=1024))
 files={p.relative_to(B).as_posix():sha(p) for p in B.rglob("*") if p.is_file() and "tmp" not in p.relative_to(B).parts and p.name!="release-receipt.json"}
 save(B/"release-receipt.json",dict(status="COMPLETE",files_sha256=files,source_release_receipt_sha256=sha(OLD/"release-receipt.json"),training_steps=0))
 print(json.dumps(dict(status="COMPLETE",metrics=metrics,contrasts={k:v["groups"] for k,v in comparisons.items() if not k.startswith("own_baseline")},nine={k:v["nine_original_subject_regressions_fixed"] for k,v in diagnostics.items()}),ensure_ascii=False,indent=2))
def text_report(r):
 lines=["P131 — ÇAPRAZ GİRDİ VE ROL KAPSAMI KONTROLÜ","Eğitim adımı: 0. P21 ve kaynak P131 dosyaları aynı.",
 "512 görülmüş sentetik geliştirme sorusu; 2 model × 2 kanıt biçimi × 2 yönerge.",
 "Kod: model-girdi/yönerge. O=eski yönerge; S=rol kapsamı düzeltilmiş tek sabit yönerge.",
 "E girdisi: sahip yokken —; N girdisi: açık sahip belirtilmemiş.",
 "Ek 2 eski-padding tekrarında eski E/N cevapları doğrulandı. Ana 8 koşul aynı ortak padding ile hesaplandı.","",
 "Koşul | Sahip var hata/128 | Sahip yok hata/128 | Özne hata/256 | Toplam hata/512 | Doğruluk | Makro"]
 for k,v in r["conditions"].items():
  c=v["categories"];lines.append(f"{k} | {c['owner_present']['errors']} | {c['owner_absent']['errors']} | {c['subject']['errors']} | {v['total_errors']} | %{v['accuracy']*100:.4f} | %{v['macro']*100:.4f}")
 lines+=["","EŞLENMİŞ KARŞILAŞTIRMALAR","Düzelen: yanlış→doğru. Bozulan: doğru→yanlış. Yanlış değişimi: yanlış→başka yanlış."]
 for k,v in r["contrasts"].items():
  if k.startswith("own_baseline"):continue
  lines.append(f"{k}: {v['before']} → {v['after']}")
  for cat,c in v["groups"].items():
   lines.append(f"  {cat}: n={c['n']}, düzelen={c['fixed']}, bozulan={c['broken']}, yanlış değişimi={c['wrong_to_wrong']}, net={c['net_correct_gain']:+d}")
 lines+=["","ÖNCEKİ 9 ÖZNE HATASINDA DOĞRU CEVAP SAYISI"]
 for k,v in r["diagnostics"].items():lines.append(k+": "+str(v["nine_original_subject_regressions_fixed"])+"/9")
 lines+=["","YORUM SINIRI","Aynı checkpoint'teki E/N farkı metin müdahalesidir. Aynı metinde E/N model farkı eğitim sonucudur.",
 "Düzeltilmiş yönerge farklı sözcük ve uzunluk içerir; iç akıl yürütme mekanizmasını tek başına kanıtlamaz.",
 "Bu görülen geliştirme verisindeki sonuçla yeni bağımsız başarı iddiası veya P131 karar eşiği değişikliği yapılmaz.",
 "Tüm 512 cevap all-512.json ve KARSILASTIRMA.html içindedir. Her karşılaştırmanın değişen soru listesi summary.json içindedir."]
 return "\n".join(lines)+"\n"
def html_report(r,rows):
 esc=html.escape
 keys=list(r["conditions"])
 table=[]
 for k,v in r["conditions"].items():
  c=v["categories"]
  table.append(f"<tr><th>{k}</th><td>{c['owner_present']['errors']}</td><td>{c['owner_absent']['errors']}</td><td>{c['subject']['errors']}</td><td>{v['total_errors']}</td><td>%{v['accuracy']*100:.2f}</td><td>{r['diagnostics'][k]['nine_original_subject_regressions_fixed']}/9</td></tr>")
 contrasts=[]
 for name,c in r["contrasts"].items():
  if name.startswith("own_baseline"):continue
  g=c["groups"]["all"]
  sub="".join(f"<tr><td>{cat}</td><td>{x['fixed']}</td><td>{x['broken']}</td><td>{x['wrong_to_wrong']}</td><td>{x['net_correct_gain']:+d}</td></tr>" for cat,x in c["groups"].items())
  changes="".join(f"<tr><td>{esc(x['id'])}</td><td>{esc(x['question'])}</td><td>{esc(x['gold'])}</td><td>{esc(x['before'])}</td><td>{esc(x['after'])}</td><td>{esc(x['type'])}</td></tr>" for x in c["answer_changes"])
  contrasts.append(f"<details><summary>{name}: {c['before']} → {c['after']} — {g['fixed']} düzelen / {g['broken']} bozulan / {g['wrong_to_wrong']} yanlış değişimi</summary><table><tr><th>Alt küme</th><th>Düzelen</th><th>Bozulan</th><th>Yanlış değişimi</th><th>Net</th></tr>{sub}</table><div class='scroll'><table><tr><th>Kimlik</th><th>Soru</th><th>Referans</th><th>Önce</th><th>Sonra</th><th>Tür</th></tr>{changes}</table></div></details>")
 body=[]
 for x in rows:
  marked=" nine" if x["original_regression9"] else ""
  cells="".join("<td class='"+("ok" if x["cells"][k]["correct"] else "bad")+"'>"+esc(x["cells"][k]["answer"])+"</td>" for k in keys)
  body.append(f"<tr class='question{marked}'><td>{esc(x['id'])}{' ★' if x['original_regression9'] else ''}</td><td><details><summary>{esc(x['question'])}</summary><pre>{esc(x['context'])}</pre><p>Eski P: {esc(x['original']['P'])} · E: {esc(x['original']['E'])} · N: {esc(x['original']['N'])}</p></details></td><td>{esc(x['answer'])}</td>{cells}</tr>")
 return f"""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>P131 çapraz kontrol</title>
<style>body{{font:15px/1.5 system-ui,Segoe UI,sans-serif;background:#f2f5f7;color:#162d3d;margin:0;padding:28px}}main{{max-width:1450px;margin:auto}}section{{background:white;padding:22px;margin:22px 0;border:1px solid #d9e2e9;border-radius:9px}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{border:1px solid #dce3e8;padding:9px;text-align:left;vertical-align:top}}th{{background:#edf2f6;white-space:nowrap}}.ok{{background:#eff8f1}}.bad{{background:#fff0ef;font-weight:600}}.scroll{{overflow:auto}}summary{{cursor:pointer}}details{{margin:12px 0}}pre{{white-space:pre-wrap;min-width:290px;font:13px/1.5 Consolas,monospace}}input{{padding:10px;width:55%;margin:12px 15px 12px 0}}.nine td:first-child{{border-left:5px solid #cc8b26}}h1{{font-size:29px}}</style>
<main><h1>P131 — Çapraz girdi ve rol kapsamı</h1><p>25 Kasım 2026 · 512 sorunun tamamı · 8 koşul · 0 eğitim adımı</p>
<section><p><b>Koşul kodu:</b> model-girdi/yönerge. Örnek: N-ES = N modeli, E tablosu, düzeltilmiş yönerge. O eski yönerge; S rol kapsamı düzeltilmiş yönerge. E tablosunda yokluk “—”, N tablosunda “açık sahip belirtilmemiş”.</p>
<p>Hata sayıları aşağıda. Makro toplam doğruluk değildir; ayrıntısı JSON/metin raporunda. Bu daha önce görülmüş sentetik geliştirme verisidir, bağımsız değerlendirme değildir.</p>
<table><tr><th>Koşul</th><th>Sahip var /128</th><th>Sahip yok /128</th><th>Özne /256</th><th>Toplam /512</th><th>Doğruluk</th><th>Eski 9 hatada doğru</th></tr>{''.join(table)}</table></section>
<section><h2>Değişikliğin etkisi</h2><p>Her satır yalnız bir faktörü değiştirir. fixed=yanlış→doğru, broken=doğru→yanlış, wrong_to_wrong=yanlış→başka yanlış. Başlığı açarak bütün değişen soruları görebilirsiniz.</p>{''.join(contrasts)}</section>
<section><h2>512 sorunun bütün cevapları</h2><p>Yeşil doğru, kırmızı yanlış. ★ önceki 9 özne bozulmasından biri. Soruyu açarak kaynak bağlamını görebilirsiniz.</p>
<input id="search" placeholder="Soru, kişi veya kimlik ara"><label><input id="nine" type="checkbox" style="width:auto">Yalnız önceki 9 özne hatası</label><span id="count"></span>
<div class="scroll"><table id="answers"><thead><tr><th>Kimlik</th><th>Soru / kaynak</th><th>Referans</th>{''.join('<th>'+k+'</th>' for k in keys)}</tr></thead><tbody>{''.join(body)}</tbody></table></div></section>
<section><h2>Teknik kapsam</h2><p>4096 ana tahmin + 1024 eski sonuç tekrar tahmini. Model ağırlıkları donmuş, optimizer ve backward kapalı. Eski checkpoint'ler, P131 dosyaları ve P21 kilidi değişmedi. Model ve metin etkileri bu iki checkpoint üzerinde ayrıştırılır; tek seed ile genel mekanizma veya genel Türkçe başarısı iddiası yapılmaz.</p></section></main>
<script>const q=document.querySelector('#search'),n=document.querySelector('#nine'),rr=[...document.querySelectorAll('#answers tbody tr')];function filter(){{let count=0;const s=q.value.toLocaleLowerCase('tr');for(const r of rr){{const show=r.textContent.toLocaleLowerCase('tr').includes(s)&&(!n.checked||r.classList.contains('nine'));r.hidden=!show;if(show)count++;}}document.querySelector('#count').textContent=count+' soru';}}q.addEventListener('input',filter);n.addEventListener('change',filter);filter();</script></html>"""
if __name__=="__main__":summarize()

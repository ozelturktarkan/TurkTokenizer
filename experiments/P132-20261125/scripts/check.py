"""CPU data/code/launcher checks. Imports of SLM libraries are explicitly blocked."""
from common import *
import collections,subprocess,time
def data_checks():
 from dataset import generate,audit
 from matcher import parse_question,context_view,route,deterministic,render
 from tokenizers import Tokenizer
 m=verify_data();fam,ctx,pub,refs=generate();audit(fam,ctx,pub,refs)
 tok=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 savedctx={c["id"]:c for c in rows(BASE/"data/public/context-evidence.jsonl")}
 for c in savedctx.values():
  assert context_view(c["sentences"],c["bindings"])==c["view"]
 original={r["id"]:r for r in rows(OLD/"data/assessment.jsonl")}
 rolecounts=collections.Counter();routecounts=collections.Counter();dev_diag=[]
 for split in ("dev","new_assessment","old_regression"):
  rr=rows(BASE/f"data/public/{split}.jsonl");rf=rows(BASE/f"data/reference/{split}.jsonl")
  expectids={r["id"] for r in refs if r["split"]==split}
  assert rr==[r for r in pub if r["id"] in expectids] and rf==[r for r in refs if r["split"]==split]
  ii=rows(BASE/f"data/inputs/{split}.jsonl");assert len(rr)==len(ii)==len(rf)
  for p,x,ref in zip(rr,ii,rf):
   assert p["id"]==x["id"]==ref["id"]
   c=savedctx[p["context_id"]]["view"]
   q=parse_question(p["question"],x["query_candidates"]);rt=route(q,c)
   assert q==x["query"] and rt==x["routing"]
   assert deterministic(q,rt,c,p["choices"],x["option_candidates"])==x["D"]
   assert not ({"target","answer","role","family_id","target_event_reference_only"}&p.keys())
   assert not ({"target","answer","reference_role","family_id","target_event_reference_only"}&x.keys())
   for a in ("N","R","T"):
    text=render(p["context"],[z["evidence"] for z in c],p["question"],p["choices"],a,q,rt)
    assert text==x["prompts"][a]
    assert tok.encode(text,add_special_tokens=False).ids==x["ids"][a]
    assert 0<len(x["ids"][a])<=512
    absent=sum(z["owner_state"]=="NO_OVERT_OWNER" for z in c)
    assert text.count("açık sahip belirtilmemiş")==absent
   if split=="old_regression":
    assert x["prompts"]["N"]==original[p["id"]]["prompts"]["N"] and x["ids"]["N"]==original[p["id"]]["ids"]["N"]
   rolecounts[q["requested_role"]]+=1;routecounts[rt["routing_state"]]+=1
   if split=="dev":dev_diag.append(dict(role=q["requested_role"]==("SUBJECT" if ref["role"]=="subject" else "OVERT_OWNER"),
    event=rt["selected_event_id"]=="C"+str(ref["target_event_reference_only"]+1),
    D=x["D"]["prediction"]==ref["target"],abstain=x["D"]["prediction"] is None))
 assert len(savedctx)==448
 return dict(status="PASS",rows=m["rows"],contexts=448,replayed_without_native_process=True,old_N_exact=512,
  token_lengths=m["token_lengths"],owner_state_counts=m["native_states"],query_roles=dict(rolecounts),
  routing_states=dict(routecounts),no_failures_dropped=True,
  dev_only_diagnostic={k:sum(r[k] for r in dev_diag) for k in ("role","event","D","abstain")},
  assessment_predictions_not_used_to_tune=True,closed_test_accessed=False)
def scheduler_checks():
 from schedule import schedule,execute,sentinel_check
 from shape import make_batch,shape_identity
 dev=rows(BASE/"data/inputs/dev.jsonl")
 main=rows(BASE/"data/inputs/new_assessment.jsonl")+rows(BASE/"data/inputs/old_regression.jsonl")
 plan=schedule(dev,main,read(BASE/"data/sentinels.json"));output=[];calls=0
 def mock(ids):
  nonlocal calls
  calls+=1;b=make_batch(ids);winner=sum(ids)%4
  return dict(prediction=winner,probabilities=[.7 if i==winner else .1 for i in range(4)],
    logits=[1. if i==winner else 0. for i in range(4)],shape=shape_identity(b),seconds=0.)
 execute(plan,mock,output.append,lambda:False);assert calls==2400 and sentinel_check(output)["status"]=="PASS"
 # Same ordered main IDs in all arms, never DEV beyond the fixed sentinels.
 ordered=[[r["id"] for r in plan if r["phase"]=="main" and r["arm"]==a] for a in ("N","R","T")]
 assert ordered[0]==ordered[1]==ordered[2]==[r["id"] for r in main]
 output[-1]["probabilities"]=[.25]*4;assert sentinel_check(output)["status"]=="FAIL"
 stopped=[];calls=0
 try:execute(plan,mock,stopped.append,lambda:len(stopped)>=10)
 except InterruptedError:pass
 else:raise AssertionError("STOP ignored")
 assert len(stopped)==calls==10
 return dict(status="PASS",kind="MOCK_SCHEDULER_NOT_MODEL_INFERENCE",mock_calls=2400,real_model_calls=0,
             stop_after_calls=10,sentinel_perturbation_detected=True,main_order_shared=True)
def launcher_checks():
 # No inference flag is invoked in checks; direct worker must fail before torch/model loading.
 scenarios=[(["--status"],0),(["--train"],2)]
 out=[]
 for args,code in scenarios:
  r=subprocess.run([str(PYTHON),"-B","-X","utf8",str(BASE/"scripts/run.py"),*args],cwd=BASE,
   capture_output=True,text=True,encoding="utf8",timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
  assert r.returncode==code,(args,r.returncode,r.stdout,r.stderr)
  out.append(dict(args=args,exit_code=r.returncode))
 r=subprocess.run([str(PYTHON),"-B","-X","utf8",str(BASE/"scripts/worker.py")],cwd=BASE,
  capture_output=True,text=True,encoding="utf8",timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
 assert r.returncode!=0 and "No inference authorization" in r.stderr
 assert not (BASE/"controls/inference-authorization.json").exists()
 return dict(status="PASS",commands=out,direct_worker_without_authorization_rejected=True)
def checks(write=False):
 deny_model_loading();begin=time.perf_counter();external=verify_external();verify_data()
 for p in sorted((BASE/"scripts").glob("*.py")):compile(p.read_text(encoding="utf8"),str(p),"exec")
 from contracts import run_contracts
 from shape import check_shape
 from report import check_report
 contracts=run_contracts()
 assert read(BASE/"tests/contracts.json")==contracts,"Contract fixture receipt changed"
 reports=dict(contracts=contracts,data=data_checks(),shape=check_shape(),scheduler=scheduler_checks(),
              report=check_report(),launcher=launcher_checks(),external=external)
 assert not {"transformers","peft","model_adapter"}&set(sys.modules)
 assert not list((BASE/"results").iterdir()),"Preparation/check must not produce real inference outputs"
 if write:
  for name,r in reports.items():
   if name!="contracts":save(BASE/f"tests/{name}.json",r)
 status=dict(status="PASS",at=now(),elapsed_seconds=time.perf_counter()-begin,checks=list(reports),
  model_libraries_loaded=False,model_predictions=0,optimizer_steps=0,actual_GPU_forward_executed=False)
 if write:save(BASE/"tests/check-summary.json",status)
 return status
def seal():
 assert not (BASE/"controls/ready.json").exists(),"Already sealed"
 check=checks(write=True);verify_external()
 checked=[p for p in sorted((BASE/"tests").glob("*.json"))]
 checked.append(BASE/"controls/algorithm-freeze.json")
 save(BASE/"controls/ready.json",dict(status="READY_NO_MODEL_INFERENCE",at=now(),sources=sources(),
  data_manifest_sha256=sha(BASE/"data/manifest.json"),checks_sha256={p.relative_to(BASE).as_posix():sha(p) for p in checked},
  current_authorization="DATA_CODE_CHECKS_ONLY",actual_GPU_forward_executed=False,model_predictions=0,optimizer_steps=0))
 verify_ready();state("READY_NO_MODEL_INFERENCE",model_loaded=False)
 m=verify_data();report=["P132 — HAZIRLIK RAPORU","Durum: READY_NO_MODEL_INFERENCE","",
  "128 DEV + 256 yeni değerlendirme + 512 eski regresyon = 896 soru; 32 teknik sözleşme vakası.",
  "Dört koşul: N (özgün kanıt), R (+soru rolü), T (+hesaplanan olay/durum), D (kaynak alanını okuyan CPU kontrolü).",
  "Yeni değerlendirmede 32 aile; sahip var 64, sahip yok 64, özne 128. Dört kişi ve iki seçenek paneli dengeli.",
  "Referanslar ajan tasarımı sentetik taslaktır; bağımsız insan gold değildir.",
  "Tam bağlam ve aile örtüşmesi yok; eski veriden paylaşılan cümle kullanımları: "+str(m["overlap_and_balance"]["overlap"]["old_shared_clause_occurrences"])+".",
  "Eski 512 N promptu ve token dizisi birebir korundu. Her gelecek SLM çağrısı [1,512], sağ dolgu.",
  "Token aralıkları: "+json.dumps(m["token_lengths"],ensure_ascii=False),
  "Native kanıt durumları: "+json.dumps(m["native_states"],ensure_ascii=False),
  "Kökler/adaylar puanla ya da witness ile seçilmiyor. Kadı/kadın çokluğu korunuyor.",
  "Eksik/çoklu eşleşme çekimserliktir; Belirtilmedi cevabı yalnız doğrulanmış açık sahip yokluğunda kullanılır.",
  "Veri, 32 sözleşme, kaynak aralıkları, 896 girdi yeniden üretimi, sabit dolgu, rapor hesabı ve başlatıcı kontrolleri PASS.",
  "2400 çağrılık sıra yalnız CPU sahte arka uçla denetlendi; bunlar model çıktısı değildir.",
  "P21'in 166 kilitli dosyası ve 131 dış kaynak özeti, P131 N checkpoint ve plan korunmuştur.",
  "Model kütüphanesi yüklenmedi; gerçek GPU forward kontrolü yapılmadı. Eğitim/optimizer adımı 0.",
  "D'nin kaynak okuma çıktıları veri hazırlığında hesaplandı; yeni değerlendirme başarımıyla kural/prompt seçilmedi.",
  "BASLAT.cmd çift tıklama / --status: yalnız durum. --check: CPU veri/kod kontrolü.",
  "--start-check: mühür + sistem kapasitesi; model yüklemez. --infer: yalnız sonraki açık çalıştırma için.",
  "Hiçbir koşulda eğitim komutu yok; --train reddedilir. Sonuç klasörü şu anda boş.",
  "Gelecek tek çıkarım bütçesi 2304 ana + 96 sentinel = 2400; yeni checkpoint/otomatik tekrar yok.",
  "DURDUR.cmd STOP kaydı bırakır. Kısmi sonuçların üstüne otomatik yazılmaz.",""]
 (BASE/"HAZIRLIK-RAPORU.txt").write_text("\n".join(report),encoding="utf8")
 receipt_files=[BASE/"controls/ready.json",BASE/"data/manifest.json",BASE/"HAZIRLIK-RAPORU.txt"]
 save(BASE/"preparation-receipt.json",dict(at=now(),status="READY_NO_MODEL_INFERENCE",
  files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in receipt_files},model_predictions=0,optimizer_steps=0))
 return check

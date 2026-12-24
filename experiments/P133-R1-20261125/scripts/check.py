"""CPU-only data and code verification. No transformer/native process or model execution."""
from common import *
import collections,subprocess,time,ast,inspect
def data_checks():
 from prepare import materialize
 from views import render_views
 from shape import make_batch,shape_identity,ARMS
 expected,meta=materialize();manifest=verify_data()
 for name,value in expected.items():
  assert (rows(BASE/"data"/name) if name.endswith(".jsonl") else read(BASE/"data"/name))==value,name
 for k,v in meta.items():assert manifest[k]==v,k
 assert meta["rows"]==dict(main=288,sentinel=16) and meta["prompt_views"]==1520
 assert meta["routing_states"]==dict(UNIQUE=284,AMBIGUOUS=4)
 assert meta["D_states"]==dict(ANSWER=278,OPTION_AMBIGUOUS=6,ABSTAIN_ROUTE=4)
 rr=expected["reference/main.jsonl"]
 assert len({r["family_id"] for r in rr})==36
 assert dict(collections.Counter(r["category"] for r in rr))==dict(owner_present=72,subject=144,owner_absent=72)
 assert all(n==8 for n in collections.Counter(r["family_id"] for r in rr).values())
 assert collections.Counter(r["cohort"] for r in rr)==dict(stress=160,controls=128)
 assert collections.Counter(r["split"] for r in rr)==dict(new_assessment=152,old_regression=136)
 for source in ("new_assessment","old_regression"):
  for cat in ("owner_present","owner_absent","subject"):
   counts=collections.Counter(r["target"] for r in rr if r["cohort"]=="controls" and r["split"]==source and r["category"]==cat)
   assert len(counts)==4 and len(set(counts.values()))==1
 contexts={c["id"]:c for c in expected["public/context-evidence.jsonl"]}
 archived={(r["id"],r["arm"]):r for r in expected["reference/archived-NT.jsonl"]}
 fallback=0;checked=0;shape_matches=0
 for split in ("main","sentinel"):
  public={r["id"]:r for r in expected[f"public/{split}.jsonl"]}
  for x in expected[f"inputs/{split}.jsonl"]:
   p=public[x["id"]];cv=contexts[p["context_id"]]["view"]
   assert not ({"target","answer","family_id","reference_role","target_event_reference_only"}&x.keys())
   assert set(p)=={"id","context_id","context","sentences","question","choices"}
   y=render_views(p["context"],p["question"],list(reversed(p["choices"])),x["query"],x["routing"],cv)
   assert y["field_line"]==x["field_line"] and y["computed_field"]==x["computed_field"]
   assert x["prompts"]["F"].replace(x["field_line"]+"\n","")==x["prompts"]["T"]
   assert x["prompts"]["SF"].replace(x["field_line"]+"\n","")==x["prompts"]["S"]
   if not x["cropping_applied"]:
    fallback+=1;assert x["prompts"]["S"]==x["prompts"]["T"] and x["prompts"]["SF"]==x["prompts"]["F"]
   else:
    sid=x["routing"]["selected_event_id"]
    for c in cv:
     if c["sentence_id"]!=sid:assert c["text"] not in x["prompts"]["S"] and c["sentence_id"]+" |" not in x["prompts"]["S"]
    assert x["field_line"].count("Alan kanıtı:")==1
   for arm in ARMS:
    geometry=shape_identity(make_batch(x["ids"][arm]))
    assert geometry["shape"]==[1,512] and geometry["active"]==len(x["ids"][arm])
    if split=="main" and arm in ("N","T"):
     assert geometry==archived[x["id"],arm]["shape"];shape_matches+=1
    checked+=1
 assert checked==1520 and shape_matches==576 and fallback==5
 # Interface isolation is enforced by function signatures as well as poisoned metadata fixtures.
 assert list(inspect.signature(render_views).parameters)==["context_text","question","choices","query","routing","context_view"]
 examples=read(PLAN/"tasarim-ornekleri.json")["examples"]
 lookup={r["id"]:r for r in expected["inputs/main.jsonl"]}
 for e in examples:
  assert lookup[e["id"]]["prompts"]==e["prompts"] and lookup[e["id"]]["field_line"]==e["field_line"]
 return dict(status="PASS",rows=meta["rows"],families=36,contexts=meta["contexts"],prompt_views=checked,
  token_lengths=meta["token_lengths"],routing=meta["routing_states"],D=meta["D_states"],
  fallback_questions=fallback,archived_NT_physical_identities=shape_matches,all_prompts_reproduced=True,
  planned_examples_unchanged=True,source_and_choice_isolation=True,native_calls=0)
def scheduler_checks():
 from schedule import schedule,execute,sentinel_check
 from shape import make_batch,shape_identity,ARMS
 from report import archive_check
 main=rows(BASE/"data/inputs/main.jsonl");dev=rows(BASE/"data/inputs/sentinel.jsonl")
 plan=schedule(dev,main,read(BASE/"data/sentinels.json"));out=[];calls=0
 def mock(ids):
  nonlocal calls
  calls+=1;winner=sum(ids)%4
  return dict(prediction=winner,probabilities=[.7 if i==winner else .1 for i in range(4)],
   logits=[1. if i==winner else 0. for i in range(4)],shape=shape_identity(make_batch(ids)),seconds=0.)
 execute(plan,mock,out.append,lambda:False)
 assert calls==1600 and sentinel_check(out)["status"]=="PASS"
 for a in ARMS:assert [r["id"] for r in plan if r["phase"]=="main" and r["arm"]==a]==[r["id"] for r in main]
 fake_archive=[dict(r) for r in out if r["phase"]=="main" and r["arm"] in ("N","T")]
 assert archive_check(out,fake_archive)["status"]=="PASS"
 fake_archive[0]={**fake_archive[0],"logits":[5.]*4}
 assert archive_check(out,fake_archive)["status"]=="FAIL"
 out[-1]={**out[-1],"probabilities":[.25]*4};assert sentinel_check(out)["status"]=="FAIL"
 stopped=[];calls=0
 try:execute(plan,mock,stopped.append,lambda:len(stopped)>=10)
 except InterruptedError:pass
 else:raise AssertionError("STOP ignored")
 assert calls==len(stopped)==10
 return dict(status="PASS",kind="MOCK_CPU_NOT_MODEL_INFERENCE",mock_main_and_sentinel_calls=1600,stop_fixture_calls=10,
  real_model_calls=0,sentinel_pairs=80,sentinel_deviation_detected=True,archive_deviation_detected=True,shared_order=True)
def launcher_checks():
 results=[]
 for args,code in [([],0),(["--status"],0),(["--train"],2)]:
  r=subprocess.run([str(PYTHON),"-B","-X","utf8",str(BASE/"scripts/run.py"),*args],cwd=BASE,
   capture_output=True,text=True,encoding="utf8",timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
  assert r.returncode==code,(args,r.stdout,r.stderr);results.append(dict(args=args,exit_code=code))
 for file in ("worker.py","model_adapter.py"):
  r=subprocess.run([str(PYTHON),"-B","-X","utf8",str(BASE/"scripts"/file)],cwd=BASE,
   capture_output=True,text=True,encoding="utf8",timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
  assert r.returncode!=0 and "No inference authorization" in r.stderr,file
 # A double-click-equivalent invocation receives only Enter for the final pause.
 r=subprocess.run(["cmd.exe","/d","/c",str(BASE/"BASLAT.cmd")],cwd=BASE,input="\n",
  capture_output=True,text=True,errors="replace",timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
 assert r.returncode==0 and "model_predictions" in r.stdout and "P133" in r.stdout
 assert not (BASE/"controls/inference-authorization.json").exists()
 return dict(status="PASS",commands=results,default_cmd_status_only=True,default_cmd_pause=True,
  unauthorized_worker_and_adapter_rejected=True,infer_flag_never_invoked=True)
def code_checks():
 for p in sorted((BASE/"scripts").glob("*.py")):
  text=p.read_text(encoding="utf8");compile(text,str(p),"exec")
  tree=ast.parse(text)
  for n in ast.walk(tree):
   if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute):assert n.func.attr not in ("backward","train","step"),(p.name,n.lineno)
 for name in ("matcher.py","evidence_legacy.py","contracts.py"):
  assert sha(BASE/"scripts"/name)==sha(OLD/"scripts"/name)
 return dict(status="PASS",frozen_P132_modules_exact=3,no_training_calls=True,python_sources_compile=True)
def checks(write=False):
 deny_model_loading();begin=time.perf_counter();external=verify_external();verify_data()
 from contracts import run_contracts
 from view_contracts import run_view_contracts
 from shape import check_shape
 from report import check_report
 from readout import check_readout
 old=run_contracts();new=run_view_contracts()
 assert old==read(OLD/"tests/contracts.json")
 assert [c["name"] for c in new["cases"]]==config()["preparation_checks"]["new_cases"]
 assert len(old["cases"])+len(new["cases"])==48
 reports=dict(contracts=old,view_contracts=new,readout=check_readout(),code=code_checks(),data=data_checks(),shape=check_shape(),
  scheduler=scheduler_checks(),report=check_report(),launcher=launcher_checks(),external=external)
 assert not {"transformers","peft","model_adapter","native"}&set(sys.modules)
 assert not any((BASE/"results").iterdir())
 if write:
  for name,r in reports.items():save(BASE/f"tests/{name}.json",r)
 result=dict(status="PASS",at=now(),elapsed_seconds=time.perf_counter()-begin,checks=list(reports),
  contract_cases=48,model_predictions=0,native_calls=0,optimizer_steps=0,actual_GPU_forward_executed=False,model_libraries_loaded=False)
 if write:save(BASE/"tests/check-summary.json",result)
 return result
def seal():
 assert not (BASE/"controls/ready.json").exists()
 check=checks(write=True);verify_external()
 save(BASE/"controls/ready.json",dict(status="READY_NO_MODEL_INFERENCE",at=now(),sources=sources(),
  data_manifest_sha256=sha(BASE/"data/manifest.json"),
  checks_sha256={p.relative_to(BASE).as_posix():sha(p) for p in sorted((BASE/"tests").glob("*.json"))},
  current_authorization="DATA_CODE_CHECKS_ONLY",actual_GPU_forward_executed=False,model_predictions=0,optimizer_steps=0))
 verify_ready();state("READY_NO_MODEL_INFERENCE",model_loaded=False)
 m=verify_data()
 lines=["P133 — HAZIRLIK RAPORU","READY_NO_MODEL_INFERENCE","",
  "288 görülmüş geliştirme sorusu / 36 aile: 160 stres + 128 başarı/sınır kontrolü.",
  "72 sahip-var, 72 sahip-yok, 144 özne. Kaynak: 152 yeni, 136 eski regresyon.",
  "16 ayrı DEV sentinel. 1.440 ana + 80 farklı sentinel girdisi hazır; bütün 1.520 görünüm <=512 token.",
  "Token aralıkları: "+json.dumps(m["token_lengths"],ensure_ascii=False),
  "T/F/S/SF 2x2 ve N referansı aynı donmuş N modelini kullanacak. D ayrı CPU kontrolüdür.",
  "284 tekil / 4 belirsiz ana soru; D 278 cevap / 6 seçenek belirsiz / 4 olay çekimser.",
  "Sahip yokluğu, belirsizlik ve çoklu G0 kökleri ayrı. Belirsizlikte S=T; SF=F.",
  "P132 matcher/evidence/contracts birebir. Bütün 608 N/T girdi metni/tokenı P132 ile aynı.",
  "576 ana N/T fiziksel maske/konum/ID özeti P132 arşiviyle birebir.",
  "48 CPU alan/olay sözleşmesi ve 5 çıktı-token regresyon kontrolü; veri yeniden üretimi, şekil, kaynak/etiket ayrımı, faktöriyel rapor ve başlatıcı PASS.",
  "1.600 çağrılık sıra sahte CPU arka ucuyla sınandı; gerçek model cevabı değildir.",
  "Sentinel ve arşiv sapması, durdurma, kategori kaybı, yetkisiz worker/adapter reddi sınandı.",
  "P21'in 166 kilitli dosyası ve 285 dış kaynak özeti korunmuştur; yeni native süreç yok.",
  "BASLAT.cmd çift tıklama yalnız durum gösterir ve pencereyi açık tutar. --train reddedilir.",
  "Gelecek --infer bütçesi 1.600; otomatik tekrar/üzerine yazma yok. Mühürlü testler başlangıçta yeniden yazılmaz.",
  "R1 hazırlığında model yüklenmedi. Önceki hatalı P133 koşusu 81 çağrıda korunuyor. R1 model/native çıkarımı 0; eğitim/optimizer 0; yeni checkpoint 0. results boş.",
  "Gerçek GPU sayısal davranışı ve N/T arşiv eşitliği yalnız sonraki açık çıkarımda ölçülebilir.",
  "Referanslar ajan sentetik taslağıdır; kontrol seçimi geçmiş T başarısına bağlıdır; bağımsız sonuç değildir.",""]
 (BASE/"HAZIRLIK-RAPORU.txt").write_text("\n".join(lines),encoding="utf8")
 save(BASE/"preparation-receipt.json",dict(at=now(),status="READY_NO_MODEL_INFERENCE",
  files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in (BASE/"controls/ready.json",BASE/"data/manifest.json",BASE/"HAZIRLIK-RAPORU.txt")},
  model_predictions=0,native_calls=0,optimizer_steps=0))
 return check

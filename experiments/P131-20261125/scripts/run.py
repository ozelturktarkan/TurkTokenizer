from common import *
import argparse,subprocess,traceback,signal,uuid,shutil,ctypes
def stop(*args):
 (BASE/"STOP").touch();log("STOP requested. Active training saves after the current optimizer step.")
def preflight(gpu=False):
 assert not read(EXP/"completion-controller-v1/control.json")["enabled"],"Automatic controller must remain disabled"
 assert shutil.disk_usage(BASE).free>=4*1024**3,"Need 4 GiB free disk"
 verified=verify_external()
 if gpu:
  text=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.free","--format=csv,noheader,nounits"],text=True).strip()
  assert int(text.splitlines()[0].rsplit(",",1)[1])>=5500,"Need 5500 MiB free VRAM"
  class Mem(ctypes.Structure):
   _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in
    ("total_phys","avail_phys","total_page","avail_page","total_virtual","avail_virtual","avail_extended")]
  m=Mem();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
  assert m.avail_page>=3*1024**3,"Need 3 GiB Windows commit"
  verified.update(gpu=text,available_commit=m.avail_page)
 save(BASE/"controls/runtime-preflight.json",dict(status="PASS",at=now(),**verified));log("PREFLIGHT PASS")
def execute(tag,script,args=(),training=False):
 if (BASE/"STOP").exists():raise KeyboardInterrupt()
 env=os.environ.copy()
 if not training:env.pop("P131_TRAIN_REQUEST",None)
 path=BASE/"logs"/(tag+".log")
 with path.open("a",encoding="utf8") as f:
  proc=subprocess.Popen([str(PYTHON),"-B","-X","utf8",str(BASE/"scripts"/script),*args],
   cwd=BASE,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",errors="replace",
   creationflags=subprocess.CREATE_NO_WINDOW,bufsize=1)
  try:
   for line in proc.stdout:print(line,end="",flush=True);f.write(line);f.flush()
   code=proc.wait()
  except BaseException:
   if proc.poll() is None:proc.terminate();proc.wait()
   raise
 if code==130 or (BASE/"STOP").exists():raise KeyboardInterrupt()
 if code:raise RuntimeError(f"{tag} failed ({code}); {path}; no automatic parameter changes")
def verify_ready():
 ready=read(BASE/"controls/ready.json");assert ready["status"]=="READY"
 assert ready["identity"]==identity(),"Sources/data changed after checks"
 for rel,h in ready["checks_sha256"].items():assert sha(BASE/rel)==h,rel
 for name in ("cpu","gpu","report","startup"):assert read(BASE/f"tests/{name}.json")["status"]=="PASS"
 return ready
def training_preflight():
 # Sealed technical evidence is immutable; runtime capacity goes to a separate file.
 verify_data();verify_ready()
 preflight(gpu=True)
 verify_ready()  # Regression guard: fresh runtime observations cannot mutate evidence.

def seal_preflight_snapshot():
 runtime=read(BASE/"controls/runtime-preflight.json")
 assert runtime["status"]=="PASS"
 save(BASE/"tests/preflight.json",runtime)

def unchanged_gpu_check_available():
 p=BASE/"controls/ready.json"
 if not p.exists():return False
 old=read(p);current=identity()
 protected=("scripts/model.py","scripts/common.py","scripts/check.py","protocol.json","external-sources.json")
 if old["identity"]["data_manifest"]!=current["data_manifest"]:return False
 if any(old["identity"]["sources"].get(k)!=current["sources"].get(k) for k in protected):return False
 for rel in ("tests/gpu.json","tests/initial-state.pt"):
  if old["checks_sha256"].get(rel)!=sha(BASE/rel):return False
 return read(BASE/"tests/gpu.json")["status"]=="PASS"
def seal_ready():
 seal_preflight_snapshot()
 checks=[BASE/"tests"/(n+".json") for n in ("cpu","gpu","report","startup","preflight")]
 checks.append(BASE/"tests/initial-state.pt")
 ready=dict(status="READY",at=now(),identity=identity(),checks_sha256={p.relative_to(BASE).as_posix():sha(p) for p in checks},
  training_started=False,optimizer_steps_executed=0,actual_optimizer_and_resume_not_executed=True)
 save(BASE/"controls/ready.json",ready)
 manifest=verify_data();gpu=read(BASE/"tests/gpu.json")
 text=["P131 — HAZIRLIK RAPORU","READY / Eğitim başlatılmadı / optimizer adımı: 0","",
  "Veri: 144 aile, 576 bağlam, 1152 soru (512 eğitim / 128 DEV / 512 pilot değerlendirme).",
  "Dört koşul: P / E / N / X. Aynı aile varyantları aynı bölümde; hedef/seçenekler koşullar arasında sabit.",
  "Referanslar ajan tasarımı sentetik taslaktır; bağımsız insan gold değildir.",
  "P21 kilidindeki 166 dosya, P128 kaynak makbuzu ve yerel model snapshot'ı doğrulandı.",
  "Veri/kanıt/bozulmuş kontrol/yokluk-belirsizlik/çiftler/örtüşme ve rapor hesapları PASS.",
  "Gerçek GPU: yalnız TRAIN teknik örneklerinde dört ileri hesap; backward ve optimizer oluşturma yasaklandı.",
  "Ağırlıklar aynı kaldı; başlangıç durumu kaydet/yükle, maske ve etiketten bağımsız ileri hesap geçti.",
  "Gerçek optimizer adımı ve eğitim checkpoint devamı bu hazırlıkta çalıştırılmadı.",
  "Native durumlar: "+json.dumps(manifest["native_statuses"],ensure_ascii=False),
  "Native çağrılar: "+json.dumps(manifest["native_calls"],ensure_ascii=False),
  "Token uzunlukları: "+json.dumps(manifest["token_lengths"],ensure_ascii=False),
  "Parametreler: "+json.dumps(gpu["parameters"],ensure_ascii=False),
  "Örtüşme: "+json.dumps(manifest["overlap"],ensure_ascii=False),"",
  "BASLAT.cmd (argümansız): yalnız durum. BASLAT.cmd --check: eğitimsiz kontroller.",
  "BASLAT.cmd --start-check: --train ile aynı başlangıç kontrolleri; eğitim veya worker başlatmaz.",
  "Anlık sistem kontrolü controls/runtime-preflight.json; mühürlü hazırlık anlık görüntüsü tests/preflight.json.",
  "Daha sonra kullanıcı başlatmak isterse BASLAT.cmd --train: dört sabit eğitim ve ardından değerlendirme.",
  "DURDUR.cmd: STOP isteği; eğitim mevcut adım sonrası checkpoint alır. Devam için STOP kullanıcı tarafından kaldırılmalı.",
  "Kaynak/protokol/veri değişmişse eski kayıttan devam reddedilir. Otomatik yeni deney yok."]
 (BASE/"HAZIRLIK-RAPORU.txt").write_text("\n".join(text)+"\n",encoding="utf8")
 pp=[BASE/"HAZIRLIK-RAPORU.txt",BASE/"controls/ready.json",BASE/"controls/install-receipt.json",*checks]
 if (BASE/"controls/preparation-fixes.json").exists():pp.append(BASE/"controls/preparation-fixes.json")
 save(BASE/"preparation-receipt.json",dict(status="READY",identity=identity(),
      files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in pp},training_started=False))
 state("READY",training_started=False,optimizer_steps_executed=0)
def completed():
 p=BASE/"release-receipt.json"
 if not p.exists():return False
 r=read(p);assert r["status"]=="COMPLETE" and r["identity"]==identity()
 for rel,h in r["files_sha256"].items():assert sha(BASE/rel)==h,rel
 return True
def main(mode):
 if mode=="status":
  print(json.dumps(read(BASE/"STATUS.json"),ensure_ascii=False,indent=2));return 0
 with job_lock():
  signal.signal(signal.SIGINT,stop)
  if completed():log("Already COMPLETE; no repeat.");return 0
  if (BASE/"STOP").exists():raise KeyboardInterrupt()
  if mode in ("prepare","ready"):
   preflight();execute("prepare-data","dataset.py")
   if mode=="prepare":state("DATA_READY",training_started=False);return 0
  if mode in ("check","ready"):
   preflight(gpu=True);verify_data()
   execute("cpu-data-report-checks","check.py")
   execute("startup-regression","startup_tests.py")
   if unchanged_gpu_check_available():log("Unchanged model/data/GPU check sources: reuse forward-only PASS")
   else:execute("gpu-forward-only","check.py",["--gpu"])
   verify_external();seal_ready();log("READY, zero optimizer steps");return 0
  if mode=="start_check":
   training_preflight()
   save(BASE/"controls/startup-check.json",dict(status="PASS",at=now(),identity=identity(),
        training_started=False,optimizer_steps=0,shared_training_preconditions=True))
   log("STARTUP CHECK PASS; no training request or worker created")
   return 0
  assert mode=="train"
  # Only this explicitly selected branch can create a training request.
  training_preflight()
  nonce=uuid.uuid4().hex
  save(BASE/"controls/training-request.json",dict(nonce=nonce,at=now(),identity=identity(),
       requested_via="Explicit --train CLI command",automatic_followup=False))
  os.environ["P131_TRAIN_REQUEST"]=nonce
  state("STARTING",training_started=True)
  for arm in ARMS:execute("train-"+arm,"worker.py",["train",arm],training=True)
  for arm in ARMS:execute("eval-"+arm,"worker.py",["eval",arm],training=True)
  verify_external();execute("report","report.py",training=True)
  assert completed();state("COMPLETE",training_started=True,total_optimizer_steps=384);log("COMPLETE; no followup experiment")
 return 0
if __name__=="__main__":
 parser=argparse.ArgumentParser(description="P131. Default is status; --ready/--check NEVER train.")
 modes=parser.add_mutually_exclusive_group()
 for name in ("status","prepare","check","ready","start_check","train"):modes.add_argument("--"+name.replace("_","-"),action="store_true")
 a=parser.parse_args();mode=next((n for n in ("prepare","check","ready","start_check","train") if getattr(a,n)),"status")
 try:raise SystemExit(main(mode))
 except KeyboardInterrupt:state("PAUSED",training_started=(BASE/"controls/training-request.json").exists());raise SystemExit(130)
 except Exception as exc:
  save(BASE/"failure.json",dict(at=now(),error=repr(exc),traceback=traceback.format_exc()))
  state("ERROR",error=str(exc),training_started=(BASE/"controls/training-request.json").exists())
  traceback.print_exc();raise SystemExit(1)

from common import *
import argparse,traceback,uuid,subprocess,shutil,ctypes
def status():
 s=read(BASE/"STATUS.json");print(json.dumps(s,ensure_ascii=False,indent=2))
 print("P133: T / F / S / SF + N; D CPU kontrolu. Varsayilan komut yalniz durum gosterir.")
 print("Model cikarimi ve egitim otomatik baslamaz. --check: CPU veri/kod kontrolu.")
 return 0
def runtime_preflight():
 before=sha(BASE/"controls/ready.json");verify_ready();v=verify_external()
 assert shutil.disk_usage(BASE).free>=4*1024**3,"Need 4 GiB free disk"
 gpu=subprocess.check_output(["nvidia-smi","--query-gpu=name,driver_version,memory.free","--format=csv,noheader,nounits"],
  text=True,timeout=30,creationflags=subprocess.CREATE_NO_WINDOW).strip()
 assert int(gpu.splitlines()[0].rsplit(",",1)[1])>=5500,"Need 5500 MiB free VRAM for future inference"
 class Mem(ctypes.Structure):
  _fields_=[("length",ctypes.c_ulong),("load",ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in
   ("total_phys","avail_phys","total_page","avail_page","total_virtual","avail_virtual","avail_extended")]
 m=Mem();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
 assert m.avail_page>=3*1024**3,"Need 3 GiB available Windows commit"
 save(BASE/"controls/runtime-preflight.json",dict(at=now(),status="PASS",external=v,gpu=gpu,available_commit=m.avail_page,
  model_loaded=False,checks_file_not_rewritten=True))
 verify_ready();assert sha(BASE/"controls/ready.json")==before
 print("START-CHECK PASS; model yuklenmedi; muhurlu test dosyalari degismedi.",flush=True)
def explicit_infer():
 assert not (BASE/"STOP").exists(),"STOP exists. Inspect the stop request before starting."
 assert not any((BASE/"results").iterdir()),"Existing results/partial run: no overwrite or automatic repeat"
 runtime_preflight();nonce=uuid.uuid4().hex
 p=BASE/"controls/inference-authorization.json";assert not p.exists(),"Stale authorization: inspect before retry"
 a=dict(at=now(),mode="EXPLICIT_INFER",pid=os.getpid(),nonce=nonce,ready_sha256=sha(BASE/"controls/ready.json"))
 save(p,a);os.environ["P133_INFERENCE_NONCE"]=nonce
 try:
  from worker import infer
  infer()
 finally:
  os.environ.pop("P133_INFERENCE_NONCE",None)
  if p.exists() and read(p).get("nonce")==nonce:p.unlink()
def main():
 parser=argparse.ArgumentParser(description="P133: preparation/check only by default. No training command.")
 modes=parser.add_mutually_exclusive_group()
 for flag in ("status","prepare","check","start-check","infer","stop"):modes.add_argument("--"+flag,action="store_true")
 a=parser.parse_args()
 if a.stop:
  (BASE/"STOP").touch();print("STOP kaydi yazildi; aktif cikarim sonraki cagridan once durur.");return 0
 if not any((a.prepare,a.check,a.start_check,a.infer)):return status()
 with job_lock():
  if a.infer:explicit_infer()
  else:
   deny_model_loading()
   if a.prepare:
    if not (BASE/"controls/ready.json").exists():
     from prepare import prepare
     prepare()
     from check import seal
     print(seal())
    else:verify_ready();print("READY_NO_MODEL_INFERENCE")
   elif a.check:
    verify_ready()
    from check import checks
    result=checks();save(BASE/"controls/check-latest.json",result);verify_ready();print(result)
   elif a.start_check:runtime_preflight()
 return 0
if __name__=="__main__":
 try:raise SystemExit(main())
 except (KeyboardInterrupt,InterruptedError):
  print("STOPPED: partial output retained; no automatic restart.",flush=True);raise SystemExit(130)
 except Exception as e:
  traceback.print_exc()
  save(BASE/"controls/last-error.json",dict(at=now(),type=type(e).__name__,message=str(e),training_started=False))
  raise SystemExit(1)

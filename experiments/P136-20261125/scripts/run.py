from common import *
import argparse,traceback,uuid,subprocess,shutil,ctypes

def status():
 print(json.dumps(read(BASE/'STATUS.json'),ensure_ascii=False,indent=2))
 print('P136: SF/P0G0; 1024 kayit; 2048 ana girdi; toplam 2112 cagri. Egitim yok.')
 print('BASLAT.cmd cift tiklama cikarimi baslatir. DURUM/KONTROL model baslatmaz.')
 return 0

def runtime_preflight():
 before=sha(BASE/'controls/ready.json');verify_ready();v=verify_external()
 assert shutil.disk_usage(BASE).free>=4*1024**3,'En az 4 GiB disk alani gerekli'
 gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,driver_version,memory.free','--format=csv,noheader,nounits'],text=True,timeout=30,creationflags=subprocess.CREATE_NO_WINDOW).strip()
 assert int(gpu.splitlines()[0].rsplit(',',1)[1])>=5500,'En az 5500 MiB bos GPU bellegi gerekli'
 class Mem(ctypes.Structure):
  _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(n,ctypes.c_ulonglong) for n in ('total_phys','avail_phys','total_page','avail_page','total_virtual','avail_virtual','avail_extended')]
 m=Mem();m.length=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
 assert m.avail_page>=3*1024**3,'En az 3 GiB kullanilabilir Windows commit gerekli'
 save(BASE/'controls/runtime-preflight.json',dict(at=now(),status='PASS',external=v,gpu=gpu,available_commit=m.avail_page,model_loaded=False,immutable_checks_not_rewritten=True))
 verify_ready();assert sha(BASE/'controls/ready.json')==before
 print('BASLANGIC KONTROLU PASS; model henuz yuklenmedi.',flush=True)

def explicit_infer():
 assert not (BASE/'STOP').exists(),'STOP mevcut; yeniden baslatmadan once inceleme gerekli'
 assert not (BASE/'controls/run-started.json').exists(),'Bu paket daha once baslatilmis; uzerine yazma/otomatik tekrar yok'
 assert not any((BASE/'results').iterdir()),'Eski/kismi sonuc mevcut; uzerine yazilmaz'
 runtime_preflight();nonce=uuid.uuid4().hex;p=BASE/'controls/inference-authorization.json'
 assert not p.exists(),'Onceki yetki kaydi mevcut; inceleme gerekli'
 save(BASE/'controls/run-started.json',dict(at=now(),pid=os.getpid(),expected_calls=2112,optimizer_steps=0))
 save(p,dict(at=now(),mode='EXPLICIT_INFER',pid=os.getpid(),nonce=nonce,ready_sha256=sha(BASE/'controls/ready.json')))
 os.environ['P136_INFERENCE_NONCE']=nonce
 try:
  save(BASE/'STATUS.json',dict(at=now(),phase='MODEL_LOADING',model_predictions=0,optimizer_steps=0))
  print('Mevcut N modeli yukleniyor. 2112 cagrilik tek kosu; egitim yok.',flush=True)
  from worker import infer
  infer();print('TAMAMLANDI - 2112/2112 - Teknik kontroller PASS. Sonuclar: results\\SONUC.txt',flush=True)
 except BaseException as e:
  s=read(BASE/'STATUS.json')
  if s['phase'] not in ('PARTIAL','TECHNICAL_FAILURE'):
   save(BASE/'STATUS.json',dict(at=now(),phase='PARTIAL',model_predictions=s.get('model_predictions',0),optimizer_steps=0))
   save(BASE/'results/partial.json',dict(at=now(),status='PARTIAL',calls=s.get('model_predictions',0),reason=str(e),no_automatic_restart=True))
  raise
 finally:
  os.environ.pop('P136_INFERENCE_NONCE',None)
  if p.exists() and read(p).get('nonce')==nonce:p.unlink()

def main():
 parser=argparse.ArgumentParser(description='P136 user-started inference; no training command.')
 modes=parser.add_mutually_exclusive_group()
 for flag in ('status','prepare','check','start-check','infer','stop'):modes.add_argument('--'+flag,action='store_true')
 a=parser.parse_args()
 if a.stop:(BASE/'STOP').touch();print('STOP kaydi yazildi. Aktif is sonraki model cagrisindan once durur.');return 0
 if not any((a.prepare,a.check,a.start_check,a.infer)):return status()
 with job_lock():
  if a.infer:explicit_infer()
  else:
   deny_model_loading()
   if a.prepare:
    assert not (BASE/'controls/ready.json').exists(),'Paket zaten muhurlu; --check kullan'
    from prepare import prepare
    prepare()
    from check import seal
    print(seal())
   elif a.check:
    verify_ready()
    from check import checks
    r=checks();save(BASE/'controls/check-latest.json',r);verify_ready();print(r)
   elif a.start_check:runtime_preflight()
 return 0

class Tee:
 def __init__(self,console,file):self.console=console;self.file=file
 def write(self,s):self.console.write(s);self.file.write(s);self.file.flush();return len(s)
 def flush(self):self.console.flush();self.file.flush()
 def isatty(self):return False
def entry():
 try:return main()
 except (KeyboardInterrupt,InterruptedError):
  print('DURDURULDU: kismi sonuc korundu; otomatik tekrar yok.',flush=True);return 130
 except Exception as e:
  traceback.print_exc();save(BASE/'controls/last-error.json',dict(at=now(),type=type(e).__name__,message=str(e),training_started=False))
  print('HATA: Yukaridaki aciklamayi veya logs\\console.log dosyasini ilet.',flush=True);return 1
if __name__=='__main__':
 with (BASE/'logs/console.log').open('a',encoding='utf-8') as f:
  original_out,original_err=sys.stdout,sys.stderr
  sys.stdout=Tee(original_out,f);sys.stderr=Tee(original_err,f)
  try:exit_code=entry()
  finally:
   sys.stdout.flush();sys.stderr.flush()
   sys.stdout,sys.stderr=original_out,original_err
 raise SystemExit(exit_code)
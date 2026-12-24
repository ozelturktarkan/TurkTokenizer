"""Kullanıcının çalıştırdığı P569 karşılaştırması. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,A1,FLAGS,now,verify

class Tee:
    def __init__(self,display,log):
        self.display=display
        self.log=log

    def write(self,text):
        self.log.write(text)
        self.display.write(text)
        return len(text)

    def flush(self):
        self.log.flush()
        self.display.flush()

def directory(tag):
    latest=HERE/"LATEST_RUN.txt"
    expected=dict(phase="P569",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P569 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def execute(out,tag,tick):
    tick("P21 kilidi, P185, P563–P568 kayıtlarının bütünlüğü")
    pkg,cfg=verify(tag)
    from stable_p21 import verify_lock
    lock=verify_lock()
    require(lock["a1_contract_id"]==A1 and lock["vocabulary_size"]==345127,"P21 kilidi")
    from .denetim import audit,hashes
    from .izler import source,scan
    receipt=out/"receipt.json"
    if receipt.exists():
        rec=read(receipt)
        require(rec["models"]==cfg["models"] and rec["preparation"]==tag and hashes(out)==rec["outputs"],
                "P569 sonuç kaydı")
        tick("Tamamlanmış sonuç denetleniyor. Karar üretimi yok")
        audit(out,tag,cfg,pkg["checks"])
    else:
        from .kontrol import tests
        from .olcum import evaluate
        from .rapor import report
        tick("Öbek sınırı, niteleme, sıklık ve iki okumanın ayrımı")
        checks=tests(cfg)
        require(len(checks)==pkg["checks"],"Denetim sayısı")
        save(out/"kontroller.json",dict(checks=checks))
        tick(f"{len(checks)} sınama geçti. P568 çıktısı ve sabit P21 adayları okunuyor")
        data=source()
        scan(out,tag,data,tick)
        tick("Öbek izleri kapandı. Kaynak ve dilbilgisi karşılaştırması · 5 + 10 konum")
        result=dict(phase="P569",preparation=tag,source_run=cfg["source_run"],a1_contract_id=A1,
                    models=cfg["models"],evaluation=evaluate(out,tag,cfg,data,tick),**FLAGS)
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(result))
        tick("28.450 kararın, 22.021 doğrunun, 27 engellemenin ve panel kimliklerinin denetimi")
        verify(tag)
        audit(out,tag,cfg,pkg["checks"])
        save(receipt,dict(phase="P569",preparation=tag,a1_contract_id=A1,models=cfg["models"],
             source_run=cfg["source_run"],checks=len(checks),outputs=hashes(out),finished_utc=now(),**FLAGS))
    body=(out/"SONUC.md").read_text("utf8")
    for f in (*FILES,"receipt.json","run.log"):
        body=body.replace(f"]({f})",f"](runs/{out.name}/{f})")
    atomic(HERE/"SONUC.md",body)
    atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
    tick("Tamamlandı · SONUC.md · üretim seçimi değişmedi","COMPLETE")
    print(body.split("##")[0],flush=True)

def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,"reconfigure"):
            stream.reconfigure(errors="replace")
    with (HERE/"runner.lock").open("a+b") as guard:
        guard.seek(0)
        try:
            msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P569 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P569 ·",message,flush=True)
                status=dict(phase="P569",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P569 · durum dosyası yazılamadı · {exc}",flush=True)
            try:
                execute(out,tag,tick)
                return 0
            except KeyboardInterrupt:
                tick("Kullanıcı durdurdu. Tamamlanan bölümler korundu.","INTERRUPTED")
                return 130
            except Exception as exc:
                traceback.print_exc()
                tick(str(exc),"FAILED")
                return 1

if __name__=="__main__":
    sys.exit(launch())

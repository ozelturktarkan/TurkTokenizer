"""Kullanıcının çalıştırdığı P601 karşılaştırması. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,RUN,C,FLAGS,now,verify,reference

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
    expected=dict(phase="P601",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P601 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def execute(out,tag,tick):
    tick("P21 kilidi, P571 bileşenleri ve canlı kural dosyaları")
    cfg = verify(tag)
    from stable_p21 import verify_lock
    require(verify_lock()["a1_contract_id"]==cfg["a1_contract_id"],"P21 sözleşmesi")
    from .izler import source,scan,closed
    data = source()
    target = out/"receipt.json"
    identity = dict(phase="P601",preparation=tag,source_run=RUN.name,comparison_run=C.name,
                    base=cfg["base"],models=cfg["models"],selector=cfg["selector"],gate=cfg["gate"],
                    a1_contract_id=cfg["a1_contract_id"],**FLAGS)
    def hashes():
        return {name:digest(out/name) for name in FILES}
    if target.is_file():
        rec = read(target)
        require(all(rec.get(k)==v for k,v in identity.items()) and rec["outputs"]==hashes(),
                "Kayıtlı P601 makbuzu")
        closed(out,tag,data)
        reference(cfg)
        result = read(out/"sonuclar.json")
        require(result["passed"]==rec["passed"],"P601 denetim hükmü")
        tick("Tamamlanan kayıtlar ve 51 parti doğrulandı")
    else:
        from .kontrol import tests
        checks = tests()
        tick(f"{len(checks)} sözleşme kontrolü geçti. Ham metin aşaması")
        scan(out,tag,data,tick,cfg)
        closed(out,tag,data)
        live_checks = read(out/"kontroller.json")
        require(live_checks["preparation"]==tag and len(live_checks["checks"])==25,"Canlı motor kontrolleri")
        tick("Canlı izler kapandı. P600 adresleri, P597 geniş seçimleri ve kaynaklar karşılaştırılıyor")
        from .olcum import evaluate
        from .rapor import report
        result = dict(**identity,run=out.name,checks=checks,live_checks=live_checks["checks"],
                      **evaluate(out,tag,data,cfg,tick))
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(result))
        tick("Sonuçlar, paket kimlikleri ve çıktı makbuzu")
        verify(tag)
        save(target,dict(**identity,outputs=hashes(),passed=result["passed"],finished_utc=now()))
    body = (out/"SONUC.md").read_text("utf8")
    atomic(HERE/"SONUC.md",body.replace("](","](runs/"+out.name+"/"))
    atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
    message = "Canlı karşılaştırma geçti." if result["passed"] else "Koşu tamamlandı. SONUC.md içindeki farkları inceleyin."
    tick(message,"COMPLETE")
    print(body,flush=True)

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
            print("P601 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P601 ·",message,flush=True)
                status=dict(phase="P601",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P601 · durum dosyası yazılamadı · {exc}",flush=True)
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

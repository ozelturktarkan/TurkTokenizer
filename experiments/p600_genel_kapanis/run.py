"""Kullanıcının çalıştırdığı P600 karşılaştırması. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,RUN,C,POOL,CHECK,FLAGS,now,verify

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
    expected=dict(phase="P600",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P600 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def execute(out,tag,tick):
    tick("P571 motor kayıtları, P578 havuzu, P597 geniş, P599 kontrolü ve P21 kilidi")
    cfg = verify(tag)
    from stable_p21 import verify_lock
    require(verify_lock()["a1_contract_id"]==cfg["a1_contract_id"],"P21 sözleşmesi")
    target = out/"receipt.json"
    identity = dict(phase="P600",preparation=tag,source_run=RUN.name,comparison_run=C.name,
                    pool_run=POOL.name,check_run=CHECK.name,base="genis",**FLAGS)
    def hashes():
        return {k:digest(out/k) for k in FILES}
    if target.exists():
        receipt = read(target)
        require(all(receipt.get(k)==v for k,v in identity.items()) and receipt["outputs"]==hashes(),
                "Kayıtlı P600 makbuzu")
        result = read(out/"sonuclar.json")
        tick("Tamamlanan sonuçların kimlikleri doğrulandı")
    else:
        from .kontrol import tests,audit
        from .izler import scan
        from .olcum import measure
        from .rapor import report
        from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
        checks = tests()
        tick(f"{len(checks)} yapay kontrol geçti. P571 ve P597 geniş kayıtları karşılaştırılıyor")
        data = raw_inputs()
        counts = scan(out,tag,data,tick)
        tick("İzler kapandı. DEV ve P225 kaynaklarıyla kabul, BPE ve dizi denetimi")
        decisions,unaligned = measure(out,tag,data,counts,tick)
        tick("388 eski yanlış, 238 beklenen kazanım, 150 uyuşmazlık ve koruma listeleri")
        audit_result = audit(out,decisions,unaligned,counts)
        result = dict(**identity,run=out.name,checks=checks,models=cfg["models"],a1_contract_id=cfg["a1_contract_id"],
                      receipts=cfg["receipts"],positions=len(decisions),development_only=True,**audit_result)
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(result))
        tick("Kaynak makbuzları ve çıktı özetleri doğrulanıyor")
        verify(tag)
        save(target,dict(**identity,outputs=hashes(),passed=result["passed"],finished_utc=now()))
    body = (out/"SONUC.md").read_text("utf8")
    # Koşu içindeki bağlantılar deney klasöründen de açılsın.
    atomic(HERE/"SONUC.md",body.replace("](","](runs/"+out.name+"/"))
    atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
    message = "Kapanış denetimi geçti." if result["passed"] else "Denetim tamamlandı. SONUC.md içindeki farkları inceleyin."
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
            print("P600 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P600 ·",message,flush=True)
                status=dict(phase="P600",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P600 · durum dosyası yazılamadı · {exc}",flush=True)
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

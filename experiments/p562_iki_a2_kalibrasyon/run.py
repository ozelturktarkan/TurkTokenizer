"""Kullanıcı başlatıcısı. Yalnız onaylanmış P562 A2-A ve A2-B."""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import sys
import msvcrt
import traceback
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require,progress,atomic
from .hazirla import HERE,ROOT,ARMS,FILES,FLAGS,authorize


class Tee:
    def __init__(self,stream,log):
        self.stream,self.log=stream,log

    def write(self,text):
        self.log.write(text)
        self.stream.write(text)
        return len(text)

    def flush(self):
        self.log.flush()
        self.stream.flush()


def now():
    return datetime.now(timezone.utc)


def directory(tag,approval):
    latest=HERE/"LATEST_RUN.txt"
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==dict(phase="P562",preparation=tag,
                approval=approval),"Kayıtlı koşu kimliği")
        return out
    out=HERE/"runs"/now().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",dict(phase="P562",preparation=tag,approval=approval))
    atomic(latest,out.name+"\n")
    return out


def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    with (HERE/"runner.lock").open("a+b") as guard:
        guard.seek(0)
        try:
            msvcrt.locking(guard.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P562 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        authorize(tag)
        approval=digest(HERE/"onay.json")
        out=directory(tag,approval)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING",**details):
                print("P562 ·",message,flush=True)
                progress(out,HERE,dict(phase="P562",state=state,message=message,
                         run="runs/"+out.name,preparation=tag,updated_utc=now().isoformat(),
                         experiment_started=True,calibration_authorized=True,
                         fitted_arms=[a for a in ARMS if (out/a/"uyarlama.json").exists()],
                         fixed_arms=[a for a in ARMS if (out/a/"model.json").exists()],
                         **details,**FLAGS))
            try:
                from .kosu import execute
                execute(out,tag,approval,tick)
                body=(out/"SONUC.md").read_text("utf8")
                for f in (*FILES,"receipt.json","run.log"):
                    body=body.replace(f"]({f})",f"](runs/{out.name}/{f})")
                atomic(HERE/"SONUC.md",body)
                atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
                tick("Tamamlandı · SONUC.md · otomatik model seçimi yok","COMPLETE",
                     calibration_applied=True,threshold_search=True)
                print(body.split("##")[0],flush=True)
                return 0
            except KeyboardInterrupt:
                tick("Kullanıcı durdurdu. Başlatıcı tamamlanan kolu korur.","INTERRUPTED")
                return 130
            except Exception as exc:
                traceback.print_exc()
                tick(str(exc),"FAILED")
                return 1


if __name__=="__main__":
    sys.exit(launch())

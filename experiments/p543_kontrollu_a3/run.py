"""P543 · Yalnız kullanıcı incelemesinin ardından aynı pakete bağlı onayla."""
import os
import sys
import msvcrt
import traceback
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
from .hazirla import HERE,ROOT,RUN,A1,OUTPUTS
from .dosya import atomic,digest,read,require,save,progress

def stamp():
    return datetime.now(timezone.utc)


def authorized(obj,tag):
    return (isinstance(obj,dict) and obj.get("phase")=="P543" and obj.get("preparation")==tag
            and obj.get("approved") is True and obj.get("scope")=="A3_INNER_AB_ONLY")


def require_approval(tag):
    f=HERE/"onay.json"
    require(f.is_file() and authorized(read(f),tag) and tag==digest(HERE/"preparation.json"),
            "Bu hazırlık için kullanıcı kararı bekleniyor. Eğitim başlatılmadı.")


class Tee:
    def __init__(self,screen,log):
        self.screen=screen
        self.log=log
    def write(self,s):
        self.log.write(s)
        self.screen.write(s)
        return len(s)
    def flush(self):
        self.log.flush()
        self.screen.flush()


def verify(pkg):
    require(pkg["phase"]=="P543" and pkg["a1_contract_id"]==A1 and pkg["previous"]==RUN.name,"Paket kimliği")
    for data in (pkg["sources"],pkg["package"]):
        for name,expected in data.items():
            path=(ROOT/name).resolve()
            require(path.is_relative_to(ROOT) and digest(path)==expected,name)


def open_run(tag):
    latest=HERE/"LATEST_RUN.txt"
    if latest.exists():
        out=(HERE/"runs"/latest.read_text(encoding="utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")["preparation"]==tag,"Koşu yolu")
    else:
        out=HERE/"runs"/stamp().strftime("%Y%m%dT%H%M%S%fZ")
        out.mkdir(parents=True)
        save(out/"run.json",dict(preparation=tag,approval=digest(HERE/"onay.json")))
        atomic(latest,out.name+"\n")
    return out


def launch():
    tag=digest(HERE/"preparation.json")
    if not (HERE/"onay.json").is_file():
        print("P543 inceleme bekliyor. Eğitim başlatılmadı.")
        return 0
    require_approval(tag)
    for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
        os.environ[name]="1"
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    with (HERE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P543 zaten çalışıyor.")
            return 2
        out=open_run(tag)
        print("Günlük",out/"run.log")
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(msg,state="RUNNING"):
                print("P543 ·",msg,flush=True)
                progress(out,HERE,dict(phase="P543",state=state,experiment_started=True,
                    training_authorized=True,message=msg,run="runs/"+out.name,
                    preparation=tag,updated_utc=stamp().isoformat()))
            try:
                pkg=read(HERE/"preparation.json")
                tick("P21, P542 ve onay kaydı doğrulanıyor")
                verify(pkg)
                require_approval(tag)
                from stable_p21 import verify_lock
                require(verify_lock()["a1_contract_id"]==A1,"P21 kilidi")
                receipt=out/"receipt.json"
                if not receipt.exists():
                    from .kontrol import tests
                    from .egitim import models
                    from .olcum import evaluate
                    from .rapor import report
                    tests_done=tests()
                    require(len(tests_done)==pkg["inventory"]["checks"],"Sınama sayısı")
                    save(out/"kontroller.json",dict(checks=tests_done))
                    tick(f"{len(tests_done)} sınama geçti. İç A3 karşılaştırması")
                    models(out,tag,tick)
                    tick("İki kol tamamlandı. İç değerlendirme ve 100 kontrol")
                    result=evaluate(out,tag,tests_done,tick)
                    save(out/"result.json",result)
                    atomic(out/"SONUC.md",report(result))
                    verify(pkg)
                    require_approval(tag)
                    save(receipt,dict(phase="P543",source_run=RUN.name,preparation=tag,a1_contract_id=A1,
                        checks=len(tests_done),approval=digest(HERE/"onay.json"),
                        training_applied=True,calibration_applied=False,applied=False,labels_changed=False,
                        sealed_test_used=False,production_changed=False,gate_changed=False,
                        split_counts=result["totals"],finished_utc=stamp().isoformat(),
                        outputs={k:digest(out/k) for k in OUTPUTS}))
                from .kosu_denetimi import audit
                audit(out)
                body=(out/"SONUC.md").read_text(encoding="utf8")
                for f in (*OUTPUTS,"receipt.json"):
                    body=body.replace(f"]({f})",f"](runs/{out.name}/{f})")
                atomic(HERE/"SONUC.md",body)
                atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
                tick("Tamamlandı · SONUC.md","COMPLETE")
                print(body.split("##")[0])
                return 0
            except Exception as e:
                traceback.print_exc()
                tick(str(e),"FAILED")
                return 1

if __name__=="__main__":
    sys.exit(launch())

"""P545 · Kayıtlı P21 ve P185 ile yerel kabul incelemesi."""
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require,progress,atomic
from experiments.p543_kontrollu_a3.run import Tee
from .hazirla import HERE,ROOT,OLD,OUTPUTS,A1,cases,design,manifest


def now():
    return datetime.now(timezone.utc)


def verify(pkg):
    require(pkg["phase"]=="P545" and pkg["a1_contract_id"]==A1 and pkg["source_run"]==OLD.name,
            "P545 kimliği")
    for group in ("sources","package"):
        for name,want in pkg[group].items():
            f=(ROOT/name).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==want,name)


def directory(tag):
    pointer=HERE/"LATEST_RUN.txt"
    if pointer.exists():
        out=(HERE/"runs"/pointer.read_text(encoding="utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")["preparation"]==tag,"Koşu klasörü")
        return out
    out=HERE/"runs"/now().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",dict(phase="P545",preparation=tag,previous=OLD.name))
    atomic(pointer,out.name+"\n")
    return out


def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    with (HERE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P545 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log")
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P545 ·",message,flush=True)
                progress(out,HERE,dict(phase="P545",state=state,message=message,run="runs/"+out.name,
                    preparation=tag,updated_utc=now().isoformat(),experiment_started=True,training_applied=False))
            try:
                tick("P21 kilidi, P185 kimlikleri, P225, P250 ve P544 makbuzları")
                pkg=read(HERE/"preparation.json")
                verify(pkg)
                from stable_p21 import verify_lock
                require(verify_lock()["a1_contract_id"]==A1,"P21 kilidi")
                from .incele import audit,summarize
                if not (out/"receipt.json").exists():
                    from .kontrol import checks
                    from .tarama import scan
                    from .rapor import report
                    raw,refs=cases()
                    require(manifest(raw)==read(HERE/"konumlar.json") and design(raw,refs)==read(HERE/"plan.json"),
                            "Konumlar ve plan")
                    passed=checks(raw,refs)
                    require(len(passed)==pkg["checks"],"Kontrol sayısı")
                    save(out/"kontroller.json",dict(checks=passed))
                    tick(f"{len(passed)} sınama geçti. 332 DEV ve 90 web cümlesi")
                    for arm in ("p21","p185"):
                        tick(arm.upper()+" · ham metin ve özgün konumlar")
                        scan(arm,out,raw,tick,tag)
                    tick("İzler kapandı. Referanslar, aday sıraları, fiziksel yollar ve 484 koruma")
                    result=summarize(out,raw,refs)
                    save(out/"sonuclar.json",result)
                    atomic(out/"SONUC.md",report(result))
                    require(digest(HERE/"preparation.json")==tag,"Hazırlık değişti")
                    verify(pkg)
                    save(out/"receipt.json",dict(phase="P545",source_run=OLD.name,preparation=tag,
                        components=result["components"],checks=len(passed),finished_utc=now().isoformat(),
                        training_applied=False,calibration_applied=False,labels_changed=False,threshold_search=False,
                        production_changed=False,applied=False,sealed_test_used=False,independent_result=False,
                        outputs={f:digest(out/f) for f in OUTPUTS}))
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

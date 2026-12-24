"""P544 · Kullanıcı başlatır. Yalnız yerel, eğitimsiz karşılaştırma."""
import msvcrt
import sys
import traceback
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
from experiments.p543_kontrollu_a3.dosya import digest,read,save,atomic,progress,require
from experiments.p543_kontrollu_a3.run import Tee
from .hazirla import HERE,ROOT,SOURCE,A1,OUTPUTS,rel


def now():
    return datetime.now(timezone.utc)


def verify(pkg):
    require(pkg["phase"]=="P544" and pkg["a1_contract_id"]==A1 and pkg["source_run"]==SOURCE.name,
            "P544 girişleri")
    for section in ("package","sources","history"):
        for path,want in pkg[section].items():
            f=(ROOT/path).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==want,path)


def directory(tag):
    f=HERE/"LATEST_RUN.txt"
    if f.exists():
        out=(HERE/"runs"/f.read_text(encoding="utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")["preparation"]==tag,"P544 koşu kaydı")
        return out
    out=HERE/"runs"/now().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",dict(phase="P544",preparation=tag,source_run=SOURCE.name))
    atomic(f,out.name+"\n")
    return out


def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    with (HERE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P544 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log")
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P544 ·",message,flush=True)
                progress(out,HERE,dict(phase="P544",state=state,message=message,run="runs/"+out.name,
                    updated_utc=now().isoformat(),preparation=tag,training_applied=False,experiment_started=True))
            try:
                tick("P21 kilidi ve P543 koşu kayıtları")
                pkg=read(HERE/"preparation.json")
                verify(pkg)
                from stable_p21 import verify_lock
                require(verify_lock()["a1_contract_id"]==A1,"P21 kilidi")
                from .ozet import audit,summarize
                if not (out/"receipt.json").is_file():
                    from .kontrol import checks
                    from .katki import scan
                    from .rapor import render
                    tests=checks()
                    require(len(tests)==pkg["checks"],"Sınama sayısı")
                    save(out/"kontroller.json",dict(checks=tests))
                    tick(f"{len(tests)} sınama geçti. Kayıtlı A ve B ağırlıkları · eğitim yok")
                    if (out/"tarama.json").is_file():
                        checkpoint=read(out/"tarama.json")
                        require(checkpoint["preparation"]==tag and
                                checkpoint["sha256"]==digest(out/"izler.jsonl.gz"),"Tarama makbuzu")
                        tick("Doğrulanan tarama yeniden kullanılıyor")
                    else:
                        scan(out,tick)
                    tick("21 değişim, 307 işaretli konum, 100 kontrol ve 20.672 sütun")
                    result=summarize(out)
                    save(out/"result.json",result)
                    atomic(out/"SONUC.md",render(out,result))
                    require(tag==digest(HERE/"preparation.json"),"Hazırlık değişti")
                    verify(pkg)
                    save(out/"receipt.json",dict(phase="P544",preparation=tag,source_run=SOURCE.name,
                        a1_contract_id=A1,checks=len(tests),finished_utc=now().isoformat(),
                        training_applied=False,calibration_applied=False,applied=False,sealed_test_used=False,
                        production_changed=False,outputs={f:digest(out/f) for f in OUTPUTS}))
                audit(out)
                body=(out/"SONUC.md").read_text(encoding="utf8")
                for f in (*OUTPUTS,"receipt.json"):
                    body=body.replace(f"]({f})",f"](runs/{out.name}/{f})")
                atomic(HERE/"SONUC.md",body)
                atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
                tick("Tamamlandı · SONUC.md","COMPLETE")
                print(body.split("| Grup |")[0])
                return 0
            except Exception as exc:
                traceback.print_exc()
                tick(str(exc),"FAILED")
                return 1

if __name__=="__main__":
    sys.exit(launch())

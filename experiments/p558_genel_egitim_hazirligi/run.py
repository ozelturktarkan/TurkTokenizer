"""P558 · Genel veri hazırlığı. Bu başlatıcı eğitim içermez."""
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require,progress,atomic
from experiments.p543_kontrollu_a3.run import Tee
from .hazirla import HERE,ROOT,RUN,OUTPUTS,A1,FLAGS


def now():
    return datetime.now(timezone.utc)


def verify(pkg):
    require(pkg["phase"]=="P558" and pkg["a1_contract_id"]==A1 and pkg["source_run"]==RUN.name,
            "P558 kimliği")
    for group in ("sources","package"):
        for name,want in pkg[group].items():
            f=(ROOT/name).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==want,name)


def directory(tag):
    pointer=HERE/"LATEST_RUN.txt"
    if pointer.exists():
        out=(HERE/"runs"/pointer.read_text(encoding="utf8").strip()).resolve()
        require(out.parent==HERE/"runs","Koşu klasörü")
        old=read(out/"run.json")["preparation"]
        if old==tag:
            return out
        resume=read(HERE/"preparation.json")["recovery"]
        require(out.name==resume["run"] and old==resume["preparation"],"Önceki hazırlık")
    out=HERE/"runs"/now().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",dict(phase="P558",preparation=tag,previous=RUN.name))
    atomic(pointer,out.name+"\n")
    return out


def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    with (HERE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P558 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log")
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P558 ·",message,flush=True)
                progress(out,HERE,dict(phase="P558",state=state,message=message,run="runs/"+out.name,
                    preparation=tag,updated_utc=now().isoformat(),experiment_started=True,**FLAGS))
            try:
                tick("P21 kilidi, P185, P543 ve P557 kayıtları")
                pkg=read(HERE/"preparation.json")
                verify(pkg)
                from stable_p21 import verify_lock
                lock=verify_lock()
                require(lock["a1_contract_id"]==A1,"P21 kilidi")
                from .rapor import audit,check_files,report
                if not (out/"receipt.json").exists():
                    from .devam import resume
                    tick("Dokuz dosyadan raporu tamamlama · TRAIN taraması tekrarlanmıyor")
                    result=resume(out,tag,pkg["recovery"])
                    save(out/"sonuclar.json",result)
                    atomic(out/"SONUC.md",report(result).replace("## A1", "İlk koşunun dokuz dosyasından devam edildi. TRAIN yeniden taranmadı.\n\n## A1",1))
                    tick("A3 matris dizini ve A2 ön havuzu dosyadan doğrulanıyor")
                    check_files(out,tag)
                    require(digest(HERE/"preparation.json")==tag,"Hazırlık değişti")
                    verify(pkg)
                    save(out/"receipt.json",dict(phase="P558",source_run=RUN.name,preparation=tag,
                        components=result["components"],recovery=result["recovery"],finished_utc=now().isoformat(),
                        outputs={f:digest(out/f)for f in OUTPUTS},**FLAGS))
                tick("Kapsam ve makbuz denetimi")
                audit(out,tag)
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

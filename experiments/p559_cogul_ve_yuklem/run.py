"""P559 · P558 raporu ve beş açık hedef."""
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require,progress,atomic
from experiments.p543_kontrollu_a3.run import Tee
from .hazirla import HERE,ROOT,RUN,OUTPUTS,A1,FLAGS,PREV,TAG


def finish558(tick):
    from experiments.p558_genel_egitim_hazirligi.run import launch as resume
    from experiments.p558_genel_egitim_hazirligi.rapor import audit
    require(digest(PREV/"preparation.json")==TAG,"P558 sürümü")
    if read(PREV/"status.json")["state"]!="COMPLETE":
        tick("P558 · Kayıtlı dizinlerin denetimi ve eksik rapor")
        require(resume()==0,"P558 raporu tamamlanamadı. P558 günlüğüne bakın.")
    status=read(PREV/"status.json")
    src=(PREV/status["run"]).resolve()
    require(src.parent==PREV/"runs" and status["state"]=="COMPLETE" and status["preparation"]==TAG
            and (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==src.name,
            "P558 son koşusu")
    audit(src,TAG)
    return src


def now():
    return datetime.now(timezone.utc)


def verify(pkg):
    require(pkg["phase"]=="P559" and pkg["a1_contract_id"]==A1 and pkg["source_run"]==RUN.name,
            "P559 kimliği")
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
    save(out/"run.json",dict(phase="P559",preparation=tag,previous=RUN.name))
    atomic(pointer,out.name+"\n")
    return out


def launch():
    sys.path[:0]=[str(ROOT/".deps-s06"),str(ROOT/".deps-s05six")]
    with (HERE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P559 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log")
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P559 ·",message,flush=True)
                progress(out,HERE,dict(phase="P559",state=state,message=message,run="runs/"+out.name,
                    preparation=tag,updated_utc=now().isoformat(),experiment_started=True,**dict(FLAGS,rescored=(out/'oneri_makbuzu.json').is_file())))
            try:
                tick("P21 kilidi ve P557–P558 kayıtları")
                pkg=read(HERE/"preparation.json")
                verify(pkg)
                from stable_p21 import verify_lock
                lock=verify_lock()
                require(lock["a1_contract_id"]==A1,"P21 kilidi")
                source=finish558(tick)
                from .olcum import audit,summarize
                if not (out/"receipt.json").exists():
                    from .kontrol import tests
                    from .tarama import trace
                    from .rapor import report
                    tick("Çoğul, dağıtım, eşgüdüm ve yüklem karşıtlıkları")
                    passed=tests()
                    require(len(passed)==len(set(passed))==pkg["checks"],"Sınama sayısı")
                    save(out/"kontroller.json",dict(checks=passed))
                    tick(f"{len(passed)} sınama geçti. 109 önceden kaydedilmiş bağlam")
                    if not (out/"oneri_makbuzu.json").is_file():
                        trace(out,tag)
                    tick("Öneriler kapandı. 42 hedef, 67 karşılaştırma, 22/17/142/489 koruma")
                    result=summarize(out,tag,source)
                    save(out/"sonuclar.json",result)
                    atomic(out/"SONUC.md",report(out,result))
                    require(digest(HERE/"preparation.json")==tag,"Hazırlık değişti")
                    verify(pkg)
                    save(out/"receipt.json",dict(phase="P559",source_run=RUN.name,preparation=tag,
                        receipt558=result["receipt558"],components=result["components"],checks=len(passed),finished_utc=now().isoformat(),
                        outputs={f:digest(out/f)for f in OUTPUTS},**FLAGS))
                tick("Kayıtların ve bütün karşılaştırma tablolarının son denetimi")
                audit(out,tag,source)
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

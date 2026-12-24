"""Kullanıcı başlatıcısı. Yalnız onaylanmış P561 A3-A ve A3-B."""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
from time import perf_counter
import sys
import msvcrt
import shutil
import traceback
from experiments.p543_kontrollu_a3.dosya import read,save,digest,require,progress,atomic
from .hazirla import HERE,ROOT,TAG,ARMS,A1,SCOPE,OUTPUTS,FLAGS,PLAN,training_config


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


def authorize(tag):
    approval=read(HERE/"onay.json")
    require(approval["phase"]=="P561" and approval["scope"]==SCOPE and approval["approved"] is True and
            approval["arms"]==list(ARMS) and approval["preparation"]==tag==digest(HERE/"preparation.json")
            and approval["runner"]=="user" and approval["calibration_authorized"] is False and
            approval["production_authorized"] is False,"P561 hazırlığına bağlı iki A3 onayı gerekli")


def verify(pkg,tag):
    authorize(tag)
    require(pkg["phase"]=="P561" and pkg["scope"]==SCOPE and pkg["a1_contract_id"]==A1
            and pkg["source_preparation"]==TAG==digest(PLAN/"preparation.json"),"P560 ve P561 kimliği")
    for group in ("sources","package"):
        for name,sha in pkg[group].items():
            f=(ROOT/name).resolve()
            require(f.is_relative_to(ROOT) and digest(f)==sha,name)
    cfg=read(HERE/"plan.json")
    proposal=read(PLAN/"plan.json")
    require(cfg["a3"]==training_config(proposal["a3"]) and cfg["stop"]==proposal["stop"] and
            not cfg["gate_training"] and not cfg["calibration_authorized"],"Onay kapsamı")


def directory(tag,approval):
    latest=HERE/"LATEST_RUN.txt"
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==dict(phase="P561",preparation=tag,
                approval=approval),"Kayıtlı koşu kimliği")
        return out
    out=HERE/"runs"/now().strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",dict(phase="P561",preparation=tag,approval=approval))
    atomic(latest,out.name+"\n")
    return out


def execute(out,tag,approval,tick):
    start=perf_counter()
    tick("P21 kilidi, P558 ve P560 ayrımları, iki A3 onayı")
    pkg=read(HERE/"preparation.json")
    verify(pkg,tag)
    from stable_p21 import verify_lock
    lock=verify_lock()
    require(lock["a1_contract_id"]==A1,"P21 sözleşmesi")
    from .olcum import evaluate,audit
    if not (out/"receipt.json").exists():
        from .kontrol import tests
        from .veri import prepare
        from .egitim import train
        from .rapor import report
        tick("Dört bağlam ailesi, kayıp ve 9/3 sınamaları")
        passed=tests()
        require(len(passed)==pkg["checks"],"Sınama sayısı")
        save(out/"kontroller.json",dict(checks=passed))
        tick(f"{len(passed)} sınama geçti. Ortak aday ve matris dizinleri hazırlanıyor")
        blocks,coverage,directory_data,lab,seen,probes=prepare(tick)
        save(out/"kapsam.json",coverage)
        tick(f"Ortak hazırlık {perf_counter()-start:.1f} sn · seyrek matrisler "
             f"{coverage['matrix_bytes']/2**20:.1f} MiB · boş disk {shutil.disk_usage(HERE).free/2**30:.1f} GiB · "
             f"{coverage['checked_native_rows']} P21 satırında özellik sırası doğrulandı")
        for name in ("a3_fit","a3_stop","helper"):
            c=coverage[name]
            tick(f"{name} · {c['examples']} örnek · {c['rows']} satır · {c['active_columns']}/52 sütun")
        require(coverage["a3_fit"]["nnz"]>0,"B kolunun dört ailesi de etkisiz. Eğitim başlatılmadı.")
        partition=digest(out/"kapsam.json")
        arms={}
        for arm in ARMS:
            verify(pkg,tag)
            arms[arm]=train(out,arm,blocks,partition,tag,tick,authorize)
        del blocks
        tick("İki en iyi kayıt doğrulandı. 3.347 ana, 7.053 toplam ve üç ayrı çoğul örneği")
        evaluation=evaluate(out,tag,directory_data,lab,seen,probes,tick,lock)
        result=dict(phase="P561",preparation=tag,approval=approval,arms=arms,
                 counters={k:read(out/k/"last.json") for k in ARMS},a1_contract_id=A1,
                 evaluation=evaluation,seconds_this_session=round(perf_counter()-start,3),
                 training_applied=True,**FLAGS)
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(out,result))
        verify(pkg,tag)
        require(digest(HERE/"onay.json")==approval,"Onay kaydı değişti")
        save(out/"receipt.json",dict(phase="P561",preparation=tag,approval=approval,
             a1_contract_id=A1,models={k:arms[k]["model_id"] for k in ARMS},checks=len(passed),
             outputs={n:digest(out/n) for n in OUTPUTS},finished_utc=now().isoformat(),
             training_applied=True,**FLAGS))
    tick("Model, çıktı ve eşleşme makbuzları denetleniyor")
    audit(out,tag)
    body=(out/"SONUC.md").read_text("utf8")
    for name in (*OUTPUTS,"receipt.json","run.log"):
        body=body.replace(f"]({name})",f"](runs/{out.name}/{name})")
    atomic(HERE/"SONUC.md",body)
    atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
    tick("Tamamlandı · SONUC.md · A2 bekliyor","COMPLETE")
    print(body.split("##")[0],flush=True)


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
            print("P561 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        authorize(tag)
        approval=digest(HERE/"onay.json")
        out=directory(tag,approval)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING",**details):
                print("P561 ·",message,flush=True)
                progress(out,HERE,dict(phase="P561",state=state,message=message,
                         run="runs/"+out.name,preparation=tag,updated_utc=now().isoformat(),
                         experiment_started=True,training_authorized=True,
                         verified_arms=[a for a in ARMS if (out/a/"manifest.json").exists()],
                         **details,**FLAGS))
            try:
                execute(out,tag,approval,tick)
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

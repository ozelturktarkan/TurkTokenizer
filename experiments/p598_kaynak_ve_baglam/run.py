"""Kullanıcının çalıştırdığı P598 karşılaştırması. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,RUN,FLAGS,now,verify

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
    expected=dict(phase="P598",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P598 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def execute(out,tag,tick):
    tick("P597 geniş kolu, üç inceleme grubu, P578 adayları ve P21 kilidi")
    cfg=verify(tag)
    from stable_p21 import verify_lock
    require(verify_lock()["a1_contract_id"]==cfg["a1_contract_id"],"P21 sözleşmesi")
    target=out/"receipt.json"
    def hashes():
        return {k:digest(out/k) for k in FILES}
    if target.exists():
        receipt=read(target)
        require(receipt["phase"]=="P598" and receipt["preparation"]==tag and receipt["source_run"]==RUN.name
                and receipt["outputs"]==hashes(),"Önceki sonuçlar")
        tick("Kapalı sonuçlar doğrulandı")
    else:
        from .kontrol import tests
        from .izler import scan
        from .olcum import evaluate
        from .rapor import report
        from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
        tick("Kaynak ayrımı, bağlam, kişi ve fiziksel yol denetimleri")
        checks=tests()
        tick(f"{len(checks)} sınama geçti. 52 konum, 283 aday, 293 fiziksel yol, 2.497 cümle")
        data=raw_inputs()
        scan(out,tag,data,tick)
        tick("Kararlar kapandı. 57 referans yolu, 22.259 doğru kabul ve 21.680 doğru dizi")
        summary,results,audit,cases=evaluate(out,tag,data,tick)
        for arm,v in summary.items():
            counts=v["focus"]
            print(f"{arm} · çözümleme {counts['morph_ok']}/52 · tekil dizi {counts['token_ok']}/47 · olası yol {counts['set_ok']}/5 · "
                  f"{v['totals']['wrong']} yanlış kabul · {v['kept']['correct']}/22259 doğru korundu · "
                  f"{v['kept']['token']}/21680 dizi korundu · {v['losses']} kayıp · {v['kept']['prior4']}/4 önceki kazanım")
            print(arm,"· bağlam desteği",v["support"]["focus"])
        tick("28.450 karar karşılaştırıldı. Kayıplar ve korumalar raporlanıyor")
        result=dict(phase="P598",preparation=tag,source_run=RUN.name,base=cfg["base"],checks=checks,
                    arms=summary,positions=28450,focus=52,candidates=283,physical_paths=293,reference_paths=57,
                    groups=cfg["groups"],gaps=98,accepted=23708,
                    reference_run=cfg["reference_run"],metrics=results,cases=cases,audit=audit,scope=cfg["scope"],
                    pool_run=cfg["pool_run"],models=cfg["models"],a1_contract_id=cfg["a1_contract_id"],**FLAGS)
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(summary,results,audit,cases))
        verify(tag)
        save(target,dict(phase="P598",preparation=tag,source_run=RUN.name,outputs=hashes(),finished_utc=now(),**FLAGS))
    body=(out/"SONUC.md").read_text("utf8")
    atomic(HERE/"SONUC.md",body)
    atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
    tick("Karşılaştırma tamamlandı. SONUC.md dosyasındaki kayıpları ve korumaları inceleyin.","COMPLETE")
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
            print("P598 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P598 ·",message,flush=True)
                status=dict(phase="P598",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P598 · durum dosyası yazılamadı · {exc}",flush=True)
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

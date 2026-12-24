"""Kullanıcının çalıştırdığı P596 karşılaştırması. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,RUN,LOSSES,FLAGS,now,verify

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
    expected=dict(phase="P596",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P596 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def execute(out,tag,tick):
    tick("P594 geniş kolu, P595 kayıpları, P578 adayları ve P21 kilidi")
    cfg=verify(tag)
    from stable_p21 import verify_lock
    require(verify_lock()["a1_contract_id"]==cfg["a1_contract_id"],"P21 sözleşmesi")
    target=out/"receipt.json"
    def hashes():
        return {k:digest(out/k) for k in FILES}
    if target.exists():
        receipt=read(target)
        require(receipt["phase"]=="P596" and receipt["preparation"]==tag and receipt["source_run"]==RUN.name
                and receipt["loss_run"]==LOSSES.name and receipt["outputs"]==hashes(),"Önceki sonuçlar")
        tick("Kapalı sonuçlar doğrulandı")
    else:
        from .kontrol import tests
        from .izler import scan
        from .olcum import evaluate
        from .rapor import report
        from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
        tick('Tamlayan, yüklem, ortak aday ve kilitsiz seçim denetimleri')
        checks=tests()
        tick(f"{len(checks)} kontrol geçti. 8 konum, 103 aday, 16 yapay bağlam, 2.497 cümle")
        data=raw_inputs()
        scan(out,tag,data,tick)
        tick("Kararlar kapandı. 8 kayıp, iki kazanım, 22.255 doğru ve 21.680 dizi")
        summary,results,audit,cases,contrasts,control=evaluate(out,tag,data,tick)
        for arm,v in summary.items():
            counts=v["focus"]
            print(f"{arm} · morfoloji {counts['morph_ok']}/8 · token dizisi {counts['token_ok']}/8 · "
                  f"{v['totals']['wrong']} yanlış kabul · {v['kept']['gains']}/2 kazanım korundu · "
                  f"{v['kept']['correct']}/22255 doğru · {v['kept']['token']}/21680 dizi · {v['losses']} kayıp")
            print(f"{arm} · kilitsiz yeniden seçim {v['replay']}/2 · "
                  f"dört örnekte aynı aday ve dizi {control[arm+'_exact4']}/4")
        print(f"Yapay kontroller · {control['pairs']}/8 çiftte iki ipucu · "
              f"dar {control['dar']}/16 · geniş {control['genis']}/16 rol uyumu")
        tick("28.450 karar karşılaştırıldı. İki ölçüt ve korumalar raporlanıyor")
        result=dict(phase="P596",preparation=tag,source_run=RUN.name,loss_run=LOSSES.name,base=cfg["base"],checks=checks,
                    arms=summary,positions=28450,focus=8,candidates=103,groups=cfg['groups'],gaps=98,accepted=23708,
                    reference_run=cfg["reference_run"],metrics=results,cases=cases,contrasts=contrasts,control=control,audit=audit,scope=cfg["scope"],
                    pool_run=cfg["pool_run"],models=cfg["models"],a1_contract_id=cfg["a1_contract_id"],**FLAGS)
        save(out/"sonuclar.json",result)
        atomic(out/"SONUC.md",report(summary,results,audit,cases,contrasts,control))
        verify(tag)
        save(target,dict(phase="P596",preparation=tag,source_run=RUN.name,loss_run=LOSSES.name,outputs=hashes(),finished_utc=now(),**FLAGS))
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
            print("P596 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P596 ·",message,flush=True)
                status=dict(phase="P596",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P596 · durum dosyası yazılamadı · {exc}",flush=True)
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

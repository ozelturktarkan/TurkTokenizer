"""Kullanıcının çalıştırdığı P602 paket ve kurulum denetimi. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,ARCHIVE,WHEEL,RUN,FLAGS,now,verify,RELEASE
from .rapor import report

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
    expected=dict(phase="P602",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P602 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def write_report(out,tag,result):
    """Tamamlanmış ölçümleri değiştirmeden raporu ve çıktı makbuzunu yaz."""
    require(result["preparation"]==tag and result["source_run"]==RUN.name and
            result==read(out/"sonuclar.json") and result["install"]==read(out/"kurulum.json")
            and result["comparison"]==read(out/"karsilastirma.json"),"P602 rapor kaynakları")
    atomic(out/"SONUC.md",report(result))
    save(out/"receipt.json",dict(phase="P602",preparation=tag,source_run=RUN.name,
         release=RELEASE,source_receipt=digest(RUN/"receipt.json"),outputs={k:digest(out/k) for k in FILES},
         exact=result["comparison"]["exact"],finished_utc=now(),**FLAGS))

def copy_report(out):
    body=(out/"SONUC.md").read_text("utf8")
    atomic(HERE/"SONUC.md",body.replace("](",f"](runs/{out.name}/"))
    return body

def execute(out,tag,tick):
    tick("P21 kilidi, P601 koşu makbuzu, dosya listesi ve çevrimdışı bağımlılıklar")
    plan,receipt=verify(tag)
    target=out/"receipt.json"
    def outputs():
        return {k:digest(out/k) for k in FILES}
    if target.exists():
        old=read(target)
        require(old["preparation"]==tag and old["outputs"]==outputs() and
                old["release"]==RELEASE and old["source_receipt"]==digest(RUN/"receipt.json"),"P602 önceki çıktı makbuzu")
        result=read(out/"sonuclar.json")
        require(result["zip_sha256"]==digest(out/ARCHIVE) and result["comparison"]==read(out/"karsilastirma.json")
                and len(result["comparison"]["batches"])==51,"P602 karşılaştırma")
        for k,h in result["comparison"]["batches"].items():
            require(digest(out/"partiler"/(k+".json"))==h,k)
        tick("Önceki tamamlanmış çalışma doğrulandı. Yeniden kurulum yapılmadı")
    else:
        from .paket import bundle
        from .kiyas import install
        tick("P601 wheel ve yerel ZIP oluşturuluyor")
        sha,items=bundle(out,plan)
        result=dict(phase="P602",release=RELEASE,preparation=tag,source_run=RUN.name,zip_sha256=sha,
                    wheel_sha256=digest(out/WHEEL),files=len(plan["runtime"]["files"]),**FLAGS)
        result["comparison"]=install(out,plan,receipt,tag,sha,items,tick)
        result["install"]=read(out/"kurulum.json")
        tick("Arşiv özeti, P601 kimliği ve parti makbuzları")
        verify(tag)
        require(sha==digest(out/ARCHIVE) and digest(out/WHEEL)==items["wheels/"+WHEEL],"P602 arşivleri")
        for k,h in result["comparison"]["batches"].items():
            require(digest(out/"partiler"/(k+".json"))==h,k)
        save(out/"sonuclar.json",result)
        write_report(out,tag,result)
    body=copy_report(out)
    ok=result["comparison"]["exact"]
    if ok:
        atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
        tick("Temiz kurulum geçti. 2.497 cümle, 28.450 konum ve 99.675 ID eşleşti. Yayın yapılmadı.","COMPLETE")
    else:
        tick("Fark saptandı. SONUC.md ve karsilastirma.json dosyalarını inceleyin.","MISMATCH")
    print(body.split("##")[0],flush=True)
    print("Yerel arşiv" if ok else "Bekletilen arşiv",out/ARCHIVE,flush=True)
    return 0 if ok else 3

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
            print("P602 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P602 ·",message,flush=True)
                status=dict(phase="P602",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P602 · durum dosyası yazılamadı · {exc}",flush=True)
            try:
                return execute(out,tag,tick)
            except KeyboardInterrupt:
                tick("Kullanıcı durdurdu. Tamamlanan bölümler korundu.","INTERRUPTED")
                return 130
            except Exception as exc:
                traceback.print_exc()
                if (out/"kurulum.log").exists():
                    print("Kurulum günlüğü",out/"kurulum.log")
                    print((out/"kurulum.log").read_bytes()[-2000:].decode("utf8","replace"))
                tick(f"{type(exc).__name__} · {exc}","FAILED")
                return 1

if __name__=="__main__":
    sys.exit(launch())

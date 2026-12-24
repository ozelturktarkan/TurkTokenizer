"""Kullanıcının çalıştırdığı P572 paket ve kurulum denetimi. Eğitim ve kalibrasyon yok."""
import os
for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name]="1"

from contextlib import redirect_stdout,redirect_stderr
from datetime import datetime,timezone
import msvcrt
import sys
import traceback
from experiments.p543_kontrollu_a3.dosya import read,digest,require,save,atomic
from .hazirla import HERE,ROOT,FILES,ARCHIVE,WHEEL,RUN,FLAGS,now,verify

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
    expected=dict(phase="P572",preparation=tag)
    if latest.exists():
        out=(HERE/"runs"/latest.read_text("utf8").strip()).resolve()
        require(out.parent==HERE/"runs" and read(out/"run.json")==expected,"P572 koşu kimliği")
        return out
    out=HERE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True)
    save(out/"run.json",expected)
    atomic(latest,out.name+"\n")
    return out

def report(r):
    summary=r["comparison"]
    t=summary["totals"]
    c=summary["source"]
    exact=summary["exact"]
    lines=["# P572 · P571 bağımsız kurulum denetimi","",
        "**Temiz kurulum ve bütün karşılaştırmalar geçti.**" if exact else
        "**Çıktı farkları bulundu. Bu arşiv yayın için bekletilmeli.**","",
        f"Yeni ortamda {t['matched']:,}/{t['sentences']:,} cümle tüm alanlarda eşleşti.".replace(",","."),
        f"DEV {t['DEV']} ve P225 {t['P225']} cümle. {t['tokens']} token üretildi.",
        f"51 partide önceki çalıştırmadan kullanılan cümle sayısı {t.get('reused',0)}.","",
        "## Kurulum","",
        f"* Windows x64, CPython {r['install']['python']}, NumPy 1.26.4 ve SciPy 1.14.1",
        f"* Çevrimdışı pip kurulumu, pip check, CLI sürümü ve {r['install']['smoke']} API denetimi geçti.",
        f"* P21 kilidine bağlı 166 dosya dahil {r['files']} çekirdek dosyası doğrulandı.",
        "* İzole süreçte proje modülü, proje dosyası okuması veya ağ bağlantısı saptanmadı.",
        "* Cümle başına kimlik dizisi, sınırlar, rota, adaylar, puanlar, üç kol ve karar aşamaları karşılaştırıldı.",
        "","## P571 ile ilişki",""]
    if exact:
        lines+=["Kayıtlı P571 çıktıları birebir yeniden üretildi. P571'in 28.450 konumlu değerlendirmesindeki "
                f"{c['states']['p571']['correct']} doğru kabul, {c['blocks']} engelleme ve {c['historical']} "
                f"tarihsel eşleşme ({c['panel_correct']} doğru kabul ve {c['external_bpe']} BPE) bu eşitlikle korunuyor.",
                f"P571 kaydındaki {c['states']['p571']['wrong']} yanlış kabul de sürüyor."]
    else:
        lines+=[f"{len(summary['differences'])} cümlede fark var. Önceki kazanımlar için koruma iddiası yapılmadı.",
                "Fark alanları ve cümle adresleri karsilastirma.json içinde."]
    lines+=["","Bu bir DEV ve P225 regresyon denetimidir. Etiketler tekrar puanlanmadı. "
            "Kapalı TEST açılmadı. P21 seçimi değişmedi. Otomatik yayın yapılmadı.","",
            "## Yerel dosyalar","",
            f"* [Çevrimdışı ZIP]({ARCHIVE}) ve [SHA-256]({ARCHIVE}.sha256)",
            f"* [Python wheel]({WHEEL})",
            "* [Dosya listesi](paket.json), [kurulum](kurulum.json) ve [karşılaştırma](karsilastirma.json)",
            f"* ZIP SHA-256 \x60{r['zip_sha256']}\x60","",
            "Yayın öncesinde paket içeriği ve köken bildirimleri ayrıca incelenmeli. "
            "Çekirdek, kilitteki eski inceleme kayıtlarını ve modellerin gerektirdiği destek tablolarını içerir.",""]
    return "\n".join(lines)

def write_report(out,tag,result):
    """Tamamlanmış ölçümleri değiştirmeden raporu ve çıktı makbuzunu yaz."""
    require(result["preparation"]==tag and result["source_run"]==RUN.name and
            result==read(out/"sonuclar.json") and result["install"]==read(out/"kurulum.json")
            and result["comparison"]==read(out/"karsilastirma.json"),"P572 rapor kaynakları")
    atomic(out/"SONUC.md",report(result))
    save(out/"receipt.json",dict(phase="P572",preparation=tag,source_run=RUN.name,
         report_patch=digest(HERE/"rapor_duzeltmesi.json"),outputs={k:digest(out/k) for k in FILES},
         exact=result["comparison"]["exact"],finished_utc=now(),**FLAGS))

def copy_report(out):
    body=(out/"SONUC.md").read_text("utf8")
    atomic(HERE/"SONUC.md",body.replace("](",f"](runs/{out.name}/"))
    return body

def execute(out,tag,tick):
    tick("P21 kilidi, P571 koşu makbuzu, dosya listesi ve çevrimdışı bağımlılıklar")
    plan,receipt=verify(tag)
    target=out/"receipt.json"
    def outputs():
        return {k:digest(out/k) for k in FILES}
    if target.exists():
        old=read(target)
        require(old["preparation"]==tag and old["outputs"]==outputs() and
                old["report_patch"]==digest(HERE/"rapor_duzeltmesi.json"),"P572 önceki çıktı makbuzu")
        result=read(out/"sonuclar.json")
        require(result["zip_sha256"]==digest(out/ARCHIVE) and result["comparison"]==read(out/"karsilastirma.json")
                and len(result["comparison"]["batches"])==51,"P572 karşılaştırma")
        for k,h in result["comparison"]["batches"].items():
            require(digest(out/"partiler"/(k+".json"))==h,k)
        tick("Önceki tamamlanmış çalışma doğrulandı. Yeniden kurulum yapılmadı")
    else:
        from .paket import bundle
        from .kiyas import install
        tick("P571 wheel ve yerel ZIP oluşturuluyor")
        sha,items=bundle(out,plan)
        result=dict(phase="P572",preparation=tag,source_run=RUN.name,zip_sha256=sha,
                    wheel_sha256=digest(out/WHEEL),files=len(plan["runtime"]["files"]),**FLAGS)
        result["comparison"]=install(out,plan,receipt,tag,sha,items,tick)
        result["install"]=read(out/"kurulum.json")
        tick("Arşiv özeti, P571 kimliği ve parti makbuzları")
        verify(tag)
        require(sha==digest(out/ARCHIVE) and digest(out/WHEEL)==items["wheels/"+WHEEL],"P572 arşivleri")
        for k,h in result["comparison"]["batches"].items():
            require(digest(out/"partiler"/(k+".json"))==h,k)
        save(out/"sonuclar.json",result)
        write_report(out,tag,result)
    body=copy_report(out)
    ok=result["comparison"]["exact"]
    if ok:
        atomic(HERE/"LATEST_COMPLETE.txt",out.name+"\n")
        tick("Temiz kurulum ve 2.497 cümle eşleşti. Yerel ZIP hazır. Yayın yapılmadı.","COMPLETE")
    else:
        tick("Fark saptandı. SONUC.md ve karsilastirma.json dosyalarını inceleyin.","MISMATCH")
    print(body.split("##")[0],flush=True)
    print("Yerel arşiv",out/ARCHIVE,flush=True)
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
            print("P572 zaten çalışıyor.")
            return 2
        tag=digest(HERE/"preparation.json")
        out=directory(tag)
        print("Günlük",out/"run.log",flush=True)
        with ((out/"run.log").open("a",encoding="utf8") as log,
              redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log))):
            def tick(message,state="RUNNING"):
                print("P572 ·",message,flush=True)
                status=dict(phase="P572",state=state,message=message,run="runs/"+out.name,
                            updated_utc=now(),experiment_started=True,preparation=tag,**FLAGS)
                for dest in (out,HERE):
                    try:
                        save(dest/"status.json",status)
                    except OSError as exc:
                        print(f"P572 · durum dosyası yazılamadı · {exc}",flush=True)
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
                tick(str(exc),"FAILED")
                return 1

if __name__=="__main__":
    sys.exit(launch())

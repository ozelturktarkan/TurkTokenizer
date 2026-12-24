"""Kullanıcının başlattığı P607 koşusu. Yayımlama ve eğitim içermez."""
import msvcrt
import sys
import traceback
from datetime import datetime,timezone
from pathlib import Path

from experiments.p604_rust_uc_kol.run import source_batches
from .hazirla import (HERE, ROOT, VERSION, ARCHIVE, UPSTREAM, MODE, SEALS,
                      atomic, inputs, read, require, digest, save, sha, verify)
from .paket import assemble, installed
from .istemci import smoke, scan
from .karsilastir import compare
from .rapor import report, verdict

def now():
    return datetime.now(timezone.utc)


def execute(out,prep,tag,tick):
    tick("P21 kilidi, P606 makbuzu ve Rust kaynakları")
    require(prep["sources"]==SEALS and prep["upstream"]==UPSTREAM and prep["version"]==VERSION,"P607 planı")
    for path,stamp in prep["package"].items():
        verify(HERE/path,stamp)
    src,prev,motor,ref=inputs()
    require(ref["total"]==prep["targets"] and ref["guards"]==prep["guards"],"P606 hedefleri")
    tick("P606 ile aynı üç model, 21 bağlam adımı ve sabit veri dosyaları")
    bundle=assemble(out,tag,src["rust"],prev,motor,prep,tick)
    tick("Proje dışında yeni dizine ZIP açılıyor · dosya listesi ve SHA-256")
    with installed(out,bundle) as clean:
        tick("Rust EXE · model bütünlüğü, CLI, Unicode, BPE ve YÖNT")
        smoke(clean,out)
        tick("16 örnek geçti · encode, analyze ve decode · DEV ve P225")
        docs=source_batches()
        # ZIP tarihleri değişse bile dosya içerikleri, derleyici ve koşu sözleşmesi sabit kalır.
        key=sha([tag,bundle["compiler"],bundle["inventory"]])
        traces=scan(out,clean,docs,key,tick)
    tick("İzler kapandı · P606 kararları, fiziksel yollar ve kaynak adresleri")
    verify(prev/"iz_makbuzu.json",read(prev/"receipt.json")["outputs"]["iz_makbuzu.json"])
    metrics=compare(out,prev,src,ref,docs,traces,tick)
    verify(ROOT/"releases/p21-stable/lock.json",src["python"]["p21_lock_sha256"])
    verify(out/ARCHIVE,bundle["sha256"])
    result=dict(phase="P607",run=out.name,tag=tag,version=VERSION,archive=ARCHIVE,
                archive_sha256=bundle["sha256"],archive_bytes=bundle["bytes"],payload=len(bundle["inventory"]),
                reference=prev.name,upstream=UPSTREAM,clean_install=True,tests=read(out/"kurulum.json"),
                targets=prep["targets"],expected=prep["guards"],**metrics,**MODE)
    save(out/"sonuclar.json",result)
    atomic(out/"SONUC.md",report(result,local=True))
    files=[ARCHIVE,ARCHIVE+".sha256","derleme.json","paket.json","kurulum.json","iz_makbuzu.json",
           "sonuclar.json","farklar.tsv.gz","konumlar.tsv.gz","SONUC.md"]
    save(out/"receipt.json",dict(phase="P607",run=out.name,tag=tag,version=VERSION,upstream=UPSTREAM,
         outputs={k:digest(out/k) for k in files},passed=result["passed"],exact=result["exact"],
         clean_install=True,structural_match=result["structural_match"],**MODE))
    atomic(HERE/"SONUC.md",report(result))
    return result


def launch():
    prep=read(HERE/"preparation.json")
    tag=sha(prep)
    last=read(HERE/"status.json")
    if last.get("tag")==tag and last.get("state")=="COMPLETE":
        print("P607 zaten tamamlandı ·",last["run"],"· SONUC.md")
        return 0 if last["passed"] else 2
    stamp=now().strftime("%Y%m%dT%H%M%S%fZ")
    resume=last.get("tag")==tag and last.get("state") in ("FAILED","RUNNING")
    name=Path(last["run"]).name if resume else stamp
    require(len(name)==len(stamp) and name.replace("T","").replace("Z","").isdigit(),"Koşu adı")
    out=HERE/"runs"/name
    out.mkdir(parents=True,exist_ok=True)
    status=dict(phase="P607",version=VERSION,run="runs/"+name,tag=tag,preparation=tag,
                state="RUNNING",experiment_started=True,**MODE)
    print("Günlük",out/"run.log",flush=True)
    with (out/"run.log").open("a",encoding="utf8",buffering=1) as log:
        def tick(msg):
            print("P607 ·",msg,flush=True)
            status.update(message=msg,updated_utc=now().isoformat())
            print(status["updated_utc"],msg,file=log)
            for folder in (out,HERE):
                save(folder/"status.json",status)
        try:
            result=execute(out,prep,tag,tick)
            t=result["total"]
            tick(f"{t['same_sequences']}/2497 cümle · {t['same_positions']}/28450 konum · {t['tokens']}/99675 ID")
            tick("Yerel ZIP · "+str(out/ARCHIVE))
            status.update(state="COMPLETE",passed=result["passed"],exact=result["exact"],
                          structural_match=result["structural_match"],scores_close=result["scores_close"],
                          archive=status["run"]+"/"+ARCHIVE)
            tick("Bitti · "+verdict(result))
        except (Exception,KeyboardInterrupt) as exc:
            traceback.print_exc(file=log)
            traceback.print_exc()
            msg=str(exc) or type(exc).__name__
            status.update(state="FAILED",passed=False)
            tick(msg)
            for folder in (out,HERE):
                atomic(folder/"SONUC.md",f"# P607 · Koşu tamamlanmadı\n\n{msg}\n\nGünlük `{out}/run.log`\n")
            return 1
    return 0 if result["passed"] else 2


if __name__=="__main__":
    with (HERE/"run.lock").open("a+b") as lock:
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            sys.exit("P607 zaten çalışıyor.")
        sys.exit(launch())

"""Kullanıcı başlatır. İki Python ortamı ardışık çalışır ve GPU'yu paylaşmaz."""
import msvcrt
import os
from pathlib import Path
import signal
import subprocess
import sys
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parent))
from ortak import HERE, ROOT, LM, QA, PYTHON, PIN, atomic, digest, marker, now, read, require, save, verify, verify_inputs
sys.path.insert(1,str(ROOT))


def byte_worker(out):
    import devam
    save(out/"devam.json",devam.execute(out,lambda s:print(s,flush=True)))


def launch(check):
    import rapor
    import sorular
    from girdi import prepare_qa
    tag=digest(HERE/"preparation.json")
    out=HERE/"runs"/tag[:20]
    if check:
        verify_inputs(print)
        print("Girdi özetleri doğrulandı. Model ve deney başlatılmadı.")
        return
    out.mkdir(parents=True,exist_ok=True)
    for folder in ("tmp","models","results"):
        (out/folder).mkdir(exist_ok=True)
    print("Günlük",out/"run.log",flush=True)
    status=dict(phase="P609",state="RUNNING",run=out.relative_to(HERE).as_posix(),tag=tag,
                closed_test=False,independent_result=False,tokenizer_training=False,published=False)

    def tick(msg, state="RUNNING"):
        line="P609 · "+msg
        print(line,flush=True)
        with (out/"run.log").open("a",encoding="utf8") as stream:
            stream.write(now()+" "+line+"\n")
        status.update(updated=now(),message=msg,state=state)
        for folder in (out,HERE):
            save(folder/"status.json",status)

    def worker(command):
        # Ana süreç Ctrl+C ile hemen kapanmaz. Eğitim işçisi son adımı kaydedebilir.
        stopped=[]
        old=signal.signal(signal.SIGINT,lambda *_:stopped.append(True))
        try:
            with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                  cwd=ROOT,encoding="utf8",errors="replace") as proc:
                for line in proc.stdout:
                    if line.strip():
                        tick(line.rstrip())
                code=proc.wait()
            if stopped or code==130:
                raise KeyboardInterrupt()
            require(code==0, "Alt süreç durdu · kod "+str(code)+" · ayrıntılar run.log içinde")
        finally:
            signal.signal(signal.SIGINT,old)

    def write_report(lm,qa=None):
        md=rapor.render(lm,qa)
        atomic(out/"SONUC.md",md)
        atomic(HERE/"SONUC.md",md)

    def finish():
        results=read(out/"receipt.json")
        require(results["tag"]==tag and results["status"]=="COMPLETE","P609 makbuzu")
        for name,h in results["files"].items():
            verify(out/name,h)
        atomic(HERE/"SONUC.md",(out/"SONUC.md").read_text("utf8"))
        tick("Tamamlandı · iki ayrı BPE karşılaştırması SONUC.md içinde","COMPLETE")

    try:
        tick("Yayın paketi ve örnek kayıtları doğrulanıyor")
        plan=verify_inputs(tick)
        if (out/"receipt.json").exists():
            finish()
            return
        save(out/"plan.json",plan)
        controls=[out/"devam.json"]+[out/f"{s}-RC2{suffix}" for s in LM for suffix in (".pt",".json")]
        controls += [out/f"p{num}-ids.json" for num in (198,200)]
        if not marker(out,"byte",controls):
            tick("P200 · doğrudan token dizileri, eşlenmiş üç tohum")
            worker([sys.executable,"-I","-B","-X","utf8","-u",str(HERE/"run.py"),"--byte-worker",str(out)])
            marker(out,"byte",controls,True)
        lm=read(out/"devam.json")
        write_report(lm)
        tick(f'P200 haberlerinde BPE’ye göre göreli kazanç %{lm["news"]["rc2_bpe"]["gain_percent"]:+.4f} · ara rapor yazıldı')
        tick("P129 · soru metni olmadan RC2 bağlam özellikleri")
        prepare_qa(out,tick)
        for mode in ("train","eval"):
            for s in QA:
                dest=out/f"results/{mode}-graph-{s}.json"
                files=[dest,out/f"models/graph-{s}.pt",out/f"env-{s}.json"]
                label=f"{mode}-{s}"
                if not marker(out,label,files):
                    tick(f"P129 · {mode} · tohum {s}")
                    worker([str(PYTHON),"-I","-B","-X","utf8","-u",str(HERE/"islem.py"),mode,str(s),str(out)])
                    sorular.check_train(out,s)
                    marker(out,label,files,True)
                else:
                    tick(f"Tamamlanmış aşama doğrulandı · {label}")
        tick("Soru, başlangıç, eğitim sırası, kazanım, kayıp ve bağlam aralıkları")
        qa=sorular.summarize(out)
        require(tag==digest(HERE/"preparation.json"),"Çalışma sırasında plan değişti")
        verify_inputs(tick)
        save(out/"sonuclar.json",dict(phase="P609",version="v0.2.0-rc.2",zip_sha256=PIN,
                                       qa=qa,lm=lm,independent_result=False,closed_test=False))
        write_report(lm,qa)
        files=[f for folder in (out,out/"models",out/"results",out/"data")
               for f in folder.iterdir() if f.is_file() and f.suffix in (".json",".jsonl",".pt",".md")
               and f.name not in ("status.json","STATUS.json","receipt.json")]
        save(out/"receipt.json",dict(status="COMPLETE",tag=tag,created=now(),version="v0.2.0-rc.2",
             closed_test=False,tokenizer_training=False,independent_result=False,
             files={f.relative_to(out).as_posix():digest(f) for f in files}))
        finish()
    except KeyboardInterrupt:
        tick("Duraklatıldı. Devam etmek için BASLAT.cmd dosyasını yeniden açın.","PAUSED")
        raise SystemExit(130)
    except Exception as e:
        with (out/"run.log").open("a",encoding="utf8") as stream:
            traceback.print_exc(file=stream)
        tick(str(e),"FAILED")
        raise


if __name__=="__main__":
    args=sys.argv[1:]
    if len(args)==2 and args[0]=="--byte-worker":
        dest=HERE/"runs"/digest(HERE/"preparation.json")[:20]
        require(Path(args[1])==dest and (dest/"plan.json").is_file(),"P609 dizini")
        byte_worker(dest)
    else:
        require(args in ([],["--check"]), "BASLAT.cmd veya BASLAT.cmd --check")
        with (HERE/"runner.lock").open("a+b") as lock:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            except OSError:
                raise SystemExit("P609 zaten çalışıyor.")
            launch(bool(args))

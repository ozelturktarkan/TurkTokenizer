import argparse
from contextlib import redirect_stderr,redirect_stdout
from datetime import datetime,timezone
import msvcrt
from pathlib import Path
import sys
import time
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.p162_id_selector.io_guard import atomic_json,publish_status
from experiments.p166_pair_local.run import Tee,read
from experiments.p177_document_train import run as parent
from experiments.p178_epoch_selector.material import BASE
from experiments.p178_epoch_selector.epochs import fit
from experiments.p178_epoch_selector.evaluate import evaluate,render
from stable_p21 import ROOT,digest

PREP = BASE/"preparation-receipt.json"
ACTIVE = BASE/"latest-run.json"
COMPLETE = BASE/"latest-complete.json"
OUTPUTS = ("epochs.json","scorer.json","A3-receipt.json","admission-model.json","dev-id-decisions.json",
           "controls.json","result.json","SONUC.md")


def verify():
    meta=parent.verify()
    frozen=read(PREP)
    for name,sha in frozen["sources"].items():
        if digest(ROOT/name)!=sha:
            raise ValueError("P178 kaynak kimliği değişmiş "+name)
    roles=read(BASE/"document-roles.json")
    if roles["material_sha256"]!=meta["material_sha256"]:
        raise ValueError("Belge rolleri farklı eğitim materyaline ait")
    prior=ROOT/frozen["p177_run"]
    receipt=read(prior/"receipt.json")
    for name in ("result.json","controls.json"):
        if digest(prior/name)!=receipt["outputs"][name]:
            raise ValueError("Önceki deney çıktısı farklı "+name)
    return meta,roles["roles"],prior


def run_path(pointer):
    label=read(pointer)["run"]
    out=(BASE/"runs"/label).resolve()
    if out.parent!=(BASE/"runs").resolve() or not out.is_dir():
        raise ValueError("Koşu işaretçisi geçersiz")
    return out


def launch():
    with (BASE/"runner.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            print("P178 zaten çalışıyor.")
            return 2
        meta,roles,prior=verify()
        identity=digest(PREP)
        if COMPLETE.exists():
            out=run_path(COMPLETE)
            receipt=read(out/"receipt.json")
            if receipt["preparation"]!=identity or any(digest(out/k)!=v for k,v in receipt["outputs"].items()):
                raise ValueError("Tamamlanan koşunun makbuzu farklı")
            print("Tamamlanan koşu",out/"SONUC.md")
            return 0
        if ACTIVE.exists():
            out=run_path(ACTIVE)
            if read(ACTIVE)["preparation"]!=identity:
                raise ValueError("Devam edilen koşunun hazırlığı farklı")
        else:
            out=BASE/"runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            out.mkdir(parents=True)
            atomic_json(ACTIVE,dict(run=out.name,preparation=identity))
        (BASE/"LATEST_RUN.txt").write_text(str(out)+"\n",encoding="utf8")
        start=time.monotonic()
        print("Koşu günlüğü",out/"run.log",flush=True)
        print("Epoch ölçümleri",out/"epochs.json",flush=True)
        with (out/"run.log").open("a",encoding="utf8") as log,redirect_stdout(Tee(sys.stdout,log)),redirect_stderr(Tee(sys.stderr,log)):
            def tick(phase,state="RUNNING",**kw):
                record=dict(phase=phase,state=state,**kw,run=str(out),elapsed_invocation_seconds=round(time.monotonic()-start,2),
                            updated_utc=datetime.now(timezone.utc).isoformat())
                for folder in (out,BASE):
                    publish_status(folder/"status.json",record,print)
                print(phase,kw,flush=True)
            try:
                tick("Başlıyor")
                if not (out/"A3-receipt.json").exists():
                    fit(out,meta,roles,identity,tick)
                if read(out/"A3-receipt.json")["preparation"]!=identity:
                    raise ValueError("A3 farklı eğitim hazırlığına bağlı")
                result=evaluate(out,roles,tick,prior)
                verify()
                if digest(PREP)!=identity:
                    raise ValueError("Hazırlık makbuzu koşu sırasında değişti")
                for folder in (out,BASE):
                    atomic_json(folder/"result.json",result)
                    (folder/"SONUC.md").write_text(render(result),encoding="utf8")
                atomic_json(out/"receipt.json",dict(preparation=identity,outputs={k:digest(out/k) for k in OUTPUTS}))
                atomic_json(COMPLETE,dict(run=out.name))
                (BASE/"LATEST_COMPLETE.txt").write_text(str(out)+"\n",encoding="utf8")
                tick(result["verdict"],"COMPLETE")
                return 0
            except (Exception,KeyboardInterrupt) as exc:
                traceback.print_exc()
                tick(str(exc) or type(exc).__name__,"STOPPED")
                return 1


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    if parser.parse_args().check:
        verify()
        from experiments.p178_epoch_selector.checks import smoke
        smoke()
        print("P178 hazır. Veri, sayaçlar, doğrulama, güvenli seçim ve kesintiden devam kontrolleri geçti.")
    else:
        sys.exit(launch())

"""P129'un sabit işçisini P609 dizininde ayrı GPU sürecinde çalıştır."""
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ortak import HF, P129, QA, digest, read, require, save, verify


def main():
    mode, seed, folder = sys.argv[1:]
    seed = int(seed)
    out = Path(folder).resolve()
    require(seed in QA and mode in ("train","eval") and out.parent==HERE/"runs" and
            out.name==digest(HERE/"preparation.json")[:20] and __debug__, "P609 çalışma alanı")
    for name in ("data","results","models","tmp"):
        require((out/name).resolve().parent==out, "Çıktı dizini")
    require(read(out/"protocol.json")["plan"]==digest(out/"plan.json"),"P609 planı")
    pinned = read(HERE/"preparation.json")["pinned"]
    verify(P129/"release-receipt.json",pinned[str(P129/"release-receipt.json")])
    expected = read(P129/"release-receipt.json")["files_sha256"]
    for name in ("common","worker","relation_model","pretrained_model"):
        key=f"scripts/{name}.py"
        verify(P129/key,expected[key])
    sys.path.insert(0,str(P129/"scripts"))
    import common
    # common.config / rows ve worker.BASE aynı yerel kopyayı kullanır.
    common.BASE=out
    tmp=str(out/"tmp")
    os.environ.update(TEMP=tmp,TMP=tmp,TMPDIR=tmp,HF_HOME=tmp,HF_HUB_OFFLINE="1",
                      TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1")
    common.save=save
    def progress(phase,**data):
        save(out/"worker-progress.json",dict(phase=phase,updated=common.now(),**data))
    common.state=progress
    import worker
    import torch
    require(worker.BASE==out and worker.rows.__globals__["BASE"]==out and
            worker.config()["stage"]=="P609" and common.MODEL==HF/"Qwen3-0.6B-Base", "P129 yalıtımı")
    require(torch.cuda.is_available() and torch.cuda.is_bf16_supported(), "CUDA BF16 gerekli")
    versions=common.versions()
    require(str(versions["torch"])=="2.10.0+cu128","P129 PyTorch sürümü")
    plain=read(P129/f"results/train-plain-{seed}.json")
    # Aynı başlangıcı ve veri sırasını uzun eğitimin ilk adımından önce denetle.
    original=worker.build
    def build(*args,**kwargs):
        model=original(*args,**kwargs)
        require(worker.weights_hash(model.snapshot())==plain["initial_sha256"] and
                model.counts()==plain["parameters"],"P129 ilk ağırlıklar ve kapasite")
        return model
    worker.build=build
    require(common.digest(worker.get_plan(7200,seed))==plain["order_sha256"],"P129 sıra")
    # Worker'ın kendi model, optimizer ve RNG kayıtları yalnız tensor/temel türler içerir.
    os.environ["TORCH_FORCE_WEIGHTS_ONLY_LOAD"]="1"
    if mode=="train":
        save(out/f"env-{seed}.json",dict(versions=versions,gpu=torch.cuda.get_device_name(0)))
        worker.train("graph",seed)
    else:
        worker.evaluate("graph",seed)


if __name__=="__main__":
    main()

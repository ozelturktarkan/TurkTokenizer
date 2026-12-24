"""Tek başına temiz ortamda çalışır. Satır başına yalnız ham cümle listesi alır."""
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import sys
from time import perf_counter

def sha(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True,
                                     allow_nan=False).encode("utf8")).hexdigest()

def signatures(proof):
    spans=proof["spans"]
    ids=[n for s in spans for n in s["ids"]]
    return dict(tokens=len(ids),units=len(spans),ids=sha(ids),
                routes=sha([[s[k] for k in ("start","end","kind","route","ids")] for s in spans]),
                choices=sha([{k:v for k,v in s.items() if k not in ("prob","risk")} for s in spans]),
                scores=sha([[s["prob"],s["risk"]] for s in spans]),
                stages=sha(proof["stages"]),arms=sha(proof["arms"]))

def check(ok,message):
    if not ok:
        raise RuntimeError(message)

def emit(value):
    print(json.dumps(value,ensure_ascii=True,allow_nan=False),flush=True)

def main():
    sys.stdin.reconfigure(encoding="utf8")
    env=Path(sys.prefix).resolve()
    repo=Path(sys.argv[1]).resolve()
    check(sys.flags.isolated and sys.prefix!=sys.base_prefix and not env.is_relative_to(repo)
          and env==Path(__file__).resolve().parent/".venv","Temiz ortam ve Python -I")
    hits=[]
    def guard(event,args):
        if event in ("socket.connect","socket.getaddrinfo"):
            hits.append("network")
            raise RuntimeError("Ağ erişimi")
        if event=="open" and isinstance(args[0],(bytes,str)):
            path=os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
            if path.startswith(os.path.normcase(str(repo))+os.sep):
                hits.append("project")
                raise RuntimeError("Çalışma alanı okuması")
    sys.addaudithook(guard)
    start=perf_counter()
    import turktokenizer_p571 as pkg
    engine=pkg.load()
    elapsed=perf_counter()-start
    def origins():
        check(not hits and all(not Path(p).resolve().is_relative_to(repo) for p in sys.path),"Proje arama yolu")
        for key in ("turktokenizer_p571","numpy","scipy","bootstrap","stable_p21","a23.runtime",
                    "experiments.p571_ortak_motor.motor"):
            check(Path(sys.modules[key].__file__).resolve().is_relative_to(env),key+" konumu")
        for mod in tuple(sys.modules.values()):
            p=getattr(mod,"__file__",None)
            if p and os.path.isabs(p):
                check(not Path(p).resolve().is_relative_to(repo),"Proje modülü")
    origins()
    cases=["","  \t\r\n","Çocuklar sessizce geldiler.","İzmir’deki öğrencilerin bir bölümü geldi.",
           "Onların elektronik nüfus cüzdanları var.","Sık sık yürür, yavaş yavaş döneriz.",
           "Kıyıda yer alan küçük evleri gördük.","Örnek https://example.org/a?b=1 ve isim@example.org",
           "(12,5)\tBÖLÜMÜ…\r\nIğdır 🌿","Ankara'dan dönerken dosyalarını getirdi."]
    for text in cases:
        result=engine.analyze_sentence(text)
        ids=result["input_ids"]
        check(ids==engine.encode(text) and engine.decode(ids)==text==result["raw"] and
              result["layers"]==engine.layers and not result["production_selected"],"API denetimi")
    emit(dict(versions={k:version(k) for k in ("turktokenizer-p571","numpy","scipy")},
              engine=engine.layers,models=engine.models,smoke=len(cases),load_seconds=elapsed,
              isolated=True,python=sys.version.split()[0]))
    for line in sys.stdin:
        batch=json.loads(line)
        if batch is None:
            origins()
            emit({"clean":True})
            return
        check(type(batch) is list and 0<len(batch)<=50 and all(type(t) is str for t in batch),"Ham cümleler")
        answers=[]
        for raw in batch:
            result,proof=engine.inspect_sentence(raw)
            ids=result["input_ids"]
            check(raw==result["raw"]==engine.decode(ids) and result["layers"]==engine.layers
                  and result["components"]==engine.models and not result["production_selected"]
                  and ids==[x for s in proof["spans"] for x in s["ids"]],"P571 kayıpsızlık")
            answers.append(signatures(proof))
        emit(answers)
    raise RuntimeError("Kapanış sinyali eksik")

if __name__=="__main__":
    main()

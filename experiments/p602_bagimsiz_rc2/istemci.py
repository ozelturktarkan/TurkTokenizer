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
    # Her aralığın kimlik sırasını ve seçimini ayrı taşı. Ayrıntılı kararları özetle.
    spans=proof["spans"]
    trace=[[s["start"],s["end"],s["route"],s["chosen"],s["ids"]] for s in spans]
    return dict(tokens=sum(len(s["ids"]) for s in spans),units=len(spans),trace=trace,
                choices=sha([{k:v for k,v in s.items() if k not in ("prob","risk")} for s in spans]),
                scores=sha([[s["prob"],s["risk"]] for s in spans]),
                **{key:sha(proof[key]) for key in ("candidates","baseline","steps","applied","veto","slots")})


def audit_api(raw,result,proof,engine):
    ids=result["input_ids"]
    check(raw==result["raw"]==engine.decode(ids) and result["lossless"]
          and result["layers"]==engine.layers and result["components"]==engine.models
          and not result["production_selected"] and result["tokenizer_version"]=="P601-P597-genis"
          and ids==[x for s in proof["spans"] for x in s["ids"]],"P601 kayıpsızlık")
    for i,(s,u) in enumerate(zip(proof["spans"],result["spans"],strict=True)):
        check((u["start"],u["end"],u["route"],u["input_ids"])==
              (s["start"],s["end"],s["route"],s["ids"]),"API ve karar aralığı")
        path=u["accepted_path"]
        check(bool(path)==(s["route"]=="MORPH"),"API kabul yolu")
        if path:
            check(path["key"]==s["chosen"] and s["ids"] in proof["candidates"][str(i)][path["key"]],
                  "API ve kanonik seçim")
        if str(i) in proof["applied"]:
            check(s["prob"] is None and s["risk"] is None and s["reason"]=="P601_RULE_ACCEPT",
                  "Değişen adayda güven bilgisi")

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
    import turktokenizer_p601 as pkg
    engine=pkg.load()
    elapsed=perf_counter()-start
    def origins():
        check(not hits and all(not Path(p).resolve().is_relative_to(repo) for p in sys.path),"Proje arama yolu")
        for key in ("turktokenizer_p601","numpy","scipy","bootstrap","stable_p21","a23.runtime",
                    "experiments.p571_ortak_motor.motor","experiments.p601_canli_genis.motor",
                    "experiments.p601_canli_genis.zincir","experiments.p597_coklu_fiziksel_yol.izler"):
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
    cli_sample=None
    for text in cases:
        result=engine.analyze_sentence(text)
        ids=result["input_ids"]
        check(ids==engine.encode(text) and engine.decode(ids)==text==result["raw"] and
              result["layers"]==engine.layers and not result["production_selected"],"API denetimi")
        if text==cases[3]:
            cli_sample=dict(input_ids=ids,decoded=text,
                spans=[{k:s[k] for k in ("start","end","route","input_ids")} for s in result["spans"]])
    emit(dict(cli_sample=cli_sample,versions={k:version(k) for k in ("turktokenizer-p601","numpy","scipy")},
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
            audit_api(raw,result,proof,engine)
            answers.append(signatures(proof))
        emit(answers)
    raise RuntimeError("Kapanış sinyali eksik")

if __name__=="__main__":
    main()

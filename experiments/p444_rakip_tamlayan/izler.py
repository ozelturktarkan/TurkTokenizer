"""Yalnız kelime listeleri ve önceden kaydedilmiş biçimbilim yolları."""
import json
from experiments.p443_sen_se_uzak_bas.izler import aligned, load
from .hazirla import HERE, read, require
from .bag import analyze


def scan(out,tick,lock):
    rows=read(HERE/"girdiler.json")
    known={}
    for r in rows:
        if r["saved"] is not None:
            for word,unit in zip(r["words"],r["saved"],strict=True):
                if word in known:
                    require(sorted(known[word]["keys"])==sorted(unit["keys"]),word)
                known[word]=unit
    need={w for r in rows if r["saved"] is None for w in r["words"]}-known.keys()
    if need:
        known.update(load(need,tick))
    missing=sorted(need-known.keys())
    if missing:
        from typed_candidates_p21 import Analyzer
        tick(f"Yeni tasarımlarda {len(missing)} eksik yazım için sabit P21")
        engine=Analyzer()
        require(engine.manifest()==lock["native_manifest"],"P21 aday sağlayıcısı")
        for w in missing:
            entry=engine.candidates(w)
            require(entry["raw"]==w and type(entry["search_complete"]) is bool,w)
            known[w]=dict(origin="P444_NATIVE",complete=entry["search_complete"],
                          keys=sorted({p["key"] for p in entry["paths"]}))
    with (out/"izler.jsonl").open("w",encoding="utf8",newline="\n") as f:
        for r in rows:
            words=r["words"]
            units=r["saved"] if r["saved"] is not None else [known[w] for w in words]
            ok=r["saved"] is not None or aligned(words)
            seq=[u["keys"] if u["complete"] is True else [] for u in units]
            obs=analyze(seq if ok else [])
            item=dict(id=r["id"],words=words,units=units,aligned=ok,trace=obs)
            f.write(json.dumps(item,ensure_ascii=False)+"\n")
    tick(f"{len(rows)} metin için bütün tamlayanların izleri yazıldı")

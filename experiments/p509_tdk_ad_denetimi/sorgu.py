"""Yalnız 318 ad. İstekler tekil, duraksamalı ve ilk hatada kesilir."""
import subprocess
from time import sleep
from experiments.p505_tdk_toplu_denetim.sorgu import checksum,download
from experiments.p505_tdk_toplu_denetim.tdk import url
from .hazirla import HERE,read,require,digest
from .dosya import save


def validate(words,answers):
    require(set(answers)<=set(words),"Liste dışı TDK kaydı")
    for w,e in answers.items():
        require(e["query"]==w and e["url"]==url(w) and e["utc"] and len(e["sha256"])==64
                and isinstance(e["headwords"],list)
                and e["status"]==("OK" if e["headwords"] else "NO_RESULT"),"TDK kaydı "+w)
        for h in e["headwords"]:
            require(h["id"].isdecimal() and h["headword"].strip() and h["ozel_mi"] in ("0","1","?")
                    and isinstance(h["tags"],list) and all(t.strip() for t in h["tags"]),"Madde kaydı "+w)


def collect(out,tag,online,tick):
    plan=HERE/"hedefler.json"
    prep=HERE/"preparation.json"
    require(tag==digest(prep) and digest(plan)==read(prep)["package"]["experiments/"+HERE.name+"/hedefler.json"],
            "Sorgu planı değişti")
    words=read(plan)["queries"]
    require(words==sorted(set(words))==read(out/"girdiler.json")["queries"] and len(words)==318
            and all(w.isalpha() and url(w) for w in words),"Sorgu listesi")
    cache=out/"onbellek.json"
    rows={}
    if cache.exists():
        old=read(cache)
        rows=old["answers"]
        require(old["preparation"]==tag and checksum(rows)==old["checksum"],"Önbellek özeti")
        validate(words,rows)
    start=len(rows)
    stop=None
    if online and start<len(words):
        tick(f"TDK · {start}/{len(words)} kayıtlı · yalnız ad önerileri")
        for w in words:
            if w in rows:
                continue
            if rows:
                sleep(2)
            try:
                reply=download(w)
                validate([w],{w:reply})
            except (ValueError,TypeError,AttributeError,KeyError,OSError,subprocess.SubprocessError) as exc:
                why=str(exc) if str(exc).startswith("HTTP ") else type(exc).__name__
                stop=dict(query=w,reason=why)
                tick(f"TDK sorguları durdu · {why} · kısmi rapor yazılıyor")
                break
            rows[w]=reply
            save(cache,dict(preparation=tag,answers=rows,checksum=checksum(rows)))
            if len(rows)%10==0 or len(rows)==len(words):
                tick(f"TDK · {len(rows)}/{len(words)} ad")
    save(out/"tdk.json",dict(preparation=tag,online=online,cached=start,added=len(rows)-start,
         stop=stop,answers=rows,checksum=checksum(rows),pending=[w for w in words if w not in rows]))

"""Sadece mühürlü listedeki madde başlarını tek tek sor. İlk hatada dur."""
from datetime import datetime,timezone
import hashlib
import json
import subprocess
from time import sleep
from .tdk import parse,url
from .hazirla import HERE,read,require
from .dosya import save


def checksum(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def download(word):
    # -q ile kullanıcı curl yapılandırması devre dışı. Yönlendirme, çerez veya tekrar yok.
    from pathlib import Path
    import os
    curl=Path(os.environ["SystemRoot"])/"System32/curl.exe"
    call=subprocess.run([str(curl),"-q","--silent","--proto","=https","--max-time","17",
                         "--connect-timeout","7","--max-filesize","4194304","--write-out","%{http_code}",
                         url(word)],capture_output=True,timeout=22,stdin=subprocess.DEVNULL)
    code=call.stdout[-3:]
    if call.returncode or code!=b"200":
        raise ValueError("HTTP "+code.decode("ascii","replace")+" / curl "+str(call.returncode))
    data=call.stdout[:-3]
    state,heads=parse(data)
    return dict(query=word,url=url(word),utc=datetime.now(timezone.utc).isoformat(),status=state,
                sha256=hashlib.sha256(data).hexdigest(),headwords=heads)


def collect(out,tag,online,tick):
    words=read(HERE/"hedefler.json")["queries"]
    cache=out/"onbellek.json"
    rows={}
    if cache.exists():
        old=read(cache)
        rows=old["answers"]
        require(old["preparation"]==tag and checksum(rows)==old["checksum"] and set(rows)<=set(words)
                and all(v["query"]==w and v["url"]==url(w) and v["status"] in ("OK","NO_RESULT")
                        for w,v in rows.items()),"Sorgu önbelleği")
    start=len(rows)
    stop=None
    if online and start<len(words):
        tick(f"TDK · {start}/{len(words)} kayıtlı · yalnız madde başları, tek bağlantı")
        for word in words:
            if word in rows:
                continue
            if rows:
                sleep(2)
            try:
                response=download(word)
            except (ValueError,TypeError,AttributeError,KeyError,OSError,subprocess.SubprocessError) as exc:
                why=str(exc) if str(exc).startswith("HTTP ") else type(exc).__name__
                stop=dict(query=word,reason=why)
                tick(f"TDK sorguları durdu · {why} · yerel rapor yazılıyor")
                break
            rows[word]=response
            save(cache,dict(preparation=tag,checksum=checksum(rows),answers=rows))
            if len(rows)%10==0 or len(rows)==len(words):
                tick(f"TDK · {len(rows)}/{len(words)} madde")
    save(out/"tdk.json",dict(preparation=tag,online=online,cached=start,added=len(rows)-start,
         stop=stop,answers=rows,checksum=checksum(rows),pending=[w for w in words if w not in rows]))

"""Sadece yeni ZIP'ten açılan Rust programı ile UTF-8 JSON satırları üzerinden konuşur."""
import gzip
import json
import subprocess
from contextlib import contextmanager
from time import perf_counter

from .hazirla import EXE, VERSION, atomic, digest, pack, read, require, save, sha

CASES = ("", "  \t\r\n", "Çocuklar sessizce geldiler.", "İzmir’deki öğrencilerin bir bölümü geldi.",
         "Onların elektronik nüfus cüzdanları var.", "Sık sık yürür, yavaş yavaş döneriz.",
         "Kıyıda yer alan küçük evleri gördük.", "Örnek https://example.org/a?b=1 ve isim@example.org",
         "(12,5)\tBÖLÜMÜ…\r\nIğdır 🌿", "Ankara'dan dönerken dosyalarını getirdi.",
         "I\u0307zmir, İzmir, IĞDIR ve ıslak.", "👩🏽‍💻 🇹🇷\u00a0‘Öğretmen’", "Çiller ile Kutan arasında",
         "a\u0301 a\u0327 \"tırnak\" \\ ve /", "Ne alaka? Ne oldu?", "Bittiği takdirde değiştirebilir miyim?")


def once(install,*args,fail=False):
    package,cwd,env=install
    proc=subprocess.run([str(package/EXE),*args],env=env,cwd=cwd,capture_output=True,timeout=120)
    detail=proc.stderr.decode("utf8",errors="replace")[-1400:]
    if fail:
        require(proc.returncode!=0 and "A.json" in detail,"Eksik model denetimi · "+detail)
        return
    require(proc.returncode==0,"Rust "+args[0]+" · "+detail)
    result=proc.stdout.decode("utf8").strip()
    return result if args[0]=="--check" else json.loads(result)


@contextmanager
def client(install,out,mode="serve"):
    package,cwd,env=install
    with (out/"rust.log").open("ab") as log, subprocess.Popen(
         [str(package/EXE),mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=log,
         cwd=cwd,env=env) as process:
        def ask(op,*,reject=False,**args):
            process.stdin.write(pack(dict(op=op,**args))+b"\n")
            process.stdin.flush()
            line=process.stdout.readline()
            if not line:
                raise RuntimeError("Rust işlemi kapandı · "+(out/"rust.log").read_bytes()[-1600:].decode(
                    "utf8",errors="replace"))
            response=json.loads(line)
            if reject:
                require(response["ok"] is False and response["error"],"Geçersiz istek kabul edildi")
                return
            require(response["ok"] is True,"Rust · "+op+" · "+response.get("error",""))
            return response["result"]
        try:
            yield ask
            process.stdin.close()
            require(process.wait(timeout=60)==0,"Rust çıkış durumu")
        finally:
            if process.poll() is None:
                process.kill()


def check_ids(ids):
    require(isinstance(ids,list) and all(type(x) is int and 0<=x<345127 for x in ids),"ID aralığı")


def analyze(ask,text):
    ids=ask("encode",text=text)["ids"]
    check_ids(ids)
    detail=ask("analyze",text=text,audit=True)
    require(detail["raw"]==text and detail["engine"]=="P601-Rust" and
            detail["tokenizer_version"]==VERSION and detail["tokens"]==len(ids) and
            detail["input_ids"]==ids==[x for span in detail["spans"] for x in span["ids"]],
            "encode ve analyze eşitliği")
    require(ask("decode",ids=ids)["text"]==text,"UTF-8 geri çözüm")
    pos=0
    for i,s in enumerate(detail["spans"]):
        require(s["start"]==pos and pos<s["end"]<=len(text),"Unicode karakter sınırı")
        pos=s["end"]
        require(s["route"] in ("MORPH","BPE"),"Çıktı rotası")
        if s["route"]=="MORPH":
            require(s["chosen"] in s["keys"] and s["chosen_ids"]==s["ids"]
                    and s["ids"] in detail["paths"][str(i)][s["chosen"]],"Kabul edilen fiziksel yol")
    require(pos==len(text),"Ham metin kapsamı")
    bank=detail.pop("paths")
    detail.pop("raw")
    detail.pop("engine")
    detail.pop("tokenizer_version")
    return dict(paths=bank,ids=detail.pop("input_ids"),final=detail)


def smoke(install,out):
    package,cwd,env=install
    require(cwd!=package and not any(cwd.iterdir()),"Boş çalışma dizini")
    require(not any(k in env for k in ("PYTHONHOME","PYTHONPATH","VIRTUAL_ENV","CARGO_HOME")),"Ortam ayrımı")
    ver=once(install,"--version")
    require(ver["version"]==VERSION and ver["vocabulary_size"]==345127
            and ver["engine"]=="P601-Rust" and ver["runtime_python_required"] is False,"Rust sürümü")
    require(once(install,"--check")=="OK","P606 iç denetimleri")
    require(once(install,"--verify")==dict(ver,verified_files=27),"Dağıtım verileri")
    # Yalnız yeni açılmış geçici kopyada bir dosya çıkarılır. İşlemden sonra aynı dosya geri gelir.
    model=package/"models/A.json"
    hold=package/"models/A.json.bekle"
    model.rename(hold)
    try:
        once(install,"--verify",fail=True)
    finally:
        hold.rename(model)
    sample=CASES[2]
    ids=once(install,"encode",sample)["ids"]
    require(once(install,"decode",pack(ids).decode())["text"]==sample and
            once(install,"analyze",sample)["input_ids"]==ids,"Tek komutlu CLI")
    checks=[]
    with client(install,out) as ask:
        require(ask("version")==ver,"JSONL sürümü")
        for text in CASES:
            try:
                data=analyze(ask,text)
            except Exception as exc:
                raise RuntimeError(f"Bağımsız örnek {len(checks)+1} · {exc}") from exc
            checks.append(dict(input_sha256=sha(text),ids=sha(data["ids"]),count=len(data["ids"])))
        require(checks[2]["ids"]==sha(ids),"CLI ile JSONL")
        for bad in ([-1],[345127],["1"]):
            ask("decode",ids=bad,reject=True)
        ask("unknown",reject=True)
        require(ask("decode",ids=ids)["text"]==sample,"Geçersiz istek sonrası oturum")
        require(ask("bpe",text=sample)["decoded"]==sample,"P84 BPE geri çözüm")
        require(ask("solve",input=dict(raw="",tokens=[]))["status"]=="OUT_OF_SCOPE","P128 kapsamı")
        old=ask("baseline",text=sample)
        require(ask("decode",ids=old["input_ids"])["text"]==sample,"Eski kimlik dizisi")
    with client(install,out,"legacy") as ask:
        old_result=ask("analyze",text=sample)
        require(old_result["baseline"]["input_ids"]==old["input_ids"] and "binding" in old_result
                and "baseline_trace" in old_result and old_result["runtime_python_required"] is False
                and old_result["binding"]["status"]!="SIDECAR_ERROR","Eski Rust ve YÖNT")
    save(out/"kurulum.json",dict(version=ver,archive_extracted=True,isolated_env=True,windows_x64=True,
         different_working_directory=True,external_temp=True,unicode_path=True,verified_assets=27,
         missing_model_rejected=True,invalid_requests_rejected=4,legacy=True,examples=checks))


def scan(out,install,batches,key,tick):
    folder=out/"izler"
    folder.mkdir(exist_ok=True)
    traces={}
    n=reused=0
    start=perf_counter()
    with client(install,out) as ask:
        for number,(name,docs) in enumerate(batches.items(),1):
            path=folder/(name+".json.gz")
            stamp=folder/(name+".sha.json")
            meta=dict(key=key,batch=name,n=len(docs),source=sha(docs))
            if stamp.is_file() and path.is_file() and read(stamp)==dict(meta,sha256=digest(path)):
                reused+=len(docs)
            else:
                records=[]
                for doc in docs:
                    text=doc["text"]
                    try:
                        record=analyze(ask,text)
                    except Exception as exc:
                        raise RuntimeError(f"{name} · {doc['sentence']} · {exc}") from exc
                    records.append(dict(sentence=doc["sentence"],text_sha=sha(text),**record))
                atomic(path,gzip.compress(pack(records),compresslevel=3,mtime=0))
                save(stamp,dict(meta,sha256=digest(path)))
            traces[name]=read(stamp)["sha256"]
            n+=len(docs)
            tick(f"ZIP · {number}/51 parti · {n}/2497 cümle · {reused} kayıtlı")
    require(n==2497 and len(traces)==51,"Ham metin kapsamı")
    save(out/"iz_makbuzu.json",dict(key=key,files=traces,sentences=n,reused=reused,
         seconds=perf_counter()-start,operations=["encode","analyze","decode"]))
    return traces

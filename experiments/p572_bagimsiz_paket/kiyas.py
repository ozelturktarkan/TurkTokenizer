"""Dış denetleyici kayıtları okur. İzole süreç yalnız cümlelerden karar verir."""
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from experiments.p543_kontrollu_a3.dosya import digest,read,require,save
from .hazirla import HERE,ROOT,RUN,ARCHIVE,VERSION
from .istemci import sha,signatures
from .paket import extract

def references(plan,receipt):
    from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
    data=raw_inputs()
    book=read(RUN/"iz_makbuzu.json")
    require({k:len(v) for k,v in data.items()}==plan["sentences"]
            and book["phase"]=="P571" and book["preparation"]==receipt["preparation"]
            and book["sentences"]==2497 and len(book["batches"])==51,"P571 parti listesi")
    for panel in plan["sentences"]:
        for i in range(0,len(data[panel]),50):
            name=f"{panel}_{i:04d}"
            chunk=data[panel][i:i+50]
            base=RUN/"partiler"
            marker=base/(name+".sha.json")
            path=base/(name+".json.gz")
            tag=book["batches"][name]
            require(digest(marker)==tag and read(marker)==dict(phase="P571",panel=panel,
                    batch=name,n=len(chunk),preparation=book["preparation"],inputs=sha(chunk),
                    sha256=digest(path)),name+" kayıt")
            records=json.loads(gzip.decompress(path.read_bytes()))
            for item,ref in zip(chunk,records,strict=True):
                require(item["sentence"]==ref["sentence"] and sha(item["text"])==ref["text_sha"]
                        and sum(len(s["ids"]) for s in ref["spans"])==ref["tokens"],name+" sıra")
            yield name,tag,chunk,records

def exchange(proc,payload):
    if payload is not ...:
        proc.stdin.write(json.dumps(payload,ensure_ascii=True)+"\n")
        proc.stdin.flush()
    line=proc.stdout.readline()
    require(line,"Temiz süreç yanıt vermedi. kurulum.log dosyasına bakın.")
    try:
        return json.loads(line)
    except ValueError as exc:
        raise ValueError("İstemci çıktısı "+line[:140]) from exc

def compare(proc,out,plan,receipt,tag,zip_hash,tick):
    welcome=exchange(proc,...)
    require(welcome["isolated"] and welcome["engine"]==receipt["engine"] and
            welcome["models"]==receipt["models"] and welcome["smoke"]==10 and
            welcome["versions"]=={"turktokenizer-p571":VERSION,"numpy":"1.26.4","scipy":"1.14.1"},
            "Temiz kurulumdaki sürüm ve motor")
    save(out/"kurulum.json",welcome)
    tick("10 API sınaması geçti. 51 P571 partisinin ham metinleri karşılaştırılıyor")
    folder=out/"partiler"
    folder.mkdir(exist_ok=True)
    # Counter, ilk koşuda hiç artırılmamış anahtarı dict'e aktarmaz.
    totals=Counter(reused=0)
    differences=[]
    batches={}
    for name,source,chunk,records in references(plan,receipt):
        path=folder/(name+".json")
        meta=dict(preparation=tag,archive=zip_hash,source=source,versions=welcome["versions"],
                  python=welcome["python"],batch=name)
        if path.exists():
            old=read(path)
            require(old["meta"]==meta and old["checksum"]==sha([meta,old["answers"]]),name+" devam makbuzu")
            answers=old["answers"]
            totals["reused"]+=len(chunk)
        else:
            start=perf_counter()
            answers=exchange(proc,[row["text"] for row in chunk])
            require(len(answers)==len(chunk),name+" cümle sayısı")
            save(path,dict(meta=meta,answers=answers,checksum=sha([meta,answers]),seconds=perf_counter()-start))
        batches[name]=digest(path)
        for base,answer in zip(records,answers,strict=True):
            expected=signatures(base)
            require(set(answer)==set(expected),name+" imza şeması")
            fields=[k for k,v in expected.items() if v!=answer[k]]
            if fields:
                differences.append(dict(batch=name,sentence=base["sentence"],fields=fields))
            totals.update(sentences=1,units=answer["units"],tokens=answer["tokens"],matched=int(not fields))
            totals[name.split("_")[0]]+=1
        tick(f'{name} · {totals["sentences"]}/2497 cümle · {len(differences)} fark · {totals["reused"]} kayıtlı')
    require(exchange(proc,None)=={"clean":True} and proc.wait(timeout=120)==0,"İstemci kapanışı")
    require(len(batches)==51 and totals["sentences"]==2497 and totals["DEV"]==1985 and
            totals["P225"]==512 and totals["matched"]+len(differences)==2497,"Kapsam")
    counts=read(RUN/"sonuclar.json")["evaluation"]["counts"]
    require(counts["sizes"]["all"]==28450 and counts["historical"]==489 and
            counts["states"]["p571"]["correct"]==22021 and counts["blocks"]==27,"P571 dayanağı")
    if not differences:
        require(totals["tokens"]==counts["tokens"],"Token toplamı")
    result=dict(totals=dict(totals),differences=differences,exact=not differences,source=counts,batches=batches)
    save(out/"karsilastirma.json",result)
    return result

def install(out,plan,receipt,tag,zip_hash,items,tick):
    env={k:v for k,v in os.environ.items() if not k.upper().startswith(("PYTHON","PIP_","CONDA","VIRTUAL_ENV"))}
    system=Path(os.environ["SystemRoot"])
    python=Path(sys._base_executable).resolve()
    require(not python.is_relative_to(ROOT) and python.is_file(),"Sistem Python 3.11")
    env["PATH"]=os.pathsep.join(map(str,(python.parent,system/"System32",system)))
    env["PIP_CONFIG_FILE"]=os.devnull
    # Denetim, dışarı aktarılan ZIP'in aynı kur.py kurucusunu çağırır.
    log=out/"kurulum.log"
    with TemporaryDirectory(prefix="tt572-") as name,log.open("ab") as trace:
        base=Path(name).resolve()
        require(not base.is_relative_to(ROOT),"TEMP proje dışında olmalı")
        extract(out/ARCHIVE,base,items)
        py=base/".venv/Scripts/python.exe"
        def invoke(exe,*args):
            return [str(exe),"-I","-B","-u","-X","utf8",*map(str,args)]
        tick("ZIP açıldı. Yeni venv, çevrimdışı kurulum, pip check ve paket özeti")
        subprocess.run(invoke(python,base/"kur.py"),cwd=base,env=env,stdout=trace,stderr=trace,check=True)
        cli=subprocess.check_output(invoke(py,"-m","turktokenizer_p571","--version"),
                                    cwd=base,env=env,stderr=trace)
        require(cli.decode("utf8").strip()==VERSION,"CLI sürümü")
        worker=base/"istemci.py"
        shutil.copyfile(HERE/"istemci.py",worker)
        require(digest(worker)==digest(HERE/"istemci.py"),"İstemci")
        tick("Temiz ortamda P571 motoru, modül yolları ve kayıpsız geri çözüm")
        with subprocess.Popen(invoke(py,worker,ROOT),cwd=base,env=env,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE,stderr=trace,text=True,encoding="utf8") as proc:
            try:
                return compare(proc,out,plan,receipt,tag,zip_hash,tick)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=60)

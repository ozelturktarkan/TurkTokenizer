"""Yalnız sabit listedeki baytları wheel ve çevrimdışı ZIP içine al."""
import base64
import csv
import hashlib
import io
import json
from pathlib import PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
from experiments.p543_kontrollu_a3.dosya import atomic,digest,require,save
from .hazirla import NAME,VERSION,TAG,DIST,WHEEL,ARCHIVE,HERE,ROOT,SHARED

INFO=DIST+".dist-info/"
ENTRY=("__init__.py","__main__.py")
DOCS=("KUR.cmd","kur.py","README.md")
def sha(data):
    return hashlib.sha256(data).hexdigest()

def put(z,name,content,compress=True):
    path=PurePosixPath(name)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in name and
            ":" not in name and name not in z.NameToInfo and name==path.as_posix(),name)
    item=ZipInfo(name,date_time=(2026,1,1,0,0,0))
    item.create_system=3
    item.external_attr=0o100644<<16
    z.writestr(item,content,compress_type=ZIP_DEFLATED if compress else ZIP_STORED,compresslevel=5 if compress else None)

def wheel(path,plan,manifest):
    rows=io.StringIO(newline="")
    writer=csv.writer(rows,lineterminator="\n")
    dest=io.BytesIO()
    with ZipFile(dest,"w") as z:
        def add(name,data):
            put(z,name,data)
            token=base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
            writer.writerow([name,"sha256="+token,len(data)])
        for name in ENTRY:
            add(NAME+"/"+name,(HERE/"yukleyici"/name).read_bytes())
        add(NAME+"/paket.json",manifest.read_bytes())
        for key,h in plan["runtime"]["files"].items():
            data=(ROOT/key).read_bytes()
            require(sha(data)==h,key)
            add(NAME+"/_core/"+key,data)
        add(INFO+"METADATA",("Metadata-Version: 2.1\nName: turktokenizer-p601\n"
            f"Version: {VERSION}\nSummary: TurkTokenizer P601 offline release candidate\n"
            "Requires-Python: >=3.11,<3.12\nRequires-Dist: numpy==1.26.4\nRequires-Dist: scipy==1.14.1\n"
            "Description-Content-Type: text/markdown\n\n").encode()+(HERE/"dagitim/README.md").read_bytes())
        add(INFO+"WHEEL",("Wheel-Version: 1.0\nGenerator: TurkTokenizer-P602\n"
            f"Root-Is-Purelib: true\nTag: {TAG}\n").encode())
        for name in plan["notices"]:
            add(INFO+"bildirimler/"+name,(SHARED/"bildirimler"/name).read_bytes())
        writer.writerow([INFO+"RECORD","",""])
        put(z,INFO+"RECORD",rows.getvalue().encode())
    atomic(path,dest.getvalue())

def bundle(out,plan):
    save(out/"paket.json",plan["runtime"])
    wheel(out/WHEEL,plan,out/"paket.json")
    items={"wheels/"+WHEEL:out/WHEEL,"paket.json":out/"paket.json"}
    items.update({k:HERE/"dagitim"/k for k in DOCS})
    items.update({"bildirimler/"+k:SHARED/"bildirimler"/k for k in plan["notices"]})
    items.update({"wheels/"+k:SHARED/"kaynak_wheels"/k for k in plan["wheels"]})
    hashes={k:digest(f) for k,f in sorted(items.items())}
    sums="".join(f"{h}  {k}\n" for k,h in hashes.items()).encode()
    dest=io.BytesIO()
    with ZipFile(dest,"w") as z:
        for name in hashes:
            payload=items[name].read_bytes()
            require(sha(payload)==hashes[name],name+" · arşiv girdisi")
            put(z,name,payload,not name.endswith(".whl"))
        put(z,"SHA256SUMS.txt",sums)
    archive=out/ARCHIVE
    atomic(archive,dest.getvalue())
    value=digest(archive)
    atomic(out/(ARCHIVE+".sha256"),f"{value}  {ARCHIVE}\n")
    return value,{**hashes,"SHA256SUMS.txt":sha(sums)}

def extract(archive,base,expected):
    # Sadece kendimizin listelediği, doğrulanmış girdileri boş alana yaz.
    with ZipFile(archive) as z:
        require(sorted(z.namelist())==sorted(expected),"ZIP listesi")
        for name,h in expected.items():
            dest=(base/name).resolve()
            require(dest.is_relative_to(base),name)
            data=z.read(name)
            require(sha(data)==h,name)
            dest.parent.mkdir(exist_ok=True,parents=True)
            with dest.open("xb") as f:
                f.write(data)

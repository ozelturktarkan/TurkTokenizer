"""Sadece açık dosya listesinden taşınabilir paket kur ve o ZIP'i yeni bir dizinde doğrula."""
import json
import os
import platform
import shutil
import struct
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from .hazirla import (HERE, ROOT, ARCHIVE, EXE, FOLDER, ENGINE, VERSION, NOTICES, FLAGS, TARGET,
                      atomic, save, read, sha, pack, digest, verify, require, assets, sources,
                      upstream, compile_rust)


def info(path):
    return dict(bytes=path.stat().st_size,sha256=digest(path))


def host_check():
    require(os.name=="nt" and struct.calcsize("P")==8 and platform.machine().lower() in ("amd64","x86_64"),
            "Windows x64 ve 64 bit Python gerekli")
    compiler = subprocess.check_output(["rustc","-vV"],text=True).strip()
    require("host: "+TARGET in compiler,"x64 MSVC rustc gerekli")
    return compiler


def x64(path):
    with path.open("rb") as f:
        require(f.read(2)==b"MZ","Windows uygulaması")
        f.seek(60)
        f.seek(int.from_bytes(f.read(4),"little"))
        require(f.read(6)==b"PE\0\0\x64\x86","Windows x64 PE")
        f.seek(18,1)
        require(f.read(2)==b"\x0b\x02","PE32+")


def build_cmd():
    lines = ["@echo off","setlocal",'cd /d "%~dp0src\\engine" || exit /b 1',
             'if not exist "%~dp0out" mkdir "%~dp0out"',
             'rustc lib.rs '+' '.join(FLAGS)+' -o "%~dp0out\\turktokenizer.exe"',
             "exit /b %ERRORLEVEL%"]
    return ("\r\n".join(lines)+"\r\n").encode("ascii")


def assemble(out,tag,rust,prev,motor,prep,tick):
    compiler=host_check()
    items=assets(rust,prev,motor)
    stage=out/"package"
    build=out/"build"
    rust_files=sources(build,rust,prev,items)
    require(sha(rust_files)==prep["source_tag"] and
            {key:stamp for key,(_,stamp) in items.items()}==prep["assets"],"Hazırlık kaynakları")
    # Yalnız bu dizindeki listedeki girdiler ZIP'e yazılır.
    inventory = {}
    def copy(name,source,stamp):
        require(name not in inventory and "\\" not in name and ":" not in name and
                not name.startswith("/") and ".." not in Path(name).parts,"Paket dosya yolu")
        target=stage/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(verify(source,stamp),target)
        inventory[name]=info(verify(target,stamp))

    def add(name,data):
        target=stage/name
        target.parent.mkdir(exist_ok=True,parents=True)
        atomic(target,data)
        inventory[name]=info(target)

    for name,(path,stamp) in items.items():
        copy(name,path,stamp)
    for name in NOTICES:
        copy(name,upstream(rust,name),rust["source_hashes"][name])
    for name,stamp in rust_files.items():
        copy(ENGINE+"/"+name,build/name,stamp)
    for name in ("README.md","RELEASE_NOTES.md","DEMO.cmd"):
        copy(name,HERE/"dagitim"/name,prep["package"]["dagitim/"+name])
    add("native/build.cmd",build_cmd())
    meta=dict(version=VERSION,platform=TARGET,engine="P601-Rust",vocabulary_size=345127,
              rust_commit=motor["commit"],runtime_python_required=False,
              **{k:motor[k] for k in ("a1_contract_id","models","thresholds","selector","gate","rules")},
              stages=[dict(stage=x["stage"],arm=x["arm"]) for x in motor["policy"]])
    add("VERSION.json",json.dumps(meta,ensure_ascii=False,indent=2)+"\n")
    exe=stage/EXE
    exe.parent.mkdir(exist_ok=True)
    key=sha([tag,compiler,FLAGS,inventory])
    receipt=out/"derleme.json"
    cached=read(receipt) if receipt.is_file() else {}
    if cached.get("key")==key and exe.is_file() and digest(exe)==cached["binary"]:
        tick("Doğrulanmış Rust derlemesi kullanılıyor")
    else:
        tick("Rust x64 derleniyor · bu adım birkaç dakika sürebilir")
        compile_rust(stage/ENGINE,exe,out/"rustc.log")
        x64(exe)
        save(receipt,dict(key=key,binary=digest(exe),rustc=compiler,flags=FLAGS))
    x64(exe)
    inventory[EXE]=info(exe)
    manifest=dict(version=VERSION,platform=TARGET,files=inventory.copy())
    add("PACKAGE-MANIFEST.json",json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    require(len(inventory)==105 and not any(x.startswith(("experiments/","runs/")) for x in inventory),
            "Paket kapsamı")
    # Bilinen geliştirme yollarının dağıtıma sızmasını engelle.
    forbidden=[str(ROOT),str(Path.home()),str(Path(rust["local_package"]))]
    needles=[s.encode(enc) for f in forbidden for s in (f,f.replace("\\","/"),f.replace("\\","\\\\"))
             for enc in ("utf8","utf-16-le")]
    for name in inventory:
        data=(stage/name).read_bytes()
        require(not any(n in data for n in needles),name+" · yerel dosya yolu")
    tick(f"ZIP · {len(inventory)} dosya · 27 çalışma dosyası ve Rust kaynakları")
    archive=out/ARCHIVE
    temp=out/(ARCHIVE+".tmp")
    with ZipFile(temp,"w",compression=ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted(inventory):
            z.write(stage/name,FOLDER+"/"+name)
    temp.replace(archive)
    summary=dict(archive=ARCHIVE,**info(archive),version=VERSION,platform=TARGET,compiler=compiler,
                 executable=inventory[EXE],source_tag=sha(rust_files),inventory=inventory)
    atomic(out/(ARCHIVE+".sha256"),summary["sha256"]+"  "+ARCHIVE+"\n")
    save(out/"paket.json",summary)
    return summary


def safe_env(temp):
    system=Path(os.environ["SystemRoot"])
    return {"SystemRoot":str(system),"WINDIR":str(system),"PATH":os.pathsep.join([str(system/"System32"),str(system)]),
            "TEMP":str(temp),"TMP":str(temp),"USERPROFILE":str(temp),"LOCALAPPDATA":str(temp),
            "APPDATA":str(temp),"TURKTOKENIZER_LOOKUP_INDEX":str(temp/"missing-index.bin")}


@contextmanager
def installed(out,summary):
    base=Path(tempfile.gettempdir()).resolve()
    require(not base.is_relative_to(ROOT.resolve()),"TEMP dizini projenin dışında olmalı")
    with tempfile.TemporaryDirectory(prefix="P607 Türkçe ",dir=base,ignore_cleanup_errors=True) as tmp:
        temp=Path(tmp)
        root=temp/FOLDER
        cwd=temp/"Boş çalışma"
        cwd.mkdir()
        wanted=summary["inventory"]
        archive=verify(out/ARCHIVE,summary["sha256"])
        with ZipFile(archive) as z:
            names=[FOLDER+"/"+k for k in sorted(wanted)]
            require(z.namelist()==names and len(names)==len(set(x.casefold() for x in names)),"ZIP kapsamı")
            for name,meta in wanted.items():
                item=z.getinfo(FOLDER+"/"+name)
                dest=root/name
                require(dest.resolve().is_relative_to(root.resolve()) and item.file_size==meta["bytes"],
                        "ZIP yolu ve boyutu")
                dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(item) as src,dest.open("xb") as dst:
                    shutil.copyfileobj(src,dst)
                verify(dest,meta["sha256"])
        files={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
        require(files==wanted.keys() and not any(Path(x).suffix.lower() in
                (".py",".pyd",".whl",".pdb",".dll",".gz") for x in files),"İzinli dağıtım dosyaları")
        manifest=read(root/"PACKAGE-MANIFEST.json")
        require(manifest["version"]==VERSION and manifest["platform"]==TARGET
                and manifest["files"]=={k:v for k,v in wanted.items() if k!="PACKAGE-MANIFEST.json"},
                "İç dosya listesi")
        x64(root/EXE)
        yield root,cwd,safe_env(cwd)
        for name,meta in wanted.items():
            verify(root/name,meta["sha256"])
        require(files=={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()},
                "Paket içinde dosya değişimi")

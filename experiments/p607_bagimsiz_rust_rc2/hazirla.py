"""P606 makbuzundan ve sabit P603 kaynaklarından bağımsız Rust ağacı."""
import os
import shutil
import subprocess
from pathlib import Path

from experiments.p604_rust_uc_kol.hazirla import (
    ROOT, P603, P81, P111, PANELS, SEALS, patch, digest, pack, read, require, sha, verify,
)
from experiments.p604_rust_uc_kol.run import atomic, save
from experiments.p606_rust_baglam import hazirla as previous

HERE = Path(__file__).resolve().parent
P606 = previous.HERE
UPSTREAM = "d885d1c4624af3a44574e7716017e564f04b9b55eb6e14b346ee80a10dba1d5f"
VERSION = "v0.2.0-rc.2"
FOLDER = "TurkTokenizer-" + VERSION + "-windows-x64-rust"
ARCHIVE = FOLDER + ".zip"
EXE = "bin/turktokenizer.exe"
ENGINE = "native/src/engine"
TARGET = "x86_64-pc-windows-msvc"
MODE = dict(training_applied=False, calibration_applied=False, thresholds_changed=False,
            sealed_test_used=False, independent_result=False, production_changed=False,
            development_only=True, published=False)
AUX = {P111:"data/codec/lookup-index.bin", "experiments/P84-20260916/data/bpe.bin":"data/bpe.bin",
       "experiments/P128-20260924/data/frames.json":"data/frames.json"}
NOTICES = ("AUTHORS.md","LICENSE","NOTICE","THIRD_PARTY_NOTICES.md","licenses/THIRD-PARTY-NOTICES.md",
           "licenses/data/FrameNet-LICENSE.txt","licenses/data/FrameNet-README.md",
           "licenses/data/Zemberek-LICENSE","licenses/data/ngram/LICENSE.txt","registry/native-records.json")
FLAGS=["--edition=2021","--crate-name","turktokenizer","--target",TARGET,
       "--cfg","lookup_index","--cfg","suffix_plan","--cfg","allowed_rules","--cfg","transition_keys",
       "-C","panic=abort","-C","opt-level=2","-C","codegen-units=8","-C","target-feature=+crt-static",
       "-C","debuginfo=0","-C","strip=debuginfo"]


def inputs():
    review=read(verify(P606/"kosu_inceleme_makbuzu.json",UPSTREAM))
    report=read(verify(P606/"kosu_incelemesi.json",review["outputs"][(P606/"kosu_incelemesi.json").relative_to(ROOT).as_posix()]))
    prev=P606/"runs"/review["run"]
    receipt=read(verify(prev/"receipt.json",review["receipt_sha256"]))
    prep=read(verify(P606/"preparation.json",review["preparation_sha256"]))
    for path,h in prep["package"].items():
        verify(P606/path,h)
    for owner in (previous.base.HERE,previous.prior.HERE):
        seal=previous.prior.SEAL_604 if owner==previous.base.HERE else previous.SEAL_605
        prior=read(verify(owner/"kosu_inceleme_makbuzu.json",seal))
        for path,h in read(verify(owner/"preparation.json",prior["preparation_sha256"]))["package"].items():
            verify(owner/path,h)
    for name,h in receipt["outputs"].items():
        verify(prev/name,h)
    motor=read(prev/"motor.json")
    ref=read(prev/"sonuclar.json")
    src,plan=previous.base.sources()
    require(sha(prep)==receipt["tag"]==motor["preparation"]==ref["tag"]==review["preparation_tag"]
            and receipt["passed"] and ref["passed"] and ref["structural_match"] and ref["scores_close"]
            and report["ready_for_packaging"] and motor["controls_passed"]
            and motor["models"]==src["python"]["models"] and motor["thresholds"]==prep["thresholds"]
            and motor["a1_contract_id"]==plan["a1_contract_id"] and motor["commit"]==plan["rust_commit"]
            and motor["policy"]==plan["required"]["stages"] and plan["vocabulary_size"]==345127,
            "P606 sözleşmesi")
    verify(ROOT/"releases/p21-stable/lock.json",src["python"]["p21_lock_sha256"])
    return src,prev,motor,ref


def assets(rust,prev,motor):
    items={}
    for k,v in rust["resources"].items():
        if k.startswith(P81+"/"):
            rel="data/"+k[len(P81)+1:]
        elif k in AUX:
            rel=AUX[k]
        else:
            continue
        items[rel]=(Path(rust["local_package"])/k,v["sha256"])
    require(len(items)==19 and set(AUX.values())<=items.keys(),"P81, P111, P84, P128")
    for name,stamp in motor["assets"].items():
        require(Path(name).name==name and name.endswith((".bin",".json")),"P606 model yolu")
        items["models/"+name]=(prev/"models"/name,stamp)
    require(len(items)==27,"27 çalışma dosyası")
    return dict(sorted(items.items()))


def upstream(rust,name):
    return verify(P603/"rust_kaynak"/name,rust["source_hashes"][name])


def write(path,code):
    path.write_text(code,encoding="utf8",newline="\n")


def sources(folder,rust,prev,items):
    # P606 ile aynı katmanları temiz kopyada tekrar kur. Eski derleme dizininden kod içe aktarılmaz.
    previous.overlay(folder,rust)
    expected={p.name for p in (prev/"build").glob("*.rs")}
    require(expected=={p.name for p in folder.glob("*.rs")},"P606 kaynak dosyaları")
    for f in folder.glob("*.rs"):
        verify(f,digest(prev/"build"/f.name))
    lib=folder/"lib.rs"
    code=patch(lib.read_text("utf8"),'include!("entry.rs");','''extern crate self as p82;
mod binding;
mod bpe;
mod legacy;
mod assets;
mod app;
fn main() -> std::io::Result<()> { app::run() }''')
    write(lib,code)
    three=folder/"three.rs"
    write(three,three.read_text("utf8")+"""
impl Engine {
    pub fn decode_ids(&mut self, ids: &[u32]) -> io::Result<String> {
        self.rt.decode(ids)
    }
}
""")
    index=folder/"lookup_index.rs"
    code=patch(index.read_text("utf8"),
      'let index=std::env::var_os("TURKTOKENIZER_LOOKUP_INDEX").ok_or_else(||io::Error::other("P111 lookup index path required"))?;',
      'let index=path.with_file_name("lookup-index.bin");')
    code=patch(code,'option_env!("P111_LOOKUP_SHA256").ok_or_else(||io::Error::other("index SHA contract missing at build"))?',
               'crate::assets::INDEX_SHA')
    write(index,code)
    old=upstream(rust,"native/src/main.rs").read_text("utf-8-sig")
    old=old[old.index("use std::{"):old.index("fn main()")]
    old=patch(old,"fn run(","pub fn run(")
    old=patch(old,"io::{self,BufRead,Write}","io")
    write(folder/"legacy.rs","// Adapted from the v0.1.0-rc.1 JSON interface.\nuse crate::{binding,bpe};\n"+old)
    for f in ("binding.rs","bpe.rs"):
        shutil.copyfile(upstream(rust,"native/src/"+f),folder/f)
    shutil.copyfile(HERE/"rust/app.rs",folder/"app.rs")
    lines=[f'pub const VERSION:&str="{VERSION}";',
           f'pub const INDEX_SHA:&str="{items[AUX[P111]][1]}";',
           'pub const FILES:&[(&str,&str)]=&[']
    lines.extend(f'("{k}","{stamp}"),' for k,(_,stamp) in items.items())
    write(folder/"assets.rs","\n".join([*lines,"];\n"]))
    # main.rs ve entry.rs önceki test sürücüleridir. Dağıtıma ve derlemeye girmez.
    return {p.name:digest(p) for p in sorted(folder.glob("*.rs"))
            if p.name not in {"entry.rs","main.rs"}}


def compile_rust(folder,dest,log,*,metadata=False):
    compiler=shutil.which("rustc")
    require(compiler,"rustc bulunamadı")
    args=[compiler,"lib.rs",*FLAGS,"--remap-path-prefix="+str(folder)+"=native/src/engine"]
    if metadata:
        args+=["--emit=metadata"]
    args+=["-o",str(dest)]
    env=dict(os.environ)
    env.pop("P111_LOOKUP_SHA256",None)
    env.pop("TURKTOKENIZER_LOOKUP_INDEX",None)
    with log.open("wb") as f:
        proc=subprocess.run(args,env=env,cwd=folder,stdout=f,stderr=subprocess.STDOUT)
    if proc.returncode:
        details=log.read_text("utf8",errors="replace")
        raise RuntimeError("Rust derleme kaydı · "+str(log)+"\n"+details[:2100]+"\n"+details[-850:])
    require(dest.is_file(),"Rust çıktı dosyası")

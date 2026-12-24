import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p77_support import *
from p77_data import table
import sqlite3,pickle
def metadata():
 manifest=read(P70/"data/manifest.json");assert sha(P70/"data/tables.sqlite3")==manifest["binary_sha256"]
 db=sqlite3.connect((P70/"data/tables.sqlite3").as_uri()+"?mode=ro",uri=True)
 db.execute("PRAGMA query_only=ON");db.execute("PRAGMA cache_size=-512");db.execute("PRAGMA mmap_size=0")
 value=pickle.loads(db.execute("SELECT payload FROM records WHERE table_name='metadata' AND key='provider_small'").fetchone()[0]);db.close()
 return value
def main():
 old=verify_old();p=metadata()
 licenses={rid+"\0"+base+"\0"+out:b"" for rid,pairs in p["licenses"].items() for base,out in pairs}
 compounds={key:b"" for key in p["compounds"]}
 assert all("\0" not in x for rid,pairs in p["licenses"].items() for pair in pairs for x in (rid,*pair))
 assert all("\0" not in k for k in compounds)
 table(BASE/"data/compound-ids.bin",compounds);table(BASE/"data/surface-licenses.bin",licenses)
 flags=int("closed_class" in p["flags"])|int("imperative" in p["flags"])*2
 with (BASE/"data/surface-flags.bin").open("xb") as f:f.write(b"P77FLG1\0"+uint(flags))
 sources=read(P75/"data/a1-remaining-inventory.json")["source_sha256"]
 for name,h in sources.items():assert sha(SOURCE/name)==h,name
 from analyzer_s05 import DIM_STEMS
 from r5.engine import DERIV_CLASSES
 write(BASE/"data/build.json",dict(stage="P77",source_image_sha256=sha(P70/"data/tables.sqlite3"),provider_flags=sorted(p["flags"]),
  compiled_flags=flags,compound_ids=len(compounds),license_pairs=len(licenses),licensed_records=sum(bool(v) for v in p["licenses"].values()),
  diminutive_stems=sorted([a,b,c] for (a,b),c in DIM_STEMS.items()),derivation_classes=sorted(DERIV_CLASSES),
  source_sha256=sources,protected_files=old,shared_lexicon_manifest_sha256=sha(P76/"data/build.json"),
  sources="Frozen P70 provider_small, unchanged P21 effective super chains; no new lexical licenses or rules",
  native_data_bytes=sum(q.stat().st_size for q in (BASE/"data").glob("*.bin")),
  files_sha256={q.name:sha(q) for q in (BASE/"data").glob("*.bin")}))
 print("SURFACE DATA PASS",len(compounds),len(licenses),"flags",flags,flush=True)
if __name__=="__main__":main()
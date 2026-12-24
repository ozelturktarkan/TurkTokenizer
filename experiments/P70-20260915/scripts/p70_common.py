"""Shared P70 paths, V-only writes, validation helpers."""
import os,sys,json,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
PRIOR=BASE.parent/"P69-20260915"
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"))
sys.path[:0]=[str(SOURCE),str(SOURCE/"training_controls/architecture_p60")]
from p60_support import corpus,reference_rows,object_digest,memory,Trace,ORDINALS
from p59_support import CASES
def digest(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def inside(p):return isinstance(p,int) or Path(os.fsdecode(p)).resolve().is_relative_to(BASE)
def audit(event,args):
    if event in ("socket.connect","socket.getaddrinfo"):raise RuntimeError("P70_NO_NETWORK")
    if event=="open":
        p,m,f=args
        if ((m and any(x in m for x in "wax+")) or f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC)) and not inside(p):raise RuntimeError("P70_WRITE_OUTSIDE_V:"+str(p))
    if event in ("os.mkdir","os.remove","os.rmdir") and not inside(args[0]):raise RuntimeError("P70_MUTATION_OUTSIDE_V")
    if event=="os.rename" and not all(inside(p) for p in args[:2]):raise RuntimeError("P70_RENAME_OUTSIDE_V")
sys.addaudithook(audit)
def timed_docs():
    all_docs=corpus()
    chosen=[d["id"] for d in read(SOURCE/"results_architecture_p56/p55-inputs.json") if d["ordinal"] in ORDINALS]
    reviews=[d for d in all_docs if d["corpus"]=="p56"]
    chosen += [reviews[i*len(reviews)//128]["id"] for i in range(128)]
    index={d["id"]:d for d in all_docs}
    return [index[key] for key in chosen]
def verify_sources():
    p=read(BASE/"source-protection.json")
    for name,sha in p["c_source"].items():assert digest(SOURCE/name)==sha,name
    for name,sha in p["p69"].items():assert digest(PRIOR/name)==sha,name
    return p


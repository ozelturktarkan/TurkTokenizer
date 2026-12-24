import sys,ast,json,hashlib
from pathlib import Path
b=Path(__file__).resolve().parents[1];p77=b.parent/"P77-20260915"
for q in (p77/"src").glob("*.rs"):(b/"src"/q.name).write_bytes(q.read_bytes())
s=(p77/"scripts/p77_support.py").read_text()
s=s.replace('P76=BASE.parent/"P76-20260915"','P76=BASE.parent/"P76-20260915";P77=BASE.parent/"P77-20260915"')
s=s.replace('("P76",P76,"files_sha256")','("P76",P76,"files_sha256"),("P77",P77,"files_sha256")')
s=s.replace('from p77_data','from p78_data').replace("a1_surface_v1.exe","a1_rules_v1.exe").replace('str(BASE/"data")]','str(P77/"data"),str(BASE/"data")]').replace('P77A23v1','P78A23v1')
(b/"scripts/p78_support.py").write_text(s,encoding="utf8")
s=(p77/"scripts/p77_data.py").read_text().replace('p77_support','p78_support')
(b/"scripts/p78_data.py").write_text(s,encoding="utf8")
s=(p77/"scripts/bridge.py").read_text().replace('from p77_support','from p78_support')
(b/"scripts/bridge_previous.py").write_text(s,encoding="utf8")
sys.path.insert(0,str(b/"scripts"))
from p78_support import *
from p78_data import table
import sqlite3,pickle
assert sha(P70/"data/tables.sqlite3")==read(P70/"data/manifest.json")["binary_sha256"]
db=sqlite3.connect((P70/"data/tables.sqlite3").as_uri()+"?mode=ro",uri=True)
db.execute("PRAGMA query_only=ON");db.execute("PRAGMA cache_size=-512");db.execute("PRAGMA mmap_size=0")
p=pickle.loads(db.execute("SELECT payload FROM records WHERE table_name='metadata' AND key='provider_small'").fetchone()[0]);db.close()
fields={k:dict(type=type(v).__name__,size=len(v) if hasattr(v,"__len__") else None,value=v if isinstance(v,(str,bool,int,type(None))) else None) for k,v in p.items()}
write(b/"data/provider-shape.json",fields)
old=read(p77/"reporting/next-a1-slice-complete.json")
methods=[]
for g in old["next_method_chains"]:
 tree=ast.parse((SOURCE/g["source"]).read_text(encoding="utf8"))
 wanted={x["name"] for x in g["methods"]}
 for c in tree.body:
  if isinstance(c,ast.ClassDef) and c.name==g["owner"].split(".")[-1]:
   for f in c.body:
    if isinstance(f,ast.FunctionDef) and f.name in wanted:methods.append("# "+g["owner"]+"."+f.name+"\n"+ast.get_source_segment((SOURCE/g["source"]).read_text(encoding="utf8"),f))
(b/"data/effective-methods.txt").write_text("\n\n".join(methods),encoding="utf8")
def primitive(v):
 if isinstance(v,(set,frozenset)):return {"$set":sorted(v)}
 if isinstance(v,dict):return {k:primitive(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [primitive(x) for x in v]
 if isinstance(v,(str,int,bool,float,type(None))):return v
 raise TypeError(type(v))
wanted=["rows","by_class","flags","licenses","reciprocals","causatives","pronunciation_sources","p1_circumflex","p1_pronunciation","_allow_repeated"]
write(b/"data/reference-small.json",{k:primitive(p[k]) for k in wanted})
write(b/"data/setup.json",dict(source_image_sha256=sha(P70/"data/tables.sqlite3"),prior_receipt_sha256=sha(p77/"release-receipt.json"),protected_files=verify_old(),source_sha256=old["sources_sha256"]))
print(json.dumps(dict(provider_fields=fields,rows=len(p["rows"]),by_class={k:len(v) for k,v in p["by_class"].items()}),ensure_ascii=False,indent=2))
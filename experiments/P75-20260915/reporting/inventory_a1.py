import sys,inspect,hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p75_support import SOURCE,sha,write
from typed_candidates_p21 import Analyzer
rows=[];sources={};method_names=set()
for cls in Analyzer.__mro__:
 if cls is object:continue
 source=Path(inspect.getsourcefile(cls)).resolve();name=source.relative_to(SOURCE).as_posix();sources[name]=sha(source)
 methods=[]
 for method,fn in cls.__dict__.items():
  if not inspect.isfunction(fn):continue
  lines,start=inspect.getsourcelines(fn)
  methods.append(dict(name=method,line=start,lines=len(lines),body_sha256=hashlib.sha256("".join(lines).encode()).hexdigest()))
  method_names.add(method)
 rows.append(dict(owner=cls.__module__+"."+cls.__name__,source=name,methods=methods))
resolved={}
for name in sorted(method_names):
 fn=getattr(Analyzer,name)
 resolved[name]=dict(owner=fn.__module__+"."+fn.__qualname__,source=Path(inspect.getsourcefile(fn)).resolve().relative_to(SOURCE).as_posix(),line=inspect.getsourcelines(fn)[1])
write(BASE/"data/a1-remaining-inventory.json",dict(scope="Read-only source map for the remaining frozen A1 execution port; no analyzer instance constructed, no rules/models changed.",
 hierarchy=rows,resolved_methods=resolved,source_sha256=sources,classes=len(rows),method_bodies=sum(len(r["methods"]) for r in rows),
 method_body_lines=sum(m["lines"] for r in rows for m in r["methods"]),test_or_training_used=False))
print(json.dumps(dict(classes=len(rows),method_bodies=sum(len(r["methods"]) for r in rows),method_body_lines=sum(m["lines"] for r in rows for m in r["methods"]),sources=len(sources)),indent=2))

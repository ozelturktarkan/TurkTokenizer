"""P70 process memory floor and retained-object diagnosis; no allocator trim."""
import ctypes
from ctypes import wintypes
import sys, os, json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"))
class Counters(ctypes.Structure):
    _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ["PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage"]]
def memory(label):
    k=ctypes.WinDLL("kernel32",use_last_error=True);k.GetCurrentProcess.restype=wintypes.HANDLE
    k.K32GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
    c=Counters();c.cb=ctypes.sizeof(c)
    if not k.K32GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(c),c.cb):raise ctypes.WinError(ctypes.get_last_error())
    row=dict(stage=label,rss_mib=c.WorkingSetSize/2**20,private_mib=c.PagefileUsage/2**20,peak_rss_mib=c.PeakWorkingSetSize/2**20)
    print(json.dumps(row),flush=True);return row
def audit(event,args):
    if event in ("socket.connect","socket.getaddrinfo"):raise RuntimeError("P70_NO_NETWORK")
    if event=="open":
        p,m,f=args
        if ((m and any(x in m for x in "wax+")) or f & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC)) and not isinstance(p,int) and not Path(os.fsdecode(p)).resolve().is_relative_to(BASE):raise RuntimeError("P70_WRITE_OUTSIDE_V")
sys.addaudithook(audit)
def write(name,v):
    with (BASE/"results"/name).open("x",encoding="utf8") as f:json.dump(v,f,ensure_ascii=False,indent=2)
rows=[memory("python_with_measurement_stdlib")]
sys.path.insert(0,str(SOURCE/".deps-s06"))
import numpy as np
rows.append(memory("numpy_imported_no_tokenizer"))
if sys.argv[-1]=="floor":
    write("memory-floor.json",dict(environment=dict(python=sys.version,numpy=np.__version__,numpy_source=np.__file__),memory=rows,no_trim=True,scope="Fresh Python process plus measurement stdlib. No tokenizer, no corpus; not an absolute interpreter minimum."))
    raise SystemExit
sys.path.insert(0,str(SOURCE))
import optimized_p68
rows.append(memory("runtime_modules_imported"))
model=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
rows.append(memory("model_loaded_no_corpus"))
result=model.analyze_sentence("Çocuklar evlerimizden çıktılar. Ankara’ya gittiler.")
assert model.decode(result["input_ids"])==result["raw"]
rows.append(memory("one_sentence"))
# Traverse instance data, excluding global modules, classes, functions and code.
import gc,types
def graph(obj):
    seen=set();stack=[obj];size=0;counts={}
    while stack:
        v=stack.pop()
        if id(v) in seen or isinstance(v,(type,types.FunctionType,types.ModuleType,types.MethodType,types.CodeType)):continue
        seen.add(id(v));n=sys.getsizeof(v);size+=n;name=type(v).__name__;counts[name]=counts.get(name,0)+n
        if isinstance(v,dict):stack.extend(v.keys());stack.extend(v.values())
        elif isinstance(v,(list,tuple,set,frozenset)):stack.extend(v)
        elif hasattr(v,"__dict__") and not callable(v):stack.append(vars(v))
    return dict(bytes=size,mib=size/2**20,objects=len(seen),types_bytes=dict(sorted(counts.items(),key=lambda x:-x[1])[:10]))
engine=model._engine;provider=model._provider._provider
groups={"codec":engine.codec,"provider":provider,"ranker":engine.ranker,"gate":engine.gate}
graphs={n:graph(v) for n,v in groups.items()}
fields={n:graph(v) for n,v in vars(provider).items() if not callable(v)}
lexical={n:graph(v) for n,v in vars(provider.lexicon).items() if not callable(v)}
report=dict(memory=rows,graphs=graphs,provider_fields=fields,lexicon_fields=lexical,
    runtime=model.info(),numpy=dict(dtype=str(engine.ranker.weights.dtype),bytes=engine.ranker.weights.nbytes,shape=engine.ranker.weights.shape),
    graph_scope="Reachable Python data per root; overlaps exist. Graph walk follows instance dictionaries but excludes class/function/module/code; opaque native allocations excluded. Do not sum these into RSS.",
    no_trim=True)
write("memory-components.json",report)
print(json.dumps(dict(groups=graphs,provider_fields={n:v["mib"] for n,v in sorted(fields.items(),key=lambda x:-x[1]["bytes"])},lexicon_fields={n:v["mib"] for n,v in lexical.items()})),flush=True)
assert model.verify_integrity();model.close()


from common import *
import ctypes,statistics
class PMC(ctypes.Structure):
 _fields_=[("cb",ctypes.c_ulong),("PageFaultCount",ctypes.c_ulong),("PeakWorkingSetSize",ctypes.c_size_t),("WorkingSetSize",ctypes.c_size_t),("QuotaPeakPagedPoolUsage",ctypes.c_size_t),("QuotaPagedPoolUsage",ctypes.c_size_t),("QuotaPeakNonPagedPoolUsage",ctypes.c_size_t),("QuotaNonPagedPoolUsage",ctypes.c_size_t),("PagefileUsage",ctypes.c_size_t),("PeakPagefileUsage",ctypes.c_size_t)]
def memory(pid=None):
 kernel=ctypes.windll.kernel32;kernel.GetCurrentProcess.restype=ctypes.c_void_p;kernel.OpenProcess.restype=ctypes.c_void_p
 handle=kernel.GetCurrentProcess() if pid is None else kernel.OpenProcess(0x1010,False,pid)
 if not handle:raise ctypes.WinError()
 pm=PMC();pm.cb=ctypes.sizeof(pm)
 try:
  assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(handle),ctypes.byref(pm),pm.cb)
  return dict(rss_mib=pm.WorkingSetSize/2**20,peak_rss_mib=pm.PeakWorkingSetSize/2**20)
 finally:
  if pid is not None:kernel.CloseHandle(ctypes.c_void_p(handle))
def worker(arm,run):
 task=read(P80/"data/task-eval.json")[:14];start=time.perf_counter()
 if arm=="p83":
  native=Native();empty=wire([], (BASE/"data/kinds.bin").read_bytes()).hex();assert native.call("decode",wire=empty)==""
  load=time.perf_counter()-start
 else:
  from tokenizers import Tokenizer
  native=Tokenizer.from_file(str(ROOT/"results_architecture_p56/bpe32k.json"));load=time.perf_counter()-start
 def phase():
  elapsed=internal=packing=0.;positions=0
  for d in task:
   t=time.perf_counter()
   if arm=="p83":
    r=native.call("encode",text=d["text"]);elapsed+=time.perf_counter()-t
    internal+=r["p82_seconds"];packing+=r["pack_seconds"];positions+=r["positions"]
    assert native.call("decode",wire=r["wire"])==d["text"]
   else:
    ids=native.encode(d["text"],add_special_tokens=False).ids;elapsed+=time.perf_counter()-t;positions+=len(ids)
    assert native.decode(ids,skip_special_tokens=False)==d["text"]
  return dict(seconds=elapsed,positions=positions,p82_internal_seconds=internal,packing_internal_seconds=packing)
 first=phase();memfirst=memory(native.p.pid if arm=="p83" else None);warm=[phase(),phase()];memwarm=memory(native.p.pid if arm=="p83" else None)
 if arm=="p83":native.close()
 r=dict(arm=arm,run=run,load_seconds=load,first14=first,warm14=warm,memory_first=memfirst,memory_warm=memwarm,documents=[d["id"] for d in task],
        scope="P83 standalone Rust subprocess only; JSONL transport included" if arm=="p83" else "Rust tokenizers library in Python process; Python included",
        os_file_cache_flushed=False,roundtrips=42)
 write(BASE/"results"/f"tokenizer-{arm}-{run}.json",r);print(json.dumps(r),flush=True)
def main():
 for run,arms in enumerate([["p83","bpe"],["bpe","p83"],["p83","bpe"]]):
  for arm in arms:subprocess.run([sys.executable,"-B",__file__,arm,str(run)],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=="__main__":
 if len(sys.argv)>1:worker(sys.argv[1],int(sys.argv[2]))
 else:main()

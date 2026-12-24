import sys,time,ctypes,statistics,gc
from ctypes import wintypes
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
from helpers import words
import optimized_p68
class FileTime(ctypes.Structure):
 _fields_=[("low",wintypes.DWORD),("high",wintypes.DWORD)]
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(FileTime)]*4)]
kernel.GetProcessTimes.restype=wintypes.BOOL
def child_cpu(c):
 values=[FileTime() for _ in range(4)]
 if not kernel.GetProcessTimes(wintypes.HANDLE(int(c.process._handle)),*[ctypes.byref(v) for v in values]):
  raise ctypes.WinError(ctypes.get_last_error())
 return sum(((v.high<<32)|v.low) for v in values[2:])/10_000_000
def benchmark():
 verify_protocol()
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));p=m._provider._provider;c=Client()
 inputs=words();expected={}
 for raw in inputs:
  p._cache.clear();expected[raw]=p.analyze(raw);actual,_=c.search(raw);identical(actual,expected[raw],"benchmark warm")
 rows=[]
 # Reuse prior helper inputs. No tuning on the timed measurements; alternate order.
 for cycle in range(1,6):
  for kind in (["python_reference","rust_native"] if cycle%2 else ["rust_native","python_reference"]):
   gc.collect();results=[];native_before=child_cpu(c);cpu_before=time.process_time();wall_before=time.perf_counter()
   for repeat in range(2):
    for raw in inputs:
     if kind=="python_reference":
      p._cache.clear();result=p.analyze(raw)
     else:result,_=c.search(raw)
     results.append((raw,result))
   wall=time.perf_counter()-wall_before;adapter_cpu=time.process_time()-cpu_before;native_cpu=child_cpu(c)-native_before
   # Compare outside the timed region, including float bit patterns.
   for raw,result in results:identical(result,expected[raw],"benchmark output")
   row=dict(cycle=cycle,implementation=kind,word_calls=len(results),wall_seconds=wall,
    python_process_cpu_seconds=adapter_cpu,native_child_cpu_seconds=native_cpu,total_cpu_seconds=adapter_cpu+native_cpu)
   rows.append(row);print("BENCH",cycle,kind,"wall",round(wall,4),"CPU",round(row["total_cpu_seconds"],4),flush=True)
   del results
 median={kind:{key:statistics.median(r[key] for r in rows if r["implementation"]==kind)
  for key in ["wall_seconds","total_cpu_seconds","python_process_cpu_seconds","native_child_cpu_seconds"]} for kind in ["python_reference","rust_native"]}
 ratios={key:median["python_reference"][key]/median["rust_native"][key] for key in ["wall_seconds","total_cpu_seconds"]}
 assert m.verify_integrity();m.close()
 write(BASE/"results/performance-v1.json",dict(status="PASS",component="Uncached word morphology analyze only; 64 existing helper words x2 per sample, 5 alternating paired samples, warmed processes; reference is optimized_p68 with its compiled transition helper.",
  excludes="Model load, cold disk reads, A3/A2 scoring, candidate projection, sentence assembly and whole tokenizer latency. Rust measurement includes pipe transport, JSON parse, counters and Python adapter CPU. Equality checks and GC collection occur outside timing.",
  reference_analysis_cache_cleared_each_word=True,native_analysis_cache=False,all_outputs_exact=True,rows=rows,median=median,reference_over_native=ratios,
  words_sha256=hashlib.sha256(json.dumps(inputs,ensure_ascii=False).encode()).hexdigest(),weights_unchanged_sha256=sha(P71/"data/weights-f32.bin"),memory=c.close(),not_whole_tokenizer_benchmark=True,no_working_set_trim=True))
 print("BENCHMARK PASS",ratios,flush=True)
if __name__=="__main__":benchmark()

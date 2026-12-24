import sys,time,ctypes
from ctypes import wintypes
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
from client import Client
# Read-only Windows process/module inventory rooted at the native application.
class ProcessEntry(ctypes.Structure):
 _fields_=[("dwSize",wintypes.DWORD),("cntUsage",wintypes.DWORD),("pid",wintypes.DWORD),("heap",ctypes.c_size_t),("module",wintypes.DWORD),("threads",wintypes.DWORD),("parent",wintypes.DWORD),("priority",wintypes.LONG),("flags",wintypes.DWORD),("exe",wintypes.WCHAR*260)]
class ModuleEntry(ctypes.Structure):
 _fields_=[("dwSize",wintypes.DWORD),("module",wintypes.DWORD),("pid",wintypes.DWORD),("globalUsage",wintypes.DWORD),("usage",wintypes.DWORD),("base",ctypes.c_void_p),("size",wintypes.DWORD),("handle",wintypes.HMODULE),("name",wintypes.WCHAR*256),("path",wintypes.WCHAR*260)]
k=ctypes.WinDLL("kernel32",use_last_error=True)
k.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD];k.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
k.CloseHandle.argtypes=[wintypes.HANDLE]
k.Process32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(ProcessEntry)];k.Process32NextW.argtypes=k.Process32FirstW.argtypes
k.Module32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(ModuleEntry)];k.Module32NextW.argtypes=k.Module32FirstW.argtypes
def inventory(pid):
 h=k.CreateToolhelp32Snapshot(2,0);rows=[]
 try:
  e=ProcessEntry();e.dwSize=ctypes.sizeof(e);ok=k.Process32FirstW(h,ctypes.byref(e))
  while ok:rows.append(dict(pid=e.pid,parent=e.parent,exe=e.exe));ok=k.Process32NextW(h,ctypes.byref(e))
 finally:k.CloseHandle(h)
 selected={pid}
 while True:
  children={r["pid"] for r in rows if r["parent"] in selected}
  if children<=selected:break
  selected|=children
 processes=[r for r in rows if r["pid"] in selected];modules=[]
 h=k.CreateToolhelp32Snapshot(0x8|0x10,pid)
 if h==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
 try:
  e=ModuleEntry();e.dwSize=ctypes.sizeof(e);ok=k.Module32FirstW(h,ctypes.byref(e))
  while ok:modules.append(e.name);ok=k.Module32NextW(h,ctypes.byref(e))
 finally:k.CloseHandle(h)
 assert len(processes)==1,processes
 assert not any("python" in name.lower() for name in modules),modules
 return dict(processes=processes,modules=modules,python_processes=0,python_dlls=0)
def run(label,trial,cache_bytes=8388608):
 documents=read(P80/"data/p55-inputs.json");ordinals=read(P80/"data/resource-audit-plan.json")["ordinals"];docs=[d for d in documents if d["ordinal"] in ordinals];assert len(docs)==14
 c=Client(label,cache_bytes);phases=[];start=time.perf_counter()
 try:
  proof=inventory(c.p.pid)
  for repeat in range(3):
   times=[]
   for d in docs:
    t=time.perf_counter();ids=c.call("encode",text=d["text"]);dt=time.perf_counter()-t
    assert ids==d["p21_ids"] and c.call("decode",ids=ids)==d["text"]
    times.append(dict(id=d["id"],seconds=dt))
   info=c.call("info");phases.append(dict(repeat=repeat,total_seconds=sum(r["seconds"] for r in times),rows=times,info=info))
   print("NATIVE BENCH",label,trial,repeat,round(phases[-1]["total_seconds"],4),"MiB",info["memory"]["working_set_bytes"]/2**20,flush=True)
  write(BASE/"results"/f"benchmark-{label}-{trial}.json",dict(status="PASS",loaded=c.loaded,phases=phases,inventory=proof,elapsed_seconds=time.perf_counter()-start,binary_sha256=sha(BASE/"bin"/f"turktokenizer-{label}.exe"),scope="Standalone native process, no Python DLL or inference subprocess; Python only sends inputs/checks outputs outside native memory. API encode includes JSON line transport; original 14 documents repeated three times."))
 finally:c.close()
if __name__=="__main__":run(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 8388608)

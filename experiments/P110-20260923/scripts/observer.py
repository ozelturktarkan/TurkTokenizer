from common import *
import ctypes as C,ctypes.wintypes as W,collections,platform
SIZE=C.c_size_t;PTR=C.c_void_p;U64=C.c_uint64
K=C.WinDLL("kernel32",use_last_error=True);P=C.WinDLL("psapi",use_last_error=True)
class PMCEX(C.Structure):
 _fields_=[("cb",W.DWORD),("PageFaultCount",W.DWORD)]+[(n,SIZE) for n in ["PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage","PrivateUsage"]]
class PMCEX2(C.Structure):
 _fields_=PMCEX._fields_+[("PrivateWorkingSetSize",SIZE),("SharedCommitUsage",U64)]
class MBI(C.Structure):
 _fields_=[("BaseAddress",PTR),("AllocationBase",PTR),("AllocationProtect",W.DWORD),("PartitionId",W.WORD),("RegionSize",SIZE),("State",W.DWORD),("Protect",W.DWORD),("Type",W.DWORD)]
class SI(C.Structure):
 _fields_=[("dwOemId",W.DWORD),("dwPageSize",W.DWORD),("lpMinimumApplicationAddress",PTR),("lpMaximumApplicationAddress",PTR),("dwActiveProcessorMask",SIZE),("dwNumberOfProcessors",W.DWORD),("dwProcessorType",W.DWORD),("dwAllocationGranularity",W.DWORD),("wProcessorLevel",W.WORD),("wProcessorRevision",W.WORD)]
class WS(C.Structure):
 _fields_=[("VirtualAddress",PTR),("Flags",SIZE)]
assert C.sizeof(PTR)==8 and C.sizeof(PMCEX)==80 and C.sizeof(PMCEX2)==96 and C.sizeof(MBI)==48 and C.sizeof(WS)==16
K.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];K.OpenProcess.restype=PTR
K.CloseHandle.argtypes=[PTR];K.CloseHandle.restype=W.BOOL
K.GetNativeSystemInfo.argtypes=[C.POINTER(SI)];K.GetNativeSystemInfo.restype=None
K.VirtualQueryEx.argtypes=[PTR,PTR,C.POINTER(MBI),SIZE];K.VirtualQueryEx.restype=SIZE
K.QueryDosDeviceW.argtypes=[W.LPCWSTR,W.LPWSTR,W.DWORD];K.QueryDosDeviceW.restype=W.DWORD
P.GetProcessMemoryInfo.argtypes=[PTR,PTR,W.DWORD];P.GetProcessMemoryInfo.restype=W.BOOL
P.QueryWorkingSetEx.argtypes=[PTR,PTR,W.DWORD];P.QueryWorkingSetEx.restype=W.BOOL
P.GetMappedFileNameW.argtypes=[PTR,PTR,W.LPWSTR,W.DWORD];P.GetMappedFileNameW.restype=W.DWORD
INFO=SI();K.GetNativeSystemInfo(C.byref(INFO));PAGE=int(INFO.dwPageSize)
MEM_COMMIT=0x1000;NAMES={0x20000:"private_region",0x40000:"mapped_region",0x1000000:"image_region"}
DEVICES=[]
for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
 buf=C.create_unicode_buffer(32768)
 if K.QueryDosDeviceW(letter+":",buf,len(buf)):DEVICES.append((buf.value,letter+":"))
DEVICES.sort(key=lambda x:len(x[0]),reverse=True)
def normalized(path):
 for device,drive in DEVICES:
  if path.lower().startswith(device.lower()+"\\"):return drive+path[len(device):]
 return path
def counters(handle):
 # EX2 depends on host support; sentinel distinguishes an unpopulated tail.
 sentinel=2**64-1;p=PMCEX2();p.cb=C.sizeof(p);p.PrivateWorkingSetSize=sentinel;p.SharedCommitUsage=sentinel
 ok=P.GetProcessMemoryInfo(handle,C.byref(p),C.sizeof(p))
 ex2=bool(ok and p.PrivateWorkingSetSize!=sentinel and p.SharedCommitUsage!=sentinel)
 if not ok:
  p=PMCEX();p.cb=C.sizeof(p)
  if not P.GetProcessMemoryInfo(handle,C.byref(p),C.sizeof(p)):raise C.WinError(C.get_last_error())
 return dict(working_set=int(p.WorkingSetSize),peak_working_set=int(p.PeakWorkingSetSize),private_commit=int(p.PrivateUsage),pagefile_usage=int(p.PagefileUsage),page_faults=int(p.PageFaultCount),private_working_set=int(p.PrivateWorkingSetSize) if ex2 else None,shared_commit=int(p.SharedCommitUsage) if ex2 else None,ex2_supported=ex2)
def mapped_name(handle,address):
 buf=C.create_unicode_buffer(32768);n=P.GetMappedFileNameW(handle,PTR(address),buf,len(buf))
 if not n:return dict(device_path=None,path=None,error=int(C.get_last_error()))
 return dict(device_path=buf.value,path=normalized(buf.value),error=None)
def snapshot(pid,label,raw_path):
 h=K.OpenProcess(0x410,False,pid)
 if not h:raise C.WinError(C.get_last_error())
 try:
  begin=time.perf_counter();before=counters(h);address=0;regions=[];file_cache={};total_pages=0
  while address<=int(INFO.lpMaximumApplicationAddress):
   mbi=MBI();size=K.VirtualQueryEx(h,PTR(address),C.byref(mbi),C.sizeof(mbi))
   if not size:
    raise C.WinError(C.get_last_error())
   assert size==C.sizeof(mbi)
   start=int(mbi.BaseAddress or 0);length=int(mbi.RegionSize);end=start+length
   assert end>address and length%PAGE==0
   if mbi.State==MEM_COMMIT:
    total_pages+=length//PAGE;assert total_pages<=2000000,"Observer bound exceeded"
    allocation=int(mbi.AllocationBase or 0);kind=NAMES.get(mbi.Type,"other_region")
    if kind in ["mapped_region","image_region"] and allocation not in file_cache:file_cache[allocation]=mapped_name(h,allocation)
    regions.append(dict(base=start,allocation_base=allocation,bytes=length,type=kind,type_value=int(mbi.Type),protect=int(mbi.Protect),allocation_protect=int(mbi.AllocationProtect),file=file_cache.get(allocation)))
   address=end
  by_type=collections.defaultdict(collections.Counter);views={};raw_records=[];share_counts=collections.Counter();flags_special=collections.Counter()
  for region in regions:
   size=region["bytes"];start=region["base"];kind=region["type"]
   counts=collections.Counter(committed_virtual_bytes=size);raw_flags=[]
   for offset in range(0,size,PAGE*16384):
    count=min(16384,(size-offset)//PAGE);arr=(WS*count)()
    for i in range(count):arr[i].VirtualAddress=start+offset+i*PAGE
    if not P.QueryWorkingSetEx(h,C.byref(arr),C.sizeof(arr)):raise C.WinError(C.get_last_error())
    for item in arr:
     f=int(item.Flags);raw_flags.append(f)
     if f&1:
      counts["resident_bytes"]+=PAGE
      counts["shareable_resident_bytes" if f&(1<<15) else "private_resident_bytes"]+=PAGE
      share_counts[(f>>1)&7]+=1
      if f&(1<<22):flags_special["locked_valid_pages"]+=1
      if f&(1<<23):flags_special["large_valid_pages"]+=1
      if f&(1<<31):flags_special["bad_valid_pages"]+=1
     else:counts["nonresident_or_invalid_bytes"]+=PAGE
   for k,v in counts.items():by_type[kind][k]+=v
   key=(kind,region["allocation_base"]);view=views.setdefault(key,dict(type=kind,allocation_base=hex(region["allocation_base"]),file=region["file"],region_count=0,counts=collections.Counter()))
   view["region_count"]+=1;view["counts"].update(counts)
   raw_records.append(dict(**region,counts=dict(counts),page_flags=raw_flags))
  after=counters(h);end=time.perf_counter();view_list=[]
  files={}
  for v in views.values():
   v["counts"]=dict(v["counts"]);view_list.append(v)
   if v["file"] and v["file"]["path"]:
    path=v["file"]["path"];f=files.setdefault(path,dict(path=path,views=[],by_type={},counts=collections.Counter()))
    f["views"].append(v["allocation_base"]);f["counts"].update(v["counts"])
    f["by_type"].setdefault(v["type"],collections.Counter()).update(v["counts"])
  for f in files.values():
   f["counts"]=dict(f["counts"]);f["by_type"]={k:dict(v) for k,v in f["by_type"].items()};f["view_count"]=len(f["views"])
  total=sum(c.get("resident_bytes",0) for c in by_type.values())
  private=sum(c.get("private_resident_bytes",0) for c in by_type.values())
  mean_ws=(before["working_set"]+after["working_set"])/2
  tolerance=max(1048576,mean_ws*0.02)
  residual=abs(total-mean_ws);drift=abs(before["working_set"]-after["working_set"])
  private_residual=abs(private-(before["private_working_set"]+after["private_working_set"])/2) if before["ex2_supported"] and after["ex2_supported"] else None
  prefix=str(DATA).lower()+"\\"
  mapped_model=sum(v["counts"].get("resident_bytes",0) for v in view_list if v["type"]=="mapped_region" and v["file"] and v["file"]["path"] and v["file"]["path"].lower().startswith(prefix))
  unknown=sum(v["counts"].get("resident_bytes",0) for v in view_list if v["type"]=="mapped_region" and (not v["file"] or not v["file"]["path"]))
  quality=dict(tolerance_bytes=tolerance,working_set_drift_bytes=drift,resident_accounting_residual_bytes=residual,private_working_set_residual_bytes=private_residual,reliable=drift<=tolerance and residual<=tolerance and (private_residual is None or private_residual<=tolerance) and not flags_special.get("large_valid_pages",0) and not flags_special.get("bad_valid_pages",0))
  result=dict(label=label,pid=pid,page_size=PAGE,scan_seconds=end-begin,before=before,after=after,resident_virtual_bytes=total,private_resident_bytes=private,mapped_model_resident_virtual_bytes=mapped_model,unresolved_mapped_resident_bytes=unknown,by_type={k:dict(v) for k,v in by_type.items()},files=sorted(files.values(),key=lambda x:x["counts"].get("resident_bytes",0),reverse=True),views=view_list,share_count_histogram_valid_pages=dict(share_counts),special_flags=dict(flags_special),quality=quality,raw_path=str(raw_path))
  # Persistence/compression occurs after the target scan and counters.
  with gzip.open(raw_path,"xt",encoding="utf8") as f:json.dump(dict(label=label,page_size=PAGE,regions=raw_records),f,separators=(",",":"))
  return result
 finally:K.CloseHandle(h)

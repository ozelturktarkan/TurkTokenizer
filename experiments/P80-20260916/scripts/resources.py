import ctypes,os
from ctypes import wintypes
class Counters(ctypes.Structure):
 _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ["PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage"]]
class ProcessEntry(ctypes.Structure):
 _fields_=[("dwSize",wintypes.DWORD),("cntUsage",wintypes.DWORD),("th32ProcessID",wintypes.DWORD),("th32DefaultHeapID",ctypes.c_size_t),("th32ModuleID",wintypes.DWORD),("cntThreads",wintypes.DWORD),("th32ParentProcessID",wintypes.DWORD),("pcPriClassBase",wintypes.LONG),("dwFlags",wintypes.DWORD),("szExeFile",wintypes.WCHAR*260)]
k=ctypes.WinDLL("kernel32",use_last_error=True)
k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
k.CloseHandle.argtypes=[wintypes.HANDLE]
k.K32GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
k.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD];k.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
k.Process32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(ProcessEntry)];k.Process32NextW.argtypes=k.Process32FirstW.argtypes
def snapshot(pid):
 h=k.OpenProcess(0x0400|0x0010,False,pid)
 if not h:raise ctypes.WinError(ctypes.get_last_error())
 try:
  c=Counters();c.cb=ctypes.sizeof(c)
  if not k.K32GetProcessMemoryInfo(h,ctypes.byref(c),c.cb):raise ctypes.WinError(ctypes.get_last_error())
  return dict(working_set_bytes=c.WorkingSetSize,private_bytes=c.PagefileUsage,peak_working_set_bytes=c.PeakWorkingSetSize)
 finally:k.CloseHandle(h)
def tree():
 h=k.CreateToolhelp32Snapshot(2,0)
 if h==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
 rows=[]
 try:
  e=ProcessEntry();e.dwSize=ctypes.sizeof(e);ok=k.Process32FirstW(h,ctypes.byref(e))
  while ok:
   rows.append(dict(pid=e.th32ProcessID,parent=e.th32ParentProcessID,executable=e.szExeFile));ok=k.Process32NextW(h,ctypes.byref(e))
 finally:k.CloseHandle(h)
 selected={os.getpid()}
 while True:
  new={r["pid"] for r in rows if r["parent"] in selected}
  if new<=selected:break
  selected|=new
 samples=[dict(r,**snapshot(r["pid"])) for r in rows if r["pid"] in selected]
 assert any(r["pid"]==os.getpid() for r in samples)
 return dict(processes=samples,summed_working_set_bytes=sum(r["working_set_bytes"] for r in samples),summed_private_bytes=sum(r["private_bytes"] for r in samples),
  scope="Current worker and every descendant. Shared pages can be counted more than once; snapshots are not a simultaneous peak measurement.")

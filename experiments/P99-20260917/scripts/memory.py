from common import *
import ctypes
class PMC(ctypes.Structure):
 _fields_=[('cb',ctypes.c_ulong),('PageFaultCount',ctypes.c_ulong),('PeakWorkingSetSize',ctypes.c_size_t),('WorkingSetSize',ctypes.c_size_t),('QuotaPeakPagedPoolUsage',ctypes.c_size_t),('QuotaPagedPoolUsage',ctypes.c_size_t),('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),('QuotaNonPagedPoolUsage',ctypes.c_size_t),('PagefileUsage',ctypes.c_size_t),('PeakPagefileUsage',ctypes.c_size_t)]
def memory(pid=None):
 k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p;k.OpenProcess.restype=ctypes.c_void_p;h=k.GetCurrentProcess() if pid is None else k.OpenProcess(0x1010,False,pid)
 if not h:raise ctypes.WinError()
 pm=PMC();pm.cb=ctypes.sizeof(pm)
 try:
  if not ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h),ctypes.byref(pm),pm.cb):raise ctypes.WinError()
  return dict(rss_mib=pm.WorkingSetSize/2**20,peak_rss_mib=pm.PeakWorkingSetSize/2**20,private_commit_mib=pm.PagefileUsage/2**20,peak_private_commit_mib=pm.PeakPagefileUsage/2**20,page_faults=pm.PageFaultCount)
 finally:
  if pid is not None:k.CloseHandle(ctypes.c_void_p(h))
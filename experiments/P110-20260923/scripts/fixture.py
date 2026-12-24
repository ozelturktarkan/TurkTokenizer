from common import *
import ctypes as C,ctypes.wintypes as W,msvcrt
K=C.WinDLL('kernel32',use_last_error=True);PTR=C.c_void_p;SIZE=C.c_size_t
K.VirtualAlloc.argtypes=[PTR,SIZE,W.DWORD,W.DWORD];K.VirtualAlloc.restype=PTR
K.VirtualFree.argtypes=[PTR,SIZE,W.DWORD];K.VirtualFree.restype=W.BOOL
K.CreateFileMappingW.argtypes=[PTR,PTR,W.DWORD,W.DWORD,W.DWORD,W.LPCWSTR];K.CreateFileMappingW.restype=PTR
K.MapViewOfFile.argtypes=[PTR,W.DWORD,W.DWORD,W.DWORD,SIZE];K.MapViewOfFile.restype=PTR
K.UnmapViewOfFile.argtypes=[PTR];K.UnmapViewOfFile.restype=W.BOOL
K.CloseHandle.argtypes=[PTR];K.CloseHandle.restype=W.BOOL
private=K.VirtualAlloc(None,1048576,0x3000,4);assert private
C.memset(private,0x55,1048576)
small=BASE/'tmp/fixture-shared.bin';large=BASE/'tmp/fixture-untouched.bin'
with small.open('xb') as f:f.truncate(1048576)
with large.open('xb') as f:f.truncate(16*1048576)
files=[];maps=[];views=[]
def mapping(path,size,touch):
 f=path.open('rb');files.append(f);h=K.CreateFileMappingW(PTR(msvcrt.get_osfhandle(f.fileno())),None,2,0,0,None)
 assert h;maps.append(h);p=K.MapViewOfFile(h,4,0,0,size);assert p;views.append(p)
 if touch:
  value=0
  for offset in range(0,size,4096):value^=C.c_ubyte.from_address(p+offset).value
 return p
a=mapping(small,1048576,True);c=mapping(small,1048576,True);u=mapping(large,16*1048576,False)
print(json.dumps(dict(pid=os.getpid(),parent_pid=os.getppid(),private=private,first_view=a,second_view=c,untouched=u)),flush=True)
try:sys.stdin.readline()
finally:
 for p in views:K.UnmapViewOfFile(p)
 for h in maps:K.CloseHandle(h)
 for f in files:f.close()
 K.VirtualFree(private,0,0x8000)

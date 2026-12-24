
from common import *
import ctypes,time,traceback
class Memory(ctypes.Structure):
 _fields_=[("dwLength",ctypes.c_ulong),("dwMemoryLoad",ctypes.c_ulong),("ullTotalPhys",ctypes.c_ulonglong),("ullAvailPhys",ctypes.c_ulonglong),("ullTotalPageFile",ctypes.c_ulonglong),("ullAvailPageFile",ctypes.c_ulonglong),("ullTotalVirtual",ctypes.c_ulonglong),("ullAvailVirtual",ctypes.c_ulonglong),("ullAvailExtendedVirtual",ctypes.c_ulonglong)]
def memory():
 m=Memory();m.dwLength=ctypes.sizeof(m);assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
 return {k:int(getattr(m,k)) for k,_ in m._fields_}
r=dict(stage="P121",check="bounded CUDA infrastructure probe",before_import=memory(),at=now(),minimum_commit_headroom_bytes=5*1024**3,training_performed=False,quality_claim=False)
if r["before_import"]["ullAvailPageFile"]<r["minimum_commit_headroom_bytes"]:
 r.update(status="RESOURCE_BLOCKED",reason="Less than 5 GiB Windows commit headroom before loading CUDA; P120 already failed tiny backward allocation. Do not repeat memory exhaustion.")
else:
 try:
  import torch
  torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
  r.update(torch_version=torch.__version__,after_import=memory(),cuda_available=torch.cuda.is_available(),environment={k:os.environ.get(k) for k in ["CUDA_MODULE_LOADING","CUDA_LAUNCH_BLOCKING","CUBLAS_WORKSPACE_CONFIG"]})
  assert torch.cuda.is_available()
  r["cuda_initial_mem"]=list(torch.cuda.mem_get_info())
  cases=[]
  for mode in ["linear","matmul"]:
   torch.manual_seed(120);x=torch.randn(6,24,device="cuda",requires_grad=True)
   if mode=="linear":
    layer=torch.nn.Linear(24,41).cuda();out=layer(x);loss=torch.nn.functional.cross_entropy(out,torch.arange(6,device="cuda"))
   else:
    w=torch.randn(24,41,device="cuda",requires_grad=True);out=x@w;loss=out.square().mean()
   torch.cuda.synchronize();before=memory();loss.backward();torch.cuda.synchronize()
   assert torch.isfinite(x.grad).all()
   cases.append(dict(case=mode,status="PASS",host_before_backward=before,host_after=memory(),cuda_mem=list(torch.cuda.mem_get_info()),allocated=torch.cuda.memory_allocated(),reserved=torch.cuda.memory_reserved()))
  r.update(status="PASS",cases=cases)
 except Exception as e:
  r.update(status="CUDA_ERROR",error=repr(e),traceback=traceback.format_exc(),at_failure=memory())
write(BASE/"results/resource-probe.json",r)
print(json.dumps(r,ensure_ascii=False),flush=True)


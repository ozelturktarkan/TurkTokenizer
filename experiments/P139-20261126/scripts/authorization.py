"""Only the explicit --infer entry point creates a process-bound one-run capability."""
from common import *
def require_inference():
 path=BASE/"controls/inference-authorization.json"
 assert path.exists(),"No inference authorization; use status/check only until explicitly requested"
 a=read(path)
 assert a["mode"]=="EXPLICIT_INFER" and a["pid"]==os.getpid()
 assert a["nonce"]==os.environ.get("P139_INFERENCE_NONCE") and len(a["nonce"])>=32
 assert a["ready_sha256"]==sha(BASE/"controls/ready.json")
 assert not (BASE/"STOP").exists(),"STOP exists"
 return a

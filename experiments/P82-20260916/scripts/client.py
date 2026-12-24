import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p82_common import *
class Client:
 def __init__(self,label="dev01",cache_bytes=4194304):
  self.exe=(P81/"bin/turktokenizer-v1.exe") if label=="p81" else BASE/"bin"/f"turktokenizer-{label}.exe"
  self.p=subprocess.Popen([str(self.exe),"--data",str(DATA),"--cache-bytes",str(cache_bytes),"--jsonl"],cwd=BASE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy(),creationflags=subprocess.CREATE_NO_WINDOW)
  self.loaded=self.call("info")
 def request(self,obj):
  self.p.stdin.write((json.dumps(obj,ensure_ascii=False,separators=(",",":"))+"\n").encode());self.p.stdin.flush()
  line=self.p.stdout.readline()
  if not line:raise RuntimeError((self.p.poll(),self.p.stderr.read().decode(errors="replace")))
  return json.loads(line)
 def call(self,op,**kwargs):
  r=self.request(dict(op=op,**kwargs));assert r.get("ok"),r;return r["result"]
 def close(self):
  self.p.stdin.close();code=self.p.wait(timeout=30);err=self.p.stderr.read().decode(errors="replace");assert code==0,(code,err)

def first_difference(a,b,path="result"):
 if type(a)!=type(b):return path+f" TYPE {type(a).__name__} != {type(b).__name__}: {a!r} != {b!r}"
 if isinstance(a,dict):
  if a.keys()!=b.keys():return path+f" KEYS {a.keys()^b.keys()}"
  for k in a:
   d=first_difference(a[k],b[k],path+"."+k)
   if d:return d
 elif isinstance(a,list):
  if len(a)!=len(b):return path+f" LENGTH {len(a)} != {len(b)}"
  for i,(x,y) in enumerate(zip(a,b)):
   d=first_difference(x,y,path+f"[{i}]")
   if d:return d
 elif isinstance(a,float):
  if a.hex()!=b.hex():return path+f" FLOAT {a.hex()} != {b.hex()}"
 elif a!=b:return path+f" {a!r} != {b!r}"
 return None
if __name__=="__main__":
 label=sys.argv[1] if len(sys.argv)>1 else "dev01";c=Client(label);results=[];started=time.perf_counter()
 try:
  for i,row in enumerate(read(BASE/"fixtures/smoke.json")):
   result=c.call("analyze",text=row["text"]);difference=first_difference(row["result"],result)
   if difference:
    write(BASE/"results"/f"smoke-{label}-failure.json",dict(index=i,text=row["text"],difference=difference,expected=row["result"],actual=result));raise AssertionError(difference)
   assert c.call("decode",ids=result["input_ids"])==row["text"]
   results.append(dict(index=i,equal=True));print("SMOKE",i+1,"/ 12",flush=True)
  final=c.call("info");write(BASE/"results"/f"smoke-{label}.json",dict(status="PASS",rows=results,loaded=c.loaded,final=final,seconds=time.perf_counter()-started))
  print("SMOKE PASS",final,flush=True)
 finally:c.close()

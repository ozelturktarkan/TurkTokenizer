import os,sys,json,hashlib,struct,time,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
P80=BASE.parent/"P80-20260916"; P81=BASE.parent/"P81-20260916"; P82=BASE.parent/"P82-20260916"
DATA=P81/"data"
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/".deps-p56"),str(ROOT/".deps-s06")]
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,v):
 with Path(p).open("x",encoding="utf8") as f:json.dump(v,f,ensure_ascii=False,indent=2)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def packet(ids):
 t=1
 for i in ids:
  assert 8<=i<345127
  t=(t<<19)|(i+1)
 return t.to_bytes((t.bit_length()+7)//8,"little")
def unpacket(b):
 t=int.from_bytes(b,"little")
 assert t>1 and b[-1] and (t.bit_length()-1)%19==0
 out=[]
 while t>1:
  i=(t&((1<<19)-1))-1;assert 8<=i<345127
  out.append(i);t>>=19
 assert t==1
 return out[::-1]
def blocks(ids,kinds):
 out=[];i=0
 while i<len(ids):
  j=i+1
  if kinds[ids[i]]==2:
   while j<len(ids) and kinds[ids[j]]==2:j+=1
  out.append(ids[i:j]);i=j
 return out
def varint(n):
 out=bytearray()
 while n>=128:out.append((n&127)|128);n>>=7
 out.append(n);return bytes(out)
def wire(ids,kinds):
 bb=blocks(ids,kinds);out=bytearray(b"P83TPL1\0")+varint(len(bb))
 for b in bb:
  if kinds[b[0]]==2:
   p=packet(b);out+=b"\1"+varint(len(p))+p
  else:out+=b"\0"+varint(b[0])
 return bytes(out)
class Native:
 def __init__(self):
  self.p=subprocess.Popen([str(BASE/"bin/template.exe"),str(DATA),str(BASE/"data/kinds.bin")],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 def call(self,op,**kw):
  self.p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False)+"\n").encode());self.p.stdin.flush()
  line=self.p.stdout.readline()
  if not line:raise RuntimeError((self.p.poll(),self.p.stderr.read()))
  r=json.loads(line)
  if not r.get("ok"):raise ValueError(r)
  return r["result"]
 def close(self):
  self.p.stdin.close();assert self.p.wait(timeout=30)==0,self.p.stderr.read()

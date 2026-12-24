import os,sys,json,hashlib,struct,time,subprocess,gzip
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
P80=BASE.parent/"P80-20260916";P81=BASE.parent/"P81-20260916";P82=BASE.parent/"P82-20260916";P83=BASE.parent/"P83-20260916"
DATA=P81/"data"
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT/".deps-p56"),str(ROOT/".deps-s06")]
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf8")
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,x):
 with Path(p).open("x",encoding="utf8") as f:json.dump(x,f,ensure_ascii=False,indent=2)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def prepared():
 with gzip.open(BASE/"data/prepared.json.gz","rt",encoding="utf8") as f:return json.load(f)
def template(ids):
 t=1
 for i in ids:t=(t<<19)|(i+1)
 return t.to_bytes((t.bit_length()+7)//8,"little")
def expand(b):
 t=int.from_bytes(b,"little");out=[]
 assert t>1 and b[-1] and (t.bit_length()-1)%19==0
 while t>1:out.append((t&524287)-1);t>>=19
 return out[::-1]
def varint(n):
 out=bytearray()
 while n>=128:out.append((n&127)|128);n>>=7
 out.append(n);return out
def wire(bb):
 out=bytearray(b"P84HYB1\0")+varint(len(bb))
 for b in bb:
  out.append(b[0])
  if b[0]==0:out+=varint(b[1])
  elif b[0]==1:out+=varint(b[1]);out.append(b[2])
  else:p=template(b[1]);out+=varint(len(p))+p
 return bytes(out)
def unwire(data):
 assert data[:8]==b"P84HYB1\0";at=8
 def number():
  nonlocal at
  n=s=0
  while True:
   x=data[at];at+=1;n|=(x&127)<<s
   if x<128:return n
   s+=7
 count=number();out=[]
 for _ in range(count):
  tag=data[at];at+=1
  if tag==0:out.append([0,number()])
  elif tag==1:
   i=number();p=data[at];at+=1;out.append([1,i,p])
  else:
   assert tag==2;n=number();out.append([2,expand(data[at:at+n])]);at+=n
 assert at==len(data) and wire(out)==data
 return out
def morph_ids(bb):return [i for b in bb if b[0] in [1,2] for i in ([b[1]] if b[0]==1 else b[1])]
class Native:
 def __init__(self):
  self.p=subprocess.Popen([str(BASE/"bin/hybrid.exe"),str(DATA),str(P83/"data/kinds.bin"),str(BASE/"data/bpe.bin")],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 def call(self,op,**kw):
  self.p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False)+"\n").encode());self.p.stdin.flush()
  line=self.p.stdout.readline()
  if not line:raise RuntimeError((self.p.poll(),self.p.stderr.read()))
  r=json.loads(line)
  if not r["ok"]:raise ValueError(r)
  return r["result"]
 def close(self):
  self.p.stdin.close();assert self.p.wait(timeout=30)==0,self.p.stderr.read()

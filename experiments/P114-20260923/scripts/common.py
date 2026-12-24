import os,sys,json,hashlib,struct,time,subprocess,gzip
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
P80=BASE.parent/"P80-20260916";P81=BASE.parent/"P81-20260916";P82=BASE.parent/"P82-20260916";P83=BASE.parent/"P83-20260916"
P84=BASE.parent/"P84-20260916"
P85=BASE.parent/"P85-20260916"
P86=BASE.parent/"P86-20260916"
P87=BASE.parent/"P87-20260916"
P88=BASE.parent/"P88-20260917"
P89=BASE.parent/"P89-20260917"
P90=BASE.parent/"P90-20260917"
P91=BASE.parent/"P91-20260917"
P92=BASE.parent/"P92-20260917"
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
 with gzip.open(P84/"data/prepared.json.gz","rt",encoding="utf8") as f:return json.load(f)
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
def base_wire(bb):
 out=bytearray(b"P84HYB1\0")+varint(len(bb))
 for b in bb:
  out.append(b[0])
  if b[0]==0:out+=varint(b[1])
  elif b[0]==1:out+=varint(b[1]);out.append(b[2])
  else:p=template(b[1]);out+=varint(len(p))+p
 return bytes(out)
def base_unwire(data):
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
 assert at==len(data) and base_wire(out)==data
 return out
def morph_ids(bb):return [i for b in bb if b[0] in [1,2] for i in ([b[1]] if b[0]==1 else b[1])]
class Native:
 def __init__(self,executable="runtime.exe",cache_limit=4194304):
  self.p=subprocess.Popen([str((Path(executable) if Path(executable).is_absolute() else BASE/"bin"/executable)),str(DATA),str(P83/"data/kinds.bin"),str(P84/"data/bpe.bin"),str(cache_limit)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 def call(self,op,**kw):
  self.p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False)+"\n").encode());self.p.stdin.flush()
  line=self.p.stdout.readline()
  if not line:raise RuntimeError((self.p.poll(),self.p.stderr.read()))
  r=json.loads(line)
  if not r["ok"]:raise ValueError(r)
  return r["result"]
 def close(self):
  self.p.stdin.close();assert self.p.wait(timeout=30)==0,self.p.stderr.read()


def fuse(bb):
 out=[];i=0
 while i<len(bb):
  b=bb[i]
  if b[0]==1 and i+1<len(bb) and bb[i+1][0]==2:
   out.append([3,b[1],b[2],bb[i+1][1]]);i+=2
  else:out.append(b);i+=1
 return out

def unfuse(bb):
 out=[]
 for b in bb:
  if b[0]==3:out.extend([[1,b[1],b[2]],[2,b[3]]])
  else:out.append(b)
 return out

def wire(bb):
 out=bytearray(b"P85WRD1\0")+varint(len(bb))
 for b in bb:
  out.append(b[0])
  if b[0]==0:out+=varint(b[1])
  elif b[0] in [1,3]:
   out+=varint(b[1]);out.append(b[2])
   if b[0]==3:p=template(b[3]);out+=varint(len(p))+p
  else:
   assert b[0]==2;p=template(b[1]);out+=varint(len(p))+p
 return bytes(out)

def unwire(data):
 assert data[:8]==b"P85WRD1\0";at=8
 def number():
  nonlocal at
  n=s=0
  while True:
   x=data[at];at+=1;n|=(x&127)<<s
   if x<128:return n
   s+=7
 out=[]
 for _ in range(number()):
  tag=data[at];at+=1
  if tag==0:out.append([0,number()])
  elif tag in [1,3]:
   root=number();prefix=data[at];at+=1;b=[tag,root,prefix]
   if tag==3:n=number();b.append(expand(data[at:at+n]));at+=n
   out.append(b)
  else:
   assert tag==2;n=number();out.append([2,expand(data[at:at+n])]);at+=n
 assert at==len(data) and wire(out)==data
 return out

P93=BASE.parent/"P93-20260917"
P94=BASE.parent/"P94-20260917"

P95=BASE.parent/"P95-20260917"

P96=BASE.parent/"P96-20260917"

P97=BASE.parent/"P97-20260917"

P98=BASE.parent/"P98-20260917"

P100=BASE.parent/"P100-20260917"
P101=BASE.parent/"P101-20260917"

P102=BASE.parent/"P102-20260917"

P103=BASE.parent/"P103-20260917"
PREV=BASE.parent/read(BASE/"effective-protocol.json")["baseline_experiment"]

P104=BASE.parent/"P104-20260917"
P105=BASE.parent/"P105-20260917"

os.environ['TURKTOKENIZER_LOOKUP_INDEX']=str(BASE.parent/'P111-20260923/data/lookup-index.bin')

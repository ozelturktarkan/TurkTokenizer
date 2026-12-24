import os,sys,json,hashlib,struct,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
P70=BASE.parent/"P70-20260915";P71=BASE.parent/"P71-20260915"
RUST=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.path[:0]=[str(SOURCE),str(SOURCE/".deps-s06"),str(SOURCE/"training_controls/architecture_p60")]
import bootstrap
def sha(path):
    with Path(path).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding="utf-8-sig"))
def write(path,value):
    with Path(path).open("x",encoding="utf8") as f:json.dump(value,f,ensure_ascii=False,indent=2)
def verify_old():
    counts={}
    for stage,base,key in (("P70",P70,"experiment_files_sha256"),("P71",P71,"files_sha256")):
        r=read(base/"release-receipt.json")
        for name,value in r[key].items():assert sha(base/name)==value,(stage,name)
        counts[stage]=len(r[key])
    p=read(P70/"source-protection.json")
    for key,base in (("c_source",SOURCE),("p69",BASE.parent/"P69-20260915")):
        for name,value in p[key].items():assert sha(base/name)==value,(key,name)
        counts[key]=len(p[key])
    return counts
def verify_protocol():
    p=read(BASE/"protocol-v1.json")
    for name,value in p["files_sha256"].items():assert sha(BASE/name)==value,name
    assert sha(P71/"data/weights-f32.bin")==p["raw_weights_sha256"]
    return p
def packed(s):
    b=s.encode("utf8");return struct.pack("<I",len(b))+b
def bits(x):return struct.unpack("<I",struct.pack("<f",float(x)))[0]
class Client:
    def __init__(self):
        verify_protocol()
        self.process=subprocess.Popen([str(BASE/"bin/features_v1.exe"),str(P71/"data/weights-f32.bin")],cwd=BASE,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        self.exchange_digest=hashlib.sha256()
        assert self.take(8)==b"P72Fv1\0\0"
        self.loaded=self.mem()
    def take(self,n):
        b=self.process.stdout.read(n)
        if len(b)!=n:raise RuntimeError((self.process.poll(),self.process.stderr.read().decode(errors="replace")))
        return b
    def mem(self):return dict(zip(("rss_bytes","private_bytes","peak_rss_bytes"),struct.unpack("<QQQ",self.take(24))))
    def send(self,b):self.process.stdin.write(b);self.process.stdin.flush()
    def norm(self,strings):
        self.send(struct.pack("<II",1,len(strings))+b"".join(packed(s) for s in strings))
        result=[]
        for s in strings:
            n=struct.unpack("<I",self.take(4))[0];raw=self.take(n);upper=self.take(1)
            result.append((raw.decode("utf8"),bool(upper[0])))
        return result
    def vector(self):
        n=struct.unpack("<I",self.take(4))[0]
        assert n<1000000
        return list(struct.unpack("<"+str(n)+"I",self.take(4*n)))
    def features(self,words,index,keys):
        payload=struct.pack("<IIII",2,len(words),index,len(keys))+b"".join(packed(w) for w in words)+b"".join(packed(k) for k in keys)
        self.send(payload);self.exchange_digest.update(payload)
        result=[]
        for key in keys:
            local=self.vector();context=self.vector();ids=self.vector();score=list(struct.unpack("<III",self.take(12)))
            row=(local,context,ids,score);result.append(row)
            self.exchange_digest.update(json.dumps(row,separators=(",",":")).encode())
        return result
    def close(self):
        self.send(struct.pack("<I",0xffffffff));last=self.mem();self.process.stdin.close();code=self.process.wait(timeout=30);stderr=self.process.stderr.read().decode(errors="replace")
        assert code==0,(code,stderr)
        return dict(loaded=self.loaded,final=last,returncode=code,stderr=stderr,exchange_sha256=self.exchange_digest.hexdigest(),
            scope="Native Unicode normalization, JSON path decoding, feature extraction and A3 sums with all 4 MiB weights. Candidate generation, A2 and codec and Python verifier remain outside this process; not full tokenizer memory.")

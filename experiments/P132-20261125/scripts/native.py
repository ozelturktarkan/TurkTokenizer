"""Read-only frozen native binaries; only the new P132 cache is writable."""
from common import *
import sqlite3,subprocess,collections,time
class RPC:
 def __init__(self,kind):
  self.kind=kind
  if kind=="binding":
   args=[EXP/"P128-20260924/bin/binding.exe",EXP/"P81-20260916/data",EXP/"P128-20260924/data/frames.json",EXP/"P84-20260916/data/bpe.bin"]
  else:args=[EXP/"P119-20260923/bin/candidate.exe",EXP/"P81-20260916/data",EXP/"P83-20260916/data/kinds.bin",EXP/"P84-20260916/data/bpe.bin","4194304"]
  self.err=(BASE/f"logs/native-{kind}.log").open("ab")
  self.p=subprocess.Popen(list(map(str,args)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err,creationflags=subprocess.CREATE_NO_WINDOW)
 def call(self,text):
  op="analyze" if self.kind=="binding" else "candidates"
  self.p.stdin.write((json.dumps(dict(op=op,text=text),ensure_ascii=False)+"\n").encode());self.p.stdin.flush()
  raw=self.p.stdout.readline()
  assert raw,"Native exited "+str(self.p.poll())
  r=json.loads(raw);assert r["ok"],r
  return r["result"]["binding"] if self.kind=="binding" else r["result"]
 def close(self):
  self.p.stdin.close()
  try:self.p.wait(timeout=30)
  except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(timeout=10);raise
  self.err.close();assert self.p.returncode==0
class Native:
 def __init__(self,writable=True):
  self.writable=writable
  p=BASE/"data/native-cache.sqlite"
  self.db=sqlite3.connect(p if writable else p.as_uri()+"?mode=ro&immutable=1",uri=not writable)
  self.identity=digest({p:h for p,h in read(BASE/"external-sources.json")["files_sha256"].items() if "P119-" in p or "P128-" in p or "P81-" in p or "P111-" in p})
  if writable:
   self.db.execute("CREATE TABLE IF NOT EXISTS cache(kind TEXT,text TEXT,payload TEXT,source TEXT,seconds REAL,PRIMARY KEY(kind,text))")
   self.db.execute("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT)")
   self.db.execute("INSERT OR IGNORE INTO meta VALUES('identity',?)",(self.identity,));self.db.commit()
  assert self.db.execute("SELECT v FROM meta WHERE k='identity'").fetchone()[0]==self.identity
  self.old=sqlite3.connect((OLD/"data/native-cache.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
  self.older=sqlite3.connect((EXP/"P129-20260924/data/native-cache.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
  self.procs={};self.counts=collections.Counter()
 def get(self,kind,text):
  tick=time.perf_counter()
  hit=self.db.execute("SELECT payload FROM cache WHERE kind=? AND text=?",(kind,text)).fetchone()
  if hit:self.counts[kind+"_local_cache"]+=1;return json.loads(hit[0])
  assert self.writable,("Missing frozen cache entry",kind,text)
  payload=None;source="fresh_native"
  if kind=="binding":
   old=self.old.execute("SELECT binding FROM cache WHERE text=?",(text,)).fetchone()
   if old:payload=json.loads(old[0]);source="p131_read_only"
   else:
    old=self.older.execute("SELECT payload FROM cache WHERE text=?",(text,)).fetchone()
    if old:payload=json.loads(old[0])["binding"];source="p129_read_only"
  if payload is None:
   if kind not in self.procs:self.procs[kind]=RPC(kind)
   payload=self.procs[kind].call(text)
  self.db.execute("INSERT INTO cache VALUES(?,?,?,?,?)",(kind,text,json.dumps(payload,ensure_ascii=False),source,time.perf_counter()-tick))
  self.db.commit();self.counts[kind+"_"+source]+=1
  return payload
 def binding(self,text):return self.get("binding",text)
 def candidates(self,text):
  p=self.get("candidates",text)
  assert p["raw"]==text
  return dict(raw=text,search_complete=p["search_complete"],
   candidates=[dict(key=x["key"]) for x in p["paths"]])
 def close(self):
  for p in self.procs.values():p.close()
  self.procs.clear();self.db.close();self.old.close();self.older.close()
 def __enter__(self):return self
 def __exit__(self,*args):self.close()

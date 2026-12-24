import os,sys,json,hashlib,shutil,datetime
from pathlib import Path
sys.dont_write_bytecode=True
BASE=Path(r"V:\TurkTokenizer\Deneyler\P82-20260916")
P81=BASE.parent/"P81-20260916"
assert not BASE.exists()
for d in ["src","baseline-src","scripts","bin","results","logs","tmp","reporting","fixtures"]:
 (BASE/d).mkdir(parents=True,exist_ok=True)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
receipt=json.loads((P81/"release-receipt.json").read_text(encoding="utf-8-sig"))
for n,h in receipt["files_sha256"].items():assert sha(P81/n)==h,n
for n,h in receipt["external_files_sha256"].items():assert sha(Path(n))==h,n
for p in (P81/"src").glob("*.rs"):
 shutil.copy2(p,BASE/"src"/p.name);shutil.copy2(p,BASE/"baseline-src"/p.name)
for name in ["Cargo.toml","Cargo.lock","build.ps1"]:shutil.copy2(P81/name,BASE/name)
for name in ["corpus.json","smoke.json","edges.json","reference-results.json"]:shutil.copy2(P81/"fixtures"/name,BASE/"fixtures"/name)
shutil.copy2(P81/"results/data-manifest.json",BASE/"results/data-manifest.json")
common=(P81/"scripts/p81_common.py").read_text()
common=common.replace('def protected():','def earlier_protected():')
common=common.replace('if __name__=="__main__":print(protected())','')
common+='''
P81=BASE.parent/"P81-20260916"
DATA=P81/"data"
def protected():
 counts=earlier_protected()
 r=read(P81/"release-receipt.json")
 for n,h in r["files_sha256"].items():assert sha(P81/n)==h,("P81",n)
 for n,h in r["external_files_sha256"].items():assert sha(Path(n))==h,("P81 note",n)
 counts["P81"]=len(r["files_sha256"]);counts["P81_external"]=len(r["external_files_sha256"])
 return counts
'''
(BASE/"scripts/p82_common.py").write_text(common,encoding="utf8")
for name in ["compile.py","client.py","benchmark.py","regression.py","edges.py"]:
 text=(P81/"scripts"/name).read_text().replace("p81_common","p82_common")
 if name=="client.py":
  text=text.replace('self.p=subprocess.Popen([str(BASE/"bin"/f"turktokenizer-{label}.exe"),','self.exe=(P81/"bin/turktokenizer-v1.exe") if label=="p81" else BASE/"bin"/f"turktokenizer-{label}.exe"\n  self.p=subprocess.Popen([str(self.exe),"--data",str(DATA),')
 if name=="benchmark.py":
  text=text.replace('sha(BASE/"bin"/f"turktokenizer-{label}.exe")','sha(c.exe)')
 if name=="edges.py":
  text=text.replace('[str(exe),','[str(exe),"--data",str(DATA),')
 (BASE/"scripts"/name).write_text(text,encoding="utf8")
# Development-only timing wrappers; frozen algorithms and model data are unchanged.
metrics='''use std::sync::atomic::{AtomicU64,Ordering};
use crate::json::{V,n,f};
static CALLS:[AtomicU64;4]=[const{AtomicU64::new(0)};4];
static NS:[AtomicU64;4]=[const{AtomicU64::new(0)};4];
pub fn record(index:usize,ns:u128){CALLS[index].fetch_add(1,Ordering::Relaxed);NS[index].fetch_add(ns as u64,Ordering::Relaxed);}
pub fn snapshot()->V { V::Object(["table_get","lexeme_at","lexeme_seeds","replay_entry"].iter().enumerate().map(|(i,k)|(k.to_string(),crate::obj!("calls":n(CALLS[i].load(Ordering::Relaxed) as usize),"seconds":f(NS[i].load(Ordering::Relaxed) as f64/1e9)))).collect()) }
'''
(BASE/"src/metrics.rs").write_text(metrics,encoding="utf8")
for file in ["main.rs","lib.rs"]:
 p=BASE/"src"/file;t=p.read_text();t+="\nmod metrics;\n"
 if file=="main.rs":t=t.replace('"cache":m.cache_info(),','"cache":m.cache_info(),"io_profile":crate::metrics::snapshot(),').replace("P81-STANDALONE-RUST-v1","P82-DEVELOPMENT")
 p.write_text(t,encoding="utf8")
for file,items in [("tables.rs",[("get","key:&str","Option<Vec<u8>>","key",0)]),("lexicon.rs",[("at","id:u32","Lexeme","id",1),("seeds","word:&str","(usize,Vec<Lexeme>)","word",2),("replay_entry","id:&str","Option<Lexeme>","id",3)])]:
 p=BASE/"src"/file;t=p.read_text()
 for name,arg,out,param,index in items:
  signature=f"pub fn {name}(&mut self,{arg})->io::Result<{out}>{{"
  assert signature in t,(file,signature)
  replacement=f"pub fn {name}(&mut self,{arg})->io::Result<{out}>{{let started=std::time::Instant::now();let result=self.{name}_profile_body({param});crate::metrics::record({index},started.elapsed().as_nanos());result}}\n fn {name}_profile_body(&mut self,{arg})->io::Result<{out}>{{"
  t=t.replace(signature,replacement)
 p.write_text(t,encoding="utf8")
setup=dict(stage="P82",created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope="Measure and reduce bounded runtime disk-read overhead without changing P21/P78/P81 candidates, weights, IDs, limits or decisions. No f32 packing, no new training, no Python in runtime.",P81_receipt_sha256=sha(P81/"release-receipt.json"),P81_files_verified=len(receipt["files_sha256"]),shared_read_only_data=str(P81/"data"),initial_free_bytes=shutil.disk_usage(BASE).free,model_files=receipt["files_sha256"],why_no_model_copy="Only about 87 MiB free on V; immutable P81 data is read in place. New build/test/temp files stay in P82 on V. No old files deleted.")
(BASE/"setup.json").write_text(json.dumps(setup,ensure_ascii=False,indent=2),encoding="utf8")
print("P82 SETUP PASS",len(receipt["files_sha256"]),"protected files; free MiB",shutil.disk_usage(BASE).free/2**20)

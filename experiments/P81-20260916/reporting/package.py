"""Assemble and independently exercise the shipped Python-free package."""
import sys,time,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p81_common import *
from benchmark import inventory
from client import first_difference
assert read(BASE/"results/final-protection.json")["status"]=="PASS"
PACKAGE=BASE/"release/TurkTokenizer-P81"
assert not PACKAGE.exists()
(PACKAGE/"bin").mkdir(parents=True)
manifest=read(BASE/"results/data-manifest.json")
for rel,h in manifest["files_sha256"].items():
 target=PACKAGE/"data"/rel
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(BASE/"data"/rel,target)
 assert sha(target)==h
exe=PACKAGE/"bin/turktokenizer.exe"
shutil.copy2(BASE/"bin/turktokenizer-v1.exe",exe)
assert sha(exe)==read(BASE/"results/build-v1.json")["binary_sha256"]
shutil.copy2(BASE/"reporting/PACKAGE-README.md",PACKAGE/"README.md")
write(PACKAGE/"provenance.json",dict(implementation="P81-STANDALONE-RUST-v1",reference="P21 stable / P78",source_protocol_sha256=sha(BASE/"protocol-v1.json"),source_workspace=str(BASE),runtime_data_sha256=manifest["files_sha256"],binary_sha256=sha(exe),python_required=False,weight_packing=False,vocabulary_size=345127,license_note="Existing source and data attributions remain in the original project. This record adds no new license grant."))
env=os.environ.copy()
env.update(PATH=str(Path(os.environ["SystemRoot"])/"System32"),PYTHONHOME=str(BASE/"tmp/no-python-here"))
env.pop("PYTHONPATH",None)
p=subprocess.Popen([str(exe),"--jsonl"],cwd=BASE/"tmp",env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def call(op,**kw):
 p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False,separators=(",",":"))+"\n").encode());p.stdin.flush()
 line=p.stdout.readline()
 assert line,(p.poll(),p.stderr.read())
 response=json.loads(line);assert response.get("ok"),response
 return response["result"]
started=time.perf_counter()
try:
 loaded=call("info");before=inventory(p.pid)
 assert loaded["python_required"] is False
 docs=read(BASE/"fixtures/corpus.json");samples=[]
 with (BASE/"results/packaged-encode-all.jsonl").open("x",encoding="utf8") as out:
  for i,d in enumerate(docs,1):
   ids=call("encode",text=d["text"])
   assert ids==d["expected"],d["id"]
   assert call("decode",ids=ids)==d["text"],d["id"]
   out.write(json.dumps(dict(id=d["id"],ids_equal=True,utf8_equal=True))+"\n")
   if i%25==0 or i==len(docs):
    out.flush();info=call("info");samples.append(dict(documents=i,info=info))
    print("PACKAGED ENCODE",i,"/",len(docs),"sec",round(time.perf_counter()-started,1),"MiB",round(info["memory"]["working_set_bytes"]/2**20,3),flush=True)
 final_encode=call("info");after=inventory(p.pid)
 for row in read(BASE/"fixtures/smoke.json"):
  assert first_difference(row["result"],call("analyze",text=row["text"])) is None
 final_analysis=call("info")
 write(BASE/"results/packaged-runtime.json",dict(status="PASS",documents=len(docs),full_smoke_results=12,all_ids_and_utf8_equal=True,loaded=loaded,encode_samples=samples,final_encode=final_encode,final_analysis=final_analysis,inventory_before=before,inventory_after=after,seconds_with_verification=time.perf_counter()-started,default_data_discovery=True,clean_environment=dict(PATH=env["PATH"],PYTHONHOME=env["PYTHONHOME"],pythonpath_removed="PYTHONPATH" not in env),binary_sha256=sha(exe),scope="Native application only. All 2084 documents encode/decode in one long-lived process, then 12 rich analyses. Parent Python fixture harness is external; application has no child process or Python DLL. Not a speed benchmark."))
finally:
 p.stdin.close();code=p.wait(timeout=30);stderr=p.stderr.read()
 assert code==0,(code,stderr)
assert not list(PACKAGE.rglob("*.py"))
paths=sorted(p for p in PACKAGE.rglob("*") if p.is_file())
write(PACKAGE/"manifest.json",dict(files_sha256={p.relative_to(PACKAGE).as_posix():sha(p) for p in paths},bytes=sum(p.stat().st_size for p in paths),binary_sha256=sha(exe),data_bytes=manifest["bytes"]))
print("PORTABLE PACKAGE PASS",PACKAGE,flush=True)

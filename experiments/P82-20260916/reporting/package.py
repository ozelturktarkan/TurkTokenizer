import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p82_common import *
from client import first_difference
from benchmark import inventory
assert read(BASE/"results/final-protection.json")["status"]=="PASS"
PACKAGE=BASE/"release/TurkTokenizer-P82"
assert not PACKAGE.exists()
(PACKAGE/"bin").mkdir(parents=True)
exe=PACKAGE/"bin/turktokenizer.exe";shutil.copy2(BASE/"bin/turktokenizer-v1.exe",exe)
shutil.copy2(BASE/"reporting/PACKAGE-README.md",PACKAGE/"README.md")
assert sha(exe)==read(BASE/"results/build-v1.json")["binary_sha256"]
manifest=read(BASE/"results/data-manifest.json")
for n,h in manifest["files_sha256"].items():assert sha(DATA/n)==h,n
env=os.environ.copy()
env.update(PATH=str(Path(os.environ["SystemRoot"])/"System32"),PYTHONHOME=str(BASE/"tmp/no-python"))
env.pop("PYTHONPATH",None)
p=subprocess.Popen([str(exe),"--data",str(DATA),"--jsonl"],cwd=BASE/"tmp",env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
def call(op,**kw):
 p.stdin.write((json.dumps(dict(op=op,**kw),ensure_ascii=False)+"\n").encode());p.stdin.flush()
 r=json.loads(p.stdout.readline());assert r.get("ok"),r
 return r["result"]
try:
 loaded=call("info");assert loaded["cache"]["payload_limit"]==4194304
 for row in read(BASE/"fixtures/smoke.json"):
  result=call("analyze",text=row["text"])
  assert first_difference(result,row["result"]) is None
  assert call("encode",text=row["text"])==row["result"]["input_ids"]
  assert call("decode",ids=row["result"]["input_ids"])==row["text"]
 proof=inventory(p.pid);info=call("info")
finally:
 p.stdin.close();code=p.wait(timeout=30);err=p.stderr.read();assert code==0,(code,err)
write(BASE/"results/package-check.json",dict(status="PASS",full_smoke_results=12,encode_decode_equal=True,default_cache_4mib=True,inventory=proof,loaded=loaded,final=info,clean_path_without_python=True,shared_read_only_data=str(DATA),binary_sha256=sha(exe)))
write(PACKAGE/"provenance.json",dict(implementation="P82-STANDALONE-RUST-v1",P81_reference_receipt_sha256=sha(P81/"release-receipt.json"),P82_protocol_sha256=sha(BASE/"protocol-v1.json"),shared_model_data=str(DATA),shared_model_sha256=manifest["files_sha256"],model_files_copied=False,python_required=False,weights_packed=False,binary_sha256=sha(exe)))
paths=sorted(p for p in PACKAGE.rglob("*") if p.is_file())
write(PACKAGE/"manifest.json",dict(files_sha256={p.relative_to(PACKAGE).as_posix():sha(p) for p in paths},bytes=sum(p.stat().st_size for p in paths),shared_data_is_required=True))
print("P82 PACKAGE PASS",PACKAGE,flush=True)

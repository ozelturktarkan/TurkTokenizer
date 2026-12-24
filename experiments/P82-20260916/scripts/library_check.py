import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p82_common import *
def build(name,args):
 with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as log:
  r=subprocess.run([str(RUST),*args],cwd=BASE,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 assert r.returncode==0,name
flags=["--edition=2021","-C","opt-level=3","-C","strip=symbols","-C","panic=abort","-C","codegen-units=1"]
library=BASE/"bin/libturktokenizer_p82.rlib";example=BASE/"bin/roundtrip.exe"
build("library-v1",[str(BASE/"src/lib.rs"),"--crate-name","turktokenizer_p82","--crate-type","rlib",*flags,"-o",str(library)])
build("example-v1",[str(BASE/"examples/roundtrip.rs"),"--extern","turktokenizer_p82="+str(library),*flags,"-o",str(example)])
r=subprocess.run([str(example),str(DATA),"Çocuklar sessizce geldiler."],cwd=BASE/"tmp",env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,r.stderr
expected=next(x["result"]["input_ids"] for x in read(BASE/"fixtures/smoke.json") if x["text"]=="Çocuklar sessizce geldiler.")
assert json.loads(r.stdout)==expected
write(BASE/"results/library-v1.json",dict(status="PASS",method="Direct offline rustc rlib and example builds to keep temporary artifacts within available V space; no third party crates",library_sha256=sha(library),example_sha256=sha(example),encode_decode_analyze_equal=True,stdout=r.stdout.decode().strip()))
print("RUST LIBRARY PASS",flush=True)

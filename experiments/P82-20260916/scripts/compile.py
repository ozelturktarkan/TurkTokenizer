import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p82_common import *
label=sys.argv[1] if len(sys.argv)>1 else "dev01"
args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin"/f"turktokenizer-{label}.exe")]
with (BASE/"logs"/f"compile-{label}.log").open("x",encoding="utf8") as log:
 result=subprocess.run(args,cwd=BASE,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print("COMPILE",label,result.returncode,flush=True)
if result.returncode:print((BASE/"logs"/f"compile-{label}.log").read_text(encoding="utf8"))
else:write(BASE/"results"/f"build-{label}.json",dict(binary_sha256=sha(BASE/"bin"/f"turktokenizer-{label}.exe"),sources={p.name:sha(p) for p in (BASE/"src").glob("*.rs")},arguments=args))
sys.exit(result.returncode)

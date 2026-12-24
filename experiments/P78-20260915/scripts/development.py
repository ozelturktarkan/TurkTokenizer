import sys,ast,time
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/"scripts"))
from p78_support import *
from bridge import install
def compile_dev():
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_rules_dev.exe")]
 r=subprocess.run(args,cwd=BASE,env=os.environ,capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 (BASE/"logs/compile-development.log").write_text(r.stdout+r.stderr,encoding="utf8")
 assert r.returncode==0,r.stdout+r.stderr
 print("DEVELOPMENT COMPILE PASS",flush=True)
if sys.argv[1]=="compile":compile_dev()
else:
 import optimized_p68
 m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client(development=True);restore,counter=install(m,c)
 try:
  for text in ["Çocuklar sessizce geldiler.","Kitabımı okudum. Ankara'ya gidiyoruz.","Ben sana söyledim. Yiyin, yapabilirsiniz.","Suların rengi değişiyordu. Evimizdeyiz."]:
   actual=m.analyze_sentence(text);assert m.decode(actual["input_ids"])==text
   print("DEVELOPMENT TEXT PASS",text,flush=True)
  status=dict(status="PASS",counter=counter,memory=c.close())
 except BaseException as e:
  status=dict(status="FAIL",error=repr(e));raise
 finally:
  restore();assert m.verify_integrity();m.close()
  status.update(source_sha256={p.name:sha(p) for p in (BASE/"src").glob("*.rs")},binary_sha256=sha(BASE/"bin/a1_rules_dev.exe"))
  i=1
  while (BASE/f"results/development-smoke-{i:03}.json").exists():i+=1
  write(BASE/f"results/development-smoke-{i:03}.json",status)
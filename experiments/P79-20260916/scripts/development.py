import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
def compile_dev():
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_search_dev.exe")]
 r=subprocess.run(args,cwd=BASE,env=os.environ,capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 i=1
 while (BASE/f"logs/compile-development-{i:03}.log").exists():i+=1
 (BASE/f"logs/compile-development-{i:03}.log").write_text(r.stdout+r.stderr,encoding="utf8")
 assert r.returncode==0,r.stdout+r.stderr
 print("DEVELOPMENT COMPILE PASS",flush=True)
if __name__=="__main__":
 if sys.argv[1]=="compile":compile_dev()
 else:
  import optimized_p68
  from bridge import install
  m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client(development=True);restore,counter=install(m,c)
  try:
   for t in ["Çocuklar sessizce geldiler.","Kitabımı okudum. Ankara'ya gidiyoruz.","Ben sana söyledim. Yiyin, yapabilirsiniz.","Suların rengi değişiyordu. Evimizdeyiz."]:
    r=m.analyze_sentence(t);assert m.decode(r["input_ids"])==t;print("DEVELOPMENT TEXT PASS",t,flush=True)
   result=dict(status="PASS",counters=counter,memory=c.close())
  except BaseException as e:result=dict(status="FAIL",error=repr(e));raise
  finally:
   restore();assert m.verify_integrity();m.close()
   result.update(source_sha256={p.name:sha(p) for p in (BASE/"src").glob("*.rs")},binary_sha256=sha(BASE/"bin/a1_search_dev.exe"))
   i=1
   while (BASE/f"results/development-smoke-{i:03}.json").exists():i+=1
   write(BASE/f"results/development-smoke-{i:03}.json",result)

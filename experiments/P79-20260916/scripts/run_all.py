import sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
def run(script,*args):
 command=[sys.executable,"-I","-B","-u","-X","utf8",str(BASE/"scripts"/script),*args]
 stem=script.removesuffix(".py")+"-"+("-".join(args) if args else "run")
 with (BASE/"logs"/(stem+"-v1.log")).open("x",encoding="utf8") as f:
  p=subprocess.Popen(command,cwd=BASE,env=os.environ,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
  for line in p.stdout:f.write(line);f.flush();print(line,end="",flush=True)
  assert p.wait()==0,(script,args,"see preserved log")
if __name__=="__main__":
 run("compile.py")
 run("helpers.py")
 run("experiment.py","pilot")
 run("experiment.py","regression")
 run("warm_stress.py")
 run("performance.py")
 print("P79 ALL RUNS PASS",flush=True)

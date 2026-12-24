import sys
from pathlib import Path
b=Path(__file__).resolve().parents[1];sys.path.insert(0,str(b/"scripts"))
from p78_support import *
q=b/"src/main.rs";s=q.read_text()
s="mod rule_values;mod rule_data;mod rule_transition;mod rule_context;mod rules;\n"+s.replace("P77A23v1","P78A23v1")
needle="            1|3=>{"
assert s.count(needle)==1
s=s.replace(needle,"            29..=34=>rules::command(cmd,&mut input,&mut out,&mut lex,&mut surface)?,\n"+needle)
q.write_text(s,encoding="utf8")
q=b/"scripts/p78_support.py";s=q.read_text().replace('str(P77/"data"),str(BASE/"data")]','str(P77/"data")]');q.write_text(s,encoding="utf8")
q=b/"src/rule_values.rs";s=q.read_text().replace('#[derive(Clone,Debug)]\npub struct Out','}\n#[derive(Clone,Debug)]\npub struct Out');q.write_text(s,encoding="utf8")
q=b/"src/rule_transition.rs";s=q.read_text().replace('fresh(n,"ADJ","N",Vec::new(),"","Sing","",n.cop,n.deriv+1)','fresh(n,"ADJ","N",Vec::new(),"","Sing","",n.deriv+1)');q.write_text(s,encoding="utf8")
args=[str(RUST),str(b/"src/main.rs"),"--edition=2021","--emit=metadata","-o",str(b/"bin/development.rmeta")]
r=subprocess.run(args,cwd=b,env=os.environ,capture_output=True,text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
(b/"logs/typecheck-development.log").write_text(r.stdout+r.stderr,encoding="utf8")
print(r.stdout+r.stderr);assert r.returncode==0
print("RUST TYPECHECK PASS")
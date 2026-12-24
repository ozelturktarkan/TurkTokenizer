import sys
from pathlib import Path
b=Path(__file__).resolve().parents[1]
old=(b.parent/"P76-20260915/scripts/experiment_v2.py").read_text()
p=b/"scripts/experiment.py"
text=p.read_text()+"\n"+old[old.index("def oracle():"):old.index("def basics():")]
text+="\n"+old[old.index("def pilot():"):]
text=text.replace("a1_lexicon_v2.exe","a1_surface_v1.exe").replace("-v2.json","-v1.json").replace("binary-v2","binary-v1")
p.write_text(text,encoding="utf8")
w=(b.parent/"P76-20260915/scripts/warm_stress_v2.py").read_text()
w=w.replace("p76_support_v2","p77_support").replace("bridge_v2","bridge").replace("experiment_v2","experiment")
w=w.replace("-v2.json","-v1.json").replace("a1_lexicon_v2.exe","a1_surface_v1.exe")
w=w.replace("native A1 lexical lookup/admission","native A1 lexical lookup/admission and initial/classes/changed-stem/prefix")
(b/"scripts/warm_stress.py").write_text(w,encoding="utf8")
(b/"scripts/cases.py").write_bytes((b.parent/"P76-20260915/scripts/cases.py").read_bytes())
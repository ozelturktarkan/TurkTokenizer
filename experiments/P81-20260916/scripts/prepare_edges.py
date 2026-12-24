import sys,ast,copy,sqlite3,pickle,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
from p60_support import object_digest,CASES
started=time.perf_counter()
helpers=ast.parse((P78/"scripts/helpers.py").read_text(encoding="utf-8-sig"))
words=next(ast.literal_eval(n.value) for n in ast.walk(helpers) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="words" for t in n.targets))
words+= ["","'","’","''","'ev","ev'","e'v'in","123","a-b","iki söz"," \t","\x00","İ","I","I\u0307","Â","ΣΟΣ","𐐀","Ankara’Ya","TBMM'YE","kitâbım","a"*100]
extra=["ev,iş", "(ev) [iş] {okul}", "Prof. Dr. A.B.'nin kitabı.", "1. ev; 12.30'da geldi.", "foo_bar(x) a@b.c", "http://örnek.tr/a?q=1 😊", "İ ı I i I\u0307 ΣΟΣ 𐐀", "a"*128,"a"*129,"a"*257,"🙂"*257,"a\x00b\t\r\n", "Evlerimizdeki çocuklar kitaplarını okuyor.", "Zeytinyağlarımızdan hanımeline kadar.", "Ankara'ya Ankara’ya ANKARA'YA ankara'ya", "Türkçeleştiremediklerimizden misiniz?"]
tick=chr(96);extra += [tick+"evler"+tick,tick*3+"\nhttp://x\n"+tick*3,"~~~tr\nevler\r\n~~~\nson", "a\u00a0b\u2028c\u200bd"]
import optimized_p68
m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));p=m._provider._provider
raws=[];candidates=[];texts=[]
try:
 for raw in words:
  raws.append(dict(text=raw,sha256=object_digest(p.analyze(raw))))
  candidates.append(dict(text=raw,sha256=object_digest(p.candidates(raw))))
 for raw in CASES+extra:
  result=m.analyze_sentence(raw);texts.append(dict(text=raw,result=result))
 assert m.verify_integrity()
finally:m.close()
# Reuse the already reviewed independent plain oracle construction, not its runtime module.
tree=ast.parse((P79/"scripts/experiment.py").read_text(encoding="utf-8-sig"));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="oracle")
fn.body=[n for n in fn.body if not isinstance(n,ast.Assert)]
scope=dict(sqlite3=sqlite3,pickle=pickle,P70=BASE.parent/"P70-20260915")
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),"<p81-plain-oracle>","exec"),scope)
bp,_=scope["oracle"]();caps=[(20000,256,20)]+[(n,256,20) for n in [0,1,2,5,10,50]]+[(20000,n,20) for n in [0,1,2,3]]+[(20000,256,n) for n in [0,1,2,3]]+[(1,1,1),(5,2,2),(20000,1,0)]
budget_words=["ev","evlerimizden","gel","geldiler","yaptıkları","benim","suyunu","Ankara'ya","TBMM'ye","biricik","değilim","Türkçeleştiremediklerimizden","","'ev","123","bilinmeyenxyz"]
budgets=[]
for limits in caps:
 bp.max_nodes,bp.max_candidates,bp.max_steps=limits
 for raw in budget_words:
  bp._cache={};r=bp.analyze(raw);budgets.append(dict(text=raw,limits=limits,sha256=object_digest(r),complete=r["search_complete"]))
write(BASE/"fixtures/edges.json",dict(raws=raws,candidates=candidates,texts=texts,budgets=budgets,source="unchanged P21 Python oracle; development fixtures only",seconds=time.perf_counter()-started))
print("EDGE FIXTURES",len(raws),len(candidates),len(texts),len(budgets),flush=True)

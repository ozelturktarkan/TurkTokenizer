import sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE/"scripts"))
from p78_support import *
p=read(BASE/"data/reference-small.json")
rows=list(p["rows"].values());indices={r["id"]:i for i,r in enumerate(rows)}
def s(x):return json.dumps(x,ensure_ascii=False).replace("\\u0000","\\0")
def arr(xs):return "&["+",".join(s(x) for x in xs)+"]"
def opt(x):return "None" if x is None else "Some("+s(x)+")"
def val(x):
 if x is None:return "Lit::Null"
 if isinstance(x,bool):return "Lit::Bool("+str(x).lower()+")"
 if isinstance(x,str):return "Lit::Str("+s(x)+")"
 if isinstance(x,int):return "Lit::Int("+str(x)+")"
 if isinstance(x,list):return "Lit::List(&["+",".join(val(v) for v in x)+"])"
 raise TypeError(x)
def cond(c):return "Cond{field:"+s(c["field"])+",op:"+s(c["op"])+",value:"+val(c["value"])+"}"
head="""use crate::rule_values::Val;
pub enum Lit {Null,Str(&'static str),Bool(bool),Int(i64),List(&'static [Lit])}
impl Lit{pub fn value(&self)->Val{match self{Self::Null=>Val::Null,Self::Str(s)=>Val::s(s),Self::Bool(b)=>Val::Bool(*b),Self::Int(n)=>Val::Int(*n),Self::List(xs)=>Val::List(xs.iter().map(Self::value).collect())}}}
pub struct Cond {pub field:&'static str,pub op:&'static str,pub value:Lit}
pub struct Row {pub id:&'static str,pub surface:Option<&'static str>,pub class:&'static str,pub mids:&'static[&'static str],pub input:&'static[&'static str],pub output:&'static[&'static str],pub pattern:Option<&'static str>,pub enabled:bool,pub kind:&'static str,pub policy:&'static str,pub family:&'static str,pub license:&'static str,pub roots:&'static[&'static str],pub handler:&'static str,pub left:&'static[Cond],pub right:&'static[Cond],pub licensed:bool}
impl Row {pub fn suffix(&self)->&str{self.surface.unwrap_or("")}pub fn exact(&self)->bool{self.policy=="EXACT_LEXICAL_BASES_ONLY"}pub fn surface_row(&self)->crate::surface::Row{crate::surface::Row{id:self.id.into(),suffix:self.suffix().into(),class:self.class.into(),exact:self.exact(),verb:self.output.contains(&"VERB")}}}
pub static ROWS:&[Row]=&[
"""
out=[head]
for r in rows:
 fields=dict(id=s(r["id"]),surface=opt(r["surface"]),**{"class":s(r["class_tag"])},mids=arr(r["morpheme_ids"]),input=arr(r["input_pos"]),output=arr(r["output_pos"]),pattern=opt(r["realization_pattern"]),enabled=str(r["generator_enabled"]).lower(),kind=s(r["record_kind"]),policy=s(r["generator_policy"]),family=s(r.get("p21_family","")),license=s(r.get("p9_license","")),roots=arr(r.get("p9_roots",[])),handler=s(r.get("implementation_handler","")),left="&["+",".join(cond(c) for c in r["left_constraints"])+"]",right="&["+",".join(cond(c) for c in r["right_constraints"])+"]",licensed=str(bool(p["licenses"].get(r["id"],{}).get("$set",[]))).lower())
 out.append("Row{"+",".join(k+":"+v for k,v in fields.items())+"},\n")
out.append("];\npub fn by_class(c:&str)->&'static[usize]{match c{\n")
for k,rs in p["by_class"].items():out.append(s(k)+"=>&["+",".join(str(indices[r["id"]]) for r in rs)+"],\n")
out.append('_=>&[]}}\n')
for key in ["pronunciation_sources","reciprocals"]:
 out.append("pub static "+key.upper()+":&[&str]="+arr(sorted(p[key]))+";\n")
out.append("pub fn causative(s:&str)->Option<&'static str>{match s{\n")
for k,v in p["causatives"].items():out.append(s(k)+"=>Some("+s(v)+"),\n")
out.append("_=>None}}\n")
out.append("pub const FLAGS:&[&str]="+arr(sorted(p["flags"]["$set"]))+";\n")
for k in ["p1_circumflex","p1_pronunciation","_allow_repeated"]:out.append("pub const "+k.strip("_").upper()+":bool="+str(p[k]).lower()+";\n")
with (BASE/"src/rule_data.rs").open("x",encoding="utf8") as f:f.write("".join(out))
write(BASE/"data/row-indices.json",indices)
write(BASE/"data/rules-build.json",dict(rows=len(rows),active_rows=sum(map(len,p["by_class"].values())),source_sha256=sha(BASE/"data/reference-small.json"),generated_sha256=sha(BASE/"src/rule_data.rs"),pronunciations=len(p["pronunciation_sources"]),reciprocals=len(p["reciprocals"]),causatives=len(p["causatives"]),flags=p["flags"]["$set"],dynamic_rule_loading=False))
# Visibility-only changes to P77's existing helper module.
q=BASE/"src/surface.rs";t=q.read_text()
t=t.replace("fn licensed(&mut self","pub fn licensed(&mut self")
t=t.replace("pub struct Node {surface:String,pos:String,phase:String,has_ids:bool,mids:Vec<String>}","pub struct Node {pub surface:String,pub pos:String,pub phase:String,pub has_ids:bool,pub mids:Vec<String>}")
t=t.replace("pub struct Row {id:String,suffix:String,class:String,exact:bool,verb:bool}","pub struct Row {pub id:String,pub suffix:String,pub class:String,pub exact:bool,pub verb:bool}")
t=t.replace("fn changed(cfg:","pub fn changed(cfg:").replace("fn prefix(cfg:","pub fn prefix(cfg:")
q.write_text(t,encoding="utf8")
q=BASE/"src/lexicon.rs";t=q.read_text();needle=" pub fn at(&mut self,id:u32)"
insert=' pub fn by_stem(&mut self,key:&str)->io::Result<Vec<Lexeme>>{match self.map(1,key)?{None=>Ok(Vec::new()),Some(b)=>self.refs(&mut Cursor::new(b))}}\n'
assert t.count(needle)==1;t=t.replace(needle,insert+needle);q.write_text(t,encoding="utf8")
print("GENERATED RULES",len(rows),len("".join(out).encode()),flush=True)
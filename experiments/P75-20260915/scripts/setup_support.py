from pathlib import Path
BASE=Path("V:/TurkTokenizer/Deneyler/P75-20260915");P74=BASE.parent/"P74-20260915"
def change(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
s=(P74/"scripts/p74_support.py").read_text(encoding="utf8")
s=change(s,'P73=BASE.parent/"P73-20260915"','P73=BASE.parent/"P73-20260915";P74=BASE.parent/"P74-20260915"')
s=change(s,'("P73",P73,"files_sha256")]:','("P73",P73,"files_sha256"),("P74",P74,"files_sha256")]:')
s=change(s,'str(BASE/"bin/a23_codec_v1.exe"),str(P71/"data/weights-f32.bin"),str(P73/"data"),str(BASE/"data")','str(BASE/"bin/a23_plan_v1.exe"),str(P71/"data/weights-f32.bin"),str(P73/"data"),str(P74/"data")')
s=change(s,'b"P74A23v1"','b"P75A23v1"')
s=change(s,'encode_path=0,boundary=0)','encode_path=0,boundary=0,plan=0,segmentation=0,protected=0)')
s=change(s,' return p\n',''' for name,h in p["shared_files_sha256"].items():assert sha(BASE.parent/name)==h,name
 return p
''')
s=change(s,' def close(self):',''' def span_rows(self):
  kinds=read(BASE/"data/kinds.json");out=[]
  for _ in range(self.u32()):
   lo,hi,kind=struct.unpack("<III",self.take(12));out.append((lo,hi,kinds[kind]))
  return out
 def boundary_rows(self):
  out={}
  for _ in range(self.u32()):
   j,reason,lo,hi,n=struct.unpack("<IIIII",self.take(20))
   out[j]=dict(allowed=reason==0,reason=["P20_SINGLE_WORD_BOUNDARY","P20_UNRESOLVED_ORTHOGRAPHIC_GROUP","P20_UNRESOLVED_ABBREVIATION"][reason],group_start=lo,group_end=hi,morph_members=n)
  return out
 def plans(self,texts):
  from context_p21 import Context,Unit
  kinds=read(BASE/"data/kinds.json")
  for text in texts:
   if not isinstance(text,str):raise TypeError("P19_EXPECTS_UNICODE_TEXT")
   text.encode("utf8")
  self.send(uint(16)+uint(len(texts))+b"".join(packed(t) for t in texts));out=[]
  for text in texts:
   protected=self.span_rows();units=[]
   for _ in range(self.u32()):
    lo,hi,kind,group,index=struct.unpack("<IIIII",self.take(20))
    units.append(Unit(lo,hi,kinds[kind],None if group==0xffffffff else group,None if index==0xffffffff else index))
   groups=tuple(tuple(self.text() for _ in range(self.u32())) for _ in range(self.u32()))
   boundary=self.boundary_rows()
   out.append(dict(plan=Context(text,tuple(units),groups),protected=protected,boundary=boundary))
  self.calls["plan"]+=len(texts);self.calls["boundary"]+=len(texts);return out
 def segment(self,texts,abbreviations=()):
  self.send(uint(17)+uint(len(texts))+b"".join(packed(t) for t in texts)+uint(len(abbreviations))+b"".join(packed(a) for a in abbreviations))
  out=[self.span_rows() for _ in texts];self.calls["segmentation"]+=len(texts);return out
 def protected(self,texts):
  self.send(uint(18)+uint(len(texts))+b"".join(packed(t) for t in texts))
  out=[self.span_rows() for _ in texts];self.calls["protected"]+=len(texts);return out
 def close(self):''')
s=change(s,'Python A1, P19 raw planning/protected spans, JSON preference serialization, result assembly and verifier remain outside; not full tokenizer memory.',
 'P19 raw planning/protected spans and default segmentation now run natively. Python A1, JSON preference serialization, result assembly, type/text adapter and verifier remain outside; not full tokenizer memory.')
(BASE/"scripts/p75_support.py").write_text(s,encoding="utf8")
s=(P74/"scripts/bridge.py").read_text(encoding="utf8").replace("from p74_support import *","from p75_support import *")
s=change(s,' from boundary_p21 import boundaries as original_boundaries',' from boundary_p21 import boundaries as original_boundaries\n from context_p21 import prepare_text as original_prepare\n from s06e_r4bpe import protected_spans as original_protected')
s=change(s,'encode_path=0,boundary_units=0)','encode_path=0,boundary_units=0,plans=0,plan_units=0,plan_words=0,protected_regions=0)')
s=change(s,''' def boundaries(plan):
  expected=original_boundaries(plan);actual=c.boundaries(plan);identical(actual,expected,"boundary")
  counter["boundary_units"]+=len(actual);return actual''',''' latest=[None,None]
 def prepare_text(text):
  expected=original_prepare(text);actual=c.plans([text])[0];plan=actual["plan"]
  identical(plan,expected,"P19 plan");identical(actual["protected"],original_protected(text),"protected spans")
  latest[:]=[plan,actual["boundary"]]
  counter["plans"]+=1;counter["plan_units"]+=len(plan.units)
  counter["plan_words"]+=sum(map(len,plan.groups));counter["protected_regions"]+=len(actual["protected"])
  return plan
 def boundaries(plan):
  assert latest[0] is plan
  expected=original_boundaries(plan);actual=latest[1];identical(actual,expected,"boundary")
  counter["boundary_units"]+=len(actual);return actual''')
s=change(s,'dict(s06e_p21.__dict__,propose=propose,emit=emit)','dict(s06e_p21.__dict__,propose=propose,emit=emit,prepare_text=prepare_text)')
(BASE/"scripts/bridge.py").write_text(s,encoding="utf8")
# Preserve the previous boundary module; emit the same records from valid P19 plans
# without constructing a second unit vector and BTreeMap.
p=BASE/"src/raw.rs";s=p.read_text(encoding="utf8")
start=s.index(" let units:Vec<crate::boundary::Unit>")
end=s.index("\n Ok(())\n}",start)
s=s[:start]+''' boundary_out(w,&p)?;'''+s[end:]
s=s.replace('fn plan_out<W:Write>(w:&mut W,text:&str,p:Plan)','fn plan_out<W:Write>(w:&mut W,_text:&str,p:Plan)')
addition=r'''
fn boundary_out<W:Write>(w:&mut W,p:&Plan)->io::Result<()>{
 let c=&p.chars;let units=&p.units;let mut pos=0;let mut cursor=0;let mut written=0;
 let expected=units.iter().filter(|u|matches!(u.span.kind,1|2)).count();u32_out(w,expected as u32)?;
 while pos<c.len(){
  if space(c[pos]){pos+=1;continue;}let lo=pos;while pos<c.len()&&!space(c[pos]){pos+=1;}let hi=pos;
  while cursor<units.len()&&units[cursor].span.end as usize<=lo{cursor+=1;}
  let mut last=cursor;let mut members=0;
  while last<units.len()&&(units[last].span.start as usize)<hi{if matches!(units[last].span.kind,1|2){members+=1;}last+=1;}
  for (j,u) in units.iter().enumerate().take(last).skip(cursor){
   if !matches!(u.span.kind,1|2){continue;}let start=u.span.start as usize;let end=u.span.end as usize;
   // P19 morph units contain no whitespace and belong to exactly one cluster.
   if start<lo||end>hi{return Err(io::Error::other("P19 morph cluster contract"));}
   let alnum=c[lo..start].iter().chain(&c[end..hi]).any(|ch|crate::text_props::flags(*ch)&2!=0||*ch=='_');
   let mut reason=0;
   if members!=1||alnum{reason=1;}
   else if u.span.kind==2{reason=2;}
   else if c.get(end)==Some(&'.'){
    let raw:String=c[start..end].iter().collect();
    if ["prof","dr","hz","bkz","km","vb","vs","gr","yy"].contains(&crate::text_props::casefold(&raw).as_str())
     ||(end-start==1&&crate::text_props::flags(c[start])&1!=0){reason=2;}
   }
   for v in [j,reason,lo,hi,members]{u32_out(w,v as u32)?;}written+=1;
  }
 }
 if written!=expected{return Err(io::Error::other("boundary count"));}
 Ok(())
}
'''
s=s.replace('fn plan_out<W:Write>',addition+'\nfn plan_out<W:Write>')
p.write_text(s,encoding="utf8")

use std::io;
use crate::{rule_data::{Cond,Lit},rule_values::{Val,Ctx,get}};

// Derived Val equality is type-strict inside lists; bool/int coercion is only at the top.
fn strict(l:&Lit,v:&Val)->bool{
 match(l,v){
  (Lit::Null,Val::Null)=>true,
  (Lit::Str(a),Val::Str(b))=>*a==b.as_str(),
  (Lit::Bool(a),Val::Bool(b))=>a==b,
  (Lit::Int(a),Val::Int(b))=>a==b,
  (Lit::List(a),Val::List(b))=>a.len()==b.len()&&a.iter().zip(b).all(|(a,b)|strict(a,b)),
  _=>false,
 }
}
fn equal(l:&Lit,v:&Val)->bool{
 match(l,v){
  (Lit::Bool(a),Val::Int(b))=>*a as i64==*b,
  (Lit::Int(a),Val::Bool(b))=>*a==*b as i64,
  _=>strict(l,v),
 }
}
fn in_literal(container:&Lit,item:&Val)->io::Result<bool>{
 Ok(match container{
  Lit::List(xs)=>xs.iter().any(|v|equal(v,item)),
  Lit::Str(s)=>if let Val::Str(x)=item{s.contains(x.as_str())}else{return Err(io::Error::other("non-string substring operand"));},
  _=>return Err(io::Error::other("non-container predicate operand")),
 })
}
fn in_value(container:&Val,item:&Lit)->io::Result<bool>{
 Ok(match container{
  Val::List(xs)=>xs.iter().any(|v|equal(item,v)),
  Val::Set(xs)=>if let Lit::Str(s)=item{xs.iter().any(|x|x.as_str()==*s)}else{false},
  Val::Str(s)=>if let Lit::Str(x)=item{s.contains(*x)}else{return Err(io::Error::other("non-string substring operand"));},
  _=>return Err(io::Error::other("non-container predicate operand")),
 })
}
fn borrowed(field:&str,op:&str,value:&Lit,ctx:&Ctx)->io::Result<Option<bool>>{
 let Some(x)=get(ctx,field)else{return Ok(None);};
 Ok(Some(match op{
  "eq"=>equal(value,x),"ne"=>!equal(value,x),
  "in"=>in_literal(value,x)?,"not_in"=>!in_literal(value,x)?,
  "contains"=>in_value(x,value)?,
  _=>return Err(io::Error::other("unknown predicate operation")),
 }))
}
pub fn test(c:&Cond,ctx:&Ctx)->io::Result<Option<bool>>{
 let result=borrowed(c.field,c.op,&c.value,ctx);
 #[cfg(literal_oracle)] {
  let old=crate::rule_values::predicate(c.field,c.op,&c.value.value(),ctx);
  assert_eq!(signature(&result),signature(&old),"literal predicate {} {}",c.field,c.op);
  use std::sync::atomic::Ordering::Relaxed;
  LITERAL_COUNTS[0].fetch_add(1,Relaxed);
  if matches!(result,Ok(None)){LITERAL_COUNTS[1].fetch_add(1,Relaxed);}
  if result.is_err(){LITERAL_COUNTS[2].fetch_add(1,Relaxed);}
  LITERAL_COUNTS[match c.op{"eq"=>3,"ne"=>4,"in"=>5,"not_in"=>6,"contains"=>7,_=>8}].fetch_add(1,Relaxed);
 }
 result
}
#[cfg(literal_oracle)]
fn signature(r:&io::Result<Option<bool>>)->Result<Option<bool>,(io::ErrorKind,String)>{
 r.as_ref().map(|x|*x).map_err(|e|(e.kind(),e.to_string()))
}
#[cfg(literal_oracle)]
static LITERAL_COUNTS:[std::sync::atomic::AtomicU64;9]=[const{std::sync::atomic::AtomicU64::new(0)};9];
#[cfg(literal_oracle)]
pub fn counts()->[u64;9]{LITERAL_COUNTS.each_ref().map(|x|x.load(std::sync::atomic::Ordering::Relaxed))}
#[cfg(literal_oracle)]
pub fn self_check()->[u64;4]{
 static LITERALS:&[Lit]=&[
  Lit::Null,Lit::Bool(false),Lit::Bool(true),Lit::Int(-1),Lit::Int(0),Lit::Int(1),Lit::Int(2),
  Lit::Str(""),Lit::Str("a"),Lit::Str("çağrı"),Lit::Str("çağrılar"),Lit::Str("\0"),
  Lit::List(&[]),Lit::List(&[Lit::Bool(true)]),Lit::List(&[Lit::Int(1)]),
  Lit::List(&[Lit::Null,Lit::Str("a"),Lit::Bool(false),Lit::Int(0)]),
  Lit::List(&[Lit::List(&[Lit::Bool(true),Lit::Int(1)]),Lit::Str("çağrı")]),
  Lit::List(&[Lit::List(&[Lit::Int(1),Lit::Bool(true)]),Lit::Str("çağrı")]),
 ];
 let mut values:Vec<Val>=LITERALS.iter().map(Lit::value).collect();
 values.extend([Val::Set(vec![]),Val::Set(vec!["a".into(),"çağrı".into()]),Val::List(vec![Val::Set(vec!["a".into()])])]);
 let literals:Vec<&Lit>=LITERALS.iter().chain(crate::rule_data::ROWS.iter().flat_map(|r|r.left.iter().chain(r.right)).map(|c|&c.value)).collect();
 let mut checks=[0u64;4];
 for lit in literals{
  for value in &values{
   // Duplicate context keys verify that first-match lookup stays the same.
   let ctx=vec![("target".into(),value.clone()),("target".into(),Val::Str("ignored".into()))];
   for field in ["target","missing"]{
    for op in ["eq","ne","in","not_in","contains","unknown"]{
     let fast=borrowed(field,op,lit,&ctx);
     let slow=crate::rule_values::predicate(field,op,&lit.value(),&ctx);
     assert_eq!(signature(&fast),signature(&slow),"synthetic predicate {field} {op}");
     checks[0]+=1;
     if fast.is_err(){checks[1]+=1;}
     if matches!(fast,Ok(None)){checks[2]+=1;}
     if matches!(value,Val::List(_)){checks[3]+=1;}
    }
   }
  }
 }
 assert!(checks.iter().all(|n|*n>0));checks
}

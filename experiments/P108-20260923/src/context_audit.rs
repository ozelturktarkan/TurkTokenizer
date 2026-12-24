use std::{borrow::Cow,collections::hash_map::DefaultHasher,hash::{Hash,Hasher},sync::atomic::{AtomicU64,Ordering::Relaxed}};
use crate::rule_values::{Ctx,Val,put,get,ctx_read,ctx_write};
static CHECKS:[AtomicU64;9]=[const{AtomicU64::new(0)};9];
pub fn counts()->[u64;9]{CHECKS.each_ref().map(|x|x.load(Relaxed))}
pub fn check(new:&Ctx,old:&Ctx){
 assert_eq!(new,old,"full context fields/order/value");assert_eq!(new.len(),26);
 let borrowed=new.iter().filter(|(k,_)|matches!(k,Cow::Borrowed(_))).count();
 let old_owned=old.iter().filter(|(k,_)|matches!(k,Cow::Owned(_))).count();
 assert_eq!(borrowed,26);assert_eq!(old_owned,26);
 let cap=|c:&Ctx|c.iter().map(|(k,_)|if let Cow::Owned(s)=k{s.capacity()}else{0}).sum::<usize>();
 let nums=[1,new.len(),borrowed,new.len()-borrowed,old_owned,cap(new),cap(old),new.capacity()*std::mem::size_of::<(Cow<'static,str>,Val)>(),old.capacity()*std::mem::size_of::<(Cow<'static,str>,Val)>()];
 for(i,n)in nums.iter().enumerate(){CHECKS[i].fetch_add(*n as u64,Relaxed);}
}
fn hashed<T:Hash>(x:&T)->u64{let mut h=DefaultHasher::new();x.hash(&mut h);h.finish()}
pub fn self_check()->[u64;5]{
 static KEYS:[&str;6]=["","lexeme","next_record","çığ","a\0b","🚀"];
 let mut counts=[0u64;5];
 for i in 0..256{
  let mut legacy:Vec<(String,Val)>=(0..i%32).map(|j|(KEYS[j%6].into(),match j%6{
   0=>Val::Null,1=>Val::Str(format!("çığ-{i}-{j}")),2=>Val::Bool(j%2==0),
   3=>Val::List(vec![Val::Int(j as i64),Val::Bool(true)]),
   4=>Val::Set(vec!["a".into(),"çağrı".into()]),_=>Val::Int(-(j as i64)),
  })).collect();
  let mut owned:Ctx=legacy.iter().map(|(k,v)|(Cow::Owned(k.clone()),v.clone())).collect();
  let mut borrowed:Ctx=legacy.iter().enumerate().map(|(j,(_,v))|(Cow::Borrowed(KEYS[j%6]),v.clone())).collect();
  assert_eq!(borrowed,owned);assert_eq!(hashed(&legacy),hashed(&borrowed));counts[0]+=1;counts[2]+=1;
  assert_eq!(crate::search_json::object(&borrowed),crate::search_json::object(&owned));
  let mut a=Vec::new();let mut b=Vec::new();ctx_write(&borrowed,&mut a).unwrap();ctx_write(&owned,&mut b).unwrap();assert_eq!(a,b);
  let back=ctx_read(&mut a.as_slice()).unwrap();assert_eq!(back,borrowed);assert!(back.iter().all(|(k,_)|matches!(k,Cow::Owned(_))));counts[1]+=1;
  for key in ["lexeme".to_string(),format!("dynamic-{i}")]{let v=Val::Int(i as i64);
   put(&mut borrowed,&key,v.clone());put(&mut owned,&key,v.clone());
   if let Some((_,old))=legacy.iter_mut().find(|(k,_)|*k==key){*old=v;}else{legacy.push((key,v));}
  }
  assert_eq!(borrowed,owned);let saved=borrowed.clone();drop(borrowed);
  assert_eq!(get(&saved,&format!("dynamic-{i}")),Some(&Val::Int(i as i64)));counts[4]+=1;
  let mut sorted=saved;sorted.sort_by(|a,b|a.0.cmp(&b.0));legacy.sort_by(|a,b|a.0.cmp(&b.0));
  assert!(sorted.iter().zip(&legacy).all(|((a,b),(c,d))|a.as_ref()==c.as_str()&&b==d));counts[3]+=1;
  assert_eq!(hashed(&sorted),hashed(&legacy));counts[2]+=1;
 }
 assert!(counts.iter().all(|x|*x>0));counts
}

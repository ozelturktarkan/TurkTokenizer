extern crate turktokenizer_p82 as p82;
#[path="../../P100-20260917/src/engine/json.rs"]mod oracle;
#[path="oracle_primitives.rs"]mod search_json;
use std::io::{self,BufRead};
fn main()->io::Result<()>{
 if std::env::args().nth(1).as_deref()==Some("--invalid"){
  let mut count=0usize;
  for line in io::stdin().lock().lines(){
   let wrapper=p82::json::parse(&line?)?;let input=wrapper.string()?;
   match (oracle::parse(input),p82::json::parse(input)){
    (Err(a),Err(b))=>assert_eq!(a.to_string(),b.to_string(),"error differs at {}",count),
    _=>panic!("invalid case {} accepted by one or both parsers",count)
   }
   count+=1;
  }
  println!("{{\"status\":\"PASS\",\"error_cases\":{count}}}");return Ok(());
 }

 let mut count=0usize;let mut comparisons=0usize;let mut total_bytes=0usize;
 let mut old_capacity=[0usize;2];let mut new_capacity=[0usize;2];
 for line in io::stdin().lock().lines(){
  let line=line?;let a=oracle::parse(&line)?;let b=p82::json::parse(&line)?;
  for (i,spaces) in [false,true].into_iter().enumerate(){
   let old=a.dump_with_spaces(spaces);let new=b.dump_with_spaces(spaces);
   assert_eq!(old,new,"JSON bytes differ at case {} spaces {}",count,spaces);
   assert_eq!(b,p82::json::parse(&new)?,"roundtrip case {}",count);
   if !spaces{assert_eq!(new,b.dump());assert_eq!(old,a.dump());}
   total_bytes+=new.len();old_capacity[i]+=old.capacity();new_capacity[i]+=new.capacity();comparisons+=1;
  }
  count+=1;
 }
 println!("{{\"status\":\"PASS\",\"cases\":{count},\"byte_comparisons\":{comparisons},\"roundtrips\":{comparisons},\"serialized_bytes\":{total_bytes},\"old_capacity\":{:?},\"new_capacity\":{:?}}}",old_capacity,new_capacity);Ok(())
}

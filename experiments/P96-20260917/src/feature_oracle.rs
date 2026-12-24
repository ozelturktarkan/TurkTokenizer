extern crate turktokenizer_p82 as p82;
#[path="../../P95-20260917/src/engine/unicode.rs"]mod unicode;
#[path="../../P95-20260917/src/engine/features.rs"]mod oracle;
#[path="engine/features.rs"]mod proposed;
use std::io::{self,BufRead};
fn main()->io::Result<()>{
 let mut count=0usize;let mut errors=0usize;let mut feature_count=0usize;
 for line in io::stdin().lock().lines(){
  let v=p82::json::parse(&line?)?;let words:Vec<String>=v.get("words").array().iter().map(|x|x.text().to_owned()).collect();let i=v.get("index").usize()?;let key=v.get("key").string()?;
  let a=oracle::extract(&words,i,key);let group=proposed::group(&words);let b=proposed::prepare_group_at(&group,i).and_then(|p|proposed::path(key).and_then(|parsed|proposed::extract_prepared(&p,&parsed)));
  match(a,b){(Ok(a),Ok(b))=>{assert_eq!(a,b,"feature arrays differ at case {}",count);assert_eq!(a,proposed::extract(&words,i,key)?);let prepared=proposed::prepare(&words,i)?;let parsed=proposed::path(key)?;assert_eq!(a,proposed::extract_prepared(&prepared,&parsed)?);feature_count+=a.0.len()+a.1.len();},(Err(a),Err(b))=>{assert_eq!(a.to_string(),b.to_string());errors+=1;},_=>panic!("error mismatch at case {}",count)}
  count+=1;
 }
 println!("{{\"status\":\"PASS\",\"cases\":{count},\"error_cases\":{errors},\"exact_crc_features\":{feature_count}}}");Ok(())
}
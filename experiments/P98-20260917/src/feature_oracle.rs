extern crate turktokenizer_p82 as p82;
#[path="../../P97-20260917/src/engine/unicode.rs"]mod unicode;
#[path="../../P97-20260917/src/engine/features.rs"]mod oracle;
#[path="engine/features.rs"]mod proposed;
use std::io::{self,BufRead};
fn reference(local:Vec<u32>,context:Vec<u32>)->Vec<u32>{
 fn unique(mut v:Vec<u32>)->Vec<u32>{v.sort_unstable();v.dedup();v}
 let l=unique(local);let c=unique(context);
 let mut out=unique(l.iter().map(|x|x%524288).collect());
 out.extend(unique(c.iter().map(|x|524288+x%524288).collect()));out
}
fn projection_cases()->usize{
 let mut count=0;
 for (l,c) in [
  (vec![],vec![]),(vec![0,0,524288,1048576,u32::MAX],vec![]),
  (vec![],vec![0,0,524288,1048576,u32::MAX]),
  (vec![0,524287,524288,u32::MAX],vec![0,524287,524288,u32::MAX]),
  (vec![1,1,524289],vec![1,1,524289])
 ]{assert_eq!(reference(l.clone(),c.clone()),proposed::project_indices(l,c));count+=1;}
 let mut seed=0x12345678u32;
 for i in 0..10000 {
  let mut l=Vec::new();let mut c=Vec::new();
  for _ in 0..i%97{
   seed=seed.wrapping_mul(1664525).wrapping_add(1013904223);
   l.extend([seed,seed,seed^524288]);
   seed=seed.wrapping_mul(1664525).wrapping_add(1013904223);
   c.extend([seed,seed,seed^524288]);
  }
  assert_eq!(reference(l.clone(),c.clone()),proposed::project_indices(l,c),"projection case {}",i);count+=1;
 }
 count
}
fn main()->io::Result<()>{
 let projection_cases=projection_cases();
 let mut count=0usize;let mut errors=0usize;let mut feature_count=0usize;let mut exact_index_cases=0usize;
 for line in io::stdin().lock().lines(){
  let v=p82::json::parse(&line?)?;let words:Vec<String>=v.get("words").array().iter().map(|x|x.text().to_owned()).collect();let i=v.get("index").usize()?;let key=v.get("key").string()?;
  let a=oracle::extract(&words,i,key);let group=proposed::group(&words);
  let b=proposed::prepare_group_at(&group,i).and_then(|p|proposed::path(key).and_then(|parsed|proposed::extract_prepared(&p,&parsed)));
  let ids=proposed::prepare_group_at(&group,i).and_then(|p|proposed::path(key).and_then(|parsed|proposed::indices_prepared(&p,&parsed)));
  match(a,b,ids){
   (Ok(a),Ok(b),Ok(ids))=>{
    assert_eq!(a,b,"feature arrays differ at case {}",count);
    assert_eq!(a.2,ids,"group indices differ at case {}",count);exact_index_cases+=1;
    assert_eq!(a,proposed::extract(&words,i,key)?);
    let prepared=proposed::prepare(&words,i)?;let parsed=proposed::path(key)?;
    assert_eq!(a,proposed::extract_prepared(&prepared,&parsed)?);
    assert_eq!(a.2,proposed::indices_prepared(&prepared,&parsed)?,"legacy indices differ at case {}",count);exact_index_cases+=1;
    feature_count+=a.0.len()+a.1.len();
   },
   (Err(a),Err(b),Err(c))=>{assert_eq!(a.to_string(),b.to_string());assert_eq!(a.to_string(),c.to_string());errors+=1;},
   _=>panic!("error mismatch at case {}",count)
  }
  count+=1;
 }
 println!("{{\"status\":\"PASS\",\"cases\":{count},\"error_cases\":{errors},\"exact_crc_features\":{feature_count},\"projection_cases\":{projection_cases},\"exact_index_cases\":{exact_index_cases}}}");Ok(())
}

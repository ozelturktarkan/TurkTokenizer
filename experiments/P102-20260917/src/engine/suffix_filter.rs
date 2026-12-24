//! Necessary condition for the unchanged surface::prefix predicate.
//! A true result only permits the original rule checks; it does not accept a path.
use std::cell::Cell;
use crate::rule_data::{Row,ROWS};
thread_local! {static COUNTS:Cell<[u64;2]>=const{Cell::new([0;2])};}
pub fn info()->[u64;2]{COUNTS.with(Cell::get)}
pub fn reset(){COUNTS.with(|c|c.set([0;2]));}
pub(crate) fn record(skipped:u64,checked:u64){COUNTS.with(|c|{let x=c.get();c.set([x[0]+skipped,x[1]+checked]);});}
fn possible(r:&Row,target:&str)->bool{
 let suffix=r.suffix();
 // Root variants and ye/yi may be accepted independently of the full surface.
 if suffix.is_empty()||r.mids.contains(&"TAM_IMP")||r.mids.contains(&"COP_PRESENT")||target.contains(suffix){return true;}
 // The existing progressive look-ahead can replace the final a/e by I+yor.
 // Allow all four vowels: no context-dependent decision is made here.
 if r.output.contains(&"VERB")&&suffix.ends_with(['a','e']){
  let mut base=suffix.to_owned();base.pop();
  for vowel in ['ı','i','u','ü']{if target.contains(&format!("{base}{vowel}yor")){return true;}}
 }
 false
}
pub(crate) fn mask(target:&str)->Vec<bool>{ROWS.iter().map(|r|possible(r,target)).collect()}
#[cfg(test)]mod tests{
 use super::*;use crate::{surface,lexicon::Lexeme};use std::path::Path;
 #[test]fn every_prefix_acceptance_survives(){
  let cfg=surface::Config::open(&Path::new("V:/TurkTokenizer/Deneyler/P81-20260916/data/surface")).unwrap();
  let mut checked=0u64;let mut accepted=0u64;
  for root in ["ev","kitap","git","ye","de","a","e","gel","gör","çağ","İ","ß","𐐀"]{
   for pos in ["VERB","NOUN"]{
    let e=Lexeme{id:"synthetic".into(),lemma:root.into(),stem:root.into(),pos:pos.into(),pronunciation:root.into(),secondary:String::new(),line:0,attrs:vec!["Voicing".into()]};
    for has_ids in [false,true]{
     let node=surface::Node{surface:root.into(),pos:pos.into(),phase:"V".into(),has_ids,mids:vec![]};
     for row in ROWS{
      let sr=row.surface_row();let full=format!("{root}{}",row.suffix());
      let mut targets=vec![full.clone(),format!("{full}lar"),root.into(),"yiyor".into(),"alakasız".into()];
      if full.ends_with(['a','e']){let mut stem=full.clone();stem.pop();for v in ['ı','i','u','ü']{targets.push(format!("{stem}{v}yordu"));}}
      for mid in row.mids{for target in &targets{
       let pass=surface::prefix(&cfg,&node,&e,&sr,mid,&full,target).unwrap();checked+=1;
       if pass{accepted+=1;assert!(possible(row,target),"row={} mid={} root={} target={}",row.id,mid,root,target);}
      }}
     }
    }
   }
  }
  eprintln!("PREFIX_IMPLICATION checked={checked} accepted={accepted}");assert!(checked>100000);
 }
 #[test]fn frozen_mid_error_shapes(){
  for (rid,row) in ROWS.iter().enumerate(){
   if !crate::rule_data::by_class(row.class).contains(&rid){continue;}
   for mid in row.mids{
   if mid.starts_with("POSS_")||mid.starts_with("AGR_"){assert_eq!(mid.split('_').count(),3,"{mid}");}
   if mid.starts_with("VOICE_"){assert!(["VOICE_CAUS","VOICE_PASS","VOICE_RECIP","VOICE_REFL"].contains(mid),"{mid}");}
  }}
 }
}

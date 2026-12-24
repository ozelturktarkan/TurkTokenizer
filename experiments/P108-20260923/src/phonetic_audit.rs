use std::sync::atomic::{AtomicU64,Ordering};
static FAST:AtomicU64=AtomicU64::new(0);
static FALLBACK:AtomicU64=AtomicU64::new(0);
static PHONETIC_FAST:AtomicU64=AtomicU64::new(0);
static PHONETIC_FALLBACK:AtomicU64=AtomicU64::new(0);
fn original_phonetic(raw:&str)->String{crate::unicode::lower(raw).chars().map(|c|match c{'â'=>'a','î'=>'i','û'=>'u',_=>c}).collect()}
fn original(raw:&str)->Option<char>{
 original_phonetic(raw).chars().rev().find(|&c|"aeıioöuü".contains(c))
}
pub fn check(raw:&str,value:Option<char>,fast:bool){
 assert_eq!(value,original(raw),"last_vowel raw={raw:?}");
 if fast{FAST.fetch_add(1,Ordering::Relaxed);}else{FALLBACK.fetch_add(1,Ordering::Relaxed);}
}
pub fn check_phonetic(raw:&str,value:&str,identity:bool){
 assert_eq!(value,original_phonetic(raw),"phonetic raw={raw:?}");
 if identity{assert_eq!(value,raw);PHONETIC_FAST.fetch_add(1,Ordering::Relaxed);}
 else{PHONETIC_FALLBACK.fetch_add(1,Ordering::Relaxed);}
}
pub fn counts()->[u64;4]{[FAST.load(Ordering::Relaxed),FALLBACK.load(Ordering::Relaxed),PHONETIC_FAST.load(Ordering::Relaxed),PHONETIC_FALLBACK.load(Ordering::Relaxed)]}
fn test(raw:&str){
 assert_eq!(crate::surface::phonetic(raw),original_phonetic(raw));
 let expected=original(raw);
 assert_eq!(crate::surface::last_vowel(raw),expected);
 assert_eq!(crate::surface::harmonic(raw),expected.map(|c|match c{'a'|'ı'=>'ı','e'|'i'=>'i','o'|'u'=>'u',_=>'ü'}));
}
pub fn self_check()->[u64;5]{
 let mut scalar=0;let mut mixed=0;let mut pairs=0;let mut random=0;
 test("");
 // Exhaustive scalar coverage, including unknown future/unassigned scalars.
 for cp in 0..=0x10ffff{
  if let Some(c)=char::from_u32(cp){
   test(&c.to_string());scalar+=1;
   test(&format!("a{c}I"));mixed+=1;
  }
 }
 let mut alphabet:Vec<char>=(0u8..=127).map(char::from).collect();
 alphabet.extend("çÇğĞşŞıİöÖüÜâÂîÎûÛ".chars());
 for &a in &alphabet{for &b in &alphabet{
  let s=format!("{a}{b}");
  assert_eq!(crate::unicode::nfc(&s),s.chars().map(|x|x as u32).collect::<Vec<_>>(),"accepted alphabet NFC");
  test(&s);pairs+=1;
 }}
 let cases=["I\u{307}","I\u{307}\u{301}","A\u{302}","A\u{302}\u{301}","I\u{302}\u{307}","İ\u{323}","a\u{315}\u{300}","ΟΣ","ΟΣ\u{301}Α","ＡＩ","a\u{212b}","a\u{212a}I","a\u{1100}\u{1161}\u{11a8}I","evlerimizden","KÂĞIT","DÜĞÜN","â\u{323}","a🚀I","a\0I","\u{0344}\u{0345}","I\u{0307}A"];
 for s in cases {test(s);random+=1;}
 let mut pool=alphabet;pool.extend("\u{301}\u{302}\u{307}\u{323}\u{345}ΣςσéÉKÅ\u{1100}\u{1161}\u{11a8}🚀\u{200d}\u{fe0f}".chars());
 let mut rng=107u64;
 for i in 0..20000 {
  let mut s=String::new();
  for _ in 0..i%33{rng=rng.wrapping_mul(6364136223846793005).wrapping_add(1);s.push(pool[(rng as usize)%pool.len()]);}
  test(&s);random+=1;
 }
 let mut identity:Vec<char>=(0u8..=127).map(char::from).filter(|c|!c.is_ascii_uppercase()).collect();
 identity.extend("çğıöşü".chars());assert_eq!(identity.len(),108);
 let mut identity_pairs=0;
 for &a in &identity{for &b in &identity{
  let raw=format!("{a}{b}");assert_eq!(original_phonetic(&raw),raw);test(&raw);identity_pairs+=1;
 }}
 assert!(PHONETIC_FAST.load(Ordering::Relaxed)>0 && PHONETIC_FALLBACK.load(Ordering::Relaxed)>0);
 PHONETIC_FAST.store(0,Ordering::Relaxed);PHONETIC_FALLBACK.store(0,Ordering::Relaxed);
 FAST.store(0,Ordering::Relaxed);FALLBACK.store(0,Ordering::Relaxed);
 [scalar,mixed,pairs,random,identity_pairs]
}

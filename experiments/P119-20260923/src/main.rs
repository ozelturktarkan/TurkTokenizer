#![windows_subsystem = "windows"]
extern crate turktokenizer_p82 as p82;
#[path="../../P84-20260916/src/bpe.rs"]mod bpe;
#[path="mapped_hybrid.rs"]mod hybrid;
#[path="../../P84-20260916/src/packet.rs"]#[allow(dead_code)]mod packet;
#[path="../../P85-20260916/src/word.rs"]mod word;
use std::{io::{self,BufRead,Write},path::Path,time::Instant};
use p82::{json::{self,V,s,n,f},obj,Tokenizer};use word::Block;
fn hex(b:&[u8])->String{b.iter().map(|x|format!("{x:02x}")).collect()}
fn unhex(s:&str)->io::Result<Vec<u8>>{if s.len()%2!=0||s.len()>16000000{return Err(json::err("hex length"))}s.as_bytes().chunks(2).map(|c|u8::from_str_radix(std::str::from_utf8(c).map_err(|_|json::err("hex"))?,16).map_err(|_|json::err("hex digit"))).collect()}
fn ids(v:&V)->io::Result<Vec<u32>>{match v{V::Array(xs)=>xs.iter().map(|v|{let n=v.usize()?;u32::try_from(n).map_err(|_|json::err("u32 range"))}).collect(),_=>Err(json::err("ID array"))}}
fn iv(xs:&[u32])->V{V::Array(xs.iter().map(|x|n(*x as usize)).collect())}
fn blocks(bb:&[Block])->V{V::Array(bb.iter().map(|b|match b{Block::Bpe(i)=>V::Array(vec![n(0),n(*i as usize)]),Block::Root(i,p)=>V::Array(vec![n(1),n(*i as usize),n(*p as usize)]),Block::Affix(xs)=>V::Array(vec![n(2),iv(xs)]),Block::Word(i,p,xs)=>V::Array(vec![n(3),n(*i as usize),n(*p as usize),iv(xs)])}).collect())}
fn process(v:&V,kinds:&[u8],surface:&mut hybrid::Surface,bpe:&bpe::Bpe,rt:&mut Option<Tokenizer>,data:&Path,cache_limit:usize)->io::Result<V>{
 let op=v.get("op").string()?;if matches!(op,"encode"|"analyze"|"audit"|"raw_encode"|"candidates"|"init"|"raw_analysis")&&rt.is_none(){*rt=Some(Tokenizer::open(data,cache_limit)?);}
 match op{
 #[cfg(candidate_profile)]
 "candidate_profile"=>Ok(p82::candidate_profile::snapshot()),
 #[cfg(candidate_profile)]
 "candidate_profile_reset"=>{p82::candidate_profile::reset();Ok(V::Null)},

 #[cfg(lookup_profile)]
 "lookup_profile"=>Ok(V::Array(p82::lookup_index::profile().iter().map(|x|n(*x as usize)).collect())),
 "init"=>Ok(f(rt.as_ref().unwrap().load_seconds)),
 "stats"=>Ok(rt.as_ref().map_or(V::Null,|r|obj!("phase_seconds":V::Array(r.phase_ns.iter().map(|x|f(*x as f64/1e9)).collect()),"candidate_cache":r.cache_info(),"load_seconds":f(r.load_seconds)))),
 "reset_profile"=>{if let Some(r)=rt.as_mut(){r.phase_ns=[0;5];}Ok(V::Null)},
 "clear_cache"=>{if let Some(r)=rt.as_mut(){r.clear_cache();}Ok(V::Null)},
 "raw_encode"=>Ok(iv(&rt.as_mut().unwrap().encode(v.get("text").string()?)?)),
 "candidates"=>rt.as_mut().unwrap().candidates(v.get("text").string()?),
 "filter_info"=>Ok(V::Array(p82::suffix_filter::info().iter().map(|x|n(*x as usize)).collect())),
 "reset_filter"=>{p82::suffix_filter::reset();Ok(V::Null)},
 "transition_keys_reset"=>{p82::transition_keys::reset();Ok(V::Null)},
 "transition_keys_info"=>Ok(V::Array(p82::transition_keys::counts().into_iter().map(|x|n(x as usize)).collect())),

 #[cfg(rule_sample)] "rule_sample_reset"=>{p82::rule_sample::reset(v.get("seed").usize()? as u64);Ok(V::Null)},
 #[cfg(rule_sample)] "rule_sample"=>Ok(p82::rule_sample::snapshot()),

 "filter_plan_info"=>Ok(V::Array(p82::suffix_filter::plan_info().iter().map(|x|n(*x)).collect())),
 "allowed_info"=>{
  #[cfg(all(allowed_rules,allowed_rules_audit))] {Ok(V::Array(p82::allowed_rules::info().iter().map(|x|n(*x as usize)).collect()))}
  #[cfg(not(all(allowed_rules,allowed_rules_audit)))] {Ok(V::Array(Vec::new()))}
 },
 "reset_allowed"=>{
  #[cfg(all(allowed_rules,allowed_rules_audit))] {p82::allowed_rules::reset();}
  Ok(V::Null)
 },

 #[cfg(suffix_plan_oracle)]
 "filter_oracle_info"=>Ok(V::Array(p82::suffix_filter::oracle_info().iter().map(|x|n(*x as usize)).collect())),
 #[cfg(suffix_plan_oracle)]
 "filter_mask_check"=>Ok(n(p82::suffix_filter::check_text(v.get("text").string()?))),

 #[cfg(candidate_profile)]
 "raw_analysis_profiled"=>{
  if rt.is_none(){*rt=Some(Tokenizer::open(data,cache_limit)?);}
  let vv=if v.has("limits"){ids(v.get("limits"))?}else{vec![20000,256,20]};
  if vv.len()!=3{return Err(json::err("search limits"));}
  let(a,b)=p82::diagnostic_search_profiled(rt.as_mut().unwrap(),v.get("text").string()?,[vv[0],vv[1],vv[2]])?;
  Ok(obj!("analysis":a,"stats":b))
 },
 "raw_analysis"=>{
  let vv=if v.has("limits"){ids(v.get("limits"))?}else{vec![20000,256,20]};
  if vv.len()!=3{return Err(json::err("search limits"));}
  let(a,b)=p82::diagnostic_search(rt.as_mut().unwrap(),v.get("text").string()?,[vv[0],vv[1],vv[2]])?;
  Ok(obj!("analysis":a,"stats":b))
 },

 "audit"=>{let(a,t)=rt.as_mut().unwrap().analyze(v.get("text").string()?,true)?;Ok(obj!("analysis":a,"trace":t))},
 "bpe"=>Ok(iv(&bpe.encode(v.get("text").string()?))),
 "bpe_decode"=>Ok(s(String::from_utf8(bpe.decode(&ids(v.get("ids"))?)?).map_err(|_|json::err("UTF8"))?)),
 "pretokenize"=>Ok(V::Array(bpe.spans(v.get("text").string()?).iter().map(|(a,b)|s(&v.get("text").text()[*a..*b])).collect())),
 "pack"|"encode"|"analyze"=>{
 let mut analysis=V::Null;let start=Instant::now();let original=if op=="pack"{ids(v.get("ids"))?}else if op=="analyze"{let(a,_)=rt.as_mut().unwrap().analyze(v.get("text").string()?,false)?;let xs=ids(a.get("input_ids"))?;analysis=a;xs}else{rt.as_mut().unwrap().encode(v.get("text").string()?)?};
 let a_s=start.elapsed().as_secs_f64();let start=Instant::now();let old=hybrid::transform(&original,true,kinds,surface,bpe)?;let bb=word::fuse(&old);let w=word::pack(&bb)?;
 let mut out=obj!("wire":s(hex(&w)),"positions":n(bb.len()),"bytes":n(w.len()),"p82_positions":n(original.len()),"p84_positions":n(old.len()),"analysis_seconds":f(a_s),"representation_seconds":f(start.elapsed().as_secs_f64()));
 if op=="analyze"{out.set("p82",analysis)}Ok(out)},
 "decode"|"unpack"|"unfuse"=>{let w=unhex(v.get("wire").string()?)?;let bb=word::unpack(&w,kinds,bpe)?;if op=="unpack"{Ok(blocks(&bb))}else if op=="unfuse"{Ok(s(hex(&hybrid::pack(&word::unfuse(&bb))?)))}else{Ok(s(String::from_utf8(hybrid::decode(&word::unfuse(&bb),surface,bpe)?).map_err(|_|json::err("UTF8"))?))}},
 _=>Err(json::err("unknown operation"))}
}
fn main()->io::Result<()>{
 let args:Vec<String>=std::env::args().collect();if args.len()!=5{return Err(json::err("usage: word.exe P81_DATA P83_KINDS P84_BPE CACHE_LIMIT"))}
 let cache_limit=args[4].parse::<usize>().map_err(|_|json::err("cache limit"))?;let data=Path::new(&args[1]);let kinds=std::fs::read(&args[2])?;if kinds.len()!=345127{return Err(json::err("kinds length"))}
 let bpe=bpe::Bpe::open(Path::new(&args[3]))?;let mut surface=hybrid::Surface::open(data)?;let mut rt=None;
 let stdin=io::stdin();let mut out=io::BufWriter::new(io::stdout().lock());
 for line in stdin.lock().lines(){let r=json::parse(&line?).and_then(|v|process(&v,&kinds,&mut surface,&bpe,&mut rt,data,cache_limit));
 let r=match r{Ok(v)=>obj!("ok":V::Bool(true),"result":v),Err(e)=>obj!("ok":V::Bool(false),"error":s(e.to_string()))};writeln!(out,"{}",r.dump())?;out.flush()?}
 Ok(())
}

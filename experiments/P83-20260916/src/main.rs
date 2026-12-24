#![windows_subsystem = "windows"]
extern crate turktokenizer_p82 as p82;
mod packet;
use std::{io::{self,BufRead,Write},path::Path,time::Instant};
use p82::{json::{self,V,s,n,f},obj,Tokenizer};
fn hex(b:&[u8])->String{b.iter().map(|x|format!("{x:02x}")).collect()}
fn unhex(s:&str)->io::Result<Vec<u8>>{
 if s.len()%2!=0||s.len()>16000000{return Err(json::err("hex length"))}
 s.as_bytes().chunks(2).map(|x|{let t=std::str::from_utf8(x).map_err(|_|json::err("hex UTF8"))?;u8::from_str_radix(t,16).map_err(|_|json::err("hex digit"))}).collect()
}
fn ids(v:&V)->io::Result<Vec<u32>>{match v{V::Array(a)=>a.iter().map(|x|{let v=x.usize()?;if v>u32::MAX as usize{return Err(json::err("u32 overflow"))}Ok(v as u32)}).collect(),_=>Err(json::err("ID array"))}}
fn result(v:&V,kinds:&[u8],rt:&mut Option<Tokenizer>,data:&Path)->io::Result<V>{
 let op=v.get("op").string()?;
 if ["encode","decode","analyze"].contains(&op)&&rt.is_none(){*rt=Some(Tokenizer::open(data,4194304)?);}
 match op{
 "pack"=>{let a=ids(v.get("ids"))?;let (wire,count)=packet::pack(&a,kinds)?;Ok(obj!("wire":s(hex(&wire)),"positions":n(count),"bytes":n(wire.len())))},
 "unpack"|"decode"=>{let b=unhex(v.get("wire").string()?)?;let a=packet::unpack(&b,kinds)?;
 if op=="decode"{Ok(s(rt.as_mut().unwrap().decode(&a)?))}else{Ok(V::Array(a.into_iter().map(|x|n(x as usize)).collect()))}},
 "encode"=>{let start=Instant::now();let a=rt.as_mut().unwrap().encode(v.get("text").string()?)?;let token_s=start.elapsed().as_secs_f64();
 let start=Instant::now();let(wire,count)=packet::pack(&a,kinds)?;let pack_s=start.elapsed().as_secs_f64();
 Ok(obj!("wire":s(hex(&wire)),"positions":n(count),"bytes":n(wire.len()),"p82_positions":n(a.len()),"p82_seconds":f(token_s),"pack_seconds":f(pack_s)))},
 "analyze"=>{let(a,_)=rt.as_mut().unwrap().analyze(v.get("text").string()?,false)?;let(w,c)=packet::pack(&ids(a.get("input_ids"))?,kinds)?;Ok(obj!("p82":a,"wire":s(hex(&w)),"positions":n(c)))},
 "bench"=>{let arrays:Vec<Vec<u32>>=v.get("documents").array().iter().map(ids).collect::<io::Result<_>>()?;let repeats=v.get("repeats").usize()?;if repeats>10000{return Err(json::err("repeats"))}
 let start=Instant::now();let mut count=0;for _ in 0..repeats{for a in &arrays{let(w,c)=packet::pack(std::hint::black_box(a),kinds)?;count+=c;std::hint::black_box(w);}}
 Ok(obj!("seconds":f(start.elapsed().as_secs_f64()),"positions":n(count),"documents":n(arrays.len()*repeats)))},
 _=>Err(json::err("unknown operation"))
 }
}
fn main()->io::Result<()>{
 let args:Vec<String>=std::env::args().collect();if args.len()!=3{return Err(json::err("usage: template.exe MODEL_DATA KINDS_FILE"))}
 let kinds=std::fs::read(&args[2])?;if kinds.len()!=345127{return Err(json::err("kind dimensions"))}
 let mut rt=None;let stdin=io::stdin();let mut stdout=io::BufWriter::new(io::stdout().lock());
 for line in stdin.lock().lines(){let output=json::parse(&line?).and_then(|v|result(&v,&kinds,&mut rt,Path::new(&args[1])));
 let response=match output{Ok(v)=>obj!("ok":V::Bool(true),"result":v),Err(e)=>obj!("ok":V::Bool(false),"error":s(e.to_string()))};
 writeln!(stdout,"{}",response.dump())?;stdout.flush()?;}
 Ok(())
}

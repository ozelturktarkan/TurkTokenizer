//! Offline builder and exhaustive parity checks, excluded from runtime binary.
#[path="engine/paged_file.rs"]mod paged_file;
#[path="engine/wire.rs"]mod wire;
#[path="engine/tables.rs"]mod tables;
#[path="engine/integrity.rs"]mod integrity;
#[path="engine/lookup_index.rs"]mod lookup_index;
use std::{io::{self,Write},path::{Path,PathBuf},fs,collections::{HashMap,HashSet},time::Instant};
use lookup_index::{Lookup,fingerprint,HEADER,MAGIC};
fn q64(b:&[u8],at:usize)->u64{u64::from_le_bytes(b[at..at+8].try_into().unwrap())}
fn q32(b:&[u8],at:usize)->u32{u32::from_le_bytes(b[at..at+4].try_into().unwrap())}
fn records(data:&[u8])->Vec<(u32,&str,&[u8])>{
 assert_eq!(&data[..8],b"P73TAB1\0");let n=q64(data,8)as usize;
 let mut rows=Vec::with_capacity(n);let mut previous=None;
 for i in 0..n{
  let offset=q64(data,16+i*8)as usize;assert!(offset>=16+n*8&&offset<=u32::MAX as usize);
  let len=q32(data,offset)as usize;let key=std::str::from_utf8(&data[offset+4..offset+4+len]).unwrap();
  if let Some(p)=previous{assert!(p<key);}previous=Some(key);
  let at=offset+4+len;let size=q32(data,at)as usize;let value=&data[at+4..at+4+size];
  rows.push((offset as u32,key,value));
 }
 rows
}
fn index_bytes(data:&[u8],constant:Option<u32>,slots_override:Option<usize>)->(Vec<u8>,u64,usize){
 let rows=records(data);let slots=slots_override.unwrap_or_else(||((rows.len()*10+6)/7).max(2).next_power_of_two());
 assert!(slots.is_power_of_two()&&slots>rows.len());
 let mut cells=vec![0u64;slots];let(mut sum,mut longest)=(0u64,0usize);
 for(offset,key,_)in &rows{
  let fp=constant.unwrap_or_else(||fingerprint(key));let mut at=fp as usize&(slots-1);let mut probes=1;
  while cells[at]>>32!=0{at=(at+1)&(slots-1);probes+=1;assert!(probes<=slots);}
  cells[at]=u64::from(fp)|(u64::from(*offset)<<32);sum+=probes as u64;longest=longest.max(probes);
 }
 let mut out=Vec::with_capacity(HEADER as usize+slots*8);
 out.extend(MAGIC);for n in [data.len()as u64,rows.len()as u64,slots as u64,1,0,0,0]{out.extend(n.to_le_bytes());}
 assert_eq!(out.len(),HEADER as usize);
 for x in cells{out.extend(x.to_le_bytes());}
 (out,sum,longest)
}
fn create(p:&Path,b:&[u8])->io::Result<()>{fs::OpenOptions::new().write(true).create_new(true).open(p)?.write_all(b)}
fn fixture_table()->Vec<u8>{
 let keys=["","a","a\0b","ş"];let n=keys.len();let mut out=Vec::from(&b"P73TAB1\0"[..]);out.extend((n as u64).to_le_bytes());out.resize(16+n*8,0);
 for(i,key)in keys.iter().enumerate(){let offset=out.len()as u64;out[16+i*8..24+i*8].copy_from_slice(&offset.to_le_bytes());out.extend((key.len()as u32).to_le_bytes());out.extend(key.as_bytes());out.extend(4u32.to_le_bytes());out.extend((i as u32+8).to_le_bytes());}
 out
}
fn selftest(root:&Path)->io::Result<usize>{
 let data=fixture_table();let src=root.join("lookup-fixture.bin");create(&src,&data)?;let mut checks=0;
 for fp in [0u32,7,u32::MAX]{
  let(idx,_,_)=index_bytes(&data,Some(fp),Some(8));let path=root.join(format!("index-fixture-{fp}.bin"));create(&path,&idx)?;
  let mut table=Lookup::open_at(&src,&path)?;
  for(_,key,value)in records(&data){assert_eq!(table.forced_get(key,fp)?.as_deref(),Some(value));checks+=1;}
  for key in ["absent","a\0","a\0b\0","Ş","😀"]{assert_eq!(table.forced_get(key,fp)?,None);checks+=1;}
 }
 let(good,_,_)=index_bytes(&data,None,Some(8));
 for(i,bytes)in [good[..63].to_vec(),{let mut b=good.clone();b[0]=0;b},{let mut b=good.clone();b[8]^=1;b},{let mut b=good.clone();b[16]^=1;b},{let mut b=good.clone();b[32]=2;b},{let mut b=good.clone();b[40]=1;b},good[..good.len()-1].to_vec()].iter().enumerate(){
  let p=root.join(format!("bad-index-{i}.bin"));create(&p,bytes)?;assert!(Lookup::open_at(&src,&p).is_err());checks+=1;
 }
 // Fully occupied malformed chain must terminate with an error, not hang.
 let(mut full,_,_)=index_bytes(&data,Some(0),Some(8));let cell=q64(&full,64);
 for at in 0..8{full[64+at*8..72+at*8].copy_from_slice(&cell.to_le_bytes());}
 let p=root.join("bad-full-chain.bin");create(&p,&full)?;assert!(Lookup::open_at(&src,&p)?.forced_get("missing",0).is_err());checks+=1;
 // Fingerprint matches but record offset is outside the original record area.
 let mut offset=full.clone();offset[64..72].copy_from_slice(&(1u64<<32).to_le_bytes());let p=root.join("bad-offset.bin");create(&p,&offset)?;assert!(Lookup::open_at(&src,&p)?.forced_get("",0).is_err());checks+=1;
 Ok(checks)
}
#[repr(C)]
struct Pmc{cb:u32,faults:u32,peak_ws:usize,ws:usize,peak_paged:usize,paged:usize,peak_nonpaged:usize,nonpaged:usize,pagefile:usize,peak_pagefile:usize,private:usize}
fn peak_ws()->usize{
 #[link(name="kernel32")]extern "system"{fn GetCurrentProcess()->*mut std::ffi::c_void;}
 #[link(name="psapi")]extern "system"{fn GetProcessMemoryInfo(h:*mut std::ffi::c_void,p:*mut Pmc,n:u32)->i32;}
 let mut p:Pmc=unsafe{std::mem::zeroed()};p.cb=std::mem::size_of::<Pmc>()as u32;
 let size=p.cb;assert_ne!(unsafe{GetProcessMemoryInfo(GetCurrentProcess(),&mut p,size)},0);p.peak_ws
}
fn main()->io::Result<()>{
 let args:Vec<String>=std::env::args().collect();let start=Instant::now();
 match args.get(1).map(String::as_str){
  Some("build")=>{
   let data=fs::read(&args[2])?;let rows=records(&data);let(idx,probes,longest)=index_bytes(&data,None,None);create(Path::new(&args[3]),&idx)?;
   println!("{{\"status\":\"PASS\",\"entries\":{},\"slots\":{},\"index_bytes\":{},\"build_probes\":{},\"max_insert_probes\":{},\"seconds\":{},\"peak_ws_bytes\":{}}}",rows.len(),(idx.len()-64)/8,idx.len(),probes,longest,start.elapsed().as_secs_f64(),peak_ws());
  },
  Some("validate")=>{
   let data=fs::read(&args[2])?;let rows=records(&data);let mut old=tables::Table::open(Path::new(&args[2]))?;let mut new=Lookup::open_at(Path::new(&args[2]),Path::new(&args[3]))?;
   let mut tags:HashMap<u32,usize>=HashMap::new();let mut duplicates=0;let keys:HashSet<&str>=rows.iter().map(|r|r.1).collect();
   for(_,key,value)in &rows{assert_eq!(old.get(key)?.as_deref(),Some(*value));assert_eq!(new.get(key)?.as_deref(),Some(*value));let count=tags.entry(fingerprint(key)).or_default();if *count>0{duplicates+=1;}*count+=1;}
   let mut negatives=0;let mut hash_collisions=0;
   for i in 0..1_000_000u32{
    let key=format!("P111-olmayan\0{i}-İ\u{301}😀");
    assert!(!keys.contains(key.as_str()));assert_eq!(old.get(&key)?,None);assert_eq!(new.get(&key)?,None);
    negatives+=1;if tags.contains_key(&fingerprint(&key)){hash_collisions+=1;}
    if negatives>=100000&&hash_collisions>=8{break;}
   }
   assert!(negatives>=100000&&hash_collisions>=8);
   let mut adversarial=0;
   for(_,key,_)in &rows{
    if adversarial>=60000{break;}
    for candidate in [format!("{key}\0"),format!("{key}😀"),key.chars().skip(1).collect::<String>()]{
     assert_eq!(old.get(&candidate)?,new.get(&candidate)?);adversarial+=1;
    }
   }
   let checks=selftest(Path::new(&args[4]))?;
   let vectors=["","a\0b","evlerimizden","İ"].map(fingerprint);
   println!("{{\"status\":\"PASS\",\"all_keys\":{},\"negative_keys\":{},\"negative_fingerprint_collisions\":{},\"stored_fingerprint_collisions\":{},\"adversarial\":{},\"synthetic_checks\":{},\"hash_vectors\":{:?},\"seconds\":{},\"peak_ws_bytes\":{}}}",rows.len(),negatives,hash_collisions,duplicates,adversarial,checks,vectors,start.elapsed().as_secs_f64(),peak_ws());
  },
  _=>return Err(io::Error::other("lookup-tool build SOURCE INDEX | validate SOURCE INDEX TMP")),
 }
 Ok(())
}

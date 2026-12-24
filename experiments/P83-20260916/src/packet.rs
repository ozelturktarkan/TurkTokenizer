use std::io;
fn bad(s:&str)->io::Error{io::Error::new(io::ErrorKind::InvalidData,s)}
const COUNT:usize=345127;
fn var(mut n:usize,out:&mut Vec<u8>){while n>=128{out.push((n as u8&127)|128);n>>=7;}out.push(n as u8);}
fn readvar(b:&[u8],at:&mut usize)->io::Result<usize>{
 let start=*at;let mut n=0usize;let mut shift=0;
 loop{let x=*b.get(*at).ok_or_else(||bad("truncated integer"))?;*at+=1;
 if shift>=usize::BITS || ((x&127)as usize)>usize::MAX>>shift{return Err(bad("integer overflow"))}
 n|=((x&127)as usize)<<shift;
 if x&128==0{if *at-start>1&&x==0{return Err(bad("noncanonical integer"))}return Ok(n)}
 shift+=7;}
}
pub fn template(ids:&[u32])->io::Result<Vec<u8>>{
 if ids.is_empty()||ids.len()>100000{return Err(bad("template length"))}
 let bits=ids.len()*19;let mut out=vec![0u8;(bits+1+7)/8];out[bits/8]|=1<<(bits%8);
 for (j,&id) in ids.iter().rev().enumerate(){
 if id<8||id as usize>=COUNT{return Err(bad("token range"))}
 let x=id+1;
 for k in 0..19{if x&(1<<k)!=0{let bit=j*19+k;out[bit/8]|=1<<(bit%8);}}
 }Ok(out)
}
pub fn expand(b:&[u8])->io::Result<Vec<u32>>{
 if b.is_empty()||b.len()>237501||b.last()==Some(&0){return Err(bad("template bytes"))}
 let bits=(b.len()-1)*8+(8-b.last().unwrap().leading_zeros() as usize)-1;
 if bits==0||bits%19!=0{return Err(bad("template sentinel"))}
 let mut out=Vec::new();
 for j in (0..bits/19).rev(){
 let mut x=0u32;for k in 0..19{let at=j*19+k;if b[at/8]&(1<<(at%8))!=0{x|=1<<k}}
 if x<9||x>COUNT as u32{return Err(bad("template atom range"))}out.push(x-1);
 }Ok(out)
}
pub fn pack(ids:&[u32],kinds:&[u8])->io::Result<(Vec<u8>,usize)>{
 if kinds.len()!=COUNT||ids.len()>1000000{return Err(bad("input dimensions"))}
 let mut body=Vec::new();let(mut i,mut count)=(0,0);
 while i<ids.len(){
 let id=ids[i] as usize;if id<8||id>=COUNT{return Err(bad("ID range"))}
 if kinds[id]==2{
 let mut j=i+1;while j<ids.len()&&kinds.get(ids[j]as usize)==Some(&2){j+=1}
 let p=template(&ids[i..j])?;body.push(1);var(p.len(),&mut body);body.extend(p);i=j;
 }else{body.push(0);var(id,&mut body);i+=1;}count+=1;
 }
 let mut out=b"P83TPL1\0".to_vec();var(count,&mut out);out.extend(body);Ok((out,count))
}
pub fn unpack(b:&[u8],kinds:&[u8])->io::Result<Vec<u32>>{
 if !b.starts_with(b"P83TPL1\0")||b.len()>8000000{return Err(bad("wire header/length"))}
 let mut at=8;let count=readvar(b,&mut at)?;if count>1000000{return Err(bad("block count"))}
 let mut ids=Vec::new();
 for _ in 0..count{
 let tag=*b.get(at).ok_or_else(||bad("missing tag"))?;at+=1;
 match tag{
 0=>{let id=readvar(b,&mut at)?;if id<8||id>=COUNT||kinds.get(id)==Some(&2){return Err(bad("literal range/kind"))}ids.push(id as u32);}
 1=>{let len=readvar(b,&mut at)?;let end=at.checked_add(len).ok_or_else(||bad("length overflow"))?;
 let raw=b.get(at..end).ok_or_else(||bad("truncated template"))?;let atoms=expand(raw)?;
 if atoms.iter().any(|&i|kinds.get(i as usize)!=Some(&2)){return Err(bad("non-affix in template"))}ids.extend(atoms);at=end;}
 _=>return Err(bad("unknown tag"))}
 if ids.len()>1000000{return Err(bad("expanded length"))}
 }
 if at!=b.len()||pack(&ids,kinds)?.0!=b{return Err(bad("noncanonical/trailing wire"))}Ok(ids)
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn boundaries(){
 let mut kinds=vec![0;COUNT];for k in &mut kinds[2312..]{*k=2}
 let mut state=83u64;
 for n in 1..300{
 let ids:Vec<u32>=(0..n).map(|_|{state=state.wrapping_mul(6364136223846793005).wrapping_add(1);2312+(state%342815)as u32}).collect();
 let p=template(&ids).unwrap();assert_eq!(expand(&p).unwrap(),ids);
 let w=pack(&ids,&kinds).unwrap().0;assert_eq!(unpack(&w,&kinds).unwrap(),ids);
 assert!(unpack(&w[..w.len()-1],&kinds).is_err());
 let mut dirty=w.clone();dirty.push(0);assert!(unpack(&dirty,&kinds).is_err());
 }
 assert!(expand(&[]).is_err());assert!(expand(&[0]).is_err());assert!(template(&[345127]).is_err());
 let w=pack(&[],&kinds).unwrap().0;assert_eq!(unpack(&w,&kinds).unwrap(),Vec::<u32>::new());
 }
}

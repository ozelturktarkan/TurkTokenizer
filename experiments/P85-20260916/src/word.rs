use std::io;
use crate::{hybrid::{self,Block as Old},packet,bpe::Bpe};
fn bad(s:&str)->io::Error{io::Error::new(io::ErrorKind::InvalidData,s)}
#[derive(Clone,Debug,PartialEq)]pub enum Block{Bpe(u32),Root(u32,bool),Affix(Vec<u32>),Word(u32,bool,Vec<u32>)}
pub fn fuse(old:&[Old])->Vec<Block>{
 let mut out=Vec::new();let mut i=0;
 while i<old.len(){match &old[i]{
 Old::Root(id,p)=>{if let Some(Old::Affix(xs))=old.get(i+1){out.push(Block::Word(*id,*p,xs.clone()));i+=2;continue}else{out.push(Block::Root(*id,*p))}},
 Old::Affix(xs)=>out.push(Block::Affix(xs.clone())),Old::Bpe(id)=>out.push(Block::Bpe(*id))}i+=1;}out
}
pub fn unfuse(bb:&[Block])->Vec<Old>{let mut out=Vec::new();for b in bb{match b{
 Block::Bpe(i)=>out.push(Old::Bpe(*i)),Block::Root(i,p)=>out.push(Old::Root(*i,*p)),Block::Affix(xs)=>out.push(Old::Affix(xs.clone())),Block::Word(i,p,xs)=>{out.push(Old::Root(*i,*p));out.push(Old::Affix(xs.clone()))}}}out}
fn var(mut n:usize,b:&mut Vec<u8>){while n>=128{b.push((n as u8&127)|128);n>>=7}b.push(n as u8)}
fn takevar(b:&[u8],at:&mut usize)->io::Result<usize>{let(mut n,mut shift)=(0usize,0);let start=*at;loop{
 let x=*b.get(*at).ok_or_else(||bad("truncated varint"))?;*at+=1;
 if shift>=usize::BITS||((x&127)as usize)>usize::MAX>>shift{return Err(bad("varint overflow"))}n|=((x&127)as usize)<<shift;
 if x&128==0{if *at-start>1&&x==0{return Err(bad("noncanonical varint"))}return Ok(n)}shift+=7}}
fn id(b:&[u8],at:&mut usize)->io::Result<u32>{u32::try_from(takevar(b,at)?).map_err(|_|bad("ID overflow"))}
fn prefix(b:&[u8],at:&mut usize)->io::Result<bool>{let p=*b.get(*at).ok_or_else(||bad("missing prefix"))?;*at+=1;match p{0=>Ok(false),1=>Ok(true),_=>Err(bad("prefix range"))}}
fn affix(b:&[u8],at:&mut usize)->io::Result<Vec<u32>>{let n=takevar(b,at)?;let end=at.checked_add(n).ok_or_else(||bad("length overflow"))?;let xs=packet::expand(b.get(*at..end).ok_or_else(||bad("template bounds"))?)?;*at=end;Ok(xs)}
fn put_affix(xs:&[u32],b:&mut Vec<u8>)->io::Result<()>{let p=packet::template(xs)?;var(p.len(),b);b.extend(p);Ok(())}
pub fn pack(bb:&[Block])->io::Result<Vec<u8>>{let mut b=b"P85WRD1\0".to_vec();var(bb.len(),&mut b);for block in bb{match block{
 Block::Bpe(i)=>{b.push(0);var(*i as usize,&mut b)},Block::Root(i,p)=>{b.push(1);var(*i as usize,&mut b);b.push(*p as u8)},
 Block::Affix(xs)=>{b.push(2);put_affix(xs,&mut b)?},Block::Word(i,p,xs)=>{b.push(3);var(*i as usize,&mut b);b.push(*p as u8);put_affix(xs,&mut b)?}}}Ok(b)}
pub fn unpack(b:&[u8],kinds:&[u8],bpe:&Bpe)->io::Result<Vec<Block>>{
 if !b.starts_with(b"P85WRD1\0")||b.len()>8000000{return Err(bad("wire header/size"))}let mut at=8;let n=takevar(b,&mut at)?;if n>1000000{return Err(bad("block count"))}let mut out=Vec::new();
 for _ in 0..n{let tag=*b.get(at).ok_or_else(||bad("missing tag"))?;at+=1;out.push(match tag{
 0=>Block::Bpe(id(b,&mut at)?),1=>Block::Root(id(b,&mut at)?,prefix(b,&mut at)?),2=>Block::Affix(affix(b,&mut at)?),3=>Block::Word(id(b,&mut at)?,prefix(b,&mut at)?,affix(b,&mut at)?),_=>return Err(bad("unknown tag"))})}
 if at!=b.len()||pack(&out)?!=b{return Err(bad("trailing/noncanonical wire"))}
 let expanded=unfuse(&out);hybrid::unpack(&hybrid::pack(&expanded)?,kinds,bpe)?;
 if fuse(&expanded)!=out{return Err(bad("unfused adjacent root and suffix"))}Ok(out)
}
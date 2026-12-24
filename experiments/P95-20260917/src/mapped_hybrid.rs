use p82::paged_file::PagedFile;
use std::{io::{self,Read,Seek,SeekFrom},path::Path};
use crate::{bpe::Bpe,packet};
fn bad(s:&str)->io::Error{io::Error::new(io::ErrorKind::InvalidData,s)}
pub struct Surface{file:PagedFile,length:u64}
impl Surface{
 pub fn open(data:&Path)->io::Result<Self>{let mut file=PagedFile::open(&data.join("codec/surfaces.bin"))?;let length=file.len();let mut head=[0;16];file.read_exact(&mut head)?;if &head[..8]!=b"P74SUR1\0"||u64::from_le_bytes(head[8..].try_into().unwrap())!=345127{return Err(bad("surface header"))}Ok(Self{file,length})}
 pub fn get(&mut self,id:u32)->io::Result<Vec<u8>>{if id<8||id>=345127{return Err(bad("physical ID range"))}self.file.seek(SeekFrom::Start(16+id as u64*8))?;let mut b=[0;16];self.file.read_exact(&mut b)?;let lo=u64::from_le_bytes(b[..8].try_into().unwrap());let hi=u64::from_le_bytes(b[8..].try_into().unwrap());if hi<lo||hi>self.length{return Err(bad("surface bounds"))}self.file.seek(SeekFrom::Start(lo))?;let mut out=vec![0;(hi-lo)as usize];self.file.read_exact(&mut out)?;Ok(out)}
}
#[derive(Clone,Debug,PartialEq)]pub enum Block{Bpe(u32),Root(u32,bool),Affix(Vec<u32>)}
fn flush(pending:&mut Vec<u8>,out:&mut Vec<Block>,bpe:&Bpe)->io::Result<()>{
 let text=std::str::from_utf8(pending).map_err(|_|bad("fallback UTF8"))?;out.extend(bpe.encode(text).into_iter().map(Block::Bpe));pending.clear();Ok(())
}
pub fn transform(ids:&[u32],fold:bool,kinds:&[u8],surface:&mut Surface,bpe:&Bpe)->io::Result<Vec<Block>>{
 let(mut i,mut out,mut pending)=(0,Vec::new(),Vec::new());
 while i<ids.len(){let id=ids[i];if id<8||id>=345127{return Err(bad("physical ID range"))}let kind=kinds[id as usize];
 if kind==0{pending.extend(surface.get(id)?);i+=1;continue}
 let prefix=kind==1&&fold&&pending.last()==Some(&b' ');if prefix{pending.pop();}
 flush(&mut pending,&mut out,bpe)?;
 if kind==1{out.push(Block::Root(id,prefix));i+=1}
 else if kind==2{let mut j=i+1;while j<ids.len()&&kinds.get(ids[j]as usize)==Some(&2){j+=1}out.push(Block::Affix(ids[i..j].to_vec()));i=j}
 else{return Err(bad("kind range"))}
 }flush(&mut pending,&mut out,bpe)?;Ok(out)
}
fn vint(mut x:usize,out:&mut Vec<u8>){while x>=128{out.push((x as u8&127)|128);x>>=7}out.push(x as u8)}
fn readvar(b:&[u8],i:&mut usize)->io::Result<usize>{let(mut value,mut shift)=(0usize,0);let start=*i;
 loop{let x=*b.get(*i).ok_or_else(||bad("truncated varint"))?;*i+=1;if shift>=usize::BITS||((x&127)as usize)>usize::MAX>>shift{return Err(bad("varint overflow"))}value|=((x&127)as usize)<<shift;
 if x&128==0{if *i-start>1&&x==0{return Err(bad("noncanonical varint"))}return Ok(value)}shift+=7}
}
pub fn pack(blocks:&[Block])->io::Result<Vec<u8>>{
 let mut b=b"P84HYB1\0".to_vec();vint(blocks.len(),&mut b);
 for block in blocks{match block{
 Block::Bpe(id)=>{b.push(0);vint(*id as usize,&mut b)}
 Block::Root(id,p)=>{b.push(1);vint(*id as usize,&mut b);b.push(*p as u8)}
 Block::Affix(ids)=>{let raw=packet::template(ids)?;b.push(2);vint(raw.len(),&mut b);b.extend(raw)}
 }}Ok(b)
}
pub fn unpack(b:&[u8],kinds:&[u8],bpe:&Bpe)->io::Result<Vec<Block>>{
 if !b.starts_with(b"P84HYB1\0")||b.len()>8000000{return Err(bad("wire header/length"))}
 let mut i=8;let n=readvar(b,&mut i)?;if n>1000000{return Err(bad("block count"))}let mut out=Vec::new();
 for _ in 0..n{let t=*b.get(i).ok_or_else(||bad("missing tag"))?;i+=1;match t{
 0=>{let id=readvar(b,&mut i)?;if id>=bpe.pieces.len(){return Err(bad("BPE range"))}out.push(Block::Bpe(id as u32))}
 1=>{let id=readvar(b,&mut i)?;let p=*b.get(i).ok_or_else(||bad("missing prefix"))?;i+=1;if kinds.get(id)!=Some(&1)||p>1{return Err(bad("root kind/prefix"))}out.push(Block::Root(id as u32,p==1))}
 2=>{let n=readvar(b,&mut i)?;let end=i.checked_add(n).ok_or_else(||bad("length overflow"))?;let ids=packet::expand(b.get(i..end).ok_or_else(||bad("template bounds"))?)?;if ids.iter().any(|id|kinds.get(*id as usize)!=Some(&2)){return Err(bad("affix kind"))}out.push(Block::Affix(ids));i=end}
 _=>return Err(bad("unknown tag"))}}
 if i!=b.len()||pack(&out)?!=b{return Err(bad("trailing/noncanonical wire"))}Ok(out)
}
pub fn decode(bb:&[Block],surface:&mut Surface,bpe:&Bpe)->io::Result<Vec<u8>>{
 let mut out=Vec::new();for b in bb{match b{Block::Bpe(id)=>out.extend(bpe.decode(&[*id])?),Block::Root(id,p)=>{if *p{out.push(b' ')}out.extend(surface.get(*id)?)},Block::Affix(ids)=>for id in ids{out.extend(surface.get(*id)?)}}}Ok(out)
}

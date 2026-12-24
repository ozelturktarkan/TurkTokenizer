use std::fs::File;
use std::io::{self,Read,Seek,SeekFrom};
use std::path::Path;
use crate::wire::*;
pub struct Table {file:File,count:u64,length:u64}
impl Table {
    pub fn open(path:&Path)->io::Result<Self>{let mut file=File::open(path)?;let length=file.metadata()?.len();let mut magic=[0;8];file.read_exact(&mut magic)?;if &magic!=b"P73TAB1\0"{return Err(io::Error::other("table magic"));}let count=u64_in(&mut file)?;if 16+count*8>length{return Err(io::Error::other("index length"));}Ok(Self{file,count,length})}
    pub fn get(&mut self,key:&str)->io::Result<Option<Vec<u8>>>{
        let(mut left,mut right)=(0,self.count);
        while left<right{
            let at=(left+right)/2;self.file.seek(SeekFrom::Start(16+at*8))?;let offset=u64_in(&mut self.file)?;
            if offset<16+self.count*8 || offset>=self.length{return Err(io::Error::other("record offset"));}
            self.file.seek(SeekFrom::Start(offset))?;let found=text_in(&mut self.file)?;
            match found.as_str().cmp(key){
                std::cmp::Ordering::Less=>left=at+1,
                std::cmp::Ordering::Greater=>right=at,
                std::cmp::Ordering::Equal=>return Ok(Some(bytes_in(&mut self.file)?))
            }
        }Ok(None)
    }
}
pub struct Frequencies {pub words:Table,pub paths:Table}
impl Frequencies {
    pub fn word(&mut self,raw:&str)->io::Result<Vec<(String,u64)>>{
        let Some(bytes)=self.words.get(raw)? else{return Ok(Vec::new())};
        let mut r=std::io::Cursor::new(bytes);let n=u32_in(&mut r)?;let mut rows=Vec::new();
        for _ in 0..n{rows.push((text_in(&mut r)?,u64_in(&mut r)?));}Ok(rows)
    }
    pub fn path(&mut self,key:&str)->io::Result<u64>{
        match self.paths.get(key)?{None=>Ok(0),Some(bytes)=>u64_in(&mut std::io::Cursor::new(bytes))}
    }
}

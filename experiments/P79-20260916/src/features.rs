use std::io;
use crate::unicode;
fn fail()->io::Error{io::Error::other("invalid canonical JSON path")}
struct Parser<'a>{b:&'a[u8],p:usize}
impl<'a> Parser<'a>{
    fn ws(&mut self){while self.p<self.b.len() && matches!(self.b[self.p],b' '|b'\n'|b'\r'|b'\t'){self.p+=1;}}
    fn expect(&mut self,c:u8)->io::Result<()>{self.ws();if self.b.get(self.p)!=Some(&c){return Err(fail());}self.p+=1;Ok(())}
    fn hex(&mut self)->io::Result<u32>{
        let mut n=0;for _ in 0..4{let c=*self.b.get(self.p).ok_or_else(fail)?;self.p+=1;n=n*16+match c{b'0'..=b'9'=>(c-b'0')as u32,b'a'..=b'f'=>(c-b'a'+10)as u32,b'A'..=b'F'=>(c-b'A'+10)as u32,_=>return Err(fail())};}Ok(n)
    }
    fn string(&mut self)->io::Result<String>{
        self.expect(b'"')?;let mut bytes=Vec::new();
        loop{let c=*self.b.get(self.p).ok_or_else(fail)?;self.p+=1;
            match c{
                b'"'=>return String::from_utf8(bytes).map_err(|_|fail()),
                b'\\'=>{let escaped=*self.b.get(self.p).ok_or_else(fail)?;self.p+=1;
                    match escaped {
                        b'"'|b'\\'|b'/'=>bytes.push(escaped),b'b'=>bytes.push(8),b'f'=>bytes.push(12),b'n'=>bytes.push(10),b'r'=>bytes.push(13),b't'=>bytes.push(9),
                        b'u'=>{let mut cp=self.hex()?;if (0xD800..=0xDBFF).contains(&cp){if self.b.get(self.p..self.p+2)!=Some(b"\\u"){return Err(fail());}self.p+=2;let low=self.hex()?;if !(0xDC00..=0xDFFF).contains(&low){return Err(fail());}cp=0x10000+((cp-0xD800)<<10)+(low-0xDC00);}
                            let c=char::from_u32(cp).ok_or_else(fail)?;let mut buf=[0;4];bytes.extend_from_slice(c.encode_utf8(&mut buf).as_bytes());},
                        _=>return Err(fail())
                    }
                },
                0..=31=>return Err(fail()),_=>bytes.push(c)
            }
        }
    }
}
pub fn path(key:&str)->io::Result<(String,String,Vec<(String,String)>,String)>{
    let mut p=Parser{b:key.as_bytes(),p:0};p.expect(b'[')?;let root=p.string()?;p.expect(b',')?;let rp=p.string()?;p.expect(b',')?;p.expect(b'[')?;
    let mut events=Vec::new();p.ws();
    if p.b.get(p.p)!=Some(&b']'){
        loop{p.expect(b'[')?;let m=p.string()?;p.expect(b',')?;let pos=p.string()?;p.expect(b']')?;events.push((m,pos));p.ws();if p.b.get(p.p)!=Some(&b','){break;}p.p+=1;}
    }
    p.expect(b']')?;p.expect(b',')?;let final_pos=p.string()?;p.expect(b']')?;p.ws();if p.p!=p.b.len(){return Err(fail());}
    Ok((root,rp,events,final_pos))
}
const fn crc_table()->[u32;256]{let mut table=[0;256];let mut n=0;while n<256{let mut c=n as u32;let mut i=0;while i<8{c=if c&1!=0{0xedb88320^(c>>1)}else{c>>1};i+=1;}table[n]=c;n+=1;}table}
const CRC:[u32;256]=crc_table();
pub fn crc32(s:&str)->u32 {let mut c=0xffffffff;for &b in s.as_bytes(){c=CRC[((c^(b as u32))&255)as usize]^(c>>8);}c^0xffffffff}
fn unique(mut values:Vec<u32>)->Vec<u32>{values.sort_unstable();values.dedup();values}
fn relevant(mid:&str)->bool{["CASE_","POSS_","AGR_"].iter().any(|p|mid.starts_with(p))}
fn signature_mid(mid:&str)->bool{relevant(mid)||mid.starts_with("PART_")||mid.starts_with("CONV_")}
fn pybool(b:bool)->&'static str{if b{"True"}else{"False"}}
pub fn extract(words:&[String],i:usize,key:&str)->io::Result<(Vec<u32>,Vec<u32>,Vec<u32>)>{
    if i>=words.len(){return Err(io::Error::other("word index"));}
    let (root,rp,events,final_pos)=path(key)?;
    let signature=format!("{}/{}",final_pos,events.iter().filter(|e|signature_mid(&e.0)).map(|e|e.0.as_str()).collect::<Vec<_>>().join("/"));
    let mut ds=vec![format!("P={final_pos}"),format!("RP={rp}"),format!("RP_P={rp}:{final_pos}"),format!("R={root}"),format!("R_P={root}:{final_pos}"),format!("SIG={signature}"),format!("PATH={}",events.iter().map(|e|format!("{}:{}",e.0,e.1)).collect::<Vec<_>>().join(";"))];
    for (j,(mid,pos)) in events.iter().enumerate(){ds.push(format!("M={mid}:{pos}"));if j>0{ds.push(format!("MM={}:{mid}",events[j-1].0));}}
    let raw=&words[i];let word=unicode::lower(raw);
    let mut local:Vec<u32>=ds.iter().map(|d|crc32(d)).collect();
    local.extend(ds.iter().map(|d|crc32(&format!("W={word}|{d}"))));
    local.push(crc32(&format!("CAP={}|{final_pos}",pybool(unicode::first_upper(raw)))));
    let letters:Vec<char>=word.chars().collect();
    for size in [2,3,4]{if letters.len()>=size{let ending:String=letters[letters.len()-size..].iter().collect();local.push(crc32(&format!("END{size}={ending}|{signature}")));}}
    let mut context=Vec::new();let mut targets=vec![format!("P={final_pos}"),format!("SIG={signature}"),format!("R={root}")];targets.extend(events.iter().map(|e|format!("M={}",e.0)));
    for off in [-3,-2,-1,1,2,3]{
        let j=i as isize+off;let inbounds=j>=0 && (j as usize)<words.len();
        let neighbor=if inbounds{unicode::lower(&words[j as usize])}else if j<0{"<BOS>".to_owned()}else{"<EOS>".to_owned()};
        for target in &targets{context.push(crc32(&format!("N{off}={neighbor}|{target}")));}
        if inbounds{context.push(crc32(&format!("NC{off}={}|{signature}",pybool(unicode::first_upper(&words[j as usize])))));}
    }
    for direction in [-1isize,1]{
        for dist in 4..13{
            let j=i as isize+dist*direction;if j<0 || j as usize>=words.len(){break;}
            let j=j as usize;if words[(i.min(j)+1)..i.max(j)].iter().any(|w|matches!(w.as_str(),"."|";"|"!"|"?")){break;}
            let neighbor=unicode::lower(&words[j]);context.push(crc32(&format!("BAG{direction}={neighbor}|P={final_pos}")));
            for (mid,_) in &events{if relevant(mid){context.push(crc32(&format!("BAG{direction}={neighbor}|M={mid}")));}}
        }
    }
    let local=unique(local);let context=unique(context);let mut indices=unique(local.iter().map(|x|x%524288).collect());
    indices.extend(unique(context.iter().map(|x|524288+x%524288).collect()));
    Ok((local,context,indices))
}

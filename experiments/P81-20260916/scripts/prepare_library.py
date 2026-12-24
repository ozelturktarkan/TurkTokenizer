import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
p=BASE/"src/runtime.rs";t=p.read_text(encoding="utf-8-sig")
t=t.replace('pub fn analyze(&mut self,text:&str,audit:bool)->io::Result<(V,V)>{self.process(text,audit,true)}','pub fn analyze(&mut self,text:&str,audit:bool)->io::Result<(V,V)>{let (result,trace,_)=self.process(text,audit,true)?;Ok((result,trace))}')
t=t.replace('pub fn encode(&mut self,text:&str)->io::Result<V>{Ok(self.process(text,false,false)?.0)}','pub fn encode(&mut self,text:&str)->io::Result<Vec<u32>>{Ok(self.process(text,false,false)?.2)}')
t=t.replace('fn process(&mut self,text:&str,audit:bool,full:bool)->io::Result<(V,V)>','fn process(&mut self,text:&str,audit:bool,full:bool)->io::Result<(V,V,Vec<u32>)>')
t=t.replace('}else{ids_value(&ids)};\n        Ok((result,V::Array(trace)))','}else{V::Null};\n        Ok((result,V::Array(trace),ids))')
p.write_text(t,encoding="utf8")
p=BASE/"src/main.rs";t=p.read_text(encoding="utf-8-sig")
t=t.replace('fn request(m:&mut runtime::Runtime', 'fn ids_json(ids:Vec<u32>)->V{V::Array(ids.into_iter().map(|id|n(id as usize)).collect())}\nfn request(m:&mut runtime::Runtime')
t=t.replace('"result":m.encode(r.get("text").string()?)?', '"result":ids_json(m.encode(r.get("text").string()?)?)')
t=t.replace('if mode=="--encode"{model.encode(&text)?}', 'if mode=="--encode"{ids_json(model.encode(&text)?)}')
p.write_text(t,encoding="utf8")
(BASE/"examples").mkdir(exist_ok=True)
(BASE/"examples/roundtrip.rs").write_text('''use std::{io,path::Path};
use turktokenizer_p81::Tokenizer;
fn main()->io::Result<()>{
    let args:Vec<String>=std::env::args().collect();
    let data=args.get(1).map_or("data",String::as_str);
    let text=args.get(2).map_or("Çocuklar sessizce geldiler.",String::as_str);
    let mut tokenizer=Tokenizer::open(Path::new(data),8*1024*1024)?;
    let ids=tokenizer.encode(text)?;
    assert_eq!(tokenizer.decode(&ids)?,text);
    let (analysis,_)=tokenizer.analyze(text,false)?;
    let expected:Vec<u32>=analysis.get("input_ids").array().iter().map(|n|n.usize().unwrap() as u32).collect();
    assert_eq!(ids,expected);
    println!("{:?}",ids);
    Ok(())
}
''',encoding="utf8")

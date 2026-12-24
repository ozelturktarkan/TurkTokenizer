import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
p=BASE/"src/runtime.rs";t=p.read_text(encoding="utf-8-sig")
t=t.replace('pub fn analyze(&mut self,text:&str,audit:bool)->io::Result<(V,V)>{','pub fn analyze(&mut self,text:&str,audit:bool)->io::Result<(V,V)>{self.process(text,audit,true)}\n    pub fn encode(&mut self,text:&str)->io::Result<V>{Ok(self.process(text,false,false)?.0)}\n    fn process(&mut self,text:&str,audit:bool,full:bool)->io::Result<(V,V)>{')
t=t.replace('chosen=paths[selected].clone();let score=', 'chosen=if full||audit {paths[selected].clone()}else{obj!("parts":paths[selected].get("parts").clone())};let score=')
t=t.replace('                    decision=obj!(', '                    if full||audit { decision=obj!(')
t=t.replace('"version":s("P11S-KNOWN-NAME-AMBIGUITY-1")));','"version":s("P11S-KNOWN-NAME-AMBIGUITY-1"))); }')
t=t.replace('            spans.push(obj!(', '            if full { spans.push(obj!(')
t=t.replace('"proposal":decision,"admission":ad,"boundary":edge));','"proposal":decision,"admission":ad,"boundary":edge)); }')
t=t.replace('        Ok((obj!("tokenizer_version":', '        let result=if full {obj!("tokenizer_version":')
t=t.replace('"a1_contract_id":s("5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6")),V::Array(trace)))','"a1_contract_id":s("5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"))}else{ids_value(&ids)};\n        Ok((result,V::Array(trace)))')
p.write_text(t,encoding="utf8")
p=BASE/"src/main.rs";t=p.read_text(encoding="utf-8-sig")
t=t.replace('"analyze"|"encode"=>{','"encode" if !r.get("audit").boolean()=>Ok(obj!("ok":V::Bool(true),"result":m.encode(r.get("text").string()?)?)),\n        "analyze"|"encode"=>{')
t=t.replace('let (result,_)=model.analyze(&text,false)?;\n            if mode=="--encode"{result.get("input_ids").clone()}else{result}', 'if mode=="--encode"{model.encode(&text)?}else{model.analyze(&text,false)?.0}')
t=t.replace('let mut cache_limit=2*1024*1024;','let mut cache_limit=8*1024*1024;')
p.write_text(t,encoding="utf8")
# A conventional dependency-free Rust package, with a reusable Rust library.
main=t[t.index('mod search;'):t.index('use std::{io::')]
lib='//! Python-free inference with the frozen P21 behavior contract.\n'+main.replace('mod json;','pub mod json;').replace('mod runtime;','pub mod runtime;')+'\npub use runtime::Runtime as Tokenizer;\n'
(BASE/"src/lib.rs").write_text(lib,encoding="utf8")
(BASE/"Cargo.toml").write_text('''[package]
name = "turktokenizer-p81"
version = "0.1.0"
edition = "2021"
publish = false

[lib]
name = "turktokenizer_p81"
path = "src/lib.rs"

[[bin]]
name = "turktokenizer"
path = "src/main.rs"

[profile.release]
opt-level = 3
panic = "abort"
codegen-units = 1
strip = "symbols"
''',encoding="utf8")
print("ID-only API avoids retaining diagnostic span objects; library and Cargo manifest added",flush=True)

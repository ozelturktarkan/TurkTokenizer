import sys,shutil
from pathlib import Path
BASE=Path(r"V:\TurkTokenizer\Deneyler\P82-20260916")
P81=BASE.parent/"P81-20260916"
snapshot=BASE/"paged-profile-src";snapshot.mkdir()
for p in (BASE/"src").glob("*.rs"):shutil.copy2(p,snapshot/p.name)
# Final code: remove diagnostic timers while retaining only bounded I/O buffering.
for file in ["tables.rs","lexicon.rs"]:
 p=BASE/"src"/file;t=p.read_text()
 import re
 t=re.sub(r'pub fn (\w+)\(&mut self,([^)]*)\)->io::Result<([^\n]+?)>\{let started=std::time::Instant::now\(\);let result=self\.\1_profile_body\([^)]*\);crate::metrics::record\(\d,started.elapsed\(\).as_nanos\(\)\);result\}\n fn \1_profile_body',r'pub fn \1',t)
 assert "_profile_body" not in t,file
 p.write_text(t,encoding="utf8")
for file in ["main.rs","lib.rs"]:
 p=BASE/"src"/file;t=p.read_text().replace("\nmod metrics;\n","\n")
 if file=="main.rs":
  t=t.replace(',"io_profile":crate::metrics::snapshot()','')
  t=t.replace("P82-DEVELOPMENT","P82-STANDALONE-RUST-v1").replace("let mut cache_limit=8*1024*1024;","let mut cache_limit=4*1024*1024;").replace("TurkTokenizer P81:","TurkTokenizer P82:").replace('eprintln!("P81:', 'eprintln!("P82:')
 p.write_text(t,encoding="utf8")
# Keep the old metrics source as historical material, but it is not in final module graph.
p=BASE/"src/runtime.rs";t=p.read_text()
t=t.replace("struct Cached { raw:String, serialized:String, charge:usize }","struct Cached { raw:Box<str>, serialized:Box<str>, charge:usize }")
t=t.replace(".position(|e|e.raw==raw)",".position(|e|e.raw.as_ref()==raw)")
t=t.replace("let serialized=result.dump();let key=raw.to_string();let charge=key.capacity()+serialized.capacity()+std::mem::size_of::<Cached>();","let serialized=result.dump().into_boxed_str();let key:Box<str>=raw.into();let charge=key.len()+serialized.len()+std::mem::size_of::<Cached>();")
assert "serialized.capacity()" not in t
p.write_text(t,encoding="utf8")
for name in ["Cargo.toml","Cargo.lock"]:
 p=BASE/name;t=p.read_text().replace("turktokenizer-p81","turktokenizer-p82").replace("turktokenizer_p81","turktokenizer_p82").replace('version = "0.1.0"','version = "0.2.0"');p.write_text(t,encoding="utf8")
(BASE/"examples").mkdir()
p=BASE/"examples/roundtrip.rs";p.write_text((P81/"examples/roundtrip.rs").read_text().replace("turktokenizer_p81","turktokenizer_p82").replace("8*1024*1024","4*1024*1024"),encoding="utf8")
p=BASE/"scripts/client.py";t=p.read_text().replace('cache_bytes=8388608','cache_bytes=4194304');p.write_text(t,encoding="utf8")
p=BASE/"scripts/benchmark.py";t=p.read_text().replace('cache_bytes=8388608','cache_bytes=4194304').replace('else 8388608','else 4194304');p.write_text(t,encoding="utf8")
print("Final candidate uses exact-length Box<str>, 4 MiB default candidate cache, 32 KiB page cache per opened model table/file; diagnostics removed.")

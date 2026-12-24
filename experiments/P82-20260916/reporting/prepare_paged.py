import sys,shutil
from pathlib import Path
BASE=Path(r"V:\TurkTokenizer\Deneyler\P82-20260916")
profile=BASE/"profile-src";profile.mkdir()
for p in (BASE/"src").glob("*.rs"):shutil.copy2(p,profile/p.name)
for name in ["main.rs","lib.rs"]:
 p=BASE/"src"/name;t=p.read_text(encoding="utf8")+"\nmod paged_file;\n";p.write_text(t,encoding="utf8")
p=BASE/"src/tables.rs";t=p.read_text()
t=t.replace("use std::fs::File;","use crate::paged_file::PagedFile;").replace(",BufReader","")
t=t.replace("file:BufReader<File>","file:PagedFile").replace("BufReader::with_capacity(1024,File::open(path)?)","PagedFile::open(path)?").replace("file.get_ref().metadata()?.len()","file.len()")
p.write_text(t,encoding="utf8")
p=BASE/"src/lexicon.rs";t=p.read_text().replace("use std::fs::File;","use crate::paged_file::PagedFile;")
t=t.replace("lexemes:File","lexemes:PagedFile").replace('File::open(dir.join("lexemes.bin"))?','PagedFile::open(&dir.join("lexemes.bin"))?').replace("lexemes.metadata()?.len()","lexemes.len()")
p.write_text(t,encoding="utf8")
p=BASE/"src/runtime.rs";t=p.read_text()
t=t.replace('"payload_bytes":n(self.cache_bytes),','"serialized_bytes":n(self.cache.iter().map(|e|e.serialized.len()).sum()),"payload_bytes":n(self.cache_bytes),')
p.write_text(t,encoding="utf8")
print("P82 paged reader prototype prepared")

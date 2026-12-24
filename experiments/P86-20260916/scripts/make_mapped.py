from pathlib import Path
import hashlib
DEST=Path('V:/TurkTokenizer/Deneyler/P86-20260916');SOURCE=DEST.parent/'P82-20260916/src';target=DEST/'src/optimized';target.mkdir(exist_ok=False)
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob('*.rs')}
for p in SOURCE.glob('*.rs'):(target/p.name).write_bytes(p.read_bytes())
(target/'paged_file.rs').write_bytes((DEST/'src/mapped_file.rs').read_bytes())
p=target/'codec.rs';s=p.read_text(encoding='utf8').replace('use std::fs::File;','use crate::paged_file::PagedFile;').replace('surfaces:File','surfaces:PagedFile').replace('File::open(dir.join("surfaces.bin"))?','PagedFile::open(&dir.join("surfaces.bin"))?').replace('surfaces.metadata()?.len()','surfaces.len()');p.write_text(s,encoding='utf8')
p=target/'lib.rs';s=p.read_text(encoding='utf8').replace('mod paged_file;','pub mod paged_file;');p.write_text(s,encoding='utf8')
# Separate representation-only ablation wrapper; same engine as mapped.exe.
s=(DEST.parent/'P84-20260916/src/hybrid.rs').read_text(encoding='utf8').replace('use std::{fs::File,','use p82::paged_file::PagedFile;\nuse std::{').replace('file:File','file:PagedFile').replace('File::open(data.join("codec/surfaces.bin"))?','PagedFile::open(&data.join("codec/surfaces.bin"))?').replace('file.metadata()?.len()','file.len()')
(DEST/'src/mapped_hybrid.rs').write_text(s,encoding='utf8')
s=(DEST/'src/main.rs').read_text(encoding='utf8').replace('#[path="../../P84-20260916/src/hybrid.rs"]mod hybrid;','#[path="mapped_hybrid.rs"]mod hybrid;')
(DEST/'src/fast_main.rs').write_text(s,encoding='utf8')
assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob('*.rs')}
print('P86-only mapping implementation ready')
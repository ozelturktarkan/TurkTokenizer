import os,sys,json,hashlib,struct,unicodedata
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1")
sys.path[:0]=[str(SOURCE),str(SOURCE/".deps-s06")]
import bootstrap,compact_codec_p63 as compact,optimized_p63,codec_p21

def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(path,obj):
 with path.open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def blob(s):
 b=s.encode("utf8");return struct.pack("<I",len(b))+b

# Verify immutable predecessor and compact codec inputs before deriving anything.
prior={}
for stage,key in [(70,"experiment_files_sha256"),(71,"files_sha256"),(72,"files_sha256"),(73,"files_sha256")]:
 b=BASE.parent/f"P{stage}-20260915";r=json.loads((b/"release-receipt.json").read_text(encoding="utf8"))
 for n,h in r[key].items():assert sha(b/n)==h,(stage,n)
 prior[str(stage)]=dict(receipt_sha256=sha(b/"release-receipt.json"),files=len(r[key]))
codec=compact.make_codec(codec_p21.Tokenizer,SOURCE,optimized_p63.DEFAULT_MANIFEST,optimized_p63.MANIFEST_SHA256)
image=codec._p63_image;count=image.count;assert count==345127
surfaces=BASE/"data/surfaces.bin"
with surfaces.open("xb") as f:
 f.write(b"P74SUR1\0"+struct.pack("<Q",count))
 f.write(b"\0"*(8*(count+1)));offsets=[]
 for i in range(count):
  offsets.append(f.tell());f.write(image.surface(i))
 offsets.append(f.tell());f.seek(16)
 for n in offsets:f.write(struct.pack("<Q",n))
# Independently re-read every exported ID, rather than trusting offsets construction.
with surfaces.open("rb") as f:
 for i in range(count):
  f.seek(16+i*8);a,b=struct.unpack("<QQ",f.read(16));f.seek(a)
  assert f.read(b-a)==image.surface(i),i
print("SURFACES EXPORTED/VERIFIED",count,flush=True)
rows=[]
for i in range(count):
 kind=image.schema(i)["kind"]
 if kind in ("ROOT","AFFIX"):rows.append((kind+"\0"+image.key(i),i))
rows.sort();assert len(rows)==342815 and len({k for k,_ in rows})==len(rows)
lookup=BASE/"data/lookup.bin"
with lookup.open("xb") as f:
 f.write(b"P73TAB1\0"+struct.pack("<Q",len(rows)));f.write(b"\0"*(8*len(rows)));offsets=[]
 for k,i in rows:
  offsets.append(f.tell());f.write(blob(k));f.write(struct.pack("<II",4,i))
 f.seek(16)
 for n in offsets:f.write(struct.pack("<Q",n))
with lookup.open("rb") as f:
 for j,(key,i) in enumerate(rows):
  f.seek(16+j*8);offset=struct.unpack("<Q",f.read(8))[0];f.seek(offset)
  n=struct.unpack("<I",f.read(4))[0];k=f.read(n).decode("utf8")
  size,actual=struct.unpack("<II",f.read(8));kind,s=k.split("\0",1)
  assert size==4 and actual==i and codec.lookup[(kind,s)]==i and k==key,(j,key)
print("LOOKUP EXPORTED/VERIFIED",len(rows),flush=True)
bpe_path=SOURCE/"models/s06e-r4bpe/bpe.json";bpe=json.loads(bpe_path.read_text(encoding="utf8"))
assert bpe["chunk_bytes"]==256 and len(codec.bpe.rules)==2048 and len(codec.bpe.pieces)==2304
rules=sorted((a,b,rank,n) for (a,b),(rank,n) in codec.bpe.rules.items())
with (BASE/"src/bpe_data.rs").open("x",encoding="utf8") as f:
 f.write("pub const RULES:&[(u32,u32,u32,u32)]=&[\n")
 for row in rules:f.write("("+",".join(map(str,row))+"),\n")
 f.write("];\n")
# New Unicode operations only. Keep P73 normalization/upper code unchanged.
assert unicodedata.unidata_version=="14.0.0"
ranges=[];start=0;previous=None;fold=[]
for cp in range(0x110000):
 ch=chr(cp);flags=int(ch.isalpha())|int(ch.isalnum())*2|int(ch.isspace())*4
 if flags!=previous:
  if previous:ranges.append((start,cp-1,previous))
  start=cp;previous=flags
 if not 0xD800<=cp<=0xDFFF and ch.casefold()!=ch:fold.append((cp,[ord(c) for c in ch.casefold()]))
if previous:ranges.append((start,0x10ffff,previous))
with (BASE/"src/text_props_data.rs").open("x",encoding="utf8") as f:
 f.write("pub const RANGES:&[(u32,u32,u32)]=&[\n")
 for row in ranges:f.write("("+",".join(map(str,row))+"),\n")
 f.write("];\npub const FOLD:&[(u32,&[u32])]=&[\n")
 for cp,out in fold:f.write("("+str(cp)+",&["+ ",".join(map(str,out))+"]),\n")
 f.write("];\n")
write(BASE/"data/build.json",dict(stage="P74",surfaces=count,lookup=len(rows),bpe_pieces=2304,bpe_merges=2048,chunk_bytes=256,
 bpe_sha256=sha(bpe_path),compact_manifest_sha256=sha(optimized_p63.DEFAULT_MANIFEST),compact_image_sha256=image.manifest["binary_sha256"],
 unicode_version=unicodedata.unidata_version,property_ranges=len(ranges),casefold_mappings=len(fold),codec_ranges=codec.ranges,
 protected_predecessors=prior,all_exported_records_checked=True,model_or_ids_changed=False))
image.close()
print("BUILD DATA PASS",flush=True)
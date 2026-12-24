import os,sys,json,hashlib,re,unicodedata
from pathlib import Path
BASE=Path(__file__).resolve().parents[1];SOURCE=Path("C:/TurkTokenizer")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1")
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(p,obj):
 with p.open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
old={}
for stage,key in [(70,"experiment_files_sha256"),(71,"files_sha256"),(72,"files_sha256"),(73,"files_sha256"),(74,"files_sha256")]:
 b=BASE.parent/f"P{stage}-20260915";r=json.loads((b/"release-receipt.json").read_text(encoding="utf8"))
 for n,h in r[key].items():assert sha(b/n)==h,(stage,n)
 old[str(stage)]=dict(receipt_sha256=sha(b/"release-receipt.json"),files=len(r[key]))
assert unicodedata.unidata_version=="14.0.0"
word=re.compile(r"\w");decimal=re.compile(r"\d")
url=[re.compile(c,re.I) for c in "htpsw"]
ranges=[];start=0;previous=None
for cp in range(0x110000):
 c=chr(cp)
 flags=int(c=="_" or unicodedata.category(c)[0] in "LNM")
 flags|=bool(word.fullmatch(c))*2|bool(decimal.fullmatch(c))*4|c.isdigit()*8|c.islower()*16|c.isupper()*32
 for j,p in enumerate(url):flags|=bool(p.fullmatch(c))<<(6+j)
 if flags!=previous:
  if previous:ranges.append((start,cp-1,previous))
  start=cp;previous=flags
if previous:ranges.append((start,0x10ffff,previous))
with (BASE/"src/raw_props_data.rs").open("x",encoding="utf8") as f:
 f.write("pub const RANGES:&[(u32,u32,u32)]=&[\n")
 for r in ranges:f.write("("+",".join(map(str,r))+"),\n")
 f.write("];\n")
kinds=["LAYOUT","WORD","ABBREVIATION","IDENTIFIER","HYPHENATED","PUNCTUATION","URL","EMAIL","NUMBER","ORDINAL","CODE_FENCE","INLINE_CODE","LONG_RUN"]
write(BASE/"data/kinds.json",kinds)
write(BASE/"data/build.json",dict(stage="P75",unicode=unicodedata.unidata_version,property_ranges=len(ranges),python=sys.version,
 sources_sha256={n:sha(SOURCE/n) for n in ("context_p19.py","segmentation_s02.py","s06e_r4bpe.py","boundary_p20.py")},
 inherited_tables={n:sha(BASE.parent/"P74-20260915/data"/n) for n in ("lookup.bin","surfaces.bin")},
 protected_predecessors=old,model_or_ids_changed=False))
print("PROPERTY TABLE BUILD PASS",len(ranges),flush=True)
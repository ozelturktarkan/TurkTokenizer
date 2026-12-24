import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p76_support import *
import sqlite3,pickle,io
from dataclasses import asdict
from r5.lexicon import Lexeme
def lex_blob(e):
 assert type(e) is Lexeme
 assert type(e.attrs) is frozenset and type(e.source_line) is int and 0<=e.source_line<2**32
 return b"".join(packed(getattr(e,k)) for k in ("id","lemma","stem","pos","pronunciation","secondary"))+uint(e.source_line)+uint(len(e.attrs))+b"".join(packed(x) for x in sorted(e.attrs))
def unlex(b):
 r=io.BytesIO(b)
 def u():return struct.unpack("<I",r.read(4))[0]
 def s():return r.read(u()).decode("utf8")
 fields=[s() for _ in range(6)];line=u();attrs=frozenset(s() for _ in range(u()))
 assert not r.read()
 return Lexeme(fields[0],fields[1],fields[2],fields[3],attrs,fields[4],line,fields[5])
def table(path,rows):
 rows=sorted(rows.items())
 with path.open("xb") as f:
  f.write(b"P73TAB1\0"+struct.pack("<Q",len(rows))+b"\0"*(len(rows)*8));offsets=[]
  for k,v in rows:offsets.append(f.tell());f.write(packed(k)+raw_blob(v))
  f.seek(16);f.write(b"".join(struct.pack("<Q",x) for x in offsets))
def main():
 old=verify_old();manifest=read(P70/"data/manifest.json")
 assert sha(P70/"data/tables.sqlite3")==manifest["binary_sha256"]
 db=sqlite3.connect((P70/"data/tables.sqlite3").as_uri()+"?mode=ro",uri=True)
 db.execute("PRAGMA query_only=ON");db.execute("PRAGMA cache_size=-512");db.execute("PRAGMA mmap_size=0")
 pool={};values=[];checked=0;counts={};name_keys=set();name_kinds=set()
 def intern(e):
  b=lex_blob(e);assert unlex(b)==e
  if b not in pool:pool[b]=len(values);values.append(b)
  return pool[b]
 def refs(es):return uint(len(es))+b"".join(uint(intern(e)) for e in es)
 for name in ["lex_entries","lex_by_stem","lex_seed_index","replay_lexemes","name_readings"]:
  rows={}
  for key,payload in db.execute("SELECT key,payload FROM records WHERE table_name=? ORDER BY position",(name,)):
   obj=pickle.loads(payload)
   if name in ("lex_entries","replay_lexemes"):b=refs([obj])
   elif name=="name_readings":
    name_keys.update(obj);name_kinds.add(obj["kind"])
    assert obj["kind"] in ("ROOT_NAME","INFLECTED_TITLE")
    blob=json.dumps(obj,ensure_ascii=False,separators=(",",":")).encode("utf8")
    restored=json.loads(blob);identical(restored,obj);assert list(restored)==list(obj)
    b=uint(1 if obj["kind"]=="ROOT_NAME" else 2)+raw_blob(blob)
   else:b=refs(obj)
   rows[key]=b;checked+=1
  counts[name]=len(rows);assert len(rows)==manifest["tables"][name]
  table(BASE/"data"/(name+".bin"),rows);print("EXPORTED",name,len(rows),flush=True)
 provider=pickle.loads(db.execute("SELECT payload FROM records WHERE table_name='metadata' AND key='provider_small'").fetchone()[0])
 rows={k:uint(i)+refs(v) for i,(k,v) in enumerate(provider["bound_seeds"].items())}
 table(BASE/"data/bound_seeds.bin",rows);counts["bound_seeds"]=len(rows);checked+=len(rows)
 with (BASE/"data/lexemes.bin").open("xb") as f:
  f.write(b"P76LEX1\0"+struct.pack("<Q",len(values))+b"\0"*(len(values)*8));offsets=[]
  for b in values:offsets.append(f.tell());f.write(raw_blob(b))
  f.seek(16);f.write(b"".join(struct.pack("<Q",x) for x in offsets))
 sources=["upstream/base/src/r5/lexicon.py","surface_search_p11.py","grammar_p11.py","surface_candidates_p21.py","typed_candidates_p21.py"]
 write(BASE/"data/build.json",dict(stage="P76",format="P76_FIXED_LEXEMES_AND_ORDERED_REFS_1",tables=counts,distinct_full_lexeme_values=len(values),
  source_image_sha256=manifest["binary_sha256"],source_manifest_sha256=sha(P70/"data/manifest.json"),checked_source_records=checked,
  native_image_bytes=sum(q.stat().st_size for q in (BASE/"data").glob("*.bin")),
  files_sha256={q.name:sha(q) for q in (BASE/"data").glob("*.bin")},sources_sha256={n:sha(SOURCE/n) for n in sources},
  name_reading_fields=sorted(name_keys),name_reading_kinds=sorted(name_kinds),lexeme_value_deduplication="Complete serialized value including all attrs; never ID alone",
  order="Lists retain order; bound prefix hits retain source dictionary position; seed dedup keeps last value for ID before (-stem_char_length,ID) sorting",
  pickle_scope="Only SHA256-verified trusted local P70 image during one-time export; no SQLite/pickle in native runtime",protected_files=old))
 db.close();print("BUILD PASS",counts,len(values),flush=True)
if __name__=="__main__":main()
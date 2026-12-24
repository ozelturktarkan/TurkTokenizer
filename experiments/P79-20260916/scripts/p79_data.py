from p79_support import *
import io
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

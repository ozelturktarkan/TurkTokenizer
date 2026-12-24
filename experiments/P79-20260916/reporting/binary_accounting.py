import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p79_support import *
def pe(p):
 b=p.read_bytes();nt=struct.unpack_from("<I",b,0x3c)[0];assert b[nt:nt+4]==b"PE\0\0"
 count=struct.unpack_from("<H",b,nt+6)[0];size=struct.unpack_from("<H",b,nt+20)[0];opt=nt+24
 assert struct.unpack_from("<H",b,opt)[0]==0x20b
 sections=[]
 for i in range(count):
  off=opt+size+40*i;vsize,va,rawsize,raw=struct.unpack_from("<IIII",b,off+8)
  sections.append(dict(name=b[off:off+8].rstrip(b"\0").decode(),virtual_size=vsize,rva=va,raw_bytes=rawsize,file_offset=raw))
 def address(rva):
  for s in sections:
   if s["rva"]<=rva<s["rva"]+max(s["virtual_size"],s["raw_bytes"]):return s["file_offset"]+rva-s["rva"]
  raise ValueError(("RVA",rva))
 def string(rva):
  off=address(rva);end=b.index(0,off);return b[off:end].decode("ascii")
 irva,isize=struct.unpack_from("<II",b,opt+112+8);imports=[]
 if irva:
  pos=address(irva)
  while any(row:=struct.unpack_from("<IIIII",b,pos)):
   imports.append(string(row[3]));pos+=20
 return dict(path=str(p),sha256=sha(p),file_bytes=len(b),size_of_image=struct.unpack_from("<I",b,opt+56)[0],sections=sections,imported_dlls=imports)
old=pe(P78/"bin/a1_rules_v1.exe");new=pe(BASE/"bin/a1_search_v1.exe")
result=dict(p78=old,p79=new,added_dlls=sorted(set(new["imported_dlls"])-set(old["imported_dlls"])),
 removed_dlls=sorted(set(old["imported_dlls"])-set(new["imported_dlls"])),binary_growth_bytes=new["file_bytes"]-old["file_bytes"],
 scope="Static PE file/image accounting only. Virtual image size is not RSS; allocator retained pages and loaded/shared library pages require separate measurement. No code or allocator changes.")
write(BASE/"reporting/binary-accounting.json",result)
print(json.dumps(result,ensure_ascii=False,indent=2))

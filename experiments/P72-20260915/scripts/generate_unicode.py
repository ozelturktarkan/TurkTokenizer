"""Generate Unicode 14.0.0 tables from the same Python semantics as frozen P21."""
import sys,json,unicodedata as ud,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
assert ud.unidata_version=="14.0.0"
out=[];lower=[];decomp=[];compose=[];ranges=[]
start=None;last=None;previous=None
for cp in range(0x110000):
    if 0xD800<=cp<=0xDFFF:continue
    ch=chr(cp);cased=ch.islower() or ch.isupper() or ch.istitle()
    # Derive the exact Case_Ignorable property used by CPython's final-sigma rule.
    probe="AΣ"+ch+(" " if cased else "A")
    ignorable=probe.lower()[1]==("ς" if cased else "σ")
    flags=int(cased)|int(ignorable)*2|int(ch.isupper())*4
    props=(flags,ud.combining(ch))
    if start is not None and (props!=previous or cp!=last+1):
        if previous!=(0,0):ranges.append((start,last,*previous))
        start=None
    if start is None:start=cp;previous=props
    last=cp
    lo=[ord(c) for c in ch.lower()]
    if lo!=[cp]:lower.append((cp,lo))
    d=ud.decomposition(ch)
    if d and not d.startswith("<"):
        seq=[int(x,16) for x in d.split()];decomp.append((cp,seq))
        if len(seq)==2 and ud.normalize("NFC","".join(map(chr,seq)))==ch:compose.append((seq[0],seq[1],cp))
if start is not None and previous!=(0,0):ranges.append((start,last,*previous))
def emit_map(name,values):
    out.append("pub static "+name+": &[(u32, &[u32])] = &[")
    out.extend("("+str(cp)+",&["+",".join(map(str,seq))+"])," for cp,seq in values)
    out.append("];")
emit_map("DECOMPOSITION",decomp);emit_map("LOWER",lower)
out.append("pub static COMPOSITION: &[(u32,u32,u32)] = &[")
out.extend("("+",".join(map(str,row))+")," for row in sorted(compose));out.append("];")
out.append("pub static PROPERTIES: &[(u32,u32,u8,u8)] = &[")
out.extend("("+",".join(map(str,row))+")," for row in ranges);out.append("];")
path=BASE/"src/unicode14_data.rs"
with path.open("x",encoding="utf8") as f:f.write("\n".join(out)+"\n")
source=BASE.parent/"P71-20260915/src/score_core.rs"
s=source.read_text(encoding="utf8");numeric=s[s.index("fn pairwise"):s.index("fn u32_input")].replace("fn sum(","pub fn sum(")
with (BASE/"src/numeric.rs").open("x",encoding="utf8") as f:f.write("// Exact P71 summation bodies; only sum visibility changed.\n"+numeric)
record=dict(unicode=ud.unidata_version,python=sys.version,decomposition=len(decomp),composition=len(compose),lower=len(lower),property_ranges=len(ranges),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),generated_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
with (BASE/"data/unicode-generation.json").open("x",encoding="utf8") as f:json.dump(record,f,indent=2)
print(json.dumps(record))

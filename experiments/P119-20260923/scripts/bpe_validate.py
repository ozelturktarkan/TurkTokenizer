from common import *
from tokenizers import Tokenizer
rows=read(P82/'fixtures/corpus.json')[:84];reference=Tokenizer.from_file(str(ROOT/'results_architecture_p56/bpe32k.json'));n=Native('baseline.exe');digest=hashlib.sha256();positions=0
try:
 for row in rows:
  ids=reference.encode(row['text'],add_special_tokens=False).ids
  native=n.call('bpe',text=row['text']);assert native==ids,row['id']
  assert n.call('bpe_decode',ids=ids)==row['text']
  positions+=len(ids);digest.update(struct.pack('<'+'I'*len(ids),*ids))
finally:n.close()
assert positions==18310
write(BASE/'results/bpe-validation.json',dict(status='PASS',documents=84,positions=positions,serialized_u32_bytes=4*positions,ids_sha256=digest.hexdigest(),reference='Frozen standard tokenizers bpe32k.json',scope='Equality reference only; no new training or closed TEST'))

from common import *
import unicodedata, collections
from transformers import AutoTokenizer
tok=AutoTokenizer.from_pretrained(str(MODEL),local_files_only=True,trust_remote_code=False)
rows=read(BASE/'data/eval.json'); allowed=read(BASE/'controls/evaluation-recovery.json')['normalized_secondary_ids']; changes=[]
counts=collections.Counter()
for r in rows:
 ids=tok.encode(r['text'],add_special_tokens=False);assert ids==r['ids']
 decoded=tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
 counts[r['dataset']]+=1
 if decoded!=r['text']:
  assert r['dataset']=='tquad' and r['id'] in allowed
  assert decoded==unicodedata.normalize('NFC',r['text'])
  assert tok.encode(decoded,add_special_tokens=False)==ids
  changes.append(dict(id=r['id'],dataset=r['dataset'],raw_bytes=len(r['text'].encode()),nfc_bytes=len(decoded.encode()),token_ids_unchanged=True))
assert sorted(r['id']for r in changes)==sorted(allowed)
assert counts==dict(wiki=128,tquad=267)
write(BASE/'results/evaluation-preflight.json',dict(status='PASS',records=len(rows),exact_raw_roundtrip=len(rows)-len(changes),all_frozen_token_ids_match=True,primary_exact_raw_roundtrip=True,normalization_changes=changes,data_sha256=sha(BASE/'data/eval.json'),raw_byte_denominators_preserved=True))
log('Evaluation preflight PASS: 391 exact roundtrip; 4 recorded secondary NFC equivalents; all token IDs unchanged')

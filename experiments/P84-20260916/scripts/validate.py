from common import *
from tokenizers import Tokenizer
import random

def run():
 native=Native();oracle=Tokenizer.from_file(str(ROOT/'results_architecture_p56/bpe32k.json'));cache=prepared();docs=read(P82/'fixtures/corpus.json')
 checks=0;t=time.perf_counter()
 for j,d in enumerate(docs):
  text=d['text'];bb=cache[d['id']]
  actual=native.call('bpe',text=text);assert actual==bb['bpe'],('BPE',d['id'],actual,bb['bpe'])
  assert native.call('bpe_decode',ids=actual)==text
  for arm in ['strong','space']:
   w=wire(bb[arm]);r=native.call('pack',ids=d['expected'],fold=arm=='space')
   assert r['wire']==w.hex(),('wire',d['id'],arm)
   assert native.call('unpack',wire=w.hex())==bb[arm]
   assert native.call('decode',wire=w.hex())==text
   checks+=1
  if j%400==0:print('CORPUS',j,flush=True)
 rng=random.Random(8401)
 fixtures=['',"we're I'M wouldn't he'll she'd I've",'ev  ev\t ev\r\n ev\u00a0ev\u2003ev', 'evlerimizden İstanbul 👩\u200d💻', 'a'*300, ' '*300, '1'*300]
 alphabet=list(' abcdefüğışİÇöÖ0123456789.,!\r\n\t\u00a0\u2003\u200b\u0301\ufeff')+['\U0001f600','\U00010400','\U0001d7ce','\U00020000']
 for _ in range(1200):fixtures.append(''.join(rng.choice(alphabet) for _ in range(rng.randrange(0,180))))
 for _ in range(800):
  chars=[]
  for _ in range(rng.randrange(1,70)):
   v=rng.randrange(0x110000)
   if not 0xd800<=v<0xe000:chars.append(chr(v))
  fixtures.append(''.join(chars))
 # The exported Unicode ranges came from the same regex implementation. Test
 # both ends plus adjacent codepoints for every interval, mixed with ASCII.
 import struct
 b=(BASE/'data/bpe.bin').read_bytes();at=8
 def num():
  nonlocal at
  v=struct.unpack_from('<I',b,at)[0];at+=4;return v
 for _ in range(num()):
  size=num();at+=size
 at+=256*4;size=num();at+=size*16
 for prop in range(3):
  for _ in range(num()):
   lo,hi=num(),num()
   for v in [lo-1,lo,hi-1,hi]:
    if 0<=v<0x110000 and not 0xd800<=v<0xe000:fixtures.append(' a'+chr(v)+'1 '+chr(v)+'!\n')
 for j,text in enumerate(fixtures):
  expected=oracle.encode(text).ids;actual=native.call('bpe',text=text)
  assert actual==expected,('oracle',j,repr(text),actual,expected,native.call('pretokenize',text=text))
  assert native.call('bpe_decode',ids=actual)==text
 bad=[b'',b'P84HYB1\0',b'P84HYB1\0\x01\x09',b'P84HYB1\0\x00\x00',b'P84HYB1\0\x80\x00',b'P84HYB1\0'+b'\xff'*12]
 sample=wire(cache[docs[0]['id']]['space']);bad.extend(sample[:i] for i in range(len(sample)))
 kinds=(P83/'data/kinds.bin').read_bytes();root=kinds.index(1);affix=kinds.index(2)
 bad.extend([bytes(b'P84HYB1\0\x01\x00'+varint(26930)),bytes(b'P84HYB1\0\x01\x01'+varint(affix)+b'\x00'),bytes(b'P84HYB1\0\x01\x01'+varint(root)+b'\x02'),wire([[2,[root]]])])
 for w in bad:
  try:native.call('unpack',wire=w.hex())
  except ValueError:pass
  else:raise AssertionError(('accepted bad',w.hex()))
 smoke=read(P82/'fixtures/smoke.json')
 for row in smoke:
  r=native.call('analyze',text=row['text'],fold=True);assert r['p82']==row['result'],('analysis',row['text'])
  assert native.call('decode',wire=r['wire'])==row['text']
 rows=read(P80/'data/task-eval.json')[:14]
 for row in rows:
  r=native.call('encode',text=row['text'],fold=True);assert r['wire']==wire(cache[row['id']]['space']).hex(),('fresh',row['id'])
 native.close()
 write(BASE/'results/native-validation.json',dict(status='PASS',corpus_documents=len(docs),representations_checked=checks,bpe_edge_random_unicode_cases=len(fixtures),invalid_packets_rejected=len(bad),fresh_full_analysis=len(smoke),fresh_encodes=len(rows),seconds=time.perf_counter()-t,raw_utf8_exact=True,selected_morphological_ids_exact=True,original_fallback_ids_preserved=False,executable_sha256=sha(BASE/'bin/hybrid.exe')))
 print('VALIDATION PASS',len(fixtures),len(bad),flush=True)
if __name__=='__main__':run()
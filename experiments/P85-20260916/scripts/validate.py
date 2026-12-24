from common import *
import random,collections

def run():
 native=Native();cache=prepared();docs=read(P82/'fixtures/corpus.json');train={r['id'] for r in read(P80/'data/task-train.json')};ev={r['id'] for r in read(P80/'data/task-eval.json')};kinds=(P83/'data/kinds.bin').read_bytes();groups={g:collections.Counter() for g in ['panel','train','evaluation']};start=time.perf_counter()
 for j,d in enumerate(docs):
  old=cache[d['id']]['space'];new=fuse(old);w=wire(new)
  assert unfuse(new)==old and unwire(w)==new
  expected_morph=[i for i in d['expected'] if kinds[i] in [1,2]];assert morph_ids(unfuse(new))==expected_morph
  r=native.call('pack',ids=d['expected']);assert r['wire']==w.hex() and r['positions']==len(new)
  assert native.call('unpack',wire=w.hex())==new
  assert native.call('unfuse',wire=w.hex())==base_wire(old).hex()
  assert native.call('decode',wire=w.hex())==d['text']
  assert native.call('bpe',text=d['text'])==cache[d['id']]['bpe']
  g=groups['train' if d['id'] in train else 'evaluation' if d['id'] in ev else 'panel'];bpe=cache[d['id']]['bpe']
  g.update(documents=1,p85_positions=len(new),p84_positions=len(old),bpe_positions=len(bpe),p85_wire_bytes=len(w),p84_wire_bytes=len(base_wire(old)),bpe_u32_bytes=4*len(bpe),bpe_varint_bytes=sum(len(varint(i)) for i in bpe),fewer_than_bpe=int(len(new)<len(bpe)),equal_bpe=int(len(new)==len(bpe)),more_than_bpe=int(len(new)>len(bpe)))
  for b in new:
   g[['bpe_units','roots_without_attached_suffix','orphan_suffix_packets','fused_root_suffix'][b[0]]]+=1
   if b[0] in [2,3]:g['local_suffix_atoms']+=len(b[1] if b[0]==2 else b[3])
   if b[0] in [1,3]:g['prefix_flags']+=b[2]
  if j%500==0:print('CORPUS',j,flush=True)
 rng=random.Random(8501);roots=[i for i,k in enumerate(kinds) if k==1];affixes=[i for i,k in enumerate(kinds) if k==2]
 for n in range(1,151):
  old=[[1,rng.choice(roots),rng.randrange(2)],[2,[rng.choice(affixes) for _ in range(n)]],[0,13],[1,rng.choice(roots),0]];new=fuse(old);w=wire(new)
  assert native.call('unpack',wire=w.hex())==new
  assert native.call('unfuse',wire=w.hex())==base_wire(old).hex()
 example=wire(fuse(cache[docs[0]['id']]['space']));bad=[example[:i] for i in range(len(example))]
 bad.extend([b'',b'P85WRD1\0',b'P85WRD1\0\x01\x09',b'P85WRD1\0\x00\x00',b'P85WRD1\0\x80\x00',b'P85WRD1\0'+b'\xff'*12,wire([[3,affixes[0],0,[affixes[1]]]]),wire([[3,roots[0],2,[affixes[1]]]]),wire([[3,roots[0],0,[roots[1]]]]),wire([[3,roots[0],0,[]]]),wire([[1,roots[0],0],[2,[affixes[0]]]]),wire([[0,26930]]),wire([[3,2**40,0,[affixes[0]]]])])
 for w in bad:
  try:native.call('unpack',wire=w.hex())
  except ValueError:pass
  else:raise AssertionError(('accepted bad',w.hex()))
 smoke=read(P82/'fixtures/smoke.json')
 for row in smoke:
  r=native.call('analyze',text=row['text']);assert r['p82']==row['result'];assert native.call('decode',wire=r['wire'])==row['text']
 for row in read(P80/'data/task-eval.json')[:14]:
  r=native.call('encode',text=row['text']);assert r['wire']==wire(fuse(cache[row['id']]['space'])).hex()
 examples=[]
 for text in ['evlerimizden',' evlerimizden','evlerimizden geldik.','  evlerimizden\t']:
  r=native.call('analyze',text=text);bb=native.call('unpack',wire=r['wire']);assert native.call('decode',wire=r['wire'])==text
  examples.append(dict(text=text,blocks=bb,result=r))
 native.close()
 write(BASE/'results/examples.json',examples)
 write(BASE/'results/representation.json',dict(status='PASS',groups=groups,raw_utf8_exact=True,p84_entire_block_sequence_exact=True,p82_selected_morph_ids_exact=True,old_p82_fallback_ids_preserved=False))
 write(BASE/'results/native-validation.json',dict(status='PASS',documents=len(docs),random_template_chains=150,longest_tested_suffix_chain=150,bad_packets_rejected=len(bad),fresh_full_analysis=len(smoke),fresh_encodes=14,bpe_full_corpus_oracle=True,seconds=time.perf_counter()-start,executable_sha256=sha(BASE/'bin/word.exe')))
 print('VALIDATION PASS',json.dumps(groups),len(bad),flush=True)
if __name__=='__main__':run()
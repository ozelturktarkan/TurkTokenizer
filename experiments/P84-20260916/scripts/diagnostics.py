from common import *
import collections,struct,statistics,shutil,platform

def run():
 cache=prepared();docs=read(P82/'fixtures/corpus.json');train={d['id'] for d in read(P80/'data/task-train.json')};evaluation={d['id'] for d in read(P80/'data/task-eval.json')};kinds=(P83/'data/kinds.bin').read_bytes();groups={}
 for group,rows in [('panel',[d for d in docs if d['id'] not in train|evaluation]),('train',[d for d in docs if d['id'] in train]),('evaluation',[d for d in docs if d['id'] in evaluation])]:
  stats={}
  for arm in ['strong','space']:
   counts=collections.Counter();wins=ties=losses=0;lengths=[];encoded=uleb=0
   for d in rows:
    bb=cache[d['id']][arm];baseline=cache[d['id']]['bpe'];lengths.append(len(bb));encoded+=len(wire(bb));uleb+=sum(len(varint(i)) for i in baseline)
    wins+=len(bb)<len(baseline);ties+=len(bb)==len(baseline);losses+=len(bb)>len(baseline)
    for b in bb:
     counts[['bpe','root','suffix_packet'][b[0]]]+=1
     if b[0]==2:counts['local_suffix_atoms']+=len(b[1])
     if b[0]==1:counts['prefix_flags']+=b[2]
   stats[arm]=dict(positions=sum(lengths),maximum_positions=max(lengths),position_types=dict(counts),documents_fewer_than_bpe=wins,equal=ties,more_than_bpe=losses,binary_wire_bytes=encoded,bpe_u32_bytes=4*sum(len(cache[d['id']]['bpe']) for d in rows),bpe_uleb128_id_payload_bytes=uleb)
  groups[group]=stats
 # Inspect real selected output, not an invented or forced morphological parse.
 native=Native();examples=[]
 for text in ['evlerimizden',' evlerimizden','evlerimizden geldik.','  evlerimizden\t']:
  r=native.call('analyze',text=text,fold=True);bb=native.call('unpack',wire=r['wire']);assert native.call('decode',wire=r['wire'])==text
  examples.append(dict(text=text,wire=r['wire'],positions=r['positions'],blocks=bb,p82=r['p82']))
 native.close()
 write(BASE/'results/position-diagnostics.json',dict(groups=groups,note='Positions include all text. Serialized bytes retain physical suffix IDs, type tags and prefix flag; fewer positions do not mean fewer stored bytes. ULEB comparison is BPE ID payload only; not a full self-describing stream.'))
 write(BASE/'results/examples.json',examples)
 print(json.dumps(dict(groups=groups,free_v_mib=shutil.disk_usage(BASE).free/2**20),indent=2),flush=True)
if __name__=='__main__':run()
from common import *
n=Native('oracle.exe');rows=read(P82/'fixtures/corpus.json');digest=hashlib.sha256();prepared_cache=prepared()
try:
 assert n.call('filter_plan_info')[1]==0
 for i,row in enumerate(rows):
  out=n.call('encode',text=row['text'])
  assert out['wire']==wire(fuse(prepared_cache[row['id']]['space'])).hex(),row['id']
  digest.update(bytes.fromhex(out['wire']))
  if (i+1)%100==0:print('MASK ORACLE',i+1,flush=True)
 actual=n.call('filter_oracle_info');assert actual[0]>0
 actual_keys=n.call('transition_keys_info');assert actual_keys[0]==actual_keys[1]+actual_keys[2] and actual_keys[5]==actual_keys[0]+actual_keys[3] and actual_keys[1]>0 and actual_keys[4]>0
 actual_allowed=n.call('allowed_info');assert actual_allowed[0]==actual[0] and actual_allowed[1]==actual_allowed[8] and actual_allowed[2]>=actual_allowed[1]
 checks=[]
 for row in read(P82/'fixtures/edges.json')['raws']:
  text=row['text']
  checks.append(n.call('filter_mask_check',text=text))
  for limits in [[20000,256,20],[0,256,20],[10,2,2],[20000,256,0]]:n.call('raw_analysis',text=text,limits=limits)
 for text in ['', 'a\0yor', 'I\u0307', 'e\u0301', '𐐀', '🙂', "ev''de", "Ankara’da", 'GELİYOR', 'İĞDIR', 'xıyory', 'lüyor']:
  checks.append(n.call('filter_mask_check',text=text))
 final=n.call('filter_oracle_info');info=n.call('filter_plan_info');allowed=n.call('allowed_info');final_keys=n.call('transition_keys_info')
 assert final_keys[5]==final_keys[0]+final_keys[3]
 assert allowed[1]==allowed[8] and allowed[0]>=actual_allowed[0]
 assert final[1]==final[0]*info[2]
 write(BASE/'results/mask-oracle.json',dict(status='PASS',documents=len(rows),actual_encode_mask_calls=actual[0],actual_encode_row_equalities=actual[1],all_calls=final[0],all_row_equalities=final[1],direct_raw_checks=len(checks),plan_info=info,actual_encode_allowed_info=actual_allowed,final_allowed_info=allowed,allowed_list_oracle_passed=True,transition_key_oracle_passed=True,actual_encode_key_info=actual_keys,final_key_info=final_keys,wire_stream_sha256=digest.hexdigest(),scope='Assertions compare unchanged possible() independently for every row on every real mask invocation; direct raw tests normalize in Rust, including inadmissible strings. Not timing data.'))
finally:n.close()

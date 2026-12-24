from panel_common import *
n=Native('profile.exe');records=[]
try:
 n.call('init')
 for label in ['first84','repeat84']:
  before=n.call('lookup_profile');r=pass84(n,'profile',label);after=n.call('lookup_profile')
  delta=[b-a for a,b in zip(before[:5],after[:5])]
  assert delta[0]==delta[3]+delta[4] and delta[2]>=delta[3]
  records.append(dict(label=label,calls=delta[0],slot_probes=delta[1],full_key_checks=delta[2],hits=delta[3],misses=delta[4],cumulative_max_probes=after[5],output_sha256=r['output_sha256']))
finally:n.close()
write(BASE/'results/lookup-profile.json',dict(status='PASS',records=records,scope='Separate instrumented binary; no timing/memory conclusions from this process. Counts reset by differences; max depth cumulative.'))

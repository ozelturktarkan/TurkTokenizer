from common import *
def raw_check(s):
 import collections
 with gzip.open(s['raw_path'],'rt',encoding='utf8') as f:r=json.load(f)
 assert r['label']==s['label'] and r['page_size']==s['page_size']
 total=private=model=unknown=0;pages=r['page_size']
 by_type=collections.defaultdict(collections.Counter);views=collections.defaultdict(collections.Counter);files=collections.defaultdict(collections.Counter)
 for region in r['regions']:
  flags=region['page_flags'];assert len(flags)*pages==region['bytes']
  resident=sum(bool(x&1) for x in flags)*pages
  p=sum(bool(x&1) and not bool(x&(1<<15)) for x in flags)*pages
  c=collections.Counter(committed_virtual_bytes=region['bytes'])
  for k,v in [('resident_bytes',resident),('private_resident_bytes',p),('shareable_resident_bytes',resident-p),('nonresident_or_invalid_bytes',region['bytes']-resident)]:
   if v:c[k]=v
  assert dict(c)==region['counts']
  kind=region['type'];by_type[kind].update(c);views[(kind,hex(region['allocation_base']))].update(c)
  path=region['file']['path'] if region['file'] else None
  if path:files[path].update(c)
  if kind=='mapped_region':
   if path and path.lower().startswith(str(DATA).lower()+'\\'):model+=resident
   if not path:unknown+=resident
  total+=resident;private+=p
 assert total==s['resident_virtual_bytes'] and private==s['private_resident_bytes']
 assert {k:dict(v) for k,v in by_type.items()}==s['by_type']
 assert {k:dict(v) for k,v in views.items()}=={(v['type'],v['allocation_base']):v['counts'] for v in s['views']}
 assert {k:dict(v) for k,v in files.items()}=={f['path']:f['counts'] for f in s['files']}
 assert model==s['mapped_model_resident_virtual_bytes'] and unknown==s['unresolved_mapped_resident_bytes']
 return True

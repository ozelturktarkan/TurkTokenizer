from observer import *
p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(BASE/'scripts/fixture.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
try:
 line=p.stdout.readline()
 if not line:raise RuntimeError(p.stderr.read())
 fixture=json.loads(line);assert fixture['pid']==p.pid or fixture['parent_pid']==p.pid,fixture
 snap=snapshot(fixture['pid'],'fixture',BASE/'raw/fixture-pages.json.gz')
 views={int(v['allocation_base'],16):v for v in snap['views']}
 a=views[fixture['private']];assert a['type']=='private_region' and a['counts']['private_resident_bytes']>=0.9*1048576,a
 for k in ['first_view','second_view']:
  v=views[fixture[k]];assert v['type']=='mapped_region' and v['counts']['shareable_resident_bytes']>=0.9*1048576,v
  assert v['file']['path'].lower()==str(BASE/'tmp/fixture-shared.bin').lower()
 assert fixture['first_view']!=fixture['second_view']
 u=views[fixture['untouched']];assert u['type']=='mapped_region' and u['counts'].get('resident_bytes',0)<=65536,u
 assert snap['quality']['reliable'],snap['quality']
 assert snap['before']['pagefile_usage']==snap['before']['private_commit']
 write(BASE/'results/observer-selftest.json',dict(status='PASS',fixture=fixture,snapshot=snap,windows=platform.platform(),scope='Known touched private and file view ranges versus untouched mapping. Resident VIRTUAL ranges, no unique physical RAM assertion.'))
 print('OBSERVER SELFTEST PASS',snap['quality'],flush=True)
finally:
 if p.poll() is None:p.stdin.write(b'\n');p.stdin.flush()
 p.wait(timeout=30)
 assert p.returncode==0,p.stderr.read()

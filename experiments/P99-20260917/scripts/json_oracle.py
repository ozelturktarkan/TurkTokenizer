from common import *
path=BASE/'fixtures/json-cases.jsonl';manifest=read(BASE/'fixtures/json-cases-manifest.json')
assert sha(path)==manifest['sha256']
r=subprocess.run([str(BASE/'bin/json-oracle.exe')],input=path.read_bytes(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,(r.returncode,r.stderr.decode('utf8',errors='replace'))
result=json.loads(r.stdout);assert result['status']=='PASS' and result['cases']==manifest['cases'] and result['byte_comparisons']==result['roundtrips']==2*manifest['cases']
result.update(cases_sha256=sha(path),old_source_sha256=sha(P98/'src/engine/json.rs'),new_source_sha256=sha(BASE/'src/engine/json.rs'),path_exercised='compact and spaced JSON byte equality with frozen P98 and parse roundtrip; actual capacity totals diagnostic')
write(BASE/'results/json-oracle.json',result);print(result,flush=True)

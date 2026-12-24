from common import *
path=BASE/'fixtures/json-cases.jsonl';manifest=read(BASE/'fixtures/json-cases-manifest.json');badpath=BASE/'fixtures/json-invalid.jsonl';badmanifest=read(BASE/'fixtures/json-invalid-manifest.json')
assert sha(path)==manifest['sha256'] and sha(badpath)==badmanifest['sha256']
def check(path,args):
 r=subprocess.run([str(BASE/'bin/json-oracle.exe'),*args],input=path.read_bytes(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
 assert r.returncode==0,(r.returncode,r.stderr.decode('utf8',errors='replace'))
 return json.loads(r.stdout)
result=check(path,[]);errors=check(badpath,['--invalid'])
assert result['status']==errors['status']=='PASS' and result['cases']==manifest['cases']==7062 and result['byte_comparisons']==result['roundtrips']==14124 and errors['error_cases']==badmanifest['cases']
result.update(parse_error_cases=errors['error_cases'],cases_sha256=sha(path),invalid_cases_sha256=sha(badpath),old_source_sha256=sha(P100/'src/engine/json.rs'),new_source_sha256=sha(BASE/'src/engine/json.rs'),path_exercised='P100 vs P102 parse values, compact/spaced bytes, roundtrips and invalid-input Err text. Serializer itself unchanged; capacity totals here measure dump output, not parsed strings.')
write(BASE/'results/json-oracle.json',result);print(result,flush=True)

from common import *
path=P87/'results/feature-cases.jsonl'
r=subprocess.run([str(BASE/'bin/feature-oracle.exe')],input=path.read_bytes(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
assert r.returncode==0,(r.returncode,r.stderr.decode('utf8',errors='replace'))
result=json.loads(r.stdout);assert result['cases']==5037 and result['error_cases']==7 and result['exact_crc_features']==466439
result.update(cases_sha256=sha(path),old_source_sha256=sha(P92/'src/engine/features.rs'),new_source_sha256=sha(BASE/'src/engine/features.rs'),path_exercised='group -> prepare_group_at -> extract_prepared vs P92 extract')
write(BASE/'results/feature-oracle.json',result);print(result,flush=True)

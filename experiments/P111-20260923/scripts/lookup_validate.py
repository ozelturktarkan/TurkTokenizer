from common import *
r=subprocess.run([str(BASE/'bin/lookup-tool.exe'),'validate',str(DATA/'codec/lookup.bin'),str(BASE/'data/lookup-index.bin'),str(BASE/'tmp')],capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW)
if r.returncode:raise RuntimeError((r.returncode,r.stdout,r.stderr))
j=json.loads(r.stdout)
def fp(key):
 mask=2**64-1;h=14695981039346656037
 for b in key.encode('utf8'):h=((h^b)*1099511628211)&mask
 h^=h>>30;h=(h*0xbf58476d1ce4e5b9)&mask;h^=h>>27;h=(h*0x94d049bb133111eb)&mask;h^=h>>31
 return (h^(h>>32))&0xffffffff
assert j['hash_vectors']==[fp(k) for k in ['','a\0b','evlerimizden','İ']]
assert j['all_keys']==342815 and j['negative_fingerprint_collisions']>=8 and j['synthetic_checks']==36
# Production entry must reject any index other than the compiled frozen hash.
env=dict(os.environ,TURKTOKENIZER_LOOKUP_INDEX=str(BASE/'tmp/index-fixture-0.bin'))
p=subprocess.Popen([str(BASE/'bin/fast.exe'),str(DATA),str(P83/'data/kinds.bin'),str(P84/'data/bpe.bin'),'4194304'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,creationflags=subprocess.CREATE_NO_WINDOW)
out,err=p.communicate(b'{"op":"init"}\n',timeout=30);assert p.returncode==0
bad=json.loads(out);assert bad['ok'] is False and bad['error']=='lookup index SHA mismatch',bad
j['production_wrong_index_rejected']=True
write(BASE/'results/lookup-validation.json',j)
# Recompiled reference checked against original P108 on the84 panel, plus current full audits later.
a=Native('baseline.exe');b=Native(str(PREV/'bin/fast.exe'));digest=hashlib.sha256()
try:
 for row in read(P82/'fixtures/corpus.json')[:84]:
  x=a.call('encode',text=row['text']);y=b.call('encode',text=row['text']);assert x['wire']==y['wire']
  digest.update(bytes.fromhex(x['wire']))
finally:a.close();b.close()
assert digest.hexdigest()=='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
write(BASE/'results/reference-validation.json',dict(status='PASS',documents=84,wire_sha256=digest.hexdigest()))
print('LOOKUP PARITY PASS',j,flush=True)

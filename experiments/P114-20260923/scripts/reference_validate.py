from common import *
a=Native('runtime.exe',4194304);b=Native(str(PREV/'bin/baseline.exe'),4194304);digest=hashlib.sha256()
try:
 for row in read(P82/'fixtures/corpus.json')[:84]:
  x=a.call('encode',text=row['text']);y=b.call('encode',text=row['text']);assert x['wire']==y['wire'];digest.update(bytes.fromhex(x['wire']))
finally:a.close();b.close()
assert digest.hexdigest()=='419b4613a3332b159a17cbda2d3ea887bde18c945875d51f34aa3934685a7353'
write(BASE/'results/reference-validation.json',dict(status='PASS',documents=84,wire_sha256=digest.hexdigest()))

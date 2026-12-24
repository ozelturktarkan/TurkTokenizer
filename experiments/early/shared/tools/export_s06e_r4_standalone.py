"""Export only the byte BPE; no Turkish rule engine or extra dependency needed."""
import json, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha


def main():
    dest = ROOT/'dist/S06E-R4BPE-standalone-v0.1.0'
    archive = ROOT/'dist/S06E-R4BPE-standalone-v0.1.0.zip'
    if dest.exists() or archive.exists(): raise RuntimeError('Refusing to overwrite standalone export')
    dest.mkdir(parents=True)
    (dest/'bpe.py').write_bytes((ROOT/'bpe_s06e_r4.py').read_bytes())
    (dest/'bpe.json').write_bytes((ROOT/'models/s06e-r4bpe/bpe.json').read_bytes())
    module = '''"""Standalone R4BPE; IDs match the hybrid package's BPE namespace."""
import hashlib, json
from pathlib import Path
from bpe import ByteBPE

class Tokenizer:
    def __init__(self):
        root = Path(__file__).resolve().parent
        manifest = json.loads((root/'manifest.json').read_text(encoding='utf-8'))
        for name in ['bpe.py','bpe.json']:
            if hashlib.sha256((root/name).read_bytes()).hexdigest() != manifest['files'][name]:
                raise ValueError('STANDALONE_BPE_HASH_MISMATCH')
        self.model = ByteBPE(json.loads((root/'bpe.json').read_text(encoding='utf-8')))
    def encode_bytes(self, raw):
        return [i+8 for i in self.model.encode(raw)]
    def decode_bytes(self, ids):
        ids = list(ids)
        if any(type(i) is not int or not 8 <= i < 8+len(self.model.pieces) for i in ids):
            raise ValueError('NOT_A_STANDALONE_BPE_ID')
        return self.model.decode([i-8 for i in ids])
    def encode(self, text):
        return self.encode_bytes(text.encode('utf-8'))
    def decode(self, ids):
        return self.decode_bytes(ids).decode('utf-8')
'''
    (dest/'standalone.py').write_text(module,encoding='utf-8')
    (dest/'README.md').write_text('''# S06E-R4BPE standalone v0.1.0

Python 3.11+, standard library only. No network, Turkish analyzer, model training
or package installation is required at runtime. Run Python in this folder:

```python
from standalone import Tokenizer
t = Tokenizer()
s = "Türkçe 🙂\\r\\n"
assert t.decode(t.encode(s)) == s
raw = bytes(range(256))
assert t.decode_bytes(t.encode_bytes(raw)) == raw
```

2304 tokens: full 256-byte alphabet plus 2048 learned merges. Global IDs 8..2311
match the hybrid model's BPE range. It cannot decode the hybrid root/affix IDs.
No `<unk>` token and no normalization. Arbitrary binary data uses the byte API;
the text API uses strict UTF-8. This codec represents unknown words but does
not infer their morphological analyses or meanings. IDs belong to this fixed
version; model retraining requires explicit compatibility handling.
''',encoding='utf-8')
    manifest = {'id':'S06E-R4BPE-standalone-v0.1.0','global_id_range_inclusive':[8,2311],
        'files':{n:sha(dest/n) for n in ['bpe.py','bpe.json','standalone.py','README.md']}}
    save_json(dest/'manifest.json',manifest)
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(dest.iterdir()): z.write(p,arcname=dest.name+'/'+p.name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for p in sorted(dest.iterdir()): assert z.read(dest.name+'/'+p.name) == p.read_bytes()
    save_json(ROOT/'results_s06e_r4bpe/standalone-export.json',{'status':'PASS','archive':archive.relative_to(ROOT).as_posix(),
        'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'manifest':manifest})
    print(json.dumps({'archive':str(archive),'bytes':archive.stat().st_size}),flush=True)


if __name__ == '__main__': main()

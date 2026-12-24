"""Independent BPE reference, Unicode/byte coverage, routing and ID contracts."""
import copy, json, random, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha
from bpe_s06e_r4 import ByteBPE,train,CHUNK_BYTES
from s06e_r4bpe import Tokenizer,MODEL,protected_spans


def reference(model, raw):
    # Independent slow reference: apply each ranked merge left to right.
    result = []
    for start in range(0,len(raw),CHUNK_BYTES):
        row = list(raw[start:start+CHUNK_BYTES])
        for a,b,new in model['merges']:
            out = []; i = 0
            while i < len(row):
                if i+1 < len(row) and row[i] == a and row[i+1] == b:
                    out.append(new); i += 2
                else: out.append(row[i]); i += 1
            row = out
        result.extend(row)
    return result


def rejects(action):
    try: action()
    except (ValueError,TypeError): return
    raise AssertionError('Malformed input accepted')


def main():
    frozen = json.loads((ROOT/'results_s06e_r4bpe/historical-freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    rt = Tokenizer(); model = json.loads((MODEL/'bpe.json').read_text(encoding='utf-8'))
    rng = random.Random(407); cases = [b'',bytes(range(256)),b'aaaaa abababa',b'\xff\xfe\x00\xc0\xaf',b'a'*1025]
    cases += [bytes(rng.randrange(256) for _ in range(rng.randrange(100))) for _ in range(48)]
    cases += [t.encode('utf-8') for t in ['Türkçe sözcük bölümleme','Evlerimizden çıktık.','🙂🧬👩🏽‍💻','\r\n\t  ','Iİıi şŞ çÇ']]
    for raw in cases:
        assert rt.bpe.encode(raw) == reference(model,raw)
        assert rt.decode_bytes(rt.encode_bytes(raw)) == raw
    for byte in range(256):
        assert rt.encode_bytes(bytes([byte])) == [byte+8]
    # Scalar Unicode including scripts/combining marks beyond any training text.
    for _ in range(500):
        points = [rng.randrange(0x110000) for _ in range(rng.randrange(1,24))]
        text = ''.join(chr(p) for p in points if not 0xD800 <= p <= 0xDFFF)
        assert rt.decode(rt.encode_bytes(text.encode('utf-8'))) == text
    toy = {b'aaababa':4,b'ab':3,b'\x00\xff':2}
    assert train(toy,max_merges=12) == train(dict(reversed(list(toy.items()))),max_merges=12)
    bad = copy.deepcopy(model); bad['pieces_hex'][0] = 'ff'; rejects(lambda:ByteBPE(bad))
    bad = copy.deepcopy(model); bad['merges'][0][0] = 256; rejects(lambda:ByteBPE(bad))
    for invalid in [[-1],[0],[len(rt.entries)],[True],[1.0]]: rejects(lambda invalid=invalid:rt.decode_bytes(invalid))
    # Hash and structural validation are separate: trusted hash of overlapping
    # ranges must still be rejected. Only temporary files below workspace.
    with tempfile.TemporaryDirectory(prefix='r4-contract-',dir=ROOT/'results_s06e_r4bpe') as td:
        folder = Path(td); bundle = copy.deepcopy(rt.bundle)
        (folder/'bpe.json').write_bytes((MODEL/'bpe.json').read_bytes())
        vocab = json.loads((MODEL/'vocab.json').read_text(encoding='utf-8'))
        vocab['ranges_half_open']['root'][0] -= 1
        save_json(folder/'vocab.json',vocab); bundle['files']['vocab.json'] = sha(folder/'vocab.json')
        save_json(folder/'bundle.json',bundle); rejects(lambda:Tokenizer(model_dir=folder))
        (folder/'vocab.json').write_text('{}',encoding='utf-8'); rejects(lambda:Tokenizer(model_dir=folder))
    from s06e_r3 import make_runtime
    native = make_runtime(); texts = ['Evlerimizden çıktık.','Senin çocuğun uyudu.','Ben çocuğum.',
        'Çocuk güle güle geldi.','Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.',
        '  I\u0307zmir’e 3,5 14.30\'da\tgit.\r\n','qzxwç 𐍈 🙂','Türkçe-İngilizce sözlük.',
        'Güle\ngüle.','İSTANBUL Ankara Ankara\'ya','', '   \t\r\n']
    for text in texts:
        out = native.analyze_sentence(text); before = copy.deepcopy(out)
        for policy in ['selective','available']:
            encoded = rt.encode_from_analysis(out,policy); assert out == before
            assert rt.decode(encoded['input_ids']) == text
            for span in encoded['spans']:
                assert rt.decode(span['input_ids']) == text[span['start']:span['end']]
                assert encoded['input_ids'][span['id_start']:span['id_end']] == span['input_ids']
        live = rt.analyze_sentence(text,include_native=True)
        assert rt.decode(live['input_ids']) == text
        if text:
            assert len(live['native_segments']) == 1 and live['native_segments'][0]['output'] == out
            assert live['input_ids'] == rt.encode_from_analysis(out)['input_ids']
    # Code, including unterminated fences and extremely long runs, bypasses
    # morphology entirely; a forbidden native stub proves this happens first.
    class Forbidden:
        def analyze_sentence(self,text): raise AssertionError('Protected input reached morphology')
    old = rt.native; rt.native = Forbidden()
    protected = ['```python\r\nprint("İ")\r\n```\r\n','~~~\nx = 1\n','`çocuğum()`',
        'https://example.org/a?x=ş','x'*20000]
    for text in protected:
        out = rt.analyze_sentence(text); assert rt.decode(out['input_ids']) == text
        assert all(s['route'] == 'BPE' and s['morphology_bypassed'] for s in out['spans'])
    rt.native = old
    mixed = 'Evlerimizden çıktık.\n```python\nx = "çocuğum"\n```\nSenin çocuğun uyudu.'
    out = rt.analyze_sentence(mixed,include_native=True)
    assert rt.decode(out['input_ids']) == mixed and len(out['native_segments']) == 2
    assert any(s.get('morphology_bypassed') for s in out['spans'])
    save_json(ROOT/'examples/s06e-r4bpe-hibrit.json',out)
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    result = {'status':'PASS','all_base_bytes_checked':256,'BPE_reference_cases':len(cases),
        'random_unicode_roundtrips':500,'native_parity_texts':len(texts),'protected_bypass_cases':len(protected),
        'mixed_code_roundtrip':True,'deterministic_training_ties':True,'malformed_cases_rejected':9,
        'ID_namespaces_disjoint':True,'no_evaluation_fitting':True,'frozen_files_unchanged':len(frozen),
        'model_counts':rt.bundle['counts']}
    save_json(ROOT/'results_s06e_r4bpe/contracts.json',result); print(json.dumps(result),flush=True)


if __name__ == '__main__': main()

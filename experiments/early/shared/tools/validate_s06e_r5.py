"""Lexical preservation, independent score and append-only codec contracts."""
import copy
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from s06e_r3 import Tokenizer as R3
from s06e_r5 import Tokenizer as R5
from s06e_r4bpe import Tokenizer as BPE4
from s06e_r5bpe import Tokenizer as BPE5
from analyzer_s05 import S05Analyzer
from measurement_v2 import candidate_delta
from validate_s06 import verify_objective
from validate_s05_ablation import agreement_diagnostic
from validate_s05six import diagnostic


def preserved(before, after):
    assert before['raw'] == after['raw']
    count = added = 0
    for a, b in zip(before['tokens'], after['tokens'], strict=True):
        assert (a['raw'], a['start'], a['end']) == (b['raw'], b['start'], b['end'])
        aa = {v['analysis_id']: v for v in a['analysis']['analyses']}
        bb = {v['analysis_id']: v for v in b['analysis']['analyses']}
        assert all(bb.get(k) == v for k, v in aa.items()), ('OLD_CANDIDATE_CHANGED', a['raw'])
        assert b['analysis']['search_complete']
        assert len(bb) == len(b['analysis']['analyses'])
        count += len(aa); added += len(bb) - len(aa)
    return count, added


def main():
    dest = ROOT / 'results_s06e_r5'
    if (dest / 'contracts.json').exists(): raise RuntimeError('Refusing to overwrite contracts')
    frozen = json.loads((dest / 'historical-freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    rt = R5(); old = R3(); analyzer = S05Analyzer()
    words = ['hangi', 'hangisi', 'bütün', 'bütünü', 'nerede', 'nereye', 'çocuğum', 'güle']
    words += [root + suffix for root in ['bura', 'ora', 'şura']
              for suffix in ['', 'da', 'dan', 'ya', 'nın', 'sı', 'lar', 'larda']]
    delta = []
    for word in words:
        a = analyzer.analyze(word); b = rt.analyzer.analyze(word)
        changes = candidate_delta(a, b)
        assert all(r['kind'] == 'added' for r in changes)
        assert b['search_complete']
        delta.extend(changes)
    texts = ['Hangi kitabı okudun?', 'Bütün çocuklar geldi.', 'Bir bütün olarak değerlendirdik.',
             'Burada seni bekliyorum.', 'Oradan geldim.', 'Şurada dur.', 'Nereye gidiyorsun?',
             'Ben çocuğum.', 'Benim çocuğum uyudu.', 'Koşa koşa geldi.', 'Bugün hava güzel.']
    outputs = []; objectives = kept = added = 0
    for text in texts:
        before = old.analyze_sentence(text); after = rt.analyze_sentence(text)
        k, a = preserved(before, after); kept += k; added += a
        objectives += verify_objective(rt.context_selector, after)
        if not a:
            # The lexical-source manifest necessarily changes in every word.
            # Compare every other token field, including scores and decisions.
            left, right = copy.deepcopy(before['tokens']), copy.deepcopy(after['tokens'])
            for tokens in [left, right]:
                for token in tokens: token['analysis'].pop('manifest', None)
            assert left == right
            assert before['global_solutions'] == after['global_solutions']
        reversed_out = copy.deepcopy(after)
        for token in reversed_out['tokens']: token['analysis']['analyses'].reverse()
        reversed_out = rt.context_selector.apply(reversed_out)
        assert [t['context_decision']['preferred_analysis'] for t in after['tokens']] == [t['context_decision']['preferred_analysis'] for t in reversed_out['tokens']]
        outputs.append(after)
    initial = rt.analyze_sentence(texts[0]); rt.analyze_sentence(texts[-1])
    assert rt.analyze_sentence(texts[0]) == initial
    prior = BPE4(); codec = BPE5(); codec.native = rt
    n = len(prior.entries)
    assert codec.entries[:n] == prior.entries and codec.surfaces[:n] == prior.surfaces
    assert all(codec.lookup[k] == v for k, v in prior.lookup.items())
    assert codec.ranges['root_extension_r5'] == [n, n + 15]
    for i in range(n, n + 15): assert codec.decode([i]).encode('utf-8') == codec.surfaces[i]
    raw = bytes(range(256))
    assert codec.encode_bytes(raw) == prior.encode_bytes(raw)
    assert codec.decode_bytes(codec.encode_bytes(raw)) == raw
    roundtrips = 0
    for out in outputs:
        snapshot = copy.deepcopy(out)
        for policy in ['selective', 'available']:
            encoded = codec.encode_from_analysis(out, policy)
            assert codec.decode(encoded['input_ids']) == out['raw']; roundtrips += 1
        assert out == snapshot
    for text in ['', '😀\tI\u0307zmir\r\n', 'Hangi kitap?\n```python\nx = "bütün"\n```\nOradan geldim.', '`print(1)` https://example.com']:
        out = codec.analyze_sentence(text)
        assert codec.decode(out['input_ids']) == text; roundtrips += 1
    class Forbidden:
        def analyze_sentence(self, text): raise AssertionError('Protected text reached morphology')
    codec.native = Forbidden()
    assert codec.decode(codec.encode('```python\nx=1\n```')) == '```python\nx=1\n```'
    for wrong in [old.analyze_sentence('Merhaba.'), {'tokenizer_version': 'unknown'}]:
        try: codec.encode_from_analysis(wrong)
        except ValueError: pass
        else: raise AssertionError('Foreign version accepted')
    for ids in [[True], [-1], [len(codec.entries)], [0]]:
        try: codec.decode(ids)
        except ValueError: pass
        else: raise AssertionError('Invalid ID accepted')
    agreement = agreement_diagnostic(rt); segmentation = diagnostic(rt)
    save_json(dest / 'agreement.json', agreement); save_json(dest / 'segmentation.json', segmentation)
    save_json(dest / 'lexical-examples.json', [{'text': o['raw'], 'tokens': [
        {'surface': t['raw'], 'preferred': t['context_decision']['preferred_analysis'],
         'selected': t['context_decision']['selected_analysis']} for t in o['tokens']]} for o in outputs])
    assert all(sha(ROOT / p) == h for p, h in frozen.items())
    result = {'status': 'PASS', 'word_contracts': len(words), 'added_word_candidates': len(delta),
        'sentence_contracts': len(texts), 'old_candidates_preserved': kept, 'new_candidates': added,
        'objective_blocks': objectives, 'candidate_order_invariant': True, 'cache_isolated': True,
        'unchanged_sentences_identical': True, 'historical_ids_unchanged': n, 'new_root_ids': 15,
        'roundtrip_inputs': roundtrips, 'protected_morphology_bypass': True,
        'agreement': agreement['counts'], 'segmentation': {k: v for k, v in segmentation.items() if k != 'rows'},
        'historical_files_unchanged': len(frozen)}
    save_json(dest / 'contracts.json', result); print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()

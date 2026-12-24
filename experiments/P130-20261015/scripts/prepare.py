"""Recover candidate membership from the sealed P129 cache, read-only."""
from common import *
import sqlite3, math, struct, collections, shutil

def prepare():
    if (BASE/'data/manifest.json').exists():
        verify_data(); log('DATA verified, reused'); return
    old = read(P129/'data/manifest.json')
    for n, h in old['files_sha256'].items():
        assert sha(P129/'data'/n) == h, n
    schema = read(P129/'data/schema.json')['features']
    eps = {e['id']: e for e in read(P129/'data/episodes.json')}
    db = sqlite3.connect((P129/'data/native-cache.sqlite').as_uri()+'?mode=ro&immutable=1', uri=True)
    prepared = {}
    maximum = dict(words=0, candidates=0, features=0, edges=0)
    unknown = collections.Counter()
    for ep_id, ep in eps.items():
        ff, ss, keys, union, edges = [], [], [], [], []
        start = 0; spans = []
        for event in ep['events']:
            found = db.execute('SELECT payload FROM cache WHERE text=?', (event['text'],)).fetchone()
            assert found is not None, event['text']
            a = json.loads(found[0]); shift = len(ff)
            assert len(a['words']) == len(a['binding']['tokens'])
            for word, token in zip(a['words'], a['binding']['tokens']):
                assert (word['start'], word['end']) == (token['start'], token['end'])
                candidates, scores, candidate_keys = [], [], []
                for c in token['candidates']:
                    root, rp, events, fp = json.loads(c['key'])
                    names = ['ROOTPOS:'+rp] + ['MORPH:'+m for m, boundary in events] + ['FINALPOS:'+fp]
                    # Existing 23-feature schema; never add test-derived categories.
                    if ep['split'] == 'train':
                        assert all(n in schema for n in names), names
                    unknown.update((ep['split'], n) for n in names if n not in schema)
                    candidates.append([schema.get(n, 0) for n in names])
                    score = float(c['score'])
                    assert math.isfinite(score)
                    assert struct.unpack('<f', struct.pack('<f', score))[0] == score
                    scores.append(score); candidate_keys.append(c['key'])
                    maximum['features'] = max(maximum['features'], len(names))
                ff.append(candidates); ss.append(scores); keys.append(candidate_keys)
                union.append([schema.get(n, 0) for n in word['features']])
                spans.append((start+word['start'], start+word['end']))
                maximum['candidates'] = max(maximum['candidates'], len(candidates))
            edges.extend([[s+shift, d+shift, r] for s, d, r in a['edges']])
            start += len(event['text'])+1
        maximum['words'] = max(maximum['words'], len(ff))
        maximum['edges'] = max(maximum['edges'], len(edges))
        prepared[ep_id] = dict(candidate_features=ff, candidate_scores=ss, candidate_keys=keys,
                               union=union, edges=edges, spans=spans)
    db.close()
    counts = collections.Counter(); groups = {'train': set(), 'eval': set()}
    for part in ('train', 'eval'):
        dst = BASE/'data'/f'{part}.jsonl'
        temp = dst.with_suffix('.jsonl.tmp')
        with (P129/'data'/f'{part}.jsonl').open(encoding='utf8') as src, temp.open('w', encoding='utf8') as out:
            for line in src:
                r = json.loads(line); ep_id = r['id'].rsplit(':', 1)[0]; a = prepared[ep_id]
                assert r['features'] == a['union'] and r['edges'] == a['edges']
                assert set(i for i in r['word_ids'] if i >= 0) == set(range(len(a['union'])))
                assert len(r['ids']) == len(r['word_ids'])
                assert r['prompt'].startswith(eps[ep_id]['context']+'\nSoru: ')
                # Keep every original field byte-for-value, including IDs, alignment and target.
                enhanced = {**r, **{k:a[k] for k in ('candidate_features','candidate_scores','candidate_keys')}}
                assert all(enhanced[k] == v for k, v in r.items())
                for wi, candidates in enumerate(a['candidate_features']):
                    assert set(sum(candidates, [])) == set(r['features'][wi])
                out.write(json.dumps(enhanced, ensure_ascii=False)+'\n')
                counts[r['split']] += 1; groups[part].add(r['group'])
        os.replace(temp, dst)
    assert not (groups['train'] & groups['eval'])
    assert dict(counts) == old['rows']
    shutil.copyfile(P129/'data/schema.json', BASE/'data/schema.json')
    names = ['train.jsonl','eval.jsonl','schema.json']
    save(BASE/'data/manifest.json', dict(status='PASS', at=now(), files_sha256={n:sha(BASE/'data'/n) for n in names},
        p129_manifest_sha256=sha(P129/'data/manifest.json'), p129_files_sha256=old['files_sha256'],
        rows=dict(counts), contexts=old['contexts'], maximum=maximum, label_token_ids=old['label_token_ids'],
        original_fields_preserved=True, native_cache_opened_read_only=True, candidate_scores_exact_f32=True,
        native_candidates_and_keys_unmodified=True, candidate_membership_recovered=True,
        feature_schema_unchanged=True, unknown_feature_policy='P129-compatible ID 0; ignored by feature embedding average',
        unknown_feature_occurrences_by_episode=[dict(split=s,feature=n,count=v) for (s,n),v in sorted(unknown.items())],
        native_rerun=False, closed_test_accessed=False,
        train_eval_episode_overlap=0, evaluation_scope='Reused P129 synthetic development/regression data'))
    log('DATA PASS '+str(dict(counts))+' '+str(maximum))

if __name__ == '__main__':
    prepare()

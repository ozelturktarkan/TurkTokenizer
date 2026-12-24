"""Pure features and conservative score transport; no candidate/label mutation."""
import json
import math


def lower(s):
    return s.replace('I', 'ı').replace('İ', 'i').lower()


def shape(s):
    if not any(c.isalpha() for c in s):
        return 'nonletter'
    return 'upper' if s.isupper() else 'title' if s[:1].isupper() else 'lower'


def features(words, index, root):
    # Neither target surface spelling nor candidate/final POS/affix labels enter.
    # Root spelling and observed context are shared by bare and derived forms.
    r = lower(root)
    result = {'bias': 1.0, 'root:word='+r: 1.0,
              'ctx:shape='+shape(words[index]): 1.0,
              'ctx:first='+str(index == 0): 1.0}
    padded = '^'+r+'$'
    for n in (2, 3, 4):
        for i in range(len(padded)-n+1):
            result['root:ng='+padded[i:i+n]] = 1.0
    for offset in (-2, -1, 1, 2):
        j = index+offset
        value = words[j] if 0 <= j < len(words) else '<EDGE>'
        result[f'ctx:{offset}:word='+lower(value)] = 1.0
        result[f'ctx:{offset}:shape='+shape(value)] = 1.0
    result['ctx:upper_neighborhood='+str(all(shape(w) == 'upper' for w in words[max(0,index-2):index+3] if any(c.isalpha() for c in w)))] = 1.0
    return result


def components(weights, words, index, root):
    f = features(words, index, root)
    return {part: sum(weights.get(k, 0.0)*v for k, v in f.items()
                      if k.startswith(part+':') or (part == 'bias' and k == 'bias'))
            for part in ('bias', 'root', 'ctx')}


def bounded(words, keys, config):
    return bool(words and keys and len(words) <= config['max_context_words']
                and len(keys) <= config['max_candidates']
                and all(len(w.encode('utf8')) <= config['max_word_bytes'] for w in words)
                and all(len(k.encode('utf8')) <= config['max_path_bytes'] for k in keys))


def pair_for_winner(keys, totals):
    if not keys:
        return None
    winner = min(range(len(keys)), key=lambda j: (-totals[j], keys[j]))
    root, pos, events, final = json.loads(keys[winner])
    if pos not in ('NOUN', 'PROPN') or not events:
        return None
    other = 'NOUN' if pos == 'PROPN' else 'PROPN'
    matches = [i for i, k in enumerate(keys) if json.loads(k) == [root, other, events, final]]
    if len(matches) != 1:
        return None
    pair = (winner, matches[0]) if pos == 'PROPN' else (matches[0], winner)
    # Keep the peak fixed; no outsider may become the winner via a score drop.
    if any(totals[j] >= totals[winner] for j in range(len(keys)) if j not in pair):
        return None
    return root, pair[0], pair[1]


def transport(totals, proper, noun, logit, cap):
    delta = cap*math.tanh(logit/2.0)
    if delta == 0:
        return tuple(totals)
    gap = totals[proper]-totals[noun]+delta
    peak = max(totals[proper], totals[noun])
    out = list(totals)
    out[proper] = peak+min(gap, 0.0)
    out[noun] = peak-max(gap, 0.0)
    assert all(math.isfinite(v) for v in out)
    return tuple(out)


def bare_target(row):
    key = row.get('gold_key')
    if not key or key not in row['keys']:
        return None
    root, pos, events, final = json.loads(key)
    if events or pos not in ('NOUN', 'PROPN') or final != pos:
        return None
    other = 'NOUN' if pos == 'PROPN' else 'PROPN'
    if not any(json.loads(k) == [root, other, [], other] for k in row['keys']):
        return None
    return root, int(pos == 'PROPN')


def pure_checks(config):
    assert config['wall_seconds'] <= 900 and config['optimizer_iterations'] <= 64
    assert config['train_per_class'] <= 512 and config['max_gap_delta'] == 1.0
    assert not config['production_promotion'] and not config['sealed_test_allowed']
    key = lambda r, p, e, f: json.dumps([r,p,e,f], ensure_ascii=False, separators=(',', ':'))
    chain = [['WITH','ADJ'], ['CASE_LOC','-']]
    n, p = key('örnek','NOUN',chain,'NOUN'), key('örnek','PROPN',chain,'NOUN')
    k = [n,p,key('örnek','NOUN',list(reversed(chain)),'NOUN')]
    assert pair_for_winner(k, (0,-.1,-2)) == ('örnek',1,0)
    assert pair_for_winner(k, (-1,-1,0)) is None
    assert pair_for_winner(k, (0,-.1,0)) is None
    assert pair_for_winner([n,key('örnek','PROPN',chain,'ADJ')],(1,0)) is None
    assert pair_for_winner([n,key('başka','PROPN',chain,'NOUN')],(1,0)) is None
    assert pair_for_winner([n,key('örnek','PROPN',list(reversed(chain)),'NOUN')],(1,0)) is None
    assert pair_for_winner([key('a','NOUN',[],'NOUN'),key('a','PROPN',[],'PROPN')],(1,0)) is None
    for logit in (-100,-1,0,1,100):
        before = (0,-.1,-2)
        after = transport(before,1,0,logit,1.0)
        assert after[2] == before[2] and max(after) == max(before)
        assert abs((after[1]-after[0])-(before[1]-before[0])) <= 1.000001
        rev = transport(tuple(reversed(before)),1,2,logit,1.0)
        assert tuple(reversed(rev)) == after
    assert transport((1,0),1,0,0,1) == (1,0)
    assert features(('Bir','Selanik','geldi'),1,'selanik') == features(('Bir','Selanikli','geldi'),1,'selanik')

"""P160 internal representation. Never modifies the canonical key or P21 IDs."""
import json
from experiments.p152_context_selector.encoding import byte_ids, path_ids
from experiments.p153_hard_selector.policy import shared_contexts


def fields(key):
    path_ids(key)  # Existing full canonical schema validation.
    return json.loads(key)


def vocabulary(rows):
    events, poses = set(), set()
    for row in rows:
        for key in row['keys']:
            _, pos, chain, final = fields(key)
            poses.update((pos, final))
            for event, target in chain:
                events.add(event)
                poses.add(target)
    return {'events': {s: i+2 for i, s in enumerate(sorted(events))},
            'poses': {s: i+1 for i, s in enumerate(sorted(poses))},
            'event_padding': 0, 'empty_chain': 1, 'pos_padding': 0,
            'authority': 'P160_FIT_CANDIDATES_ONLY_NOT_HELDOUT_OR_CALIB_OR_DEV'}


def encode_path(key, vocab):
    root, pos, chain, final = fields(key)
    # Unknown fields raise: the runtime falls back for the WHOLE example.
    return (byte_ids(root), vocab['poses'][pos],
            [vocab['events'][e] for e, p in chain] or [1],
            [vocab['poses'][p] for e, p in chain] or [0], vocab['poses'][final])


def in_scope(words, keys, config, vocab=None):
    if not (words and 2 <= len(keys) <= config['max_candidates'] and
            len(words) <= config['max_context_words'] and
            all(len(byte_ids(w)) <= config['max_word_bytes'] for w in words)):
        return False
    for key in keys:
        root, _, chain, _ = fields(key)
        if (len(path_ids(key)) > config['max_path_bytes'] or
            len(byte_ids(root)) > config['max_word_bytes'] or len(chain) > config['max_chain_events']):
            return False
        if vocab is not None:
            try:
                encode_path(key, vocab)
            except KeyError:
                return False
    return True


def source_consistent(row, token, canonical_key):
    gold = token.get('gold')
    return bool(row['label_origin'] == 'EXACT_WORD' and token['raw'] == row['raw'] and
                token.get('quality_status') == 'ORIGINAL' and gold and
                gold == token.get('original_gold') == token.get('p12_gold') and
                canonical_key == row['gold_key'] and row['gold_key'] in row['keys'])


def family(row):
    root, pos, chain, final = fields(row['gold_key'])
    alternatives = [fields(k) for k in row['keys'] if k != row['gold_key']]
    if any(r == root and p != pos for r, p, e, f in alternatives):
        return 'root_pos'
    if any(r == root and p == pos and e != chain for r, p, e, f in alternatives):
        return 'affix_chain'
    if any(r != root for r, p, e, f in alternatives):
        return 'root'
    return 'other'


def parameter_count(config, vocab):
    c = config['model']
    e, w, h = c['embedding'], c['word_hidden'], c['context_hidden']
    pe, ee, ph, j = c['pos_embedding'], c['event_embedding'], c['path_hidden'], c['joint_hidden']
    return (257*e + 8*w*(e+w+2) + 8*h*(2*w+h+2) +
            (len(vocab['events'])+2)*ee + (len(vocab['poses'])+1)*pe +
            6*ph*(ee+pe+ph+2) + (2*w+2*pe+2*ph+1)*(2*h) + (6*h+1)*j + j+1)


def pure_checks(config):
    assert config['steps'] == 512 and config['epochs'] == 2 and config['profile_steps'] == 8
    assert config['wall_seconds'] == 1200 and config['train_examples'] == 2048
    assert not config['production_promotion'] and not config['sealed_test_allowed']
    k = lambda e: json.dumps(['gel', 'VERB', e, 'ADJ'], ensure_ascii=False)
    a, b = k([['NEG','-'],['PART_PAST','ADJ']]), k([['PART_PAST','ADJ'],['NEG','-']])
    v = vocabulary([{'keys':[a,b]}])
    assert encode_path(a,v) != encode_path(b,v)
    assert in_scope(['gelmeyen'],[a,b],config,v)
    assert not in_scope(['gelmeyen'],[a,k([['UNSEEN','ADJ']])],config,v)
    assert not in_scope(['gelmeyen'],[a,k([['NEG','-']]*(config['max_chain_events']+1))],config)
    assert not in_scope(['a']*(config['max_context_words']+1),[a,b],config,v)
    assert 200000 <= parameter_count(config,v) <= 500000
    row = {'raw':'gelmeyen','gold_key':a,'keys':[a,b],'label_origin':'EXACT_WORD'}
    t = {'raw':'gelmeyen','gold':'g','original_gold':'g','p12_gold':'g','quality_status':'ORIGINAL'}
    assert source_consistent(row,t,a)
    assert not source_consistent(row,{**t,'p12_gold':'changed'},a)
    assert not source_consistent(row,{**t,'quality_status':'REPAIRED'},a)
    assert not source_consistent(row,t,b)
    assert shared_contexts({'fit':{'x'},'heldout':{'x','y'}}) == {'x'}

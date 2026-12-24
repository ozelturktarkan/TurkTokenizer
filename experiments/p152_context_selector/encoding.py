"""Lossless internal bytes, not a new physical tokenizer or vocabulary."""
import json


def byte_ids(text):
    # 0 is padding; every UTF-8 byte has its own ID. No UNK, hashing or truncation.
    if not isinstance(text, str) or not text:
        raise ValueError('P152_EMPTY_OR_NONSTRING_INPUT')
    return [b + 1 for b in text.encode('utf8')]


def path_ids(key):
    value = json.loads(key)
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError('P152_PATH_SCHEMA')
    root, pos, events, final = value
    if not all(isinstance(v, str) and v for v in (root, pos, final)):
        raise ValueError('P152_PATH_ROOT_POS')
    if not isinstance(events, list) or not all(
        isinstance(e, list) and len(e) == 2 and all(isinstance(x, str) and x for x in e)
        for e in events
    ):
        raise ValueError('P152_ORDERED_EVENTS_REQUIRED')
    # Typed field boundaries and the entire ordered event chain are retained.
    # This byte LSTM learns function names from their spelling; no new tag IDs.
    return byte_ids(json.dumps(value, ensure_ascii=False, separators=(',', ':')))


def validate_row(row):
    keys = row['keys']
    if len(keys) < 2 or len(set(keys)) != len(keys) or row['gold_key'] not in keys:
        raise ValueError('P152_INVALID_CACHED_TARGET')
    for key in keys:
        path_ids(key)
    if row['inner_group'] != 0:
        raise ValueError('P152_NOT_RANKER_FIT')


def pure_checks():
    a = json.dumps(['gel', 'VERB', [['NEG', '-'], ['PART_PAST', 'ADJ']], 'ADJ'])
    b = json.dumps(['gel', 'VERB', [['PART_PAST', 'ADJ'], ['NEG', '-']], 'ADJ'])
    assert path_ids(a) != path_ids(b)
    assert path_ids(a) != path_ids(a.replace('gel', 'bil'))
    assert byte_ids('İ') != byte_ids('i')
    assert bytes(i-1 for i in byte_ids('Özgür’ün')) .decode('utf8') == 'Özgür’ün'
    try:
        path_ids('["gel","VERB",["NEG"],"VERB"]')
    except ValueError:
        pass
    else:
        raise AssertionError('Malformed path accepted')
    validate_row({'keys': [a, b], 'gold_key': a, 'inner_group': 0})


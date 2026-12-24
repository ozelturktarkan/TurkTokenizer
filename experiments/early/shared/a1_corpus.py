"""Pinned UD orthographic units, explicit copula projection and overlap keys."""
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
import bootstrap
from common import lower


def norm(text):
    return ' '.join(re.findall(r'\w+', lower(unicodedata.normalize('NFC', text))))


def shingles(text):
    words = norm(text).split()
    return {tuple(words[i:i+5]) for i in range(len(words)-4)}


class Overlap:
    def __init__(self): self.exact = set(); self.sets = []; self.index = defaultdict(set)

    def add(self, text):
        self.exact.add(norm(text)); ss = shingles(text); i = len(self.sets)
        self.sets.append(ss)
        for s in ss: self.index[s].add(i)

    def contains(self, text):
        if norm(text) in self.exact: return True
        ss = shingles(text)
        if not ss: return False
        candidates = set().union(*(self.index.get(s, set()) for s in ss))
        return any(len(ss & self.sets[i]) / len(ss | self.sets[i]) >= .8 for i in candidates)


def read_ud(path, corpus, split):
    doc = None; result = []
    for block in Path(path).read_text(encoding='utf-8').strip().split('\n\n'):
        meta = {}; integer = {}; ranges = {}
        for line in block.splitlines():
            if line.startswith('# ') and ' = ' in line:
                k, v = line[2:].split(' = ', 1); meta[k] = v
            elif line and not line.startswith('#'):
                v = line.split('\t')
                if v[0].isdigit():
                    integer[int(v[0])] = {'source_id': int(v[0]), 'form': v[1], 'lemma': v[2], 'upos': v[3],
                        'feats': dict(p.split('=', 1) for p in v[5].split('|')) if v[5] != '_' else {},
                        'head': int(v[6]), 'deprel': v[7], 'misc': v[9]}
                elif '-' in v[0]:
                    lo, hi = map(int, v[0].split('-')); ranges[lo] = (hi, v[1])
        if not integer: continue
        if 'newdoc id' in meta: doc = meta['newdoc id']
        sid = meta['sent_id']; text = meta['text']; units = []; cursor = 0; skip = 0
        for i, token in sorted(integer.items()):
            if i <= skip: continue
            hi, form = ranges.get(i, (i, token['form'])); skip = hi
            start = text.find(form, cursor); end = start + len(form) if start >= 0 else -1
            if start >= 0: cursor = end
            parts = [integer[j] for j in range(i, hi+1)]
            gold = dict(token) if hi == i else None
            projection = 'SINGLE_SOURCE_WORD' if gold else 'UNRESOLVED_MULTIWORD_TOKEN'
            if len(parts) == 2:
                a, b = parts
                if (a['upos'] in {'NOUN', 'PROPN', 'PRON', 'ADJ', 'ADV', 'NUM'}
                        and b['upos'] == 'AUX' and b['deprel'] == 'cop' and b['lemma'] in {'i', 'y', 'null'}):
                    f = dict(a['feats']); f.update({k:v for k,v in b['feats'].items()
                        if k in {'Person', 'Number', 'Tense', 'Mood', 'Evident', 'Polarity'}})
                    f['VerbForm'] = 'Fin'
                    if a['upos'] in {'ADJ', 'ADV'} and f.get('Case') == 'Nom': f.pop('Case')
                    gold = {**a, 'form': form, 'feats': f}
                    projection = 'EXPLICIT_SOURCE_NOMINAL_COPULA'
            units.append({'form': form, 'start': start, 'end': end, 'gold': gold,
                'source_words': parts, 'projection': projection, 'punctuation': all(t['upos'] == 'PUNCT' for t in parts)})
        result.append({'id': corpus.lower() + ':' + sid, 'source_sentence_id': sid,
            'document_id': corpus.lower() + ':' + doc if doc else None,
            'source_corpus': corpus, 'official_split': split, 'text': text, 'units': units,
            'tokens': list(integer.values())})
    return result

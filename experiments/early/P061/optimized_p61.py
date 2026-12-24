"""Opt-in P60 execution with equal immutable codec strings shared in memory.

All codec records, lookup entries, order, IDs and surfaces keep their values
and container types. Pools are local to construction and are then discarded.
No process-global interning, table pruning, lazy metadata or new ID scheme.
"""
import copy
import hashlib
import json
from pathlib import Path

import optimized_p60 as parent

VERSION = 'P61-CODEC-STRING-SHARING-1'
P60_SHA256 = '1952aaf1f66e352a8ed7a2a652baa34c359a7efc0e91ba9888d7605bf2276b18'
CacheLimits = parent.CacheLimits


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def share_codec_strings(codec):
    """Replace only equal built-in str values; mutable records remain distinct."""
    pool = {}
    row_references = lookup_references = 0
    for row in codec.entries:
        for field, value in row.items():
            if type(value) is str:
                canonical = pool.setdefault(value, value)
                row_references += canonical is not value
                row[field] = canonical
    # Rebuild in exactly the old insertion order. Every numeric ID is retained.
    lookup = {}
    for (kind, key), index in codec.lookup.items():
        canonical_kind = pool.setdefault(kind, kind)
        canonical_key = pool.setdefault(key, key)
        lookup_references += (canonical_kind is not kind) + (canonical_key is not key)
        lookup[canonical_kind, canonical_key] = index
    if len(lookup) != len(codec.lookup):
        raise ValueError('P61_CODEC_LOOKUP_SIZE_CHANGED')
    codec.lookup = lookup
    return dict(entries=len(codec.entries), lookup_entries=len(lookup),
        unique_string_values=len(pool), rebound_row_references=row_references,
        rebound_lookup_references=lookup_references, pool_retained=False,
        surfaces_changed=False, numeric_ids_changed=False)


class Tokenizer(parent.Tokenizer):
    def __init__(self, *, limits=None):
        if sha(parent.__file__) != P60_SHA256:
            raise ValueError('P61_PARENT_ADAPTER_CHANGED')
        super().__init__(limits=limits)
        try:
            self._sharing = share_codec_strings(self._engine.codec)
            self._p61_configuration = dict(version=VERSION, source_sha256=sha(__file__),
                parent_source_sha256=P60_SHA256, parent_runtime_contract_id=self._p60_contract,
                optimization='Share equal built-in str values in codec rows and lookup keys only.')
            self._p61_contract = hashlib.sha256(json.dumps(self._p61_configuration, sort_keys=True).encode('utf8')).hexdigest()
        except Exception:
            super().close()
            raise

    def info(self):
        with self._lock:
            result = super().info()
            result['parent_runtime_contract_id'] = result['runtime_contract_id']
            result['runtime_contract_id'] = self._p61_contract
            result['storage'] = dict(configuration=dict(self._p61_configuration), statistics=dict(self._sharing))
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if sha(parent.__file__) != P60_SHA256 or sha(__file__) != self._p61_configuration['source_sha256']:
                raise ValueError('P61_RUNTIME_CHANGED')
            return True


def load(*, limits=None):
    return Tokenizer(limits=limits)

"""Experimental, output-equivalent execution adapter for the frozen P21.

No locked source is edited. Load-time integrity checks run before installing
instance-local memoization. Only context-independent provider results are cached;
the original A3 and A2 execute for every occurrence in its actual text context.
In-memory pickle blobs are created here from trusted runtime objects, never read
from files or supplied by callers. Each read reconstructs a private object graph.
"""
from collections import OrderedDict
from dataclasses import asdict, dataclass
import hashlib
import json
import pickle
from pathlib import Path
import sys
import threading
from types import MethodType

VERSION = 'P59-EQUIVALENT-EXECUTION-1'


@dataclass(frozen=True)
class CacheLimits:
    entries: int = 4096
    candidate_bytes: int = 32 * 1024 * 1024
    raw_bytes: int = 16 * 1024 * 1024

    def __post_init__(self):
        for value in asdict(self).values():
            if type(value) is not int or value <= 0:
                raise ValueError('P59_POSITIVE_INTEGER_CACHE_LIMIT_REQUIRED')


class BoundedObjects:
    """LRU with independent reads and bounded, conservatively charged storage.

The byte budget charges each serialized value, key and an entry overhead.
It does not bound transient reconstruction memory or the tokenizer's total RSS.
"""
    def __init__(self, namespace, max_entries, max_bytes):
        if any(type(v) is not int or v <= 0 for v in (max_entries, max_bytes)):
            raise ValueError('P59_POSITIVE_INTEGER_CACHE_LIMIT_REQUIRED')
        self.namespace = namespace
        self.max_entries = max_entries
        self.max_bytes = max_bytes
        self._items = OrderedDict()
        self._charged = self._payload = 0
        self.hits = self.misses = self.stores = self.evictions = self.oversize_skips = 0

    def __len__(self):
        return len(self._items)

    def __contains__(self, raw):
        found = raw in self._items
        if not found:
            self.misses += 1
        return found

    def __getitem__(self, raw):
        blob, charge = self._items[raw]
        self._items.move_to_end(raw)
        self.hits += 1
        return pickle.loads(blob)

    def __setitem__(self, raw, value):
        if type(raw) is not str:
            raise TypeError('P59_RAW_STRING_CACHE_KEY_REQUIRED')
        blob = pickle.dumps(value, protocol=5)
        charge = sys.getsizeof(raw) + sys.getsizeof(blob) + 256
        previous = self._items.pop(raw, None)
        if previous is not None:
            self._charged -= previous[1]
            self._payload -= len(previous[0])
        if charge > self.max_bytes:
            self.oversize_skips += 1
            return
        while self._items and (len(self._items) >= self.max_entries or self._charged + charge > self.max_bytes):
            _, (old_blob, old_charge) = self._items.popitem(last=False)
            self._charged -= old_charge
            self._payload -= len(old_blob)
            self.evictions += 1
        self._items[raw] = (blob, charge)
        self._charged += charge
        self._payload += len(blob)
        self.stores += 1

    def clear(self):
        self._items.clear()
        self._charged = self._payload = 0

    def info(self):
        return dict(namespace=self.namespace, entries=len(self), max_entries=self.max_entries,
                    charged_bytes=self._charged, payload_bytes=self._payload, max_bytes=self.max_bytes,
                    hits=self.hits, misses=self.misses, stores=self.stores,
                    evictions=self.evictions, oversize_skips=self.oversize_skips)


class ProviderAdapter:
    def __init__(self, provider, *, reuse_manifest, cache_candidates, namespace, limits):
        self._provider = provider
        self._original_manifest = provider.manifest
        self._manifest_blob = pickle.dumps(self._original_manifest(), protocol=5)
        self._limits_stamp = (provider.max_nodes, provider.max_candidates, provider.max_steps)
        self._manifest_reads = 0
        self._candidate_cache = None
        self._raw_cache = None
        if reuse_manifest:
            # A bound method on this private instance, never on the frozen class.
            owner = self
            def manifest(instance):
                owner._check_configuration()
                owner._manifest_reads += 1
                return pickle.loads(owner._manifest_blob)
            provider.manifest = MethodType(manifest, provider)
        if cache_candidates:
            # Install before any text is analyzed; never import cached answers.
            if provider._cache:
                raise ValueError('P59_INSTALL_BEFORE_ANALYSIS')
            self._raw_cache = BoundedObjects(namespace + ':raw', limits.entries, limits.raw_bytes)
            provider._cache = self._raw_cache
            self._candidate_cache = BoundedObjects(namespace + ':typed', limits.entries, limits.candidate_bytes)

    def _check_configuration(self):
        current = (self._provider.max_nodes, self._provider.max_candidates, self._provider.max_steps)
        if current != self._limits_stamp:
            raise ValueError('P59_FROZEN_SEARCH_CONFIGURATION_CHANGED')

    def manifest(self):
        return self._provider.manifest()

    def candidates(self, raw):
        self._check_configuration()
        cache = self._candidate_cache
        if cache is None:
            return self._provider.candidates(raw)
        if raw in cache:
            return cache[raw]
        value = self._provider.candidates(raw)
        cache[raw] = value
        # A caller must not mutate either retained candidates or provider tables.
        # Do not count this initial result as a cache hit.
        return pickle.loads(pickle.dumps(value, protocol=5))

    def info(self):
        return dict(manifest_memo_reads=self._manifest_reads,
                    raw=(self._raw_cache.info() if self._raw_cache is not None else
                         dict(entries=len(self._provider._cache), bounded=False)),
                    candidates=self._candidate_cache.info() if self._candidate_cache is not None else None)

    def clear(self):
        self._provider._cache.clear()
        if self._candidate_cache is not None:
            self._candidate_cache.clear()

    def verify_manifest(self):
        self._check_configuration()
        if self._original_manifest() != pickle.loads(self._manifest_blob):
            raise ValueError('P59_PROVIDER_STATE_CHANGED')


class Tokenizer:
    """Private fixed P21 instance with optional execution-only optimizations.

Do not mutate private provider/model fields. Each instance serializes calls,
as does the installed P54 API. `info()` identifies this experimental adapter;
analysis results retain the frozen reference's semantic metadata unchanged.
"""
    def __init__(self, *, reuse_manifest=True, cache_candidates=True, limits=None):
        if type(reuse_manifest) is not bool or type(cache_candidates) is not bool:
            raise TypeError('P59_BOOLEAN_SWITCH_REQUIRED')
        limits = CacheLimits() if limits is None else limits
        if not isinstance(limits, CacheLimits):
            raise TypeError('P59_CACHE_LIMITS_REQUIRED')
        from turktokenizer import load_selected
        from bootstrap import ROOT
        from stable_p21 import digest
        self._lock = threading.RLock()
        self._closed = False
        self._engine = load_selected()
        self._root = ROOT
        configuration = dict(version=VERSION, source_sha256=digest(Path(__file__)),
                             p21_lock_sha256=digest(ROOT / 'releases/p21-stable/lock.json'),
                             reuse_manifest=reuse_manifest, cache_candidates=cache_candidates,
                             limits=asdict(limits))
        self._configuration = configuration
        self._contract_id = hashlib.sha256(json.dumps(configuration, sort_keys=True).encode('utf8')).hexdigest()
        self._provider = ProviderAdapter(self._engine.analyzer,
            reuse_manifest=reuse_manifest, cache_candidates=cache_candidates,
            namespace=self._contract_id, limits=limits)
        self._engine.analyzer = self._provider

    def _check_open(self):
        if self._closed:
            raise RuntimeError('P59_RUNTIME_CLOSED')

    def analyze_sentence(self, text):
        if type(text) is not str:
            raise TypeError('Expected text as str.')
        with self._lock:
            self._check_open()
            return self._engine.analyze_sentence(text)

    def encode(self, text):
        return self.analyze_sentence(text)['input_ids']

    def decode(self, ids):
        with self._lock:
            self._check_open()
            return self._engine.decode(ids)

    @property
    def vocabulary_size(self):
        with self._lock:
            self._check_open()
            return len(self._engine.codec.entries)

    def info(self):
        with self._lock:
            self._check_open()
            return dict(runtime_contract_id=self._contract_id, configuration=dict(self._configuration,
                        limits=dict(self._configuration['limits'])), experimental=True,
                        selected_release_changed=False, cache=self._provider.info())

    def clear_caches(self):
        """Clear provider caches only; does not claim a fresh interpreter state."""
        with self._lock:
            self._check_open()
            self._provider.clear()

    def verify_integrity(self):
        with self._lock:
            self._check_open()
            from stable_p21 import verify_lock, digest
            verify_lock(root=self._root)
            if digest(self._root / 'releases/p21-stable/lock.json') != self._configuration['p21_lock_sha256']:
                raise ValueError('P59_REFERENCE_LOCK_CHANGED')
            self._provider.verify_manifest()
            return True

    def close(self):
        with self._lock:
            self._closed = True
            self._engine = self._provider = None

    def __enter__(self):
        self._check_open()
        return self

    def __exit__(self, *args):
        self.close()


def load(*, reuse_manifest=True, cache_candidates=True, limits=None):
    return Tokenizer(reuse_manifest=reuse_manifest, cache_candidates=cache_candidates, limits=limits)

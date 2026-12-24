"""P68 experiment: instance-owned feature caches over unchanged P21 functions.

The P66 loader validates frozen sources/models first. Function bodies and all
numeric operations are reused. Only Ranker.choose's evidence import is bound
to a private copy; no module, frozen class, model or candidate is modified.
"""
import ast
import copy
from dataclasses import asdict, dataclass
from functools import lru_cache
import hashlib
import inspect
import json
from pathlib import Path
import textwrap
from types import FunctionType, MethodType

import optimized_p66 as parent
from optimized_p64 import digest

VERSION = 'P68-INSTANCE-FEATURE-CACHES-1'
CacheLimits = parent.CacheLimits


@dataclass(frozen=True)
class FeatureCacheLimits:
    identity: int = 8192
    descriptors: int = 8192
    hash_feature: int = 32768

    def __post_init__(self):
        if any(type(v) is not int or v < 0 for v in asdict(self).values()):
            raise ValueError('P68_NONNEGATIVE_INTEGER_CACHE_LIMIT_REQUIRED')


def clone(function, scope):
    if function.__closure__ is not None:
        raise ValueError('P68_UNEXPECTED_CLOSURE')
    result = FunctionType(function.__code__, scope, function.__name__, function.__defaults__)
    result.__kwdefaults__ = function.__kwdefaults__
    return result


def private_choose(original, evidence):
    tree = ast.parse(textwrap.dedent(inspect.getsource(original)))
    original_tree = copy.deepcopy(tree)
    count = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef) or node.name != 'choose':
            continue
        for i, statement in enumerate(node.body):
            if isinstance(statement, ast.ImportFrom) and statement.module == 'context_evidence_p21':
                if statement.level or [(x.name, x.asname) for x in statement.names] != [('evidence', None)]:
                    raise ValueError('P68_UNEXPECTED_EVIDENCE_IMPORT')
                node.body[i] = ast.copy_location(ast.Assign(
                    targets=[ast.Name(id='evidence', ctx=ast.Store())],
                    value=ast.Name(id='_p68_evidence', ctx=ast.Load())), statement)
                count += 1
    if count != 1:
        raise ValueError('P68_EVIDENCE_IMPORT_COUNT')
    scope = dict(original.__globals__, _p68_evidence=evidence)
    ast.fix_missing_locations(tree)
    exec(compile(tree, '<p68-private-evidence-binding>', 'exec'), scope)
    record = dict(original_ast_sha256=hashlib.sha256(ast.dump(original_tree).encode()).hexdigest(),
                  private_ast_sha256=hashlib.sha256(ast.dump(tree).encode()).hexdigest(),
                  changed_imports=count)
    return scope['choose'], record


class Tokenizer(parent.Tokenizer):
    def __init__(self, *, limits=None, feature_limits=None):
        feature_limits = FeatureCacheLimits() if feature_limits is None else feature_limits
        if not isinstance(feature_limits, FeatureCacheLimits):
            raise TypeError('P68_FEATURE_CACHE_LIMITS_REQUIRED')
        self._p68_caches = {}
        super().__init__(limits=limits)
        try:
            import path_ranker_p21 as ranker_module
            import context_evidence_p18 as evidence_module
            import confidence_p21 as gate_module
            locked = json.loads((self._root/'releases/p21-stable/lock.json').read_text(encoding='utf8'))
            sources = {}
            for module in (ranker_module, evidence_module, gate_module):
                path = Path(module.__file__).resolve()
                name = path.relative_to(self._root).as_posix()
                if digest(path) != locked['files_sha256'][name]:
                    raise ValueError('P68_UNVERIFIED_FUNCTION_SOURCE')
                sources[name] = locked['files_sha256'][name]
            ranker, gate = self._engine.ranker, self._engine.gate
            if type(ranker) is not ranker_module.Ranker or type(gate) is not gate_module.Gate:
                raise ValueError('P68_UNEXPECTED_MODEL_CLASS')
            evidence_scope = dict(evidence_module.__dict__)
            ranker_scope = dict(ranker_module.__dict__)
            gate_scope = dict(gate_module.__dict__)
            for module, scope, name in (
                (evidence_module, evidence_scope, 'identity'),
                (ranker_module, ranker_scope, 'descriptors'),
                (ranker_module, ranker_scope, 'hash_feature'),
            ):
                original = getattr(module, name)
                if original.cache_parameters()['typed']:
                    raise ValueError('P68_UNEXPECTED_TYPED_CACHE')
                cached = lru_cache(maxsize=getattr(feature_limits, name))(clone(original.__wrapped__, scope))
                scope[name] = cached
                self._p68_caches[name] = cached
            evidence_scope['evidence'] = clone(evidence_module.evidence, evidence_scope)
            evidence_scope['risk_features'] = clone(evidence_module.risk_features, evidence_scope)
            ranker_scope['feature_groups'] = clone(ranker_module.feature_groups, ranker_scope)
            ranker_scope['features'] = clone(ranker_module.features, ranker_scope)
            score = clone(ranker_module.Ranker.score, ranker_scope)
            choose, transform = private_choose(ranker_module.Ranker.choose, evidence_scope['evidence'])
            gate_scope['evidence_features'] = evidence_scope['risk_features']
            gate_scope['gate_features'] = clone(gate_module.gate_features, gate_scope)
            gate_scope['model_logit'] = clone(gate_module.model_logit, gate_scope)
            gate_score = clone(gate_module.Gate.score, gate_scope)
            self._p68_methods = [(ranker, 'score', score), (ranker, 'choose', choose), (gate, 'score', gate_score)]
            for instance, name, method in self._p68_methods:
                setattr(instance, name, MethodType(method, instance))
            self._p68_scopes = [evidence_scope, ranker_scope, gate_scope, choose.__globals__]
            self._p68_bindings = [(scope, name, scope[name]) for scope in self._p68_scopes for name in
                ('identity', 'descriptors', 'hash_feature', 'feature_groups', 'features',
                 'evidence', 'risk_features', 'evidence_features', 'gate_features', 'model_logit', '_p68_evidence')
                if name in scope]
            self._p68_originals = [(module, name, getattr(module, name)) for module, names in (
                (ranker_module, ('descriptors', 'hash_feature', 'features', 'feature_groups')),
                (evidence_module, ('identity', 'evidence', 'risk_features')),
                (gate_module, ('gate_features', 'model_logit', 'evidence_features')),
                (ranker_module.Ranker, ('score', 'choose')), (gate_module.Gate, ('score',))) for name in names]
            self._p68_configuration = dict(version=VERSION, source_sha256=digest(__file__),
                parent_source_sha256=digest(parent.__file__), parent_runtime_contract_id=self._p66_contract,
                feature_limits=asdict(feature_limits), function_sources_sha256=sources, transformation=transform,
                a1_contract_id=locked['a1_contract_id'],
                a3_model_manifest_sha256=digest(ranker.directory/'manifest.json'),
                a2_model_sha256=digest(gate.path),
                cache_ownership='per tokenizer; clear on explicit clear or close',
                model_or_score_changes=False, grammar_or_id_changes=False)
            self._p68_contract = hashlib.sha256(json.dumps(self._p68_configuration, sort_keys=True).encode()).hexdigest()
        except BaseException:
            self.close()
            raise

    def info(self):
        with self._lock:
            result = super().info()
            result['parent_runtime_contract_id'] = result['runtime_contract_id']
            result['runtime_contract_id'] = self._p68_contract
            result['feature_cache_configuration'] = copy.deepcopy(self._p68_configuration)
            result['feature_cache_state'] = {name: fn.cache_info()._asdict() for name, fn in self._p68_caches.items()}
            return result

    def clear_caches(self):
        with self._lock:
            super().clear_caches()
            for fn in self._p68_caches.values():
                fn.cache_clear()

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if digest(__file__) != self._p68_configuration['source_sha256'] or digest(parent.__file__) != self._p68_configuration['parent_source_sha256']:
                raise ValueError('P68_RUNTIME_SOURCE_CHANGED')
            if any(getattr(instance, name).__func__ is not method for instance, name, method in self._p68_methods):
                raise ValueError('P68_PRIVATE_METHOD_CHANGED')
            if any(scope[name] is not expected for scope, name, expected in self._p68_bindings):
                raise ValueError('P68_PRIVATE_BINDING_CHANGED')
            if any(getattr(owner, name) is not expected for owner, name, expected in self._p68_originals):
                raise ValueError('P68_FROZEN_FUNCTION_CHANGED')
            for name, fn in self._p68_caches.items():
                if fn.cache_parameters() != dict(maxsize=self._p68_configuration['feature_limits'][name], typed=False):
                    raise ValueError('P68_FEATURE_CACHE_CONFIGURATION_CHANGED')
            return True

    def close(self):
        with self._lock:
            for fn in self._p68_caches.values():
                fn.cache_clear()
            super().close()
            self._p68_methods = []
            self._p68_bindings = []
            self._p68_scopes = []
            self._p68_caches = {}


def load(*, limits=None, feature_limits=None):
    return Tokenizer(limits=limits, feature_limits=feature_limits)

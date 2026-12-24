"""Opt-in P21 execution adapter: specialize only frozen transition dispatch.

Requires the sealed P59 adapter and CPython 3.11. No generated file is loaded:
the seven method bodies come from verified P21 source and are compiled in
memory. Conditions, arguments, return values and postprocessors are unchanged.
Private class/model/table mutation and custom provider subclasses are unsupported.
"""
import ast
import copy
import hashlib
import inspect
import json
from pathlib import Path
import platform
import sys
import textwrap
from types import MethodType

import optimized_p59 as parent

VERSION = 'P60-TRANSITION-DISPATCH-1'
P59_SHA256 = 'fc9a6aa0e8aca604f14a404eeeb7be9ff3265c0994db5232bea9060e7d1c6736'
P21_LOCK_SHA256 = '99ebf5ca4de9cadbabf7e19ca9d0c74a8eed6f9e2091ffbeec96e958d808abda'
CHAIN = (
    ('surface_candidates_p21.Analyzer', 2), ('grammar_p21.Analyzer', 1),
    ('grammar_p9.Analyzer', 1), ('analyzer_s05.S05Analyzer', 1),
    ('analyzer_s02.S02Analyzer', 1), ('r2_analyzer.CoverageAnalyzer', 1),
    ('r1_analyzer.R1Analyzer', 1), ('r5.engine.Analyzer', 0),
)
PARENT_NAME = '_p60_verified_parent_transition'
CacheLimits = parent.CacheLimits


def sha(value):
    return hashlib.sha256(value).hexdigest()


class DirectParent(ast.NodeTransformer):
    """Replace one exact call form; all other AST nodes remain untouched."""
    def __init__(self):
        self.calls = 0

    def visit_Call(self, node):
        if (isinstance(node.func, ast.Attribute) and node.func.attr == '_transition'
                and isinstance(node.func.value, ast.Call)
                and isinstance(node.func.value.func, ast.Name)
                and node.func.value.func.id == 'super'
                and not node.func.value.args and not node.func.value.keywords):
            if len(node.args) != 4 or node.keywords:
                raise ValueError('P60_UNSUPPORTED_PARENT_CALL')
            self.calls += 1
            return ast.copy_location(ast.Call(func=ast.Name(id=PARENT_NAME, ctx=ast.Load()),
                args=[ast.Name(id='self', ctx=ast.Load()), *node.args], keywords=[]), node)
        return self.generic_visit(node)


def build_dispatch(provider, root):
    from stable_p21 import digest
    if platform.python_implementation() != 'CPython' or sys.version_info[:2] != (3, 11):
        raise RuntimeError('P60_REQUIRES_CPYTHON_311')
    if '_transition' in vars(provider):
        raise ValueError('P60_PROVIDER_ALREADY_OVERRIDDEN')
    lock_path = root / 'releases/p21-stable/lock.json'
    if digest(lock_path) != P21_LOCK_SHA256:
        raise ValueError('P60_UNSUPPORTED_REFERENCE')
    locked = json.loads(lock_path.read_text(encoding='utf8'))['files_sha256']
    methods = [(cls, cls.__dict__['_transition']) for cls in type(provider).__mro__
               if '_transition' in cls.__dict__]
    if tuple(cls.__module__ + '.' + cls.__name__ for cls, _ in methods) != tuple(x[0] for x in CHAIN):
        raise ValueError('P60_UNSUPPORTED_METHOD_CHAIN')
    compiled = None
    records = []
    for (cls, original), (owner, expected_calls) in reversed(list(zip(methods, CHAIN))):
        source_path = Path(inspect.getsourcefile(original)).resolve()
        relative = source_path.relative_to(root.resolve()).as_posix()
        if relative not in locked or digest(source_path) != locked[relative]:
            raise ValueError('P60_UNVERIFIED_METHOD_SOURCE')
        source = textwrap.dedent(inspect.getsource(original))
        tree = ast.parse(source)
        fn = tree.body[0]
        if (len(tree.body) != 1 or not isinstance(fn, ast.FunctionDef) or fn.decorator_list
                or len(fn.args.args) != 5 or fn.args.args[0].arg != 'self'
                or fn.args.defaults or fn.args.kwonlyargs or fn.args.posonlyargs
                or fn.args.vararg or fn.args.kwarg or original.__code__.co_freevars not in ((), ('__class__',))
                or any(isinstance(n, ast.Name) and n.id == PARENT_NAME for n in ast.walk(tree))):
            raise ValueError('P60_UNSUPPORTED_METHOD_SHAPE')
        before = ast.dump(tree, include_attributes=False)
        transform = DirectParent()
        transformed = transform.visit(copy.deepcopy(tree))
        if transform.calls != expected_calls or any(
                isinstance(n, ast.Name) and n.id == 'super' for n in ast.walk(transformed)):
            raise ValueError('P60_UNEXPECTED_SUPER_DISPATCH')
        # The base implementation is called directly, without any recompilation.
        if expected_calls:
            environment = dict(original.__globals__)
            environment[PARENT_NAME] = compiled
            ast.fix_missing_locations(transformed)
            exec(compile(transformed, '<p60:' + owner + '>', 'exec'), environment)
            compiled = environment['_transition']
        else:
            compiled = original
        records.append(dict(owner=owner, source=relative, source_sha256=locked[relative],
            method_sha256=sha(source.encode('utf8')), ast_sha256=sha(before.encode('utf8')),
            specialized_ast_sha256=sha(ast.dump(transformed, include_attributes=False).encode('utf8')),
            replaced_calls=transform.calls))
    return compiled, list(reversed(records)), methods


class Tokenizer(parent.Tokenizer):
    def __init__(self, *, limits=None):
        if sha(Path(parent.__file__).read_bytes()) != P59_SHA256:
            raise ValueError('P60_PARENT_ADAPTER_CHANGED')
        super().__init__(reuse_manifest=True, cache_candidates=True, limits=limits)
        try:
            provider = self._provider._provider
            self._dispatch, records, self._original_methods = build_dispatch(provider, self._root)
            provider._transition = MethodType(self._dispatch, provider)
            self._p60_configuration = dict(version=VERSION,
                source_sha256=sha(Path(__file__).read_bytes()), parent_source_sha256=P59_SHA256,
                parent_runtime_contract_id=self._contract_id, methods=records,
                transformation='super()._transition(args) -> fixed_parent(self, args)',
                python=platform.python_version())
            self._p60_contract = sha(json.dumps(self._p60_configuration, sort_keys=True).encode('utf8'))
        except Exception:
            super().close()
            raise

    def info(self):
        with self._lock:
            information = super().info()
            information['parent_runtime_contract_id'] = information['runtime_contract_id']
            information['runtime_contract_id'] = self._p60_contract
            information['dispatch'] = copy.deepcopy(self._p60_configuration)
            return information

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if (self._provider._provider._transition.__func__ is not self._dispatch
                    or any(cls.__dict__['_transition'] is not method for cls, method in self._original_methods)
                    or sha(Path(parent.__file__).read_bytes()) != P59_SHA256
                    or sha(Path(__file__).read_bytes()) != self._p60_configuration['source_sha256']):
                raise ValueError('P60_RUNTIME_CHANGED')
            return True


def load(*, limits=None):
    return Tokenizer(limits=limits)

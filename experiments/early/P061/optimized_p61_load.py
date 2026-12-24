"""P61 second hypothesis: share codec strings while verified JSON is read.

Constructor copies have private globals. Frozen classes/modules are untouched.
Original selected-release checks and all constructor validations still run.
Equal strings are shared before long-lived duplicate allocations accumulate.
"""
import ast
import copy
import hashlib
import inspect
import json
from pathlib import Path
import textwrap
from types import FunctionType

import optimized_p60 as parent
import optimized_p59 as cache_parent

VERSION = 'P61-EARLY-CODEC-STRING-SHARING-1'
P60_SHA256 = '1952aaf1f66e352a8ed7a2a652baa34c359a7efc0e91ba9888d7605bf2276b18'
CacheLimits = parent.CacheLimits
CODEC_CHAIN = ('codec_p21.Tokenizer','codec_p11.Tokenizer','codec_p10.Tokenizer',
               'codec_p9.Tokenizer','s06e_r4bpe.Tokenizer')


def file_sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Rewrite(ast.NodeTransformer):
    def __init__(self, imports, parent_init):
        self.imports = imports
        self.parent_init = parent_init
        self.replaced = []

    def visit_ImportFrom(self, node):
        remaining, assignments = [], []
        for alias in node.names:
            key = (node.module, alias.name)
            if key in self.imports:
                assignments.append(ast.Assign(targets=[ast.Name(id=alias.asname or alias.name,ctx=ast.Store())],
                    value=ast.Name(id=self.imports[key],ctx=ast.Load())))
                self.replaced.append('.'.join(key))
            else:
                remaining.append(alias)
        if not assignments:
            return node
        return ([ast.ImportFrom(module=node.module,names=remaining,level=node.level)] if remaining else []) + assignments

    def visit_Call(self, node):
        if (self.parent_init and isinstance(node.func,ast.Attribute) and node.func.attr=='__init__'
                and isinstance(node.func.value,ast.Call) and isinstance(node.func.value.func,ast.Name)
                and node.func.value.func.id=='super' and not node.func.value.args and not node.func.value.keywords):
            self.replaced.append('super.__init__')
            return ast.Call(func=ast.Name(id='_p61_parent_init',ctx=ast.Load()),
                args=[ast.Name(id='self',ctx=ast.Load()),*node.args],keywords=node.keywords)
        return self.generic_visit(node)


def specialize(fn, environment, expected, *, imports=None, parent_init=False):
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    rewrite = Rewrite(imports or {}, parent_init)
    tree = rewrite.visit(tree)
    if sorted(rewrite.replaced) != sorted(expected):
        raise ValueError('P61_UNSUPPORTED_CONSTRUCTOR_SHAPE')
    ast.fix_missing_locations(tree)
    scope = dict(fn.__globals__); scope.update(environment)
    exec(compile(tree,'<p61-load:'+fn.__module__+'.'+fn.__qualname__+'>','exec'),scope)
    return scope[fn.__name__]


def build_initializer():
    from bootstrap import ROOT
    from stable_p21 import verify_lock
    lock = verify_lock()
    if file_sha(ROOT/'releases/p21-stable/lock.json') != parent.P21_LOCK_SHA256:
        raise ValueError('P61_UNSUPPORTED_REFERENCE')
    # Imports occur only after the complete original release has been verified.
    import codec_p21, s06e_p21, stable_p21, turktokenizer
    codec_type = codec_p21.Tokenizer
    methods = [(cls,cls.__dict__['__init__']) for cls in codec_type.__mro__
               if cls is not object and '__init__' in cls.__dict__]
    if tuple(cls.__module__+'.'+cls.__name__ for cls,_ in methods) != CODEC_CHAIN:
        raise ValueError('P61_UNSUPPORTED_CODEC_CHAIN')
    record = []
    for fn in [*(fn for _,fn in methods),s06e_p21.Tokenizer.__init__,stable_p21.load,turktokenizer.load_selected]:
        path = Path(inspect.getsourcefile(fn)).resolve()
        relative = path.relative_to(ROOT.resolve()).as_posix()
        if relative not in lock['files_sha256'] or file_sha(path) != lock['files_sha256'][relative]:
            raise ValueError('P61_UNVERIFIED_CONSTRUCTOR_SOURCE')
        record.append(dict(source=relative,sha256=lock['files_sha256'][relative],function=fn.__qualname__))

    def pooled_codec():
        pool = {}
        def canonical(value):
            return pool.setdefault(value,value)
        def object_hook(row):
            for field,value in row.items():
                if type(value) is str:
                    row[field] = canonical(value)
            return row
        class JSON:
            @staticmethod
            def loads(value, **kwargs):
                if kwargs:
                    raise ValueError('P61_UNSUPPORTED_JSON_LOAD_OPTIONS')
                return json.loads(value,object_hook=object_hook)
        constructor = None
        for _,original in reversed(methods):
            old_key = original.__globals__['key']
            def pooled_key(parts, original_key=old_key):
                return canonical(original_key(parts))
            constructor = specialize(original,dict(json=JSON,key=pooled_key,_p61_parent_init=constructor),
                ['super.__init__'] if constructor else [],parent_init=constructor is not None)
        codec = object.__new__(codec_type)
        constructor(codec)
        # Constructor functions, JSON facade and pool disappear with this call.
        return codec

    original = s06e_p21.Tokenizer.__init__
    core_initializer = FunctionType(original.__code__,dict(original.__globals__,Codec=pooled_codec),
        original.__name__,original.__defaults__,original.__closure__)
    core_type = type('P61PrivateCore',(s06e_p21.Tokenizer,),{'__init__':core_initializer})
    stable_loader = specialize(stable_p21.load,{'_p61_core':core_type},['s06e_p21.Tokenizer'],
        imports={('s06e_p21','Tokenizer'):'_p61_core'})
    selected_loader = specialize(turktokenizer.load_selected,{'_p61_stable_loader':stable_loader},['stable_p21.load'],
        imports={('stable_p21','load'):'_p61_stable_loader'})
    initializer = specialize(cache_parent.Tokenizer.__init__,{'_p61_selected_loader':selected_loader},
        ['turktokenizer.load_selected'],imports={('turktokenizer','load_selected'):'_p61_selected_loader'})
    return initializer,record


class InitializerBridge(cache_parent.Tokenizer):
    def __init__(self, **kwargs):
        initializer,record = build_initializer()
        initializer(self,**kwargs)
        self._p61_constructor_sources = record


class Tokenizer(parent.Tokenizer,InitializerBridge):
    def __init__(self, *, limits=None):
        if file_sha(parent.__file__) != P60_SHA256:
            raise ValueError('P61_PARENT_ADAPTER_CHANGED')
        super().__init__(limits=limits)
        self._p61_configuration = dict(version=VERSION,source_sha256=file_sha(__file__),
            parent_source_sha256=P60_SHA256,parent_runtime_contract_id=self._p60_contract,
            constructors=self._p61_constructor_sources,
            change='Private JSON object_hook and key function share equal str values during codec construction.',
            global_modules_modified=False,original_release_validation=True,pool_retained=False)
        self._p61_contract = hashlib.sha256(json.dumps(self._p61_configuration,sort_keys=True).encode('utf8')).hexdigest()

    def info(self):
        with self._lock:
            result = super().info()
            result['parent_runtime_contract_id'] = result['runtime_contract_id']
            result['runtime_contract_id'] = self._p61_contract
            result['storage'] = copy.deepcopy(self._p61_configuration)
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if file_sha(parent.__file__) != P60_SHA256 or file_sha(__file__) != self._p61_configuration['source_sha256']:
                raise ValueError('P61_RUNTIME_CHANGED')
            return True


def load(*, limits=None):
    return Tokenizer(limits=limits)

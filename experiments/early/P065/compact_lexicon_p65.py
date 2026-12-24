"""Share equal immutable lexeme fields during original, verified construction.

No new lexemes, classes, indices, seeds, rules or order. No module mutations.
The construction-only intern tables are discarded before load returns.
"""
import ast
import dataclasses
import inspect
from pathlib import Path
import textwrap
import optimized_p63 as p63

def provider_factory():
    from bootstrap import ROOT
    from stable_p21 import verify_lock,digest
    from typed_candidates_p21 import Analyzer
    from r5.lexicon import Lexicon,Lexeme
    lock=verify_lock();strings={};sets={};constructors={};factories={};records=[]

    def atom(value):
        if type(value) is str:return strings.setdefault(value,value)
        if type(value) is frozenset:return sets.setdefault(value,value)
        return value

    def lexeme(*args,**kwargs):return Lexeme(*(atom(v) for v in args),**{k:atom(v) for k,v in kwargs.items()})

    def replace(obj,**changes):
        if isinstance(obj,Lexeme):changes={k:atom(v) for k,v in changes.items()}
        return dataclasses.replace(obj,**changes)

    def factory(cls):
        if cls not in factories:
            def construct(*args,**kwargs):
                obj=object.__new__(cls);initializer(cls)(obj,*args,**kwargs);return obj
            factories[cls]=construct
        return factories[cls]

    def initializer(cls):
        if cls in constructors:return constructors[cls]
        chain=[(base,base.__dict__['__init__']) for base in cls.__mro__ if base is not object and '__init__' in base.__dict__]
        compiled=None
        for owner,fn in reversed(chain):
            path=Path(inspect.getsourcefile(fn)).resolve();relative=path.relative_to(ROOT).as_posix()
            if relative not in lock['files_sha256'] or digest(path)!=lock['files_sha256'][relative]:raise ValueError('P65_UNVERIFIED_CONSTRUCTOR')
            tree=ast.parse(textwrap.dedent(inspect.getsource(fn)))
            parent_calls=sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='__init__'
                and isinstance(n.func.value,ast.Call) and isinstance(n.func.value.func,ast.Name) and n.func.value.func.id=='super' for n in ast.walk(tree))
            if parent_calls not in (0,1) or (parent_calls and compiled is None):raise ValueError('P65_UNSUPPORTED_CONSTRUCTOR_CHAIN')
            environment={'_p61_parent_init':compiled};imports={}
            for name,value in fn.__globals__.items():
                if value is Lexeme:environment[name]=lexeme
                elif value is dataclasses.replace:environment[name]=replace
                elif isinstance(value,type) and issubclass(value,Lexicon):environment[name]=factory(value)
            # All lexical constructors currently use verified module globals.
            # A future local import cannot silently escape the specialization.
            for node in ast.walk(tree):
                if isinstance(node,ast.ImportFrom) and any(a.name in ('Lexeme','Lexicon') for a in node.names):raise ValueError('P65_UNSUPPORTED_LOCAL_LEXICAL_IMPORT')
            compiled=p63.loader_parent.specialize(fn,environment,['super.__init__']*parent_calls,parent_init=bool(parent_calls))
            records.append(dict(source=relative,sha256=lock['files_sha256'][relative],function=fn.__qualname__))
        constructors[cls]=compiled;return compiled

    try:
        provider=factory(Analyzer)()
        provider._p65_pool_stats=dict(strings=len(strings),attribute_sets=len(sets),constructors=records,
            long_lived_intern_table=False,lexeme_class_unchanged=True)
        return provider
    finally:
        strings.clear();sets.clear();constructors.clear();factories.clear()

def build_initializer(manifest_path):
    if p63.compact.digest(p63.loader_parent.__file__)!=p63.P61_SHA256:raise ValueError('P65_PARENT_LOADER_CHANGED')
    tree=ast.parse(textwrap.dedent(inspect.getsource(p63.loader_parent.build_initializer)))
    class Rewrite(ast.NodeTransformer):
        codecs=providers=0
        def visit_FunctionDef(self,node):
            if node.name=='pooled_codec':
                self.codecs+=1
                node.body=[ast.Return(value=ast.Call(func=ast.Name(id='_p65_codec_factory',ctx=ast.Load()),args=[],keywords=[]))]
                return node
            return self.generic_visit(node)
        def visit_Call(self,node):
            if isinstance(node.func,ast.Name) and node.func.id=='dict' and any(k.arg=='Codec' and isinstance(k.value,ast.Name) and k.value.id=='pooled_codec' for k in node.keywords):
                self.providers+=1;node.keywords.append(ast.keyword(arg='Analyzer',value=ast.Name(id='_p65_provider_factory',ctx=ast.Load())))
            return self.generic_visit(node)
    rewrite=Rewrite();tree=rewrite.visit(tree)
    if (rewrite.codecs,rewrite.providers)!=(1,1):raise ValueError('P65_FACTORY_SHAPE')
    ast.fix_missing_locations(tree)
    def codec_factory():
        from bootstrap import ROOT
        from codec_p21 import Tokenizer
        return p63.compact.make_codec(Tokenizer,ROOT,manifest_path,p63.MANIFEST_SHA256)
    scope=dict(p63.loader_parent.build_initializer.__globals__,_p65_codec_factory=codec_factory,_p65_provider_factory=provider_factory)
    exec(compile(tree,'<p65-private-construction>','exec'),scope)
    return scope['build_initializer']()

def assert_equal(a,b):
    assert type(a) is type(b) and type(a.lexicon) is type(b.lexicon)
    assert a.manifest()==b.manifest()
    assert len(a.lexicon.entries)==len(b.lexicon.entries)
    for left,right in zip(a.lexicon.entries,b.lexicon.entries):
        assert type(left) is type(right) and list(vars(left).items())==list(vars(right).items())
    for field in ('by_stem','seed_index'):
        left=getattr(a.lexicon,field);right=getattr(b.lexicon,field)
        assert list(left)==list(right)
        for key in left:assert left[key]==right[key],(field,key)
    assert a.replay_lexemes==b.replay_lexemes and a.bound_seeds==b.bound_seeds
    for field in ('compounds','compound_stems','name_readings','spelling_aliases','pronunciation_sources','rows','licenses'):
        assert getattr(a,field)==getattr(b,field),field
    print('ALL LEXEMES / INDICES / REPLAY / METADATA EQUAL',len(b.lexicon.entries),flush=True)

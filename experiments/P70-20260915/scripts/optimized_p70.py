"""P70: read-only paged copies of unchanged P21 tables, private construction."""
import ast,copy,hashlib,importlib,inspect,json,operator,pickle,sqlite3,threading,textwrap
from collections.abc import Mapping,Sequence
from pathlib import Path
from types import FunctionType
import optimized_p68 as parent
import optimized_p65 as p65
import optimized_p63 as p63
import optimized_p59 as p59

BASE=Path(__file__).resolve().parents[1]
EXPECTED_IMAGE_MANIFEST_SHA256="4a3f1077ff3410e1de754f4fa61bfd6cc13161e88a6d033012cfb85d86edd63b"
CacheLimits=parent.CacheLimits
FeatureCacheLimits=parent.FeatureCacheLimits
digest=p63.compact.digest

class Store:
    def __init__(self):
        self.path=BASE/"data"/"manifest.json"
        if digest(self.path)!=EXPECTED_IMAGE_MANIFEST_SHA256:raise ValueError("P70_MANIFEST_CHANGED")
        self.manifest=json.loads(self.path.read_text(encoding="utf8"))
        self.binary=BASE/"data"/"tables.sqlite3"
        if digest(self.binary)!=self.manifest["binary_sha256"]:raise ValueError("P70_TABLES_CHANGED")
        from bootstrap import ROOT
        for name,sha in self.manifest["sources_sha256"].items():
            if digest(ROOT/name)!=sha:raise ValueError("P70_SOURCE_CHANGED:"+name)
        self.connection=sqlite3.connect(self.binary.as_uri()+"?mode=ro",uri=True,check_same_thread=False,cached_statements=32)
        self.connection.execute("PRAGMA query_only=ON")
        self.connection.execute("PRAGMA cache_size=-512")
        self.connection.execute("PRAGMA mmap_size=0")
        self.connection.execute("PRAGMA temp_store=FILE")
        self._lock=threading.RLock()
        self.closed=False
        self.reads=0
    def get(self,table,key):
        hash(key)
        if type(key) is not str:raise KeyError(key)
        with self._lock:
            if self.closed:raise RuntimeError("P70_STORE_CLOSED")
            row=self.connection.execute("SELECT payload FROM records WHERE table_name=? AND key=?",(table,key)).fetchone()
            self.reads+=1
        if row is None:raise KeyError(key)
        # Only deserialize SHA-256-verified, locally built image data.
        return pickle.loads(row[0])
    def contains(self,table,key):
        hash(key)
        if type(key) is not str:return False
        with self._lock:
            if self.closed:raise RuntimeError("P70_STORE_CLOSED")
            return self.connection.execute("SELECT 1 FROM records WHERE table_name=? AND key=?",(table,key)).fetchone() is not None
    def keys(self,table):
        with self._lock:
            if self.closed:raise RuntimeError("P70_STORE_CLOSED")
            cursor=self.connection.execute("SELECT key FROM records WHERE table_name=? ORDER BY position",(table,))
        try:
            for row in cursor:yield row[0]
        finally:cursor.close()
    def count(self,table):return self.manifest["tables"][table]
    def verify(self):
        if self.closed:raise RuntimeError("P70_STORE_CLOSED")
        if digest(self.path)!=EXPECTED_IMAGE_MANIFEST_SHA256 or digest(self.binary)!=self.manifest["binary_sha256"]:raise ValueError("P70_IMAGE_CHANGED")
        return True
    def close(self):
        with self._lock:
            if not self.closed:self.connection.close();self.closed=True

class DiskMap(Mapping):
    def __init__(self,store,table):self.store,self.table=store,table
    def __getitem__(self,key):return self.store.get(self.table,key)
    def __contains__(self,key):return self.store.contains(self.table,key)
    def __len__(self):return self.store.count(self.table)
    def __iter__(self):return self.store.keys(self.table)

class DiskSequence(Sequence):
    def __init__(self,store,table):self.store,self.table=store,table
    def __len__(self):return self.store.count(self.table)
    def __getitem__(self,index):
        if isinstance(index,slice):return [self[i] for i in range(*index.indices(len(self)))]
        index=operator.index(index)
        if index<0:index+=len(self)
        if not 0<=index<len(self):raise IndexError(index)
        return self.store.get(self.table,str(index))

def resolve_class(record):
    module=importlib.import_module(record["module"])
    result=module
    for name in record["qualname"].split("."):result=getattr(result,name)
    return result

def provider_factory(store):
    provider=object.__new__(resolve_class(store.manifest["provider_class"]))
    provider.__dict__.update(store.get("metadata","provider_small"))
    lexicon=object.__new__(resolve_class(store.manifest["lexicon_class"]))
    lexicon.__dict__.update(store.get("metadata","lexicon_small"))
    lexicon.entries=DiskSequence(store,"lex_entries")
    lexicon.by_stem=DiskMap(store,"lex_by_stem")
    lexicon.seed_index=DiskMap(store,"lex_seed_index")
    provider.lexicon=lexicon
    provider.replay_lexemes=DiskMap(store,"replay_lexemes")
    provider.name_readings=DiskMap(store,"name_readings")
    provider._cache={}
    return provider

def gate_factory(store):
    import confidence_p21 as gate_module
    original=gate_module.Gate.__init__
    tree=ast.parse(textwrap.dedent(inspect.getsource(original)))
    count=0
    for node in ast.walk(tree):
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Attribute) and isinstance(node.targets[0].value,ast.Name) and node.targets[0].value.id=="self" and node.targets[0].attr=="frequencies":
            expected=ast.parse("self.frequencies = json.loads((RESULTS / 'full-frequencies.json').read_text(encoding='utf-8'))").body[0]
            if ast.dump(node)!=ast.dump(expected):raise ValueError("P70_FREQUENCY_LOADER_SHAPE")
            node.value=ast.Call(func=ast.Name(id="_p70_frequencies",ctx=ast.Load()),args=[],keywords=[]);count+=1
    if count!=1:raise ValueError("P70_FREQUENCY_LOADER_COUNT")
    def frequencies():
        result=store.get("metadata","frequencies_small")
        for field in store.manifest["frequency_maps"]:result[field]=DiskMap(store,"freq_"+field)
        # Restore top-level insertion order, including metadata.
        return {name:result[name] for name in store.manifest["frequency_fields"]}
    scope=dict(original.__globals__,_p70_frequencies=frequencies)
    ast.fix_missing_locations(tree)
    exec(compile(tree,"<p70-private-frequency-loading>","exec"),scope)
    gate=object.__new__(gate_module.Gate);scope["__init__"](gate)
    return gate

def build_initializer(manifest_path,store):
    from bootstrap import ROOT
    from stable_p21 import verify_lock
    lock=verify_lock()
    if digest(ROOT/"releases/p21-stable/lock.json")!=p63.dispatch_parent.P21_LOCK_SHA256:raise ValueError("P70_REFERENCE_CHANGED")
    import codec_p21,s06e_p21,stable_p21,turktokenizer
    if digest(p63.loader_parent.__file__)!=p63.P61_SHA256:raise ValueError("P70_PARENT_CHANGED")
    def codec():return p63.compact.make_codec(codec_p21.Tokenizer,ROOT,manifest_path,p63.MANIFEST_SHA256)
    original=s06e_p21.Tokenizer.__init__
    scope=dict(original.__globals__,Codec=codec,Analyzer=lambda:provider_factory(store),Gate=lambda:gate_factory(store))
    core_initializer=FunctionType(original.__code__,scope,original.__name__,original.__defaults__,original.__closure__)
    core_type=type("P70PrivateCore",(s06e_p21.Tokenizer,),{"__init__":core_initializer})
    specialize=p63.loader_parent.specialize
    stable_loader=specialize(stable_p21.load,{"_p61_core":core_type},["s06e_p21.Tokenizer"],imports={("s06e_p21","Tokenizer"):"_p61_core"})
    selected=specialize(turktokenizer.load_selected,{"_p61_stable_loader":stable_loader},["stable_p21.load"],imports={("stable_p21","load"):"_p61_stable_loader"})
    initializer=specialize(p59.Tokenizer.__init__,{"_p61_selected_loader":selected},["turktokenizer.load_selected"],imports={("turktokenizer","load_selected"):"_p61_selected_loader"})
    return initializer,store.manifest["constructor_sources"]

class Bridge(p65.Bridge):
    def __init__(self,**kwargs):
        initializer,record=build_initializer(self._p63_manifest_path,self._p70_store)
        initializer(self,**kwargs);self._p63_constructor_sources=record

class Tokenizer(parent.Tokenizer,Bridge):
    def __init__(self,*,limits=None,feature_limits=None):
        self._p70_store=Store()
        try:
            super().__init__(limits=limits,feature_limits=feature_limits or FeatureCacheLimits(2048,2048,0))
            self._p70_configuration=dict(version="P70-PAGED-EXACT-TABLES-1",source_sha256=digest(__file__),
                image_manifest_sha256=EXPECTED_IMAGE_MANIFEST_SHA256,image_sha256=self._p70_store.manifest["binary_sha256"],
                parent_runtime_contract_id=self._p68_contract,sqlite_cache_kib=512,sqlite_mmap_bytes=0,
                paged_tables=self._p70_store.manifest["tables"],frozen_values_unchanged=True,
                candidate_score_model_id_boundary_changes=False,no_working_set_trim=True)
            self._p70_contract=hashlib.sha256(json.dumps(self._p70_configuration,sort_keys=True).encode()).hexdigest()
        except BaseException:
            if hasattr(self,"_lock"):self.close()
            else:self._p70_store.close()
            raise
    def info(self):
        with self._lock:
            result=super().info();result["parent_runtime_contract_id"]=result["runtime_contract_id"]
            result["runtime_contract_id"]=self._p70_contract;result["paged_storage"]=copy.deepcopy(self._p70_configuration)
            result["paged_storage"]["reads"]=self._p70_store.reads
            return result
    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if digest(__file__)!=self._p70_configuration["source_sha256"]:raise ValueError("P70_RUNTIME_CHANGED")
            return self._p70_store.verify()
    def close(self):
        with self._lock:
            try:super().close()
            finally:self._p70_store.close()

def load(*,limits=None,feature_limits=None):return Tokenizer(limits=limits,feature_limits=feature_limits)


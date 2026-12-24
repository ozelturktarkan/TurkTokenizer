"""P65: P64 plus early sharing of equal immutable lexical fields."""
import copy
import hashlib
import json
import optimized_p64 as parent
import optimized_p63 as p63
import compact_lexicon_p65 as compact

CacheLimits=parent.CacheLimits

class Bridge(p63.InitializerBridge):
    def __init__(self,**kwargs):
        initializer,record=compact.build_initializer(self._p63_manifest_path)
        initializer(self,**kwargs);self._p63_constructor_sources=record

class Tokenizer(parent.Tokenizer,Bridge):
    def __init__(self,*,limits=None):
        super().__init__(limits=limits)
        self._p65_configuration=dict(version='P65-EARLY-LEXICAL-ATOM-SHARING-1',source_sha256=parent.digest(__file__),
            helper_sha256=parent.digest(compact.__file__),parent_runtime_contract_id=self._p64_contract,
            sharing=copy.deepcopy(self._provider._provider._p65_pool_stats),values_and_order_unchanged=True)
        self._p65_contract=hashlib.sha256(json.dumps(self._p65_configuration,sort_keys=True).encode()).hexdigest()

    def info(self):
        with self._lock:
            result=super().info();result['parent_runtime_contract_id']=result['runtime_contract_id']
            result['runtime_contract_id']=self._p65_contract;result['lexical_storage']=copy.deepcopy(self._p65_configuration)
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if parent.digest(__file__)!=self._p65_configuration['source_sha256'] or parent.digest(compact.__file__)!=self._p65_configuration['helper_sha256']:raise ValueError('P65_RUNTIME_CHANGED')
            return True

def load(*,limits=None):return Tokenizer(limits=limits)

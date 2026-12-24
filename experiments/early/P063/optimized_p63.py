"""Opt-in P21 runtime with compact, lazy codec tables; original sources stay frozen."""
import ast
import copy
import hashlib
import inspect
import json
from pathlib import Path
import textwrap

import optimized_p61_load as loader_parent
import optimized_p60 as dispatch_parent
import optimized_p59 as cache_parent
import compact_codec_p63 as compact

VERSION = 'P63-TEMPLATE-CODEC-RUNTIME-1'
P61_SHA256 = 'aa6820e0495903a3a3ce2a3bd40c2e5591c86e33859f5b5f069874fdb1eeb356'
MANIFEST_SHA256 = '34fb1fdda5dce1579a04f57962d71c59f8bcce301c13181320b0ce08ee3530db'
DEFAULT_MANIFEST = Path(__file__).resolve().parent/'models/codec-p63/manifest.json'
CacheLimits = cache_parent.CacheLimits


def build_initializer(manifest_path):
    if compact.digest(loader_parent.__file__) != P61_SHA256:
        raise ValueError('P63_LOADER_PARENT_CHANGED')
    tree = ast.parse(textwrap.dedent(inspect.getsource(loader_parent.build_initializer)))
    class ReplaceFactory(ast.NodeTransformer):
        count = 0
        def visit_FunctionDef(self, node):
            if node.name == 'pooled_codec':
                self.count += 1
                node.body = [ast.Return(value=ast.Call(func=ast.Name(id='_p63_factory',ctx=ast.Load()),args=[],keywords=[]))]
                return node
            return self.generic_visit(node)
    transform=ReplaceFactory();tree=transform.visit(tree)
    if transform.count != 1:raise ValueError('P63_FACTORY_SHAPE')
    ast.fix_missing_locations(tree)
    def factory():
        from bootstrap import ROOT
        import codec_p21
        return compact.make_codec(codec_p21.Tokenizer,ROOT,manifest_path,MANIFEST_SHA256)
    scope=dict(loader_parent.build_initializer.__globals__,_p63_factory=factory)
    exec(compile(tree,'<p63-private-codec-factory>','exec'),scope)
    return scope['build_initializer']()


class InitializerBridge(cache_parent.Tokenizer):
    def __init__(self, **kwargs):
        initializer,record=build_initializer(self._p63_manifest_path)
        initializer(self,**kwargs)
        self._p63_constructor_sources=record


class Tokenizer(dispatch_parent.Tokenizer,InitializerBridge):
    def __init__(self, *, limits=None, manifest_path=DEFAULT_MANIFEST):
        if compact.digest(dispatch_parent.__file__) != loader_parent.P60_SHA256:
            raise ValueError('P63_DISPATCH_PARENT_CHANGED')
        self._p63_manifest_path=Path(manifest_path).resolve()
        super().__init__(limits=limits)
        self._p63_configuration=dict(version=VERSION,source_sha256=compact.digest(__file__),
            compact_source_sha256=compact.digest(compact.__file__),loader_parent_sha256=P61_SHA256,
            parent_runtime_contract_id=self._p60_contract,manifest_sha256=MANIFEST_SHA256,
            image_sha256=self._engine.codec._p63_image.manifest['binary_sha256'],
            record_views='read-only, newly reconstructed dict per access; original field order',
            lookup_cache=dict(max_entries=4096,max_charged_bytes=2**20),
            full_codec_materialized=False,dynamic_ids=False,frozen_source_validation=True)
        self._p63_contract=hashlib.sha256(json.dumps(self._p63_configuration,sort_keys=True).encode('utf8')).hexdigest()

    def info(self):
        with self._lock:
            result=super().info()
            result['parent_runtime_contract_id']=result['runtime_contract_id']
            result['runtime_contract_id']=self._p63_contract
            result['compact_storage']=copy.deepcopy(self._p63_configuration)
            image=self._engine.codec._p63_image
            result['compact_storage'].update(image_bytes=image.binary.stat().st_size,
                templates=len(image.schemas),lookup_cache_state=self._engine.codec.lookup.cache_info())
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if (compact.digest(__file__) != self._p63_configuration['source_sha256'] or
                compact.digest(compact.__file__) != self._p63_configuration['compact_source_sha256'] or
                compact.digest(loader_parent.__file__) != P61_SHA256):
                raise ValueError('P63_RUNTIME_CHANGED')
            return self._engine.codec._p63_image.verify()

    def close(self):
        with self._lock:
            engine=getattr(self,'_engine',None)
            image=getattr(getattr(engine,'codec',None),'_p63_image',None)
            super().close()
            if image is not None:image.close()


def load(*, limits=None, manifest_path=DEFAULT_MANIFEST):
    return Tokenizer(limits=limits,manifest_path=manifest_path)

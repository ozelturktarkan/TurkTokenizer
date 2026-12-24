"""P66: only the eight verified transition bodies use a compiled extension."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import MethodType
import optimized_p65 as parent
from optimized_p64 import digest

DIRECTORY=Path(__file__).resolve().parent/'models/native-p66'
MANIFEST_SHA256='9fd5d9d35bb2d67aa1783c247f8adff994104b680c2209dfc1da1b4c808d3b95'
CacheLimits=parent.CacheLimits

class Tokenizer(parent.Tokenizer):
    def __init__(self,*,limits=None):
        super().__init__(limits=limits)
        try:
            path=DIRECTORY/'manifest.json'
            if digest(path)!=MANIFEST_SHA256:raise ValueError('P66_MANIFEST_CHANGED')
            manifest=json.loads(path.read_text(encoding='utf8'))
            if manifest['format']!='P66-VERIFIED-TRANSITIONS-1' or sys.platform!='win32' or sys.version_info[:2]!=(3,11):raise ValueError('P66_RUNTIME_PLATFORM')
            binary=(DIRECTORY/manifest['binary']).resolve()
            if not binary.is_relative_to(DIRECTORY) or digest(binary)!=manifest['binary_sha256']:raise ValueError('P66_BINARY_CHANGED')
            if digest(DIRECTORY/'_p66_transitions.pyx')!=manifest['source_sha256']:raise ValueError('P66_GENERATED_SOURCE_CHANGED')
            for record in manifest['methods']:
                if digest(self._root/record['source'])!=record['source_sha256']:raise ValueError('P66_PARENT_METHOD_CHANGED')
            name='_p66_transitions'
            if name in sys.modules:
                module=sys.modules[name]
                if Path(module.__file__).resolve()!=binary:raise ValueError('P66_MODULE_LOCATION')
            else:
                spec=importlib.util.spec_from_file_location(name,binary);module=importlib.util.module_from_spec(spec)
                sys.modules[name]=module;spec.loader.exec_module(module)
            self._native_module=module;self._native_binary=binary
            self._python_reference=self._dispatch
            self._provider._provider._p66_python_reference=self._python_reference
            self._dispatch=getattr(module,manifest['top'])
            self._provider._provider._transition=MethodType(self._dispatch,self._provider._provider)
            self._p66_configuration=dict(version='P66-COMPILED-TRANSITION-BODIES-1',source_sha256=digest(__file__),
                manifest_sha256=digest(path),binary_sha256=manifest['binary_sha256'],parent_runtime_contract_id=self._p65_contract,
                methods=manifest['methods'],numeric_types_changed=False,grammar_changed=False,
                exception_compatibility=manifest['exception_compatibility'])
            self._p66_contract=hashlib.sha256(json.dumps(self._p66_configuration,sort_keys=True).encode()).hexdigest()
        except BaseException:self.close();raise

    def info(self):
        with self._lock:
            result=super().info();result['parent_runtime_contract_id']=result['runtime_contract_id']
            result['runtime_contract_id']=self._p66_contract;result['native_transitions']=copy.deepcopy(self._p66_configuration)
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if digest(__file__)!=self._p66_configuration['source_sha256'] or digest(DIRECTORY/'manifest.json')!=self._p66_configuration['manifest_sha256'] or digest(self._native_binary)!=self._p66_configuration['binary_sha256']:raise ValueError('P66_RUNTIME_CHANGED')
            if self._provider._provider._p66_python_reference is not self._python_reference:raise ValueError('P66_REFERENCE_DISPATCH_CHANGED')
            return True

def load(*,limits=None):return Tokenizer(limits=limits)

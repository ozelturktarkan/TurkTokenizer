"""P64: flat ID-to-surface offsets for decode; immutable P63 behavior otherwise."""
import copy
import hashlib
import json
import mmap
from pathlib import Path
import struct
from types import MethodType
import optimized_p63 as parent

ROOT=Path(__file__).resolve().parent
DEFAULT_MANIFEST=ROOT/'models/surfaces-p64/manifest.json'
PAIR=struct.Struct('<II')
CacheLimits=parent.CacheLimits

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

class SurfaceTable:
    def __init__(self,codec,manifest_path):
        self.manifest_path=Path(manifest_path).resolve()
        m=json.loads(self.manifest_path.read_text(encoding='utf8'))
        if m['format']!='P64-SURFACE-OFFSETS-1' or m['count']!=len(codec.entries):raise ValueError('P64_SURFACE_FORMAT')
        image=codec._p63_image
        if m['p63_image_sha256']!=image.manifest['binary_sha256']:raise ValueError('P64_WRONG_PARENT_IMAGE')
        self.path=(self.manifest_path.parent/m['binary']).resolve()
        if not self.path.is_relative_to(self.manifest_path.parent):raise ValueError('P64_SURFACE_PATH')
        if digest(self.path)!=m['binary_sha256'] or self.path.stat().st_size!=m['count']*8:raise ValueError('P64_SURFACE_CHANGED')
        self.manifest=m;self.manifest_sha256=digest(self.manifest_path)
        self.stream=self.path.open('rb')
        try:self.map=mmap.mmap(self.stream.fileno(),0,access=mmap.ACCESS_READ)
        except BaseException:self.stream.close();raise
        self.image=image

    def verify(self):
        if digest(self.manifest_path)!=self.manifest_sha256 or digest(self.path)!=self.manifest['binary_sha256']:raise ValueError('P64_SURFACE_CHANGED')
        return True

    def close(self):self.map.close();self.stream.close()

def decode_bytes(codec,ids):
    # Preserve the frozen validation and iterable-consumption behavior exactly.
    if any(type(i) is not int or not 8 <= i < len(codec.entries) for i in ids):
        raise ValueError('UNKNOWN_OR_RESERVED_TOKEN_ID')
    table=codec._p64_surfaces;image=table.image.map;offsets=table.map;unpack=PAIR.unpack_from
    parts=[]
    for i in ids:
        start,length=unpack(offsets,i*8)
        parts.append(image[start:start+length])
    return b''.join(parts)

class Tokenizer(parent.Tokenizer):
    def __init__(self,*,limits=None,surface_manifest=DEFAULT_MANIFEST):
        super().__init__(limits=limits)
        try:
            codec=self._engine.codec
            self._surface_table=SurfaceTable(codec,surface_manifest)
            # The sidecar is a derived cache: exhaustively validate every offset,
            # without materializing surface bytes or accepting a new vocabulary.
            image=codec._p63_image;base=image.sections['strings']['offset']
            for i in range(len(codec.entries)):
                sid=parent.compact.U32.unpack_from(image.map,image.location(i)+4)[0]
                begin=image.number('string_offsets',sid);end=image.number('string_offsets',sid+1)
                if PAIR.unpack_from(self._surface_table.map,i*8)!=(base+begin,end-begin):raise ValueError('P64_SURFACE_MISMATCH')
            codec._p64_surfaces=self._surface_table
            codec.decode_bytes=MethodType(decode_bytes,codec)
            self._p64_configuration=dict(version='P64-FLAT-SURFACE-DECODE-1',source_sha256=digest(__file__),
                parent_runtime_contract_id=self._p63_contract,manifest_sha256=self._surface_table.manifest_sha256,
                table_bytes=self._surface_table.path.stat().st_size,ids_changed=False)
            self._p64_contract=hashlib.sha256(json.dumps(self._p64_configuration,sort_keys=True).encode()).hexdigest()
        except BaseException:self.close();raise

    def info(self):
        with self._lock:
            result=super().info();result['parent_runtime_contract_id']=result['runtime_contract_id']
            result['runtime_contract_id']=self._p64_contract;result['flat_surfaces']=copy.deepcopy(self._p64_configuration)
            return result

    def verify_integrity(self):
        with self._lock:
            super().verify_integrity()
            if digest(__file__)!=self._p64_configuration['source_sha256'] or self._engine.codec.decode_bytes.__func__ is not decode_bytes:raise ValueError('P64_RUNTIME_CHANGED')
            return self._surface_table.verify()

    def close(self):
        with self._lock:
            table=getattr(self,'_surface_table',None)
            if table is not None and not table.map.closed:table.close()
            super().close()

def load(*,limits=None,surface_manifest=DEFAULT_MANIFEST):return Tokenizer(limits=limits,surface_manifest=surface_manifest)

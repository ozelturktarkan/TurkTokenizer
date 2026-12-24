"""Read-only, template-backed P21 tables. Public records are reconstructed on demand.

Integer IDs, dictionary field order, exact surface bytes and lookup membership
come from an exhaustively checked offline image of the frozen P21 codec.
No new IDs, morphology rules, normalization or learned parameters are created.
"""
from collections.abc import Mapping, Sequence
from collections import OrderedDict
import hashlib
import json
import mmap
import operator
from pathlib import Path
import struct
import sys
import zlib

VERSION = 'P63-TEMPLATE-CODEC-1'
U32 = struct.Struct('<I')
PAIR = struct.Struct('<II')


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def key_hash(kind, key):
    return zlib.crc32(key.encode('utf8'), zlib.crc32(kind.encode('ascii')+b'\0'))


class TableView(Sequence):
    def __init__(self, image, surface=False):
        self.image, self.surface = image, surface

    def __len__(self):
        return self.image.count

    def __getitem__(self, index):
        if isinstance(index, slice):
            return [self[i] for i in range(*index.indices(len(self)))]
        index = operator.index(index)
        if index < 0:
            index += len(self)
        if not 0 <= index < len(self):
            raise IndexError('P63_TABLE_INDEX')
        return self.image.surface(index) if self.surface else self.image.record(index)


class LookupView(Mapping):
    def __init__(self, image):
        self.image = image
        self._cache = OrderedDict()
        self._charged = 0
        self.hits = self.misses = 0

    def __len__(self):
        return self.image.manifest['lookup_count']

    def __iter__(self):
        # P21 inserts morphology rows in ID order; checked by the image builder.
        for i in range(self.image.count):
            kind = self.image.schema(i)['kind']
            if kind in ('ROOT', 'AFFIX'):
                yield kind, self.image.key(i)

    def __getitem__(self, pair):
        hash(pair)  # Preserve rejection of unhashable dictionary keys.
        if not isinstance(pair, tuple) or len(pair) != 2:
            raise KeyError(pair)
        kind, key = pair
        if kind not in ('ROOT', 'AFFIX') or not isinstance(key, str):
            raise KeyError(pair)
        cached = self._cache.get(pair)
        if cached is not None:
            self.hits += 1; self._cache.move_to_end(pair)
            if cached[0] < 0: raise KeyError(pair)
            return cached[0]
        self.misses += 1
        try: hashed = key_hash(kind, key)
        except UnicodeEncodeError: raise KeyError(pair) from None
        slot = hashed & self.image.mask
        while True:
            recorded_hash, encoded_id = PAIR.unpack_from(self.image.map,
                self.image.sections['lookup']['offset'] + slot*8)
            if not encoded_id:
                self.remember(pair, -1)
                raise KeyError(pair)
            token_id = encoded_id-1
            if (recorded_hash == hashed and self.image.schema(token_id)['kind'] == kind
                    and self.image.key(token_id) == key):
                self.remember(pair, token_id)
                return token_id
            slot = (slot+1) & self.image.mask

    def remember(self, pair, value):
        charge = sys.getsizeof(pair) + sum(sys.getsizeof(x) for x in pair) + 160
        if charge > 2**20:
            return
        while self._cache and (len(self._cache) >= 4096 or self._charged + charge > 2**20):
            _, (_, old_charge) = self._cache.popitem(last=False); self._charged -= old_charge
        self._cache[pair] = (value, charge); self._charged += charge

    def cache_info(self):
        return dict(entries=len(self._cache),max_entries=4096,charged_bytes=self._charged,
                    max_charged_bytes=2**20,hits=self.hits,misses=self.misses)


class Image:
    def __init__(self, manifest_path, expected_manifest):
        self.path = Path(manifest_path).resolve()
        if digest(self.path) != expected_manifest:
            raise ValueError('P63_MANIFEST_CHANGED')
        self.manifest = json.loads(self.path.read_text(encoding='utf8'))
        m = self.manifest
        if m['format'] != VERSION or m['count'] != 345127:
            raise ValueError('P63_IMAGE_FORMAT')
        binary = (self.path.parent/m['binary']).resolve()
        if not binary.is_relative_to(self.path.parent) or digest(binary) != m['binary_sha256']:
            raise ValueError('P63_IMAGE_CHANGED')
        self.binary = binary
        self.expected_manifest = expected_manifest
        self.stream = binary.open('rb')
        try:
            self.map = mmap.mmap(self.stream.fileno(), 0, access=mmap.ACCESS_READ)
            self.sections = m['sections']; self.count = m['count']; self.mask = m['lookup_slots']-1
            self.schemas = m['schemas']
            if not m['lookup_slots'] or m['lookup_slots'] & self.mask:
                raise ValueError('P63_LOOKUP_SIZE')
            end = 0
            for name in ['string_offsets','strings','record_offsets','records','lookup']:
                section = self.sections[name]
                if section['offset'] != end or section['bytes'] < 0:
                    raise ValueError('P63_SECTION_BOUNDARY')
                end += section['bytes']
            if end != len(self.map):
                raise ValueError('P63_IMAGE_LENGTH')
        except BaseException:
            self.close()
            raise

    def number(self, section, index):
        return U32.unpack_from(self.map, self.sections[section]['offset'] + index*4)[0]

    def raw(self, string_id):
        begin = self.number('string_offsets', string_id)
        end = self.number('string_offsets', string_id+1)
        base = self.sections['strings']['offset']
        return self.map[base+begin:base+end]

    def word(self, index):
        return self.raw(index).decode('utf8')

    def location(self, token_id):
        return self.sections['records']['offset'] + self.number('record_offsets', token_id)

    def schema(self, token_id):
        return self.schemas[U32.unpack_from(self.map, self.location(token_id))[0]]

    def surface(self, token_id):
        return self.raw(U32.unpack_from(self.map, self.location(token_id)+4)[0])

    def key(self, token_id):
        location = self.location(token_id)
        schema_id, surface_id = PAIR.unpack_from(self.map, location)
        schema = self.schemas[schema_id]
        parts = [self.word(U32.unpack_from(self.map, location+8+position*4)[0])
                 for position in schema['key_positions']]
        parts.append(self.word(surface_id))
        return json.dumps(parts, ensure_ascii=False, separators=(',', ':'))

    def record(self, token_id):
        location = self.location(token_id)
        schema_id, surface_id = PAIR.unpack_from(self.map, location)
        result = {}; position = 0
        for name, tag, constant in self.schemas[schema_id]['fields']:
            if tag == 'constant': value = constant
            elif tag == 'key': value = self.key(token_id)
            elif tag == 'surface': value = self.raw(surface_id).hex()
            else:
                code = U32.unpack_from(self.map, location+8+position*4)[0]; position += 1
                value = self.word(code) if tag == 'string' else code
            result[name] = value
        return result

    def verify(self):
        if digest(self.path) != self.expected_manifest or digest(self.binary) != self.manifest['binary_sha256']:
            raise ValueError('P63_IMAGE_CHANGED')
        return True

    def close(self):
        if getattr(self, 'map', None) is not None:
            self.map.close(); self.map = None
        if getattr(self, 'stream', None) is not None:
            self.stream.close(); self.stream = None


def make_codec(codec_type, root, manifest_path, expected_manifest):
    from bpe_s06e_r4 import ByteBPE
    image = Image(manifest_path, expected_manifest)
    try:
        codec = object.__new__(codec_type)
        for name, value in image.manifest['codec_attrs'].items():
            setattr(codec, name, value)
        codec.model_dir = root/image.manifest['model_directory']
        codec.bpe = ByteBPE(json.loads((codec.model_dir/'bpe.json').read_text(encoding='utf8')))
        codec.entries = TableView(image)
        codec.surfaces = TableView(image, surface=True)
        codec.lookup = LookupView(image)
        codec._p63_image = image
        if codec.manifest() != image.manifest['codec_manifest']:
            raise ValueError('P63_CODEC_METADATA_CHANGED')
        return codec
    except BaseException:
        image.close()
        raise

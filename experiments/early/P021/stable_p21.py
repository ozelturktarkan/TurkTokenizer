"""User-pinned P21 release. No inference, vocabulary or gate changes."""
import hashlib
import json
from pathlib import Path
from bootstrap import ROOT

DIRECTORY = ROOT / 'releases/p21-stable'
VERSION = 'S06E-P21-Stable-v1.0.0'


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_lock(lock=None, root=ROOT):
    lock = lock if lock is not None else json.loads((DIRECTORY/'lock.json').read_text(encoding='utf8'))
    if lock['release'] != VERSION: raise ValueError('P21_STABLE_SCHEMA')
    root = Path(root).resolve()
    for name, expected in lock['files_sha256'].items():
        path = (root/name).resolve()
        if not path.is_relative_to(root): raise ValueError('P21_STABLE_PATH_OUTSIDE_ROOT')
        if not path.is_file() or digest(path) != expected:
            raise ValueError('P21_STABLE_FILE_CHANGED:' + name)
    return lock


def load():
    # Validate before importing the inference modules as well as before reading
    # their models. The historical P21 artifacts remain byte-for-byte intact.
    lock = verify_lock()
    from s06e_p21 import Tokenizer as P21Tokenizer

    class StableTokenizer(P21Tokenizer):
        def analyze_sentence(self, text):
            result = super().analyze_sentence(text)
            result.update(tokenizer_version=VERSION, production_selected=True,
                release_channel='stable', selection_basis='USER_PINNED_P21',
                a1_contract_id=lock['a1_contract_id'])
            return result

    return StableTokenizer()

"""Compare the UTF-8 bytes on either side of real tokenizer cuts."""
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
import re

from tokenizers import Tokenizer

BASE = Path(__file__).resolve().parent
ARMS = ("P185 BPE", "NC-32k", "Gemma + NC")
MODES = {"word":"", "space":" "}
FILES = {"NC-32k":"nc32k.json", "Gemma + NC":"gemma_nc.json"}


def common_boundary(word, candidates):
    paths = candidates["paths"]
    ends = set()
    for path in paths:
        parts = path["parts"]
        if "".join(p["surface"] for p in parts) != word:
            raise ValueError("A1 aday yüzeyi kaynakla uyuşmuyor " + word)
        if not parts or parts[0]["kind"] != "ROOT" or sum(p["kind"] == "ROOT" for p in parts) != 1:
            return dict(status="unsupported_layout", paths=len(paths), ends=[], boundary=None)
        ends.add(len(parts[0]["surface"].encode("utf8")))
    boundary = None
    if not candidates["search_complete"]:
        status = "incomplete"
    elif not paths:
        status = "no_candidate"
    elif len(ends) != 1:
        status = "disagree"
    elif 0 < min(ends) < len(word.encode("utf8")):
        status = "internal"
        boundary = min(ends)
    else:
        status = "word_edge"
    return dict(status=status, paths=len(paths), ends=sorted(ends), boundary=boundary)


def byte_alphabet():
    visible = [*range(33,127), *range(161,173), *range(174,256)]
    hidden = [b for b in range(256) if b not in visible]
    return {**{chr(b):b for b in visible}, **{chr(256+i):b for i,b in enumerate(hidden)}}


class Encoders:
    def __init__(self, codec):
        self.codec = codec
        self.external = {name:Tokenizer.from_file(str(BASE/"tokenizers"/file)) for name,file in FILES.items()}
        self.extras = self.external["NC-32k"].get_added_tokens_decoder()
        self.bytes_by_char = byte_alphabet()

    @lru_cache(maxsize=8192)
    def encode(self, name, text):
        raw = text.encode("utf8")
        if name == ARMS[0]:
            ids = self.codec.encode_bytes(raw)
            pieces = [self.codec.surfaces[i] for i in ids]
            roundtrip = self.codec.decode_bytes(ids) == raw
        else:
            tok = self.external[name]
            enc = tok.encode(text,add_special_tokens=False)
            ids = enc.ids
            roundtrip = tok.decode(ids,skip_special_tokens=False) == text
            if name == "NC-32k":
                pieces = [self.extras[i].content.encode() if i in self.extras
                          else bytes(self.bytes_by_char[c] for c in piece)
                          for i,piece in zip(ids,enc.tokens,strict=True)]
            else:
                pieces = [bytes.fromhex(piece[3:5]) if re.fullmatch(r"<0x[0-9A-Fa-f]{2}>",piece)
                          else piece.replace("▁"," ").encode("utf8") for piece in enc.tokens]
        aligned = roundtrip and b"".join(pieces) == raw
        return dict(ids=ids, pieces=[p.hex() for p in pieces], roundtrip=roundtrip, aligned=aligned,
                    cuts=list(accumulate(map(len,pieces)))[:-1] if aligned else [])

    def observe(self, word, boundary):
        observations = {}
        for mode,prefix in MODES.items():
            observations[mode] = {}
            for arm in ARMS:
                enc = self.encode(arm,prefix+word)
                # For an alignment failure keep the common paired denominator and record a miss.
                kept = None if boundary is None else (enc["aligned"] and boundary+len(prefix.encode()) in enc["cuts"])
                start = len(prefix.encode())
                intact = None if boundary is None else (kept and not any(start < c < start+boundary for c in enc["cuts"]))
                observations[mode][arm] = dict(**enc,kept=kept,intact=intact)
        return observations

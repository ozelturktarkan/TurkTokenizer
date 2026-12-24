"""P185 çıktısında tek parçalık -ı ve -i ekleri için ayrı, kayıpsız temsil."""
import argparse
import json
from operator import index


ISOLATED = {"ı": "izE0001", "i": "izE0002"}


class IsolatedTokenizer:
    def __init__(self, parent):
        self.parent = parent
        codec = parent.codec
        first = len(codec.entries)
        self.vocab_size = first + len(ISOLATED)
        self.special_ids = {code: first + n for n, code in enumerate(ISOLATED.values())}
        by_bytes = {surface.encode("utf8"): self.special_ids[code] for surface, code in ISOLATED.items()}
        self._encode_ids = {}
        self._decode_ids = {}
        for (kind, _), old in codec.lookup.items():
            new = by_bytes.get(codec.surfaces[old]) if kind == "AFFIX" else None
            if new is not None:
                self._encode_ids[old] = new
                self._decode_ids.setdefault(new, old)
        if set(self._decode_ids) != set(self.special_ids.values()):
            raise ValueError("Sözlükte iki izole ekin de fiziksel karşılığı bulunmalı")
        self._labels = {v: k for k, v in self.special_ids.items()}

    def project(self, ids):
        """Convert a physical P185 ID stream with one output ID per input ID."""
        return [self._encode_ids.get(i, i) for i in ids]

    def encode(self, text):
        return self.project(self.parent.encode(text))

    def decode(self, ids):
        original = []
        for value in ids:
            i = index(value)
            if not 0 <= i < self.vocab_size:
                raise ValueError(f"Geçersiz token ID {i}")
            original.append(self._decode_ids.get(i, i))
        return self.parent.decode(original)

    def analyze_sentence(self, text):
        base = self.parent.analyze_sentence(text)
        ids = self.project(base["input_ids"])
        spans = []
        for span in base["spans"]:
            a, b = span["id_start"], span["id_end"]
            spans.append({**{k: span[k] for k in ("start","end","raw","route","id_start","id_end")},
                          "input_ids": ids[a:b], "tokens": [self._labels.get(i, i) for i in ids[a:b]]})
        return dict(raw=text, input_ids=ids, spans=spans, tokenizer_version="P185-izole-v1",
                    production_selected=False)


def load_isolated():
    from experiments.p185_plural_owner.model import tokenizer
    return IsolatedTokenizer(tokenizer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    args = parser.parse_args()
    print(json.dumps(load_isolated().analyze_sentence(args.text), ensure_ascii=False, indent=2))

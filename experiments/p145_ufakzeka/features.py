"""Read-only views of P21 candidates. No reference labels or questions enter here."""
from pathlib import Path
import importlib.util
import sys

BASE = Path(__file__).resolve().parent
PROJECT = BASE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(PROJECT))


def load_resolver():
    spec = importlib.util.spec_from_file_location("p145_frozen_role_resolver", BASE / "p143_resolver.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inventory(tokenizer, text):
    from candidates_p21 import encodable, encode_path
    result = tokenizer.analyze_sentence(text)
    assert tokenizer.decode(result["input_ids"]) == text
    words = []
    for span in result["spans"]:
        if not any(c.isalpha() for c in span["raw"]):
            continue
        assert text[span["start"]:span["end"]] == span["raw"]
        bundle = tokenizer.analyzer.candidates(span["raw"])
        paths = {}
        for path in bundle["paths"]:
            if not encodable(path, tokenizer.codec):
                continue
            encode_path(path, tokenizer.codec, span["raw"])
            surfaces = [part["surface"] for part in path["parts"]]
            assert "".join(surfaces) == span["raw"]
            row = paths.setdefault(path["key"], {
                "key": path["key"], "root": path["root"], "root_pos": path["root_pos"],
                "pos": path["final_pos"], "events": [e[0] for e in path["events"]],
                "surfaces": []})
            if surfaces not in row["surfaces"]:
                row["surfaces"].append(surfaces)
        words.append({"raw": span["raw"], "start": span["start"], "end": span["end"],
                      "complete": bundle["search_complete"], "route": span["route"],
                      "accepted_key": span["accepted_path"]["key"] if span["accepted_path"] else None,
                      "paths": [paths[k] for k in sorted(paths)]})
    return {"text": text, "words": words, "physical_ids": result["input_ids"],
            "a1_contract_id": result["a1_contract_id"], "roundtrip": True}


def render_morphology(words, functions=False):
    lines = []
    for index, word in enumerate(words):
        choices = []
        for path in word["paths"]:
            for surfaces in path["surfaces"]:
                surface = "|".join(s or "∅" for s in surfaces)
                if functions:
                    surface += "{" + path["root"] + ";" + path["root_pos"] + ";" + "+".join(path["events"]) + "}"
                if surface not in choices:
                    choices.append(surface)
        status = "tam" if word["complete"] else "eksik"
        lines.append(f"{index}:{word['raw']}[{status}]=" + (" / ".join(choices) or "aday yok"))
    return "\n".join(lines)


def render_roles(result):
    if not result["readings"]:
        return "durum=kapsam dışı"
    # Keep whole alternatives together: marginal unions can invent impossible combinations.
    rows = []
    for r in result["readings"]:
        values = [f"olay={r['event']}", f"varlık={r['item']}", f"görev={r['role']}",
                  f"veren={r['giver']}", f"alıcı={r['recipient']}", f"sahip={r['owner']}"]
        row = ";".join(values)
        if row not in rows:
            rows.append(row)
    return "durum=" + result["status"] + "\n" + "\nveya\n".join(sorted(rows))


def context_views(observation, resolver):
    words = observation["words"]
    semantics = resolver.resolve(words)
    segmented = "Kök/ek adayları (kesin çözüm değildir):\n" + render_morphology(words)
    functional = "İşlevli kök/ek adayları (kesin çözüm değildir):\n" + render_morphology(words, True)
    return {"C0": "", "C1": segmented, "C2": functional,
            "C3": functional + "\nİlişkiler:\n" + render_roles(semantics)}, semantics


def make_prompt(text, question, evidence):
    # References, split, family and template identifiers are intentionally absent.
    parts = ["Soruyu yalnız verilen cümleye göre kısa cevapla. Bilgi yoksa Belirtilmedi yaz; belirsizse olasılıkları koru.",
             "Cümle: " + text]
    if evidence:
        parts.append(evidence)
    parts.append("Soru: " + question)
    return "\n".join(parts)


def resolver_answer(semantics, field):
    names = {"speaker": "konuşan kişi", "addressee": "hitap edilen kişi", "third": "üçüncü kişi",
             "unstated": "Belirtilmedi", "break": "bozuldu", "go_missing": "kayboldu", "transfer": "verildi"}
    if not semantics["readings"]:
        return None
    values = {r[field] for r in semantics["readings"]}
    if None in values:
        return None
    # This is a diagnostic baseline, never a training target or input dependency.
    if values == {"addressee", "third"}:
        return "hitap edilen kişi veya üçüncü kişi"
    if len(values) != 1:
        return None
    value = next(iter(values))
    return names.get(value, value)

"""Prepare a labeled synthetic DEVELOPMENT pilot, without reading sealed evaluation data."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

from features import BASE, PROJECT, context_views, inventory, load_resolver, resolver_answer

SOURCE_RESOLVER = Path("V:/TurkTokenizer/Deneyler/P143-20261126/anlam.py")


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, data):
    with path.open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def synthetic_contexts():
    # Explicit author-supplied forms, not corrections to P21 or reference_v020.
    nouns = {
        "train": [("telefon", "telefonu", "telefonunu"), ("defter", "defteri", "defterini"),
                  ("kalem", "kalemi", "kalemini"), ("cüzdan", "cüzdanı", "cüzdanını")],
        "dev": [("anahtar", "anahtarı", "anahtarını"), ("kitap", "kitabı", "kitabını")]}
    recipients = {"train": [("Ece", "Ece'ye"), ("Ali", "Ali'ye")],
                  "dev": [("Ayşe", "Ayşe'ye"), ("Deniz", "Deniz'e")]}
    for split, entries in nouns.items():
        for noun, poss3, poss_acc in entries:
            for recipient, dative in recipients[split]:
                family = f"{noun}/{recipient}"
                for verb, giver in [("verdim", "konuşan kişi"), ("verdin", "hitap edilen kişi")]:
                    for owner_mode in ("senin", "onun", "ambiguous", "unstated"):
                        surface = poss3 if owner_mode == "unstated" else poss_acc
                        owner = {"senin": "hitap edilen kişi", "onun": "üçüncü kişi",
                                 "ambiguous": "hitap edilen kişi veya üçüncü kişi", "unstated": "Belirtilmedi"}[owner_mode]
                        prefix = {"senin": "Senin ", "onun": "Onun "}.get(owner_mode, "")
                        sentence = f"{prefix}{surface} {dative} {verb}."
                        sentence = sentence[0].upper() + sentence[1:]
                        questions = [("owner", "Verilen eşyanın sahibi kim?", owner),
                                     ("giver", "Eşyayı veren kim?", giver),
                                     ("recipient", "Eşya kime verildi?", recipient)]
                        yield dict(split=split, family=family, contrast=owner_mode + "/" + verb,
                                   text=sentence, questions=questions)
            # Separate family; all question/verb/ownership contrasts stay together.
            for action in ("bozuldu", "kayboldu"):
                for owner_mode in ("senin", "onun"):
                    poss2 = {"telefon": "telefonun", "defter": "defterin", "kalem": "kalemin",
                             "cüzdan": "cüzdanın", "anahtar": "anahtarın", "kitap": "kitabın"}[noun]
                    surface = poss2 if owner_mode == "senin" else poss3
                    sentence = f"{'Senin' if owner_mode == 'senin' else 'Onun'} {surface} {action}."
                    yield dict(split=split, family=noun + "/intransitive", contrast=owner_mode + "/" + action,
                               text=sentence, questions=[("owner", "Eşyanın sahibi kim?", "hitap edilen kişi" if owner_mode == "senin" else "üçüncü kişi"),
                                                        ("event", "Eşyaya ne oldu?", action)])


def normalized(text):
    return " ".join(text.replace("İ", "i").replace("I", "ı").lower().split())


def main():
    from turktokenizer import load_selected
    from stable_p21 import verify_lock, DIRECTORY
    target = BASE / "data"
    target.mkdir(exist_ok=True)
    if (target / "manifest.json").exists():
        raise SystemExit("Prepared data already exists; preserve it and use a new experiment version.")
    source = SOURCE_RESOLVER.read_bytes()
    snapshot = BASE / "p143_resolver.py"
    if snapshot.exists():
        assert snapshot.read_bytes() == source
    else:
        snapshot.write_bytes(source)
    tokenizer = load_selected()
    lock = verify_lock()
    resolver = load_resolver()
    start = time.perf_counter()
    observations, examples = [], []
    seen = set()
    for i, context in enumerate(synthetic_contexts()):
        assert context["text"] not in seen
        seen.add(context["text"])
        observation = inventory(tokenizer, context["text"])
        # Reference/questions never enter either call.
        views, semantics = context_views(observation, resolver)
        cid = f"p145-{i:04d}"
        observations.append(dict(id=cid, split=context["split"], family=context["family"],
                                 contrast=context["contrast"], observation=observation,
                                 views=views, semantics=semantics))
        for field, question, answer in context["questions"]:
            examples.append(dict(id=cid + "/" + field, context_id=cid, split=context["split"],
                                 family=context["family"], field=field, text=context["text"],
                                 question=question, answer=answer, evidence=views,
                                 resolver_prediction=resolver_answer(semantics, field),
                                 label_source="agent-authored-template-semantics", status="synthetic-development"))
        if (i + 1) % 10 == 0:
            print("contexts", i + 1, "seconds", round(time.perf_counter() - start, 1), flush=True)
    # All lexical families are kept in a single split. Existing sealed TEST is never opened.
    sets = {s: {normalized(r["text"]) for r in examples if r["split"] == s} for s in ("train", "dev")}
    families = {s: {r["family"] for r in examples if r["split"] == s} for s in ("train", "dev")}
    assert not sets["train"] & sets["dev"]
    assert not families["train"] & families["dev"]
    for split in ("train", "dev"):
        with (target / f"{split}.jsonl").open("x", encoding="utf8") as f:
            for row in examples:
                if row["split"] == split:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
    save(target / "observations.json", observations)
    stats = {}
    for split in ("train", "dev"):
        rows = [r for r in examples if r["split"] == split]
        stats[split] = {"examples": len(rows), "contexts": len(sets[split]), "families": len(families[split]),
                        "fields": dict(Counter(r["field"] for r in rows)),
                        "resolver_covered": sum(r["resolver_prediction"] is not None for r in rows),
                        "resolver_exact": sum(r["resolver_prediction"] == r["answer"] for r in rows)}
    verify_lock()
    manifest = {"status": "SYNTHETIC_DEVELOPMENT_ONLY", "stats": stats,
                "p21_lock_sha256": sha(DIRECTORY / "lock.json"), "a1_contract_id": lock["a1_contract_id"],
                "p21_verified_files": len(lock["files_sha256"]), "protocol_sha256": sha(BASE / "protocol.json"),
                "resolver_source": str(SOURCE_RESOLVER), "resolver_sha256": sha(snapshot),
                "source_sha256": {p.name: sha(p) for p in (Path(__file__), BASE / "features.py")},
                "files_sha256": {p.name: sha(p) for p in target.iterdir() if p.is_file()},
                "overlap": {"normalized_contexts": 0, "lexical_families": 0,
                            "template_structure_shared": True, "independent_test": False},
                "seconds": time.perf_counter() - start}
    save(target / "manifest.json", manifest)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

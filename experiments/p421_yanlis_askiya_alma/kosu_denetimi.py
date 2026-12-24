"""Yalnız P421'in tamamlanmış koşusunu ve bağlı geçmiş kayıtları okur."""
from hashlib import file_digest
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = HERE / "runs/20261217T205731343689Z"
PIN = "1cda516ccc06f6eeff41ad0f30e71a4c39f8c9ce5020caeb9721acff6ea79554"


def check(ok, name):
    if not ok:
        raise ValueError(name)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def write(file, obj):
    (HERE / file).write_bytes((json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode())


def verify():
    check(digest(RUN / "receipt.json") == PIN, "P421 koşu kimliği")
    prep = read(HERE / "preparation.json")
    receipt = read(RUN / "receipt.json")
    status = read(RUN / "status.json")
    check(status["state"] == "COMPLETE" and receipt["preparation"] == status["preparation"]
          == read(RUN / "run.json")["preparation"] == digest(HERE / "preparation.json"), "Hazırlık")
    for folder, items in [(ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, receipt["outputs"])]:
        for name, expected in items.items():
            check(digest(folder / name) == expected, name)
    result = read(RUN / "result.json")
    check(receipt["checks"] == len(result["checks"]) == 14, "Sayım denetimleri")
    return prep, result


def audit():
    prep, result = verify()
    texts = read(HERE / "metinler.json")
    with (RUN / "baglar.jsonl").open(encoding="utf8") as f:
        logs = list(map(json.loads, f))
    cases = {r["case"]: r for r in logs}
    check(len(logs) == 4 and cases.keys() == texts.keys(), "Dört metin")
    for case, row in cases.items():
        check(row["text"] == texts[case] and row["aligned"] and not row["gaps"], case)
        for u in row["units"]:
            check(row["text"][u["start"]:u["end"]] == u["raw"] and
                  u["search_complete"] and u["candidate_keys"], u["position"])

    records = read(RUN / "hedefler.json")
    specs = read(HERE / "beklentiler.json")
    check(len(specs) == len(records) == 5, "Beklenti sayısı")
    summary = {}
    for spec, row in zip(specs, records):
        check(all(row[k] == v for k, v in spec.items()), spec["phrase"])
        tag = row["case"] if row["positive"] else "D_near"
        case = cases[row["case"]]
        owner, head = (case["units"][spec[k]] for k in ("owner", "head"))
        pair = [owner["position"], head["position"]]
        edge, = [e for e in case["edges"] if [e["owner"], e["head"]] == pair]
        old, mid, last = edge["p418"], edge["p419"], edge["p420"]
        check(pair == row["address"] and row["pairs"] == old["support_pairs"] and row["pairs"], tag)
        check(all(a in owner["candidate_keys"] and b in head["candidate_keys"]
                  for a, b in row["pairs"]), tag + " adayları")
        check(mid["modes"]["RF"]["state"] == row["rf"] and last["modes"] == row["modes"], tag)
        check(not last["applied"] and not last["evidence"], tag + " uygulanmadı")
        decision = last["modes"]["TK"]
        projection = edge["p416_if_link"]
        matches = (any(a in projection["owner"]["joint_compatible"] and b in projection["head"]["joint_compatible"]
                       for a, b in row["pairs"]) if projection else None)
        check(matches == row["projected"], tag + " P416")
        summary[tag] = dict(phrase=spec["phrase"], positive=spec["positive"], address=pair,
                            pairs=row["pairs"], p418=old["state"], p419=row["rf"],
                            p416_pair=matches, p420=decision, eligible=row["eligible"],
                            false_deferral=row["false_deferral"])
    check(len(summary) == 5, "Tekil denetimler")
    positives = {k: v for k, v in summary.items() if v["positive"]}
    eligible = [k for k, v in positives.items() if v["p419"] == "hypothesis"]
    lost = [k for k in eligible if positives[k]["p420"]["state"] == "defer"]
    kept = [k for k in eligible if positives[k]["p420"]["state"] == "hypothesis"]
    tk = result["modes"]["TK"]
    check(tk["eligible"] == len(eligible) == 3 and tk["lost"] == lost == ["A"]
          and tk["kept"] == kept == ["B", "C"], "Yanlış askıya alma paydası")
    a, b, c = (cases[x]["edges"][0] for x in "ABC")
    check(summary["A"]["pairs"] == summary["B"]["pairs"] and
          a["p420"]["pos"]["bare"] == b["p420"]["pos"]["bare"] and
          a["p420"]["pos"]["compound"] and not b["p420"]["pos"]["compound"], "Bitişiklik")
    head_check = c["p416_if_link"]["head"]
    check(head_check["reasons"] == ["K04.2"] and not summary["C"]["p416_pair"], "K04.2")
    book = read(HERE.parent / "p416_ortak_morfolojik_kurallar_archive/kurallar.json")["rules"]
    rules = {r["id"]: r["branches"][1] for r in book if r["id"] in ("K03", "K04")}
    check("POSS_1_SING" in rules["K03"]["match"]["any"] and
          set(rules["K04"]["match"]["any"]) == {"POSS_3_SING", "POSS_3_PLUR"}, "Kişi kısıtı")
    near, = [edge for edge in cases["D"]["edges"] if edge["head"] == summary["D_near"]["address"][1]]
    traces = near["p420"]["person"]
    check(summary["D_near"]["p420"]["reasons"] == ["personal_subject"]
          and summary["D"]["p419"] == summary["D"]["p420"]["state"] == "blocked"
          and len(traces) == 2 and all(v["alternative"] in summary["D"]["pairs"]
                                      and v["verbal_person"] == "POSS_1_SING" for v in traces), "Uzak baş")
    prior = HERE.parent / "p420_tamlayan_turu_kisi/runs" / prep["source_run"] / "baglar.jsonl"
    check(prior.relative_to(ROOT).as_posix() in prep["sources"], "P420 bağlantısı")
    with prior.open(encoding="utf8") as f:
        control, = [e for s in map(json.loads, f) for e in s["edges"] if e["head"] == "2.1.2004/11"]
    check(control["modes"]["TK"]["reasons"] == summary["A"]["p420"]["reasons"] ==
          ["bare_compound"], "P420 karşı örneği")
    write("kosu_incelemesi.json", dict(phase="P421", run=RUN.name, agent_draft=True,
          independent_evaluation=False, rerun=False, applied=False, cases=summary,
          eligible=eligible, false_deferrals=lost, kept=kept, earlier_blocked=["D"],
          kept_with_conditional_path=[k for k in kept if summary[k]["p416_pair"]],
          c_projection=head_check, d_traces=traces, previous_control=control["phrase"]))
    write("kosu_inceleme_makbuzu.json", dict(phase="P421", run=RUN.name, receipt_sha256=PIN,
          rerun=False, preparation_sha256=digest(HERE / "preparation.json"),
          outputs={p: digest(HERE / p) for p in ("KOSU-INCELEMESI.md", "kosu_incelemesi.json", "kosu_denetimi.py")}))
    print("P421 kayıt denetimi", eligible, lost, kept)


if __name__ == "__main__":
    audit()

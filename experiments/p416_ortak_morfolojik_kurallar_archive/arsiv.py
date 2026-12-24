"""P416'nın sabit arşivini kur ve doğrula. Model ve test verisi yüklenmez."""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
P415 = ROOT / "experiments/p415_tanimlama_ikinci_inceleme_archive"
PREVIOUS = "f7c3196866aaa07a38279f5d798e8f6dc937a8e05c48ae01964ebacebddb46c2"
PHASE = "P416"
SOURCES, OUTPUTS = {}, {}
NAMES = {
    340: "ken_joint", 355: "raw_forms", 391: "bolumu_bolumunu_sentez",
    398: "bolumu_kismi_sentez", 405: "tanimlama_desen_kontrolu",
    410: "duzenleyicinde_desen_kontrolu", 411: "yoneticisi_desen_kontrolu",
    412: "ekran_okuyucusu_desen_kontrolu", 413: "madan_meden_kararlari",
    414: "cati_sayi_kapsam", 415: "tanimlama_ikinci_inceleme",
}
BASE = dict(phase=PHASE, archive_only=True, agent_draft=True, development_only=True,
            independent_human_review=False, production_changed=False, source_changes=0,
            training_applied=False, applied=False)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def rel(p):
    return p.relative_to(ROOT).as_posix()


def text(p):
    return p.read_text(encoding="utf-8-sig")


def pin(p, expected=None):
    if rel(p) not in SOURCES:
        SOURCES[rel(p)] = digest(p)
    if expected is not None:
        assert SOURCES[rel(p)] == expected, rel(p)
    return p


def prior(n, filename):
    folder = ROOT / "experiments" / f"p{n}_{NAMES[n]}_archive"
    rc = pin(folder / "receipt.json", PREVIOUS if n == 415 else None)
    receipt = json.loads(text(rc))
    path = folder / filename
    return pin(path, receipt["output_sha256"][rel(path)])


def source(n, name):
    return json.loads(text(prior(n, name + ".json")))


def index(rows):
    items = {row["position"]: row for row in rows}
    assert len(items) == len(rows)
    return items


def as_json(data, pretty=False):
    return json.dumps(data, ensure_ascii=False, indent=2 if pretty else None,
                      separators=None if pretty else (",", ":"))


def write(filename, value, check):
    f = HERE / filename
    content = value if isinstance(value, str) else as_json(value, True)
    content = content.rstrip() + "\n"
    if not check and not f.exists():
        with f.open("x", encoding="utf8", newline="\n") as out:
            out.write(content)
    assert text(f) == content, f.name
    if filename != "receipt.json":
        OUTPUTS[rel(f)] = digest(f)


def controls(plan, rows):
    spell = plan["spelling_hypotheses"]
    gaps = plan["existing_candidate_gaps"]
    proof = source(411, "aday_kaniti")
    former = index(source(411, "inceleme")["rows"])
    by_id = index(proof["rows"])
    assert spell == source(355, "yazim")["rows"]
    assert spell[:1] == source(410, "yazim")["rows"]
    assert len(index(spell)) == 3 and len(gaps) == len(set(gaps)) == 52
    assert set(gaps) == set(by_id) == set(former) == set(proof["cached_empty"]) == set(proof["previous_gap_ids"])
    assert set(gaps).isdisjoint(index(spell))
    x = source(412, "aday_kaniti")["rows"]
    assert len(x) == 2 and set(index(x)) == set(plan["root_gaps_compared"])
    assert all(t["coverage"] == "ROOT_GAP" and t["candidate_count"] == 1 for t in x)
    diff = set(plan["root_differences_within_gaps"])
    assert len(diff) == 31 and diff < set(gaps)
    assert not (set(index(x)) & (set(gaps) | set(index(spell))))
    changes, missing = [], []
    for z in spell:
        key = z["position"]
        raw, target, edit = z["raw"], z["preferred_spelling"], z["edit"]
        assert not z["applied"] and rows[key][3] == raw
        i, j = edit["span"]
        assert raw[i:j] == edit["removed"] and raw[:i] + edit["inserted"] + raw[j:] == target
        a, b = edit["reverse_span"]
        assert target[:a] + edit["reverse_insert"] + target[b:] == raw
        start, stop = edit["sentence_span"]
        assert rows[key][5][start-i: start-i+len(raw)] == raw
        assert (stop-start) == (j-i)
        assert all(k in rows for k in z["direct_support"])
        changes.append(dict(z, archive_source=rows[key][0], card_ids=rows[key][8],
                            text=rows[key][5], score_eligible=False, group="yazim"))
    native = {t["word"]: t for t in proof["prior_cache_evidence"]["records"]}
    for k in gaps:
        p, z = by_id[k], former[k]
        c = native[p["raw"]]
        assert p["raw"] == rows[k][3] and z["text"] == rows[k][5]
        assert p["coverage"] == "NO_NATIVE_PATH" and p["search_complete"]
        assert p["native_analyses"] == p["candidate_count"] == p["cached_final_paths"] == 0
        assert c["paths"] == c["native_analyses"] == 0 and c["line"] == p["cache_line"]
        assert not p["keys"] and not p["applied"] and not p["selector_error_counted"]
        missing.append(dict(p, archive_source=rows[k][0], text=rows[k][5], case=z["case"],
                            name=z["name"], root_difference=k in diff, group="aday_eksigi",
                            score_eligible=False, card_ids=rows[k][8]))
    assert Counter(z["case"] for z in missing) == {"CASE_ACC":31, "CASE_LOC":12, "CASE_GEN":9}
    return changes, missing, x


def catalogue(cards, paths, blocked):
    with (HERE / "kart_esleme.tsv").open(encoding="utf-8-sig", newline="") as f:
        mapping = list(csv.DictReader(f, delimiter="\t"))
    assert len(mapping) == len(cards) == 1315
    rule_ids = set(paths)
    assert rule_ids == {f"K{i:02}" for i in range(1,20)} | {f"G{i:02}" for i in range(1,6)}
    result = {}
    for n, t in enumerate(mapping, 1):
        key, primary = t["card_id"], t["primary"]
        related = [] if t["links"] == "-" else t["links"].split()
        assert key == f"D{n:02}" and primary in rule_ids
        assert primary not in related and set(related) <= rule_ids and len(set(related)) == len(related)
        card = cards[key]
        assert t["title"] == card["title"] and all(card[x] for x in ("observation", "transfer", "limit"))
        positions = set(card["positions"])
        assert len(positions) == len(card["positions"]) and positions
        kept = positions - blocked
        role = "control_only" if not kept else ("history" if primary=="G05" else
                "audit" if primary.startswith("G") else "language")
        result[key] = dict(card_id=key, title=t["title"], primary=primary, links=related,
                           role=role, scope=len(positions), non_control=len(kept),
                           excluded=sorted(positions & blocked), archive="ARSIV.html#" + key)
    for rid, r in paths.items():
        assert all(rid in [result[c]["primary"], *result[c]["links"]] for c in r["anchors"])
        for branch in r["branches"]:
            assert branch["requires"] and len(set(branch["requires"])) == len(branch["requires"])
            assert set(branch["match"]) <= {"has","any","none","seq","root","final"}
            assert all(v and all(v) for v in branch["match"].values())
            assert not set(branch["match"].get("none", [])) & set(branch["match"].get("has", []))
    assert {a["primary"] for a in result.values()} == rule_ids
    return result

def precedents(blocked):
    # This is reconciliation of prior decisions, never predictions on the corpus.
    audits = []
    def reviewed(n):
        return index(source(n, "inceleme")["rows"])
    def events(z):
        return tuple(e[0] for e in json.loads(z["preferred_key"])[2])
    def add(label, rule, stages, items, grouping):
        assert not set(items) & blocked
        audits.append(dict(title=label, family=rule, phases=stages, positions=list(items),
                           total=len(items), counts=dict(Counter(grouping(z) for z in items.values()))))
    a = reviewed(340)
    assert len(a) == 139 and set(a) & blocked == {"2.1.6106/8"}
    del a["2.1.6106/8"]
    assert all(events(t)==("TAM_AOR","CONV_KEN") for t in a.values())
    add("-ken · yazım adresi ayrıldı", "K12", [340], a, lambda t: "TAM_AOR + CONV_KEN")
    b, c = reviewed(391), reviewed(398)
    assert (len(b), len(c), len(set(b)&set(c))) == (79,75,53)
    assert all(b[k]["preferred_key"] == c[k]["preferred_key"] for k in set(b)&set(c))
    union = {**b, **c}
    assert Counter(events(z) for z in union.values()) == {
        ("POSS_3_SING",):53, ("CASE_ACC",):22, ("POSS_3_SING","CASE_ACC"):26}
    add("Bölüm ve kısım · 53 ortak adres bir kez", "K04", [391,398], union,
        lambda z:" + ".join(events(z)))
    e, f = reviewed(405), reviewed(415)
    assert {k for k,z in e.items() if z["action"]=="review_again"} == set(f)
    assert len(e) == 6 and len(f) == 2
    current = {**e, **f}
    assert all(events(z)==("VN_MA",) for z in current.values())
    add("Tanımlama · iki ikinci okuma tekilleştirildi", "K08", [405,415], current,
        lambda z:"P415 ikinci okuma" if z["position"] in f else "P405 önceki öneri")
    m = reviewed(413)
    assert Counter(events(z) for z in m.values()).total() == 10
    assert sum(events(z)[-2:]==("VN_MA","CASE_ABL") for z in m.values()) == 9
    add("Zaman ve koşul", "K13", [413], m, lambda z:" + ".join(events(z)[-2:]))
    d = reviewed(414)
    assert len(d)==3 and d["1.15.155/16"]["technical_path_only"]
    add("Çatı, sayı ve kapsam", "G03", [414], d, lambda z:z["reading"])
    return audits


def prepare():
    assert __debug__, "Doğrulama için Python -O kullanma."
    prior(415,"SONUC.md")
    pin(ROOT / "README-STABLE.md")
    pin(ROOT / "DEVAM-NOKTASI-P415.md", json.loads(text(P415/"receipt.json"))["output_sha256"]["DEVAM-NOKTASI-P415.md"])
    old = source(415,"summary")
    lock = json.loads(text(pin(ROOT / "releases/p21-stable/lock.json",
        json.loads(text(P415/"receipt.json"))["source_sha256"]["releases/p21-stable/lock.json"])))
    assert lock["a1_contract_id"] == old["a1_contract_id"] and lock["vocabulary_size"] == 345127
    plan = source(415, "plan")
    assert not plan["positions"] and not old["remaining_total"] and plan["completed_count"] == 15
    archive = json.loads(text(prior(415,"ARSIV.html")).split('id="data">',1)[1].split("</script>",1)[0])
    cards = {c["id"]:c for c in archive["cards"]}
    rows = {v[2]:v for v in archive["rows"]}
    assert len(cards) == len(archive["cards"]) == old["card_count"] == 1315
    assert len(rows) == len(archive["rows"]) == old["combined"] == 81643
    changes, missing, root = controls(plan["p416"], rows)
    blocked = set(index(changes)) | set(index(missing))
    assert len(blocked) == 55
    rules = json.loads(text(HERE / "kurallar.json"))["rules"]
    paths = {z["id"]:z for z in rules}
    assert len(rules)==len(paths)==24
    mapping = catalogue(cards, paths, blocked)
    back = defaultdict(set)
    for key,c in cards.items():
        for k in c["positions"]:
            back[k].add(key)
    assert back.keys() <= rows.keys() and blocked <= back.keys()
    assert all(back.get(k,set()) == set(v[8]) for k,v in rows.items())
    scope = set(back)
    groups = []
    for code,z in paths.items():
        primary = [c for c,t in mapping.items() if t["primary"]==code]
        secondary = [c for c,t in mapping.items() if code in t["links"]]
        scope_set = set().union(*(cards[k]["positions"] for k in primary+secondary))
        groups.append(dict(id=code,title=z["title"],primary=primary,related=secondary,
                           address_count=len(scope_set-blocked),controls=sorted(scope_set & blocked)))
    audits = precedents(blocked)
    assert all(set(a["positions"]) <= scope-blocked for a in audits)
    counters = {x:sum(1 for z in mapping.values() if z["role"]==x)
                for x in ["language","audit","history","control_only"]}
    counts = dict(card_count=len(cards), linked_addresses=len(scope), archive_rows=len(rows),
                  memberships=sum(len(x) for x in back.values()), no_card=len(rows)-len(scope),
                  repeated_addresses=sum(len(q)>1 for q in back.values()),
                  outside_controls=len(scope-blocked), spelling=len(changes), gaps=len(missing),
                  language_families=19, audit_families=5, roles=counters,
                  branches=sum(len(r["branches"])for r in rules),
                  control_only_cards=sum(not x["non_control"] for x in mapping.values()))
    assert sum(counters.values())==1315 and (counts["memberships"],len(scope),len(scope-blocked))==(162083,67629,67574)
    return old, plan, cards, mapping, groups, paths, changes, missing, root, back, blocked, rows, audits, counts

def build(check):
    old, plan, cards, mapping, groups, paths, changes, missing, root, back, blocked, rows, audits, counts = prepare()
    base = dict(BASE, a1_contract_id=old["a1_contract_id"])
    def emit(name, **data):
        write(name+".json", {**base, **data}, check)
    emit("kontrol_yazim", group="yazim", count=3, rows=changes, score_eligible=False)
    emit("kontrol_aday_eksigi", group="aday_eksigi", count=52, rows=missing, score_eligible=False,
         by_case=dict(Counter(x["case"] for x in missing)), root_differences_inside=31,
         excluded_root_gaps=list(index(root)))
    emit("dayanak", rows=audits, overlapping_counts_not_additive=True)
    emit("aileler", rows=groups, counts=counts)
    emit("kartlar", rows=list(mapping.values()), prior_archive=rel(P415/"ARSIV.html"))
    clean = [dict(card_id=k, role=m["role"], primary=m["primary"], links=m["links"],
                  positions=[p for p in cards[k]["positions"] if p not in blocked])
             for k,m in mapping.items()]
    assert all(not (set(z["positions"]) & blocked) for z in clean)
    assert set().union(*(z["positions"] for z in clean)) == set(back)-blocked
    write("kontrol_disi.jsonl", "\n".join(map(as_json, clean)), check)
    control_ids = {}
    display = {}
    for tag, group in [("Y",changes),("A",missing)]:
        for i,row in enumerate(group,1):
            key = f"{tag}{i:02}"
            control_ids[row["position"]] = key
            if tag=="Y":
                title = row["raw"] + " → " + row["preferred_spelling"]
                msg = "Özgün yazım korundu. " + row["boundary_basis"]
            else:
                title = row["name"] + " · " + row["case"]
                msg = "NO_NATIVE_PATH · İlk çözümleme ve son aday sayısı sıfır. " + (
                    "31 kök farkından biri." if row["root_difference"] else "Kök farkı kaydedilmemiş.")
            display[key] = dict(id=key,title=title,position=row["position"],text=row["text"],
                                info=msg,cards=row["card_ids"])
    def membership(k, m):
        c = cards[k]
        extra = {n:c[n] for n in ["question","observation","layer","limit","transfer"]}
        return dict(m, **extra, controls=[control_ids[t] for t in m["excluded"]])
    payload = dict(items={**paths, **{k:membership(k,m) for k,m in mapping.items()}, **display},
                   groups={g["id"]:g for g in groups})
    script_data = as_json(payload).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = text(HERE/"sablon.html")
    assert template.count("__PAYLOAD__")==1
    html = template.replace("__PRIOR__", "../"+P415.name+"/ARSIV.html").replace("__PAYLOAD__",script_data)
    write("ARSIV.html", html, check)
    book = ["# P416 · Ortak morfolojik kurallar", "",
        "[Etkileşimli arşiv](ARSIV.html) · [Sözleşme](SOZLESME.md) · [Eşleme tablosu](kart_esleme.tsv) · [Kontrol grupları](KONTROLLER.md)", "",
        "Her kartın bir ana başlığı var. İlgili bağlantılar örtüşebilir. Sayılar kartların düzenini gösteriyor. Her örnek bir kuralı doğrulamayabilir. Karşı örnekler ve eski inceleme planları da izlenebilir.", "",
        "| Başlık | Ana kart | İlgili kart | Kontrol dışı farklı adres |","|---|---:|---:|---:|"]
    for g in groups:
        key=g["id"]
        book.append(f"| [{key} · {g['title']}](ARSIV.html#{key}) | {len(g['primary'])} | {len(g['related'])} | {g['address_count']} |")
    for z in paths.values():
        k = z["id"]
        book.extend(["", f"## [{k} · {z['title']}](ARSIV.html#{k})", "", "**"+z["question"]+"**", "",
            z["principle"], "", z["contrast"], "", z["abstain"], "",
            " · ".join(f"[{j}](ARSIV.html#{j})" for j in z["anchors"])])
        if z["branches"]:
            book.extend(["","| Okuma | Birlikte gereken bağlam işaretleri | Aday koşulu |","|---|---|---|"])
            for i,b in enumerate(z["branches"],1):
                test=" · ".join("`"+op+"="+",".join(v)+"`" for op,v in b["match"].items())
                flags=" + ".join("`"+x+"`" for x in b["requires"])
                book.append(f"| {k}.{i} {b['interpretation']} | {flags} | {test or 'Yalnız ilişki'} |")
    write("KURALLAR.md","\n".join(book),check)
    report = ["# P416 · Ayrı tutulan 55 adres", "",
        "[Sonuç](SONUC.md) · [Üç yazım önerisi](kontrol_yazim.json) · [52 eski eksiklik](kontrol_aday_eksigi.json)", "",
        "İki grup konum kimliğiyle ayrılır. Aynı yazımdaki başka bir konum bu nedenle dışarıda kalmaz. Kontroller özgün arşivde görünür kalır ve kontrol dışı bağlantılara girmez.", "",
        "## Yazım önerileri", "", "| Adres | Ham biçim | Öneri | İşlem |","|---|---|---|---|"]
    for z in changes:
        k=z["position"]
        report.append(f"| [{k}](ARSIV.html#{control_ids[k]}) | {z['raw']} | {z['preferred_spelling']} | Uygulanmadı |")
    report.extend(["","## Eski aday eksiklikleri","",
        "P411’deki 52 Yöneticisi biçiminde ilk çözümleme ve son aday listeleri boş. Aralarındaki 31 kök farkı bu grubun alt kümesi. İki Okuyucusu’nun konumunda birer aday var ve ROOT_GAP kaydı ayrı. P414’teki çatı yorumu da bu gruba eklenmedi.", "",
        "| Adres | Ad | Yazım | Dış hâl | Kök farkı |","|---|---|---|---|---|"])
    for z in missing:
        k=z["position"]
        report.append(f"| [{k}](ARSIV.html#{control_ids[k]}) | {z['name']} | {z['raw']} | {z['case']} | {'Var' if z['root_difference'] else 'Yok'} |")
    isolated=[k for k,m in mapping.items() if not m["non_control"]]
    report.extend(["","## Yalnız kontrol içeren kartlar","",
        " · ".join(f"[{k}](ARSIV.html#{k})" for k in isolated),"",
        "Bu sekiz kartın kontrol dışı adres listesi boş. Karışık kartların yalnız ayrılmış adresleri çıkarıldı."])
    write("KONTROLLER.md","\n".join(report),check)
    emit("summary", status="SYNTHESIS_COMPLETE", **counts, combined=len(rows), prior_rows=len(rows),
         remaining_total=0, completed_plan=plan["completed"], prior_p415_summary=rel(P415/"summary.json"),
         independent_evaluation=False, automatic_rule=False, training_ready=False,
         open_work=old["open_work"], next_review=[], next_context=[], next_synthesis=[],
         new_train_reviews=[], proposed_train_changes=[], models_changed=False, new_selector_errors_counted=0,
         controls=dict(spelling=list(index(changes)),no_native_path=list(index(missing))),
         control_only_cards_ids=isolated, control_groups_disjoint=True, inherited_source_unchanged=True)
    emit("siradaki", mode="proposal_only", next_review=[], next_context=[], next_synthesis=[],
         next_train=[], next_main=[], next_inner=[], next_control=[],
         suggestion="P417 için öneri, elle tanımlanan bağlam işaretlerinin hangilerinin ham metin ve P21 adaylarından üretilebildiğini belirlemek. Kaynak etiketi, adres veya model kararı kullanma.",
         controls=["kontrol_yazim.json","kontrol_aday_eksigi.json"])
    for filename in ["arsiv.py","ortak.py","kurallar.json","sablon.html","kart_esleme.tsv","SONUC.md","SOZLESME.md","KAYNAKLAR.md"]:
        path = HERE/filename
        if path.suffix==".py":
            ast.parse(text(path))
        OUTPUTS[rel(path)] = digest(path)
    resume = ROOT/"DEVAM-NOKTASI-P416.md"
    OUTPUTS[rel(resume)] = digest(resume)
    import re
    for name in OUTPUTS:
        path = ROOT/name
        if path.suffix != ".md":
            continue
        for url in re.findall(r"\]\(([^)]+)\)",text(path)):
            target, _, anchor = url.partition("#")
            dest = (path.parent/target).resolve()
            if anchor and dest == HERE/"ARSIV.html":
                assert anchor in payload["items"], url
            assert dest == HERE/"receipt.json" or dest.is_file(), dest
    receipt = dict(base, status="SYNTHESIS_COMPLETE", prior_receipt=PREVIOUS,
                   source_sha256=SOURCES, output_sha256=OUTPUTS, experiment_started=False,
                   sealed_test_used=False, model_training=False, score_replay=False,
                   reference_changes=0, new_selector_errors_counted=0, validation=counts,
                   next_review=[], next_synthesis=[], remaining_total=0)
    write("receipt.json",receipt,check)
    print(as_json(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="P416 statik arşiv denetimi")
    parser.add_argument("--check",action="store_true",help="Yazmadan doğrula")
    build(parser.parse_args().check)

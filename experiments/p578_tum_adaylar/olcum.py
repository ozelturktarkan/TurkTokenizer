"""Kapanmış izleri puanla. Dört grup sadece burada, ölçüm sırasında açılır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from .hazirla import prev, RUN, PROTECT, GROUPS, read, rows, stream, require
from .izler import seal, signature, batches, views
from .kural import ARMS, difference, path

UNCHANGED = "aynı"
FIELDS = ("address", "panel", "raw", "context", "reference", "a1", "subset", "shadow_hit",
          "previous", "P185_state", "p571_state", "bucket", "ek_state", "ek_choice", "ek_ids",
          "ek_effect", "phrase_id", "head", "has_pair", "alternative")


def source_groups(saved):
    review = read(prev.HERE / "kosu_incelemesi.json")
    focus = {x["address"]: x["group"] for x in review["remaining_248"]}
    require(len(review["remaining_248"]) == len(focus) == 248 and Counter(focus.values()) == GROUPS,
            "P577 dört grup")
    require(focus.keys() == {a for a, v in saved.items() if v["bucket"] == "yeni seçim kanıtı gerekli"},
            "P577 inceleme adresleri")
    for a, group in focus.items():
        x = saved[a]
        require(x["ek_state"] == "wrong" and x["a1"] == "present"
                and difference(path(x["ek_choice"]), path(x["reference"])) == group, a + " ilk fark")
    return focus


def effect(base, current):
    if snapshot(base) == snapshot(current):
        return UNCHANGED
    return {("wrong","correct"): "kazanım", ("correct","wrong"): "kayıp",
            ("wrong","wrong"): "farklı yanlış"}.get((base["state"],current["state"]), "diğer değişim")


def details(row, d, web_ids, candidates):
    choices = d["choices"]
    key = row["reference"]
    by_key = {v["key"]: v for v in choices}
    require(len(by_key) == len(choices) and key in by_key and d["key"] == row["ek_choice"],
            row["address"] + " kaynak adayı")
    gold = by_key[key]
    physical = gold["paths"]
    rank = 1 + sum(x["grade"] > gold["grade"] for x in choices)
    ties = sum(x["grade"] == gold["grade"] for x in choices)
    alias = d["base_ids"] in physical
    supported = bool(physical) and (web_ids is None or web_ids in physical)
    row.update(ref_grade=gold["grade"], ref_rank=rank, ref_ties=ties, ref_reason=gold["reason"],
               ref_train=gold["train"], ref_physical=len(physical), ref_supported=supported,
               ref_same_ids=alias, ref_unique_top=rank == 1 and ties == 1)
    for v in choices:
        candidates.append(dict(address=row["address"], group=row["group"], raw=row["raw"],
            key=v["key"], selected=v["key"] == d["key"], reference=v["key"] == key,
            grade=v["grade"], rank=1+sum(x["grade"] > v["grade"] for x in choices),
            reason=v["reason"], difference=v["difference"], train=v["train"],
            physical_ids=v["paths"], native=v["native"], unencodable=v["unencodable"],
            same_ids=d["base_ids"] in v["paths"],
            dar=v["key"] == row["dar_choice"], genis=v["key"] == row["genis_choice"]))


def measure(out, tag, data, tick, candidates, audit):
    require(read(out / "iz_makbuzu.json") == seal(out, tag), "P578 kapalı izler")
    saved = {x["address"]: x for x in rows(RUN / "kararlar.tsv.gz")}
    require(len(saved) == 28450, "P577 adresleri")
    focus = source_groups(saved)
    refs = {"DEV": dev_reference(), "P225": web_reference()[0]}
    logs = stream(out / "izler.jsonl.gz")
    last = None
    for panel, doc, base, _ in batches(data):
        if panel != last:
            tick(panel + " · tam kaynak, bütün adaylar ve eski seçimler")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((line["panel"], line["sentence"]) == (panel, sid), sid + " iz sırası")
        trace = line["trace"]
        require(trace.keys() == {str(i) for i,s in enumerate(base) if s["route"] == "MORPH"},
                sid + " kabul kapsamı")
        outputs = views(base, trace)
        require({k:signature(v) for k,v in outputs.items()} == line["hashes"], sid + " kapalı diziler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel == "P225" else {}
        lookup = {}
        for j,d in trace.items():
            s = base[int(j)]
            require((s["start"],s["end"],s["chosen"],s["ids"]) == (d["start"],d["end"],d["key"],d["base_ids"])
                    and sorted(x["key"] for x in d["choices"]) == s["keys"], sid + " tüm anahtarlar")
            audit["accepted_units"] += 1
            audit["canonical"] += len(d["choices"])
            audit["native"] += sum(v["native"] for v in d["choices"])
            audit["unencodable"] += sum(v["unencodable"] for v in d["choices"])
            audit["protected"] += int(d["protected"])
            lookup[d["start"],d["end"]] = d
        require(len(lookup) == len(trace), sid + " tekil kararlar")
        for w in refs[panel].pop(sid):
            loc = w["start"], w["end"]
            a = address(panel, sid, *loc)
            old = saved.pop(a)
            d = lookup.pop(loc, None)
            states = {k:dev_one(w, v, k) if panel == "DEV" else web_one(w, v, compact[k], k)[0]
                      for k,v in outputs.items()}
            state, _, choice, ids, _ = snapshot(states["ek"])
            require((w["raw"], panel, state, choice, ids) ==
                    (old["raw"], old["panel"], old["ek_state"], old["ek_choice"], old["ek_ids"]),
                    a + " P577 ana kol")
            row = {k:old[k] for k in FIELDS}
            group = focus.pop(a, "")
            row.update(p577_target=old["target"], target=bool(group), group=group,
                       candidates=len(d["choices"]) if d else 0, base_grade=d["base_grade"] if d else "",
                       top_grade=d["grade"] if d else "", top_ties=d["tied"] if d else "",
                       why=d["why"] if d else "", ref_grade="", ref_rank="", ref_ties="", ref_reason="",
                       ref_train="", ref_physical="", ref_supported="", ref_same_ids="", ref_unique_top="")
            for k in ARMS:
                current = states[k]
                st, _, key, code, _ = snapshot(current)
                result = effect(states["ek"], current)
                if d:
                    require((result != UNCHANGED) == (k in d["arms"]), a + " " + k + " karar izi")
                    if k in d["arms"]:
                        require(current["route"] == states["ek"]["route"] == "MORPH"
                                and current["ids"] == d["ids"] != d["base_ids"] and key == d["alt"],
                                a + " fiziksel seçim")
                row.update({k+"_state":st, k+"_choice":key, k+"_ids":code, k+"_effect":result})
            if group:
                require(d is not None, a + " kabul ve aday eşlemesi")
                details(row, d, w["full_ids"] if panel == "P225" else None, candidates)
            yield row
        for v in lookup.values():
            for k in v["arms"]:
                audit[k+"_unaligned"] += 1
    require(not saved and not focus and not any(refs.values()) and next(logs, None) is None, "P578 kapsamı")


def groups(rr):
    g = dict(correct=[r for r in rr if r["ek_state"] == "correct"],
             blocks=[r for r in rr if r["P185_state"] == "wrong" and r["ek_state"] == "bpe"],
             history=[r for r in rr if r["subset"] in ("original","additional") and r["shadow_hit"] == "True"],
             prior35=[r for r in rr if r["bucket"] == "doğrulanmış rakip" and r["ek_state"] == "correct"],
             last7=[r for r in rr if r["ek_effect"] == "kazanım"],
             repeats=[r for r in rr if r["phrase_id"]],
             remaining7=[r for r in rr if r["bucket"] == "doğrulanmış rakip" and r["ek_state"] == "wrong"],
             gaps=[r for r in rr if r["bucket"] in ("parçacık","diğer eksik")],
             old46=[r for r in rr if r["previous"] == "gained"], recovered42=[r for r in rr if r["previous"] == "lost"])
    require({k:len(v) for k,v in g.items()} == PROTECT, "P578 koruma grupları")
    require(Counter(r["ek_state"] for r in g["history"]) == {"correct":484, "bpe":5}, "489 tarihsel konum")
    return g


def breakdown(focus):
    records = []
    for group, size in GROUPS.items():
        items = [r for r in focus if r["group"] == group]
        require(len(items) == size, group + " büyüklüğü")
        v = dict(group=group, positions=size, candidates=sum(r["candidates"] for r in items),
                 physical=sum(r["ref_supported"] for r in items),
                 same_ids=sum(r["ref_same_ids"] for r in items),
                 unique_top=sum(r["ref_unique_top"] for r in items),
                 tied_top=sum(r["ref_rank"] == 1 and r["ref_ties"] > 1 for r in items),
                 behind=sum(r["ref_rank"] > 1 for r in items))
        for k in ARMS:
            counts = Counter(r[k+"_effect"] for r in items)
            v[k+"_won"] = counts["kazanım"]
            v[k+"_wrong"] = counts["farklı yanlış"]
            v[k+"_same"] = counts[UNCHANGED]
            require(sum(v[k+s] for s in ("_won","_wrong","_same")) == size, k + " " + group)
        records.append(v)
    return records


def summarize(rr, guards, audit, arm):
    col = arm + "_effect"
    delta = [r for r in rr if r[col] != UNCHANGED]
    counts = Counter(r[col] for r in delta)
    kept = {k:sum(r[col] == UNCHANGED for r in group) for k,group in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    unaligned = audit[arm+"_unaligned"]
    target = sum(r["target"] and r[col] == "kazanım" for r in delta)
    outside = sum(not r["target"] for r in delta)
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in delta if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in delta if r["panel"]==p)) for p in ("DEV","P225")}
    require(totals["correct"] == 22056 + counts["kazanım"] - counts["kayıp"] and
            totals["wrong"] == 353 - counts["kazanım"] + counts["kayıp"] and
            (totals["bpe"],totals["unknown"],totals["split"]) == (4634,1297,110), arm + " toplamlar")
    return dict(totals=dict(totals), kept=kept, panels=panels, gains=counts["kazanım"], losses=counts["kayıp"],
                target_gains=target, remaining=248-target, other_wrong=counts["farklı yanlış"],
                other=counts["diğer değişim"], outside=outside, unaligned=unaligned,
                preservation=(kept == PROTECT and not outside and not counts["farklı yanlış"]
                              and not counts["diğer değişim"] and not unaligned))


def evaluate(out, tag, data, tick):
    candidates, audit = [], Counter()
    rr = list(measure(out, tag, data, tick, candidates, audit))
    require(Counter(r["ek_state"] for r in rr) ==
            dict(correct=22056, wrong=353, bpe=4634, unknown=1297, split=110), "P577 tabanı")
    guards = groups(rr)
    focus = [r for r in rr if r["target"]]
    require(len(focus) == 248 and len(candidates) == sum(r["candidates"] for r in focus)
            and sum(r["reference"] for r in candidates) == sum(r["selected"] for r in candidates) == 248,
            "248 aday dökümü")
    stats = breakdown(focus)
    changed = [r for r in rr if any(r[k+"_effect"] != UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k+"_effect"] == "kayıp" for k in ARMS)]
    summary = {k:summarize(rr, guards, audit, k) for k in ARMS}
    for filename, group in (("kararlar.tsv.gz",rr), ("inceleme_248.tsv",focus), ("degisimler.tsv",changed),
                            ("kayiplar.tsv",losses), ("koruma_22056.tsv.gz",guards["correct"]),
                            ("engel_27.tsv",guards["blocks"]), ("tarihsel_489.tsv",guards["history"]),
                            ("onceki_35.tsv",guards["prior35"]), ("kalan_7.tsv",guards["remaining7"]),
                            ("aday_eksik_98.tsv",guards["gaps"]), ("sik_sik_10.tsv",guards["repeats"])):
        write_table(out / filename, group, list(rr[0]))
    write_table(out / "adaylar_248.tsv.gz", candidates)
    write_table(out / "gruplar.tsv", stats)
    return summary, stats, dict(audit)

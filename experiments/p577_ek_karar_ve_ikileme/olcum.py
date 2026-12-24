"""Yalnız kararlar mühürlendikten sonra kaynak ve inceleme gruplarını aç."""
from collections import Counter, defaultdict
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from .hazirla import prev, RUN, PHRASES, PROTECT, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature

BASE = "yapisal"
UNCHANGED = "aynı"


def identity(row, arm):
    return tuple(row[arm + "_" + key] for key in ("state", "choice", "ids"))


def cohorts(saved):
    review = read(prev.HERE / "kosu_incelemesi.json")
    extra = set(review["other_extra_gains"])
    repeat = set(review["repetition_changes"])
    pairs = {r["address"]: r for r in rows(PHRASES)}
    diff = {a for a, r in saved.items() if identity(r, BASE) != identity(r, "genis")}
    require(diff == extra | repeat == {x["address"] for x in review["wide_only_decisions"]}
            and (len(diff), len(extra), len(repeat), len(pairs)) == (11, 7, 4, 10)
            and repeat == diff.intersection(pairs), "P576 ayrımı ve P569 kapsamı")
    require({a for a in diff if saved[a]["yapisal_state"] == "correct"} == set(review["wide_losses"])
            and {a for a in diff if saved[a]["genis_state"] == "correct"} == set(review["extra_vs_structural"]),
            "Geniş kolun önceki kazanım ve kayıpları")
    for a, p in pairs.items():
        r = saved[a]
        require((r["panel"], r["raw"], r["reference"]) == (p["panel"], p["raw"], p["source_key"])
                and p["both_verified"] == p["supported"] == "True"
                and (r["yapisal_choice"], r["yapisal_ids"]) == (p["lexical_key"], p["lexical_ids"]),
                a + " P569 hizası")
    focus = {a: "ek" for a in extra}
    focus.update({a: "ikileme" for a in repeat})
    return focus, pairs


def effect(base, current, proposal, arm, a):
    changed = snapshot(base) != snapshot(current)
    require(changed == bool(proposal and arm in proposal["arms"]), a + " " + arm + " karar izi")
    if not changed:
        return UNCHANGED
    require(base["route"] == current["route"] == "MORPH"
            and base["choice"] == proposal["key"] and current["choice"] == proposal["alt"]
            and base["ids"] != current["ids"] == proposal["ids"] and not proposal["same_ids"],
            a + " farklı fiziksel yol")
    return {("wrong", "correct"): "kazanım", ("correct", "wrong"): "kayıp",
            ("wrong", "wrong"): "farklı yanlış"}.get((base["state"], current["state"]), "diğer değişim")


def measure(out, tag, data, tick):
    require(read(out / "iz_makbuzu.json") == seal(out, tag), "P577 kapalı izler")
    saved = {x["address"]: x for x in rows(RUN / "kararlar.tsv.gz")}
    require(len(saved) == 28450, "P576 adresleri")
    focus, pairs = cohorts(saved)
    refs = {"DEV": dev_reference(), "P225": web_reference()[0]}
    logs = stream(out / "izler.jsonl.gz")
    last = None
    for panel, doc, paths, _, _, _ in batches(data):
        if last != panel:
            tick(panel + " · taban, ek karar ve ikileme kontrolü")
            last = panel
        sid = doc["sentence"]
        line = next(logs)
        require((panel, sid) == (line["panel"], line["sentence"]), sid + " karar sırası")
        outputs = views(paths, line["trace"])
        require({k: signature(v) for k, v in outputs.items()} == line["hashes"], sid + " kapalı diziler")
        compact = {k: archived_web(v) for k, v in outputs.items()} if panel == "P225" else {}
        lookup = {(v["start"], v["end"]): v for v in line["trace"].values()}
        require(len(lookup) == len(line["trace"]), sid + " tekil konum")
        for w in refs[panel].pop(sid):
            loc = w["start"], w["end"]
            a = address(panel, sid, *loc)
            r = saved.pop(a)
            proposal = lookup.pop(loc, None)
            states = {k: dev_one(w, v, k) if panel == "DEV" else web_one(w, v, compact[k], k)[0]
                      for k, v in outputs.items()}
            require(w["raw"] == r["raw"] and panel == r["panel"], a + " kaynak hizası")
            for k in (BASE, "genis"):
                state, _, choice, ids, _ = snapshot(states[k])
                require((state, choice, ids) == identity(r, k), a + " P576 " + k)
            p = pairs.get(a, {})
            r.update(p576_target=r.pop("target"), target=focus.get(a, ""),
                     policy=proposal["policy"] if proposal else "", phrase_id=p.get("phrase_id", ""),
                     role=p.get("role", ""), head=p.get("head", ""), link=p.get("link", ""))
            for k in ARMS:
                st, _, choice, ids, _ = snapshot(states[k])
                r[k + "_state"] = st
                r[k + "_choice"] = choice
                r[k + "_ids"] = ids
                r[k + "_effect"] = effect(states[BASE], states[k], proposal, k, a)
            # İki ayrı uygulama birlikte, geniş kolun değişimlerini tam olarak açıklamalı.
            changes = [k for k in ARMS if r[k + "_effect"] != UNCHANGED]
            require(len(changes) <= 1 and identity(r, next(iter(changes), BASE)) == identity(r, "genis"),
                    a + " geniş kol ile denge")
            yield r
        require(not lookup, sid + " kaynak dışı öneri")
    require(not saved and not any(refs.values()) and next(logs, None) is None, "P577 tam kapsam")


def phrases(records):
    grouped = defaultdict(list)
    for r in records:
        grouped[r["phrase_id"]].append(r)
    require(len(records) == 10 and len(grouped) == 5, "P569 beş öbek")
    result = []
    for pid, members in grouped.items():
        first = members[0]
        require(len(members) == 2 and all(len({r[k] for r in members}) == 1
                for k in ("panel", "target", "role", "link", "head", "reference", "ek_effect", "ikileme_effect")),
                pid + " iki sözcük birlikte")
        record = {k: first[k] for k in ("phrase_id", "panel", "role", "link", "head", "reference", "target")}
        record["addresses"] = [r["address"] for r in members]
        for k in (BASE, *ARMS):
            record[k + "_correct"] = sum(r[k + "_state"] == "correct" for r in members)
        result.append(record)
    return result


def groups(rr):
    g = dict(correct=[r for r in rr if r["yapisal_state"] == "correct"],
             blocks=[r for r in rr if r["P185_state"] == "wrong" and r["yapisal_state"] == "bpe"],
             history=[r for r in rr if r["subset"] in ("original", "additional") and r["shadow_hit"] == "True"],
             prior28=[r for r in rr if r["bucket"] == "doğrulanmış rakip" and r["yapisal_state"] == "correct"],
             prevented5=[r for r in rr if r["prior_target"] == "kayıp"],
             other248=[r for r in rr if r["bucket"] == "yeni seçim kanıtı gerekli"],
             gaps=[r for r in rr if r["bucket"] in ("parçacık", "diğer eksik")],
             old46=[r for r in rr if r["previous"] == "gained"],
             recovered42=[r for r in rr if r["previous"] == "lost"],
             same_ids=[r for r in rr if r["same_ids"] == "True"])
    require({k: len(v) for k, v in g.items()} == PROTECT, "P577 koruma grupları")
    require(Counter(r["yapisal_state"] for r in g["history"]) == {"correct": 484, "bpe": 5},
            "Tarihsel panel")
    return g


def summarize(rr, guards, alts, arm):
    col = arm + "_effect"
    changed = [r for r in rr if r[col] != UNCHANGED]
    effects = Counter(r[col] for r in changed)
    kept = {k: sum(r[col] == UNCHANGED for r in group) for k, group in guards.items()}
    totals = Counter(r[arm + "_state"] for r in rr)
    panels = {p: dict(gains=sum(r[col] == "kazanım" for r in changed if r["panel"] == p),
                      losses=sum(r[col] == "kayıp" for r in changed if r["panel"] == p))
              for p in ("DEV", "P225")}
    outside = sum(not r["target"] for r in changed)
    cross = sum(bool(r["target"]) and r["target"] != arm for r in changed)
    solved = sum(r[arm + "_state"] == "correct" for r in alts)
    require(totals["correct"] == 22049 + effects["kazanım"] - effects["kayıp"]
            and totals["wrong"] == 360 - effects["kazanım"] + effects["kayıp"]
            and totals["bpe"] == 4634 and sum(totals.values()) == 28450, arm + " sayı dengesi")
    return dict(totals=dict(totals), kept=kept, panels=panels, solved=solved, remaining=42-solved,
                gains=effects["kazanım"], losses=effects["kayıp"], other_wrong=effects["farklı yanlış"],
                other=effects["diğer değişim"], outside=outside, cross=cross,
                target_gains=sum(r[col] == "kazanım" and r["target"] == "ek" for r in changed),
                repeat_kept=sum(r["target"] == "ikileme" and r[col] == UNCHANGED for r in rr),
                all_repeat_kept=sum(bool(r["phrase_id"]) and r[col] == UNCHANGED for r in rr),
                preservation=(kept == PROTECT and not outside and not cross and not effects["farklı yanlış"]
                              and not effects["diğer değişim"]))


def evaluate(out, tag, data, tick):
    rr = list(measure(out, tag, data, tick))
    require(Counter(r["yapisal_state"] for r in rr) ==
            dict(correct=22049, wrong=360, bpe=4634, unknown=1297, split=110), "P576 yapısal taban")
    guards = groups(rr)
    focus = [r for r in rr if r["target"]]
    extra = [r for r in focus if r["target"] == "ek"]
    repeat = [r for r in focus if r["target"] == "ikileme"]
    all_repeat = [r for r in rr if r["phrase_id"]]
    summary5 = phrases(all_repeat)
    alts = [r for r in rr if r["bucket"] == "doğrulanmış rakip"]
    require((len(focus), len(extra), len(repeat), len(alts)) == (11, 7, 4, 42), "P577 grupları")
    changed = [r for r in rr if any(r[k + "_effect"] != UNCHANGED for k in ARMS)]
    losses = [r for r in changed if any(r[k + "_effect"] == "kayıp" for k in ARMS)]
    summary = {k: summarize(rr, guards, alts, k) for k in ARMS}
    for name, group in (("kararlar.tsv.gz", rr), ("inceleme_11.tsv", focus), ("yedi_ek.tsv", extra),
                        ("ikileme_4.tsv", repeat), ("sik_sik_10.tsv", all_repeat),
                        ("degisimler.tsv", changed), ("kayiplar.tsv", losses),
                        ("koruma_22049.tsv.gz", guards["correct"]), ("engel_27.tsv", guards["blocks"]),
                        ("tarihsel_489.tsv", guards["history"]), ("alternatif_42.tsv", alts)):
        write_table(out / name, group, list(rr[0]))
    write_table(out / "obekler_5.tsv", summary5)
    return summary, focus, summary5

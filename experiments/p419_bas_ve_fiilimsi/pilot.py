"""P418 kayıtlı çiftlerinden dört görünüm. Hedefleri çıktı kapandıktan sonra açar."""
from collections import Counter, defaultdict
import json

from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p418_tamlayan_tamlanan.bag import Word
from experiments.p418_tamlayan_tamlanan.pilot import project

from .hazirla import HERE, PREV, RUN, read, require
from .kapsam import assess, MODES


def predict(path, tick):
    texts = {r["sid"]: r["words"] for r in read(PREV / "metinler.json")}
    cache = {r["raw"]: r for r in read(PREV / "onbellek.json")}
    rules = Rules()
    require(len(rules.controls) == 55, "Kontrol listesi")
    with (RUN / "baglar.jsonl").open(encoding="utf8") as old, path.open(
            "w", encoding="utf8", newline="\n") as dest:
        for n, line in enumerate(old, 1):
            source = json.loads(line)
            sid = source["sid"]
            words = {}
            for i, raw in enumerate(texts[sid]):
                pos = f"{sid}/{i}"
                require(pos not in rules.controls, "Kontrol konumu")
                if pos in source["aligned"]:
                    data = cache.get(raw, {})
                    words[pos] = Word(pos, raw, tuple(data.get("candidate_keys", ())),
                                      data.get("search_complete") is True)
            result = []
            for edge in source["edges"]:
                item = assess(edge, source["edges"], words, rules.controls)
                item["phrase"] = " ".join(words[p].raw for p in
                                          (edge["owner"], *edge["between"], edge["head"]))
                require(not edge["evidence"] and edge["state"] in ("blocked", "hypothesis"), sid)
                if edge["state"] == "hypothesis":
                    item["if_link"] = edge["if_link"]
                elif item["modes"]["RF"]["state"] == "hypothesis":
                    # Ham adaylar korunur. F için uyumlu uçların tanığıyla kesiştir.
                    pairs = item["joint_nonfinite_free"] or edge["support_pairs"]
                    probe = dict(edge, state="hypothesis", support_pairs=pairs)
                    item["if_link"] = project(probe, words, rules)
                result.append(item)
            for mode in MODES:
                active = [e for e in result if e["modes"][mode]["state"] == "hypothesis"]
                for end in ("owner", "head"):
                    require(len({e[end] for e in active}) == len(active), "Uç çakışması " + sid)
            dest.write(json.dumps(dict(sid=sid, edges=result), ensure_ascii=False) + "\n")
            if n % 25 == 0 or n == len(texts):
                tick(f"Kapsam incelemesi · {n}/{len(texts)} cümle")


def compare(path):
    with path.open(encoding="utf8") as f:
        sentences = [json.loads(line) for line in f]
    edges = [e for s in sentences for e in s["edges"]]
    require(len(sentences) == 97 and len(edges) == 196, "P418 çift kapsamı")
    by_head = defaultdict(list)
    for edge in edges:
        by_head[edge["head"]].append(edge)
    refs = read(PREV / "karsilastirma.json")
    rows = []
    for old in read(RUN / "hedefler.json"):
        pos = old["position"]
        opts = by_head[pos]
        ref = refs[pos]
        require(sorted(e["owner"] for e in opts) == old["candidates"], pos)
        modes = {}
        for mode in MODES:
            live = [e for e in opts if e["modes"][mode]["state"] == "hypothesis"]
            require(len(live) <= 1, pos)
            state = "hypothesis" if live else "blocked" if opts else "none"
            owners = [e["owner"] for e in live]
            if mode == "P418":
                require(state == old["state"] and owners == old["selected"], pos)
            joint, branches = [], []
            if live:
                test = live[0]["if_link"]
                joint = test["head"]["joint_compatible"]
                branches = [k for end in ("owner", "head") for k in test[end]["branches"]]
            modes[mode] = dict(state=state, owners=owners, branches=branches,
                               exact=bool(live) and owners == sorted(ref["genitives"]),
                               key_retained=ref["preferred_key"] in joint,
                               joint_count=len(joint))
        rows.append(dict(position=pos, raw=old["raw"], text=old["text"], token=old["token"],
                         prior=ref["genitives"], modes=modes, applied=False))
    require(len(rows) == 101 and {r["position"] for r in rows} == set(refs), "Hedef kayıtları")
    return rows, edges


def totals(rows, code):
    records = [r["modes"][code] for r in rows]
    active = [v for v in records if v["state"] == "hypothesis"]
    exact = sum(v["exact"] for v in active)
    return dict(total=len(records), conditional=len(active), supported=0, exact=exact,
                mismatch=len(active)-exact, key_retained=sum(v["key_retained"] for v in active),
                single_joint=sum(v["joint_count"] == 1 for v in active),
                blocked=sum(v["state"] == "blocked" for v in records),
                none=sum(v["state"] == "none" for v in records),
                branch_uses=dict(Counter(k for v in active for k in v["branches"])))


def summarize(rows, edges, checks):
    watch = read(HERE / "preparation.json")["tracking"]
    indexed = {r["position"]: r for r in rows}
    watched = watch["rival"] + watch["mixed"]
    lookup = {(e["owner"], e["head"]): e for e in edges}
    require(len(lookup) == 196, "Yinelenen çift")
    unique = {}
    for row in rows:
        old = unique.setdefault((row["text"], row["token"]), row)
        for mode in MODES:
            require(old["modes"][mode]["state"] == row["modes"][mode]["state"], "Tekrar durumu")
    require(len(unique) == 98, "Tekrarsız konum")
    modes = {}
    for mode in MODES:
        def active(pair):
            return lookup[tuple(pair)]["modes"][mode]["state"] == "hypothesis"
        def selected(group):
            return [pos for pos in watch[group] if indexed[pos]["modes"][mode]["state"] == "hypothesis"]
        other = [p for p in indexed if p not in watched]
        new = [p for p in indexed if indexed[p]["modes"][mode]["state"] == "hypothesis"
               and indexed[p]["modes"]["P418"]["state"] != "hypothesis"]
        modes[mode] = dict(
            targets=totals(rows, mode), deduplicated=totals(list(unique.values()), mode),
            outside_focus=totals([indexed[p] for p in other], mode),
            rival=selected("rival"), mixed=selected("mixed"),
            prior_preserved=[p for p in selected("prior") if indexed[p]["modes"][mode]["exact"]
                             and indexed[p]["modes"][mode]["key_retained"]],
            extra_active=[pair for pair in watch["extra"] if active(pair)],
            obligatory_active=selected("obligatory_marker"), outside_example_active=active(watch["outside"]),
            all_pairs_active=sum(active(pair) for pair in lookup),
            new_outside_targets=[pair for pair, e in lookup.items() if pair[1] not in indexed
                                 and e["modes"]["P418"]["state"] == "blocked" and active(pair)],
            new_targets=new, mismatched=[p for p in indexed if indexed[p]["modes"][mode]["owners"]
                                        and not indexed[p]["modes"][mode]["exact"]])
    require(modes["P418"]["targets"]["conditional"] == 5 and
            modes["P418"]["all_pairs_active"] == 8, "P418 başlangıcı")
    cases = []
    for pos in watched:
        owner, = indexed[pos]["prior"]
        e = lookup[(owner, pos)]
        cases.append(dict(position=pos, phrase=e["phrase"], owner=owner, modes=e["modes"],
                          witness_gap=e["witness_gap"], rivals=e["rivals"], weak=e["weak"]))
    return dict(phase="P419", split="Ana TRAIN", source_run=RUN.name, modes=modes, cases=cases,
                checks=checks, production_changed=False, applied=False, model_training=False,
                sealed_test_used=False, agent_draft=True, independent_evaluation=False,
                new_selector_errors_counted=0, source_changes=0)


def report(summary):
    modes = summary["modes"]
    lines = ["# P419 · Rakip başlar ve alternatif fiilimsi okumaları", "",
             "Ana TRAIN · 97 cümle · 196 kayıtlı çift · 101 hedef", "",
             "R rakip başı, F fiilimsi yorumunu, RF ikisini birlikte inceler. "
             "Yalnız olası bağlar değişebilir. Destekli bağ sayısı her görünümde sıfır.", "",
             "| Görünüm | 7 rakip | 9 fiilimsi | Varsayım | Tam eşleşme | Uyuşmazlık | Engelli | Çift yok |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for code, v in modes.items():
        t = v["targets"]
        lines.append(f"| {code} | {len(v['rival'])} | {len(v['mixed'])} | {t['conditional']} | "
                     f"{t['exact']} | {t['mismatch']} | {t['blocked']} | {t['none']} |")
    lines += ["", "## Kontrol grupları", "",
              "| Görünüm | Korunan 5 | Açılan 12 fazla çift | Açılan 4 zorunlu işaret | için → diski | 98 hedefte eşleşme / varsayım | Diğer 85 hedefte uyuşmazlık |",
              "|---|---:|---:|---:|---|---:|---:|"]
    for code, v in modes.items():
        d = v["deduplicated"]
        warning = "varsayım" if v["outside_example_active"] else "kapalı"
        lines.append(f"| {code} | {len(v['prior_preserved'])} | {len(v['extra_active'])} | "
                     f"{len(v['obligatory_active'])} | {warning} | {d['exact']} / {d['conditional']} | "
                     f"{v['outside_focus']['mismatch']} |")
    v = modes["RF"]
    lines += ["", "Eski beş varsayımda hem tamlayan adresi hem önceki tamlanan anahtarının korunması aranır. "
              "Tam eşleşme açık tamlayan adreslerinin tamamının önceki ajan taslağıyla uyuşmasıdır. "
              "12 fazla çift ve 4 işaretli örnek için sıfırın üstü ayrıca incelenmelidir.", "",
              f"RF görünümünde 101 hedef dışında {len(v['new_outside_targets'])} yeni varsayım var. "
              "“Daraltmak için diski” örneği, yerel biçim uyumunun yanıltabildiği hedef dışı kontroldür.", "",
              "## 16 konum", "",
              "V koşullu varsayımı, çizgi süren kapsam engelini gösterir.", "",
              "| Adres | Öbek | P418 | R | F | RF | RF kapsamında kalan uyarı |",
              "|---|---|---|---|---|---|---|"]
    for c in summary["cases"]:
        marks = ["V" if c["modes"][k]["state"] == "hypothesis" else "—" for k in MODES]
        rest = ", ".join(c["modes"]["RF"]["remaining"]) or "—"
        lines.append(f"| {c['position']} | {c['phrase']} | " + " | ".join(marks) + f" | {rest} |")
    lines += ["", "Bu 16 konum P418 sonuçlarına bakılarak seçildi. Yeni köklere genelleme veya bağımsız "
              "doğruluk ölçülmedi. Kapsam engeli kalksa da rakip morfolojik okumalar korunur. "
              "Aday, kaynak etiketi, model ve üretim davranışı değişmedi.", "",
              "[Çiftler](baglar.jsonl) · [101 konum](hedefler.json) · [Özet](result.json) · [Makbuz](receipt.json)", ""]
    return "\n".join(lines)

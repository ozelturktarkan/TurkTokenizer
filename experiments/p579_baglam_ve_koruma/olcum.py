"""Yalnız karar izi kapandıktan sonra eski geniş kolun kazanım ve kayıplarını aç."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.karar import dev_one, web_one, archived_web
from experiments.p563_uc_sistem_dev_web.veri import address, dev_reference, web_reference
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p575_iyelik_ve_ek_kararlar.olcum import snapshot
from experiments.p578_tum_adaylar.olcum import FIELDS, groups, effect, UNCHANGED
from .hazirla import RUN, prev, PROTECT, GROUPS, require, read, rows, stream
from .izler import ARMS, batches, views, seal, signature


def identity(r, k):
    return tuple(r[k+"_"+suffix] for suffix in ("state","choice","ids"))


def cohorts(saved):
    r = read(prev.HERE / "kosu_incelemesi.json")
    parts = r["decision_groups"]
    focus = {a:k for k,items in parts.items() for a in items}
    winners = set(r["gains"]["genis"])
    losses = set(r["losses"]["genis"])
    require({k:len(v) for k,v in parts.items()} == GROUPS and len(focus) == 23
            and len(winners) == 14 and len(losses) == 9 and focus.keys() == (winners | losses)
            and focus.keys() == {a for a,x in saved.items() if identity(x,"ek") != identity(x,"genis")},
            "P578 karar grupları")
    require(all(saved[a]["genis_effect"] == ("kazanım" if a in winners else "kayıp") for a in focus),
            "P578 önceki etkiler")
    return focus


def measure(out, tag, data, tick):
    require(read(out / "iz_makbuzu.json") == seal(out,tag), "P579 kapalı izler")
    saved = {x["address"]:x for x in rows(RUN / "kararlar.tsv.gz")}
    require(len(saved) == 28450, "P578 adresleri")
    focus = cohorts(saved)
    refs = {"DEV":dev_reference(), "P225":web_reference()[0]}
    logs = stream(out / "izler.jsonl.gz")
    last = None
    for panel,doc,base,_ in batches(data):
        if panel != last:
            tick(panel+" · 14 kazanım, dokuz kayıp ve tüm kaynak konumları")
            last = panel
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"]) == (panel,sid),sid+" karar sırası")
        outputs = views(base,line["trace"])
        require({k:signature(v) for k,v in outputs.items()} == line["hashes"],sid+" kapalı diziler")
        compact = {k:archived_web(v) for k,v in outputs.items()} if panel == "P225" else {}
        lookup = {(v["start"],v["end"]):v for v in line["trace"].values()}
        require(len(lookup) == len(line["trace"]),sid+" tekil öneri")
        for word in refs[panel].pop(sid):
            loc = word["start"],word["end"]
            a = address(panel,sid,*loc)
            b = saved.pop(a)
            group = focus.pop(a,"")
            d = lookup.pop(loc,None)
            require(word["raw"] == b["raw"] and b["panel"] == panel and bool(group) == bool(d),
                    a+" P578 hedef ve kaynak")
            states = {k:dev_one(word,v,k) if panel == "DEV" else web_one(word,v,compact[k],k)[0]
                      for k,v in outputs.items()}
            for k in ("ek","genis"):
                st,_,key,ids,_ = snapshot(states[k])
                require((st,key,ids) == identity(b,k),a+" "+k+" önceki yol")
            row = {k:b[k] for k in FIELDS}
            row.update(p578_target=b["target"], p578_group=b["group"], target=bool(group), group=group,
                       genis_effect=b["genis_effect"], genis_state=b["genis_state"],
                       genis_choice=b["genis_choice"], genis_ids=b["genis_ids"], prior_reason=b["why"])
            for field in ("family","reason","paired","shared","left","right"):
                row[field] = d[field] if d else ""
            for k in ARMS:
                cur = states[k]
                changed = effect(states["ek"],cur)
                active = bool(d and k in d["arms"])
                require(snapshot(cur) == snapshot(states["genis"] if active else states["ek"])
                        and active == (changed != UNCHANGED),a+" "+k+" seçim")
                st,_,key,ids,_ = snapshot(cur)
                row.update({k+"_state":st,k+"_choice":key,k+"_ids":ids,k+"_effect":changed})
            yield row
        require(not lookup,sid+" eşlenmeyen öneri")
    require(not saved and not focus and not any(refs.values()) and next(logs,None) is None,
            "P579 cümle veya adres kapsamı")


def summarize(rr, guards, wins, losses, arm):
    col = arm+"_effect"
    delta = [r for r in rr if r[col] != UNCHANGED]
    counts = Counter(r[col] for r in delta)
    kept = {k:sum(r[col]==UNCHANGED for r in g) for k,g in guards.items()}
    totals = Counter(r[arm+"_state"] for r in rr)
    panels = {p:dict(gains=sum(r[col]=="kazanım" for r in delta if r["panel"]==p),
                     losses=sum(r[col]=="kayıp" for r in delta if r["panel"]==p)) for p in ("DEV","P225")}
    won = sum(r[col]=="kazanım" for r in wins)
    spared = sum(r[col]==UNCHANGED and r[arm+"_state"]=="correct" for r in losses)
    outside = sum(not r["target"] for r in delta)
    require(totals["correct"] == 22056+counts["kazanım"]-counts["kayıp"] and
            totals["wrong"] == 353-counts["kazanım"]+counts["kayıp"] and
            (totals["bpe"],totals["unknown"],totals["split"]) == (4634,1297,110)
            and won == counts["kazanım"] and spared+counts["kayıp"] == 9, arm+" denge")
    return dict(gains=won, missed=14-won, losses=counts["kayıp"], spared=spared,
                totals=dict(totals), kept=kept, panels=panels, outside=outside,
                preservation=(kept == PROTECT and not outside and spared == 9),
                full_goal=(kept == PROTECT and not outside and spared == 9 and won == 14))


def evaluate(out, tag, data, tick):
    rr = list(measure(out, tag, data, tick))
    require(Counter(r["ek_state"] for r in rr) ==
            dict(correct=22056, wrong=353, bpe=4634, unknown=1297, split=110), "P577 tabanı")
    guards = groups(rr)
    focus = [r for r in rr if r["target"]]
    wins = [r for r in focus if r["genis_effect"]=="kazanım"]
    losses = [r for r in focus if r["genis_effect"]=="kayıp"]
    questions = [r for r in focus if r["family"]=="seçenek"]
    require((len(focus),len(wins),len(losses),len(questions)) == (23,14,9,3), "P579 kapsamı")
    stats = []
    for g, size in GROUPS.items():
        sub = [r for r in focus if r["group"]==g]
        require(len(sub)==size, g+" eski kararlar")
        info = dict(group=g, positions=size, old_gains=sum(r in wins for r in sub),
                    old_losses=sum(r in losses for r in sub))
        for k in ARMS:
            info[k+"_gains"] = sum(r[k+"_effect"]=="kazanım" for r in sub)
            info[k+"_losses"] = sum(r[k+"_effect"]=="kayıp" for r in sub)
        stats.append(info)
    summary = {k:summarize(rr,guards,wins,losses,k) for k in ARMS}
    changed = [r for r in rr if any(r[k+"_effect"] != UNCHANGED for k in ARMS)]
    lost = [r for r in changed if any(r[k+"_effect"]=="kayıp" for k in ARMS)]
    for filename, subset in (("kararlar.tsv.gz",rr),("inceleme_23.tsv",focus),("kazanim_14.tsv",wins),
            ("kayip_9.tsv",losses),("secenek_sorulari.tsv",questions),("degisimler.tsv",changed),
            ("kayiplar.tsv",lost),("koruma_22056.tsv.gz",guards["correct"]),("engel_27.tsv",guards["blocks"]),
            ("tarihsel_489.tsv",guards["history"]),("onceki_35.tsv",guards["prior35"]),
            ("aday_eksik_98.tsv",guards["gaps"]),("sik_sik_10.tsv",guards["repeats"]),
            ("kalan_7.tsv",guards["remaining7"])):
        write_table(out / filename,subset,list(rr[0]))
    write_table(out / "gruplar.tsv",stats)
    return summary, stats, questions, focus

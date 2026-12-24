"""Geçmiş sayıları tahminlere karıştırmadan kapanış listelerini karşılaştır."""
from collections import Counter
from experiments.p563_uc_sistem_dev_web.olcum import write_table
from experiments.p590_fiil_ve_token.olcum import reference_ids
from .hazirla import (
    C, CHECK, RUN, TABLES, GROUPS, SCOPE, PROTECT, BEFORE, AFTER, prev, read, rows, require
)
from .olcum import index, group, metrics, ARMS, JUDGED


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,"P600 · "+name)
        passed.append(name)
    check("Kazanç", group("wrong","correct",True,2,"")=="gains")
    check("Önceki doğru", group("correct","correct",True,1,"")=="")
    check("A1 yok", group("wrong","wrong",False,0,"S")=="gaps")
    check("Kaynak şüphesi", group("wrong","wrong",True,1,"S")=="suspect")
    check("Açık", group("wrong","wrong",True,1,"B")=="pending")
    check("Çoklu", group("wrong","wrong",True,2,"")=="multiple")
    check("BPE kazanç sayılmaz", group("wrong","bpe",True,1,"")=="")
    check("Etiketsiz", group("unknown","unknown",True,1,"")=="")
    paths = {"a":[[1,2]],"b":[[3],[4]]}
    check("Tekil", reference_ids("DEV","a",paths,None)[0]==[1,2])
    check("Çoklu yol puansız", reference_ids("DEV","b",paths,None)[0] is None)
    check("Eksik yol puansız", reference_ids("DEV","c",paths,None)[0] is None)
    check("Web dizisi ayrı", reference_ids("P225","c",paths,[5])[0]==[5])
    fixture = [dict(known=s!="unknown",p571_state=s,p571_morph=m,p571_token=t,p571_in_set=u,
                    p571_rejected=s=="bpe",group=g,ids_changed=False)
               for s,m,t,u,g in [("wrong",False,True,None,"gains"),("correct",True,None,True,""),
                                  ("unknown",None,None,None,""),("bpe",None,None,None,"")]]
    sample = metrics(fixture,"p571","örnek")
    for key,value in dict(accepted=3,evaluated=2,known=3,token_total=1,token_ok=1,
                          morph_total=2,morph_ok=1,in_set_total=1,in_set_ok=1,same_ids_gain=1,
                          token_only=1,rejected=1).items():
        check("Ölçüm "+key,sample[key]==value)
    check("Boş grup",metrics([],"p571","boş")["total"]==0)
    check("Adres değişimi",differences({"a"},{"b"})==(["a"],["b"]))
    return passed


def differences(expected,actual):
    return sorted(expected-actual),sorted(actual-expected)


def expected_sets():
    review = read(prev.HERE/"kosu_incelemesi.json")
    plan = review["proposed_p600"]
    require(plan["base_phase"]=="P597" and plan["base_run"]==RUN.name and plan["base_arm"]=="genis"
            and plan["diagnostic_run"]==CHECK.name and plan["baseline"]==AFTER and
            plan["cumulative238"]==review["cumulative238"] and plan["remaining"]==review["remaining_150"],
            "P599 kapanış listeleri")
    data = dict(plan["remaining"],gains=plan["cumulative238"],prior4=plan["gains"])
    expected = {k:set(g) for k,g in data.items()}
    require(all(len(data[k])==len(v) for k,v in expected.items()) and
            all(len(expected[k])==v for k,v in GROUPS.items()),"Kapanış grubu boyutları")
    expected["original_wrong"] = set().union(*(expected[k] for k in GROUPS))
    require(len(expected["original_wrong"])==388 and expected["prior4"]<=expected["gains"],
            "388 adresin ayrık grupları")
    expected["remaining"] = expected["original_wrong"]-expected["gains"]
    expected["present"] = expected["remaining"]-expected["gaps"]
    expected["original"] = set(index(C/"koruma_22021.tsv.gz"))
    for k in ("correct","token","blocks","history","gaps","prior4","previous52"):
        ref = set(index(CHECK/prev.TABLES[k]))
        label = "present" if k=="previous52" else k
        require(expected.setdefault(label,ref)==ref,"P599 koruması · "+k)
    require({k:len(expected[k]) for k in PROTECT}==PROTECT and
            expected["original"]|expected["gains"]==expected["correct"] and
            expected["blocks"]==set(index(C/"engellenen_27.tsv")),"Ortak koruma adresleri")
    return expected


def audit(out,rr,unaligned,counts):
    expected = expected_sets()
    by_id = {r["address"]:r for r in rr}
    require(len(by_id)==len(rr) and all(v<=by_id.keys() for v in expected.values()),"Tekil kaynak adresleri")
    def pick(f):
        return {r["address"] for r in rr if f(r)}
    actual = {k:pick(lambda r:r["group"]==k) for k in GROUPS}
    actual.update(original_wrong=pick(lambda r:r["p571_state"]=="wrong"),
                  remaining=pick(lambda r:r["genis_state"]=="wrong"),
                  present=pick(lambda r:r["genis_state"]=="wrong" and r["a1"]=="present"),
                  original=pick(lambda r:r["p571_state"]=="correct"),
                  correct=pick(lambda r:r["genis_state"]=="correct"),
                  token=pick(lambda r:r["genis_token"] is True),
                  prior4=pick(lambda r:r["p597_gain"]),
                  blocks=pick(lambda r:r["P185_state"]=="wrong" and r["genis_state"]=="bpe"),
                  history=pick(lambda r:r["shadow_hit"]=="True" and r["subset"] in ("original","additional")))
    changes = pick(lambda r:r["changed"])
    extra = dict(all_positions=set(by_id),changes=changes,outside=changes-actual["original_wrong"],
                 losses=actual["original"]-actual["correct"],
                 token_losses=pick(lambda r:r["p571_token"] is True and r["genis_token"] is not True),
                 token_gains=pick(lambda r:r["p571_token"] is False and r["genis_token"] is True),
                 token_unscored=pick(lambda r:r["genis_state"] in JUDGED and r["genis_token"] is None),
                 rejected=pick(lambda r:r["genis_rejected"]))
    groups = dict(actual,**extra,DEV=pick(lambda r:r["panel"]=="DEV"),P225=pick(lambda r:r["panel"]=="P225"))
    groups["panel"] = pick(lambda r:bool(r["subset"]))
    errors,controls,diffs = [],[],[]
    def check(name,ok):
        if not ok:
            errors.append(name)
    for k,exp in expected.items():
        missed,added = differences(exp,actual[k])
        controls.append(dict(group=k,expected=len(exp),observed=len(actual[k]),common=len(exp&actual[k]),
                             missing=len(missed),extra=len(added)))
        for label,items in (("eksik",missed),("fazla",added)):
            diffs.extend(dict(group=k,difference=label,address=a,raw=by_id[a]["raw"]) for a in items)
        check(k+" · adres farkı",not missed and not added)
    check("388 eski yanlışın dağılımı",actual["original_wrong"]==actual["gains"]|actual["remaining"]
          and actual["gains"].isdisjoint(actual["remaining"]))
    check("150 uyuşmazlık grupları",actual["remaining"]==set().union(*(actual[k] for k in GROUPS if k!="gains"))
          and actual["present"]==actual["suspect"]|actual["pending"]|actual["multiple"])
    check("A1 adayları",all(by_id[a]["a1"]=="absent" and not by_id[a]["ref_path_count"] for a in actual["gaps"])
          and all(by_id[a]["ref_path_count"] for a in actual["present"]|actual["gains"]))
    check("Kaynak şüphesi notları",all(by_id[a]["review_note"] for a in actual["suspect"]))
    check("Kalan adaylar ve fiziksel yollar",
          [sum(by_id[a][f] for a in actual["present"]) for f in
           ("candidate_count","path_count","ref_path_count")]==[283,293,57])
    check("Kazanımlar ve doğru kabul koruması",
          actual["correct"]==actual["original"]|actual["gains"] and not extra["losses"])
    check("Dört P597 çoklu yol kazanımı",actual["prior4"]<=actual["gains"] and
          all(by_id[a]["genis_in_set"] is True and by_id[a]["genis_token"] is None for a in actual["prior4"]))
    check("27 engelleme",not (actual["blocks"]&changes))
    check("489 tarihsel karar",len(groups["panel"])==515 and not changes&actual["history"]
          and Counter(by_id[a]["genis_state"] for a in actual["history"])=={"correct":484,"bpe":5}
          and all(by_id[a]["genis_ids"]==by_id[a]["expected_ids"] for a in actual["history"]
                  if by_id[a]["genis_state"]=="correct"))
    check("Hizasız kabul",not any(x["changed"] for x in unaligned))
    check("Eski doğru seçim ve dizi",not (changes&actual["original"]))
    check("Önceki doğru token dizileri",not extra["token_losses"])
    check("BPE, bölünme ve bilinmeyen rotaları",
          all(r["p571_state"]==r["genis_state"] for r in rr if r["p571_state"] not in JUDGED))
    check("BPE dizileri",all(not r["ids_changed"] for r in rr if r["p571_state"]=="bpe"))
    for arm,target in zip(ARMS,(BEFORE,AFTER)):
        check(arm+" toplamları",Counter(r[arm+"_state"] for r in rr)==target)
    check("P571 ve P597 kaynak sayıları",len(groups["DEV"])==23478 and len(groups["P225"])==4972)
    check("Kabul ve dizi paydaları",len(actual["token"])==SCOPE["token_ok"] and
          all(sum(r[k+"_token"] is not None for r in rr)==SCOPE["token_total"] and
              sum(r[k+"_morph"] is not None for r in rr)==22409 for k in ARMS))
    measures = []
    for key,addresses in groups.items():
        pool = [r for r in rr if r["address"] in addresses]
        if key in TABLES:
            write_table(out/TABLES[key],pool,list(rr[0]))
        measures.extend(metrics(pool,arm,key) for arm in ARMS)
    write_table(out/"olcumler.tsv",measures)
    write_table(out/"hizasiz_2.tsv",unaligned)
    write_table(out/"korumalar.tsv",controls)
    write_table(out/"adres_farklari.tsv",diffs,["group","difference","address","raw"])
    sizes = {k:len(s) for k,s in groups.items()}
    require(set(TABLES)<=groups.keys() and len(rows(out/"olcumler.tsv"))==len(measures),"P600 çıktı tabloları")
    for k,filename in TABLES.items():
        require(set(index(out/filename))==groups[k],filename+" · kayıtlı adresler")
    by_panel = {k:{p:len(actual[k]&groups[p]) for p in ("DEV","P225")} for k in GROUPS}
    return dict(passed=not errors,errors=errors,counts=counts,metrics=measures,sizes=sizes,by_panel=by_panel,
                controls=controls,unaligned_changes=sum(x["changed"] for x in unaligned),
                changed_ids=len(pick(lambda r:r["ids_changed"])),
                gains_with_new_ids=len(actual["gains"]&pick(lambda r:r["ids_changed"])),
                gains_with_same_ids=len(actual["gains"]-pick(lambda r:r["ids_changed"])),
                token_sources=dict(Counter(r["token_source"] for r in rr if r["genis_state"] in JUDGED)),
                history_states=dict(Counter(by_id[a]["genis_state"] for a in actual["history"])),
                total_gains=sorted(actual["gains"]),remaining={k:sorted(actual[k]) for k in GROUPS if k!="gains"})

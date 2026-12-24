"""P469 ve P468 izleri için puanlardan bağımsız bağ denetimi."""
from experiments.p469_madan_zaman_kosul.bag import FLAGS, BREAK, window, predicate_keys
from .bag import unpack, paths, regular, lower, nominal


def imperative_homonym(seq,j,keys):
    if not keys or not all("TAM_IMP" in unpack(k)[2] for k in keys):
        return False
    # Eylem adı veya mastardan sonra aynı biçimin ilgeç adayı.
    return (regular(seq,j,j-1) and any(unpack(k)[3]=="ADP" for k in paths(seq[j]))
            and any(any(t.startswith(("VN_","PART_","INF_")) for t in unpack(k)[2]) for k in paths(seq[j-1])))


def next_event(seq,j,keys):
    if not regular(seq,j,j+1):
        return []
    following = predicate_keys(seq[j+1])
    if any(unpack(k)[3]=="ADJ" for k in paths(seq[j])) and all("TAM_IMP" in unpack(k)[2] for k in keys):
        return [k for k in following if unpack(k)[0]=="ol"]
    if any("VN_MA" in unpack(k)[2] and any(t.startswith("POSS_") for t in unpack(k)[2])
           for k in paths(seq[j])) and all("POLARITY_NEG" in unpack(k)[2] for k in keys):
        return [k for k in following if unpack(k)[0]=="gerek"]
    return []


def distant(seq,i):
    # Uzak bağlantı için aradaki bağımsız çekimi, sınırı ve alıntıyı engelle.
    commas = 0
    if i+1>=len(seq) or seq[i+1]["raw"]!=",":
        return None,[]
    for j in range(i+1,min(i+49,len(seq))):
        u = seq[j]
        if seq[i]["group"]!=u["group"] or lower(u["raw"]) in BREAK:
            break
        if u["raw"]==",":
            commas += 1
            continue
        if not paths(u):
            break
        keys = predicate_keys(u)
        if not keys or imperative_homonym(seq,j,keys):
            continue
        # Yalnız yargı olarak okunabilen olumlu yardımcı ve eksiz ad.
        if (commas>=2 and len(keys)==len(paths(u)) and nominal(seq[j-1])
                and all(unpack(k)[0] in ("et","yap","ol") and
                        not {"TAM_IMP","TAM_OPT","POLARITY_NEG"}.intersection(unpack(k)[2]) for k in keys)):
            return j,keys
        break
    return None,[]


def repair_event(seq,i,v,rules):
    if v["branch"]=="K13.1":
        j = next(n for n,w in enumerate(seq) if w["address"]==v["event"])
        keys = v["event_keys"]
        if imperative_homonym(seq,j,keys):
            for n in window(seq,i,j+1):
                more = predicate_keys(seq[n])
                if more and not imperative_homonym(seq,n,more):
                    return dict(v,event=seq[n]["address"],event_keys=more,reason="ilgeçten sonraki eylem")
        else:
            more = next_event(seq,j,keys)
            if more:
                return dict(v,event=seq[j+1]["address"],event_keys=more,reason="yardımcı veya gereklilik yüklemi")
    if v["branch"] or v["position"] in rules.controls:
        return v
    adv = [k for k in paths(seq[i]) if unpack(k)[2][-1:]==("CONV_MADAN",) and unpack(k)[3]=="ADV"]
    if not adv:
        return v
    j,keys = distant(seq,i)
    if keys:
        flags = FLAGS["K13.3"]
        gate = rules.review(v["position"],v["kept"],flags,source="P470 · uzak eylem")
        if gate["applied"] or [b["code"] for b in gate["branches"]]!=["K13.3"]:
            raise ValueError("K13.3")
        return dict(v,branch="K13.3",anchor=seq[j]["address"],anchor_keys=keys,event=seq[j]["address"],
                    event_keys=keys,signals=flags,supported=sorted(set(adv)&set(gate["compatible"])),
                    reason="sıralı ad öbekleri ve yardımcı eylem")
    return v


def repair_time(seq,i,v):
    if v["branch"]!="K12.1":
        return v
    for j in window(seq,i,i+1,16):
        keys = paths(seq[j])
        loc = [k for k in keys if {"CASE_LOC","COP_COND"}<=set(unpack(k)[2]) and unpack(k)[3]=="VERB"]
        part = [k for k in keys if "PART_DIK" in unpack(k)[2] and unpack(k)[3]=="ADJ"
                and any(t.startswith("POSS_") for t in unpack(k)[2])]
        if loc and j+1<len(seq) and seq[j+1]["raw"]==",":
            return dict(v,anchor=seq[j]["address"],anchor_keys=loc,reason="bulunma ve koşullu ek-fiil")
        if part and regular(seq,i,j+1) and any(unpack(k)[0] in ("zaman","an","gün","dönem")
                and unpack(k)[3]=="NOUN" for k in paths(seq[j+1])):
            return dict(v,anchor=seq[j]["address"],anchor_keys=part,reason="zaman adını niteleyen iyelikli sıfat-fiil")
        if seq[j]["address"]==v["anchor"] or predicate_keys(seq[j]):
            break
    return v

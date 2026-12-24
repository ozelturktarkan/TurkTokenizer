"""P467'de ertelenmiş konumlar için iki ek bağlam. Adres ve etiket alınmaz."""
from experiments.p453_arac_adi.bag import unpack, lower
from experiments.p467_kisi_istek_iyelik.bag import FLAGS


def extend(seq,i,old,rules):
    u = seq[i]
    if old["branch"] or not u["word"] or u["group"] is None or not u["complete"]:
        return old
    forms = old["forms"]

    def choose(code,idx,why,keys):
        gate = rules.review(u["address"],u["keys"],FLAGS[code],source="P468 · ayrı kişi kontrolü")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[code]:
            raise ValueError(code)
        supported = sorted(set(keys)&set(gate["compatible"]))
        return dict(old,branch=code,anchor=idx,reason=why,supported=supported) if supported else old

    def bare(v):
        return bool(v["complete"] and v["keys"]) and all(unpack(k)[1:]==("NOUN",(),"NOUN") for k in v["keys"])
    if (i>=3 and forms["K09.1"] and seq[i-2]["raw"]=="," and
            all(w["group"]==u["group"] for w in seq[i-3:i]) and bare(seq[i-3]) and bare(seq[i-1])):
        objects = [k for k in forms["K09.1"] if unpack(k)[0] in
                   {"ek","dik","al","sat","topla","taşı","ye","oku","yaz","yetiştir","yap","koy","çiz"}]
        if objects:
            return choose("K09.1",i-1,"sıralı iki eksiz nesne",objects)
    if forms["K09.2"] and not forms["K09.1"] and i>=4 and lower(seq[i-1]["raw"])=="bir":
        for j in range(i-4,max(-1,i-8),-1):
            if not all(w["group"]==u["group"] and w["aligned"] for w in seq[j:i]):
                continue
            if not all(w["word"] for w in seq[j+2:i]) or not seq[j+1]["raw"].isdigit():
                continue
            if not any(unpack(k)==("ben","PRON",(),"PRON") for k in seq[j]["keys"]):
                continue
            if not any("FOR" in unpack(k)[2] and unpack(k)[3]=="ADJ" for k in seq[j+2]["keys"]):
                continue
            if not all(any(unpack(k)[3] in ("ADJ","NOUN","DET") for k in w["keys"])
                       and lower(w["raw"]) not in ("ama","fakat","ve") for w in seq[j+3:i]):
                continue
            return choose("K09.2",j,"ben, sayı ve süre sıfatı",forms["K09.2"])
    return old

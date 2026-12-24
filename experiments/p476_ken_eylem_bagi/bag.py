"""P470 izinden hareketle olası zaman başlarını karşılaştır. Hedefler ölçümde açılır."""
from experiments.p468_zaman_eylem_zinciri.bag import (
    FLAGS, MOTION, OBJECT, frame, lower, paths, unpack,
)

QUOTES = {'"', "“", "”"}
END = {".", "!", "?", "…", "..."}
BOUND = {"ama", "fakat", "oysa", "çünkü"}
NONHEAD = {"ile", "eğer", "bile", "diye", "kadar", "ve", "için", "gibi", "göre", "da", "de", "mi", "mı"}
REPORT = {"de","söyle","sor","anlat","bağır","mırıldan","seslen","düşün","duy","fısılda","haykır","ekle","yanıtla"}
BRIDGE = {"için","üzere","gibi","kadar","rağmen","dolayı","sonra","önce"}


def raw(u):
    return lower(u["raw"])


def near(seq,i,j):
    return 0<=j<len(seq) and seq[i]["group"] is not None and seq[i]["group"]==seq[j]["group"]


def successor(sid):
    doc,n = sid.rsplit(".",1)
    return doc+"."+str(int(n)+1)


def quoted(seq,i):
    # Alıntıdan sonra yalnız aynı kayıtta kapanmayan bölüm sonraki cümleye açılır.
    marks = [j for j in range(i+1,len(seq)) if seq[j]["raw"] in QUOTES]
    if len(marks)%2 and any(x["raw"] in END for x in seq[marks[-1]+1:]):
        return marks[-1]
    return None


def govern(u):
    # Çekim gibi görünen sıfat-fiili ve tek başına istek olasılığını geride tut.
    if raw(u) in NONHEAD:
        return 0,[]
    best = 0
    paths_out = []
    for k in paths(u):
        root,pos,t,end = unpack(k)
        if end!="VERB" or not any(x.startswith("AGR_") for x in t):
            continue
        if any(x.startswith(("PART_","VN_","CONV_","INF_")) for x in t):
            continue
        rank = 0
        if pos=="VERB" and any(x.startswith("TAM_") for x in t):
            if "TAM_OPT" in t:
                continue
            if "TAM_IMP" in t:
                if "AGR_2_SING" in t:
                    continue
                rank = 5
            elif "TAM_COND" in t and not any(x.startswith("COP_") for x in t):
                rank = 2
            elif ("TAM_AOR" in t or "TAM_EVID" in t) and "AGR_3_SING" in t and not any(x.startswith("COP_") for x in t):
                rank = 3
            else:
                rank = 5
        elif any(x in {"COP_PAST","COP_COND","COP_EVID"} for x in t):
            rank = 4
        elif "COP_GENERAL" in t and len(paths(u))==1:
            rank = 2
        if rank>best:
            paths_out,best = [],rank
        if rank==best and rank:
            paths_out.append(k)
    return best,paths_out


def report_paths(keys):
    return [k for k in keys if unpack(k)[1]=="VERB" and unpack(k)[0] in REPORT]


def nonfinite(seq,i,j):
    u = seq[j]
    right = raw(seq[j+1]) if near(seq,i,j+1) else ""
    selected = []
    for k in paths(u):
        root,pos,t,end = unpack(k)
        if pos!="VERB":
            continue
        rank = 0
        if "CONV_INCA" in t and j==i+1:
            rank = 8
        elif "CONV_IP" in t and j-i<=4 and (right=="," or j==i+1 or root in {"dur","otur","kalk"}):
            rank = 7
        elif "PART_AN" in t and end=="ADJ" and (j==i+1 or (j-i<=4 and raw(seq[j-1])=="ile")):
            rank = 6
        elif "PART_DIK" in t and any(a.startswith("POSS_") for a in t) and j-i<=7:
            if j==i+1 or any(a in {"CASE_ACC","CASE_ABL"} for a in t) or right in {"tartışması","haber","gerek"}:
                rank = 6
        elif "VN_MA" in t and any(a.startswith("POSS_") for a in t) and (right in {"için","gerek"} or j==i+1):
            rank = 6
        elif "INF_MAK" in t and right.startswith("zorunda"):
            rank = 6
        if rank:
            selected.append((rank,k))
    if not selected:
        return 0,[]
    best = max(s for s,k in selected)
    return best,[k for s,k in selected if s==best]


def continuation(seq,i,extra):
    if not extra or quoted(seq,i) is None:
        return
    stop = next((j for j,u in enumerate(extra[:24]) if u["raw"] in QUOTES),None)
    if stop is None or stop+1>=len(extra):
        return
    tail = extra[stop+1:]
    if raw(tail[0])!="diye" and not any(unpack(k)[0] in REPORT for k in paths(tail[0])):
        return
    for u in tail[:7]:
        if u["raw"] in END|QUOTES or raw(u) in BOUND:
            break
        strength,keys = govern(u)
        if strength>=4:
            return u,keys,"alıntının sonraki kayıtta kapanması"


def local(seq,i,old):
    n = len(seq)
    prior = next((j for j,u in enumerate(seq) if u["address"]==old["anchor"]),None)
    floor = 0
    if prior is not None:
        score,keys = govern(seq[prior])
        floor = score
        if old["reason"] in {"bulunma ve koşullu ek-fiil","zaman adını niteleyen iyelikli sıfat-fiil"}:
            return
    if i==1 and n>2 and seq[0]["raw"].isupper() and seq[1]["raw"].isupper() and not seq[2]["raw"].isupper():
        key = [k for k in paths(seq[0]) if "CASE_DAT" in unpack(k)[2]]
        if key:
            return seq[0],key,"başlıkta yön"
    if near(seq,i,i+1) and raw(seq[i+1]) in {"ve",":"} and i>=2:
        for j in range(i-1,max(-1,i-5),-1):
            if not near(seq,i,j) or seq[j]["raw"] in END:
                break
            rank,keys = govern(seq[j])
            if rank>=5 and (raw(seq[i-1])=="ve" or raw(seq[i+1])=="ve"):
                return seq[j],keys,"solda tamamlanmış yargı"
    choices = []
    inside = False
    apart = False
    for j in range(i+1,min(i+35,n)):
        x = seq[j]
        r = raw(x)
        if x["raw"] in QUOTES:
            inside = not inside
            continue
        if inside:
            continue
        if not near(seq,i,j):
            if x["raw"] in END:
                break
            if not x["word"]:
                continue
            break
        if r in END|BOUND:
            break
        if r=="-" and (apart or any(y["raw"]=="-" for y in seq[j+1:j+13])):
            apart = not apart
            continue
        if apart:
            continue
        val,keys = govern(x)
        nf,nkeys = nonfinite(seq,i,j)
        following = raw(seq[j+1]) if j+1<n else ""
        if nf>val:
            choices.append((nf,-j,x,nkeys,"yakın fiilimsi"))
        elif val:
            if following in BRIDGE or (following=="bir" and val<=3):
                continue
            if following in END or j==n-1:
                val += 1
            if any(unpack(k)[0] in REPORT for k in keys) and any(y["raw"] in QUOTES for y in seq[i+1:j]):
                val += 1
            choices.append((val,-j,x,keys,"çekim ve yargı sınırı"))
    if choices:
        rank,neg,x,keys,reason = max(choices,key=lambda z:z[:2])
        if prior is None and rank>=4:
            return x,keys,reason
        if prior is not None and -neg!=prior:
            if reason=="yakın fiilimsi" and (rank>=7 or floor<=3 or -neg==i+1 or "CASE_ABL" in unpack(keys[0])[2]):
                return x,keys,reason
            if floor<=3 and rank>=max(4,floor+2):
                return x,keys,reason
    if prior is None and not inside:
        for j in range(i-1,max(-1,i-14),-1):
            if not near(seq,i,j) or seq[j]["raw"] in END|QUOTES or raw(seq[j]) in BOUND:
                break
            val,keys = govern(seq[j])
            if val==5:
                reports = report_paths(keys)
                if reports:
                    return seq[j],reports,"soldaki aktarım fiili"
                break


def evaluate(seq,i,old,extra,rules):
    if old["branch"] not in (None,"K12.1") or old["position"] in rules.controls:
        return old,old
    verbal = [k for k in paths(seq[i]) if unpack(k)[1]=="VERB" and unpack(k)[3]=="ADV"
              and unpack(k)[2][-2:]==("TAM_AOR","CONV_KEN")]
    if not verbal:
        return old,old

    def proposal(option):
        if not option:
            return old
        head,heads,reason = option
        if head["address"]==old["anchor"]:
            return old
        prior = raw(seq[i-1]) if i else ""
        # Hemen soldaki çekimli aktarım fiili kendi başına bağlam kanıtıdır.
        left_report = i>0 and head is seq[i-1] and bool(report_paths(heads))
        valid = [k for k in verbal if old["branch"] or frame(seq,i,unpack(k)[0]) or
                 (unpack(k)[0] in MOTION|OBJECT|{"et","bat","doğ"} and
                  (left_report or not i or prior in {",","ve","de","da","diye","gibi",";","-",'"'} or
                   prior.endswith(("ye","ya","la","le","lar","ler")) or
                   any(unpack(x)[3] in {"NOUN","PROPN","PRON","ADJ","ADV"} for x in paths(seq[i-1]))
                   or reason.startswith("alıntı")))]
        if not valid:
            return old
        signals = FLAGS["K12.1"]
        gate = rules.review(old["position"],old["kept"],signals,source="P476")
        if gate["applied"] or [b["code"] for b in gate["branches"]]!=["K12.1"]:
            raise ValueError("K12.1")
        supported = sorted(set(valid)&set(gate["compatible"]))
        if not supported:
            return old
        return dict(old,branch="K12.1",anchor=head["address"],anchor_keys=heads,signals=signals,
                    supported=supported,reason=reason,frame=old["frame"] or (seq[i-1]["address"] if i else None))
    here = proposal(local(seq,i,old))
    cross = continuation(seq,i,extra)
    if cross and (not here["branch"] or here["anchor"] in {u["address"] for u in seq[:i]}):
        return here,proposal(cross)
    return here,here

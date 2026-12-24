"""Saf 9/3 durum geçişi. Yalnız tamamlanmış yinelemelerin doğrulama kayıtlarını görür."""
import math
from experiments.p543_kontrollu_a3.dosya import require


def update(history,current,rule):
    docs=current["documents"]
    require(len(docs)==17 and current["iteration"]>0 and
            all(math.isfinite(x) and x>=0 for x in [current["train"],current["macro"],current["micro"],*docs.values()]),
            "Doğrulama kaybı geçersiz")
    last=history[-1] if history else None
    best=next((w for w in reversed(history) if w["improved"]),None)
    delta=rule["min_delta"]
    if last:
        require(last["iteration"]<current["iteration"] and not last["stop"] and best is not None and
                set(best["documents"])==set(docs),"Sayaç sırası")
    improved=best is None or current["macro"]<=best["macro"]-delta
    worse=sum(docs[k]>=best["documents"][k]+delta for k in docs) if best else 0
    flags=[False]*4
    if last:
        flags=[current["train"]<last["train"],
               current["macro"]>=last["macro"]+delta,
               current["macro"]>=best["macro"]+max(.001,.01*best["macro"]),worse>=9]
    normal=0 if improved else last["normal"]+1
    joker=last["joker"]+1 if last and not improved and all(flags) else 0
    reasons=[]
    if joker>=rule["joker_patience"]: reasons.append("joker")
    if normal>=rule["patience"]: reasons.append("sabır")
    return dict(current,evaluation=len(history)+1,improved=improved,
            best_iteration=current["iteration"] if improved else best["iteration"],
            normal=normal,joker=joker,worse_documents=worse,joker_conditions=flags,
            stop=reasons[0] if reasons else "",reasons=reasons)

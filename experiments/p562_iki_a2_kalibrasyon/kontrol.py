"""Yapay başlatıcı kontrolleri. Kayıtlı veri veya optimizasyon kullanmaz."""
import math
from types import SimpleNamespace
from a23.runtime import BoundGate,Tokenizer
import numpy as np
from experiments.p543_kontrollu_a3.dosya import require
from .hazirla import A1
from .kalibrasyon import lower,accepted,choose,map_loss,probabilities,identity,bind
from .yollar import eligibility,Probe,label
from .olcum import metrics,calibration

def tests(cfg):
    passed=[]
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)
    rule=cfg["threshold"]
    check("P560 katsayıları",(cfg["baseline_l2"],cfg["residual_l2"],cfg["maxiter_per_fit"])==(.001,.01,200))
    check("Beş kat",cfg["calibration"]["folds"]==5)
    check("Eşik ilkesi",(rule["min_lower"],rule["min_accepted"],rule["min_docs"])==(.99,300,5))
    def sample(n,docs=5):
        return [dict(role="threshold",document=str(i%docs),correct=True,p=.9) for i in range(n)]
    check("Puan yok",choose([],rule)["value"] is None)
    check("299 kabul",choose(sample(299),rule)["value"] is None)
    check("Dört belge",choose(sample(500,4),rule)["value"] is None)
    check("Wilson alt sınırı",.99<lower(300,300,rule["z"])<1.)
    check("Tam kesim",choose(sample(300),rule)["value"]==0.)
    s=sample(300)
    s.append(dict(s[-1],p=.7,correct=False))
    check("Orta nokta",math.isclose(choose(s,rule)["value"],.8))
    s[-1]["p"]=.9
    check("Eşit puan bölünmez",choose(s,rule)["value"] is None)
    s[-1]["correct"]=None
    check("Belirsiz paydada",choose(s,rule)["value"] is None)
    s=sample(1000)
    s[-1]["correct"]=None
    s.append(dict(s[0],p=None))
    cut=choose(s,rule)
    check("Belirsiz ayrı",cut["unknown"]==1 and cut["wrong"]==0 and cut["n"]==1000)
    check("Kapalı eşik",not accepted(1.,None))
    check("Puanlanamayan",not accepted(None,0.))
    check("Eşiğe eşit puan",accepted(.9,.9))
    cal=dict(a=1.,b=0.)
    check("Özdeş olasılık",probabilities(0.,cal)==(.5,.5,0.))
    check("Taşma koruması",probabilities(1000.,cal)[1]==1 and probabilities(-1000.,cal)[1]==0)
    z=np.array([-1.,0.,1.])
    y=np.array([0.,1.,1.])
    w=np.array([.8,.2])
    loss,g=map_loss(w,z,y)
    numeric=[(map_loss(w+step,z,y)[0]-map_loss(w-step,z,y)[0])/2e-6 for step in np.eye(2)*1e-6]
    check("Olasılık gradyanı",loss>0 and np.allclose(g,numeric,atol=1e-8))
    guard=BoundGate(Probe(),scorer_id="test",a1_contract_id=A1,model_id="probe")
    dec=dict(known_name_ambiguity=dict(veto=False),context_evidence={"active":True})
    p=dict(decision=dec,boundary=dict(allowed=True),search_complete=True,encodable=True)
    def allowed(**kw):
        return eligibility("örnek",dict(p,**kw),guard)[0]
    check("Geçerli aday",allowed())
    check("Aday yok",not allowed(decision=None))
    check("Arama eksik",not allowed(search_complete=False))
    check("Kodlanamayan",not allowed(encodable=False))
    check("Sınır",not allowed(boundary=dict(allowed=False,reason="boundary")))
    check("Özel ad",not allowed(decision=dict(dec,known_name_ambiguity=dict(veto=True))))
    check("Eksik kanıt",not allowed(decision=dict(dec,context_evidence=None)))
    scorer=SimpleNamespace(model_id="other",a1_contract_id=A1)
    try:
        Tokenizer(scorer=scorer,gate=guard)
    except ValueError as exc:
        rejected=str(exc)=="A2_A3_MODEL_PAIR_MISMATCH"
    else:
        rejected=False
    check("Çapraz bağ reddi",rejected)
    model=dict(arm="A",a1_contract_id=A1,scorer_id="test",threshold={"value":.9})
    check("Eşik kimliğe dahil",identity(model)!=identity(dict(model,threshold={"value":None})))
    row=dict(accepted=False,route="BPE",correct=True,eligible=True,document="x",status="unique",
             ids=2,split=False,p0=1.,p=1.,logit=1000.,calibrated_logit=1000.)
    data=[row,dict(row,eligible=False),dict(row,route="MORPH",accepted=True,correct=None),
          dict(row,accepted=True,route="MORPH",status="root_gap",correct=False)]
    totals=metrics(data)
    check("Gereksiz ret",totals["unnecessary"]==1 and totals["blocked_correct"]==1)
    check("Yanlış ve belirsiz",totals["wrong_accept"]==totals["unknown_accept"]==1)
    check("Aday eksikliği",totals["gap_accept"]==1 and totals["a3_mismatch"]==0)
    unknown=metrics([data[2],dict(row,status="root_gap",correct=None)])
    check("Belirsiz kabul ve ret",unknown["unknown_accept"]==unknown["unknown_rejected"]==1
          and unknown["a3_mismatch"]==unknown["gap"]==unknown["wrong_accept"]==0)
    wrong=dict(row,status="multiple",correct=False)
    present=metrics([wrong,dict(wrong,accepted=True,route="MORPH")])
    check("Aday varken A3 yanlışı",present["a3_mismatch"]==2 and present["gap"]==0
          and present["wrong_rejected"]==present["wrong_accept"]==1)
    absent=metrics([data[3],dict(row,status="path_gap",correct=False)])
    check("Eksik adayda kabul ve ret",absent["gap"]==2 and absent["gap_accept"]==1
          and absent["a3_mismatch"]==0 and absent["wrong_rejected"]==1)
    check("Çoklu BPE",totals["multi_bpe"]==totals["bpe"]==2 and totals["split"]==0)
    check("Sabit koruma ayrımı",label(data[1])!=label(row))
    stats,bins=calibration(data,"A","calibrated")
    check("On aralık",len(bins)==10 and bins[-1]["n"]==2 and stats["n"]==2)
    check("Boş aralık",bins[0]["agreement"] is None)
    return passed

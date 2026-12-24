"""Her ara karar yalnız aynı cümlenin mevcut aday ve komşularından hesaplanır."""
import json
from experiments.p543_kontrollu_a3.dosya import require
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p574_yanlis_kabul import izler as p574
from experiments.p575_iyelik_ve_ek_kararlar import izler as p575
from experiments.p576_yirmi_alternatif import izler as p576
from experiments.p577_ek_karar_ve_ikileme import izler as p577
from experiments.p578_tum_adaylar import izler as p578
from experiments.p579_baglam_ve_koruma import izler as p579
from experiments.p580_zayif_kanit import izler as p580
from experiments.p581_yuklem_ve_kosul import izler as p581
from experiments.p582_esit_adaylar import izler as p582
from experiments.p583_yer_zamiri_ve_koruma import izler as p583
from experiments.p584_iki_aday import izler as p584
from experiments.p585_esit_liderler import izler as p585
from experiments.p586_ne_ve_kalip import izler as p586
from experiments.p587_dort_grup import izler as p587
from experiments.p588_ile_ve_ozel_ad import izler as p588
from experiments.p589_dort_grup_baglam import izler as p589
from experiments.p590_fiil_ve_token import izler as p590
from experiments.p591_sabit_dizi_tur import izler as p591
from experiments.p592_dort_grup_kaynak import izler as p592
from experiments.p593_baglam_ve_ucuncu_okuma import izler as p593
from experiments.p594_karsit_baglam import izler as p594
from experiments.p596_iyelik_ve_yuklem import izler as p596
from experiments.p597_coklu_fiziksel_yol import izler as p597


def snapshot(obj):
    # Eski aşamaların veri sözleşmesinde demetler listeye dönüşür. Dosya erişimi yok.
    return json.loads(pack(obj))


def first(plan,spans,alternatives,physical):
    prior,extra = {},{}
    for j,v in alternatives.items():
        i = int(j)
        s = spans[i]
        if s["route"]!="MORPH" or not v["alt"] or not v["alt_ids"]:
            continue
        raw = plan.text[s["start"]:s["end"]]
        require(s["chosen"]==v["chosen"] and physical.candidate(raw,s,v["alt"])==v["alt_ids"],
                j+" · P567 rakip yolu")
        left,right = (p574.neighbors(plan.text,plan.units,spans,i,step) for step in (-1,1))
        args = (s["chosen"],v["alt"],s["keys"],left,right)
        arms,reason = p574.proposal(*args)
        item = dict(key=s["chosen"],alt=v["alt"],ids=v["alt_ids"],arms=list(arms),reason=reason)
        prior[j] = item
        if "iyelik" not in arms and "ortak" in arms:
            use,family,why = p575.decision(*args)
            extra[j] = dict(item,arms=list(use),family=family,why=why)
    return prior,extra


def merge(archive,trace,original=None):
    result = {}
    for j,d in archive.items():
        entry = trace[j]
        out = dict(d,base_lock=entry["lock"],applied=entry["decisions"]["genis"]["arms"])
        if original is not None:
            s = original[int(j)]
            out.update(original=s["chosen"],original_ids=s["ids"])
        result[j] = out
    return result


def select(plan,base,alternatives,physical,words):
    """Aynı aşamadaki tüm öneriler aynı başlangıç bağlamını görür."""
    text = plan.text
    changes = {}
    current = base

    def step(name,next_spans):
        nonlocal current
        for i,(s,t) in enumerate(zip(current,next_spans,strict=True)):
            if s is t:
                continue
            require((s["start"],s["end"],s["route"])==(t["start"],t["end"],t["route"]),
                    name+" · rota veya sınır değişti")
            if (s["chosen"],s["ids"])!=(t["chosen"],t["ids"]):
                require(t["route"]=="MORPH" and t["chosen"] in s["keys"] and t["ids"]==t["chosen_ids"],
                        name+" · kabul edilmiş aday yolu")
                changes.setdefault(str(i),[]).append(name)
        current = next_spans
        return current

    prior,extra = first(plan,base,alternatives,physical)
    step("P574",p574.project(base,prior,"iyelik"))
    step("P575",p574.project(current,extra,"baglam"))
    pending = p576.proposal_trace(text,current,prior,physical)
    paths = p576.views(current,pending)
    step("P576",paths["yapisal"])
    split = p577.partition(text,current,pending)
    step("P577",p577.views(paths,split)["ek"])

    # Tek bir P578 aday havuzu. Takip eden aşamalar aynı fiziksel yolları kullanır.
    pool = snapshot(p578.sentence(text,current,physical,{},words))
    p79 = p579.inspect(text,current,pool)
    step("P579",p579.views(current,p79)["baglam"])
    weak = snapshot(p580.inspect(text,current,pool))
    prior80 = p580.views(current,weak)
    p81 = p581.inspect(text,current,weak)
    step("P581",p581.views(prior80,p81)["kosul"])
    ties = snapshot(p582.inspect(text,current,pool))
    sides = p582.views(current,ties)
    step("P582",sides["dar"])
    p83 = p583.inspect(text,sides,ties)
    step("P583",p583.views(sides,p83)["baglam"])
    pairs = snapshot(p584.inspect(text,current,ties,pool))
    base84 = step("P584",p584.views(current,pairs)["genis"])
    p85 = p585.inspect(text,current,ties,pool,pairs)
    step("P585",p585.views(current,p85)["genis"])
    p86 = p586.inspect(text,base84,current,pool)
    step("P586",p586.views(current,p86)["baglam"])
    p87 = snapshot(p587.inspect(text,current,pool))
    systems = p587.views(current,p87)
    step("P587",systems["ipucu"])
    p88 = p588.inspect(text,systems,p87,pool)
    step("P588",p588.views(current,p88)["ad"])
    archive = snapshot(p589.inspect(text,current,p87,pool))
    step("P589",p589.views(current,archive)["genis"])
    # P590–P592 daima P589'un taze aday kanıtlarını kullanır.
    for name,module in (("P590",p590),("P591",p591),("P592",p592),("P593",p593),("P594",p594)):
        trace = snapshot(module.inspect(text,current,archive,pool))
        before = current
        step(name,module.views(current,trace)["genis"])
        if name in ("P592","P593","P594"):
            archive = merge(archive,trace,before if name=="P594" else None)

    # P596, P595'in ölçütlerini P594 genişe uygular. P595 ayrıca uygulanmaz.
    trace96 = snapshot(p596.inspect(text,current,archive,pool))
    step("P596",p596.views(current,trace96)["genis"])
    trace97 = p597.inspect(text,current,trace96,pool,physical,{})
    step("P597",p597.views(current,trace97)["genis"])
    return current,changes,pool

"""İzler kapandıktan sonra kaynak anahtarlarını ve koruma gruplarını aç."""
from collections import Counter,defaultdict
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.izler import stream
from experiments.p511_bulunma_iyelik.olcum import export,cell
from .bag import MODES,SECOND,THIRD
from .hazirla import RUN,BASE,PREV,read,require,table
from .dosya import save

COLS=("address","raw","form","group","kind","document","drop","reference","previous","person","proposal",
      "effect","local","joint","wide","reason","adv","cases","rivals","left","genitive","event","pronoun",
      "initial","comma","content","verb","offset","verb_keys","opening","detached","selector","choice",
      "retained_choice","gold","context")
KEEP=("address","raw","document","drop","panel","previous","person","reference","proposal","effect",
      "selector","choice","retained_choice","gold","context")
LISTS=("genitive","verb_keys","rivals","cases")


def effect(group,kind,active):
    if group=="çelişki":
        return "zarfla uyuştu" if active else "çelişki sürüyor"
    if group=="uyum":
        return "uyum kaybı" if active else "korundu"
    if not active:
        return "ertelendi"
    return "yeni zarf uyumu" if kind=="zarf" else "yeni yanlış zarf"


def measure(xs,field):
    z=[r for r in xs if r[field]]
    corrected=sum(r["group"]=="çelişki" for r in z)
    lost=sum(r["group"]=="uyum" for r in z)
    good=sum(r["group"]=="erteleme" and r["kind"]=="zarf" for r in z)
    bad=sum(r["group"]=="erteleme" and r["kind"]!="zarf" for r in z)
    require(len(z)==corrected+lost+good+bad,"Zarf paydası")
    return dict(n=len(xs),proposed=len(z),corrected=corrected,
        unresolved=sum(r["group"]=="çelişki" for r in xs)-corrected,
        lost=lost,kept=sum(r["group"]=="uyum" for r in xs)-lost,
        new_right=good,new_wrong=bad,still_pending=sum(r["group"]=="erteleme" for r in xs)-good-bad,
        adverb_right=corrected+good,adverb_wrong=lost+bad,
        prior_at_risk=sum(r["selector"]=="match" and r["kind"]!="zarf" for r in z),
        risk_match_fixed=sum(r["selector"]=="match" and r["group"]=="çelişki" for r in z),
        second_risk=sum(r["reference"]==SECOND for r in z),
        other_noun_risk=sum(r["kind"]=="diğer ad" for r in z))


def summarize(out,checks,tick):
    traces={r["address"]:r for r in stream(out/"izler.jsonl.gz")}
    prev={r["address"]:r for r in stream(RUN/"izler.jsonl.gz")}
    panel={r["adres"]:r for r in table(PREV/"zarf_adayi_2339.tsv")}
    source={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    require(traces.keys()==prev.keys()==source.keys() and
            {a for a,t in traces.items() if t["panel"]}==panel.keys(),"P517 iz ve adres kapsamı")
    tick("Kaynak karşılaştırması · kişi, eksiz zarf ve diğer ad yolları")
    main=[]
    protected=[]
    forms=defaultdict(list)
    for a,t in traces.items():
        b=source[a]
        paired=b["support"]=="eş çift"
        old=t["previous"]
        require(t["raw"]==b["raw"]==prev[a]["raw"] and old==prev[a]["person"],a)
        r={k:b[k] for k in ("reference","document","gold","choice","selector","context","drop")}
        r.update(t)
        r.update(retained_choice=b["choice"])
        if t["panel"]:
            saved=panel[a]
            require(t["document"]==b["document"] and saved["kişi_önerisi"]==old and t["adv"]==saved["zarf_adayı"]
                    and saved["küçük_harf"]==t["form"] and t["left"]==prev[a]["left"]
                    and cell(t["left"])==saved["sol_komşu"],a+" panel")
            kind="iyelik" if paired else "zarf" if t["adv"]==b["gold"] else "diğer ad"
            group=("uyum" if old==b["reference"] else "çelişki") if old else "erteleme"
            require(saved["durum"]=={"uyum":"iyelik uyumu","çelişki":"zarfla çatışma","erteleme":"çekimser"}[group]
                    and (not old or (group=="uyum" and paired) or (group=="çelişki" and kind=="zarf"))
                    and b["gold"] and (kind!="diğer ad" or b["support"]=="başka yol"),a+" grup")
            require((not t["local"] or t["joint"]) and (not t["joint"] or t["wide"])
                    and t["person"]==("" if t["joint"] else old)
                    and t["proposal"]==(t["adv"] if t["joint"] else ""),a+" karar")
            r.update(group=group,kind=kind,effect=effect(group,kind,t["joint"]))
            for name in LISTS:
                r[name]=key(r[name])
            main.append(r)
            forms[t["form"]].append(r)
        else:
            require(old==t["person"],a+" panel dışı")
            r.update(proposal="",effect="kapsam dışı, korundu")
        if old and paired and old==b["reference"]:
            protected.append(r)
    def addresses(xs):
        return [r["address"] for r in xs]
    def group(name):
        return [r for r in main if r["group"]==name]
    risk,wins,pending=map(group,("çelişki","uyum","erteleme"))
    clean=[r for r in main if not r["drop"]]
    mixed=[r for r in main if len({v["kind"] for v in forms[r["form"]]})>1]
    changed=[r for r in main if r["joint"]]
    matched={a for a,r in source.items() if r["selector"]=="match"}
    eligible={a for a,r in source.items() if r["support"]=="eş çift"}
    require(all(source[a]["gold"]==source[a]["choice"] for a in matched),"Eski tam seçim")
    require(set(addresses(protected))=={r["address"] for r in table(RUN/"koruma_1786.tsv")} |
            {r["address"] for r in table(RUN/"ana_1059.tsv") if r["signal"]},"P517 korumaları")
    require(set(addresses(protected)) & panel.keys()==set(addresses(wins)),"Kesişim")
    kinds=Counter(r["kind"] for r in main)
    totals=dict(traced=len(traces),paired=len(eligible),main=len(main),clean=len(clean),forms=len(forms),
        writings=len({r["raw"] for r in main}),documents=len({r["document"] for r in main}),noun=kinds["iyelik"],
        adverb=kinds["zarf"],other=kinds["diğer ad"],risks=len(risk),wins=len(wins),pending=len(pending),
        protected=len(protected),matched=len(matched),main_matched=len(matched & panel.keys()),
        risk_matched=len(matched.intersection(addresses(risk))),mixed=len(mixed),excluded=read(out/"girdiler.json")["excluded"])
    require(totals==read(out.parents[1]/"hedefler.json")["expected"],"P517 paydaları")
    tick("Karşılaştırmalar, kayıplar, ertelemeler ve eski seçimler")
    groups={name:{f:measure(xs,f) for f in MODES} for name,xs in
            (("main",main),("clean",clean),("mixed",mixed),("pending",pending),("risks",risk),("wins",wins))}
    joint=groups["main"]["joint"]
    lost=[r for r in protected if r["person"]!=r["previous"]]
    global_kept=sum(traces[a]["person"]==source[a]["reference"] for a in eligible)
    global_bad=sum(bool(traces[a]["person"]) and traces[a]["person"]!=source[a]["reference"] for a in eligible)
    require(len(lost)==joint["lost"] and len(protected)==global_kept+len(lost) and global_bad==8,
            "Panel dışı kişi kapsamı")
    totals.update(corrected=joint["corrected"],lost=len(lost),kept=global_kept,existing_mismatches=global_bad,
                  proposed=len(changed),right=joint["adverb_right"],wrong=joint["adverb_wrong"],
                  new_wrong=joint["new_wrong"],match_risk=joint["prior_at_risk"],changed_choices=0)
    for name,xs in (("ana_2339",main),("celiski_22",risk),("uyum_112",wins),("ertelemeler_2205",pending),
                    ("degisimler",changed),("cift_okuma_204",mixed)):
        export(out/(name+".tsv"),xs,COLS)
    export(out/"koruma_1834.tsv",protected,KEEP)
    byform=[]
    for w,xs in sorted(forms.items()):
        k=Counter(r["kind"] for r in xs)
        byform.append(dict(form=w,noun=k["iyelik"],adverb=k["zarf"],other=k["diğer ad"],**measure(xs,"joint")))
    export(out/"bicimler_39.tsv",byform,list(byform[0]))
    save(out/"kontroller.json",dict(checks=checks,risks=addresses(risk),wins=addresses(wins),
         protected=addresses(protected),lost=addresses(lost),changed=addresses(changed),
         new_wrong=addresses([r for r in pending if r["effect"]=="yeni yanlış zarf"]),
         prior_at_risk=addresses([r for r in changed if r["selector"]=="match" and r["kind"]!="zarf"]),
         applied=False,labels_changed=False))
    return dict(phase="P518",source_run=RUN.name,checks=checks,totals=totals,groups=groups,
        reasons=Counter(r["reason"] for r in main),by_form=byform,agent_draft=True,applied=False,
        production_changed=False,training_applied=False,calibration_applied=False,sealed_test_used=False,
        independent_evaluation=False,model_scored=False,labels_changed=False)

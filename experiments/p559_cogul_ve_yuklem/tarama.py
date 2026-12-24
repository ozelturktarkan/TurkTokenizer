"""P557 aday kayıtlarını kullanır. Kaynakla karşılaştırma öneriler kapandıktan sonradır."""
from experiments.p543_kontrollu_a3.dosya import read,require,save,digest
from .hazirla import RUN,HERE,h
from .bag import choices,ambiguous,decide,predicate


def trace(out,tag):
    from experiments.p543_kontrollu_a3.ozellik import Scorer
    from experiments.p557_eylem_adi_ve_yuklem.tarama import context_job
    scorer=Scorer(h.P543/"A",digest(h.arch.HERE/"preparation.json"))
    require(scorer.model_id==read(HERE/"plan.json")["components"]["inner_A"],"P543 A kimliği")
    frozen=read(RUN/"bag_izleri.json")
    raw=read(h.prev.HERE/"girdiler.json")["rows"]
    records={}
    for src in raw:
        sid,j=src["marker"].rsplit("/",1)
        i=int(j)-1
        addr=f"{sid}/{i}"
        # Sözcük sınırları için P557'nin kaynak adresini kullan.
        require(addr not in records and addr in frozen,addr+" adres")
        t=frozen[addr]
        paths=choices(t)
        scores={}
        left=[]
        if ambiguous(paths):
            job,unit=context_job(src)
            words=job[2].words(unit)
            require(t["raw"]==words[unit.index]==src["context"].split(" ")[i],addr+" sözcük")
            left=src["context"].split(" ")[:i]
            keys=tuple(sorted(v["key"] for v in paths))
            scores=dict(zip(keys,scorer.score(tuple(words),unit.index,keys).total,strict=True))
        records[addr]=dict(choice=decide(paths,left,scores),scores=scores,
                           link=predicate(t["link"],t["offsets"]) if t["active"] else None)
    require(records.keys()==frozen.keys() and len(records)==109,"109 doğal konum")
    save(out/"oneriler.json",records)
    save(out/"oneri_makbuzu.json",dict(phase="P559",preparation=tag,model=scorer.model_id,
         source=digest(RUN/"bag_izleri.json"),proposals=digest(out/"oneriler.json")))

"""Independent roles-first exhaustive oracle and authored engineering diagnostics.
No human gold; no language-model score; no held-out corpus access.
"""
import copy,itertools,json,random
def key(root,pos,events=(),final=None):
    return json.dumps([root,pos,[[m,"-"] for m in events],final or pos],ensure_ascii=False,separators=(",",":"))
def nominal(root="çocuk",case="Nom",person=3,plural=False,poss=None):
    pos="NOUN"
    if person!=3:root={1:("biz" if plural else "ben"),2:("siz" if plural else "sen")}[person];pos="PRON"
    ev=(["NUMBER_PL"] if plural and pos=="NOUN" else [])
    if poss:ev+=["POSS_%d_%s"%(poss[0],"PLUR" if poss[1] else "SING")]
    if case!="Nom":ev+=["CASE_"+{"Acc":"ACC","Gen":"GEN","Dat":"DAT"}[case]]
    return key(root,pos,ev),dict(kind="nom",case=case,person=person,plural=plural,poss=poss)
def verb(root="oku",person=3,plural=False):
    return key(root,"VERB",["TAM_PAST","AGR_%d_%s"%(person,"PLUR" if plural else "SING")]),dict(kind="verb",root=root,person=person,plural=plural)
def fixture(pools,words=None):
    words=words or ["sözcük"+str(i) for i in range(len(pools))]
    raw=" ".join(words)+".";start=0;tokens=[];meta=[]
    for word,pool in zip(words,pools):
        pool=dict(pool);meta.append(pool)
        tokens.append(dict(raw=word,start=start,end=start+len(word),search_complete=True,
            candidates=[dict(key=k,score=float(j)-7.5) for j,k in enumerate(pool)]))
        start+=len(word)+1
    return dict(raw=raw,tokens=tokens,surface_supported=True,node_budget=200000,candidate_source="Synthetic fixture; native surface provenance not asserted"),meta
def agree(a,b):
    return a["person"]==b["person"] and (a["person"]==3 or a["plural"]==b["plural"])
def oracle(meta):
    """Enumerates roles first, then compatible candidate assignments; Rust does the reverse."""
    n=len(meta);answers=set();count=0
    for v,s,o in itertools.permutations(range(n),3):
        left=set(range(n))-{v,s,o}
        if len(left)>1:continue
        g=next(iter(left)) if left else None
        for combo in itertools.product(*(list(m.values()) for m in meta)):
            cv,cs,co=combo[v],combo[s],combo[o]
            if not all(x is not None for x in combo):continue
            if cv["kind"]!="verb" or cs["kind"]!="nom" or co["kind"]!="nom":continue
            if cs["case"]!="Nom" or co["case"]!="Acc" or not agree(cs,cv):continue
            owners=[None]
            if g is not None:
                cg=combo[g];owners=[]
                if cg["kind"]!="nom" or cg["case"]!="Gen":continue
                for h in (s,o):
                    p=combo[h]["poss"]
                    if p and agree(cg,dict(person=p[0],plural=p[1])):owners.append((g,h))
            for owner in owners:
                count+=1;answers.add((v,cv["root"],s,o,owner[0] if owner else None,owner[1] if owner else None))
    return count,answers
def signature(a):
    return tuple(a[k] for k in ("predicate","predicate_root","subject","object","possessor","possessed"))
def check_witnesses(result):
    tokens=result["tokens"]
    for witness in result["answers"]:
        bs=witness["bindings"];assert len(bs)==len(tokens)
        for i,b in enumerate(bs):
            t=tokens[i];assert b["token"]==i and (b["start"],b["end"],b["raw"])==(t["start"],t["end"],t["raw"])
            candidates={c["key"]:c["score"] for c in t["candidates"]}
            assert b["candidate_key"] in candidates and b["source_score"]==candidates[b["candidate_key"]]
        for e in witness["edges"]:
            for name in ("head","dependent"):
                assert e[name]==bs[e[name]["token"]]
        assert len(witness["edges"])==(3 if witness["possessor"] is not None else 2)
    assert result["baseline_override_allowed"] is False and result["natural_language_correctness_certified"] is False
def run_contract(rpc,save):
    rows=[];rng=random.Random(12820260924)
    def check(name,inp,meta=None,status=None):
        r=rpc("solve",input=inp)
        row=dict(name=name,input=inp,result=r);rows.append(row);save(rows)
        check_witnesses(r)
        if status:assert r["status"]==status,(name,r["status"],status)
        if meta is not None:
            count,answers=oracle(meta)
            assert r["enumeration_complete"] and r["plan_count"]==count,(name,r["plan_count"],count)
            assert {signature(a) for a in r["answers"]}==answers,name
        return r
    simple,sm=fixture([[nominal()],[nominal("kitap","Acc")],[verb()]],["Çocuk","kitabı","okudu"])
    r=check("unique_roles",simple,sm,"G0_CONSENSUS")
    ambiguity,am=fixture([[nominal(),nominal(case="Acc")],[nominal("öğretmen"),nominal("öğretmen","Acc")],[verb("gör")]])
    check("case_ambiguity_retained",ambiguity,am,"G0_AMBIGUOUS")
    poss,pm=fixture([[nominal()],[nominal("öğretmen","Gen")],[nominal("kitap","Acc",poss=(3,False))],[verb()]])
    pr=check("genitive_bound_to_possessive_candidate",poss,pm,"G0_CONSENSUS")
    for cap in (pr["nodes_visited"]-1,pr["nodes_visited"]):
        q=copy.deepcopy(poss);q["node_budget"]=cap
        check("possessor_budget_"+str(cap),q,status="G0_CONSENSUS" if cap==pr["nodes_visited"] else "INCOMPLETE")
    # CASE and POSS exist, but never in the same candidate: cannot manufacture a valid possessed object.
    mixed,mm=fixture([[nominal()],[nominal("öğretmen","Gen")],[nominal("kitap","Acc"),nominal("kitap",poss=(3,False))],[verb()]])
    check("no_cross_candidate_feature_merge",mixed,mm,"NO_G0_PLAN")
    same,ss=fixture([[nominal(),nominal("yavru")],[nominal("kitap","Acc")],[verb()]])
    sr=check("role_consensus_not_candidate_consensus",same,ss,"G0_CONSENSUS")
    assert sr["plan_count"]==2 and sr["representative_witness_only"] and not sr["candidate_assignment_consensus_computed"]
    for source,meta in ((simple,sm),(ambiguity,am),(poss,pm)):
        variant=copy.deepcopy(source)
        for t in variant["tokens"]:
            rng.shuffle(t["candidates"])
            for c in t["candidates"]:c["score"]=rng.uniform(-1e6,1e6)
            t["candidates"]+=copy.deepcopy(t["candidates"])
        check("permutation_scores_duplicates",variant,meta)
    for order in itertools.permutations(range(3)):
        pools=[list(sm[i].items()) for i in order]
        inp,meta=fixture(pools,[simple["tokens"][i]["raw"] for i in order])
        rr=check("word_order_"+"".join(map(str,order)),inp,meta,"G0_CONSENSUS")
        assert rr["conditional_role_answer"]["subject"]==order.index(0)
    for suffix in (" ama öğretmen gülmedi."," ve kapıyı açmadı.",' “geldi” dedi.'," mi?"):
        q=copy.deepcopy(simple);q["raw"]=q["raw"][:-1]+suffix
        check("uncovered_suffix",q,status="OUT_OF_SCOPE")
    q=copy.deepcopy(simple);at=q["tokens"][1]["start"];extra="asla "
    q["raw"]=q["raw"][:at]+extra+q["raw"][at:]
    for token in q["tokens"][1:]:token["start"]+=len(extra);token["end"]+=len(extra)
    check("uncovered_interior_gap",q,status="OUT_OF_SCOPE")
    q=copy.deepcopy(simple);q["raw"]="!"+q["raw"]
    for t in q["tokens"]:t["start"]+=1;t["end"]+=1
    check("uncovered_prefix",q,status="OUT_OF_SCOPE")
    q=copy.deepcopy(simple);q["raw"]="".join(t["raw"] for t in q["tokens"])+"."
    at=0
    for t in q["tokens"]:t["start"]=at;at+=len(t["raw"]);t["end"]=at
    check("unspaced_word_splitting",q,status="OUT_OF_SCOPE")
    q=copy.deepcopy(simple);q["tokens"][0]["search_complete"]=False
    check("incomplete_native_inventory",q,status="INCOMPLETE")
    for cap in (0,r["nodes_visited"]-1,r["nodes_visited"]):
        q=copy.deepcopy(simple);q["node_budget"]=cap
        check("budget_"+str(cap),q,status="G0_CONSENSUS" if cap==r["nodes_visited"] else "INCOMPLETE")
    q=copy.deepcopy(simple);q["tokens"][0]["candidates"]=[]
    check("empty_candidate_inventory",q,status="NO_G0_PLAN")
    bare,bm=fixture([[nominal()],[nominal("kitap")],[verb()]])
    check("bare_object_outside_g0",bare,bm,"NO_G0_PLAN")
    for bad in ("POLARITY_NEG","VOICE_PASS","PART_PAST"):
        bk=key("oku","VERB",[bad,"TAM_PAST","AGR_3_SING"])
        q=copy.deepcopy(simple);q["tokens"][2]["candidates"]=[dict(key=bk,score=0)]
        check("unsupported_"+bad,q,status="NO_G0_PLAN")
    pool=[nominal(),nominal(case="Acc"),nominal(case="Gen"),nominal("kitap","Acc",poss=(3,False)),
          nominal(person=1),nominal(person=2,plural=True),nominal("kitap",poss=(1,False)),verb(),verb("gör"),verb(person=1)]
    for number in range(96):
        pools=[rng.sample(pool,rng.randint(1,4)) for _ in range(rng.choice([3,4]))]
        inp,meta=fixture(pools)
        check("generated_inventory_"+str(number),inp,meta)
    return dict(status="PASS",cases=len(rows),independent_roles_first_oracle=True,human_gold=False)

NATIVE_PAIRS=[
("Çocuk kitabı okudu.","Kitabı çocuk okudu.","word_order"),
("Öğretmen öğrenciyi gördü.","Öğretmeni öğrenci gördü.","role_swap"),
("Çocuk kapıyı açtı.","Kapıyı çocuk açtı.","word_order"),
("Çocuk öğretmenin kitabını okudu.","Öğretmenin kitabını çocuk okudu.","possessor"),
("Öğretmenin çocuğu kitabı okudu.","Öğretmen çocuğun kitabını okudu.","possessor_attachment"),
("Çocuk öğretmenin kitabını okudu.","Çocuk öğretmenin kitabı okudu.","candidate_binding"),
("Çocuk kitabı okudu.","Çocuk kitap okudu.","bare_object"),
("Çocuk öğretmenin kitabını okudu.","Çocuk kitabını okudu.","implicit_possessor"),
("Çocuk kapıyı açtı.","Çocuk kapıyı açmadı.","negation"),
("Çocuk kitabı okudu.","Kitap çocuk tarafından okundu.","passive"),
("Çocuk kitabı okudu.","Kapıyı açan çocuk kitabı okudu.","subordination"),
("Çocuk kitabı okudu.","Çocuk kitabı okuduğunu söylemedi.","embedding_negation"),
("Çocuk kitabı okudu.",'“Çocuk kitabı okudu” dedi.',"quotation"),
("Çocuk kitabı okudu.","Çocuk kitabı ve dergiyi okudu.","coordination"),
("Çocuk kitabı okudu.","Çocuk kitabı okursa kapıyı açar.","conditional"),
("Çocuk kitabı okudu.","Çocuk kitabı okudu mu?","question"),
("Çocuk kitabı okudu.","Kitabı okudu.","implicit_subject"),
("Çocuk öğretmeni gördü.","Çocuk öğretmene baktı.","other_case_frame")]

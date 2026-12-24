"""Synthetic agent references only. Generation never calls a native/model matcher."""
from common import *
import ast,random,itertools,collections,re
def vocabulary():
 tree=ast.parse((EXP/"P129-20260924/scripts/dataset.py").read_text(encoding="utf8"));v={}
 for node in tree.body:
  if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("PEOPLE","OBJECTS","PAST"):
   v[node.targets[0].id]=ast.literal_eval(node.value)
 assert len(v)==3;return v
def cap(s):return s[0].replace("i","İ").upper()+s[1:]
def norm(s):return " ".join(re.sub(r"\[C[123]\]","",s).replace("I","ı").replace("İ","i").lower().split())
def family_signature(people,pairs):return digest([sorted(people),sorted(pairs)])
def event(person,owner,obj,verb,order,past):
 chunks={"s":[person[0]],"o":[owner[1],obj[2]] if owner else [obj[1]],"v":[past[verb]]}
 words=[w for u in order for w in chunks[u]]
 labels=[person[0] if u=="s" else verb if u=="v" else owner[0] if owner and k==0 else obj[0] for u in order for k,w in enumerate(chunks[u])]
 return dict(text=cap(" ".join(words))+".",subject=person[0],owner=owner[0] if owner else None,
  object=obj[0],object_phrase=" ".join(chunks["o"]),possacc=obj[2],verb=verb,past=past[verb],
  identity=[verb,person[0],obj[0],owner[0] if owner else None],word_identity=labels)
def choices(vals,wanted,pos,rng):
 out=[None]*4;out[pos]=wanted;rest=[x for x in vals if x!=wanted];rng.shuffle(rest)
 for i in range(4):
  if out[i] is None:out[i]=rest.pop()
 return out
def generate():
 v=vocabulary();rng=random.Random(config()["implementation"]["generator_seed"])
 permutations=list(itertools.permutations("sov"));families=[];contexts=[];public=[];refs=[];used=set()
 illustration=family_signature(["ressam","şoför","şair","doktor"],[["al","bardak"],["al","kalem"],["sil","resim"]])
 for split,n in (("dev",16),("new_assessment",32)):
  orderidx=[i%6 for i in range(n)];rng.shuffle(orderidx)
  positions=[i%3 for i in range(n)];rng.shuffle(positions)
  letters={}
  for cell in range(4):
   for role in ("owner","subject"):
    seq=list(range(4))*(n//16);rng.shuffle(seq);letters[cell,role]=seq
  for i in range(n):
   cell=i%4;pattern=1+cell//2;panel=1+cell%2;j=i//4
   while True:
    people=rng.sample(v["PEOPLE"],4);verb=rng.choice(list(v["PAST"]))
    pool=[x for x in v["OBJECTS"][verb] if not (pattern==2 and x[0]=="çizgi")]
    obj0=rng.choice(pool);obj1=rng.choice([x for x in v["OBJECTS"][verb] if x!=obj0])
    if pattern==2:
     verb2={"oku":"al","aç":"sil","al":"sil","sil":"oku" if obj0[0]=="yazı" else "al"}[verb];obj2=obj0
    else:
     verb2=rng.choice([x for x in v["PAST"] if x!=verb]);obj2=rng.choice(v["OBJECTS"][verb2])
    sig=family_signature([p[0] for p in people],[[verb,obj0[0]],[verb,obj1[0]],[verb2,obj2[0]]])
    if sig not in used and sig!=illustration:used.add(sig);break
   A,B,C,D=[x[0] for x in people];fid=f"{split}:F{i:03}"
   wo=[permutations[(orderidx[i]+k*2)%6] for k in range(3)]
   perm=[1,2];rng.shuffle(perm);perm.insert(positions[i],0)
   pp=letters[cell,"owner"][j];ss=letters[cell,"subject"][j]
   oc=[None]*4;oc[pp]=B;oc[(pp+1)%4]="Belirtilmedi"
   distract=[A,C if panel==1 else D];rng.shuffle(distract)
   for k in range(4):
    if oc[k] is None:oc[k]=distract.pop()
   sc=choices([A,C if panel==1 else B,D,"Belirtilmedi"],A,ss,rng)
   f=dict(id=fid,split=split,signature=sig,pattern=pattern,panel=panel,people=people,
    verbs=[verb,verb,verb2],objects=[obj0,obj1,obj2],word_orders=wo,order_A=perm,
    choices=dict(owner=oc,subject=sc),reference_status="AGENT_SYNTHETIC_DRAFT_NOT_HUMAN_GOLD")
   families.append(f)
   for present in (True,False):
    ee=[event(people[0],people[1] if present else None,obj0,verb,wo[0],v["PAST"]),
        event(people[1],people[2],obj1,verb,wo[1],v["PAST"]),
        event(people[3],people[0],obj2,verb2,wo[2],v["PAST"])]
    for order,ix in (("A",perm),("B",[perm[-1]]+perm[:-1])):
     events=[ee[k] for k in ix];target=ix.index(0);t=events[target]
     cid=fid+(":"+("present" if present else "absent"))+":"+order
     c=dict(id=cid,family_id=fid,split=split,owner_present=present,order=order,
            target_event=target,events=events,context="\n".join(f"[C{k+1}] "+e["text"] for k,e in enumerate(events)))
     contexts.append(c)
     for role in ("owner","subject"):
      q=cap(t["subject"])+f' kimin {t["possacc"]} {t["past"]}?' if role=="owner" else cap(t["object_phrase"])+f' kim {t["past"]}?'
      ch=f["choices"][role];ans=t[role] or "Belirtilmedi";rid=cid+":"+role
      public.append(dict(id=rid,context_id=cid,context=c["context"],sentences=[e["text"] for e in events],question=q,choices=ch))
      refs.append(dict(id=rid,family_id=fid,split=split,role=role,category="subject" if role=="subject" else "owner_present" if present else "owner_absent",
       owner_present=present,order=order,target=ch.index(ans),answer=ans,target_event_reference_only=target,
       reference_status=f["reference_status"],pattern=pattern,panel=panel))
 oldcontexts={x["id"]:x for x in read(OLD/"data/contexts.json")}
 for r in rows(OLD/"data/assessment.jsonl"):
  c=oldcontexts[r["context_id"]]
  public.append({k:r[k] for k in ("id","context_id","context","question","choices")}|{"sentences":[e["text"] for e in c["events"]]})
  refs.append({k:r[k] for k in ("id","family_id","role","category","owner_present","order","target","answer","target_event_reference_only","reference_status")}|{"split":"old_regression","pattern":None,"panel":None})
 return families,contexts,public,refs
def audit(families,contexts,public,refs):
 assert len(families)==48 and len(contexts)==192 and len(public)==len(refs)==896
 assert len({x["id"] for x in public})==896
 stats={}
 for split,n in (("dev",16),("new_assessment",32)):
  ff=[f for f in families if f["split"]==split];rr=[r for r in refs if r["split"]==split]
  cells=collections.Counter((f["pattern"],f["panel"]) for f in ff);assert set(cells.values())=={n//4}
  for k in range(3):
   co=collections.Counter("".join(f["word_orders"][k]) for f in ff);assert len(co)==6 and max(co.values())-min(co.values())<=1
  po=collections.Counter(f["order_A"].index(0) for f in ff);assert max(po.values())-min(po.values())<=1
  cats={}
  for cat,count in (("owner_present",n*2),("owner_absent",n*2),("subject",n*4)):
   cr=[r for r in rr if r["category"]==cat];co=collections.Counter(r["target"] for r in cr)
   assert len(cr)==count and len(co)==4 and len(set(co.values()))==1
   cats[cat]=dict(count=len(cr),correct_letter_counts=dict(co))
  stats[split]=dict(families=n,questions=len(rr),cells={str(k):v for k,v in cells.items()},target_positions=dict(po),categories=cats)
 for f in families:
  A,B,C,D=[p[0] for p in f["people"]];assert len({A,B,C,D})==4
  cc=[c for c in contexts if c["family_id"]==f["id"]];assert len(cc)==4
  for c in cc:
   target=c["events"][c["target_event"]];assert target["subject"]==A
   assert target["owner"]==(B if c["owner_present"] else None)
   other=[e for e in c["events"] if e is not target]
   assert {(e["subject"],e["owner"]) for e in other}=={(B,C),(D,A)}
   assert other[0]["subject"]!=other[1]["subject"]
  for present in (True,False):
   a,b=[c for c in cc if c["owner_present"]==present]
   assert b["events"]==[a["events"][-1]]+a["events"][:-1]
 assert len({f["signature"] for f in families})==48
 old=read(EXP/"P129-20260924/data/episodes.json")+read(OLD/"data/contexts.json")
 oldtext={norm(" ".join(e["text"] for e in c["events"])) for c in old}
 oldevents={digest(sorted([e["identity"] for e in c["events"]],key=str)) for c in old}
 oldfamilies={family_signature(list({p for e in c["events"] for p in (e["subject"],e["owner"]) if p}),[[e["verb"],e["object"]] for e in c["events"]]) for c in old}
 oldclauses={norm(e["text"]) for c in old for e in c["events"]}
 examples=read(PLAN/"tasarim-ornekleri.json")["examples"]
 exampletexts={norm(x["context"]) for x in examples}
 bysplit=collections.defaultdict(set);textsplits={};eventssplits={};shared=0
 for c in contexts:
  text=norm(c["context"]);es=digest(sorted([e["identity"] for e in c["events"]],key=str))
  assert text not in oldtext|exampletexts and es not in oldevents
  assert textsplits.setdefault(text,c["split"])==c["split"]
  assert eventssplits.setdefault(es,c["split"])==c["split"]
  for e in c["events"]:
   t=norm(e["text"]);bysplit[c["split"]].add(t);shared+=t in oldclauses
 assert not oldfamilies&{f["signature"] for f in families}
 assert len([r for r in refs if r["split"]=="old_regression"])==512
 return dict(status="PASS",splits=stats,old_regression_questions=512,
  overlap=dict(full_context_old_or_plan=0,event_set_old=0,family_old=0,cross_split_full_context=0,cross_split_family=0,
  old_shared_clause_occurrences=shared,dev_assessment_shared_unique_clauses=len(bysplit["dev"]&bysplit["new_assessment"]),
  templates_and_roots_shared=True,assessment_not_independent_natural_language=True),
  selected_using_native_or_model_outputs=False,closed_test_accessed=False)

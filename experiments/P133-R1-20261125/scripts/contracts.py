"""32 explicit CPU fixtures, independent synthetic keys; never load a language model."""
from common import *
from matcher import *
from copy import deepcopy
import collections
def key(root,case="Nom",poss=False):
 events=([["TAM_PAST","-"],["AGR_3_SING","-"]] if case=="Verb" else
         ([["POSS_3_SING","-"]] if poss else [])+([[{"Gen":"CASE_GEN","Acc":"CASE_ACC"}[case],"-"]] if case!="Nom" else []))
 return json.dumps([root,"VERB" if case=="Verb" else "NOUN",events,"VERB" if case=="Verb" else "NOUN"],ensure_ascii=False)
LEX={}
for root,gen in (("ressam","ressamın"),("şoför","şoförün"),("şair","şairin"),("doktor","doktorun"),("kadın","kadının"),("kadı","kadının")):
 LEX.setdefault(root,[]).append(key(root));LEX.setdefault(gen,[]).append(key(root,"Gen"))
for root,acc,poss in (("bardak","bardağı","bardağını"),("kalem","kalemi","kalemini"),("resim","resmi","resmini"),("kitap","kitabı","kitabını")):
 LEX[acc]=[key(root,"Acc")];LEX[poss]=[key(root,"Acc",True)]
for root,surface in (("al","aldı"),("sil","sildi"),("oku","okudu")):LEX[surface]=[key(root,"Verb")]
def bundle(raw):
 return dict(raw=raw,search_complete=True,candidates=[dict(key=k,score=100-i) for i,k in enumerate(LEX.get(norm(raw),[]))])
def qc(question):return {m.group():bundle(m.group()) for m in WORDS.finditer(question) if norm(m.group()) not in ("kim","kimin")}
def binding(text,absent=False):
 ms=list(WORDS.finditer(text))
 ts=[{**bundle(m.group()),"start":m.start(),"end":m.end()} for m in ms]
 a=dict(predicate=len(ts)-1,subject=len(ts)-2,object=0 if absent else 1,
        possessor=None if absent else 0,possessed=None if absent else 1,predicate_root="al" if text.endswith("aldı.") else "sil")
 return dict(status="G0_CONSENSUS",enumeration_complete=True,candidate_generation_complete=True,tokens=ts,conditional_role_answer=a,
  representative_witness_only=True,answers=[{"bindings":"DO_NOT_READ"}])
TEXT=["Şoförün bardağını ressam aldı.","Şairin kalemini şoför aldı.","Ressamın resmini doktor sildi."]
def base(absent=False):
 texts=TEXT[:]
 if absent:texts[0]="Bardağı ressam aldı."
 bb=[binding(t,absent and i==0) for i,t in enumerate(texts)]
 return texts,bb
def parsed(q):return parse_question(q,qc(q))
def routed(q,absent=False):
 tt,bb=base(absent);cc=context_view(tt,bb);qq=parsed(q);return qq,route(qq,cc),cc
def mapped(q,choices,absent=False):
 qq,rr,cc=routed(q,absent);return deterministic(qq,rr,cc,choices,{x:bundle(x) for x in choices})
def run_contracts():
 cases=[]
 def check(group,name,got,want):
  assert got==want,(group,name,got,want)
  cases.append(dict(group=group,name=name,expected=want,actual=got,status="PASS"))
 group="owner_absence_vs_unknown"
 for name,mutation,want in [
  ("present",lambda b:None,PRESENT),("explicit_absence",None,ABSENT),
  ("enumeration_incomplete",lambda b:b.update(enumeration_complete=False),UNKNOWN),
  ("candidate_generation_incomplete",lambda b:b.update(candidate_generation_complete=False),UNKNOWN),
  ("nonconsensus",lambda b:b.update(status="AMBIGUOUS"),UNKNOWN),
  ("bad_source_span",lambda b:b["tokens"][0].update(start=1),UNKNOWN),
  ("missing_core",lambda b:b["conditional_role_answer"].update(subject=None),UNKNOWN),
  ("owner_on_wrong_head",lambda b:b["conditional_role_answer"].update(possessed=2),UNKNOWN)]:
  tt,bb=base(name=="explicit_absence")
  if mutation:mutation(bb[0])
  check(group,name,clause(tt[0],bb[0],"C1")["status"],want)
 group="question_role_supported_vs_unknown"
 for name,q,want in [
  ("subject_with_owner","Şoförün bardağını kim aldı?","SUBJECT"),
  ("subject_without_owner","Bardağı kim aldı?","SUBJECT"),
  ("owner_present_form","Ressam kimin bardağını aldı?","OVERT_OWNER"),
  ("owner_accusative_form","Ressam kimin bardağı aldı?","OVERT_OWNER"),
  ("unsupported_wh","Bardağı nerede aldı?","UNKNOWN"),
  ("unsupported_word_order","Kim şoförün bardağını aldı?","UNKNOWN"),
  ("unsupported_verb","Bardağı kim taşıdı?","UNKNOWN"),
  ("missing_question_mark","Bardağı kim aldı.","UNKNOWN")]:
  check(group,name,parsed(q)["requested_role"],want)
 group="routing_ambiguity_and_missing_evidence"
 qq,rr,cc=routed("Bardağı kim aldı?")
 check(group,"verb_plus_object",rr["selected_event_id"],"C1")
 q=parsed("Şoför kimin kalemini aldı?")
 check(group,"owner_question_subject_anchor",route(q,cc)["selected_event_id"],"C2")
 dup=deepcopy(cc);dup[1]=deepcopy(dup[0]);dup[1]["sentence_id"]="C2"
 check(group,"two_identical_compatible_events",route(qq,dup)["routing_state"],"AMBIGUOUS")
 bad=deepcopy(cc);bad[2]["complete"]=False
 check(group,"unknown_third_event_not_dropped",route(qq,bad)["routing_state"],"ANALYSIS_UNKNOWN")
 check(group,"no_matching_predicate",route(parsed("Kitabı kim okudu?"),cc)["routing_state"],"NO_MATCH")
 amb=deepcopy(cc);amb[0]["anchors"]["object"]["raw"]="bardak-test"
 amb[0]["anchors"]["object"]["lexical_identities"].append(["kalem","NOUN",[]])
 check(group,"nonexact_root_alternative",route(qq,amb)["routing_state"],"AMBIGUOUS")
 qq2=parsed("Şoförün bardağını kim aldı?")
 amb[0]["anchors"]["object"]["raw"]="bardağını"
 check(group,"exact_surface_keeps_event_despite_root_alternatives",route(qq2,amb)["routing_state"],"UNIQUE")
 tt,bb=base();bb[2]["tokens"][0]["search_complete"]=False
 check(group,"incomplete_token_bundle",route(qq,context_view(tt,bb))["routing_state"],"ANALYSIS_UNKNOWN")
 group="source_and_option_mapping"
 choices=["ressam","şoför","şair","Belirtilmedi"]
 d=mapped("Ressam kimin bardağını aldı?",choices,True)
 check(group,"explicit_absence_owner",d["prediction"],3)
 d=mapped("Bardağı kim aldı?",choices,True)
 check(group,"absence_does_not_erase_subject",d["prediction"],0)
 d=mapped("Bardağı kim aldı?",["ressam","Ressam","şair","Belirtilmedi"])
 check(group,"two_surface_equivalent_options",d["state"],"OPTION_AMBIGUOUS")
 d=mapped("Bardağı kim aldı?",["doktor","şoför","şair","Belirtilmedi"])
 check(group,"no_supported_option",d["state"],"UNMAPPED")
 field=dict(state="SOURCE_FIELD",source={"sentence_id":"C1","start":0,"end":7},value="Kadının",
            anchor=view(bundle("Kadının"),"Gen"))
 d=map_options(field,["kadın","kadı","ressam","Belirtilmedi"],{x:bundle(x) for x in ("kadın","kadı","ressam")})
 check(group,"kadi_kadin_both_preserved",d["state"],"OPTION_AMBIGUOUS")
 perm=["Belirtilmedi","şair","şoför","ressam"]
 check(group,"option_permutation_changes_letter_only",mapped("Bardağı kim aldı?",perm)["prediction"],3)
 q,r,c=routed("Bardağı kim aldı?");c[2]["complete"]=False;r=route(q,c)
 check(group,"unknown_never_becomes_belirtilmedi",deterministic(q,r,c,choices,{x:bundle(x) for x in choices})["prediction"],None)
 tt,bb=base();baseline=context_view(tt,bb)
 for b in bb:
  b["answers"]=[{"bindings":"poison","score":9999}]
  for t in b["tokens"]:
   t["candidates"].reverse()
   for ca in t["candidates"]:ca["score"]=-9999
 check(group,"witness_score_and_candidate_order_invariance",context_view(tt,bb),baseline)
 counts=collections.Counter(c["group"] for c in cases)
 assert len(cases)==32 and set(counts.values())=={8}
 # API/metadata noninterference: no reference/generator/option argument to parse or route.
 import inspect
 assert list(inspect.signature(parse_question).parameters)==["question","candidates"]
 assert list(inspect.signature(route).parameters)==["query","context"]
 assert list(inspect.signature(select_field).parameters)==["query","routing","context"]
 q=parsed("Bardağı kim aldı?");_,_,c=routed("Bardağı kim aldı?")
 dirty=deepcopy(c)
 for e in dirty:e.update(answer="poison",target_event_reference_only=99,reference_role="owner",family_id="poison",choices=["poison"])
 assert route(q,dirty)==route(q,c)
 return dict(status="PASS",fixture_kind="MANUAL_SYNTHETIC_CPU_CONTRACTS_NOT_MODEL_OUTPUTS",cases=cases,groups=dict(counts),metadata_isolation="PASS",model_predictions=0)
if __name__=="__main__":
 deny_model_loading();print(json.dumps(run_contracts(),ensure_ascii=False))

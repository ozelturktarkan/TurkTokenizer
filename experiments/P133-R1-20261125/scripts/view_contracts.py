"""16 new CPU fixtures complement the frozen 32 P132 cases."""
from contracts import *
from views import render_views
def run_view_contracts():
 cases=[]
 choices=["ressam","şoför","şair","Belirtilmedi"]
 def make(question="Ressam kimin bardağını aldı?",absent=False,mutate=None,texts=None):
  tt,bb=base(absent)
  if texts is not None:tt=texts;bb=[binding(t) for t in tt]
  c=context_view(tt,bb);q=parsed(question)
  if mutate:mutate(c,q)
  r=route(q,c)
  x=render_views("\n".join("["+z["sentence_id"]+"] "+z["text"] for z in c),question,choices,q,r,c)
  return x,c,q,r
 def record(name,ok):
  assert ok,name
  cases.append(dict(name=name,status="PASS"))
 def fallback(x):return not x["cropping_applied"] and x["prompts"]["S"]==x["prompts"]["T"] and x["prompts"]["SF"]==x["prompts"]["F"] and "durum=BELİRSİZ" in x["field_line"]
 x,c,q,r=make()
 record("owner source single lexical identity",x["cropping_applied"] and "açık_sahip=Şoförün (C1:0-7); durum=VAR; G0_kök=tek." in x["field_line"])
 x,*_=make("Bardağı kim aldı?")
 record("subject source","özne=ressam" in x["field_line"] and "durum=VAR" in x["field_line"])
 x,*_=make(absent=True)
 record("explicit owner absence","açık sahip belirtilmemiş" in x["field_line"] and "Belirtilmedi" not in x["field_line"] and "durum=YOK" in x["field_line"])
 x,*_=make("Bardağı kim aldı?",True)
 record("subject when owner absent","özne=ressam" in x["field_line"] and "durum=VAR" in x["field_line"] and "durum=YOK" not in x["field_line"])
 tt=TEXT[:];tt[0]="Kadının bardağını ressam aldı."
 x,*_=make(texts=tt)
 record("overt owner with multiple roots stays present","Kadının" in x["field_line"] and "G0_kök=çoklu" in x["field_line"] and "durum=VAR" in x["field_line"] and len(x["computed_field"]["anchor"]["lexical_identities"])==2)
 def possible(c,q):
  c[0]["anchors"]["object"]["raw"]="bardak-test"
  c[0]["anchors"]["object"]["lexical_identities"].append(["kalem","NOUN",[]])
 x,c,q,r=make("Bardağı kim aldı?",mutate=possible)
 record("one possible but non-guaranteed event",r["matching_event_ids"]==["C1"] and r["routing_state"]=="AMBIGUOUS" and fallback(x))
 def duplicate(c,q):
  c[1]=deepcopy(c[0]);c[1]["sentence_id"]="C2"
 x,c,q,r=make("Bardağı kim aldı?",mutate=duplicate)
 record("multiple matching events",r["routing_state"]=="AMBIGUOUS" and fallback(x))
 x,c,q,r=make("Kitabı kim okudu?")
 record("NO_MATCH fallback",r["routing_state"]=="NO_MATCH" and fallback(x))
 x,c,q,r=make(mutate=lambda c,q:c[0].update(complete=False))
 record("ANALYSIS_UNKNOWN fallback",r["routing_state"]=="ANALYSIS_UNKNOWN" and fallback(x))
 x,*_=make("Bardağı nerede aldı?")
 record("UNKNOWN query role",fallback(x) and "belirsiz=ÇÖZÜLEMEDİ" in x["field_line"])
 def invalid(c,q):c[0]["evidence"]["owner"]["source"]["start"]=1
 x,*_=make(mutate=invalid)
 record("invalid field source span",fallback(x) and x["display_field"]["source"] is None)
 tt,bb=base();bb[0]["candidate_generation_complete"]=False;c=context_view(tt,bb);q=parsed("Ressam kimin bardağını aldı?");r=route(q,c)
 x=render_views("\n".join(tt),q["question"],choices,q,r,c)
 record("incomplete G0 enumeration/candidates",fallback(x))
 x,c,q,r=make(mutate=lambda c,q:c[2].update(complete=False))
 record("unknown competitor row not dropped",r["routing_state"]=="ANALYSIS_UNKNOWN" and fallback(x) and TEXT[2] in x["prompts"]["S"])
 x,c,q,r=make(texts=[TEXT[1],TEXT[2],TEXT[0]])
 source=x["computed_field"]["source"]
 record("preserved C3 ID and Unicode offsets",source==dict(sentence_id="C3",start=0,end=7) and c[2]["text"][source["start"]:source["end"]]=="Şoförün" and "[C3]" in x["prompts"]["S"])
 dirty=deepcopy(c)
 for z in dirty:z.update(gold=3,reference_root="poison",family_id="poison",target_event_reference_only=99,choices=["poison"])
 y=render_views("\n".join("["+z["sentence_id"]+"] "+z["text"] for z in c),q["question"],list(reversed(choices)),q,r,dirty)
 record("field invariant under options/gold metadata changes",x["field_line"]==y["field_line"] and x["computed_field"]==y["computed_field"] and x["cropping_applied"]==y["cropping_applied"])
 x,c,q,r=make()
 pp=x["prompts"]
 record("remove raw competitors AND evidence; F line invariant across scope; fallback equality",
  all(z["text"] not in pp["S"] and z["sentence_id"]+" |" not in pp["S"] for z in c[1:]) and
  c[0]["text"] in pp["S"] and "C1 |" in pp["S"] and pp["F"].count(x["field_line"])==pp["SF"].count(x["field_line"])==1 and
  pp["F"].replace(x["field_line"]+"\n","")==pp["T"] and pp["SF"].replace(x["field_line"]+"\n","")==pp["S"])
 assert len(cases)==16
 return dict(status="PASS",cases=cases,kind="SYNTHETIC_CPU_NOT_MODEL_OUTPUTS")

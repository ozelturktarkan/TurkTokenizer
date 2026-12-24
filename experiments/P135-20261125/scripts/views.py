"""P133 presentation only. Frozen P132 parser/router/field reader are unchanged."""
from copy import deepcopy
from matcher import render,select_field,route
from evidence_legacy import PRESENT,ABSENT
def valid_source(context,query,routing,field):
 try:
  assert len(context)==3 and len({c["sentence_id"] for c in context})==3
  assert all(c["complete"] for c in context)
  assert routing==route(query,context) and routing["routing_state"]=="UNIQUE"
  c=next(c for c in context if c["sentence_id"]==routing["selected_event_id"])
  assert c["owner_state"] in (PRESENT,ABSENT) and c["evidence"]["status"]==c["owner_state"]
  for key in ("predicate","subject","object")+(("owner",) if c["owner_state"]==PRESENT else ()):
   a=c["evidence"][key];p=a["source"];v=c["anchors"][key]
   assert p["sentence_id"]==c["sentence_id"] and type(p["start"]) is int and type(p["end"]) is int
   assert 0<=p["start"]<p["end"]<=len(c["text"]) and c["text"][p["start"]:p["end"]]==a["raw"]
   assert v["complete"] and v["raw"]==a["raw"] and v["span"]==p
   assert v["lexical_identities"] and v["accepted_keys"] and set(v["accepted_keys"])<=set(v["original_keys"])
  if field["state"]=="EXPLICIT_ABSENCE":
   assert query["requested_role"]=="OVERT_OWNER" and c["owner_state"]==ABSENT
   assert c["evidence"]["owner"] is None and "owner" not in c["anchors"] and field["event_id"]==c["sentence_id"]
  elif field["state"]=="SOURCE_FIELD":
   key={"SUBJECT":"subject","OVERT_OWNER":"owner"}[query["requested_role"]]
   assert field["value"]==c["evidence"][key]["raw"] and field["source"]==c["evidence"][key]["source"]
   assert field["anchor"]==c["anchors"][key] and field["field"]==key
  else:return False
  return True
 except (AssertionError,KeyError,TypeError,ValueError,StopIteration):return False
def field_line(query,field):
 name={"SUBJECT":"özne","OVERT_OWNER":"açık_sahip","UNKNOWN":"belirsiz"}[query["requested_role"]]
 if field["state"]=="SOURCE_FIELD":
  p=field["source"];n=len(field["anchor"]["lexical_identities"])
  return f'Alan kanıtı: {name}={field["value"]} ({p["sentence_id"]}:{p["start"]}-{p["end"]}); durum=VAR; G0_kök='+("tek" if n==1 else "çoklu")+"."
 if field["state"]=="EXPLICIT_ABSENCE":
  return f'Alan kanıtı: açık_sahip=açık sahip belirtilmemiş ({field["event_id"]}); durum=YOK; G0_kök=uygulanmaz.'
 return f"Alan kanıtı: {name}=ÇÖZÜLEMEDİ; durum=BELİRSİZ; kaynak=—."
def render_views(context_text,question,choices,query,routing,context_view):
 # No public metadata, reference row, option-candidate mapping or D answer accepted.
 try:field=select_field(query,routing,context_view)
 except (KeyError,TypeError,IndexError):
  field=dict(state="ANALYSIS_UNKNOWN",requested_role=query["requested_role"],source=None,anchor=None,value=None)
 eligible=valid_source(context_view,query,routing,field)
 shown=field if eligible else dict(state="ANALYSIS_UNKNOWN",requested_role=query["requested_role"],source=None,anchor=None,value=None)
 evidence=[c["evidence"] for c in context_view]
 n=render(context_text,evidence,question,choices,"N",query,routing)
 t=render(context_text,evidence,question,choices,"T",query,routing)
 if eligible:
  c=next(c for c in context_view if c["sentence_id"]==routing["selected_event_id"])
  s=render("["+c["sentence_id"]+"] "+c["text"],[c["evidence"]],question,choices,"T",query,routing)
 else:s=t
 line=field_line(query,shown)
 def add(text):
  assert text.count("\nSoru: ")==1
  return text.replace("\nSoru: ","\n"+line+"\nSoru: ",1)
 return dict(prompts=dict(N=n,T=t,F=add(t),S=s,SF=add(s)),field_line=line,
  computed_field=deepcopy(field),display_field=deepcopy(shown),cropping_applied=eligible,
  fallback_reason=None if eligible else "UNPROVEN_ROUTE_OR_INVALID_SOURCE")

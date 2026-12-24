"""P132 bounded consumer; no gold, options, identities or scores in parsing/routing."""
import json,re
from evidence_legacy import clause,ABSENT,PRESENT,UNKNOWN
WORDS=re.compile(r"[^\W\d_]+",re.UNICODE)
def norm(s):return s.replace("I","ı").replace("İ","i").lower()
def tag(key):
 try:
  root,rp,events,fp=json.loads(key)
  if not all(len(e)==2 and e[1]=="-" for e in events):return None,"DERIVATION_OUTSIDE_G0"
  mids=[e[0] for e in events]
  if any(m=="POLARITY_NEG" or m.startswith(("VOICE_","COP_","PART_","CONV_","VN_","INF_","ABILITY")) for m in mids):return None,"OPERATOR_OUTSIDE_G0"
  if rp==fp=="VERB":
   if root not in {"oku","aç","al","sil"} or len(mids)!=2 or mids[0]!="TAM_PAST" or not re.fullmatch(r"AGR_[123]_(SING|PLUR)",mids[1]):return None,"VERB_OUTSIDE_SCOPE"
   return dict(lex=[root,rp,[]],case="Verb",person=int(mids[1][4]),poss=None),None
  if rp!=fp or fp not in ("NOUN","PROPN","PRON"):return None,"POS_OUTSIDE_G0"
  phase=0;case="Nom";poss=None
  for m in mids:
   if m=="NUMBER_PL" and phase==0:phase=1
   elif re.fullmatch(r"POSS_[123]_(SING|PLUR)",m) and phase<2:poss=int(m[5]);phase=2
   elif m in ("CASE_ACC","CASE_GEN") and phase<3:case={"CASE_ACC":"Acc","CASE_GEN":"Gen"}[m];phase=3
   else:return None,"NOMINAL_OUTSIDE_G0"
  person=3
  if fp=="PRON":
   if root not in ("ben","sen","biz","siz","o","onlar"):return None,"PRONOUN_OUTSIDE_G0"
   person={"ben":1,"sen":2,"biz":1,"siz":2,"o":3,"onlar":3}[root]
  return dict(lex=[root,rp,[]],case=case,person=person,poss=poss),None
 except (ValueError,TypeError,IndexError):return None,"MALFORMED_KEY"
def view(bundle,case,span=None):
 keys=sorted({x["key"] for x in bundle.get("candidates",[])})
 accepted=[];excluded=[];lex=[]
 for key in keys:
  t,reason=tag(key)
  if t is None:excluded.append(dict(key=key,reason=reason));continue
  if t["case"]!=case or (case in ("Verb","Nom","Gen") and t["person"]!=3):
   excluded.append(dict(key=key,reason="OTHER_ROLE_INTERPRETATION"));continue
  accepted.append(key)
  if t["lex"] not in lex:lex.append(t["lex"])
 return dict(raw=bundle.get("raw",""),span=span,case=case,
  complete=bundle.get("search_complete") is True and bool(accepted),
  original_keys=keys,accepted_keys=accepted,excluded=excluded,lexical_identities=sorted(lex,key=str))
def question_tokens(question):
 matches=list(WORDS.finditer(question))
 # Only whitespace separates words and one final question mark is allowed.
 valid=bool(matches) and question.strip().endswith("?")
 last=0
 for m in matches:
  if question[last:m.start()].strip():valid=False
  last=m.end()
 if question[last:].strip()!="?":valid=False
 return matches,valid
def parse_question(question,candidates):
 ms,valid=question_tokens(question);ws=[norm(m.group()) for m in ms]
 out=dict(requested_role="UNKNOWN",question=question,question_spans=[
  dict(raw=m.group(),start=m.start(),end=m.end()) for m in ms],anchors={},reason="UNSUPPORTED_QUESTION")
 if not valid:return out
 specs={}
 if len(ws) in (3,4) and ws[-2]=="kim" and ws.count("kim")==1 and "kimin" not in ws:
  role="SUBJECT";specs={"predicate":(len(ws)-1,"Verb"),"object":(len(ws)-3,"Acc")}
  if len(ws)==4:specs["owner"]=(0,"Gen")
 elif len(ws)==4 and ws[1]=="kimin" and ws.count("kimin")==1 and "kim" not in ws:
  role="OVERT_OWNER";specs={"subject":(0,"Nom"),"object":(2,"Acc"),"predicate":(3,"Verb")}
 else:return out
 for name,(i,case) in specs.items():
  m=ms[i];raw=m.group()
  b=candidates.get(raw,dict(raw=raw,search_complete=False,candidates=[]))
  if b.get("raw")!=raw:return {**out,"reason":"TOKEN_SOURCE_MISMATCH"}
  out["anchors"][name]=view(b,case,dict(start=m.start(),end=m.end()))
 if not all(v["complete"] for v in out["anchors"].values()):return {**out,"reason":"ANCHOR_ANALYSIS_UNKNOWN"}
 # A stated genitive owner needs at least a possessive accusative interpretation.
 if "owner" in specs and not any(tag(k)[0]["poss"]==3 for k in out["anchors"]["object"]["accepted_keys"]):
  return {**out,"reason":"UNSUPPORTED_POSSESSIVE_QUERY"}
 out.update(requested_role=role,reason=None);return out
def context_view(sentences,bindings):
 assert len(sentences)==len(bindings)==3
 out=[]
 for i,(text,b) in enumerate(zip(sentences,bindings)):
  e=clause(text,b,"C"+str(i+1));anchors={};valid=e["status"]!=UNKNOWN
  if valid:
   a=b["conditional_role_answer"]
   for name,case,key in (("predicate","Verb","predicate"),("subject","Nom","subject"),("object","Acc","object"),("owner","Gen","possessor")):
    if a.get(key) is None:continue
    t=b["tokens"][a[key]];anchors[name]=view(t,case,dict(e[name]["source"]))
   valid=all(v["complete"] for v in anchors.values())
  out.append(dict(sentence_id=e["sentence_id"],text=text,evidence=e,anchors=anchors,
   complete=valid,owner_state=e["status"] if valid else "ANALYSIS_UNKNOWN"))
 return out
def compare(a,b):
 if not a or not b:return "NO"
 if not a["complete"] or not b["complete"]:return "UNKNOWN"
 if norm(a["raw"])==norm(b["raw"]):return "YES_SURFACE"
 aa={json.dumps(x,ensure_ascii=False) for x in a["lexical_identities"]}
 bb={json.dumps(x,ensure_ascii=False) for x in b["lexical_identities"]}
 if not aa&bb:return "NO"
 if len(aa)==len(bb)==1:return "YES_LEXICAL"
 return "POSSIBLE"
def route(query,context):
 result=dict(requested_role=query["requested_role"],matching_event_ids=[],selected_event_id=None,
             routing_state="ANALYSIS_UNKNOWN",comparisons=[])
 if query["requested_role"]=="UNKNOWN":return result
 for c in context:
  cc={k:compare(v,c["anchors"].get(k)) for k,v in query["anchors"].items()}
  possible=all(v!="NO" for v in cc.values())
  guaranteed=all(v.startswith("YES_") for v in cc.values())
  result["comparisons"].append(dict(sentence_id=c["sentence_id"],anchors=cc,possible=possible,guaranteed=guaranteed))
  if possible:result["matching_event_ids"].append(c["sentence_id"])
 if len(context)!=3 or len({c["sentence_id"] for c in context})!=3 or not all(c["complete"] for c in context):return result
 hits=[x for x in result["comparisons"] if x["possible"]]
 if not hits:result["routing_state"]="NO_MATCH"
 elif len(hits)==1 and hits[0]["guaranteed"]:
  result.update(routing_state="UNIQUE",selected_event_id=hits[0]["sentence_id"])
 else:result["routing_state"]="AMBIGUOUS"
 return result
def select_field(query,routing,context):
 out=dict(state="ABSTAIN_ROUTE",requested_role=query["requested_role"],source=None,anchor=None,value=None)
 if routing["routing_state"]!="UNIQUE":return out
 c=next((c for c in context if c["sentence_id"]==routing["selected_event_id"]),None)
 if not c or not c["complete"]:return {**out,"state":"ANALYSIS_UNKNOWN"}
 if query["requested_role"]=="OVERT_OWNER":
  if c["owner_state"]==ABSENT:return {**out,"state":"EXPLICIT_ABSENCE","value":"Belirtilmedi","event_id":c["sentence_id"]}
  if c["owner_state"]!=PRESENT:return {**out,"state":"ANALYSIS_UNKNOWN"}
  key="owner"
 elif query["requested_role"]=="SUBJECT":key="subject"
 else:return out
 a=c["evidence"][key]
 return {**out,"state":"SOURCE_FIELD","value":a["raw"],"source":a["source"],"anchor":c["anchors"][key],"field":key}
def map_options(field,choices,option_candidates):
 out=dict(state=field["state"],prediction=None,supported_options=[],field=field)
 if len(choices)!=4:return {**out,"state":"OPTION_AMBIGUOUS"}
 if field["state"]=="EXPLICIT_ABSENCE":
  hits=[i for i,x in enumerate(choices) if x=="Belirtilmedi"]
  return {**out,"state":"ANSWER" if len(hits)==1 else "OPTION_AMBIGUOUS" if hits else "UNMAPPED",
          "prediction":hits[0] if len(hits)==1 else None,"supported_options":hits}
 if field["state"]!="SOURCE_FIELD":return out
 matches=[];unknown=False
 for i,x in enumerate(choices):
  if x=="Belirtilmedi":continue
  b=option_candidates.get(x,dict(raw=x,search_complete=False,candidates=[]))
  v=view(b,"Nom");c=compare(field["anchor"],v);unknown|=c=="UNKNOWN"
  if c in ("POSSIBLE","YES_SURFACE","YES_LEXICAL"):matches.append((i,c))
 out["supported_options"]=[i for i,c in matches]
 if unknown:return {**out,"state":"ANALYSIS_UNKNOWN"}
 if len(matches)==1 and matches[0][1].startswith("YES_"):return {**out,"state":"ANSWER","prediction":matches[0][0]}
 return {**out,"state":"OPTION_AMBIGUOUS" if matches else "UNMAPPED"}
def deterministic(query,routing,context,choices,option_candidates):
 return map_options(select_field(query,routing,context),choices,option_candidates)
def render(context,evidence,question,choices,arm,query,routing):
 from evidence_legacy import render as original
 assert arm in ("N","R","T")
 n=original(context,evidence,question,choices,"N")
 if arm=="N":return n
 role={"SUBJECT":"özne","OVERT_OWNER":"açık_sahip","UNKNOWN":"belirsiz"}[query["requested_role"]]
 trace="Soru çözümlemesi: istenen_rol="+role
 if arm=="T":
  states={"UNIQUE":"tekil","AMBIGUOUS":"çoklu_veya_belirsiz","NO_MATCH":"eşleşme_yok","ANALYSIS_UNKNOWN":"analiz_belirsiz"}
  trace+="; eşleşen_olay="+(routing["selected_event_id"] or "belirsiz")+"; eşleşme="+states[routing["routing_state"]]
 return n.replace("\nSoru: ","\n"+trace+".\nSoru: ",1)

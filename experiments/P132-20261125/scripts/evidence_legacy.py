"""Pure serialization boundary. No question, answer, generator roles or option arguments."""
import copy,json
UNKNOWN="ANALIZ_BELIRSIZ";ABSENT="NO_OVERT_OWNER";PRESENT="OVERT_OWNER"
def atom(text,t,sid):
 lo,hi=t["start"],t["end"]
 assert type(lo) is int and type(hi) is int and 0<=lo<hi<=len(text)
 assert text[lo:hi]==t["raw"]
 return dict(raw=t["raw"],source=dict(sentence_id=sid,start=lo,end=hi))
def clause(text,binding,sid):
 unknown=dict(sentence_id=sid,predicate=None,subject=None,object=None,owner=None,status=UNKNOWN)
 try:
  assert binding.get("status")=="G0_CONSENSUS"
  assert binding.get("enumeration_complete") is True and binding.get("candidate_generation_complete") is True
  answer=binding["conditional_role_answer"];assert isinstance(answer,dict)
  tokens=binding["tokens"];at=[atom(text,t,sid) for t in tokens]
  assert all(at[i]["source"]["end"]<=at[i+1]["source"]["start"] for i in range(len(at)-1))
  indexes=[answer[k] for k in ("predicate","subject","object")]
  assert all(type(i) is int and 0<=i<len(tokens) for i in indexes) and len(set(indexes))==3
  owner=answer.get("possessor")
  if owner is not None:
   assert type(owner) is int and 0<=owner<len(tokens) and owner not in indexes
   assert answer["possessed"]==answer["object"]
  else:assert answer.get("possessed") is None
  return dict(sentence_id=sid,**{k:at[answer[k]] for k in ("predicate","subject","object")},
              owner=at[owner] if owner is not None else None,status=ABSENT if owner is None else PRESENT)
 except (AssertionError,KeyError,TypeError,IndexError) as exc:
  return {**unknown,"reason":type(exc).__name__,"native_status":binding.get("status","MISSING")}
def build_evidence(sentences,bindings):
 assert len(sentences)==len(bindings)==3
 return [clause(s,b,"C"+str(i+1)) for i,(s,b) in enumerate(zip(sentences,bindings))]
def corrupt(evidence):
 assert len(evidence)==3
 out=copy.deepcopy(evidence)
 for i,r in enumerate(out):
  r["subject"]=copy.deepcopy(evidence[(i-1)%3]["subject"])
  r["owner"]=copy.deepcopy(evidence[(i-2)%3]["owner"])
  r["status"]=evidence[(i-2)%3]["status"]
 return out
def text_atom(a):
 if a is None:return "ÇÖZÜLEMEDİ"
 s=a["source"];return f'{a["raw"]} ({s["sentence_id"]}:{s["start"]}-{s["end"]})'
def evidence_text(evidence,arm):
 assert arm in ("P","E","N","X")
 if arm=="P":return ""
 data=corrupt(evidence) if arm=="X" else evidence
 lines=[]
 for r in data:
  owner=("—" if arm=="E" else "açık sahip belirtilmemiş") if r["status"]==ABSENT else text_atom(r["owner"])
  lines.append(r["sentence_id"]+" | eylem="+text_atom(r["predicate"])+" | özne="+text_atom(r["subject"])+
               " | nesne="+text_atom(r["object"])+" | açık sahip="+owner)
 return "\nOlay kanıtı:\n"+"\n".join(lines)
INSTRUCTION="Yalnız verilen bağlama göre cevapla. Sahibin kimliği açıkça belirtilmiyorsa Belirtilmedi seç. Yanıt olarak yalnız seçenek harfini ver."
def render(context,evidence,question,choices,arm):
 assert len(choices)==len(set(choices))==4
 return INSTRUCTION+"\n"+context+evidence_text(evidence,arm)+"\nSoru: "+question+"\n"+\
        "\n".join(chr(65+i)+") "+c for i,c in enumerate(choices))+"\nCevap:"

"""Exact frozen N output-head token contract, checked before model construction."""
from common import read,config,EXP,MODEL
EXPECTED=[362,425,356,422]
TEXTS=[" A"," B"," C"," D"]
def validate_readout(ids):
 assert type(ids) is list and all(type(x) is int for x in ids)
 assert ids==EXPECTED,"Output readout IDs differ from frozen N contract"
 contract=config()["runtime"]["output_label_contract"]
 assert contract["token_ids"]==EXPECTED and contract["texts"]==TEXTS
 for name in ("P131-20261125","P132-20261125"):
  assert read(EXP/name/"data/manifest.json")["label_token_ids"]==ids
 return True
def check_readout():
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(MODEL/"tokenizer.json"))
 cases=[]
 assert validate_readout(EXPECTED);cases.append("exact_P131_P132_contract")
 assert [tok.encode(x,add_special_tokens=False).ids for x in TEXTS]==[[x] for x in EXPECTED]
 assert [tok.decode([i]) for i in EXPECTED]==TEXTS
 cases.append("spaced_answer_tokenizer_roundtrip")
 for name,bad in (("bare_letters_rejected",[32,33,34,35]),
                  ("reordered_labels_rejected",list(reversed(EXPECTED))),
                  ("duplicate_label_rejected",[362,425,356,362])):
  try:validate_readout(bad)
  except AssertionError:cases.append(name)
  else:raise AssertionError(name)
 assert len(cases)==5
 return dict(status="PASS",cases=cases,label_token_ids=EXPECTED,label_texts=TEXTS,
  model_loaded=False,root_cause_regression=True)


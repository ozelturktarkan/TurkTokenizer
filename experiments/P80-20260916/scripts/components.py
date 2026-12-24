import sys
from p80_common import *
def component(arm):
 if arm=="p78":
  # The frozen P78 binary and the same P68 host/configuration as its integration run.
  from p80_native import Client
  from p80_bridge import install
  import optimized_p68
  m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
  c=Client();restore,counters=install(m,c)
  class P78:
   vocabulary_size=345127
   def encode(self,text):
    self.last=m.analyze_sentence(text);return self.last["input_ids"]
   def decode(self,ids):return m.decode(ids)
   def native_state(self):return dict(memory=c.checkpoint(),calls=dict(c.calls),counters=dict(counters))
   def close(self):
    restore();assert m.verify_integrity();m.close();self.native_final=c.close()
  return P78()
 if arm=="legacy_p21":
  site=SOURCE/"packaging/p21_beta/.validation/venv/Lib/site-packages"
  sys.path.insert(0,str(site))
  import turktokenizer
  assert "site-packages" in str(turktokenizer.__file__),turktokenizer.__file__
  return turktokenizer.load_selected()
 if arm=="bpe32k":
  dependencies()
  from tokenizers import Tokenizer
  t=Tokenizer.from_file(str(P56/"bpe32k.json"))
  class BPE:
   vocabulary_size=t.get_vocab_size()
   def encode(self,text):return t.encode(text,add_special_tokens=False).ids
   def decode(self,ids):return t.decode(ids,skip_special_tokens=False)
   def close(self):pass
  return BPE()
 if arm=="fallback2304":
  dependencies()
  from bpe_s06e_r4 import ByteBPE
  t=ByteBPE(read(SOURCE/"models/s06e-r4bpe/bpe.json"))
  class Small:
   vocabulary_size=len(t.pieces)
   def encode(self,text):return t.encode(text.encode("utf8"))
   def decode(self,ids):return t.decode(ids).decode("utf8")
   def close(self):pass
  return Small()
 raise ValueError(arm)

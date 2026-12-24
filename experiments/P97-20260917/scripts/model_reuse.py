# Import frozen P85 research model code; common is already bound to P86.
from common import *
import importlib.util
_spec=importlib.util.spec_from_file_location('p85_frozen_neural',P85/'scripts/neural.py');_mod=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_mod)
np=_mod.np;Model=_mod.Model;feature=_mod.feature;bucket=_mod.bucket;make_batch=_mod.make_batch;predict=_mod.predict

def load_model(arm,seed):
 structured=arm!='bpe';parent=P85 if structured else P83
 model=Model(seed,structured,read(P83/'data/semantic-registry.json')['semantic_count']+1,prefix=structured,fusion=arm.removeprefix('fused_') if structured else None)
 with np.load(parent/'models'/f'{arm}-{seed}.npz') as z:
  assert set(z.files)==set(model.p)
  for k in model.p:model.p[k][...]=z[k]
 model.first={};model.second={};return model
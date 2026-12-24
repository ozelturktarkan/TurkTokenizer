from common import *
import torch
from torch import nn
from torch.nn import functional as F
from transformers import AutoModelForCausalLM
from peft import LoraConfig,TaskType,get_peft_model
def batch(records,arm,device):
 assert arm in ARMS and records
 # Common padding across arms for the same records, explicit mask preserves EOS.
 width=max(len(r["ids"][a]) for r in records for a in ARMS)
 assert width<=512
 ids=torch.full((len(records),width),151643,dtype=torch.long)
 mask=torch.zeros_like(ids,dtype=torch.bool)
 for i,r in enumerate(records):
  x=r["ids"][arm];ids[i,:len(x)]=torch.tensor(x);mask[i,:len(x)]=True
 return dict(ids=ids.to(device),mask=mask.to(device),
             labels=torch.tensor([r["target"] for r in records],dtype=torch.long,device=device))
class ChoiceModel(nn.Module):
 def __init__(self,peft_model,labels):
  super().__init__();self.language=peft_model
  self.register_buffer("label_ids",torch.tensor(labels,dtype=torch.long),persistent=False)
  self.assert_contract()
 def assert_contract(self):
  for n,p in self.language.named_parameters():
   trainable=".lora_A." in n or ".lora_B." in n
   assert p.requires_grad==trainable,n
   if trainable:assert p.dtype==torch.float32,n
  assert sum(p.numel() for p in self.language.parameters() if p.requires_grad)==1146880
 def forward(self,b):
  base=self.language.get_base_model()
  position=(b["mask"].long().cumsum(-1)-1).clamp_min(0)
  hidden=base.model(input_ids=b["ids"],attention_mask=b["mask"],position_ids=position,
                    use_cache=False,return_dict=True).last_hidden_state
  last=hidden[torch.arange(len(hidden),device=hidden.device),b["mask"].sum(-1)-1]
  return F.linear(last,base.get_output_embeddings().weight.index_select(0,self.label_ids)).float()
 def snapshot(self):return {n:p.detach().cpu().clone() for n,p in self.named_parameters() if p.requires_grad}
 def restore(self,state):
  params={n:p for n,p in self.named_parameters() if p.requires_grad}
  assert set(params)==set(state)
  with torch.no_grad():
   for n,p in params.items():
    assert state[n].shape==p.shape and state[n].dtype==torch.float32 and torch.isfinite(state[n]).all()
    p.copy_(state[n].to(p.device))
  self.assert_contract()
 def counts(self):return dict(trainable=sum(p.numel() for p in self.parameters() if p.requires_grad),
                             frozen=sum(p.numel() for p in self.parameters() if not p.requires_grad))
 def frozen_hash(self):return tensor_hash((n,p) for n,p in self.named_parameters() if not p.requires_grad)
def build(device="cuda"):
 versions();c=config()["model"]
 torch.manual_seed(c["training_seed"])
 assert not device.startswith("cuda") or torch.cuda.is_bf16_supported()
 base=AutoModelForCausalLM.from_pretrained(str(MODEL),local_files_only=True,trust_remote_code=False,
        dtype=torch.bfloat16,low_cpu_mem_usage=True,device_map={"":device},attn_implementation="sdpa")
 base.requires_grad_(False);base.config.use_cache=False
 base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
 torch.manual_seed(c["training_seed"])
 l=LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=0.,
              target_modules=["q_proj","v_proj"],bias="none",init_lora_weights=True)
 model=get_peft_model(base,l,autocast_adapter_dtype=True)
 for p in model.parameters():
  if p.requires_grad:p.data=p.data.float()
 return ChoiceModel(model,read(BASE/"data/manifest.json")["label_token_ids"]).to(device)

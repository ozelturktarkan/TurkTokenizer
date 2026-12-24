"""Separate UA experiment; inherits the unchanged S05e decoder configuration."""
import argparse,json
from pathlib import Path
import bootstrap
from runtime_s05_ablation import AblationRuntime,AblationSelector
from s05_ua_features import UARanker

class UASelector(AblationSelector):
    def __init__(self,rows):
        super().__init__('u',rows);self.arm='ua';self.ranker=UARanker()
    def manifest(self):
        return {**super().manifest(),'selection_followup':'S05e-UA-v0.1.0',
                'objective_change':'U-plus-existing-A-local-features','decoder_weights_changed':False}

class UARuntime(AblationRuntime):
    def __init__(self,context_enabled=True,multilevel=False):
        super().__init__('u',False,multilevel);self.arm='ua'
        if context_enabled:self.context_selector=UASelector(self.analyzer.rows)
    def analyze_sentence(self,text):
        out=super().analyze_sentence(text)
        out['tokenizer_version']='S05e-UA-v0.1.0';out['experiment']['id']='S05e-UA-v0.1.0'
        return out

def make_runtime(arm='ua',context_enabled=True,multilevel=False):
    if arm!='ua':raise ValueError(arm)
    return UARuntime(context_enabled,multilevel)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('text');p.add_argument('--output',type=Path)
    a=p.parse_args();payload=json.dumps(make_runtime(multilevel=True).analyze_sentence(a.text),ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')

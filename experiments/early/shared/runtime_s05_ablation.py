"""S05 morphology and frozen AB04 decoder; only the local feature fit varies."""
import argparse, json
from pathlib import Path
import bootstrap
from runtime_s05six import SixRuntime, SixSelector
from s05_ablation_features import ARMS, AblationRanker

class AblationSelector(SixSelector):
    def __init__(self, arm, rows):
        # b has exactly the frozen S05 graph/view/ngram configuration.
        super().__init__('b',rows)
        self.arm = arm
        self.ranker = AblationRanker(arm)

    def manifest(self):
        return {**super().manifest(), 'selection_followup': 'S05e-ablation-'+self.arm,
                'objective_change': 'S05e-ablation-v0.1.0/'+self.arm}

class AblationRuntime(SixRuntime):
    def __init__(self, arm='cu', context_enabled=True, multilevel=False):
        if arm not in ARMS: raise ValueError(arm)
        super().__init__('b',False,multilevel)
        self.arm = arm
        if context_enabled: self.context_selector = AblationSelector(arm,self.analyzer.rows)

    def analyze_sentence(self,text):
        # Run the inherited S05 candidate generation directly. Multi-level
        # rendering needs no alternate segmenter for the compound arm names.
        from runtime_s05 import S05Runtime
        out = S05Runtime.analyze_sentence(self,text)
        out['tokenizer_version'] = 'S05e-ablation-'+self.arm+'-v0.1.0'
        out['experiment'] = {'id':'S05e-ablation-v0.1.0','arm':self.arm,
                             'same_original_candidates':True,'default_promoted':False}
        if self.multilevel:
            from multilevel import represent
            out['ab04_multilevel'] = represent(out)
        return out

def make_runtime(arm='cu',context_enabled=True,multilevel=False):
    return AblationRuntime(arm,context_enabled,multilevel)

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('text');p.add_argument('--arm',choices=ARMS,default='cu');p.add_argument('--output',type=Path)
    a=p.parse_args();payload=json.dumps(make_runtime(a.arm,multilevel=True).analyze_sentence(a.text),ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')

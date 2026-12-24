"""Six reproducible experimental descendants of S05; existing default untouched."""
import argparse,json
from pathlib import Path
import bootstrap
from bootstrap import ROOT,UPSTREAM
from runtime_s05 import S05Runtime
from context_s05 import S05Selector
from r5.ngram import NgramModel
from s05six_features import ExperimentalRanker,PooledRanker,Segmenter,realized_parts

ARMS=tuple('abcdef')
def read(p):return json.loads(p.read_text(encoding='utf-8'))

class SixSelector(S05Selector):
    def __init__(self,arm,rows):
        self.arm=arm
        model_path=ROOT/'models/s05six/a-views.json' if arm in {'a','f'} else UPSTREAM/'models/view-counts.json'
        super().__init__(read(model_path),rows,read(ROOT/'models/context-ranker.json'))
        if arm in {'a','f'}:
            self.ngram=NgramModel(ROOT/'models/s05six/a-ngram.json')
            self.reference_selector.ngram=self.ngram
        if arm in 'bcde':self.ranker=ExperimentalRanker(arm)
        elif arm=='f':self.ranker=PooledRanker(self.ranker)

    def manifest(self):
        return {**super().manifest(),'selection_followup':'S05'+self.arm,'additional_model_fit':True,
                'new_training_in_S05':True,'candidate_coverage_changed':False,'same_final_objective_as':None,
                'scoring_model_baseline':'S05-E1','objective_change':'S05-six-v0.1.0/'+self.arm,
                'default_runtime_promoted':False,'outer_search_exact':False}

class SixRuntime(S05Runtime):
    def __init__(self,arm='f',context_enabled=True,multilevel=False):
        if arm not in ARMS:raise ValueError(arm)
        super().__init__(False);self.arm=arm;self.multilevel=multilevel
        if context_enabled:self.context_selector=SixSelector(arm,self.analyzer.rows)

    def analyze_sentence(self,text):
        out=super().analyze_sentence(text)
        out['tokenizer_version']='S05'+self.arm+'-v0.1.0'
        out['experiment']={'id':'S05-six-v0.1.0','arm':'S05'+self.arm,'morphology_baseline':'S05-E1',
                           'same_original_candidates':True,'default_promoted':False}
        if self.multilevel:
            from multilevel import represent
            out['ab04_multilevel']=represent(out)
            # Display real statistical splits separately from grammatical paths.
            splitters={m:Segmenter(m) for m in 'de'} if self.arm=='f' else (
                {self.arm:Segmenter(self.arm)} if self.arm in 'de' else {})
            out['experimental_segmentation']={'space':'NFC_TURKISH_LOWER_NORMALIZED_WORD',
                'statistical_pieces_are_gold_morphemes':False,'tokens':[
                {'token_index':i,'raw':t['raw'],
                 'statistical_pieces':{m:list(s.split(t['raw'])) for m,s in splitters.items()},
                 'preferred_realized_parts':realized_parts(t['context_decision']['preferred_analysis'])
                    if t.get('context_decision',{}).get('preferred_analysis') else None}
                for i,t in enumerate(out['tokens'])]}
        return out

def make_runtime(arm='f',context_enabled=True,multilevel=False):return SixRuntime(arm,context_enabled,multilevel)

def main():
    p=argparse.ArgumentParser(description='S05a–S05f karşılaştırmalı deneyleri')
    p.add_argument('text',nargs='?');p.add_argument('--file',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--arm',choices=ARMS,default='f');p.add_argument('--no-context',action='store_true')
    a=p.parse_args()
    if (a.text is None)==(a.file is None):p.error('Metin veya --file verin.')
    out=make_runtime(a.arm,not a.no_context,True).analyze_sentence(a.text if a.text is not None else a.file.read_text(encoding='utf-8'))
    payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')

if __name__=='__main__':main()

"""S06 integration experiment over unchanged S05 morphology and AB04 v0.5.0."""
import argparse,json
from pathlib import Path
import bootstrap
from bootstrap import ROOT,UPSTREAM
from runtime_s05 import S05Runtime
from context_s06 import make_selector
from multilevel import represent

ARMS=('ab00','ab04','hybrid')


class S06Runtime(S05Runtime):
    def __init__(self,arm='hybrid',context_enabled=True,multilevel=True):
        if arm not in ARMS:raise ValueError('Unknown experiment arm: '+str(arm))
        super().__init__(context_enabled=False)
        self.arm=arm;self.multilevel=multilevel
        if context_enabled:
            views=json.loads((UPSTREAM/'models/view-counts.json').read_text(encoding='utf-8'))
            model=json.loads((ROOT/'models/context-s06.json').read_text(encoding='utf-8')) if arm!='ab04' else None
            self.context_selector=make_selector(arm,views,self.analyzer.rows,model)
    def analyze_sentence(self,text):
        out=super().analyze_sentence(text)
        out['experiment']={'id':'S06-H1','arm':self.arm,'morphology':'AB00-R1-S05-E1',
            'selection_revision':'S06','ab04_algorithm':'v0.5.0-P8' if self.arm!='ab00' else None,
            'ab04_word_path_evidence':self.arm!='ab00','s06_context_ranker':self.arm!='ab04',
            'statistical_model_fit':'TRAIN-only','candidate_inventory_changed':False,
            'default_runtime_promoted':False}
        if self.multilevel:out['ab04_multilevel']=represent(out)
        return out


def make_runtime(arm='hybrid',context_enabled=True,multilevel=True):
    return S06Runtime(arm,context_enabled,multilevel)


def main():
    p=argparse.ArgumentParser(description='AB00 + AB04 S06 hibrit deneyi')
    p.add_argument('text',nargs='?');p.add_argument('--file',type=Path)
    p.add_argument('--arm',choices=ARMS,default='hybrid')
    p.add_argument('--output',type=Path);p.add_argument('--no-context',action='store_true')
    args=p.parse_args()
    if (args.text is None)==(args.file is None):p.error('Metin veya --file seçeneklerinden tam birini verin.')
    raw=args.file.read_text(encoding='utf-8') if args.file else args.text
    out=make_runtime(args.arm,not args.no_context).analyze_sentence(raw)
    payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if args.output:args.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')


if __name__=='__main__':main()

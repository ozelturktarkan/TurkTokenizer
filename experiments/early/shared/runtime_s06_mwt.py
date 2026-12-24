"""Final S06 model after explicit TRAIN copula MWT alignment repair."""
import argparse,json
from pathlib import Path
import bootstrap
from bootstrap import ROOT,UPSTREAM
from runtime_s06 import S06Runtime,ARMS
from context_s06 import make_selector


class S06MWTRuntime(S06Runtime):
    def __init__(self,arm='hybrid',context_enabled=True,multilevel=True):
        super().__init__(arm,False,multilevel)
        if context_enabled:
            views=json.loads((UPSTREAM/'models/view-counts.json').read_text(encoding='utf-8'))
            model=json.loads((ROOT/'models/context-s06-mwt.json').read_text(encoding='utf-8')) if arm!='ab04' else None
            self.context_selector=make_selector(arm,views,self.analyzer.rows,model)
    def analyze_sentence(self,text):
        out=super().analyze_sentence(text)
        out['experiment']['id']='S06-M2'
        out['experiment']['training_copula_MWT_alignment_repaired']=self.arm!='ab04'
        return out


def make_runtime(arm='hybrid',context_enabled=True,multilevel=True):
    return S06MWTRuntime(arm,context_enabled,multilevel)


def main():
    p=argparse.ArgumentParser(description='AB00 + AB04 S06-M2 hibrit deneyi')
    p.add_argument('text',nargs='?');p.add_argument('--file',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--arm',choices=ARMS,default='hybrid')
    args=p.parse_args()
    if (args.text is None)==(args.file is None):p.error('Metin veya --file seçeneklerinden tam birini verin.')
    out=make_runtime(args.arm).analyze_sentence(args.file.read_text(encoding='utf-8') if args.file else args.text)
    out['experiment']['id']='S06-M2'
    payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if args.output:args.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')


if __name__=='__main__':main()

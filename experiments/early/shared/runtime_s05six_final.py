"""S05a/f nominal schema repair; b/c/d/e remain the exact initial predictors."""
import argparse,json
from pathlib import Path
from runtime_s05six import SixRuntime,ARMS,ROOT
from r5.ngram import NgramModel

class NominalAlignedRuntime(SixRuntime):
    def __init__(self,arm='f',context_enabled=True,multilevel=False):
        super().__init__(arm,context_enabled,multilevel)
        if context_enabled:
            self.context_selector.ngram=NgramModel(ROOT/'models/s05six/nominal-case/a-ngram.json')
            self.context_selector.reference_selector.ngram=self.context_selector.ngram

    def analyze_sentence(self,text):
        out=super().analyze_sentence(text)
        out['tokenizer_version']='S05'+self.arm+'-v0.1.1'
        out['experiment']['implementation_revision']='S05-six-nominal-schema-R2'
        return out

def make_runtime(arm='f',context_enabled=True,multilevel=False):
    if arm in {'a','f'}:return NominalAlignedRuntime(arm,context_enabled,multilevel)
    return SixRuntime(arm,context_enabled,multilevel)

def main():
    p=argparse.ArgumentParser(description='S05a–S05f son karşılaştırma sürümleri')
    p.add_argument('text',nargs='?');p.add_argument('--file',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--arm',choices=ARMS,default='f');p.add_argument('--no-context',action='store_true');a=p.parse_args()
    if (a.text is None)==(a.file is None):p.error('Metin veya --file verin.')
    out=make_runtime(a.arm,not a.no_context,True).analyze_sentence(a.text if a.text is not None else a.file.read_text(encoding='utf-8'))
    payload=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
    if a.output:a.output.write_text(payload,encoding='utf-8')
    else:print(payload,end='')

if __name__=='__main__':main()

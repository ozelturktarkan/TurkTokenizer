"""S05 suffix revision; repeat permissions require observed adjacent raw words."""
import argparse
import copy
import json
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from runtime_s02 import S02Runtime, read
from analyzer_s05 import S05Analyzer
from context_s05 import S05Selector
from common import lower


class S05Runtime(S02Runtime):
    def __init__(self, context_enabled=True):
        super().__init__(analyzer=S05Analyzer(), context_enabled=False)
        self._raw_runtime = S02Runtime(analyzer=self.analyzer, context_enabled=False)
        if context_enabled:
            self.context_selector = S05Selector(json.loads(read(UPSTREAM / 'models/view-counts.json')),
                self.analyzer.rows, json.loads(read(ROOT / 'models/context-ranker.json')))

    def analyze_sentence(self, text):
        out = self._raw_runtime.analyze_sentence(text)
        ts = out['tokens']
        partners = {}
        for i in range(len(ts)-1):
            left, right = ts[i], ts[i+1]
            gap = text[left['end']:right['start']]
            if (lower(left['raw']).isalpha() and lower(left['raw']) == lower(right['raw'])
                    and gap and gap.isspace() and '\n' not in gap and '\r' not in gap):
                partners.setdefault(i, []).append(i+1)
                partners.setdefault(i+1, []).append(i)
        for i, neighbors in partners.items():
            result = copy.deepcopy(self.analyzer.analyze_repeated(ts[i]['raw']))
            for a in result['analyses']:
                if 'CONV_REPEAT_A' in a['morpheme_ids']:
                    a['construction_support'] = {'type':'REPEATED_CONVERB', 'matching_tokens':neighbors}
            ts[i]['analysis'] = result
            ts[i]['selection_status'] = 'UNRESOLVED' if len(result['analyses']) != 1 else 'SINGLE_GRAMMAR_CANDIDATE'
        out['tokenizer_version'] = 'S05-E1'
        out['morphology_revision'] = 'S05-E1'
        return self.context_selector.apply(out) if self.context_selector else out


def make_runtime(context_enabled=True): return S05Runtime(context_enabled)


def main():
    parser = argparse.ArgumentParser(description='S05-E1 ek sözlüğü ve morfoloji düzeltmesi')
    parser.add_argument('text', nargs='?')
    parser.add_argument('--file', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--no-context', action='store_true')
    args = parser.parse_args()
    if (args.text is not None) == (args.file is not None): parser.error('Metin veya --file seçeneklerinden tam birini verin.')
    result = make_runtime(not args.no_context).analyze_sentence(read(args.file) if args.file else args.text)
    result['experiment'] = {'id':'S05-E1','scoring_baseline':'S03-N1','morphology_baseline':'S04-D1'}
    payload = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output: args.output.write_text(payload, encoding='utf-8')
    else: print(payload, end='')


if __name__ == '__main__': main()

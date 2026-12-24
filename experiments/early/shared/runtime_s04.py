"""S04-D1 dictionary review runtime. S03 scoring is held fixed by default."""
import argparse
import json
from pathlib import Path
import bootstrap
from bootstrap import ROOT, UPSTREAM
from runtime_s02 import S02Runtime, read
from analyzer_s04 import S04Analyzer
from context_s03 import S03Selector


def make_runtime(context_enabled=True):
    runtime = S02Runtime(analyzer=S04Analyzer(), context_enabled=context_enabled)
    if context_enabled:
        runtime.context_selector = S03Selector(json.loads(read(UPSTREAM / 'models/view-counts.json')),
            runtime.analyzer.rows, json.loads(read(ROOT / 'models/context-ranker.json')))
    return runtime


def main():
    parser = argparse.ArgumentParser(description='S04-D1 kaynaklı sözlük düzeltmesi; değerlendirme sürümü')
    parser.add_argument('text', nargs='?')
    parser.add_argument('--file', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--no-context', action='store_true')
    args = parser.parse_args()
    if (args.text is not None) == (args.file is not None):
        parser.error('Metin veya --file seçeneklerinden tam birini verin.')
    result = make_runtime(not args.no_context).analyze_sentence(read(args.file) if args.file else args.text)
    result['experiment'] = {'id': 'S04-D1', 'status': 'DICTIONARY_REVIEW', 'scoring_baseline': 'S03-N1'}
    payload = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output: args.output.write_text(payload, encoding='utf-8')
    else: print(payload, end='')


if __name__ == '__main__': main()

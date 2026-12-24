"""Current selected tokenizer. Historical versioned entry points stay intact."""
import argparse
import json
from pathlib import Path
from bootstrap import ROOT


def load_selected():
    from stable_p21 import DIRECTORY,VERSION,digest,load
    selection=json.loads((ROOT/'releases/selected.json').read_text(encoding='utf8'))
    if selection.get('release')!=VERSION or selection.get('channel')!='stable':
        raise ValueError('UNKNOWN_SELECTED_RELEASE')
    if digest(DIRECTORY/'lock.json')!=selection['lock_sha256']:
        raise ValueError('SELECTED_RELEASE_LOCK_CHANGED')
    if digest(DIRECTORY/'validation.json')!=selection['validation_sha256']:
        raise ValueError('SELECTED_RELEASE_VALIDATION_CHANGED')
    return load()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='P21 kararlı TürkTokenizer')
    parser.add_argument('text',nargs='?');parser.add_argument('--file',type=Path)
    args=parser.parse_args()
    if (args.text is None)==(args.file is None):parser.error('Metin veya --file verin.')
    text=args.text if args.text is not None else args.file.read_bytes().decode('utf8')
    print(json.dumps(load_selected().analyze_sentence(text),ensure_ascii=False,indent=2))

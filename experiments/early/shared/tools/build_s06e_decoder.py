"""Make an isolated decoder revision from the frozen parent, with two hooks."""
import inspect
import sys
import textwrap
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import GlobalSelector

if __name__ == '__main__':
    target = ROOT / 'decoder_s06e.py'
    if target.exists():
        raise RuntimeError('Refusing to overwrite ' + str(target))
    source = textwrap.dedent(inspect.getsource(GlobalSelector.apply))
    source = source.replace('def apply(self,sentence):', 'def decode_sentence(self,sentence):', 1)
    first = "    tokens=sentence['tokens'];solutions=[];boundaries=[];counts="
    assert source.count(first) == 1
    source = source.replace(first, "    self.s06e_marginals = {}\n" + first, 1)
    point = '        complete=all(tokens[i][\'analysis\'][\'search_complete\'] for i in block)'
    assert source.count(point) == 1
    source = source.replace(point, '        self.s06e_marginals.update({i: dict(marginals[k]) for k, i in enumerate(block)})\n' + point, 1)
    header = '''"""Isolated S06E decoder: parent decisions plus exact marginal export.

The original global_context.py remains frozen. Sequence signatures enter via
the shared S06E adapter; the parent decision policy is retained for comparison.
"""
import json
import math
from r5.legacy_context import finite, group_key
from r5.sequence import decode
from analysis_schema_s06e import signature

'''
    target.write_text(header + source, encoding='utf-8')
    print('Created decoder_s06e.py', flush=True)

import sys
from pathlib import Path
b=Path(__file__).resolve().parents[1]
q=b/"scripts/p78_support.py";s=q.read_text()
tail=(b/"scripts/client-methods.txt").read_text()
at=s.index("\ndef node_blob")
s=s[:at]+"\n"+tail+s[at:]
s=s.replace("def __init__(self):\n  verify_protocol();self.process=","def __init__(self,*,development=False):\n  if not development:verify_protocol()\n  executable=BASE/('bin/a1_rules_dev.exe' if development else 'bin/a1_rules_v1.exe')\n  self.process=")
s=s.replace('str(BASE/"bin/a1_rules_v1.exe")','str(executable)')
needle='assert self.take(8)==b"P78A23v1";self.loaded=self.memory()'
s=s.replace(needle,'self.calls.update({k:0 for k in ["rule_transitions","rule_contexts","predicates","record_checks","final_checks","next_checks","expansions","replay_steps"]+["internal_"+k for k in AUDIT_KEYS]})\n  '+needle)
s=s.replace('Python A1 transitions/context/search/projection/replay,','Python A1 DFS/projection/replay loops,')
s=s.replace('A1 initial state, class order, changed stem and prefix viability now run natively.','A1 initial state, class order, changed stem and prefix viability run natively. P78 transitions/context/predicates/local/next/final checks and each state expansion run natively.')
q.write_text(s,encoding="utf8")
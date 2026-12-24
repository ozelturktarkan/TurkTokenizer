import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p77_support import *
from bridge import install
import optimized_p68
m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
restore,counters=install(m,None)
restore();assert m.verify_integrity();m.close()
write(BASE/"results/development-bindings-check.json",dict(status="PASS",scope="Construct and restore private AST bindings; no native functional test or protocol freeze yet",counters=counters))
print("PRIVATE AST BINDINGS PASS")
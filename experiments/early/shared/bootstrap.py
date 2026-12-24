"""Resolve the immutable, bundled AB00 / AB04 parent; no network at runtime."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / 'upstream'
sys.path[:0] = [str(ROOT), str(ROOT / 'tools'), str(UPSTREAM), str(UPSTREAM / 'tools'),
               str(UPSTREAM / 'base/src'), str(UPSTREAM / 'base/tools')]


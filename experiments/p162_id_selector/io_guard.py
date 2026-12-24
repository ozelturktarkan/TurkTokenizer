"""Bounded Windows sharing-violation retries; never truncate the live JSON file."""
import json
import os
from pathlib import Path
import tempfile
import time


def atomic_json(path,value,*,attempts=20,replace=None,sleep=None):
    path = Path(path)
    replace = os.replace if replace is None else replace
    sleep = time.sleep if sleep is None else sleep
    fd,name = tempfile.mkstemp(prefix=path.name+'.',suffix='.tmp',dir=path.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd,'w',encoding='utf8') as stream:
            stream.write(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
        for attempt in range(attempts):
            try:
                replace(tmp,path)
                return
            except OSError as exc:
                if getattr(exc,'winerror',None) not in (5,32,33) or attempt+1==attempts:
                    raise
                sleep(min(0.025*2**attempt,0.25))
    finally:
        # Only our unique temporary file, never another writer's file.
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass


def publish_status(path,value,warn):
    try:
        atomic_json(path,value,attempts=5)
        return True
    except OSError as exc:
        # A progress display cannot invalidate successfully computed results.
        # Critical result/model writes still propagate failures via atomic_json.
        warn(f'P162_STATUS_WRITE_WARNING: {path}: {exc}')
        return False

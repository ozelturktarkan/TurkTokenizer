"""Fast filesystem/fault-injection checks, without model imports or experiments."""
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
from experiments.p162_id_selector import io_guard


def check():
    base = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='io-check-',dir=base) as directory:
        folder = Path(directory).resolve()
        assert folder.is_relative_to(base.resolve())
        path = folder/'status.json'
        io_guard.atomic_json(path,{'value':'old'})
        calls,delays = [],[]
        def temporary_lock(source,target):
            calls.append(source)
            assert json.loads(path.read_text(encoding='utf8'))=={'value':'old'}
            if len(calls)<3:
                error = PermissionError('injected Windows sharing violation')
                error.winerror = 5
                raise error
            source.replace(target)
        io_guard.atomic_json(path,{'value':'new'},replace=temporary_lock,sleep=delays.append)
        assert len(calls)==3 and len(delays)==2
        assert json.loads(path.read_text(encoding='utf8'))=={'value':'new'}
        assert not list(folder.glob('*.tmp'))
        def permanent_lock(source,target):
            error = PermissionError('persistent Windows lock')
            error.winerror = 32
            raise error
        try:
            io_guard.atomic_json(path,{'value':'bad'},attempts=2,replace=permanent_lock,sleep=lambda _:None)
        except PermissionError:
            pass
        else:
            raise AssertionError('Critical JSON failure was suppressed')
        assert json.loads(path.read_text(encoding='utf8'))=={'value':'new'}
        assert not list(folder.glob('*.tmp'))
        warnings=[]
        with patch.object(io_guard,'atomic_json',side_effect=PermissionError('busy')):
            assert io_guard.publish_status(path,{},warnings.append) is False
        assert len(warnings)==1
        # Non-sharing errors must propagate immediately, not trigger a retry loop.
        def other_error(source,target):
            raise OSError('disk error')
        delays=[]
        try:
            io_guard.atomic_json(path,{},replace=other_error,sleep=delays.append)
        except OSError:
            pass
        else:
            raise AssertionError('Non-sharing failure suppressed')
        assert delays==[] and not list(folder.glob('*.tmp'))

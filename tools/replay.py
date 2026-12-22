"""Check every public experiment with the standard library."""
import hashlib
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit("Use ordinary Python with assertions enabled")
root = Path(__file__).resolve().parents[1]
for exp in sorted((root / "experiments").glob("GFX-*")):
    print(exp.name, flush=True)
    checked = set()
    for line in (exp / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        assert Path(name).name == name and name not in checked
        assert hashlib.sha256((exp / name).read_bytes()).hexdigest() == digest, name
        checked.add(name)
    assert checked == {f.name for f in exp.iterdir() if f.is_file() and f.name != "SHA256SUMS"}
    subprocess.run([sys.executable, "-B", "replay.py"], cwd=exp, check=True)
    print(exp.name, "passed", len(checked), "files", flush=True)

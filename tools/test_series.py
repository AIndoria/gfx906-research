"""Negative controls. Use a local Ruby clone with the release base."""
import json
import shutil
import sys
import tempfile
from pathlib import Path
from series import verify, ROOT

def reject(repo, folder, why):
    try:
        verify(repo, folder)
    except SystemExit as exc:
        if why in str(exc):
            print("Correctly rejected", exc)
            return
        raise
    raise RuntimeError("Accepted an invalid patch series")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        series = Path(temp) / "copy"
        shutil.copytree(ROOT / "inkling-02", series)
        manifest = series / "manifest.json"
        spec = json.loads(manifest.read_text())
        patch = series / spec["patches"][0]["file"]
        data = patch.read_bytes()
        patch.write_bytes(data + b" ")
        reject(sys.argv[1], series, "digest mismatch")
        patch.write_bytes(data)
        spec["patches"][0]["tree"] = "0" * 40
        manifest.write_text(json.dumps(spec))
        reject(sys.argv[1], series, "tree mismatch")
        spec["patches"].reverse()
        manifest.write_text(json.dumps(spec))
        reject(sys.argv[1], series, "wrong tip")

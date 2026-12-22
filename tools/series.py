"""Generate ordered diffs from Ruby commits and replay them without touching a checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1] / "patches" / "ruby"

def check(ok, message):
    if not ok:
        raise SystemExit(message)

def git(repo, *args, env=None, data=None):
    return subprocess.run(["git", "-C", repo, *args], env=env, input=data,
                          stdout=subprocess.PIPE, check=True).stdout

def resolve(repo, revision):
    return git(repo, "rev-parse", "--verify", "--end-of-options", revision).decode().strip()

def generate(repo, recipe, dest):
    """Regenerate in an empty directory from the named implementation commits."""
    dest.mkdir(parents=True, exist_ok=False)
    base = resolve(repo, recipe["base"] + "^{commit}")
    tip = resolve(repo, recipe["tip"] + "^{commit}")
    record = dict(recipe, base=base, tip=tip, patches=[])
    previous = base
    for i, sha in enumerate(git(repo, "rev-list", "--reverse", base+".."+tip).decode().split(), 1):
        check(git(repo, "show", "-s", "--format=%P", sha).decode().strip() == previous,
              "requires linear commits descending from base")
        name = f"{i:02d}-{sha[:12]}.patch"
        raw = git(repo, "-c", "core.quotePath=true", "diff", "--binary", "--full-index",
                  "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color",
                  "--src-prefix=a/", "--dst-prefix=b/", "--diff-algorithm=myers",
                  previous, sha, "--")
        check(raw, "empty diff")
        (dest/name).write_bytes(raw)
        record["patches"].append(dict(file=name, commit=sha,
            subject=git(repo, "show", "-s", "--format=%s", sha).decode().strip(),
            sha256=hashlib.sha256(raw).hexdigest(), tree=resolve(repo, sha+"^{tree}")))
        previous = sha
    check(previous == tip and previous != base, "invalid series")
    (dest/"manifest.json").write_text(json.dumps(record, indent=2)+"\n")

def verify(repo, folder):
    spec = json.loads((folder/"manifest.json").read_text())
    base = spec["base"]
    check(resolve(repo,base+"^{commit}") == base, "missing exact upstream base")
    objects = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects").decode().strip()
    with tempfile.TemporaryDirectory() as td:
        obj = Path(td)/"objects"
        obj.mkdir()
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(td)/"index"),
                   GIT_OBJECT_DIRECTORY=str(obj), GIT_ALTERNATE_OBJECT_DIRECTORIES=objects)
        git(repo, "read-tree", base, env=env)
        check(spec["patches"] and spec["patches"][-1]["commit"]==spec["tip"], "wrong tip")
        for i, entry in enumerate(spec["patches"], 1):
            name=entry["file"]
            check(name == f"{i:02d}-{entry['commit'][:12]}.patch", "unexpected filename")
            raw=(folder/name).read_bytes()
            check(hashlib.sha256(raw).hexdigest() == entry["sha256"], "digest mismatch in "+name)
            git(repo, "apply", "--cached", "--whitespace=nowarn", "-", env=env, data=raw)
            tree=git(repo, "write-tree", env=env).decode().strip()
            check(tree == entry["tree"], "tree mismatch at "+name)
            print(folder.name, name, tree)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("ruby",type=Path,help="local Ruby Git clone")
    p.add_argument("--generate",type=Path,help="new output directory, requires all source commits")
    args=p.parse_args()
    source=ROOT
    if args.generate:
        source=args.generate
        source.mkdir(parents=True,exist_ok=False)
        for recipe in json.loads((ROOT/"series.json").read_text()):
            generate(args.ruby,recipe,source/recipe["id"])
    for recipe in json.loads((ROOT/"series.json").read_text()):
        sub=source/recipe["id"]
        manifest=json.loads((sub/"manifest.json").read_text())
        check(all(manifest.get(k)==v for k,v in recipe.items()), "recipe mismatch")
        verify(args.ruby,sub)

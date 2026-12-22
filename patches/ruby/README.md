# Ruby patches

The source of each change is a commit in Ruby or the [implementation fork](https://github.com/AIndoria/ruby-gfx906). Update the implementation there and regenerate its diffs here. The [recipe](series.json) pins a linear range. Each generated manifest records the parent base, ordered commit IDs, subjects, SHA-256 digests and the full tree after each patch.

| Series | Exact base prefix | Scope | Status |
|---|---|---|---|
| [upload-01](upload-01/manifest.json) | `aeb5fd9` | Bounded Inkling transfers, Qwen4 staging and failure tests | Historical · upstreamed in 2.1.3 after [#38](https://github.com/G0ldd1/ruby-gfx906/pull/38) |
| [inkling-01](inkling-01/manifest.json) | `a6a15b8` | Decode batching and 512 top-K cases | Historical · upstreamed in 2.2.0 via [#40](https://github.com/G0ldd1/ruby-gfx906/pull/40) |
| [inkling-02](inkling-02/manifest.json) | `9761cca` | Wave reductions, attention bias and cross-build checks | Experimental · [proposed in #55](https://github.com/G0ldd1/ruby-gfx906/pull/55), requires 2.2.0, which already contains the first series |

Historical series preserve evidence for their original bases. Experimental series have a bounded test record. A maintained series would list each supported release and its latest validation. Upstream status is independent of maintenance. Once a change lands, use the release containing it, retire the corresponding downstream entry and retain its old manifest. A rebase gets a new series ID and new measurements.

## Verify and apply

From this repository run the following commands. A full clone of upstream containing the bases suffices for verification. The verifier only uses an isolated index and temporary object store. It checks each intermediate tree even when the candidate branch is unavailable.

```sh
python3 tools/series.py /path/to/ruby
python3 -B tools/test_series.py /path/to/ruby
```

For a build, use a fresh clone and apply just one series. Run these commands from the research root with a free destination directory.

```sh
set -eu
series="$PWD/patches/ruby/inkling-02"
git clone https://github.com/G0ldd1/ruby-gfx906.git ruby-test
python3 tools/series.py ruby-test
git -C ruby-test switch --detach "$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["base"])' "$series/manifest.json")"
git -C ruby-test apply --index --whitespace=nowarn "$series"/*.patch
test "$(git -C ruby-test write-tree)" = "$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["patches"][-1]["tree"])' "$series/manifest.json")"
```

Use Ruby’s build instructions on that tree. For the cross-build control, follow [GFX-003](../../experiments/GFX-003/) instead and build the test-only change first. Record the upstream SHA, series order, final tree, build flags, toolchain, binary and model digests, numerical reference and test results for each integration build. Tree equality establishes source identity. It cannot establish numerical or performance equivalence.

## Regenerate

A developer clone also needs the source tips. Fetch the implementation commits from the fork if necessary. Run `python3 tools/series.py /path/to/developer-clone --generate /new/output` with an unused destination. Compare generated directories with the archived series. For new work, add a pinned recipe, copy the new generated directory in full, verify its trees, and link its evidence. Keep superseded variants reproducible. Ruby’s [MIT notice](LICENSE) applies to the patches.

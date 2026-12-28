# Ruby patches

These 19 patches reconstruct nine of my Ruby pull requests. Several rows start from different versions of Ruby, so [apply just the series you want](#verify-and-apply). If you're trying to find the code that shipped, follow the release links. G0ldd1 applied some of the changes by hand.

The table records where things stood on December 22. [Ruby 2.2.1](https://github.com/G0ldd1/ruby-gfx906/blob/v2.2.1/CHANGELOG.md) has since shipped the Inkling changes from #55 and the image prefix fix from #56.

## Pull requests

| PR | Series and manifest | Base | What changed | Upstream as of 2026-12-22 |
|---|---|---|---|---|
| [#12](https://github.com/G0ldd1/ruby-gfx906/pull/12) | [inkling-stream](inkling-stream/manifest.json) | `85a1ab2` | Keep Inkling closing markers out of streamed and complete replies | Landed separately · [v1.1.7](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v1.1.7) · [`a9cffee`](https://github.com/G0ldd1/ruby-gfx906/commit/a9cffeec99aeb11e9fc372b0b500adc8f5567d78) |
| [#16](https://github.com/G0ldd1/ruby-gfx906/pull/16) | [checkpoint-allocation](checkpoint-allocation/manifest.json) | `7298755` | Evict a checkpoint if a pinned host allocation runs out of memory | Landed separately · [v2.0](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.0) · [`f1bc9dc`](https://github.com/G0ldd1/ruby-gfx906/commit/f1bc9dcd6de59b6f35028195b076b73088132a97) |
| [#17](https://github.com/G0ldd1/ruby-gfx906/pull/17) | [editable-prefix](editable-prefix/manifest.json) | `c84ea02` | Save a checkpoint before the editable end of a prompt | Landed separately · [v2.0.1](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.0.1) · [`51b10a9`](https://github.com/G0ldd1/ruby-gfx906/commit/51b10a926639b38b035b92dd4fb96dc9e2d84836) |
| [#21](https://github.com/G0ldd1/ruby-gfx906/pull/21) | [inkling-vision](inkling-vision/manifest.json) | `7233abe` | Support still images and distinguish different images in Inkling checkpoints | Merged · [v2.0.1](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.0.1) · [`c84ea02`](https://github.com/G0ldd1/ruby-gfx906/commit/c84ea0251da930cb02c3b04d2063b6fb07a4ba25) |
| [#30](https://github.com/G0ldd1/ruby-gfx906/pull/30) | [inkling-slot-edits](inkling-slot-edits/manifest.json) | `cd3526b` | Honor edited prompts in each Inkling slot and retain the image boundary | Landed separately · [v2.1.1](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.1.1) · [`66af97f`](https://github.com/G0ldd1/ruby-gfx906/commit/66af97ff9d7b23690d8240373cd69c6b6af3fd97) |
| [#38](https://github.com/G0ldd1/ruby-gfx906/pull/38) | [upload-01](upload-01/manifest.json) | `aeb5fd9` | Stage Qwen4 uploads and bound Inkling transfers to avoid AMDGPU stalls | Landed separately · [v2.1.3](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.1.3) · [`aaa59ce`](https://github.com/G0ldd1/ruby-gfx906/commit/aaa59cee5bff2cca8a8c0dbd4cd05a4ead3ca773) |
| [#40](https://github.com/G0ldd1/ruby-gfx906/pull/40) | [inkling-01](inkling-01/manifest.json) | `a6a15b8` | Share Inkling decode work across writers and check 512 top-K cases | Merged · [v2.2.0](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.2.0) · [`5ce2ee5`](https://github.com/G0ldd1/ruby-gfx906/commit/5ce2ee585aa40e02ad54bdb6b63bc5690abfb04f) |
| [#55](https://github.com/G0ldd1/ruby-gfx906/pull/55) | [inkling-02](inkling-02/manifest.json) | `9761cca` | Reduce residual mixing work, overlap bias reads and compare logits across builds | Open · experimental |
| [#56](https://github.com/G0ldd1/ruby-gfx906/pull/56) | [prompt-grouping](prompt-grouping/manifest.json) | `9761cca` | Share text and vision token grouping across reasoning settings and tool replay | Open · experimental |

**Merged** means GitHub recorded a merge. **Landed separately** means the maintainer carried the change into Ruby under different commit IDs. The release links point to the first tag containing the listed upstream commit.

- The archive preserves the submitted source for #12, #16, #17 and #30. Upstream resolved some changes by hand. Use the release links when examining the shipped code.
- The base for #17 already contains #21. Both first shipped in [v2.0.1](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.0.1). Likewise, #55 starts on v2.2.0, which includes #40.
- For #38 the archive keeps the four upstream commits. Each intermediate Git tree matches its [submitted counterpart](https://github.com/G0ldd1/ruby-gfx906/pull/38/commits), including the final tree at [`6b43fe5`](https://github.com/AIndoria/ruby-gfx906/commit/6b43fe51398340f33fe0da9739eb2a20c1036843) and [`aaa59ce`](https://github.com/G0ldd1/ruby-gfx906/commit/aaa59cee5bff2cca8a8c0dbd4cd05a4ead3ca773).
- [Nequrim](https://github.com/G0ldd1/ruby-gfx906/issues/54) identified the multimodal prefix mismatch and proposed grouping text between images. #56 shares Ruby’s existing grouping policy, including the opt-out. The PR reports CPU token comparisons.

[Other contributions and experimental branches](../../CREDITS.md#work-outside-pull-requests) include the Qwen4 writer budget, which reached Ruby through issue discussion.

The manifests describe the original submissions. If you rebase a series, give it a new ID and measure it again so the old results still point to the code that produced them.

## Verify and apply

Run these from the research root with a full Ruby clone. The verifier checks every intermediate tree in a temporary Git index and object store. You only need the base commits, even if the original PR branch is gone.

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

Build that checkout with Ruby’s instructions. If you’re comparing logits across builds, [GFX-003](../../experiments/GFX-003/) explains how to apply the test first so both binaries run the same check. Alongside each result, keep the base SHA, patch order, final tree, build flags, toolchain, binary and model digests and numerical reference. Two builds of the same source can still give different timings or scores.

## Regenerate

The [recipe](series.json) pins linear commit ranges. The source of each change lives in Ruby or the [implementation fork](https://github.com/AIndoria/ruby-gfx906). Each generated manifest records the base, ordered commit IDs, subjects, SHA-256 digests and the full Git tree after each patch.

For a fresh upstream clone named `ruby-test`, fetch the submitted commits that are absent from upstream history. The commands below use the upstream pull request refs. Verification alone needs no PR refs.

```sh
set -eu
for pr in 12 16 17 30 55 56; do
    git -C ruby-test fetch --no-tags origin "refs/pull/$pr/head"
done
python3 tools/series.py ruby-test --generate regenerated
for series in regenerated/*; do
    diff -qr "$series" "patches/ruby/${series##*/}"
done
```

Use an unused output directory. If a PR has since changed, fetch the pinned tip from the implementation fork. Develop changes in the source repository, add a pinned recipe here, copy the generated directory in full and verify its trees. Ruby’s [MIT notice](LICENSE) applies to the patches.

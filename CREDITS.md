# Credits

I’m [Abe Indoria](https://github.com/AIndoria). I run these experiments on my MI50 and MI60 and decide which changes to keep in [my fork](https://github.com/AIndoria/ruby-indoria) and which to send upstream.

I used three AI assistants. Astra (OpenAI Codex) wrote much of the code, ran tests and profilers, analyzed the data and helped draft the reports. Lyra suggested experiments and reviewed the results. Ava helped me write the documentation.

## Ruby work

[G0ldd1](https://github.com/G0ldd1) created and maintains [Ruby](https://github.com/G0ldd1/ruby-gfx906). The model implementations, build system and many of the tests come from [Ruby and its contributors](https://github.com/G0ldd1/ruby-gfx906/blob/9761cca71b00846c329a67b536b8055e854975f4/CHANGELOG.md). The [Ruby patch archive](patches/ruby/) tracks each submission, including the changes G0ldd1 applied by hand.

[Nequrim](https://github.com/G0ldd1/ruby-gfx906/issues/54) figured out why adding an image could make Qwen4 forget a cached text prefix. Their suggestion was to group the text between images. [My patch](https://github.com/G0ldd1/ruby-gfx906/pull/56) also handles tool replay and respects the existing text settings.

## Work outside pull requests

| Work | Public record | Outcome |
|---|---|---|
| Qwen4 two-writer speculative verification | [Test implementation](https://github.com/AIndoria/ruby-gfx906/commit/4260d980bc8ce2312733a2c21bd9e07bebf14778) · [discussion](https://github.com/G0ldd1/ruby-gfx906/pull/17) | Independent implementation for comparison with Ruby’s own verifier |
| Sharing eight verification rows across three or four Qwen4 writers | [Proposed change](https://github.com/AIndoria/ruby-gfx906/commit/9384c2c60aed2dc4c8c5832a6f3751a28aa3f120) · [issue #24](https://github.com/G0ldd1/ruby-gfx906/issues/24#issuecomment-7743445892) | G0ldd1 integrated the work as [`16a801c`](https://github.com/G0ldd1/ruby-gfx906/commit/16a801c63baa409e640440bee7eb00d3d349c7d2) in [v2.1.3](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.1.3) |
| AMDGPU queue stalls | [Original MI50 evidence](https://github.com/AIndoria/ruby-gfx906/commit/b614e0f15fea6541f1d01cbbd55f4ba03d09829a) · [trace replay](experiments/GFX-001/) | Supporting evidence for #38 |
| Inkling optimization experiments | [Pass 1](https://github.com/AIndoria/ruby-gfx906/tree/a8c61690e41fa311702319715874b8add0de60d1) · [Pass 2](https://github.com/AIndoria/ruby-gfx906/tree/3b2941caf18eb7d24981391efa6dbbf822ab23c0) · [Pass 3](https://github.com/AIndoria/ruby-gfx906/tree/6bed83adb459288e4deae21fb03cd3d374307aae) · [Pass 4](https://github.com/AIndoria/ruby-gfx906/tree/8a7bf9be84dab43ef646da156e4dce1b6cb7441e) | Earlier cumulative builds. Use the separate [PR series](patches/ruby/) for the submitted versions of Passes 1 and 2. |
| Concurrent serving and recurrent prediction | [Conversation scheduling](experiments/GFX-002/) · [verification costs](experiments/GFX-005/) | Recorded experiments, including a speculative schedule that missed break-even |
| Independent Qwen4 measurements | [Measurements](https://github.com/G0ldd1/ruby-gfx906/pull/53#issuecomment-7935855881) · [replay](experiments/GFX-004/) | [aberthondeleo](https://github.com/aberthondeleo) developed the optimization stack in [#53](https://github.com/G0ldd1/ruby-gfx906/pull/53). I tested the whole set and the packing change on its own. |

I use [llama.cpp](https://github.com/ggml-org/llama.cpp) as a speed and numerical reference. The archive includes the [Ruby MIT notice](patches/ruby/LICENSE). The model weights, reference distributions and private conversations stay on my machines.

## Citing an experiment

For the whole project, use [CITATION.cff](CITATION.cff). For a particular result, include the GFX number, title and commit so someone can find the same measurements. Here’s the citation for my first test of the reversed page layout.

> Indoria, Abhishek "Abe" (2026). *Which way does a conversation grow?* gfx906 Research, GFX-006. Indoria Labs. [Revision 30d67c9](https://github.com/AIndoria/gfx906-research/tree/30d67c97146f0b76170b97cd62a608d02d27f54b/experiments/GFX-006).

If you repeat the experiment, please include your GPU, engine revision and test settings too.

<details>
<summary>Archiving a release</summary>

Run the [replay and patch checks](README.md#reproduce-a-result) from a clean checkout. Include the negative results and limitations. Check the author, affiliation, licenses and version in `CITATION.cff` and confirm [Zenodo](https://help.zenodo.org/docs/vcs/enable-repository/) is watching the right repository.

Create a signed release tag with `git tag -s "$tag" "$commit" -m "$tag"`. Run `git verify-tag "$tag"` and check which commit the tag points to before publishing the tag and release. Compare the archived files and metadata with the release, then add the version DOI, tag and full commit to the release notes.

For a single experiment, archive its GFX number, data, checksums, replay code, licenses and source revisions together. Use the version DOI when citing that snapshot. [GitHub citation guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content)

</details>

# Contributions and provenance

**Abhishek "Abe" Indoria · Indoria Labs** chose the deployment problems, provided and operated the systems, directed the experiments, evaluated model behavior and made the decisions about what to keep and share. Astra (OpenAI Codex) did much of the implementation, profiling, test execution, data analysis and technical drafting. Other assistants, including Lyra, offered hypotheses and reviewed selected source and recorded results. A second analysis of saved data shares the original measurement errors. We distinguish that review from rerunning an experiment on another machine.

## Ruby work

[G0ldd1](https://github.com/G0ldd1) created and maintains [Ruby](https://github.com/G0ldd1/ruby-gfx906). Its contributors provide the model implementations, build system and many of the tests we use. The [release history](https://github.com/G0ldd1/ruby-gfx906/blob/9761cca71b00846c329a67b536b8055e854975f4/CHANGELOG.md) records the upstream work. Git author records identify the submitting contributor. The AI assistance described above also applies to our patches.

[All nine pull requests and patch manifests](patches/ruby/) link the original submissions to the commits and releases that shipped them. The archive distinguishes merges from changes that G0ldd1 integrated manually.

[Nequrim](https://github.com/G0ldd1/ruby-gfx906/issues/54) diagnosed why adding an image could invalidate a Qwen4 text prefix and proposed grouping the text between images. Our [shared tokenization patch](https://github.com/G0ldd1/ruby-gfx906/pull/56) also covers tool replay and respects the existing text configuration.

## Work outside pull requests

| Work | Public record | Outcome |
|---|---|---|
| Qwen4 two-writer speculative verification | [Our experimental implementation](https://github.com/AIndoria/ruby-gfx906/commit/4260d980bc8ce2312733a2c21bd9e07bebf14778) · [discussion](https://github.com/G0ldd1/ruby-gfx906/pull/17) | Independent implementation for comparison with Ruby’s own verifier |
| Sharing eight verification rows across three or four Qwen4 writers | [Our proposal](https://github.com/AIndoria/ruby-gfx906/commit/9384c2c60aed2dc4c8c5832a6f3751a28aa3f120) · [issue #24](https://github.com/G0ldd1/ruby-gfx906/issues/24#issuecomment-7743445892) | G0ldd1 integrated the work as [`16a801c`](https://github.com/G0ldd1/ruby-gfx906/commit/16a801c63baa409e640440bee7eb00d3d349c7d2) in [v2.1.3](https://github.com/G0ldd1/ruby-gfx906/releases/tag/v2.1.3) |
| AMDGPU queue stalls | [Original MI50 evidence](https://github.com/AIndoria/ruby-gfx906/commit/b614e0f15fea6541f1d01cbbd55f4ba03d09829a) · [trace replay](experiments/GFX-001/) | Supporting evidence for #38 |
| Inkling optimization experiments | [Pass 1](https://github.com/AIndoria/ruby-gfx906/tree/a8c61690e41fa311702319715874b8add0de60d1) · [Pass 2](https://github.com/AIndoria/ruby-gfx906/tree/3b2941caf18eb7d24981391efa6dbbf822ab23c0) · [Pass 3](https://github.com/AIndoria/ruby-gfx906/tree/6bed83adb459288e4deae21fb03cd3d374307aae) · [Pass 4](https://github.com/AIndoria/ruby-gfx906/tree/8a7bf9be84dab43ef646da156e4dce1b6cb7441e) | Earlier cumulative builds. Use the separate [PR series](patches/ruby/) for the submitted versions of Passes 1 and 2. |
| Concurrent serving and recurrent prediction | [Conversation scheduling](experiments/GFX-002/) · [verification costs](experiments/GFX-005/) | Recorded experiments, including a speculative schedule that missed break-even |
| Independent Qwen4 measurements | [Our comment](https://github.com/G0ldd1/ruby-gfx906/pull/53#issuecomment-7935855881) · [replay](experiments/GFX-004/) | [aberthondeleo](https://github.com/aberthondeleo) developed the optimization stack in [#53](https://github.com/G0ldd1/ruby-gfx906/pull/53). We measured it and the packing change in isolation. |

We use [llama.cpp](https://github.com/ggml-org/llama.cpp) for comparison and numerical references. Model weights, reference distributions and personal conversations are excluded. The [Ruby MIT notice](patches/ruby/LICENSE) accompanies the derived patches. Original project and model terms continue to apply.

## Citing an experiment

Use the GFX identifier, title and revision you examined. Here is a citation for the original GFX-006 measurements.

> Indoria, Abhishek "Abe" (2026). *Which way does a conversation grow?* gfx906 Research, GFX-006. Indoria Labs. [Revision 30d67c9](https://github.com/AIndoria/gfx906-research/tree/30d67c97146f0b76170b97cd62a608d02d27f54b/experiments/GFX-006).

For a replication, identify the engine revision, hardware and protocol as well. The [citation file](CITATION.cff) describes the repository as a whole. The [license map](NOTICE.md) explains which terms cover the code, prose and measurements.

## Archiving a release

1. Verify the exact revision from a clean checkout. Replay the records and check the patch trees using the [reproduction instructions](README.md#reproduce-a-result). Include negative results and limitations.
2. Check the author, affiliation, license scope and release metadata in `CITATION.cff`. Confirm that Zenodo is connected to the intended public repository before publishing a GitHub release.
3. Sign the selected commit with `git tag -s "$tag" "$commit" -m "$tag"`. Check `git verify-tag "$tag"` and confirm the tag resolves to the reviewed commit. Publish the verified tag and its GitHub release.
4. Check the archived files and metadata on Zenodo. Record the version DOI, tag and full commit in the release notes. Cite the version DOI for a specific snapshot. For a separately archived experiment, include its GFX identifier, evidence, checksums, replay code, applicable licenses and source revisions.

See [Zenodo’s GitHub integration](https://help.zenodo.org/docs/vcs/enable-repository/) and [GitHub’s citation guidance](https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content).

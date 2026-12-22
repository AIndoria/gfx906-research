# Contributions and provenance

**Abe Indoria · Indoria Labs** chose the deployment problems, provided and operated the systems, directed the experiments, evaluated model behavior and made the decisions about what to keep and share. Astra (OpenAI Codex) did much of the implementation, profiling, test execution, data analysis and technical drafting. Other assistants, including Lyra, offered hypotheses and reviewed selected source and recorded results. A second analysis of saved data shares the original measurement errors. We distinguish that review from rerunning an experiment on another machine.

## Ruby work

[G0ldd1](https://github.com/G0ldd1) created and maintains [Ruby](https://github.com/G0ldd1/ruby-gfx906). Its contributors provide the model implementations, build system and many of the tests we use. The [release history](https://github.com/G0ldd1/ruby-gfx906/blob/9761cca71b00846c329a67b536b8055e854975f4/CHANGELOG.md) records the upstream work. Git author records identify the submitting contributor. The AI assistance described above also applies to our patches.

| Contribution | Upstream record |
|---|---|
| Checkpoint before an editable suffix | [#17](https://github.com/G0ldd1/ruby-gfx906/pull/17) |
| Inkling still images and image identity | [#21](https://github.com/G0ldd1/ruby-gfx906/pull/21) |
| Inkling multi-slot edit checkpoint | [#30](https://github.com/G0ldd1/ruby-gfx906/pull/30) |
| Qwen4 and Inkling host uploads | [#38](https://github.com/G0ldd1/ruby-gfx906/pull/38), landed under new commits |
| Sharing verification rows across Qwen4 writers | [Discussion in #24](https://github.com/G0ldd1/ruby-gfx906/issues/24#issuecomment-7743445892) and [upstream implementation](https://github.com/G0ldd1/ruby-gfx906/commit/16a801c63baa409e640440bee7eb00d3d349c7d2) |
| Inkling router, expert projections, depth mixing and top-K | [#40](https://github.com/G0ldd1/ruby-gfx906/pull/40), merged into Ruby 2.2.0 |

[aberthondeleo](https://github.com/aberthondeleo) developed the Qwen4 optimizations in [#53](https://github.com/G0ldd1/ruby-gfx906/pull/53). Our contribution there is independent measurement. The patch collection includes no copy of that series.

We use [llama.cpp](https://github.com/ggml-org/llama.cpp) for comparison and numerical references. Model weights, reference distributions and personal conversations are excluded. The [Ruby MIT notice](patches/ruby/LICENSE) accompanies the derived patches. Original project and model terms continue to apply.

# gfx906 Research

Independent inference engineering by [Abhishek "Abe" Indoria](https://github.com/AIndoria) ([ORCID](https://orcid.org/0009-0006-6523-4248)) at **Indoria Labs**.

How do you keep an answer streaming when someone else submits a long document to the same GPU? On an AMD Instinct MI60 we measured a 12.16-second gap. Letting the reader yield between layers and saving displaced conversations brought the worst gap on that workload down to 0.20 seconds. [Replay the measurements](experiments/GFX-002/) to see what each change cost.

We study memory traffic, numerical accuracy and scheduling on AMD Vega GPUs. Our main test platform is [Ruby](https://github.com/G0ldd1/ruby-gfx906), created and maintained by G0ldd1. We develop changes in [our implementation fork](https://github.com/AIndoria/ruby-gfx906) and contribute useful changes upstream. This repository keeps the experiments, including the ones that failed, and the patches behind our Ruby contributions.

**[Ruby patch archive](patches/ruby/)** · Nine pull requests and 19 reproducible patches covering inference stalls, checkpointing, vision, streaming and GPU kernels. [Credits and other contributions](CREDITS.md) include experiments and changes that reached upstream outside a pull request.

## Research index

| Record | System | Finding | Evidence and status |
|---|---|---|---|
| [GFX-001 · A one-second inference stall](experiments/GFX-001/) | MI50 and MI60 · Ruby 2.1.2 | A driver remap timed out while GPU queues were suspended. Changing host uploads removed the implicated registrations in the observed runs. | Trace replay · [upstreamed in 2.1.3](https://github.com/G0ldd1/ruby-gfx906/pull/38) |
| [GFX-002 · Seven conversations on four slots](experiments/GFX-002/) | MI60 · Inkling 2 Mini | Yielding shortened stalls. Saving displaced state avoided repeated reading. | Timing, capacity and energy replay · experimental, analysis only |
| [GFX-003 · Checking every score](experiments/GFX-003/) | MI60 · Ruby 2.2.0 | Two decode changes preserved 51,214,848 scores. Removing a rounding barrier broke the second step. | GPU procedure and [Inkling series](patches/ruby/inkling-02/) · [proposed in #55](https://github.com/G0ldd1/ruby-gfx906/pull/55) |
| [GFX-004 · How much did weight packing buy?](experiments/GFX-004/) | MI50 · Qwen4 Q4 | Packing alone captured most of the observed improvement on three capped prompts. Both builds missed the external accuracy gate. | Independent measurements on [aberthondeleo’s #53](https://github.com/G0ldd1/ruby-gfx906/pull/53#issuecomment-7935855881) |
| [GFX-005 · Predicting from an earlier traversal](experiments/GFX-005/) | MI60 · Inkling 2 Mini | 78.87% greedy agreement still left the proposed schedule below break-even. | Negative result · conditional cost model |
| [GFX-006 · Which way does a conversation grow?](experiments/GFX-006/) | MI50 · Qwen4 | Reverse pages avoided movement in a synthetic layout, with 6.65–7.48% longer KV scans. | Negative result · HIP microbenchmark |

## Reproduce a result

Run `python3 tools/replay.py` from the root with Python 3.11 or later. It verifies the data checksums and recomputes each result locally. No GPU, model download or network connection is required. A replay checks the recorded observations. Independent hardware replication also needs the model, runtime and test conditions described in each record.

To verify the implementation, run `python3 tools/series.py /path/to/ruby` against a full Ruby clone containing the historical bases. The verifier rebuilds each Git tree in a temporary index. [Patch instructions and lifecycle](patches/ruby/) · [Contributions and credits](CREDITS.md)

Abe directs this AI-assisted work, provides the hardware, chooses workloads and evaluates the results. AI coding assistants implement changes, operate tests under his direction and help analyze the evidence. Each investigation identifies what the measurements can establish.

## Licensing and citation

[Original research software](LICENSE) is GPL-3.0-only. [Ruby patches](patches/ruby/LICENSE) remain MIT. Original publications are CC BY 4.0 and our measurements are CC0 where applicable. See the [license map](NOTICE.md) for exceptions and contributor terms.

[Cite the software](CITATION.cff) or [cite an individual experiment](CREDITS.md#citing-an-experiment) using its GFX identifier and exact revision.

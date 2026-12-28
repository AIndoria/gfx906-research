# GFX-004 · Isolating Qwen4 weight packing on an MI50

I tried [aberthondeleo’s Qwen4 changes](https://github.com/G0ldd1/ruby-gfx906/pull/53) on my MI50, then turned off everything except weight packing. On three Q4 prompts the whole set got me 173.75 tokens a second, up from 164.93. Packing alone got me 173.44.

I wondered why the other changes bought so little when they’d given me a 3.42% speedup on their own. It turns out the packed weights have their own execution path. On those layers Ruby returns before two of the other optimizations even get a chance to run.

Both stock Ruby and the full build missed the accuracy target against llama.cpp. I’ve included the [checks](#two-different-correctness-questions) and the [two-writer runs](#what-happened-with-both-slots-writing) below.

## Setup

I used one MI50 at 170 W and the pinned [Qwen4-35B-A3B](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/400b9113d44de8dfb8541a690aebbeaf8f597d3b) UD-Q4_K_XL files. The runtime is [Ruby v2.2.0](https://github.com/G0ldd1/ruby-gfx906/commit/9761cca71b00846c329a67b536b8055e854975f4) or PR #53 at e75a2c686b8eedc513f5ada71b0dd3d73f03cf1d. The author’s one-card runs have different power, prompt, slot and draft settings. The comparison here uses two 98,304-token slots with one or two writers, device q8_0 KV, built-in MTP depth two, gap zero, full vocabulary, edited checkpoints on, tuning off.

Run `python3 replay.py` here for the offline checks. The timings, message digests and flags are included. I did not test Q5 inference.

## Reproduction

[Generate six bodies](q4-prompts.py) with `python3 q4-prompts.py MODEL_ALIAS`. Use the same alias throughout. Submit one line at a time to the chat completions endpoint. Use a fresh server for each row of [the launch table](residency.csv). First read the host embedding table sequentially and check page residency. The warm-up and two greedy 96-token audits precede three 512-token measurements. Prompt labels prevent accidental identical repeats. The longer cases cross the sparse-attention threshold. All completions hit their intentional caps. The digest of each whole message includes any reasoning returned. Only the two audits request token byte sequences and top-three log probabilities. [Timings and digests](qwen.csv) include startup plus the residency pass separately.

| Name | Changes |
|---|---|
| stock | Release binary |
| off | PR binary with all experimental features off |
| stack | Q6 fusion, R3 mode 3, R5 router, R6 mixer, R8 attention fusion, R9 verification |
| pack | R11 weight layout and associated readers alone |
| all | Stack plus pack |

The exact environment names are in the prompt script. Activation messages are evidence of which paths ran. Enabling a flag alone cannot prove that a particular request reached its kernel. R3 mode 3 tiles the down projection. R9 handles short multi-column gate/up verification. The R5 router offers an extra bit check, enabled on the full build’s generator control. R6 and R8 address mixer and attention dispatch overhead. R11 rearranges the integer codes on load so a lane can unpack the operands needed together. Loading and reading have to agree on that layout, including during prompt processing. See the [layout implementation](https://github.com/G0ldd1/ruby-gfx906/blob/e75a2c686b8eedc513f5ada71b0dd3d73f03cf1d/src/models/qwen4-35b-a3b/qwen4_r11.inc) and the [dispatch conditions](https://github.com/G0ldd1/ruby-gfx906/blob/e75a2c686b8eedc513f5ada71b0dd3d73f03cf1d/src/models/qwen4-35b-a3b/qwen4_host.inc#L630-L740).

## Two different correctness questions

The [release](stock-kld.out) and [full candidate](all-kld.out) both report mean KLD **0.016149** across 2,040 positions. Both fail the contributor limit of 0.01 against the external reference (SHA-256 1413db1194e2cab547fbc9b7e466d036d53dc445791e538d5ae562b9371a6c4c). Identical rounded summaries cannot prove identical distributions. Within each build, [stock](stock-check.out) and [full](all-check.out) pass the generator verification check. Cross-build greedy and top-three controls test equivalence on the requests here. Keep the reference failure open even if all those outputs match.

## Why this does not resolve the Q5 divergence

[The actual tensor directories](weight-layout.csv) have 40 trunk layers each. Q4 has 16 Q4/Q4/Q5 gate/up/down groups, eight Q4/Q4/Q6 and 16 Q5/Q5/Q6. Only Q5 has eight **all-Q6** groups, at layers 32 through 39. The alternate fused path sends those through specialized routed kernels instead of generic layer_moe. To track down the difference on Q5, I’d leave the repacker alone, toggle Q6 fusion and look for the first layer where the logits diverge from stock.

## What the first nine launches establish

Each launch contributes 1,536 timed decode tokens. The off control ran only once. The last column divides total tokens by summed server decode seconds. It excludes the prompt, warm-up, HTTP and logprob audits.

| Build | Earlier tok/s | Later tok/s | Pooled tok/s | Relative to release |
|---|---:|---:|---:|---:|
| Release | 164.87 | 164.99 | 164.93 | — |
| PR flags off | 165.54 | — | 165.54 | +0.37% |
| Stack without packing | 170.52 | 170.61 | 170.56 | +3.42% |
| Packing only | 173.53 | 173.36 | 173.44 | +5.16% |
| Full | 174.01 | 173.49 | 173.75 | +5.35% |

All 54 whole message hashes matched their corresponding release control. All 18 token-byte and top-three audit hashes matched. All requests reported zero restored prompt tokens. The longer prompt was 1,562 tokens. These are greedy capped samples, with the same three prompts repeated. They give no direct estimate for arbitrary agents or 98K prefill.

**The optimizations are not additive.** R11 packed 21,390,950,400 bytes. The packed branch calls its own MoE executor and returns before R3 and R9 on those layers. The activation logs confirm that R3 and R9 appear without R11 and disappear with it. R5, R6 and R8 still report activation on the full arm. The full stack leads the packer alone by only 0.31 tok/s in this comparison. That difference is too small to select a winner.

**A failed residency check matters.** A sequential pass over shard two left only 0.92–1.29 million of 2.81 million 4 KiB pages resident according to mincore. The first release launch had the largest fraction. None had full residency. These are partial-cache observations, even though their two orders agree closely. I did not flush system caches. Reading a file is different from keeping it in RAM.

## What happened with both slots writing?

[Second window, all 36 results](paired.csv). I restarted each test process, ran code1 solo and code2 with team3 concurrently, then immediately repeated that cycle. All three use the same prompt generator, 512-token cap and greedy settings. For team3, substitute that label into code2. Two client threads met at a barrier. The last three launches submitted the pair in reverse order. In every pair the two requests were simultaneously in flight for over 95% of the wall interval. The server reports MTP during shared decode.

The first cycle of each process is preserved in the table. The first fresh solo produced 256 major page faults. The first pair produced 88 more. Counters are deltas from the server process in /proc, so the two records for one pair share the same value. They cannot identify which file faulted. **All second cycles recorded zero major faults.** One or zero of the two prompts restored 51 tokens depending on the slot and request order. Reloading server state in separate processes did not reset the OS file cache.

| Second cycle, two orders | Solo decode tok/s | Solo end to end | Paired aggregate end to end |
|---|---:|---:|---:|
| Stock | 179.42 | 169.61 | 195.18 |
| Pack | 190.55 | 179.92 | 208.17 |
| Full | 189.32 | 178.87 | 209.43 |

End-to-end rate counts the 512 or 1,024 generated tokens divided by wall time from first submission to last completion, including prompt processing. Solo is one specific prompt, so the number differs from the three-prompt average. Every build and order gave the same message digest per prompt across all 36 replies. The pair gained 6.7% for packing and 7.3% for the full arm. Both orders favored those over stock. With two launches and different cache hits, I’d call it a toss-up between the two patched builds.

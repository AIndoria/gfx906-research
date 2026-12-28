# GFX-003 · A rounding error that matching replies can miss

When I moved a memory read earlier in Inkling’s decode loop, I gave the compiler a chance to change the arithmetic. I could have compared each chat on its own with the same chat in a batch of eight and missed the problem entirely. Both paths could make the same mistake.

So I saved the scores from the release build and checked the new binary against them. All 51,214,848 matched. Then I took out one rounding step to see if the test would catch it. It failed on the first score of the second step.

## Two Inkling decode changes and a regression test

[Pass 2](../../patches/ruby/inkling-02/) assigns a single wave of 64 lanes to each group of residual outputs and reads the relative attention bias sooner on q8 decode. The third commit extends the existing batch test. No inference flags or serving policies change. The two runtime commits are 7a882e1 and 1a34245, followed by the regression at 0f97b92.

An early bias load gives the compiler a chance to multiply and add in one instruction. That rounds once. The original GPU program rounded the product before adding the bias. I kept the separate rounding step in the new code.

| Check | 2.2.0 | Pass 2 |
|---|---:|---:|
| q8_0 KLD / same top token | [0.003365 / 98.529%](q8reference.out) | [0.003365 / 98.529%](q8optim.out) |
| f16 KLD / same top token | [0.003021 / 98.431%](f16reference.out) | [0.003021 / 98.431%](f16optim.out) |
| q8 solo and batch floating point values | [51,214,848 written](reference.out) | [51,214,848 matched](optim.out) |

Each KLD run scored 1,020 positions on the same frozen llama.cpp reference. Both formats pass the 0.01 mean limit and 95% same-top minimum. The disk comparison covers 8 slots × 16 generated steps × 200,058 vocabulary entries twice, first individually and then in a batch. The initial prefill logits are outside that count. Both binaries also pass 512 top-K checks. [Removing just the attention rounding barrier](negative.out) makes the test exit 1 at solo slot 0, step 2, logit 0. All three programs ran on the MI60 at 140 W. The built-in short speed samples are diagnostics. The independent comparison below uses both process orders.

Run `python3 replay.py` here to compare the saved numerical summaries and the four timed runs.

## GPU reproduction

[PR 40](https://github.com/G0ldd1/ruby-gfx906/pull/40) landed at 06:58:23 MST on December 21. Its merge commit, [5ce2ee5](https://github.com/G0ldd1/ruby-gfx906/commit/5ce2ee585aa40e02ad54bdb6b63bc5690abfb04f), has the original 0c79603 as its second parent. The tree at [Ruby 2.2.0](https://github.com/G0ldd1/ruby-gfx906/blob/9761cca71b00846c329a67b536b8055e854975f4/CHANGELOG.md) matches the PR tip for all four touched files. The release also changes other files, so I retested Pass 2.

Start in a clean checkout of Ruby v2.2.0. Set SERIES to the absolute path of the inkling-02 folder, MODEL to the GGUF and BASE to the reference file. Use identical compiler settings for both release builds. For the control, apply only the test-file hunk. The baseline and candidate checkouts use the same test code. Use a new path for the binary reference. The file contains native float bytes and the test shape, so comparisons must use the same model and GPU settings. See [Ruby’s build and reference instructions](https://github.com/G0ldd1/ruby-gfx906/blob/9761cca71b00846c329a67b536b8055e854975f4/CONTRIBUTING.md).

```sh
git apply --whitespace=nowarn "$SERIES"/03-*.patch
# Build g9-inkbatch-test and g9-kld, save them under stock/.
git apply "$SERIES"/01-*.patch "$SERIES"/02-*.patch
# Rebuild, then save the results under pass2/.
export G9_TUNE="" G9_INK_KV=q8_0
stock/g9-inkbatch-test "$MODEL" --slots 8 --ctx 4096 -n 16 --write-logits ref.bin
pass2/g9-inkbatch-test "$MODEL" --slots 8 --ctx 4096 -n 16 --check-logits ref.bin
for dir in stock pass2; do
  "$dir/g9-kld" "$MODEL" "$BASE"
  env -u G9_INK_KV "$dir/g9-kld" "$MODEL" "$BASE"
done
```

Model SHA-256 `e64276656f072e9b2197a61723667cbdb71da66a716ffd966e572c21088f3cd3`. Reference SHA-256 `3f6e08f45e2636387ed1d053f1db734d6e72d61f650088b82cfd80f37f0b0bd1`. The offline evidence includes summaries and the first failing value. The weights, the 205 MB working file and the llama.cpp reference are excluded.

## Repeating in both orders

The second MI60 window used fresh processes in release → Pass 2 → Pass 2 → release order. Each process used its own prefill and four warm-up iterations per width. The built-in speed test times 128 greedy steps with top-1 selection. Each process did the 16-step numerical comparison before timing. The first wrote a reference and the next three checked every value. All passed. These are synthetic decode measurements. They omit user prompts, HTTP, tool parsing and reasoning length.

| Writers | [Release A](speed0.out) | [Pass 2 A](speed1.out) | [Pass 2 B](speed2.out) | [Release B](speed3.out) | Mean rate change |
|---|---:|---:|---:|---:|---:|
| 1 | 100.0 | 101.9 | 101.7 | 99.6 | +2.00% |
| 2 | 144.7 | 146.8 | 146.4 | 144.3 | +1.45% |
| 4 | 187.8 | 189.1 | 188.5 | 187.3 | +0.67% |
| 8 | 199.2 | 200.9 | 200.5 | 198.6 | +0.90% |

[Aggregate tokens per second](speed.csv). The percentages compare the arithmetic means of the two reported rates per build. The raw timer is rounded to milliseconds and the printed rates to tenths. Two launches per build establish the direction on this run. They give little precision about the size of a sub-percent gain in typical use.

## Same-day contributor checks

[PR #55](https://github.com/G0ldd1/ruby-gfx906/pull/55) proposes this series against main. The [second panel](daily.csv) measures Ruby’s default f16 KV path on the same file and card. `stock` denotes 2.2.0 and `first` denotes the candidate, `0f97b92`. Each engine had a 120-second cooldown, a warm-up and two timed runs. Ruby row zero records the warm-up. For llama.cpp the harness performs that warm-up internally.

| tok/s | Ruby 2.2.0 | Candidate | llama.cpp f7c9e79 |
|---|---:|---:|---:|
| Generate 128 tokens | 101.0 / 100.9 | 103.4 / 103.2 | 49.43 / 49.24 |
| Read 512 tokens | 429.2 / 425.3 | 430.2 / 431.3 | 558.87 / 567.69 |
| Read 8,192 tokens | 871.2 / 869.8 | 871.7 / 869.2 | 451.19 / 448.96 |

I ran llama.cpp, then Ruby release, then candidate. `llama-bench -ngl 99 -fa 1 -p 512,8192 -n 128 -r 2` and `g9-gen` time different workloads. The valid before/after comparison is between the Ruby columns. Ruby used greedy generation from “The history of the Roman Empire” and capped a longer prompt to the listed sizes for prefill. The clocks and power columns are medians across samples with GPU busy ≥90% during each command, including load and warm-up activity within that command. The 140 W cap is a setting. Instantaneous readings can cross it.

[Separate controls](checks.json) record the 1,152-position prefill check, 96-token greedy output digest from fresh processes and prefill KLD summary. Both builds matched. The original model and reference files stay with their respective owners.

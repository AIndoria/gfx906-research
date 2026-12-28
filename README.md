# gfx906 Research

I got Inkling 2 Mini from 47 to 75 tokens a second across seven conversations on one MI60. The chat that was already streaming still went quiet for **12 seconds**. It was partway through its reasoning and hadn’t even started on the answer yet.

I had [four slots for seven conversations](experiments/GFX-002/). When Ruby needed a slot, I had it save the chat it was kicking out so it wouldn’t have to read the whole thing again later. That brought the run down from 108 seconds to 68. Somehow I’d shaved 40 seconds off the run and about 30 milliseconds off the longest pause.

It made a lot more sense when I [looked at each round separately](experiments/GFX-002/README.md#where-the-time-went). The second time I sent those prompts, the longest pause was down to 185 ms. The first time around, of course, there was nothing to restore.

So I tried letting Ruby interrupt a long prompt between layers to give the other chat a turn. That alone cut the worst pause to 228 ms, though the slowest new request took ten seconds longer in the first round. I put the saved histories back in and let Ruby vary how long it spent on replies depending on who was waiting. That got me **73 tokens a second**, and the longest pause was **200 ms**.

I run these experiments on AMD Instinct MI50 and MI60 cards using [G0ldd1’s Ruby](https://github.com/G0ldd1/ruby-gfx906). I try changes in [ruby-indoria](https://github.com/AIndoria/ruby-indoria). This is where I keep the measurements, the [patches I sent upstream](patches/ruby/) and the ideas that didn’t pan out.

## Research index

| Experiment | What happened |
|---|---|
| [GFX-001 · Where did that second go?](experiments/GFX-001/) | Ruby spent a second waiting for a GPU that was sitting idle. The driver had stopped its queues while it tried to remap memory. [What changed in Ruby 2.1.3](https://github.com/G0ldd1/ruby-gfx906/pull/38) |
| [GFX-002 · Seven conversations on four slots](experiments/GFX-002/) | Why the faster server still went quiet for 12 seconds, and what happened when I let Ruby interrupt a prompt. The replay covers 280 requests. |
| [GFX-003 · A rounding error that matching replies can miss](experiments/GFX-003/) | Two Inkling changes matched all 51,214,848 reference scores. Drop one rounding step and the first mismatch shows up on step two. [Patch series](patches/ruby/inkling-02/) |
| [GFX-004 · How much did weight packing buy?](experiments/GFX-004/) | On three Qwen4 Q4 prompts, packing alone gained 5.16% on the MI50. [aberthondeleo's full set of changes](https://github.com/G0ldd1/ruby-gfx906/pull/53#issuecomment-7935855881) gained 5.35%. Both stock Ruby and the full build exceeded the KL divergence limit. |
| [GFX-005 · Can Inkling guess the next token early?](experiments/GFX-005/) | The guess matched the greedy answer 78.87% of the time. Making and checking the guess still cost more time than the proposed schedule could save. |
| [GFX-006 · Which way does a conversation grow?](experiments/GFX-006/) | I tried growing the second chat backwards to avoid copying it when the first one needed more room. Both KV scans in my MI50 test got slower (6.65% and 7.48%), so I kept the movable boundary. |

## Reproduce a result

With Python 3.11 or newer, run this from the repository root. The replay runs offline on a CPU.

```sh
python3 tools/replay.py
```

That checks the files and reruns the calculations on the saved measurements. For the numbers above, open [GFX-002’s summary](experiments/GFX-002/expected.json) and compare `control`, `d2` (save histories), `d1` (yield between layers), `combined` (both) and `auto` (both with adaptive scheduling). I ran each configuration once. I counted reasoning tokens in the throughput and reasoning updates in the stream.

To check the [19 patches from nine pull requests](patches/ruby/), run `python3 tools/series.py /path/to/ruby` with a full Ruby clone. It rebuilds each intermediate Git tree in a temporary index. The individual write-ups cover the hardware, model and settings for each run.

[Credits](CREDITS.md) · [How I used AI](artificial.md) · [Cite a result](CREDITS.md#citing-an-experiment) · [Licenses for code, patches, articles and data](NOTICE.md)

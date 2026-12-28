# Replaying seven conversations on four slots

I started one chat streaming and then sent Ruby six more requests in two batches. That way I could fit everyone into four slots, provided Ruby was willing to forget some of the earlier conversations. Then I sent the same prompts again and finally edited them.

## Where the time went

Saving the chats Ruby kicked out cut almost 40 seconds off the run. When I broke it down by round, I could see why I still had a 12-second pause.

| Round | Original time | With saved chats | Original worst gap | Worst gap with saved chats |
|---|---:|---:|---:|---:|
| First visit | 35.51 s | 36.06 s | 12,024 ms | 12,134 ms |
| Same prompts | 35.48 s | 14.54 s | 12,107 ms | 185 ms |
| Edited prompts | 37.34 s | 17.87 s | 12,160 ms | 827 ms |

On the first visit there’s nothing to load. Ruby still has to read all six incoming prompts while the first chat is trying to get a word in. In that round the stream went quiet about half a second in, well before the first visible answer.

I calculated each round from the first send to the last completion in [requests.csv](requests.csv). For the longest gap I took the largest difference between consecutive updates in [stream.csv](stream.csv), including reasoning updates. The two runs are `control` and `d2`.

## What helped

| Short run | Total tokens/s | Longest gap |
|---|---:|---:|
| Original (`control`) | 47.20 | 12,160 ms |
| Save displaced chats (`d2`) | 74.67 | 12,134 ms |
| Interrupt long prompts (`d1`) | 44.59 | 228 ms |
| Both (`combined`) | 73.89 | 465 ms |
| Both with adaptive scheduling (`auto`) | 73.06 | 200 ms |

Letting Ruby interrupt a prompt between layers helped the chat that was already streaming. The catch was that the slowest of the six new requests took 28.52 seconds on the first visit, up from 18.46. For `auto`, I let Ruby decide how long to spend on replies based on the number of queued prompts and how long each writer had been waiting.

Run `python3 replay.py` here with Python 3.10 or newer. It uses 280 saved requests to check the responses, stream gaps, energy, elapsed time, reuse and storage limits against each group’s baseline. You don’t need the model.

## Conditions

I ran Inkling 2 Mini UD-Q4_K_XL on one AMD Instinct MI60 at 140 W with four 98,304-token slots. I used q8_0 device KV, edit checkpoints and the CPU BF16 image projector. I turned off tuning and speculation and built in Release mode with `RUBY_PORTABLE` for gfx906.

I started from [Pass 4](https://github.com/AIndoria/ruby-gfx906/commit/8a7bf9be84dab43ef646da156e4dce1b6cb7441e). I’ve included the revision IDs for the experimental builds below. The replay uses the recorded data, so it doesn’t need those builds or the private inputs.

| Arm | Revision | Policy |
|---|---|---|
| control | 8a7bf9b | Starting server |
| d1 | 5881077 | Pause readers between layers |
| d2 | 645c5ff | Save displaced conversations with a 4,096 MiB budget |
| combined | 9a6a5dc | Both changes and memory-fit accounting |
| fixed, long | f2c6969 | Give writers a turn between exchanges |
| auto | f2c6969 | Vary writer time with reader backlog and writer age |
| sliced, long_yield | 5bf6d32 | Poll between reservations and between saving and loading |
| pool, long_pool | 8981fcf | Reserve 4,096 MiB at startup |
| long_plus | 8981fcf | Reserve 4,160 MiB at startup |

I set the fixed scheduler to a 250 ms target and 60% for writers. Ruby uses those settings to decide how long to keep writing before going back to reading. I ran each configuration once. The eight short runs shared one set of inputs and the four long runs shared another. I only tested each change in isolation on the short set.

## Service data

Client 6 streamed a question at temperature 0.6, top-K 64, top-p 0.95 and seed 42. Following 32 nonempty updates, clients 0–2 arrived at 155 ms intervals. After they finished, clients 3–5 arrived the same way. Two requests carried simulated read-only tool results. The six new requests used greedy decoding. In the long runs I repeated the edits for a fourth round. At most four requests ran at once. Ruby processed every prompt. No live Abes took part.

- `requests.csv` contains arm, zero-based round and client, input, reused and output token counts, completion duration, time to visible answer when streaming, a comparison digest and relative send time. All times are in seconds. Streaming comparisons cover visible reply, reasoning digest, count and finish. The other six compare choices including reported log probabilities. Digests preserve equality without revealing responses.
- `stream.csv` lists update times relative to the individual chat send. Gaps include reasoning updates. The metric excludes time before the first update. Visible latency is measured separately. The p95 is the nearest rank in each small sample.
- `power.csv` holds GPU board watts and seconds on the same clock as sends. Integrate the average of consecutive readings over the portion of each interval within first send to last completion. These samples, about 160 ms apart, estimate board energy only. Divide generated tokens including reasoning by elapsed wall time for workload throughput.
- The long 4,096 MiB run recorded 19 archive loads for its 21 returns. Reuse includes two resident hits. The operational traces supplying the archive-versus-resident distinction stay private. Load counts cannot be inferred from reuse alone.

## After the four long rounds

The extended sequence includes another document, images and cancellation. `returns.csv` records the final request on the same binary with two different reserved budgets. It is separate from the 28 requests per long arm. The final choice digest includes log probabilities. Image, cancellation and allocation-failure checks are contextual observations outside the timing replay.

`capacity.csv` contains nine results from the actual archive code with device copies disabled. I replayed the recorded insertion order. `replay.py` independently models just this sequence in Python. Each row history uses 17,408 bytes per position. Each of two snapshots uses 182,091,776 bytes. Round each object up separately to 32 MiB. Round the budget down. Evict the oldest unprotected entry until the new one fits. The returning document differs at position 32,764, so its earlier snapshot at 32,640 is the usable one. Protect the incoming match when saving the final outgoing chat.

The script checks all nine measurements, searches each integer MiB for the breakpoint in this range and compares the two hardware observations. The exact boundary depends on the histories, insertion order and policy. The 4,159 MiB and other intermediate points are storage tests only.

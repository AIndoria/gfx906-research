# Replaying seven conversations on four slots

Run `python3 replay.py` in this directory with Python 3.10+. It recalculates response comparisons, stream gaps, energy, elapsed time, reuse and the storage boundary. The data cover 280 request records. The script compares each group with its corresponding baseline, including the baseline rows themselves. It does not run a model.

## Conditions

One AMD Instinct MI60 at 140 W, Inkling 2 Mini UD-Q4_K_XL, four 98,304-token slots, q8_0 device KV, edit checkpoints, CPU BF16 image projector, tuning off, speculation off. Build settings included Release, RUBY_PORTABLE and gfx906. The [Pass 4 baseline](https://github.com/AIndoria/ruby-gfx906/commit/8a7bf9be84dab43ef646da156e4dce1b6cb7441e) and experimental identifiers below distinguish code versions. The experimental source and private fixtures are not distributed here.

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

The fixed scheduler used a 250 ms target and a 60% writer setting. This governs the writer burst relative to reader work. It guarantees neither a deadline nor a particular fraction of GPU time. Each arm ran once. Groups of eight short arms and four long arms used separate input sets. Only the short set has standalone component controls.

## Service data

Client 6 streamed a question at temperature 0.6, top-K 64, top-p 0.95 and seed 42. Following 32 nonempty updates, clients 0–2 arrived at 155 ms intervals. After they finished, clients 3–5 arrived the same way. Two requests carried simulated read-only tool results. Readers were greedy. Repeat all seven after the cold round, then edit requests. Long runs add one more round repeating the edits. At most four requests ran simultaneously. Real prompt processing was used throughout. No live Abes took part.

- `requests.csv` contains arm, zero-based round and client, input, reused and output token counts, completion duration, time to visible answer when streaming, a comparison digest and relative send time. All times are in seconds. Streaming comparisons cover visible reply, reasoning digest, count and finish. The other six compare choices including reported log probabilities. Digests preserve equality without revealing responses.
- `stream.csv` lists update times relative to the individual chat send. Gaps include reasoning updates. The metric excludes time before the first update. Visible latency is measured separately. The p95 is the nearest rank in each small sample.
- `power.csv` holds GPU board watts and seconds on the same clock as sends. Integrate the average of consecutive readings over the portion of each interval within first send to last completion. These samples, about 160 ms apart, estimate board energy only. Divide generated tokens including reasoning by elapsed wall time for workload throughput.
- The long 4,096 MiB run recorded 19 archive loads for its 21 returns. Reuse includes two resident hits. The operational traces supplying the archive-versus-resident distinction stay private. Load counts cannot be inferred from reuse alone.

## After the four long rounds

The extended sequence includes another document, images and cancellation. `returns.csv` records the final request on the same binary with two different reserved budgets. It is separate from the 28 requests per long arm. The final choice digest includes log probabilities. Image, cancellation and allocation-failure checks are contextual observations outside the timing replay.

`capacity.csv` contains nine results from the actual archive code with device copies disabled. We replayed the recorded insertion order. `replay.py` independently models just this sequence in Python. Each row history uses 17,408 bytes per position. Each of two snapshots uses 182,091,776 bytes. Round each object up separately to 32 MiB. Round the budget down. Evict the oldest unprotected entry until the new one fits. The returning document differs at position 32,764, so its earlier snapshot at 32,640 is the usable one. Protect the incoming match when saving the final outgoing chat.

The script checks all nine measurements, searches each integer MiB for the breakpoint in this range and compares the two hardware observations. The exact boundary depends on the histories, insertion order and policy. The 4,159 MiB and other intermediate points are storage tests only.

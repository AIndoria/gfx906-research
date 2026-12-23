# GFX-006 · Which way does a conversation grow?

Can a two-slot Qwen4 server avoid relocating an active history by letting the second conversation grow from the high end of the allocation? On an MI50, reversing page order worked in a standalone GPU probe. It made the two KV scans 6.65% and 7.48% slower. We kept the movable boundary in the server. The probe leaves the separate capacity question of shared prefixes open.

## The tradeoff

Two forward-addressed histories can share an allocation. When the low one outgrows its reservation, the server can copy the occupied part of the high one to make room. Moving a boundary has an occasional cost. Translating every row can impose a continuing cost.

In the alternative layout the second conversation acquires page 255 first, then 254. Rows still advance within each 1,024-row page. Logical positions 1,023 and 1,024 land at physical positions 262,143 and 260,096. A kernel assuming those two positions are adjacent will cross the end of the allocation. The third layout aliases complete low pages from a common prefix, then uses descending private pages.

## Measurements

Mean microseconds per scan over two passes on one MI50 32 GB at a 170 W cap. The linear control ran first in pass one and last in pass two. Each cell averages two HIP event timings of 48 scans after one warm-up. The strided case visits row `(i * 127) % length`.

| Payload | Step | Linear | Descending | Shared then descending |
|---|---:|---:|---:|---:|
| K or V | 1 | 91.990 | 98.103 | 96.606 |
| K or V | 127 | 103.395 | 111.133 | 108.011 |
| Raw index | 1 | 72.376 | 72.440 | 72.468 |
| Raw index | 127 | 74.026 | 83.405 | 83.420 |
| Pooled index | 1 | 19.733 | 19.890 | 19.875 |
| Pooled index | 127 | 20.507 | 22.533 | 22.605 |

The probe initializes 81,937 rows with a 32,779-row prefix. Each KV row is 544 bytes. Index rows are 256 bytes. The pooled case uses 20,484 rows and an 8,194-row prefix, counting completed groups of four. It checks every word and the final scan sums against an independently generated pattern. All 36 cases passed. The differences on the two sequential index cases are small relative to the limited repetitions.

## Reproduce

Run `python3 replay.py` to recalculate the table from [the recordings](scans.txt). To repeat on one visible gfx906 device with ROCm 7.14, build the [original source](https://github.com/AIndoria/ruby-indoria/blob/b32dfc9e567382d826496d0201ae281bdd65bc2c/experiments/qwen-pages/rows.hip) at the pinned revision. Run from this directory.

```sh
record=$PWD
trial=$(mktemp -d)
cd "$trial"
git clone https://github.com/AIndoria/ruby-indoria.git
git -C ruby-indoria show b32dfc9e567382d826496d0201ae281bdd65bc2c:experiments/qwen-pages/rows.hip >rows.hip
echo "$(cat "$record/source.sha256")  rows.hip" | sha256sum -c -
hipcc -std=c++17 --offload-arch=gfx906 -O3 rows.hip -o rows
./rows >local.txt
python3 "$record/replay.py" local.txt
cd "$record"
```

These are synthetic memory scans. They cannot establish end-to-end decode throughput, a break-even relocation frequency, or correct Qwen attention, sparse indexing and speculative decoding on shared histories. A capacity experiment should compare two independent continuations of one long prompt, retaining each branch’s private tail and recurrent state.

Abe Indoria, Indoria Labs. AI-assisted implementation and analysis using the row dimensions of [G0ldd1’s Ruby](https://github.com/G0ldd1/ruby-gfx906/tree/v2.2.1).

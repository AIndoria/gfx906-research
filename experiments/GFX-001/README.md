# Replaying the missing second

One step of Qwen4 took 1,029 ms. I checked the MI50 and found it idle in 22 of the 23 samples I’d taken while its queues were stopped. Almost the entire second went into a single attempt by the driver to remap memory. The retry on the same range took 43 microseconds.

I wanted to see what would happen if Ruby stopped registering those big chunks of memory in the first place. On the MI60 I tried changing the Inkling uploads in two stages. The [traces](expected.json) show nine timeouts with stock Ruby, two after the first change and none after the second.

Run `python3 replay.py` here with Python 3.10 or newer to check the timings against `expected.json`. You don’t need a GPU or model weights.

## One Qwen4 incident

Ruby [2.1.2](https://github.com/G0ldd1/ruby-gfx906/commit/f286a32366b9d36cbed911ed8700158913c0282a) ran on an MI50 at 170 W. Qwen4 35B-A3B UD-Q4_K_XL, four slots of 16,384 tokens, MTP configured at depth two. The captured step was plain four-way decode. The separate two-slot test in [#38](https://github.com/G0ldd1/ruby-gfx906/pull/38) had a different context size.

In `queue.json`, times in nanoseconds use the first driver queue-stop entry as zero. The end is the resume probe. Negative times happened before suspension. HIP synchronization covers a wider interval. The application logged only a rounded duration for the outer step. Its start and end times are unknown. Busy samples are pairs of relative time and GPU busy percentage. These are point samples.

The driver returned -16 (busy) on a range, then succeeded on the same range. Attempt durations are reported in microseconds. Intermediate work on other ranges is omitted. The measured queue interval includes it. The 43 µs is the successful call itself, not all time from timeout to resume.

I checked the process and address match against the original registration locally. The export retains equality as a recorded observation and lengths as separate fields. You can verify the size, time from successful unlock, nesting and idle count here. You cannot independently rejoin the removed addresses, infer how many pages moved, or tell whether a mapping persisted or was reused. The host header defined a [1,000 ms base timeout](https://github.com/torvalds/linux/blob/v6.8/include/linux/hmm.h#L108-L114). See the [driver retry calculation](https://github.com/torvalds/linux/blob/v6.8/drivers/gpu/drm/amd/amdgpu/amdgpu_hmm.c#L193-L209).

## Inkling intervention

Three fresh processes on the MI60 at 140 W used Inkling 2 Mini UD-Q4_K_XL, q8_0 device KV, four 98,304-token slots, edit checkpoints, no speculation, tuning off and the CPU BF16 projector. Stock was v2.1.2. The intermediate build split the embedding upload. The last also split large prefill rows. The corresponding [review build](https://github.com/AIndoria/ruby-gfx906/commit/6b43fe51398340f33fe0da9739eb2a20c1036843) includes the regression harness. See [the PR](https://github.com/G0ldd1/ruby-gfx906/pull/38) for build-equivalence and hardware test details.

- `replies.csv` holds five batches of four replies per build, capped at 192 tokens each. Time zero is the earliest send in each batch. The space-separated update timestamps include reasoning. The plot subtracts each build’s earliest update per batch for display. Rank indicates client order. Request and reply digests, token counts and reuse check equality. The two batches with reuse in all four lanes supply the throughput comparison. Sum their tokens, then divide by the sum of the two first-send to last-completion durations.
- `registrations.csv` holds successful automatic host registrations from startup, classified by the traced upload path. `timeouts.csv` holds post-ready remaps that returned busy after about one second. Each range fell within a previously registered region of one upload class in that process. I kept the class and size and removed pointers. A single 9 MiB prompt upload may cover 2,305 pages when it starts inside a page.
- `host.csv` records system-wide page migrations across observation. They changed from 650,928 to 294,923 to 38,029. This confounds comparisons of stall frequency. No forced memory compaction was used.
- Driver observations cover the whole traced process, including other checks. They are not one-to-one with client gaps. Each process handled seven additional checks beyond the twenty streamed requests. Missing registrations give stronger mechanistic evidence than one quiet run.

I kept the raw logs and prompts private. The replay checks the timings and fingerprints in the files here. For an independent hardware study, align per-process HIP waits, HSA registrations and unlocks, queue stops, resumes and remap outcomes on a common monotonic clock. Record migration counts for every arm. Retain quiet trials. Never sum overlapping driver counters across devices.

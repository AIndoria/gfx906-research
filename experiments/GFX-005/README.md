# GFX-005 · Can an earlier loop predict the next token cheaply enough?

Inkling 2 Mini visits the same twelve layers three times. I tried taking a prediction after the second pass, when 30 of the 48 layer visits were done. Skipping straight to the output gave 19.42% agreement with the greedy target. Running all six final layers first raised that to **78.87%**. That still left too little time to win back the cost of guessing.

## What I measured

On a 140 W Instinct MI60 with UD-Q4_K_XL and q8_0 KV, I compared the prediction with the normal target on the same history. Only the target advanced the conversation. The [readout sweep](sweep.csv) uses indices 0–6 for the first zero through six final layers. Indices 7–9 take just the last one, two or three. Taking the first three gave 32.89% greedy agreement. Taking the last three gave 46.80%.

Six greedy tasks contributed 224 positions each. Ten sampled tasks contributed 256 each, using the same random draw on both distributions at temperature 0.6, top-K 64 and top-p 0.95. With all six layers, 73.71% of sampled choices coincided. The adjacent-match column excludes request boundaries. A deployed speculative decoder would have to measure its own acceptance rate and preserve the target distribution.

The [draft costs](breakeven.csv) include the extra vocabulary projection and restoring trial convolution state, excluding host selection. I tested exits separately in both orders over warmed 96-step blocks against a bracketed 9.114 ms control. The two rightmost columns model one guess and a bonus token. A separate [phase profile](timing.csv) used three blocks of 192 steps at each width. Its two-lane case processes independent contexts.

## Where the time went

Suppose the GPU starts the next token while the current one finishes. Pair the next token’s first traversal with the current token’s third. A miss wastes the next token’s opening layers and first traversal, about 2.960 ms. Even if rollback were free and the shorter traversal vanished entirely, that pairing could save at most 1.971 ms given the measured costs.

At 73.71% agreement the required saving is 1.811 ms for the guess plus 0.2629 × 2.960 ms for wasted work, or 2.589 ms. Even this optimistic schedule misses by **0.618 ms**. The two-lane proxy is less promising. It assumes the two different visits could run at the average cost of the corresponding same-visit batches.

Run `python3 replay.py` here to recompute the [twenty margins](screen.csv) from the summaries. The experiment rules out this schedule under these cost assumptions. A cheaper predictor or a way of overlapping additional visits could change the answer. No mixed-visit kernel or learned predictor was tested. This export omits individual trajectories.

"""Recompute the duration and controls from sanitized timestamps. Python 3.10+."""
import csv
import json
import statistics
from collections import Counter
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ('stock', 'table', 'both')


def rows(name):
    with (HERE / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def require(test, message):
    if not test:
        raise ValueError(message)


def queue():
    q = json.loads((HERE / 'queue.json').read_text())
    lo, hi = q['wait_ns']
    a, b = q['stop_ns']
    fail, retry = q['attempts']
    end = fail['return_ns']
    begin = end - fail['elapsed_us'] * 1000
    require(lo <= a <= begin < end <= retry['return_ns'] - retry['elapsed_us']*1000 < b <= hi,
            'Nested timings out of order')
    require((fail['status'], retry['status']) == (-16, 0), 'Unexpected remap statuses')
    require(q['same_process_and_base'] and q['register_bytes'] == q['range_pages']*q['page_bytes'],
            'Range size or recorded identity differs')
    require(all(a <= ns <= b for ns, _ in q['busy_samples']), 'Sample outside queue stop')
    return dict(bytes=q['register_bytes'], wait_ms=round((hi-lo)/1e6, 3),
                stop_ms=round((b-a)/1e6, 3), remap_ms=fail['elapsed_us']/1000,
                retry_us=retry['elapsed_us'], unlock_to_stop_s=round((a-q['successful_unlock_ns'])/1e9, 6),
                idle_samples=sum(pct == 0 for _, pct in q['busy_samples']),
                samples=len(q['busy_samples']))


def compare():
    replies = rows('replies')
    regs, timeouts = rows('registrations'), rows('timeouts')
    results = {}
    baseline = None
    require(len(replies) == 60, 'Expected three sets of twenty requests')
    for arm in ARMS:
        matched = []
        gaps = []
        cached_ns = cached_tokens = 0
        batch_gaps = []
        for batch in range(1, 6):
            wave = [r for r in replies if r['build'] == arm and int(r['batch']) == batch]
            require(sorted(r['lane'] for r in wave) == list('1234'), 'Incomplete batch')
            longest = []
            for r in wave:
                ticks = list(map(int, r['updates_ns'].split()))
                steps = [b-a for a,b in pairwise(ticks)]
                require(steps and min(steps) >= 0 and int(r['sent_ns']) <= ticks[0]
                        <= ticks[-1] <= int(r['end_ns']), 'Out-of-order update')
                longest.append(round(max(steps)/1e6, 3))
                gaps.extend(steps)
                matched.append((batch, r['request_hash'], r['reply_hash'], r['tokens'], r['reuse']))
            batch_gaps.append(longest)
            if all(int(r['reuse']) > 0 for r in wave):
                cached_ns += max(int(r['end_ns']) for r in wave) - min(int(r['sent_ns']) for r in wave)
                cached_tokens += sum(int(r['tokens']) for r in wave)
        if baseline is None:
            baseline = sorted(matched)
        require(sorted(matched) == baseline, 'Input, output, count or reuse difference')
        labels = ('table','prompt')
        def breakdown(data):
            counts = Counter(r['upload'] for r in data if r['build'] == arm)
            return {k: counts[k] for k in labels}
        results[arm] = dict(registrations=breakdown(regs), timeouts=breakdown(timeouts),
                            max_ms=round(max(gaps)/1e6, 3),
                            median_ms=round(statistics.median(gaps)/1e6, 3),
                            cached_tokens_s=round(cached_tokens*1e9/cached_ns, 4),
                            longest_ms_by_batch_lane=batch_gaps)
    return dict(queue=queue(), builds=results)


if __name__ == '__main__':
    result = compare()
    print(json.dumps(result, indent=2))
    require(result == json.loads((HERE / 'expected.json').read_text()), 'Unexpected result')
    print('PASS. One Qwen4 trace and 60 Inkling response records.')

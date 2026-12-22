"""Replay the service measurements and the LRU budget boundary. Python 3.10+."""
import csv
import json
import math
import statistics
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHORT = ('control','d1','d2','combined','fixed','auto','sliced','pool')
LONG = ('long','long_yield','long_pool','long_plus')


def rows(name):
    with (HERE / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def require(test, message):
    if not test:
        raise ValueError(message)


def simulate(capacity):
    """One measured rotation. Units are MiB. Each stored object rounds separately."""
    chunk = 32
    def rounded(n):
        return chunk * math.ceil(n/(chunk * 2**20))
    budget = (capacity // chunk) * chunk
    entries = []
    def save(length, protect=False):
        need = rounded(length*17408) + 2 * rounded(182091776)
        while sum(n for _, n in entries) + need > budget:
            victim = next(i for i,(key,_) in enumerate(entries) if not (protect and key == 32794))
            entries.pop(victim)
        entries.append((length, need))
        return sum(n for _, n in entries)
    for length in (32794,8635,8351,8675,8684):
        before = save(length)
    after = save(38168)
    # The returning edit changed position 32764. Only the earlier cut fits.
    def cut():
        return 32640 if any(key == 32794 for key, _ in entries) else 0
    match = cut()
    last = save(8366, protect=True)
    return [before, after, last, match, cut()]


def run():
    req, watts, streams = rows('requests'), defaultdict(list), defaultdict(list)
    for p in rows('power'):
        watts[p['arm']].append((float(p['t_s']), float(p['watts'])))
    for s in rows('stream'):
        t = streams[s['arm'], s['cycle']]
        require(len(t) == int(s['ordinal']), 'Missing stream event')
        t.append(float(s['after_send_s']))
    require(len(req) == 280, 'Missing observations')
    summary = {}
    for arms, rounds in ((SHORT,3), (LONG,4)):
        baseline = None
        for arm in arms:
            subset = [r for r in req if r['arm'] == arm]
            fingerprint = sorted((r['cycle'],r['chat'],r['output'],r['tokens'],r['inputs']) for r in subset)
            if baseline is None:
                baseline = fingerprint
            require(fingerprint == baseline, 'Output, count or input length mismatch')
            require(sorted((int(r['cycle']),int(r['chat'])) for r in subset) ==
                    [(c,i) for c in range(rounds) for i in range(7)], 'Request grid')
            def start(r):
                return float(r['sent_s'])
            def end(r):
                return start(r) + float(r['sec'])
            a, b = min(map(start, subset)), max(map(end, subset))
            elapsed = sorted(float(r['sec']) for r in subset)
            vis = [float(r['visible_s']) for r in subset if r['chat']=='6']
            gaps = []
            times = []
            for cycle in range(rounds):
                ticks = streams[arm, str(cycle)]
                require(len(ticks)>1 and ticks == sorted(ticks), 'Streaming order')
                gaps.extend(y-x for x,y in pairwise(ticks))
                group = [r for r in subset if int(r['cycle'])==cycle]
                times.append(round(max(map(end,group))-min(map(start,group)),3))
            samples = watts[arm]
            require(samples[0][0]<=a and samples[-1][0]>=b, 'Incomplete power trace')
            energy = sum(.5*(w+z)*max(0,min(b,y)-max(a,x)) for (x,w),(y,z) in pairwise(samples))
            tokens = sum(int(r['tokens']) for r in subset)
            returns = [r for r in subset if int(r['cycle'])]
            summary[arm] = dict(wall_s=round(b-a,3), rounds_s=times, generated=tokens,
                tps=round(tokens/(b-a),3), board_j=round(energy,3),
                worst_gap_ms=round(max(gaps)*1000,3), median_visible_s=round(statistics.median(vis),3),
                p95_s=round(elapsed[math.ceil(.95*len(elapsed))-1],3),
                slowest_cold_reader_s=round(max(float(r['sec']) for r in subset
                    if r['cycle']=='0' and r['chat']!='6'),3),
                return_tokens=sum(int(r['inputs']) for r in returns),
                reused=sum(int(r['reuse']) for r in returns),
                reader_reuse=sum(int(r['reuse']) for r in returns if r['chat']!='6'))
    for row in rows('capacity'):
        cap = int(row['capacity_MiB'])
        expected = [int(row[k]) for k in ('before_MiB','after_MiB','final_save_MiB','incoming_cut','protected_cut')]
        require(simulate(cap)==expected, f'Archive model mismatch at {cap} MiB')
    trials = rows('returns')
    require(len(trials)==2 and len({t['choice_hash'] for t in trials})==1, 'Different final replies')
    for t in trials:
        require(simulate(int(t['budget_MiB']))[-1]==int(t['restored']), 'Unexpected GPU return')
    first = next(b for b in range(4032,4705) if simulate(b)[-1])
    return dict(arms=summary, minimum_MiB_for_this_rotation=first,
                returns_s={t['budget_MiB']:round(float(t['elapsed_s']),3) for t in trials})


if __name__ == '__main__':
    result = run()
    print(json.dumps(result, indent=2))
    require(result == json.loads((HERE / 'expected.json').read_text()), 'Unexpected result')
    print('PASS. 280 response records, nine simulated budgets and two hardware returns.')

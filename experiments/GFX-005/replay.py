"""Check a hypothetical shared-traversal schedule against measured stage costs."""
from pathlib import Path
from statistics import mean
from math import isclose
import csv

def rows(name):
    with (Path(__file__).parent / (name+".csv")).open() as f:
        return list(csv.DictReader(f))

def phase(name, width="1"):
    samples = [float(r[name+"_ms"]) for r in rows("timing") if r["width"] == width]
    assert len(samples) == 3
    return mean(samples)

def indexed(name):
    return {(r["mode"], r["depth"]): r for r in rows(name)
            if r.get("subset", "all") == "all"}

work = phase("pre") + phase("loop1")
bound = min(phase("loop1"), phase("loop3"))
proxy = phase("loop1") + phase("loop3") - mean([phase("loop1","2"), phase("loop3","2")])
sweep, measured, screen = map(indexed, ["sweep", "breakeven", "screen"])
assert sweep.keys() == measured.keys() == screen.keys() and len(screen) == 20
for key, row in screen.items():
    p = float(sweep[key]["draw_match_pct"]) / 100
    cost = float(measured[key]["added_ms"])
    lost = (1-p)*work
    margin = bound - lost - cost
    for field, value in zip(("agreement","draft_ms","waste_ms","required_save_ms",
                             "optimistic_save_ms","proxy_save_ms","optimistic_margin_ms"),
                            (p,cost,lost,cost+lost,bound,proxy,margin)):
        assert isclose(float(row[field]), value, abs_tol=1e-8), (key, field)
    assert margin < 0
    if key[1] == "6":
        print(key[0], "agreement", round(p*100,2), "ideal margin (ms)", round(margin,3))
print("20/20 readouts below break-even under this schedule")

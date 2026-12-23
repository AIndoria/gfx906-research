"""Recompute the six Qwen layout comparisons. No GPU needed."""
from pathlib import Path
from statistics import mean
import math
import sys

lines = Path(sys.argv[1] if len(sys.argv) > 1 else "scans.txt").read_text().splitlines()
assert lines.pop() == "verified"
records = {}
for line in lines:
    label, *fields, micros = line.split()
    trial, layout, height, width, length, prefix, step = map(int, fields)
    assert label == "layout" and trial in (0, 1) and layout in (0, 1, 2)
    assert (length, prefix) == (81937 * height // 1024, 32779 * height // 1024)
    key = height, width, step, layout, trial
    assert key not in records and math.isfinite(float(micros)) and float(micros) > 0
    records[key] = float(micros)
assert len(records) == 36
print("microseconds per scan      forward    reversed   prefix     reversed vs forward")
for name, h, w in (("K or V", 1024, 136), ("raw index", 1024, 64), ("pooled index", 256, 64)):
    for step in (1, 127):
        a,b,c = (mean(records[h,w,step,l,t] for t in (0,1)) for l in range(3))
        print(f"{name:14} hop {step:3}   {a:8.3f}   {b:8.3f}   {c:8.3f}    {100*(b/a-1):+6.2f}%")

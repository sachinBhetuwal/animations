"""Numeric checks for every number the video states.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/medical-test/research/checks.py  (exit 1 on failure)"""
import sys

ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


N, prev, sens, fp = 1000, 1 / 1000, 0.99, 0.01
sick = N * prev
healthy = N - sick
true_pos, false_pos = sick * sens, healthy * fp
ppv = true_pos / (true_pos + false_pos)
check(f"F2 healthy = {healthy:.0f}, false positives = {false_pos:.2f} (say about 10)", round(false_pos) == 10)
check(f"F2 positives = {true_pos + false_pos:.2f} (say about 11)", round(true_pos + false_pos) == 11)
check(f"F1 chance after one positive = {ppv:.4f} (say about 9%)", round(ppv * 100) == 9)
ppv2 = ppv * sens / (ppv * sens + (1 - ppv) * fp)
check(f"F4 chance after a second independent positive = {ppv2:.4f} (say around 90%)", 0.89 < ppv2 < 0.92)
check("F4 healthy people clearing the second test = 99% (say mostly)", 1 - fp > 0.9)
sys.exit(0 if ok else 1)

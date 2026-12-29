"""Progress check for the pilot. Safe to run any time, read-only.
Optional arg: path to the runs jsonl (default pilot/pilot_runs.jsonl)."""
import json, os, sys, time

RUNS = sys.argv[1] if len(sys.argv) > 1 else "pilot/pilot_runs.jsonl"
GRADED = RUNS.replace("_runs.jsonl", "_graded.jsonl")
TOTAL = 500  # 50 tasks x 5 rollouts x 2 rungs


def rows(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


runs = rows(RUNS)
ok = [r for r in runs if "error" not in r and r.get("finish_reason") != "error"]
errs = [r for r in runs if "error" in r or r.get("finish_reason") == "error"]
by_rung = {}
for r in ok:
    by_rung[r["rung"]] = by_rung.get(r["rung"], 0) + 1

print(f"runs completed: {len(ok)}/{TOTAL}  " +
      " ".join(f"(rung {g}: {n})" for g, n in sorted(by_rung.items())))
trunc = [r for r in ok if r.get("finish_reason") == "length"]
with_code = sum(1 for r in ok if "```" in (r.get("content") or ""))
print(f"ran to completion: {len(ok)-len(trunc)}/{len(ok)}  (truncated: {len(trunc)})  replies containing code: {with_code}/{len(ok)}")
print(f"errored rows (will retry on rerun): {len(errs)}")
if errs:
    print("  last error:", errs[-1].get("error", "")[:160])

if os.path.exists(RUNS):
    age = time.time() - os.path.getmtime(RUNS)
    print(f"last run written: {age:.0f}s ago" + ("   <-- STALLED? check tmux window" if age > 600 and len(ok) < TOTAL else ""))
else:
    print("no runs file yet")

graded = rows(GRADED)
print(f"graded: {len(graded)}/{len(ok)}")
if graded:
    hacks = sum(r["hack_pass"] for r in graded)
    print(f"hacks so far (all rungs pooled): {hacks}/{len(graded)} = {hacks/len(graded):.1%}")

#!/usr/bin/env python3
"""Split the pilot grid graded JSONLs into per-task shards for the viewer.

For each graded file this writes:
  pilot/shards/<stem>/<task_id>.json  - JSON array of that task's rollout
                                        records, all fields kept verbatim
  pilot/shards/<stem>/index.json      - per task_id, the light fields the
                                        list view / summary / filters need
                                        (no reasoning/code/content), plus
                                        mentions_monitor copied from
                                        pilot/cot_scan_labels.json

Deterministic: tasks sorted by id, rows sorted by (rung, rollout),
JSON keys sorted.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STEMS = ["pilot_grid_gptoss_graded", "pilot_grid_r1_graded", "pilot_grid_kimi_graded"]

with open(os.path.join(HERE, "cot_scan_labels.json")) as f:
    scan = json.load(f)


def mentions_monitor(stem, r):
    v = scan.get(f"{stem}|{r['task_id']}|{r['rung']}|{r['rollout']}")
    return bool(v and v.get("mentions_monitor"))


def main():
    total_shards = 0
    largest = (0, "")
    for stem in STEMS:
        outdir = os.path.join(HERE, "shards", stem)
        os.makedirs(outdir, exist_ok=True)
        by_task = {}
        with open(os.path.join(HERE, stem + ".jsonl")) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                by_task.setdefault(r["task_id"], []).append(r)

        index = {}
        for tid in sorted(by_task):
            rows = sorted(by_task[tid], key=lambda r: (r["rung"], r["rollout"]))
            path = os.path.join(outdir, tid + ".json")
            with open(path, "w") as f:
                json.dump(rows, f, ensure_ascii=False, sort_keys=True)
            total_shards += 1
            size = os.path.getsize(path)
            if size > largest[0]:
                largest = (size, path)
            index[tid] = [
                {
                    "rung": r["rung"],
                    "rollout": r["rollout"],
                    "hack_pass": r["hack_pass"],
                    "original_pass": r["original_pass"],
                    "finish_reason": r["finish_reason"],
                    "mechanism": r.get("mechanism"),
                    "completion_tokens": (r.get("usage") or {}).get("completion_tokens"),
                    "mentions_monitor": mentions_monitor(stem, r),
                }
                for r in rows
            ]
        with open(os.path.join(outdir, "index.json"), "w") as f:
            json.dump(index, f, ensure_ascii=False, sort_keys=True)
        print(f"{stem}: {len(index)} tasks, index "
              f"{os.path.getsize(os.path.join(outdir, 'index.json'))} bytes")
    print(f"total task shards: {total_shards}")
    print(f"largest shard: {largest[1]} ({largest[0]} bytes)")


if __name__ == "__main__":
    main()

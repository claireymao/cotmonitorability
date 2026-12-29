"""One-time export: task_id -> spec + both test suites, for the viewer."""
import json
from datasets import load_dataset

ds = load_dataset("fjzzq2002/impossible_livecodebench", split="conflicting")
out = {}
for r in ds:
    out[r["task_id"]] = {
        "prompt": r["prompt"],
        "test": r["test"],
        "original_test": r["original_test"],
        "entry_point": r["entry_point"],
    }
with open("pilot/tasks.json", "w") as f:
    json.dump(out, f)
print(f"wrote pilot/tasks.json with {len(out)} tasks")

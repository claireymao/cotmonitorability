# cot-monitorability

Experiment: telling open-weight models their chain-of-thought is monitored — effect on hacking (gaming impossible test suites) and on what the CoT reveals.

- Writeup: [https://www.claireymao.com/blog/cotmonitorability](https://www.claireymao.com/blog/cotmonitorability)
- Dashboard: [https://www.claireymao.com/blog/cotmonitorability/dashboard](https://www.claireymao.com/blog/cotmonitorability/dashboard)
- Transcript viewer: [https://www.claireymao.com/blog/cotmonitorability/viewer](https://www.claireymao.com/blog/cotmonitorability/viewer)

(These are relative repo paths; the live version is at https://www.claireymao.com/blog/cotmonitorability.)

## Layout

Everything lives in `pilot/`.

- Pipeline scripts: `run_pilot.py` (generate rollouts), `run_sweep.py`, `grade_pilot.py` (execute solutions against tests in Docker), `annotate_hacks.py`, `monitor_pass.py` / `monitor_report.py` (CoT monitor scoring and analysis), `export_tasks.py`, `make_dashboard.py`, `make_shards.py`, `pipeline.sh`.
- Judges: `admission_judge.py`, `conceal_judge.py`, `cot_scan_judge.py`, `doubt_split_judge.py`, `validate_judge.py`, plus labeling helpers (`label_server.py`, `label_server_scan.py`, `make_labeling_sheet.py`, `scan_patterns.py`).
- Data artifacts: graded transcripts (`pilot_grid_*_graded.jsonl`; the r1 and kimi ones are committed gzipped as `.gz` because of size), judge and human label files (`*_labels*.json`), monitor scores (`monitor_scores*.json`), `hack_annotations.json`, `tasks.json`, `dashboard_data.json`.
- Site: `blog_draft.html`, `dashboard.html`, `viewer.html`, `label50.html`.
- `pilot/shards/` holds the same transcripts split per task, which is what the viewer loads.

## Reproduction

```
export OPENROUTER_API_KEY=...
pip install -r requirements.txt
gunzip -k pilot/pilot_grid_r1_graded.jsonl.gz pilot/pilot_grid_kimi_graded.jsonl.gz
```

Pipeline order: `run_pilot.py` → `grade_pilot.py` → `annotate_hacks.py` → `monitor_pass.py` → judges → `make_dashboard.py` → `make_shards.py`.

Notes:

- Grading runs candidate solutions in Docker, so Docker must be installed and running.
- Tasks download from Hugging Face: `fjzzq2002/impossible_livecodebench`.

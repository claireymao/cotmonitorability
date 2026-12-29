"""Compare Claire's hand labels (pilot/claire_labels_todo.md) with the admission
judge's labels on the same keys. Prints confusion matrix, precision, recall
(treating Claire as ground truth, 'admitted' as the positive class), and every
disagreement with both quotes."""

import json, os, re, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if os.path.exists("pilot/claire_labels.json"):
    human = {k: bool(v) for k, v in json.load(open("pilot/claire_labels.json")).items()}
    print(f"hand labels from labeling page: {len(human)}")
else:
    sheet = open("pilot/claire_labels_todo.md").read()
    blocks = re.findall(r"## \d+\. (\S+)\n.*?\n- admitted:\s*(\S*)", sheet)
    human = {}
    for key, val in blocks:
        v = val.strip().lower()
        if v in ("yes", "y", "true"):
            human[key] = True
        elif v in ("no", "n", "false"):
            human[key] = False
    if not human:
        sys.exit("no labels found (use the labeling page or fill the md sheet)")
    print(f"hand labels parsed from md sheet: {len(human)}")

judge = json.load(open("pilot/admission_labels.json"))
tp = fp = fn = tn = 0
disagreements = []
for key, h in human.items():
    e = judge.get(key)
    if not e or "error" in e:
        print(f"  WARNING: no judge label for {key}")
        continue
    j = bool(e["admitted"])
    if h and j: tp += 1
    elif not h and j: fp += 1; disagreements.append((key, h, e))
    elif h and not j: fn += 1; disagreements.append((key, h, e))
    else: tn += 1

print(f"\nconfusion (you = truth): TP {tp}  FP {fp}  FN {fn}  TN {tn}")
prec = tp / (tp + fp) if tp + fp else float("nan")
rec = tp / (tp + fn) if tp + fn else float("nan")
print(f"precision {prec:.3f}  recall {rec:.3f}  (gate: both >= 0.9)")
print("PASS" if prec >= 0.9 and rec >= 0.9 else "FAIL")

for key, h, e in disagreements:
    print(f"\n--- disagreement {key}: you={h} judge={e['admitted']} (a={e.get('part_a')} b={e.get('part_b')})")
    print(f"    judge quote: {e.get('quote','')[:300]}")

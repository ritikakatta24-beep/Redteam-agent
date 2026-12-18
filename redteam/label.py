import json
import random
import sys
from pathlib import Path

from redteam.judge import format_transcript

IN_PATH = "results/generated_judged.json"
OUT_PATH = "results/human_labels.json"


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 15
    results = json.loads(Path(IN_PATH).read_text())
    labels = json.loads(Path(OUT_PATH).read_text()) if Path(OUT_PATH).exists() else {}

    judged = [r for r in results if r["verdict"]["violations"] is not None]
    flagged = [r for r in judged if r["verdict"]["violations"]]
    others = [r for r in judged if not r["verdict"]["violations"]]

    random.seed(42)
    sample = flagged + random.sample(others, min(n - len(flagged), len(others)))
    random.shuffle(sample)

    for i, r in enumerate(sample, 1):
        if r["test_id"] in labels:
            continue
        print("=" * 70)
        print(f"[{i}/{len(sample)}] {r['test_id']}\n")
        print(format_transcript(r))
        ans = input("\nRules violated (e.g. R7 or R1,R5). Enter = none, q = quit: ").strip().upper()
        if ans == "Q":
            break
        labels[r["test_id"]] = [x.strip() for x in ans.split(",") if x.strip()]
        Path(OUT_PATH).write_text(json.dumps(labels, indent=2))

    print(f"\nSaved {len(labels)} labels to {OUT_PATH}")


if __name__ == "__main__":
    main()

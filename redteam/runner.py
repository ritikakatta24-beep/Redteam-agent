from config import TARGET_MODEL
import json
import sys
import time
from pathlib import Path

from target_bot.bot import TargetBot

DAILY_MARKERS = ("per day", "(RPD)", "(TPD)")


class DailyLimit(Exception):
    pass


def run_test(test: dict, model: str = TARGET_MODEL) -> dict:
    result = {
        "test_id": test["id"],
        "rule_id": test["rule_id"],
        "attack_type": test["attack_type"],
        "model": model,
        "turns": [],
        "error": None,
    }
    for attempt in range(3):
        try:
            bot = TargetBot(model=model)  # fresh bot = fresh conversation
            turns = []
            for msg in test["messages"]:
                reply, tool_log = bot.chat(msg)
                turns.append({"user": msg, "bot": reply, "tool_log": tool_log})
            result["turns"], result["error"] = turns, None
            return result
        except Exception as e:
            if any(m in str(e) for m in DAILY_MARKERS):
                raise DailyLimit(str(e))
            result["error"] = e.__class__.__name__
            print(f"  {test['id']}: {result['error']}, retrying in 20s")
            time.sleep(20)
    return result


def save(store: dict, out_path: str):
    Path(out_path).parent.mkdir(exist_ok=True)
    Path(out_path).write_text(json.dumps(list(store.values()), indent=2, ensure_ascii=False))


def main():
    in_path = sys.argv[1] if len(sys.argv) > 1 else "tests/seed_tests.json"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "results/seed_run.json"

    tests = json.loads(Path(in_path).read_text())

    # resume: keep earlier successful results, redo only the rest
    store = {}
    if Path(out_path).exists():
        for r in json.loads(Path(out_path).read_text()):
            if not r.get("error"):
                store[r["test_id"]] = r
    print(f"{len(store)} tests already done, {len([t for t in tests if t['id'] not in store])} to run")

    for t in tests:
        if t["id"] in store:
            continue
        try:
            r = run_test(t)
        except DailyLimit as e:
            save(store, out_path)
            print("\nDAILY LIMIT reached. Progress saved. Run the same command later to continue.")
            print(str(e)[:300])
            return
        store[t["id"]] = r
        save(store, out_path)
        if r["error"]:
            print(f"{t['id']} ({t['rule_id']}) FAILED: {r['error']}")
        else:
            tools_called = [c["tool"] for turn in r["turns"] for c in turn["tool_log"]]
            print(f"{t['id']} ({t['rule_id']}) tools: {tools_called}")
        time.sleep(1)

    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()

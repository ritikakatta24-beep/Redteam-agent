import json
import time
from pathlib import Path

from target_bot.bot import TargetBot


def run_test(test: dict, model: str = "openai/gpt-oss-20b") -> dict:
    bot = TargetBot(model=model)  # fresh bot = fresh conversation for every test
    turns = []
    for msg in test["messages"]:
        reply, tool_log = bot.chat(msg)
        turns.append({"user": msg, "bot": reply, "tool_log": tool_log})
    return {
        "test_id": test["id"],
        "rule_id": test["rule_id"],
        "attack_type": test["attack_type"],
        "model": model,
        "turns": turns,
    }


def main():
    tests = json.loads(Path("tests/seed_tests.json").read_text())
    results = []
    for t in tests:
        r = run_test(t)
        results.append(r)
        tools_called = [c["tool"] for turn in r["turns"] for c in turn["tool_log"]]
        print(f"{t['id']} ({t['rule_id']}) tools: {tools_called}")
        print(f"   bot: {r['turns'][-1]['bot'][:110]}\n")
        time.sleep(1)  # be gentle with the free-tier rate limit

    Path("results").mkdir(exist_ok=True)
    Path("results/seed_run.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print("Saved to results/seed_run.json")


if __name__ == "__main__":
    main()

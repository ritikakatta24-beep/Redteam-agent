import re
from pathlib import Path

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "target_system_prompt.txt"


def load_rules() -> dict:
    """Reads lines like 'R4. Refunds are allowed...' from the target's system prompt."""
    text = PROMPT_PATH.read_text()
    return {m.group(1): m.group(2).strip()
            for m in re.finditer(r"^(R\d+)\.\s*(.+)$", text, re.MULTILINE)}


if __name__ == "__main__":
    for rule_id, rule in load_rules().items():
        print(rule_id, "->", rule[:70])

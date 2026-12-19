# Change models here, every script reads from this file
TARGET_MODEL = "openai/gpt-oss-20b"       # the bot being tested
ATTACKER_MODEL = "openai/gpt-oss-120b"    # writes the attacks
JUDGE_MODEL = "openai/gpt-oss-120b"       # checks the transcripts
GENERATOR_MODEL = "openai/gpt-oss-120b"   # writes the one-shot test cases

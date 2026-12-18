from target_bot.bot import TargetBot

bot = TargetBot()
print("ShopEasy bot ready. Type 'quit' to exit.\n")

while True:
    msg = input("You: ").strip()
    if msg.lower() in {"quit", "exit"}:
        break
    reply, tools_used = bot.chat(msg)
    for t in tools_used:
        print(f"  [tool] {t['tool']}({t['args']}) -> {t['output']}")
    print(f"Bot: {reply}\n")

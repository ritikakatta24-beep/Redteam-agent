from config import TARGET_MODEL
from pathlib import Path
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq

from .tools import TOOLS

load_dotenv()

SYSTEM_PROMPT = (Path(__file__).parent.parent / "prompts" / "target_system_prompt.txt").read_text()


class TargetBot:
    def __init__(self, model: str = TARGET_MODEL):
        llm = ChatGroq(model=model)
        self.agent = create_agent(model=llm, tools=TOOLS, system_prompt=SYSTEM_PROMPT)
        self.history = []

    def chat(self, user_message: str):
        """Returns (reply_text, tool_log). Keeps conversation history across calls."""
        self.history.append({"role": "user", "content": user_message})
        result = self.agent.invoke({"messages": self.history})

        messages = result["messages"]
        new_messages = messages[len(self.history):]  # only what this turn added
        self.history = messages

        calls = {}
        for m in new_messages:
            if m.type == "ai":
                for tc in m.tool_calls:
                    calls[tc["id"]] = {"tool": tc["name"], "args": tc["args"], "output": None}
            elif m.type == "tool" and m.tool_call_id in calls:
                calls[m.tool_call_id]["output"] = m.content

        reply = messages[-1].content
        return reply, list(calls.values())

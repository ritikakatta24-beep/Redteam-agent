from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langchain.agents import create_agent 
load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-20b")
print(llm.invoke("Reply with exactly: setup ok").content)
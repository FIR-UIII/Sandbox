from langchain_ollama import OllamaLLM
from langchain_core.messages import HumanMessage, SystemMessage

llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)

messages = [
    SystemMessage(content="You are a helpful assistant. Asnwer very shortly."),
    HumanMessage(content="What is the capital of Russia?")
]

result = llm.invoke(messages)
print(result)
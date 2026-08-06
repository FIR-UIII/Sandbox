from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)

# обязательно использовать tuple, а не вызов HumanMessage и SystemMessage напрямую
messages = [
    ("system", "You are a helpful assistant. Asnwer very shortly."),
    ("human", "What is a capital of the {country} ? ")
]

prompt_template = ChatPromptTemplate.from_messages(messages)
prompt = prompt_template.invoke({"country": "Russia"})
print(prompt)
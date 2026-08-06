from langchain_ollama import OllamaLLM

llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0.3,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)

result = llm.invoke("What is the capital of Russia?. Answer very shortly")
print(result)
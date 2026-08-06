from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0.3,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)


prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", "You are {role}."),
        ("human", "What is a capital of the {country} ? ")
    ]
)

chain = prompt_template | llm 

result = chain.invoke({"role": "a helpful assistant, answer very shortly", "country": "USA"})

print(result)
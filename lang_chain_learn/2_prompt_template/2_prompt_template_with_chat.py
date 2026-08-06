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

template = "What is the capital of the {country}?"
prompt_template = ChatPromptTemplate.from_template(template)

prompt = prompt_template.invoke({"country": "Russia"})
result = llm.invoke(prompt)

print(result)

# PART 2 - multiple messages
# обязательно использовать tuple, а не вызов HumanMessage и SystemMessage напрямую
messages = [
    ("system", "You are {role}."),
    ("human", "What is a capital of the {country} ? ")
]

part2_prompt_template = ChatPromptTemplate.from_messages(messages)
part2_prompt = part2_prompt_template.invoke({"role": "a helpful assistant, answer very shortly", "country": "USA"})
part2_result = llm.invoke(part2_prompt)
print(part2_result)
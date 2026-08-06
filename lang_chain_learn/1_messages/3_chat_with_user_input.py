from langchain_ollama import OllamaLLM
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage


llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)

chat_history = []
system_message = SystemMessage(content="You are a helpful assistant. Answer very shortly.")
chat_history.append(system_message)

while True:
    user_input = input("User: ")
    print("Type 'exit' to quit")
    if user_input.lower() == "exit":
        print("Exiting chat.")
        break

    chat_history.append(HumanMessage(content=user_input)) # add user input

    # Get responce with chat history
    result = llm.invoke(chat_history)
    responce = result
    chat_history.append(AIMessage(content=responce)) # add AI responce

    print(f"AI: {responce}")

print(chat_history)
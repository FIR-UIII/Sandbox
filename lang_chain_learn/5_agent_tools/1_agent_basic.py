from langchain.agents import create_agent
from langchain.tools import tool
from langchain.chat_models import init_chat_model

model = init_chat_model(model="qwen3:4b", model_provider="ollama", configurable_fields={"base_url": "http://localhost:11434", "temperature": 0.3})

@tool
def get_current_time() -> str:
    """Get the current time as a string."""
    from datetime import datetime
    return datetime.now().strftime("%H:%M:%S")

agent = create_agent(
    model=model,
    tools=[get_current_time],
    system_prompt="You are a helpful assistant. Be concise and accurate. Answer shortly.",
)

result = agent.invoke({
    'messages': [
        {"role": "user", "content": "What time is it now?"}
    ]
})

print(result)
print(result['messages'][-1].content)
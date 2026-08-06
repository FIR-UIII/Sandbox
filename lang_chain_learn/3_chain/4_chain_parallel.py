from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel

llm = OllamaLLM(
    model="phi3:mini", 
    base_url="http://localhost:11434",
    temperature=0.3,
    max_tokens=64,
    timeout=30,
    max_retries=0,
    # other params...
)

# Define prompt templates
prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a experienced security analyst who evaluates vulnerabilities."),
        ("human", "Tell me about vulnerability called {vuln_name}"),
    ]
)

# Define additional processing steps using RunnableLambda
example_template = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a experienced security analyst who evaluates vulnerabilities."),
        ("human", "Provide an example with very small snippet of code in python for a vulnerability named {vuln_name}."),
    ]
)

# Explanation branch
explanation_template = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a experienced security analyst who evaluates vulnerabilities."),
        ("human", "Explain in simple terms what a vulnerability named {vuln_name} is."),
    ]
)

# Define parallel branches
branch_example = example_template | llm
branch_explanation = explanation_template | llm

# Create the combined chain using LangChain Expression Language (LCEL)
chain = (
    prompt_template 
    | llm 
    | RunnableParallel(branches={"example": branch_example, "explanation": branch_explanation}) 
)

# Run the chain
result = chain.invoke({"vuln_name": "XXS Injection"})

# Output
print(result)
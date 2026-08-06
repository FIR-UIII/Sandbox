# LangChain ecosystem
Chains allow for a modular approach, where different functionalities (like data processing, model inference, and API calls) can be encapsulated in individual components

# Три подхода к архитектуре LangChain
| Способ вызова     | `llm.invoke` | `chain.invoke` | `agent.invoke`   |
| ----------------- | ------------ | -------------- | ---------------- |
| Назначение        | 1            | 1+             | 1+ (динамически) |
| Время выполнения  | 1-5 сек      | ⚠ 5-10 сек    | 10+               |
| Control flow      | ❌           | ✅ (жёсткий)  | ✅ (динамический)|
| Решения принимает | Ты           | Ты             | Модель            |
| Tools             | ❌           | ⚠ (вручную)   | ✅               |
| Предсказуемость   | ✅           | ✅            | ⚠                |
| Latency           | ✅           | ✅            | ❌               |
| Debug             | ✅           | ✅            | ❌               |
| Production        | ✅           | ✅            | ⚠                |

llm.invoke(messages)
Модель мышления: “Ответь на этот запрос”
Сценарий использования: классификация, суммаризация, генерация, анализ
Ограничения: нет инструментов, нет ветвлений, 1 вызов модели
Плюсы: быстро, строго детерменированная логика

chain.invoke(prompt | llm | output_parser) - детерминированный пайплайн
Модель мышления: “Ответь на этот запрос” затем “Ответь на этот запрос”
Сценарий использования: создать сценарий или дерево строгих сценариев. CVE → extract fields → score → explanation
Ограничения: нет инструментов, нет “самодеятельности агента”
Плюсы: среднее решение между вызовом LLM и агентом, детерменированная логика сценариев

agent.invoke(...)
Модель мышления: “Сам подумай как решить эту задачу”, для более творческих задач
Сценарий использования: анализ результатов, интерактивные расследования, запуск инструментов (tools)
Ограничения: галюцинации и “самодеятельность агента”, медленно, несколько вызовов LLM, слабо детерменированная логика внутри задачи
Плюсы: хорошо решает сложные задачи

### Prompts and Templates
```
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

* SystemMessage - System prompt: This provides instructions to our LLM on how it must behave, system wide context, what its objective is, etc. langchain_core.messages import SystemMessage
* HumanMessage -User prompt: This is written input from the user
* AIMessage - AI prompt: This is the AI-generated output. When representing a conversation, previous generations will be inserted back into the next prompt and become part of the broader chat history.

В основном используется 2 метода
ChatPromptTemplate.from_template(template) из класса langchain_core.prompts 
       Когда использовать: 
       * У тебя одно сообщение
       * Не нужно явно разделять роли (system, user, assistant)
       * Нужна быстрая подстановка переменных
ChatPromptTemplate.from_messages(messages) из класса langchain_core.prompts 
       Когда использовать
       * Нужен system-prompt
       * Есть несколько сообщений
       * Ты строишь агента / пайплайн / RAG
       * Нужно чётко управлять контекстом
```

### Chains
Основная фишка langchain делать звенья:
* последовательные
prompt -> agent -> agent
* параллельные 
prompt -> agent -> output -| -> agent -> agent
                           \ -> agent -> agent
* ветвление
                            / -> if A -> new logic
prompt -> agent -> output --|  -> if B -> new logic
                            \ -> if C -> new logic

Пример последовательной операции
chain = prompt_template | llm 

Расширение цепочик идет через func = RunnableLambda(lambda x: ...) # from langchain_core.runnables import RunnableLambda
Подробнее см. 3_chain/3_chain_extended.py

##### Параллельное выполнение
Делаем промпт общий prompt_template = ChatPromptTemplate.from_messages([("system","..."),("human","..."),])
Делаем промпт для параллельных задач, аналогично общему task1_template и task2_template
Создает цепочку для параллельных задач
       task_1_chain = task1_template | llm
       task_2_chain = task2_template | llm
Запускаем общую цепочку вызовов, обьединяем их в одну логику исполнения
chain = (
    prompt_template 
    | llm 
    | RunnableParallel(branches={"task_1_result": task_1_chain, "task_2_result": task_2_chain}) # создает {словарь} состоящий из двух ветвей параллельного исполнения
)
Запускаем 
result = chain.invoke() # при необходимости задаем внутри invoke() аргументы для шаблонов и выводим result через print()

##### Ветвление
Делаем промпт для ветки Positive prompt_branch_positive = ChatPromptTemplate.from_messages([("system","..."),("human","..."),])
Делаем промпт для ветки Negative аналогично Positive
Делаем промпт для ветки Neutral аналогично выше
Делаем промпт для основной ветки по результатам работы которого появятся условия (if) для ветвления. Например классификатор
       classification_template = ChatPromptTemplate.from_messages([("system","..."),("human","Classify the sentiment of this feedback as positive, negative, neutral: {feedback}."),])
Обьявляем ветки 
       branches = RunnableBranch(
       (
              lambda x: "positive" in x,
              positive_feedback_template | llm   # Positive feedback chain
       ),
       (
              lambda x: "negative" in x,
              negative_feedback_template | llm   # Negative feedback chain
       ),
       (
              lambda x: "neutral" in x,
              neutral_feedback_template | llm   # Neutral feedback chain
       ),
       escalate_feedback_template | llm # создаем цепочку
       )
Создаем цепочку для классификации
       classification_chain = classification_template | llm 
Создаем основную цепочку обьединяем их вместе
       chain = classification_chain | branches
Вызываем исполнение
result = chain.invoke({"feedback": "I'm not sure about the product yet. Can you tell me more about its features and benefits?"})

### RAG
Как работает концептауально:
На вход подается какой то текст, он делится на чанки (просто мелкие куски текста, где 1 чанк = 1 токену). Далее текст переводится в цифровое обозначение (embedding) и далее это грузится в векторную БД
![alt text](media/image.png)
Далее при запуске модели мы вначале ищем информацию (т.е. наш запрос также преобразуется в цифровое обозначение через embedding) в векторной БД и отдаем промпт с этим знанием в модель
![alt text](media/image1.png)

##### Text splitters
https://docs.langchain.com/oss/python/integrations/splitters
Text splitters break large docs into smaller chunks that will be retrievable individually and fit within model context window limit.
```
text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
docs = text_splitter.split_documents(documents)
```

##### Embedding
https://docs.langchain.com/oss/python/integrations/text_embedding 
Embedding models transform raw text—such as a sentence, paragraph, or tweet—into a fixed-length vector of numbers that captures its semantic meaning. 
```
embeddings = OllamaEmbeddings(model="qwen3-embedding:0.6b", base_url="http://localhost:11434")
```
Лучшие Embedding Models:
RoBERTa
GPT-4
Sentence-BERT (SBERT)

##### Vector stores
https://docs.langchain.com/oss/python/integrations/vectorstores
A vector store stores embedded data and performs similarity search.
![alt text](media/image3.png)
Какие варианты есть: https://docs.langchain.com/oss/python/integrations/vectorstores#all-vector-stores

Пример реализации
**Chroma**
```
from langchain_chroma import Chroma
vector_store = Chroma(
    collection_name="example_collection",
    embedding_function=embeddings,
    persist_directory="./chroma_langchain_db",  # Where to save data locally, remove if not necessary
)
```

##### Retrievers
https://docs.langchain.com/oss/python/integrations/retrievers
A retriever is an interface that returns documents given an unstructured query from vector store
```
# задаем значение Chrome vector db
db = Chroma("path/to/chroma_db", embedding_function=OpenAIEmbeddings())
# задаем функцию retriver для извлечения информации
retriever = db.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs,
        )
relevant_docs = retriever.invoke(query) # вызываем извлечение информации

# какие варианты для поиска есть
# 2. Max Marginal Relevance (MMR)
# This method balances between selecting documents that are relevant to the query and diverse among themselves.
# 'fetch_k' specifies the number of documents to initially fetch based on similarity.
# 'lambda_mult' controls the diversity of the results: 1 for minimum diversity, 0 for maximum.
# Use this when you want to avoid redundancy and retrieve diverse yet relevant documents.
search_type = "mmr",
search_kwargs = {"k": 3, "fetch_k": 20, "lambda_mult": 0.5}

# 2. Similarity Search
# This method retrieves documents based on vector similarity.
# It finds the most similar documents to the query vector based on cosine similarity.
# Use this when you want to retrieve the top k most similar documents.
search_type = "similarity",
search_kwargs = {"k": 3}

# 3. Similarity Score Threshold
# This method retrieves documents that exceed a certain similarity score threshold.
# 'score_threshold' sets the minimum similarity score a document must have to be considered relevant.
# Use this when you want to ensure that only highly relevant documents are retrieved, filtering out less relevant ones.
search_type = "similarity_score_threshold",
search_kwargs = {"k": 3, "score_threshold": 0.1}
```

### Agents and Tools
Agent = LLM + цикл принятия решений + инструменты

An LLM Agent runs tools in a loop to achieve a goal. An agent runs until a stop condition is met.
Tools extend what agents can do—letting them fetch real-time data, execute code, query external databases, and take actions in the world.
![alt text](media/image4.png)

Важно при использовании нужно учитывать модели которые поддерживают tools иначе будет ошибка ollama._types.ResponseError: registry.ollama.ai/library/phi3:mini does not support tools (status code: 400)
Список LLM с поддержкой Tools: https://ollama.com/search?c=tools
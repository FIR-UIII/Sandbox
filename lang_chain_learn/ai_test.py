import json
import logging
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama

# Настройка логгера
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

logging.info("Загружаем semgrep_results.json...")
with open("semgrep_results.json", encoding="utf-8") as f:
    data = json.load(f)
logging.info(f"Загружено {len(data['results'])} уязвимостей")

# Настройка LLM
llm = Ollama(model="llama3", base_url="ollama ")

prompt = PromptTemplate(
    input_variables=["vuln"],
    template="""
Ты являешься помощником по безопасности. 
Тебе дан результат сканера Semgrep:

{vuln}

Ты обязан вернуть только JSON, без лишних комментариев и текста.
Задачи:
1. Определи, может ли это быть ложноположительным.
2. Присвой приоритет (High / Medium / Low).
3. Дай краткие рекомендации по исправлению.

Ответ верни в JSON:
{{ "fp": true/false, "priority": "...", "recommendation": "..." }} 
"""
)

chain = prompt | llm

results = []
for idx, issue in enumerate(data["results"], start=1):
    vuln_text = json.dumps(issue, ensure_ascii=False)
    logging.info(f"[{idx}/{len(data['results'])}] Анализ уязвимости (rule={issue.get('check_id')})")

    analysis = chain.invoke({"vuln": vuln_text})
    if hasattr(analysis, "content"):
        analysis = analysis.content

    if not analysis.strip():
        logging.error(f"Пустой ответ от LLM для issue {idx}")
        results.append({"raw": ""})
        continue

    try:
        results.append(json.loads(analysis))
    except json.JSONDecodeError:
        logging.warning(f"Ответ не JSON, сохраняю как raw. issue={idx}")
        results.append({"raw": analysis})
logging.info("Сохраняем результаты...")

with open("triaged_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

logging.info("✅ Результаты сохранены в triaged_results.json")
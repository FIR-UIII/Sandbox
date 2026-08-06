# ollama app
Запустить через приложение ollama - в разы быстрее чем через докер
ollama pull deepseek-r1:8b # pull
ollama server # запустить сервер со скачанными моделями

протестирована phi3:mini - показывает хорошие рехультаты на простых задачах

Проверить доступность
http://127.0.0.1:11434

# docker
Запустить фреймворк ollama (оркестратор LLM)
docker compose up -d ollama

Установить LLM
docker compose exec ollama ollama pull deepseek-r1:7b
docker exec -it ollama ollama pull llama3

Проверить доступность
http://127.0.0.1:11434

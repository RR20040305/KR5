# Task Manager API with WebSocket Chat

## Команды для запуска и тестирования

### Локальный запуск (без Docker)

```bash
python -m venv .venv
source .venv/bin/activate  # или .venv\Scripts\activate на Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
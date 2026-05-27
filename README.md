# DevOps Python Mongo Lab

Навчальний вебпроєкт для лабораторної роботи з DevOps на тему віртуалізації та контейнеризації.

## Стек

- Python 3.12
- FastAPI
- MongoDB
- Docker
- Docker Compose
- Pytest

## Складові

- `api` - веб API для керування нотатками.
- `worker` - окремий сервіс, який періодично записує heartbeat у MongoDB.
- `mongodb` - база даних.
- `mongo-express` - вебінтерфейс для перегляду MongoDB.

## Запуск через Docker Compose

```bash
docker compose up --build
```

Після запуску:

- API: http://localhost:8000
- Простий вебінтерфейс: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Mongo Express: http://localhost:8081

## Приклади запитів

Створити нотатку:

```bash
curl -X POST http://localhost:8000/notes \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Lab 1\",\"content\":\"Docker + MongoDB\"}"
```

Отримати список нотаток:

```bash
curl http://localhost:8000/notes
```

Перевірити стан:

```bash
curl http://localhost:8000/health
```

## Локальний запуск без Docker

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Для локального запуску потрібен MongoDB. Значення змінної:

```bash
set MONGO_URL=mongodb://localhost:27017
```

## Тести

```bash
pytest
```

Тести використовують fake-репозиторій і не потребують реального MongoDB.

## Continuous Integration

У проєкті налаштовано GitHub Actions workflow:

```text
.github/workflows/ci.yml
```

Pipeline запускається для `pull_request` у `main` і для `push` у `main`.

Обов'язкові кроки:

- `Build Docker images` - збирає Docker image для API та worker.
- `Run tests` - встановлює залежності та запускає `pytest`.
- `Static analysis` - запускає `ruff check app tests worker`.

Щоб статус pipeline блокував merge при помилках, у GitHub потрібно налаштувати:

```text
Settings -> Branches -> Add branch protection rule
```

Рекомендовані параметри:

- Branch name pattern: `main`
- Require a pull request before merging
- Require status checks to pass before merging
- Required checks:
  - `Build Docker images`
  - `Run tests`
  - `Static analysis`

## Публікація на GitHub

```bash
git init
git add .
git commit -m "Add Python MongoDB DevOps lab project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/devops-python-mongo-lab.git
git push -u origin main
```

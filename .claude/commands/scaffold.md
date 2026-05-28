# /scaffold — Создать новый проект

Интерактивно создай новый проект из шаблона.

## Действия

1. Запусти scaffolder в интерактивном режиме:

```bash
cd /Users/jakha/Programming/AI/practice-and-learning
uv run python scaffolder/scaffold.py $ARGUMENTS
```

2. Сопроводи пользователя через выбор шаблона и параметров

3. После создания покажи следующие шаги:
   - Путь к проекту
   - `make dev` для запуска
   - `/brainstorm` для начала разработки

## Использование

```
/scaffold                                    # Интерактивный режим
/scaffold --template django-react-saas       # Конкретный шаблон
/scaffold --name "My Project" --defaults     # Все дефолты
```

## Доступные шаблоны

| Шаблон | Описание |
|--------|----------|
| `django-react-saas` | Django REST + React 19 + TypeScript |
| `api-only` | Django REST API only |
| `landing-page` | React + Vite + Tailwind |
| `cli-tool` | Python CLI с click |

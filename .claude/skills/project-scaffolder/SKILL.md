---
name: project-scaffolder
description: Интерактивно создать новый проект из шаблона. Используй когда пользователь просит создать новый проект, начать новый SaaS, scaffold проект, инициализировать приложение.
allowed-tools: Read, Write, Bash, Glob
---

# Project Scaffolder Skill

Ты помогаешь пользователю создать новый проект из шаблона.

## Шаги

1. **Покажи доступные шаблоны**:
   - `django-react-saas` — Django REST + React 19 + TypeScript (рекомендуется для SaaS)
   - `api-only` — Django REST API без frontend
   - `landing-page` — React + Vite + Tailwind (без backend)
   - `cli-tool` — Python CLI с click/typer

2. **Спроси пользователя**:
   - Какой шаблон хочет использовать
   - Название проекта
   - Где создать проект (путь вывода)
   - Дополнительные параметры (порты, фичи)

3. **Запусти scaffolder**:

```bash
cd /Users/jakha/Programming/AI/practice-and-learning
uv run python scaffolder/scaffold.py \
  --template <template_name> \
  --name "<project_name>" \
  --output "<output_path>"
```

4. **Покажи результат**: что создано, следующие шаги

## Пример диалога

Пользователь: "создай новый проект SaaS под названием Task Tracker"

```bash
uv run python scaffolder/scaffold.py \
  --template django-react-saas \
  --name "Task Tracker" \
  --output ~/Projects/ \
  --defaults
```

## После создания

Сообщи пользователю:
1. Путь к проекту
2. Как запустить: `cd <path> && make dev`
3. Как начать: `claude` → `/brainstorm`

## Если пользователь хочет настроить шаблон

Объясни что шаблоны находятся в:
`/Users/jakha/Programming/AI/practice-and-learning/templates/<name>/`

Для кастомизации: отредактируй `template.json` (переменные) или `.j2` файлы (контент).

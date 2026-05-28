# practice-and-learning — AI Dev Workflow System

> Система переиспользуемых шаблонов и workflow для AI-powered разработки с Claude Code.

## Quick Reference

```bash
# Создать новый проект
uv run python scaffolder/scaffold.py --template django-react-saas --name "My Project" --output ~/Projects/

# Интерактивный режим
uv run python scaffolder/scaffold.py

# Запустить тесты scaffolder
uv run pytest scaffolder/tests/ -v
```

## Архитектура

- `templates/_base/` — shared база, наследуется всеми шаблонами
- `templates/<type>/template.json` — метаданные + переменные шаблона
- `templates/<type>/**/*.j2` — Jinja2 файлы шаблона
- `scaffolder/scaffold.py` — CLI движок (~300 строк)
- `workflows/` — документация lifecycle по фазам
- `orchestration/` — паттерны оркестрации агентов
- `docs/` — quickstart, skills catalog, agent patterns

## Конвенции этого репо

- Шаблонные файлы: расширение `.j2` (Jinja2)
- Переменные в шаблонах: `{{ project_name }}`, `{{ project_slug }}`
- Условные блоки: `{% if use_celery %}...{% endif %}`
- Все шаблоны ОБЯЗАНЫ наследовать `_base` через поле `"extends": "_base"`
- Документация на русском, имена переменных и код на английском

## Глобальные правила

Этот репо следует глобальным правилам:
- Python: `~/.claude/rules/python.md`
- TypeScript: `~/.claude/rules/typescript.md`
- Git: `~/.claude/rules/git.md`
- Security: `~/.claude/rules/security.md`

## Тесты

```bash
uv run pytest scaffolder/tests/ -v          # Тесты scaffolder
uv run pytest scaffolder/tests/ --cov=scaffolder  # С coverage
```

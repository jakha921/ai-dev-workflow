# /workflow — Показать текущую фазу workflow

Показывает руководство по текущей фазе разработки и рекомендуемые команды.

## Действие

Определи в какой фазе находится проект (по наличию файлов и git истории) и выведи соответствующий гид.

```
Проверь наличие:
- docs/PROJECT_BRIEF.md → IDEATION завершён
- docs/SPEC.md → SPECIFICATION завершён  
- docs/PLAN.md → PLANNING завершён
- Наличие кода в apps/ или src/ → IMPLEMENTATION
- Открытых PR → REVIEW/DEPLOY
```

## Фазы

### Если проект только создан (нет docs/)

```
Фаза: IDEATION
Рекомендации:
  /brainstorm — описать идею (6-фазный диалог)
  
  Или если идея уже есть:
  /ask — уточнить требования
  /spec — написать спецификацию
```

### Если есть SPEC.md, нет PLAN.md

```
Фаза: PLANNING
Рекомендации:
  /contract — зафиксировать контракт (goal, scope, tests, rollback)
  /plan — детальный план реализации
```

### Если есть PLAN.md, нет PR

```
Фаза: IMPLEMENTATION
Рекомендации:
  /dev — реализовать фичу (pipeline)
  /team фича — multi-agent для full-stack
  /tdd — TDD для конкретной функции
```

### Если есть код, нужен ревью

```
Фаза: REVIEW
Рекомендации:
  /review — code review checklist
  /verify — автоматическая верификация
  /team код-ревью — 3 параллельных ревьюера
```

### Если ревью пройден

```
Фаза: DEPLOY
Рекомендации:
  /pr — создать PR с описанием
  coolify-manager — деплой через Coolify
```

## Полный справочник

Детальная документация: docs/WORKFLOW-REFERENCE.md

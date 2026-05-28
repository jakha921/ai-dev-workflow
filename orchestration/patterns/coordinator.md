# Coordinator Pattern — Паттерн координатора

## Описание

Один агент-координатор (team lead) получает задачу, декомпозирует её, делегирует специализированным агентам, собирает результаты и выполняет финальную интеграцию.

```
User Request
    │
    ▼
Team Lead (Coordinator)
    ├── Анализ + декомпозиция
    ├── Backend Agent ──── backend задача ──→ backend результат
    ├── Frontend Agent ─── frontend задача ─→ frontend результат
    └── QA Agent ────────── test задача ────→ test результат
    │
    ▼ (собирает + интегрирует)
    │
    ▼
User Result
```

## Когда использовать

- Full-stack фичи (затрагивают backend И frontend)
- Рефакторинг нескольких модулей одновременно
- Задачи где нужна специализация (разные технологии/домены)
- Когда один context window не вмещает всю задачу

## Команда в Claude Code

```
/team реализуй <название фичи>
```

Claude Code Agent Teams автоматически применяют этот паттерн через `~/.claude/agents/team-lead.md`.

## Реализация вручную

```
Ты team lead для проекта Django + React.
Задача: реализовать систему уведомлений.

Декомпозируй на:
1. Backend: что нужно в Django (модели, API, consumers)
2. Frontend: что нужно в React (компоненты, store, hooks)

Затем:
- Опиши backend задание для агента backend-architect
- Опиши frontend задание для агента frontend-developer
- Определи API контракт между ними (endpoint, request/response format)
- После выполнения — проверь совместимость
```

## API Контракт (критически важно)

Coordinator должен явно определить API контракт ДО делегирования:

```typescript
// Coordinator определяет:
interface Notification {
  id: number;
  message: string;
  is_read: boolean;
  created_at: string;
}

// GET /api/v1/notifications/ → Notification[]
// PATCH /api/v1/notifications/{id}/ → Notification (mark read)
```

Backend реализует этот контракт. Frontend потребляет его. Не наоборот.

## Ключевые правила

1. **Coordinator не пишет код** — только координирует
2. **API контракт сначала** — до кода обоих сторон
3. **Файлы не пересекаются** — каждый агент в своей директории
4. **Coordinator верифицирует** — проверяет интеграцию после завершения

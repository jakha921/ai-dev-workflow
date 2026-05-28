# Agent Patterns — Паттерны оркестрации агентов

## Decision Matrix — Когда какой паттерн

| Задача | Слоёв | Паттерн | Команда | Время |
|--------|-------|---------|---------|-------|
| Мелкий fix (1 файл) | 1 | Direct | Просто спроси | < 5 мин |
| Простая фича | 1 | Pipeline | `/dev` | 10-30 мин |
| Full-stack фича | 2+ | Coordinator | `/team фича` | 20-60 мин |
| Исследование бага | 1-2 | Debug team | `/team дебаггинг` | 15-45 мин |
| Pre-deploy ревью | All | Split-Merge | `/team код-ревью` | 10-20 мин |
| Рефакторинг | 1-2 | Refactor team | `/team рефакторинг` | 20-40 мин |
| TDD задача | 1 | TDD Loop | `/tdd` | 10-20 мин |

---

## Pattern 1: Pipeline (Sequential)

```
User → Claude → [SPEC → CONTRACT → PLAN → IMPLEMENT → VERIFY → REVIEW → COMMIT]
```

**Команда**: `/dev`  
**Когда**: Хорошо определённая задача в одном слое  
**Преимущества**: Простота, предсказуемость, полный контроль  
**Недостатки**: Медленнее для multi-layer задач

Каждая фаза производит артефакт, потребляемый следующей. 3 approval gates: после PLAN, после IMPLEMENT, перед COMMIT.

---

## Pattern 2: Coordinator (Team)

```
User → Team Lead → [Backend Agent | Frontend Agent | QA Agent] → Team Lead → User
```

**Команда**: `/team фича`  
**Когда**: Full-stack задачи, несколько независимых слоёв  
**Преимущества**: Параллельное выполнение, специализация, изоляция контекста  
**Недостатки**: Сложнее координация, больше overhead

Агенты работают параллельно в изолированных context windows. Team lead собирает результаты и разрешает конфликты в API контракте.

### Состав команды для django-react-saas

```
team-lead (координатор)
├── backend-teammate (Django: models, serializers, views, URLs, tests)
└── frontend-teammate (React: components, store, API calls, routing)
    └── qa-teammate (pytest + vitest coverage)
```

---

## Pattern 3: Split-Merge (Parallel Review)

```
User → Reviewer 1 (Security)  ─┐
     → Reviewer 2 (Performance) ├→ Merge → Report → User
     → Reviewer 3 (Tests)      ─┘
```

**Команда**: `/team код-ревью`  
**Когда**: Pre-deploy review, новый сложный код  
**Преимущества**: Независимые взгляды, параллельность, специализация  
**Недостатки**: Нужна merge логика

Каждый reviewer смотрит один аспект и не видит мнение других — исключает confirmation bias.

---

## Pattern 4: TDD Loop (Automated)

```
Claude → write failing test → implement → run test → FAIL? → fix code → run test → PASS → done
```

**Команда**: `/tdd`  
**Когда**: Чётко описанная функция с acceptance criteria  
**Преимущества**: Высокое качество, автоматическая верификация  
**Недостатки**: Нужны чёткие acceptance criteria

Цикл работает автономно до green. Human gate только до и после цикла.

---

## Context Isolation — Управление контекстом

### Правила изоляции

1. **Main context = координация**. Не загружай весь код в основной контекст
2. **Sub-agents = своя window**. Каждый агент работает с конкретными файлами
3. **State via files**. Передача данных между агентами через `docs/`, `STATE.md`, не через контекст
4. **После sub-agent** → `/compact` в основном контексте
5. **Исследование** → всегда через sub-agent (`/explore-code`)

### Что даёт агенту

```
# Хорошо — конкретные файлы
"Прочти backend/apps/accounts/models.py и serializers.py, 
реализуй эндпоинт для получения профиля пользователя"

# Плохо — весь репо
"Посмотри весь код и добавь нужное"
```

### Когда не использовать агентов

- Задача < 5 строк кода
- Простой вопрос о коде
- Уже в нужном контексте с нужными файлами

---

## Team Compositions — Составы команд

### Feature Team (django-react-saas)

```yaml
lead: fullstack-lead
teammates:
  - name: backend
    focus: apps/, config/, tests/
    tools: [Read, Write, Edit, Bash(pytest)]
  - name: frontend
    focus: frontend/src/
    tools: [Read, Write, Edit, Bash(npm)]
  - name: qa
    focus: tests/, *.test.ts
    tools: [Read, Write, Bash(pytest, vitest)]
```

### Review Team

```yaml
lead: code-reviewer
teammates:
  - name: security-reviewer
    prompt: "Проверь только безопасность: SQL injection, XSS, CSRF, secrets, auth"
  - name: perf-reviewer
    prompt: "Проверь только производительность: N+1 запросы, кэширование, индексы"
  - name: test-reviewer
    prompt: "Проверь только тесты: coverage, edge cases, моки, fixtures"
```

### Debug Team

```yaml
lead: investigate (gstack)
teammates:
  - name: investigator-1
    prompt: "Исследуй первопричину бага с точки зрения backend"
  - name: investigator-2
    prompt: "Исследуй первопричину бага с точки зрения frontend/интеграции"
lead_merge: сравни гипотезы, найди консенсус, предложи fix
```

---

## Anti-patterns — Чего избегать

| Anti-pattern | Проблема | Решение |
|---|---|---|
| Весь код в одном контексте | Context exhaustion | Sub-agents для исследования |
| Агент без конкретных файлов | Галлюцинации | Всегда указывай конкретные пути |
| Вложенные агенты (агент создаёт агента) | Сложность, непредсказуемость | Flat: один уровень sub-agents |
| Агент меняет shared state | Race conditions | Каждый агент — свои файлы |
| Полная автономия без checkpoints | Drift от требований | Human gates между фазами |

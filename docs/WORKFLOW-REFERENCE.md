# Workflow Reference — Полный цикл разработки

## Lifecycle Pipeline

```
Идея → /brainstorm → /ask → /spec → /contract → /plan → /scaffold → /dev или /team → /review → /verify → /pr → deploy → iterate
```

---

## Фазы и команды

### Phase 1: IDEATION — Идея

**Команда**: `/brainstorm`  
**Вход**: Сырая идея (2-3 предложения)  
**Выход**: `docs/PROJECT_BRIEF.md`, `docs/TECHSPEC.md`, `docs/MVP_PLAN.md`  
**Агент**: Single agent (Claude direct)  
**Gate**: Пользователь подтверждает "Спека готова. Двигаемся дальше?"

6 фаз brainstorm: Захват → Расширение → Сужение → Спецификация → План → Промт

---

### Phase 2: SPECIFICATION — Спецификация

**Команда**: `/ask` → `/spec`  
**Вход**: PROJECT_BRIEF.md  
**Выход**: `docs/SPEC.md` (user story, acceptance criteria, tech details)  
**Агент**: Single agent  
**Gate**: Пользователь approves spec

`/ask` задаёт 3-5 socratic вопросов с вариантами A/B для уточнения требований.

---

### Phase 3: CONTRACT + PLAN — Контракт и план

**Команда**: `/contract` → `/plan`  
**Вход**: SPEC.md  
**Выход**: JSON contract (goal, scope, acceptance_tests, rollback) + `docs/PLAN.md`  
**Агент**: Single agent, опционально `/plan-eng-review`  
**Gate**: Пользователь пишет "approve"

Для архитектурных решений вызови `/plan-eng-review` — второй взгляд на план.

---

### Phase 4: SCAFFOLD — Создание проекта

**Команда**: `/scaffold` или `uv run python scaffolder/scaffold.py`  
**Вход**: Выбор шаблона + переменные (название, порты, фичи)  
**Выход**: Готовый проект с CLAUDE.md, .claude/, кодом, Docker, CI  
**Агент**: Single agent  
**Gate**: Пользователь confirms structure

```bash
# Интерактивно
uv run python scaffolder/scaffold.py

# С параметрами
uv run python scaffolder/scaffold.py --template django-react-saas --name "My SaaS"
```

---

### Phase 5: IMPLEMENTATION — Реализация

**Команды**:
- `/dev` — unified pipeline для одной фичи (SPEC → CONTRACT → PLAN → IMPLEMENT → VERIFY → REVIEW → COMMIT)
- `/team фича` — multi-agent для full-stack фич (backend + frontend + qa параллельно)
- `/tdd` — TDD цикл (red → green → refactor) для чётко описанных функций

**Вход**: Scaffolded project + PLAN.md  
**Выход**: Рабочий код с проходящими тестами  
**Gate**: All tests green (автоматически, до 3 попыток)

#### Когда что использовать

| Сценарий | Команда |
|----------|---------|
| Простая фича (1 файл) | `/dev` |
| Full-stack фича | `/team фича` |
| Чётко описанная функция | `/tdd` |
| Рефакторинг | `/team рефакторинг` |

---

### Phase 6: REVIEW — Код-ревью

**Команды**:
- `/review` — checklist-based ревью (security, quality, performance, tests)
- `/team код-ревью` — параллельное ревью тремя специализированными агентами

**Вход**: Реализованный код  
**Выход**: Review report, все проверки пройдены  
**Gate**: No blockers (Critical или Warning issues)

---

### Phase 7: VERIFY — Верификация

**Команда**: `/verify`  
**Вход**: После review  
**Выход**: Прошли тесты + линтинг + типы + сборка + security  
**Gate**: Exit code 0 везде

```bash
# Запускается автоматически через /verify
uv run pytest -v && uv run ruff check . && uv run mypy .
npm run typecheck && npm run lint && npm run build
```

---

### Phase 8: DEPLOY — Деплой

**Команды**:
- `/pr` — создать PR с auto-generated описанием
- `coolify-manager` skill — деплой через Coolify

**Вход**: Approved code  
**Выход**: Merged PR → deployed to production  
**Gate**: Пользователь confirms push + deploy

---

### Phase 9: ITERATE — Итерация

**Команды**:
- `/fix-ci` — auto-fix CI failures (classifies error → applies fix)
- `/fix-issue 123` — fix GitHub issue (analyze → test → fix → PR)
- `/team дебаггинг` — debug team для сложных багов

**Gate**: → Phase 5 (bug fix) или Phase 2 (новая фича)

---

## Чеклист перед деплоем

- [ ] `uv run pytest --cov=. --cov-report=term-missing` — coverage ≥ 80%
- [ ] `uv run ruff check .` — no errors
- [ ] `uv run mypy .` — no errors  
- [ ] `npm run typecheck` — no errors (если есть frontend)
- [ ] `npm run build` — builds successfully
- [ ] `.env.example` актуален
- [ ] `CLAUDE.md` отражает текущую архитектуру
- [ ] Security review пройден (`/cso`)

---

## Шаблоны команд в сессии

```
# Начать новую фичу
Реализуй фичу [X]. /dev

# Multi-agent для сложной фичи  
Реализуй фичу [X] full-stack. /team фича

# Расследование бага
Баг: [описание]. /team дебаггинг

# Перед деплоем
/team код-ревью
/verify
/pr
```

# Full Lifecycle — Идея → Продакшн

## Обзор

```
┌─────────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  IDEATION   │───▶│   SPEC   │───▶│  SCAFFOLD │───▶│  IMPLEMENT│
│ /brainstorm │    │ /ask+spec│    │ /scaffold │    │ /dev+team │
└─────────────┘    └──────────┘    └──────────┘    └─────┬────┘
                                                          │
┌─────────────┐    ┌──────────┐    ┌──────────┐          │
│   DEPLOY    │◀───│  VERIFY  │◀───│  REVIEW  │◀─────────┘
│ /pr+coolify │    │ /verify  │    │ /review  │
└──────┬──────┘    └──────────┘    └──────────┘
       │
       ▼
┌─────────────┐
│   ITERATE   │
│  /fix-ci   │───▶ (loop back to IMPLEMENT or SPEC)
└─────────────┘
```

## Детали каждой фазы

### 1. Ideation (15-30 мин)

Цель: превратить размытую идею в чёткую спецификацию.

```
Ты: "Хочу сделать трекер задач с AI-приоритетизацией"
Claude (/brainstorm):
  - Захват: уточняет проблему и аудиторию  
  - Расширение: анализирует рынок, риски, монетизацию
  - Сужение: определяет MVP (ICE scoring)
  - Спека: генерирует TECHSPEC.md
  - План: разбивает на спринты в MVP_PLAN.md
  - Промт: готовый промт для реализации
```

**Артефакты**: `docs/PROJECT_BRIEF.md`, `docs/TECHSPEC.md`, `docs/MVP_PLAN.md`

---

### 2. Specification (10-20 мин)

Цель: детализировать требования до acceptance criteria.

```
/ask → 3-5 вопросов с вариантами A/B
/spec → структурированная спека с критериями приёмки
```

**Артефакты**: `docs/SPEC.md`

---

### 3. Scaffold (2-5 мин)

Цель: создать готовый проект из шаблона.

```bash
# В этом репо:
uv run python scaffolder/scaffold.py

# Или через Claude Code skill:
# "создай новый проект django-react-saas под названием Task Tracker"
```

Scaffolder:
1. Выбирает шаблон (django-react-saas, api-only, landing, cli)
2. Спрашивает параметры (порты, фичи, auth method)
3. Рендерит Jinja2 шаблоны
4. Запускает `uv sync` + `npm install` + `migrate`
5. Git init + initial commit

**Артефакты**: Полный проект с CLAUDE.md, .claude/, кодом, Docker, CI

---

### 4. Implementation (30-120 мин)

**Простые фичи**: `/dev` — unified pipeline с 3 gates
**Full-stack фичи**: `/team фича` — parallel agents

```
/team реализуй систему уведомлений
→ Backend agent: Notification model + serializer + WebSocket consumer
→ Frontend agent: notification bell + real-time updates
→ QA agent: pytest для consumer + vitest для компонента
→ Team lead: интегрирует, проверяет API контракт
```

---

### 5. Review & Verify (10-20 мин)

```
/review → checklist по security, quality, performance, tests
/verify → тесты + lint + types + build
```

Для критически важного кода: `/team код-ревью` (3 параллельных ревьюера)

---

### 6. Deploy (5-10 мин)

```
/pr → PR с auto-generated description + test plan
# После merge:
coolify-manager skill → deploy to Coolify
```

---

### 7. Iterate (ongoing)

```
Баг в CI: /fix-ci → classifies error → applies fix
GitHub issue: /fix-issue 123 → analyze → test → fix → PR  
Новая фича: → Phase 2 (SPEC)
```

---

## Типичная сессия (1 новая фича)

```bash
# 1. Открыть проект
cd ~/Projects/my-saas && claude

# 2. Описать фичу
/ask добавить систему комментариев к задачам

# 3. Контракт
/contract

# 4. Реализовать (single agent)
/dev реализуй систему комментариев

# ИЛИ multi-agent
/team реализуй систему комментариев full-stack

# 5. Review + деплой
/review
/verify  
/pr
```

**Итого**: ~1-2 часа для full-stack фичи с тестами и PR.

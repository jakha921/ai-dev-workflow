# AI Dev Workflow System

> Переиспользуемые шаблоны и полный workflow для разработки с Claude Code.
> Идея → Дизайн → Код → Тесты → Деплой — за минуты, не часы.

---

## Содержание

- [Быстрый старт](#быстрый-старт)
- [Шаблоны проектов](#шаблоны-проектов)
- [Workflow: полный цикл](#workflow-полный-цикл)
- [Skills: популярные и полезные](#skills-популярные-и-полезные)
- [Оркестрация агентов](#оркестрация-агентов)
- [Готовые промпты](#готовые-промпты)
- [Структура репо](#структура-репо)

---

## Быстрый старт

### 1. Установить алиас (один раз)

```bash
echo 'alias scaffold="uv run python /Users/jakha/Programming/AI/practice-and-learning/scaffolder/scaffold.py"' >> ~/.zshrc
source ~/.zshrc
```

### 2. Создать новый проект

```bash
# Интерактивно — задаёт вопросы
scaffold

# Быстро с параметрами
scaffold --template django-react-saas --name "My SaaS" --output ~/Projects/

# Все дефолты без вопросов
scaffold --template api-only --name "My API" --defaults --no-post-create
```

### 3. Открыть в Claude Code и начать

```bash
cd ~/Projects/my-saas
claude
```

Затем в Claude Code:
```
/brainstorm    ← описать идею (6 фаз диалога)
/dev           ← реализовать фичу
/pr            ← создать PR
```

---

## Шаблоны проектов

| Шаблон | Стек | Когда |
|--------|------|-------|
| `django-react-saas` | Django REST + React 19 + TypeScript + JWT + PostgreSQL | SaaS, web-приложения |
| `api-only` | Django REST + PostgreSQL | Microservices, мобильный backend |
| `landing-page` | React + Vite + Tailwind CSS | Лендинги, маркетинговые сайты |
| `cli-tool` | Python + Click + pytest | CLI утилиты, скрипты |

### Что входит в каждый шаблон

```
project/
├── CLAUDE.md                  ← инструкции для Claude (ссылается на глобальные правила)
├── Makefile                   ← make dev / make test / make lint / make build
├── .env.example               ← переменные окружения
├── .gitignore
├── .github/workflows/ci.yml   ← GitHub Actions CI
├── docker/docker-compose.yml  ← Docker для разработки
└── .claude/
    ├── settings.json          ← permissions для Claude Code
    ├── agents/                ← специализированные AI агенты
    └── skills/                ← project-level skills
```

**`django-react-saas`** дополнительно включает:
- `backend/apps/core/` — `TimestampedModel` (базовая модель с `created_at`/`updated_at`)
- `backend/apps/accounts/` — кастомный `User` (email как логин), JWT auth, `/register/`, `/me/`
- `backend/config/settings/` — split на `base.py`, `development.py`, `production.py`
- `frontend/src/store/auth.ts` — Zustand store с JWT + auto-refresh
- `frontend/src/shared/lib/api-client.ts` — Axios с interceptors (401 → refresh token)
- `frontend/src/shared/ui/` — `cn()` утилита для Tailwind классов

### Переменные шаблона

При создании можно настроить:

| Переменная | Описание | По умолчанию |
|------------|----------|-------------|
| `project_name` | Название проекта | My SaaS |
| `backend_port` | Порт Django | 8000 |
| `frontend_port` | Порт Vite | 3000 |
| `auth_method` | `jwt` или `session` | jwt |
| `use_celery` | Celery + Redis | false |
| `use_websockets` | Django Channels | false |

```bash
# Переопределить отдельные переменные
scaffold --template django-react-saas \
  --name "My SaaS" \
  --var backend_port=9000 \
  --var use_celery=true
```

### Как расширить шаблон

```bash
# Скопировать за основу
cp -r templates/django-react-saas templates/my-custom

# Изменить метаданные
nano templates/my-custom/template.json

# Редактировать .j2 файлы (Jinja2)
# {{ project_name }}, {{ backend_port }}, {% if use_celery %}...{% endif %}
```

---

## Workflow: полный цикл

```
Идея
  │
  ▼ /brainstorm
Спецификация (PROJECT_BRIEF.md + TECHSPEC.md)
  │
  ▼ /ask → /spec
SPEC.md (acceptance criteria)
  │
  ▼ /contract → /plan
CONTRACT (goal/scope/rollback) + PLAN.md
  │
  ▼ scaffold (если новый проект)
Готовая структура проекта
  │
  ▼ /dev  или  /team фича
Рабочий код + тесты (green)
  │
  ▼ /review → /verify
Пройдены все проверки
  │
  ▼ /pr
Pull Request с описанием
  │
  ▼ deploy (Coolify)
Production
  │
  ▼ /fix-ci, /fix-issue
Итерация
```

### Фазы подробно

| Фаза | Команда | Вход | Выход | Gate |
|------|---------|------|-------|------|
| Ideation | `/brainstorm` | сырая идея | PROJECT_BRIEF.md | подтверждение спеки |
| Spec | `/ask` + `/spec` | PROJECT_BRIEF | SPEC.md | approve spec |
| Plan | `/contract` + `/plan` | SPEC.md | PLAN.md | написать "approve" |
| Scaffold | `scaffold` | шаблон + переменные | готовый проект | confirm structure |
| Code | `/dev` или `/team` | PLAN.md | код + тесты | all tests green |
| Review | `/review` + `/verify` | код | review report | no blockers |
| Deploy | `/pr` + Coolify | reviewed код | production | confirm push |

---

## Skills: популярные и полезные

Skills — это инструкции которые Claude читает перед выполнением задачи. Они превращают Claude в эксперта конкретной области. Вызываются автоматически или через команду.

### Разработка

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **brainstorm** | `/brainstorm` | 6-фазный диалог: идея → спека → план → промт. Лучший старт для любого проекта |
| **tdd** | `/tdd` | Red→Green→Refactor цикл. Пишет тест, реализует, рефакторит |
| **dev** | `/dev` | Unified pipeline: SPEC→CONTRACT→PLAN→CODE→VERIFY→REVIEW→COMMIT за одну команду |
| **create-endpoint** | `/create-endpoint` | Создаёт Django REST endpoint: модель→сериализатор→view→URL→тесты |
| **senior-backend** | auto | Эксперт DRF: N+1 оптимизация, viewsets, serializers, security |
| **senior-frontend** | auto | Эксперт React 19: хуки, Zustand, React Hook Form + Zod, Tailwind |
| **frontend-design** | `/frontend-design` | Создаёт production-grade UI компоненты с высоким качеством дизайна |

### Качество кода

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **review** | `/review` | Checklist-ревью: security, quality, performance, tests, Django/React |
| **verify** | `/verify` | Автопроверка перед коммитом: тесты + lint + types + build + security |
| **code-reviewer** | auto | Строгое ревью с уровнями Critical/Warning/Suggestion |
| **cso** | `/cso` | Security audit по OWASP Top 10 + STRIDE threat modeling |
| **investigate** | `/investigate` | Root cause analysis для сложных багов (scientific method) |

### Планирование и архитектура

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **ask** | `/ask` | Socratic questioning: 5 вопросов с вариантами A/B для уточнения требований |
| **spec** | `/spec` | Создаёт спецификацию: user story, acceptance criteria, tech details |
| **contract** | `/contract` | JSON Contract: goal, plan, acceptance_tests, rollback перед кодом |
| **plan** | `/plan` | Детальный план реализации с рисками и тест-стратегией |
| **autoplan** | `/autoplan` | Автоматическое планирование фичи по описанию |
| **plan-eng-review** | `/plan-eng-review` | Инженерный ревью архитектурного плана |
| **office-hours** | `/office-hours` | Продуктовый брейнсторм с CEO-перспективой (Garry Tan stack) |

### Многоагентная разработка

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **team** | `/team <задача>` | Запускает команду агентов: Team Lead + Backend + Frontend + QA параллельно |
| **explore-code** | `/explore-code` | Исследует кодбазу через субагентов без загрязнения основного контекста |
| **fix-issue** | `/fix-issue 123` | Полный цикл: анализ GitHub issue → тест → fix → PR |
| **ralph-loop** | `/ralph-loop` | Автономный цикл: Claude работает без остановки до завершения |

### Деплой и DevOps

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **ship** | `/ship` | Полный pre-release: тесты → ревью → changelog → PR |
| **pr** | `/pr` | Создаёт PR с auto-generated описанием и test plan |
| **fix-ci** | `/fix-ci` | Автофикс CI failures: классифицирует ошибку и применяет fix |
| **coolify-manager** | auto | Управление Coolify: деплой, SSL, контейнеры, troubleshooting |
| **dockerfile-generator** | auto | Генерирует Dockerfile по стеку проекта |
| **github-actions-generator** | auto | Генерирует CI/CD pipeline для GitHub Actions |

### Сессии и контекст

| Skill | Команда | Что делает |
|-------|---------|-----------|
| **state** | `/state` | Управление STATE.md: сохрани контекст перед `/clear`, восстанови в новой сессии |
| **ctx** | `/ctx` | Сохрани/восстанови контекст через `.claude-context.md` |
| **capture** | `/capture` | Сохраняет итоги сессии в Obsidian vault |
| **memory-manager** | auto | Управление cross-project памятью |

### GSD (Get Shit Done) — проектный менеджмент

Полноценная система управления проектами внутри Claude Code.

| Команда | Что делает |
|---------|-----------|
| `/gsd:new-project` | Инициализировать новый проект (research → roadmap → phases) |
| `/gsd:new-milestone` | Создать milestone с фазами |
| `/gsd:plan-phase` | Спланировать фазу (research → plan → verify) |
| `/gsd:execute-phase` | Выполнить спланированную фазу |
| `/gsd:progress` | Показать прогресс проекта |
| `/gsd:verify-work` | Верифицировать выполненную работу |
| `/gsd:health` | Health check проекта |

---

## Оркестрация агентов

### Decision Matrix — что когда использовать

| Сценарий | Паттерн | Команда | Время |
|----------|---------|---------|-------|
| Вопрос или мелкий fix | Direct | Просто спроси | < 5 мин |
| Простая фича (1 слой, 1-5 файлов) | Pipeline | `/dev` | 10-30 мин |
| Full-stack фича (backend + frontend) | Coordinator | `/team фича` | 20-60 мин |
| Неочевидный баг | Debug team | `/team дебаггинг` | 15-45 мин |
| Pre-deploy проверка | Split-Merge | `/team код-ревью` | 10-20 мин |
| Рефакторинг модуля | Refactor team | `/team рефакторинг` | 20-40 мин |
| Чётко описанная функция | TDD Loop | `/tdd` | 10-20 мин |

### Правило контекста

Используй subagents когда задача занимает **> 30% context window**:
- `/explore-code` — для исследования кодбазы
- `/team` — для задач на несколько слоёв
- После subagent → `/compact` для сжатия контекста

### Состав команды (django-react-saas)

```
/team реализуй систему уведомлений
  │
  ├── Team Lead        ← декомпозирует, определяет API контракт
  ├── Backend Agent    ← Django: Notification model, serializer, views, tests
  └── Frontend Agent  ← React: компонент, Zustand store, API calls
```

---

## Готовые промпты

### Новый проект

```
Хочу создать [ОПИСАНИЕ В 2-3 ПРЕДЛОЖЕНИЯХ].
Аудитория: [КТО]
Проблема: [ЧТО РЕШАЕТ]

/brainstorm
```

### Новая фича (простая)

```
Реализуй [ФИЧА].

Требования:
- [ТРЕБОВАНИЕ 1]
- [ТРЕБОВАНИЕ 2]

Acceptance criteria:
- [ ] [КРИТЕРИЙ 1]
- [ ] [КРИТЕРИЙ 2]

/dev
```

### Новая фича (full-stack)

```
Реализуй [ФИЧА] full-stack.

Backend: модель [ПОЛЯ], API [ЭНДПОИНТЫ]
Frontend: компонент [ЧТО ПОКАЗЫВАЕТ], store [СОСТОЯНИЕ]
API контракт: GET /api/v1/[resource]/ → [ФОРМАТ]

/team фича
```

### Исправить баг

```
Баг: [СИМПТОМ]
Когда: [ШАГИ ВОСПРОИЗВЕДЕНИЯ]
Ожидается: [ЧТО ДОЛЖНО БЫТЬ]
Факт: [ЧТО ПРОИСХОДИТ]
Логи: [ОШИБКА]

/team дебаггинг
```

### Перед деплоем

```
Подготовь к деплою. Критичные места: [ЧТО ПРОВЕРИТЬ].

/team код-ревью
/verify
/pr
```

### Продолжение сессии

```
Продолжаем [ПРОЕКТ]. Контекст: @docs/STATE.md
Что сделано: [КРАТКО]
Следующий шаг: [ЧТО ДЕЛАТЬ]
```

---

## Структура репо

```
practice-and-learning/
│
├── scaffolder/                  # CLI scaffolder (Python + Jinja2)
│   ├── scaffold.py              # Главный скрипт (~300 строк)
│   ├── pyproject.toml           # Зависимости: jinja2, click, rich
│   └── tests/test_scaffold.py  # 16 тестов (все проходят)
│
├── templates/                   # Шаблоны проектов
│   ├── _base/                   # Общая база (наследуется всеми)
│   │   ├── CLAUDE.md.j2
│   │   ├── Makefile.j2
│   │   ├── .env.example.j2
│   │   ├── .gitignore.j2
│   │   ├── docker/docker-compose.yml.j2
│   │   └── .github/workflows/ci.yml.j2
│   ├── django-react-saas/       # Django + React SaaS
│   ├── api-only/                # Django REST only
│   ├── landing-page/            # React + Tailwind
│   └── cli-tool/                # Python CLI
│
├── workflows/                   # Документация lifecycle
│   ├── lifecycle.md             # Полный цикл идея → деплой
│   └── phases/01-07.md          # Детали каждой фазы
│
├── orchestration/               # Паттерны агентов
│   ├── patterns/                # coordinator, pipeline, split-merge, tdd-loop
│   ├── compositions/            # feature-team, review-team, debug-team
│   └── guides/                  # when-to-use, context-isolation, task-sizing
│
├── docs/                        # Справочники
│   ├── WORKFLOW-REFERENCE.md    # Lifecycle pipeline
│   ├── AGENT-PATTERNS.md        # Decision matrix
│   └── SKILLS-CATALOG.md        # Каталог skills
│
└── .claude/                     # Claude Code интеграция
    ├── commands/scaffold.md     # /scaffold команда
    ├── commands/workflow.md     # /workflow команда
    └── skills/project-scaffolder/SKILL.md
```

---

## Тесты

```bash
cd scaffolder
uv run pytest tests/ -v          # 16 тестов
uv run pytest tests/ --cov       # с coverage
```

---

## Добавить новый шаблон

1. Создай директорию `templates/my-template/`
2. Добавь `template.json` с `"extends": "_base"` и переменными
3. Добавь `.j2` файлы (используй `{{ переменная }}` и `{% if условие %}`)
4. Протестируй: `scaffold --template my-template --name "Test" --defaults`

Подробнее: [docs/TEMPLATE-AUTHORING.md](docs/TEMPLATE-AUTHORING.md)

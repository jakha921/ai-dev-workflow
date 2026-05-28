---
name: create-feature
description: Создать полную full-stack фичу: Django модель + сериализатор + ViewSet + URLs + React компонент + Zustand store + тесты. Используй когда нужно добавить новый раздел функциональности.
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
---

# Create Full-Stack Feature

## Шаги

1. **Анализ**: Прочти `apps/core/models.py` для понимания базовых классов
2. **Backend**: Создай в `backend/apps/<feature>/`:
   - `models.py` — наследуй от `TimestampedModel`
   - `serializers.py` — используй `ModelSerializer`
   - `views.py` — используй `ModelViewSet` с фильтрацией по `request.user`
   - `urls.py` — router для ViewSet
   - `apps.py` — AppConfig
   - `tests/test_<feature>.py` — pytest тесты с `APIClient`
3. **Регистрация**: Добавь app в `INSTALLED_APPS`, URL в `config/urls.py`
4. **Миграции**: `uv run python manage.py makemigrations && uv run python manage.py migrate`
5. **Frontend**: Создай в `frontend/src/features/<feature>/`:
   - `api/index.ts` — axios calls
   - `store/index.ts` — Zustand store
   - `components/<Feature>.tsx` — UI компонент
   - `index.ts` — re-exports
6. **Роутинг**: Добавь route в `frontend/src/app/router.tsx`
7. **Тесты**: `uv run pytest backend/apps/<feature>/tests/ -v`

## Паттерн для модели

```python
class MyModel(TimestampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="my_models")
    name = models.CharField(max_length=200)

    class Meta(TimestampedModel.Meta):
        verbose_name = "My Model"
```

## Паттерн для store

```typescript
interface FeatureState {
  items: Item[];
  isLoading: boolean;
  fetchItems: () => Promise<void>;
}

export const useFeatureStore = create<FeatureState>()((set) => ({
  items: [],
  isLoading: false,
  fetchItems: async () => {
    set({ isLoading: true });
    const { data } = await apiClient.get<Item[]>("/feature/");
    set({ items: data, isLoading: false });
  },
}));
```
